"""Providers that run inside your own server: no key, no quota, no network."""
import io

from ..G1a_errors import BadRequest, ProviderUnavailable
from .G1g1_base import Provider, ProviderResult, register_provider


@register_provider("sentence_transformers_local")
class SentenceTransformersLocal(Provider):
    pools = {"embeddings"}
    requires_key = False
    _model = None

    def _load(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as err:
                raise ProviderUnavailable("sentence-transformers is not installed") from err
            self._model = SentenceTransformer(self.options.get("model", "sentence-transformers/all-MiniLM-L6-v2"))
        return self._model

    def call(self, op, payload, api_key, timeout):
        vectors = self._load().encode(list(payload["texts"]), normalize_embeddings=True)
        return ProviderResult({"vectors": vectors.tolist(), "model": self.options.get("model", "minilm")})

    def health_check(self, api_key, timeout):
        self._load()


@register_provider("tesseract_local")
class TesseractLocal(Provider):
    pools = {"ocr"}
    requires_key = False

    def call(self, op, payload, api_key, timeout):
        try:
            import pytesseract
            from PIL import Image
            with Image.open(io.BytesIO(payload["image_png"])) as image:
                text = str(pytesseract.image_to_string(image, lang=self.options.get("lang", "eng"),
                                                       timeout=int(timeout))).strip()
        except ImportError as err:
            raise ProviderUnavailable("pytesseract is not installed") from err
        except RuntimeError as err:                       # tesseract timeout
            raise ProviderUnavailable(str(err)) from err
        except Exception as err:
            if type(err).__name__ == "TesseractNotFoundError":
                raise ProviderUnavailable("tesseract program not found") from err
            raise BadRequest(f"OCR failed: {type(err).__name__}") from err
        return ProviderResult({"text": text})

    def health_check(self, api_key, timeout):
        try:
            import pytesseract
            pytesseract.get_tesseract_version()
        except Exception as err:
            raise ProviderUnavailable("tesseract is not available") from err


@register_provider("local_parser")
class LocalParser(Provider):
    """Document pool: the project's own safe parser (file_parser.py)."""
    pools = {"document"}
    requires_key = False

    def call(self, op, payload, api_key, timeout):
        from A_parsing import A2_file_parser as file_parser
        try:
            parsed = file_parser.parse_file(payload["path"], enable_ocr=payload.get("enable_ocr", False),
                                            ocr_func=payload.get("ocr_func"))
        except file_parser.MissingToolError as err:
            raise ProviderUnavailable(str(err)) from err
        except file_parser.FileParseError as err:
            raise BadRequest(str(err)) from err
        return ProviderResult(parsed)

    def health_check(self, api_key, timeout):
        from A_parsing import A2_file_parser as file_parser  # noqa: F401  (import errors mean the parser is broken)
