"""Cloud OCR / document services over plain HTTP.

ocr_space     : https://ocr.space  (free key available; good as a cheap OCR fallback)
generic_http  : ANY service that accepts a file upload and returns JSON containing text.
                Configure it in providers.json, no code:
                  options: url, auth_header, auth_prefix, upload_field, response_text_path,
                           extra_form, extra_headers, health_url
"""
from pathlib import Path

from ..G1a_errors import BadRequest
from . import G1g2_http_utils as http_utils
from .G1g1_base import Provider, ProviderResult, register_provider


def _dig(obj, path):
    """'ParsedResults.0.ParsedText' -> obj['ParsedResults'][0]['ParsedText']"""
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


@register_provider("ocr_space")
class OcrSpace(Provider):
    pools = {"ocr"}

    URL = "https://api.ocr.space/parse/image"

    def call(self, op, payload, api_key, timeout):
        r = http_utils.request("POST", self.options.get("url", self.URL), headers={"apikey": api_key},
                               files={"file": ("page.png", payload["image_png"], "image/png")},
                               data={"language": self.options.get("language", "eng"), "OCREngine": "2"},
                               timeout=timeout)
        j = r.json()
        if j.get("IsErroredOnProcessing"):
            raise BadRequest(str(j.get("ErrorMessage"))[:200])
        return ProviderResult({"text": "\n".join(p["ParsedText"] for p in j.get("ParsedResults", [])).strip()})

    def health_check(self, api_key, timeout):
        import io
        from PIL import Image
        buf = io.BytesIO()
        Image.new("L", (40, 20), 255).save(buf, "PNG")      # costs one request
        self.call("ocr_image", {"image_png": buf.getvalue()}, api_key, timeout)


@register_provider("generic_http")
class GenericHttp(Provider):
    pools = {"ocr", "document"}

    def _headers(self, key):
        h = dict(self.options.get("extra_headers", {}))
        if key:
            h[self.options.get("auth_header", "Authorization")] = self.options.get("auth_prefix", "Bearer ") + key
        return h

    def call(self, op, payload, api_key, timeout):
        if op == "ocr_image":
            name, blob = "page.png", payload["image_png"]
        else:
            name, blob = Path(payload["path"]).name, Path(payload["path"]).read_bytes()
        r = http_utils.request("POST", self.options["url"], headers=self._headers(api_key),
                               files={self.options.get("upload_field", "file"): (name, blob)},
                               data=self.options.get("extra_form"), timeout=timeout)
        try:
            text = str(_dig(r.json(), self.options["response_text_path"]))
        except (KeyError, IndexError, ValueError, TypeError) as err:
            raise BadRequest("unexpected response format") from err
        if op == "ocr_image":
            return ProviderResult({"text": text})
        return ProviderResult({"content": [{"location": "Document", "text": text}],
                               "_needs_finalize": True})

    def health_check(self, api_key, timeout):
        http_utils.request("GET", self.options.get("health_url", self.options["url"]),
                           headers=self._headers(api_key), timeout=timeout)
