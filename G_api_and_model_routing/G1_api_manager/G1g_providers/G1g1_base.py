"""Provider contract. To add a provider, create one class and register it:

    from .base import Provider, ProviderResult, register_provider

    @register_provider("my_service")
    class MyService(Provider):
        pools = {"llm"}                       # which pools it can serve
        def call(self, op, payload, api_key, timeout): ...   # return ProviderResult
        def health_check(self, api_key, timeout): ...        # raise ApiError subclasses if unhealthy

then add an entry with  "type": "my_service"  to config/providers.json. Nothing else changes.
Operations per pool:  llm: chat | embeddings: embed | ocr: ocr_image | document: parse
"""
import importlib
import pkgutil
from dataclasses import dataclass, field
from typing import Any

POOL_OPS = {"llm": "chat", "embeddings": "embed", "ocr": "ocr_image", "document": "parse"}
PROVIDER_TYPES = {}


@dataclass
class ProviderResult:
    data: Any
    tokens_in: int = 0
    tokens_out: int = 0
    meta: dict = field(default_factory=dict)      # e.g. {"remaining": "42"} from rate-limit headers


class Provider:
    type_name = ""
    pools = set()
    requires_key = True

    def __init__(self, spec):
        self.spec, self.name, self.options = spec, spec.name, spec.options

    def call(self, op, payload, api_key, timeout):
        raise NotImplementedError

    def health_check(self, api_key, timeout):
        raise NotImplementedError


def register_provider(type_name):
    def wrap(cls):
        cls.type_name = type_name
        PROVIDER_TYPES[type_name] = cls
        return cls
    return wrap


def load_builtin_providers(extra_modules=()):
    from . import __path__ as pkg_path
    for mod in pkgutil.iter_modules(pkg_path):
        if mod.name not in ("G1g1_base", "G1g2_http_utils"):
            importlib.import_module(f"{__package__}.{mod.name}")
    for name in extra_modules:                      # your own provider modules
        importlib.import_module(name)
    return PROVIDER_TYPES
