"""Never let a secret reach logs, events or the dashboard."""
import hashlib
import logging
import re

KEY_PATTERNS = [re.compile(p) for p in (
    r"sk-[A-Za-z0-9_\-]{8,}", r"AIza[0-9A-Za-z_\-]{20,}", r"gsk_[A-Za-z0-9]{16,}",
    r"(?i)bearer\s+[A-Za-z0-9._\-]{12,}", r"(?i)(api[_-]?key|apikey|x-api-key)[\"'=:\s]+[A-Za-z0-9._\-]{12,}",
)]
_known = set()


def fingerprint(secret):
    """Short non-reversible id, safe to show: sha256(secret)[:10]."""
    return hashlib.sha256(secret.encode()).hexdigest()[:10]


def mask(secret):
    return "****" + secret[-4:] if len(secret) > 8 else "****"


def register_secret(secret):
    if secret and len(secret) >= 8:
        _known.add(secret)


def redact(text):
    text = str(text)
    for secret in _known:
        text = text.replace(secret, "[REDACTED]")
    for pattern in KEY_PATTERNS:
        text = pattern.sub("[REDACTED]", text)
    return text


class RedactingFilter(logging.Filter):
    def filter(self, record):
        record.msg = redact(record.getMessage())
        record.args = ()
        return True


def install_log_filter():
    logging.getLogger().addFilter(RedactingFilter())
    for handler in logging.getLogger().handlers:
        handler.addFilter(RedactingFilter())
