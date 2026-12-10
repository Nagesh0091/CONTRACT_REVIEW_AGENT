"""Upload security checks. Only 5 file families are accepted:

    PDF (.pdf) | Word (.doc, .docx) | PowerPoint (.ppt, .pptx) | Images (.png, .jpg, .jpeg)

Every check here runs BEFORE any parsing library opens the file:
  1. extension allow-list            4. no macros / embedded objects / ActiveX
  2. magic bytes match the extension 5. no remote (external) resources in Office files
  3. size, zip-bomb, path traversal  6. no JavaScript / launch actions in PDFs
"""
import re
import zipfile
from pathlib import Path

ALLOWED_EXTENSIONS = {
    ".pdf": "pdf",
    ".doc": "word", ".docx": "word",
    ".ppt": "powerpoint", ".pptx": "powerpoint",
    ".png": "image", ".jpg": "image", ".jpeg": "image",
}
MAX_FILE_SIZE_MB = 20
MAX_UNZIPPED_SIZE_MB = 100
MAX_ZIP_FILES = 2000
MAX_IMAGE_PIXELS = 40_000_000

OOXML_MAIN_PART = {".docx": "word/document.xml", ".pptx": "ppt/presentation.xml"}
OLE_MAGIC = bytes.fromhex("D0CF11E0A1B11AE1")
PDF_RISKY = (b"/JavaScript", b"/JS", b"/Launch", b"/EmbeddedFile", b"/RichMedia", b"/XFA")
OLE_RISKY = ("VBA", "_VBA_PROJECT", "Macros", "ObjectPool")      # macros / embedded objects
OOXML_RISKY_PARTS = ("vbaproject.bin", "/embeddings/", "/activex/", "oleobject")
REL = re.compile(rb"<Relationship\b[^>]*>", re.I)


class UnsafeFileError(ValueError):
    """The file is rejected for a security reason. The message is safe to show users."""


def sanitize_filename(name):
    """Keep only a safe base name: no folders, no control characters."""
    base = Path(str(name).replace("\\", "/")).name
    base = re.sub(r"[^A-Za-z0-9._ -]", "_", base).strip(" .")
    return base[:120] or "upload"


def check_extension(path):
    ext = Path(path).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise UnsafeFileError(f"Unsupported file format: {ext or '(none)'}. Allowed: {allowed}")
    return ext


def check_size(size):
    if size == 0:
        raise UnsafeFileError("Uploaded file is empty.")
    if size > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise UnsafeFileError(f"File size exceeds {MAX_FILE_SIZE_MB} MB.")


def check_magic(path, ext, header):
    """The first bytes must match what the extension claims."""
    ok = {
        ".pdf": header.startswith(b"%PDF-"),
        ".png": header.startswith(b"\x89PNG\r\n\x1a\n"),
        ".jpg": header.startswith(b"\xff\xd8\xff"),
        ".jpeg": header.startswith(b"\xff\xd8\xff"),
        ".doc": header.startswith(OLE_MAGIC),
        ".ppt": header.startswith(OLE_MAGIC),
        ".docx": header.startswith(b"PK\x03\x04"),
        ".pptx": header.startswith(b"PK\x03\x04"),
    }[ext]
    if not ok:
        raise UnsafeFileError(f"File content does not match its {ext} extension.")


def check_ooxml(path, ext):
    """docx/pptx: zip bombs, path traversal, macros, embedded objects, remote resources."""
    if not zipfile.is_zipfile(path):
        raise UnsafeFileError("Invalid or password-protected Office document.")
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        if len(entries) > MAX_ZIP_FILES:
            raise UnsafeFileError("Too many files inside document.")
        if sum(e.file_size for e in entries) > MAX_UNZIPPED_SIZE_MB * 1024 * 1024:
            raise UnsafeFileError("Document contains excessive uncompressed data.")
        names = archive.namelist()
        if OOXML_MAIN_PART[ext] not in names:
            raise UnsafeFileError("Invalid Office document structure.")
        for name in names:
            low = "/" + name.lower()
            if name.startswith(("/", "\\")) or ".." in Path(name).parts:
                raise UnsafeFileError("Unsafe path inside document archive.")
            if any(bad in low for bad in OOXML_RISKY_PARTS):
                raise UnsafeFileError("Documents with macros or embedded objects are not accepted.")
            if name.endswith(".rels"):
                for rel in REL.findall(archive.read(name)):
                    if b'TargetMode="External"' in rel and b"/hyperlink" not in rel:
                        raise UnsafeFileError("Documents that load remote resources are not accepted.")
        if archive.testzip() is not None:
            raise UnsafeFileError("Office document archive is corrupted.")


def check_ole(path):
    """doc/ppt (old binary format): reject macros and embedded objects."""
    data = Path(path).read_bytes()
    for marker in OLE_RISKY:
        if marker.encode("utf-16-le") in data or marker.encode("ascii") in data:
            raise UnsafeFileError("Documents with macros or embedded objects are not accepted.")


def check_pdf(path):
    data = Path(path).read_bytes()
    if b"/Encrypt" in data:
        raise UnsafeFileError("Password-protected PDFs are not supported.")
    for token in PDF_RISKY:
        if re.search(re.escape(token) + rb"(?![A-Za-z])", data):
            raise UnsafeFileError("PDFs with scripts, launch actions or attachments are not accepted.")


def check_image(path):
    import warnings
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            img = Image.open(path, formats=["PNG", "JPEG"])
        with img:
            if img.width * img.height > MAX_IMAGE_PIXELS:
                raise UnsafeFileError("Image resolution is too large.")
            img.verify()
    except UnsafeFileError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as err:
        raise UnsafeFileError("Image resolution is too large.") from err
    except Exception as err:
        raise UnsafeFileError("Invalid or corrupted image.") from err


def validate_upload(path):
    """Run every check. Returns the lower-case extension or raises UnsafeFileError."""
    path = Path(path)
    if not path.is_file():
        raise UnsafeFileError("Uploaded path is not a file.")
    ext = check_extension(path)
    check_size(path.stat().st_size)
    with path.open("rb") as fh:
        check_magic(path, ext, fh.read(16))
    kind = ALLOWED_EXTENSIONS[ext]
    if ext in OOXML_MAIN_PART:
        check_ooxml(path, ext)
    elif ext in (".doc", ".ppt"):
        check_ole(path)
    elif kind == "pdf":
        check_pdf(path)
    elif kind == "image":
        check_image(path)
    return ext
