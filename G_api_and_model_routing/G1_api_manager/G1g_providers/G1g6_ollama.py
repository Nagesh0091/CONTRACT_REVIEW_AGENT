"""Offline / on-premise models served by Ollama. No API key, no quota. The mentor prefers this
setup; it is also the natural last-resort fallback when every cloud provider is down."""
from . import G1g2_http_utils as http_utils
from .G1g1_base import Provider, ProviderResult, register_provider


@register_provider("ollama")
class Ollama(Provider):
    pools = {"llm", "embeddings"}
    requires_key = False

    def _url(self, path):
        return self.options.get("base_url", "http://localhost:11434").rstrip("/") + path

    def call(self, op, payload, api_key, timeout):
        if op == "chat":
            messages = list(payload["messages"])
            if payload.get("system"):
                messages.insert(0, {"role": "system", "content": payload["system"]})
            body = {"model": payload.get("model") or self.options["chat_model"], "messages": messages,
                    "stream": False,
                    "options": {"temperature": payload.get("temperature", 0),
                                "num_predict": payload.get("max_tokens", 800)}}
            if payload.get("json_mode"):
                body["format"] = "json"
            j = http_utils.request("POST", self._url("/api/chat"), json=body, timeout=timeout).json()
            return ProviderResult({"text": j["message"]["content"], "model": j.get("model")},
                                  j.get("prompt_eval_count", 0), j.get("eval_count", 0))
        if op == "embed":
            body = {"model": self.options["embedding_model"], "input": payload["texts"]}
            j = http_utils.request("POST", self._url("/api/embed"), json=body, timeout=timeout).json()
            return ProviderResult({"vectors": j["embeddings"], "model": self.options["embedding_model"]})
        raise ValueError(op)

    def health_check(self, api_key, timeout):
        http_utils.request("GET", self._url("/api/tags"), timeout=timeout)
