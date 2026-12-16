"""Deterministic JSON canonicalization (RFC 8785 JCS subset) and SHA-256/HMAC helpers."""
import hashlib
import hmac
import math
from typing import Any


def _canonical_number(val: float) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, int):
        return str(val)
    if not math.isfinite(val):
        raise ValueError(f"Non-finite float cannot be canonicalized under JCS: {val!r}")
    if val == 0.0:
        return "0"
    if val.is_integer() and abs(val) < 1e16:
        return str(int(val))
    return repr(float(val))


def _escape_str(s: str) -> str:
    out = ['"']
    for ch in s:
        code = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\b":
            out.append("\\b")
        elif ch == "\f":
            out.append("\\f")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif code < 0x20:
            out.append(f"\\u{code:04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _utf16_key(s: str) -> bytes:
    return s.encode("utf-16-be")


def canonical_json(obj: Any) -> str:
    """Serialize Python data to canonical JSON matching RFC 8785 key ordering & number rules."""
    if obj is None:
        return "null"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        return _canonical_number(obj)
    if isinstance(obj, str):
        return _escape_str(obj)
    if isinstance(obj, (list, tuple)):
        return "[" + ",".join(canonical_json(x) for x in obj) + "]"
    if isinstance(obj, dict):
        items = sorted(obj.items(), key=lambda kv: _utf16_key(str(kv[0])))
        return "{" + ",".join(f"{_escape_str(str(k))}:{canonical_json(v)}" for k, v in items) + "}"
    raise TypeError(f"Unsupported type for canonical JSON: {type(obj).__name__}")


def jcs_sha256(obj: Any, hex_len: int = 64) -> str:
    """Compute SHA-256 hex digest over RFC 8785 canonical JSON."""
    raw = canonical_json(obj).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:hex_len]


def sign_hmac(obj: Any, secret_key: bytes, hex_len: int = 32) -> str:
    """Compute HMAC-SHA256 over canonical JSON representation of obj."""
    if isinstance(secret_key, str):
        secret_key = secret_key.encode("utf-8")
    raw = canonical_json(obj).encode("utf-8")
    return hmac.new(secret_key, raw, hashlib.sha256).hexdigest()[:hex_len]


def verify_hmac(obj: Any, signature: str, secret_key: bytes, hex_len: int = 32) -> bool:
    """Constant-time verification of canonical JSON HMAC-SHA256."""
    if not isinstance(signature, str) or len(signature) != hex_len:
        return False
    expected = sign_hmac(obj, secret_key, hex_len=hex_len)
    return hmac.compare_digest(expected, signature)
