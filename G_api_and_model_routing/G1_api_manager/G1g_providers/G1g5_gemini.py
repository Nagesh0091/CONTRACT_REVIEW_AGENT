from . import G1g2_http_utils as http_utils
from .G1g1_base import Provider, ProviderResult, register_provider

BASE = "https://generativelanguage.googleapis.com/v1beta"


@register_provider("gemini")
class Gemini(Provider):
    pools = {"llm", "embeddings"}

    def _headers(self, key):
        return {"x-goog-api-key": key, "content-type": "application/json"}

    def call(self, op, payload, api_key, timeout):
        base = self.options.get("base_url", BASE).rstrip("/")
        if op == "chat":
            model = payload.get("model") or self.options["chat_model"]
            contents = [{"role": "model" if m["role"] == "assistant" else "user",
                         "parts": [{"text": m["content"]}]} for m in payload["messages"]]
            cfg = {"maxOutputTokens": payload.get("max_tokens", 800), "temperature": payload.get("temperature", 0)}
            if payload.get("json_mode"):
                cfg["responseMimeType"] = "application/json"
            body = {"contents": contents, "generationConfig": cfg}
            if payload.get("system"):
                body["systemInstruction"] = {"parts": [{"text": payload["system"]}]}
            r = http_utils.request("POST", f"{base}/models/{model}:generateContent",
                                   headers=self._headers(api_key), json=body, timeout=timeout)
            j = r.json()
            parts = j["candidates"][0]["content"]["parts"]
            u = j.get("usageMetadata", {})
            return ProviderResult({"text": "".join(p.get("text", "") for p in parts), "model": model},
                                  u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0))
        if op == "embed":
            model = self.options["embedding_model"]
            body = {"requests": [{"model": f"models/{model}", "content": {"parts": [{"text": t}]}}
                                 for t in payload["texts"]]}
            r = http_utils.request("POST", f"{base}/models/{model}:batchEmbedContents",
                                   headers=self._headers(api_key), json=body, timeout=timeout)
            return ProviderResult({"vectors": [e["values"] for e in r.json()["embeddings"]], "model": model})
        raise ValueError(op)

    def health_check(self, api_key, timeout):
        http_utils.request("GET", f"{self.options.get('base_url', BASE).rstrip('/')}/models",
                           headers=self._headers(api_key), timeout=timeout)
