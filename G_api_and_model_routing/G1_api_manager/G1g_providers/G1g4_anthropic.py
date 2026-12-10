from . import G1g2_http_utils as http_utils
from .G1g1_base import Provider, ProviderResult, register_provider


@register_provider("anthropic")
class Anthropic(Provider):
    pools = {"llm"}

    def _headers(self, key):
        return {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}

    def _url(self, path):
        return self.options.get("base_url", "https://api.anthropic.com").rstrip("/") + path

    def call(self, op, payload, api_key, timeout):
        body = {"model": payload.get("model") or self.options["chat_model"],
                "max_tokens": payload.get("max_tokens", 800),
                "temperature": payload.get("temperature", 0),
                "messages": payload["messages"]}
        system = payload.get("system")
        if payload.get("json_mode"):
            system = (system or "") + "\nReply with a single valid JSON object and nothing else."
        if system:
            body["system"] = system
        r = http_utils.request("POST", self._url("/v1/messages"), headers=self._headers(api_key),
                               json=body, timeout=timeout)
        j = r.json()
        text = "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text")
        u = j.get("usage", {})
        return ProviderResult({"text": text, "model": j.get("model")}, u.get("input_tokens", 0),
                              u.get("output_tokens", 0), http_utils.remaining_meta(r.headers))

    def health_check(self, api_key, timeout):
        http_utils.request("GET", self._url("/v1/models"), headers=self._headers(api_key), timeout=timeout)
