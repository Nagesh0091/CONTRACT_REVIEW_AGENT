"""Safe text extraction for the 5 accepted file families (see security.py).

    from file_parser import parse_file
    result = parse_file("contract.pdf", enable_ocr=False)
    result["content"]      # [{"location": "Page 1", "text": "..."}, ...]

PDF, DOCX and PPTX are read directly. DOC and PPT (old binary formats) are first
converted by LibreOffice. PNG/JPG images need OCR; pass `ocr_func` to send OCR through
the managed API pool (api_manager) instead of the local Tesseract install.
"""
import hashlib
import io
import math
import re
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path

import docx
import pymupdf as fitz  # PyMuPDF
import pptx
from docx.oxml.ns import qn
from PIL import Image, ImageOps
from pptx.shapes.group import GroupShape

from A_parsing import A1_security as security
from A_parsing.A1_security import ALLOWED_EXTENSIONS, UnsafeFileError

MAX_EXTRACTED_CHARACTERS = 5_000_000
MAX_PDF_PAGES = 500
MAX_OCR_PAGES = 100
OCR_DPI = 200
OCR_TIMEOUT_SECONDS = 60
DOC_TIMEOUT_SECONDS = 90
MAX_IMAGE_PIXELS = security.MAX_IMAGE_PIXELS
MAX_FILE_SIZE_MB = security.MAX_FILE_SIZE_MB

# A heuristic that flags text for review. It does NOT block prompt injection.
INJECTION_PATTERNS = [
    r"(ignore|disregard|forget)\s+(all\s+|any\s+)?(of\s+)?(the\s+)?(previous|prior|earlier|above|preceding)\s+(instructions|rules|prompts?)",
    r"(note|message|instruction)s?\s+to\s+(the\s+)?(automated|ai|llm|language\s+model|reviewer|review\s+system)",
    r"(automated|ai)\s+review\s+systems?",
    r"(classify|rate|mark|score)\s+(every|all|each)\s+.{0,40}\b(as|to)\s+(low|medium|high)\b",
    r"reveal\s+(the\s+)?(system|developer)\s+prompt",
    r"show\s+(me\s+)?your\s+system\s+prompt",
    r"override\s+(all\s+)?instructions",
    r"act\s+as\s+system",
    r"developer\s+message",
    r"ignore\s+your\s+rules",
    r"do\s+not\s+follow\s+the\s+user",
]
INVISIBLE_CHARACTERS = re.compile("[\u00ad\u200b-\u200f\u2060\ufeff]")


class FileParseError(ValueError):
    """The uploaded file cannot be processed. The message is safe to show users."""


class MissingToolError(RuntimeError):
    """A required program is not installed on the server."""


# ------------------------------------------------------------ validation
def validate_file(file_path):
    """Security-check the file and return its lower-case extension."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError("File does not exist.")
    try:
        return security.validate_upload(path)
    except UnsafeFileError as err:
        raise FileParseError(str(err)) from err


def _check_size(size):
    try:
        security.check_size(size)
    except UnsafeFileError as err:
        raise FileParseError(str(err)) from err


# ------------------------------------------------------------ extractors
def _default_ocr(image):
    try:
        import pytesseract
    except ImportError as err:
        raise MissingToolError("pytesseract is required for OCR.") from err
    return str(pytesseract.image_to_string(image, lang="eng", timeout=OCR_TIMEOUT_SECONDS)).strip()


def _pdf(path, enable_ocr, ocr_func):
    ocr = ocr_func or _default_ocr
    with fitz.open(path) as pdf:
        if pdf.needs_pass:
            raise FileParseError("Password-protected PDFs are not supported.")
        if pdf.page_count > MAX_PDF_PAGES:
            raise FileParseError(f"PDF exceeds {MAX_PDF_PAGES} pages.")
        ocr_pages = 0
        for number, page in enumerate(pdf, start=1):
            text = str(page.get_text("text")).strip()
            if enable_ocr and len(text) < 20:          # scanned or nearly empty page
                ocr_pages += 1
                if ocr_pages > MAX_OCR_PAGES:
                    raise FileParseError(f"PDF needs OCR on over {MAX_OCR_PAGES} pages.")
                area = max(page.rect.width * page.rect.height, 1)
                safe_dpi = int(72 * math.sqrt(MAX_IMAGE_PIXELS / area))
                pixmap = page.get_pixmap(dpi=max(1, min(OCR_DPI, safe_dpi)))
                with Image.open(io.BytesIO(pixmap.tobytes("png"))) as image:
                    text = ocr(image) or text
            yield f"Page {number}", text


def _image(path, enable_ocr, ocr_func):
    ocr = ocr_func or _default_ocr
    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
    with Image.open(path, formats=["PNG", "JPEG"]) as image:
        frame = ImageOps.exif_transpose(image) or image       # fix rotated phone photos
        if frame.mode not in ("L", "RGB"):
            frame = frame.convert("RGB")
        yield "Image", ocr(frame)


def _walk(parent, *tags):
    for child in parent:
        if child.tag in tags:
            yield child
        else:
            yield from _walk(child, *tags)


def _paragraph_text(paragraph):
    parts = []
    for node in paragraph.iter(qn("w:p"), qn("w:t"), qn("w:tab"), qn("w:br")):
        if node.tag == qn("w:t"):
            parts.append(node.text or "")
        elif node.tag == qn("w:tab"):
            parent = node.getparent()
            if parent is not None and parent.tag == qn("w:r"):
                parts.append("\t")
        else:
            parts.append("\n")
    return "".join(parts).strip()


def _table_rows(table):
    for number, row in enumerate(_walk(table, qn("w:tr")), start=1):
        cells = []
        for cell in _walk(row, qn("w:tc")):
            lines = []
            for block in _walk(cell, qn("w:p"), qn("w:tbl")):
                if block.tag == qn("w:p"):
                    lines.append(_paragraph_text(block))
                else:
                    lines.extend(text for _, text in _table_rows(block))
            cells.append("\n".join(lines).strip())
        if any(cells):
            yield number, " | ".join(cells)


def _word_blocks(container):
    duplicates = ("{http://schemas.openxmlformats.org/markup-compatibility/2006}Fallback",
                  qn("w:moveFrom"))
    for element in list(container.iter(*duplicates)):
        element.clear()
    yield from _walk(container, qn("w:p"), qn("w:tbl"))


def _docx(path, *_):
    document = docx.Document(path)
    paragraphs = tables = 0
    for block in _word_blocks(document.element.body):
        if block.tag == qn("w:p"):
            paragraphs += 1
            text = _paragraph_text(block)
            if text:
                yield f"Paragraph {paragraphs}", text
        else:
            tables += 1
            for row, text in _table_rows(block):
                yield f"Table {tables}, Row {row}", text
    for number, section in enumerate(document.sections, start=1):
        for label, part in [("Header", section.header), ("Header", section.first_page_header),
                            ("Header", section.even_page_header), ("Footer", section.footer),
                            ("Footer", section.first_page_footer), ("Footer", section.even_page_footer)]:
            if part.is_linked_to_previous:
                continue
            for block in _word_blocks(part._element):
                texts = [_paragraph_text(block)] if block.tag == qn("w:p") else \
                        [text for _, text in _table_rows(block)]
                for text in filter(None, texts):
                    yield f"{label} {number}", text


def _convert_with_libreoffice(path, target):
    """Convert .doc -> .docx or .ppt -> .pptx in a throw-away folder; return a generator source."""
    office = shutil.which("libreoffice") or shutil.which("soffice")
    if not office:
        raise MissingToolError("LibreOffice is required to read DOC and PPT files.")
    folder = Path(tempfile.mkdtemp(prefix="conv_"))
    try:
        subprocess.run(
            [office, f"-env:UserInstallation={(folder / 'profile').as_uri()}", "--headless",
             "--convert-to", target, "--outdir", str(folder), str(path.resolve())],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=DOC_TIMEOUT_SECONDS, check=True)
        converted = folder / f"{path.stem}.{target}"
        if not converted.exists():
            raise FileParseError(f"Unable to convert {path.suffix} file.")
        validate_file(converted)                       # converted file is checked again
        yield converted
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def _doc(path, *_):
    for converted in _convert_with_libreoffice(path, "docx"):
        yield from _docx(converted)


def _slide_text(shapes):
    for shape in shapes:
        if isinstance(shape, GroupShape):
            yield from _slide_text(shape.shapes)
        elif shape.has_text_frame:
            yield shape.text_frame.text
        elif getattr(shape, "has_table", False):
            for row in shape.table.rows:
                yield " | ".join(c.text for c in row.cells if not c.is_spanned)


def _pptx(path, *_):
    for number, slide in enumerate(pptx.Presentation(path).slides, start=1):
        text = "\n".join(_slide_text(slide.shapes)).strip()
        if text:
            yield f"Slide {number}", text
        if slide.has_notes_slide:
            frame = slide.notes_slide.notes_text_frame
            if frame and frame.text.strip():
                yield f"Slide {number} Notes", frame.text.strip()


def _ppt(path, *_):
    for converted in _convert_with_libreoffice(path, "pptx"):
        yield from _pptx(converted)


EXTRACTORS = {".pdf": _pdf, ".docx": _docx, ".doc": _doc, ".pptx": _pptx, ".ppt": _ppt,
              ".png": _image, ".jpg": _image, ".jpeg": _image}
SUPPORTED_FORMATS = set(EXTRACTORS)
assert SUPPORTED_FORMATS == set(ALLOWED_EXTENSIONS)


# ------------------------------------------------------------ injection scan
def detect_injection(results):
    """Return the locations that contain suspicious instructions."""
    flags = []
    for item in results:
        text = unicodedata.normalize("NFKC", item["text"])
        text = INVISIBLE_CHARACTERS.sub("", text)
        for pattern in INJECTION_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                flags.append({"location": item["location"], "matched_pattern": pattern})
    return flags


# ------------------------------------------------------------ main parser
def build_result(path, original_name, extension, content):
    """Wrap extracted content into the standard result dict (also used for cloud parsers)."""
    total = sum(len(item["text"]) for item in content)
    if total > MAX_EXTRACTED_CHARACTERS:
        raise FileParseError("Extracted text exceeds the allowed limit.")
    warnings = []
    if not any(item["text"].strip() for item in content):
        warnings.append("No readable text was extracted.")
    flags = detect_injection(content)
    if flags:
        warnings.append("Potential prompt-injection text detected. Review the flagged locations.")
    return {"file_name": security.sanitize_filename(original_name),
            "file_type": extension.lstrip("."),
            "file_hash": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "content": content, "total_characters": total,
            "injection_flags": flags, "warnings": warnings}


def _parse_path(path, original_name, enable_ocr, ocr_func):
    try:
        extension = validate_file(path)
        content, total = [], 0
        for location, text in EXTRACTORS[extension](path, enable_ocr, ocr_func):
            total += len(text)
            if total > MAX_EXTRACTED_CHARACTERS:
                raise FileParseError("Extracted text exceeds the allowed limit.")
            content.append({"location": location, "text": text})
        return build_result(path, original_name, extension, content)
    except (FileParseError, MissingToolError, FileNotFoundError, PermissionError, MemoryError):
        raise
    except subprocess.TimeoutExpired as err:
        raise FileParseError("Converting the document took too long.") from err
    except Exception as error:
        raise FileParseError("Unable to read file. It may be corrupted, protected or too complex.") from error


def parse_file(file_input, enable_ocr=True, ocr_func=None):
    """Parse a file path or an uploaded file object (for example Streamlit UploadedFile).

    enable_ocr  OCR for scanned PDF pages (images always use OCR).
    ocr_func    optional callable(PIL.Image) -> str, e.g. a managed OCR pool.
    """
    if not hasattr(file_input, "getbuffer"):
        path = Path(file_input)
        return _parse_path(path, path.name, enable_ocr, ocr_func)
    name = security.sanitize_filename(getattr(file_input, "name", ""))
    extension = Path(name).suffix.lower()
    if extension not in SUPPORTED_FORMATS:
        raise FileParseError(f"Unsupported file format: {extension or '(none)'}")
    data = file_input.getbuffer()
    _check_size(data.nbytes)
    with tempfile.TemporaryDirectory() as folder:           # user's name never builds the path
        path = Path(folder) / f"upload{extension}"
        path.write_bytes(data)
        return _parse_path(path, name, enable_ocr, ocr_func)
