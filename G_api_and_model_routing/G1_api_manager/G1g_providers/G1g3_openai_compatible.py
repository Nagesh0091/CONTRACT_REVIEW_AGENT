"""Works with OpenAI and every service that copies its API: Groq, Together, OpenRouter,
Mistral, DeepSeek, Fireworks, vLLM, LM Studio ... Only base_url and model names change."""
from . import G1g2_http_utils as http_utils
from .G1g1_base import Provider, ProviderResult, register_provider


@register_provider("openai_compatible")
class OpenAICompatible(Provider):
    pools = {"llm", "embeddings"}

    def _headers(self, key):
        return {"Authorization": f"Bearer {key}", **self.options.get("extra_headers", {})}

    def _url(self, path):
        return self.options.get("base_url", "https://api.openai.com/v1").rstrip("/") + path

    def call(self, op, payload, api_key, timeout):
        if op == "chat":
            messages = list(payload["messages"])
            if payload.get("system"):
                messages.insert(0, {"role": "system", "content": payload["system"]})
            body = {"model": payload.get("model") or self.options["chat_model"], "messages": messages,
                    "max_tokens": payload.get("max_tokens", 800),
                    "temperature": payload.get("temperature", 0)}
            if payload.get("json_mode"):
                body["response_format"] = {"type": "json_object"}
            r = http_utils.request("POST", self._url("/chat/completions"), headers=self._headers(api_key),
                                   json=body, timeout=timeout)
            j = r.json()
            u = j.get("usage", {})
            return ProviderResult({"text": j["choices"][0]["message"]["content"], "model": j.get("model")},
                                  u.get("prompt_tokens", 0), u.get("completion_tokens", 0),
                                  http_utils.remaining_meta(r.headers))
        if op == "embed":
            body = {"model": self.options["embedding_model"], "input": payload["texts"]}
            r = http_utils.request("POST", self._url("/embeddings"), headers=self._headers(api_key),
                                   json=body, timeout=timeout)
            j = r.json()
            return ProviderResult({"vectors": [d["embedding"] for d in sorted(j["data"], key=lambda d: d["index"])],
                                   "model": self.options["embedding_model"]},
                                  j.get("usage", {}).get("prompt_tokens", 0), 0, http_utils.remaining_meta(r.headers))
        raise ValueError(op)

    def health_check(self, api_key, timeout):
        http_utils.request("GET", self._url("/models"), headers=self._headers(api_key), timeout=timeout)
