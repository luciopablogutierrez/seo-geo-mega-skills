"""Optional Google Search Console and GA4 enrichment (stdlib only).

Supports service-account JSON credentials (JWT RS256 signed with pure Python)
or a pre-fetched OAuth2 access token. Without credentials the functions fail
softly and the core audit keeps working.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Callable

GSC_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
GA4_SCOPE = "https://www.googleapis.com/auth/analytics.readonly"
DEFAULT_TOKEN_URI = "https://oauth2.googleapis.com/token"
GSC_API = "https://www.googleapis.com/webmasters/v3/sites/{site}/searchAnalytics/query"
GA4_API = "https://analyticsdata.googleapis.com/v1beta/properties/{property}:runReport"

Transport = Callable[[str, str, dict[str, str], bytes | None], tuple[int, bytes]]
_TOKEN_CACHE: dict[tuple[str, tuple[str, ...], str], tuple[str, float]] = {}


# ---------------------------------------------------------------------------
# HTTP transport (injectable for tests)
# ---------------------------------------------------------------------------
def _default_transport(method: str, url: str, headers: dict[str, str], data: bytes | None) -> tuple[int, bytes]:
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        body = exc.read() if exc.fp else b""
        return exc.code, body


def _request_json(
    method: str,
    url: str,
    *,
    headers: dict[str, str] | None = None,
    payload: dict[str, Any] | None = None,
    form: dict[str, str] | None = None,
    transport: Transport | None = None,
) -> dict[str, Any]:
    send = transport or _default_transport
    hdrs = {"User-Agent": "seo-geo-mega-skills/google-integrations", "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode("utf-8")
        hdrs["Content-Type"] = "application/x-www-form-urlencoded"
    status, body = send(method, url, hdrs, data)
    text = body.decode("utf-8", errors="replace") if body else ""
    try:
        parsed = json.loads(text) if text else {}
    except json.JSONDecodeError:
        parsed = {"raw": text}
    if status >= 400:
        message = parsed.get("error", {}).get("message") if isinstance(parsed.get("error"), dict) else parsed.get("error")
        raise RuntimeError(f"HTTP {status}: {message or text[:200]}")
    return parsed


# ---------------------------------------------------------------------------
# Minimal ASN.1 / RSA / JWT (RS256) with the standard library
# ---------------------------------------------------------------------------
class _DerReader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0

    def read(self) -> tuple[int, bytes]:
        if self.pos >= len(self.data):
            raise ValueError("Truncated DER data")
        tag = self.data[self.pos]
        self.pos += 1
        if self.pos >= len(self.data):
            raise ValueError("Truncated DER length")
        length = self.data[self.pos]
        self.pos += 1
        if length & 0x80:
            size = length & 0x7F
            if size == 0 or self.pos + size > len(self.data):
                raise ValueError("Unsupported DER length")
            length = int.from_bytes(self.data[self.pos:self.pos + size], "big")
            self.pos += size
        if self.pos + length > len(self.data):
            raise ValueError("Truncated DER value")
        value = self.data[self.pos:self.pos + length]
        self.pos += length
        return tag, value

    def children(self) -> list[tuple[int, bytes]]:
        items = []
        while self.pos < len(self.data):
            items.append(self.read())
        return items


def parse_rsa_private_key(pem: str) -> tuple[int, int]:
    """Return (modulus n, private exponent d) from a PKCS#1 or PKCS#8 PEM key."""
    lines = [line.strip() for line in pem.strip().splitlines() if line.strip() and not line.startswith("-----")]
    der = base64.b64decode("".join(lines))
    tag, outer = _DerReader(der).read()
    if tag != 0x30:
        raise ValueError("RSA key is not a DER sequence")
    children = _DerReader(outer).children()
    if not children:
        raise ValueError("Empty RSA key")
    if len(children) >= 3 and children[0][0] == 0x02 and children[1][0] == 0x30 and children[2][0] == 0x04:
        # PKCS#8: SEQUENCE { version INTEGER, algorithm SEQUENCE, privateKey OCTET STRING }
        inner_tag, inner = _DerReader(children[2][1]).read()
        if inner_tag != 0x30:
            raise ValueError("Unsupported PKCS#8 inner key")
        children = _DerReader(inner).children()
    ints: list[int] = []
    for tag, value in children:
        if tag == 0x02:
            ints.append(int.from_bytes(value, "big"))
    # RSAPrivateKey ::= version, n, e, d, ...
    if len(ints) < 4:
        raise ValueError("Unsupported RSA private key layout")
    return ints[1], ints[3]


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def rsa_sign_sha256(message: bytes, n: int, d: int) -> bytes:
    """RSASSA-PKCS1-v1_5 signature with SHA-256."""
    digest = hashlib.sha256(message).digest()
    digest_info_prefix = bytes.fromhex("3031300d060960864801650304020105000420")
    key_size = (n.bit_length() + 7) // 8
    padding_len = key_size - len(digest_info_prefix) - len(digest) - 3
    if padding_len < 8:
        raise ValueError("RSA key too small")
    em = b"\x00\x01" + b"\xff" * padding_len + b"\x00" + digest_info_prefix + digest
    signature = pow(int.from_bytes(em, "big"), d, n)
    return signature.to_bytes(key_size, "big")


def build_jwt(credentials: dict[str, Any], scopes: list[str], *, now: float | None = None, lifetime: int = 3600) -> str:
    """Create a signed service-account assertion JWT."""
    token_uri = credentials.get("token_uri") or DEFAULT_TOKEN_URI
    timestamp = int(now if now is not None else time.time())
    claims = {
        "iss": credentials["client_email"],
        "scope": " ".join(scopes),
        "aud": token_uri,
        "iat": timestamp,
        "exp": timestamp + lifetime,
    }
    header = {"alg": "RS256", "typ": "JWT"}
    header_b64 = _b64url(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    claims_b64 = _b64url(json.dumps(claims, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{header_b64}.{claims_b64}".encode("ascii")
    n, d = parse_rsa_private_key(credentials["private_key"])
    signature = rsa_sign_sha256(signing_input, n, d)
    return f"{header_b64}.{claims_b64}.{_b64url(signature)}"


def load_credentials(source: str | dict[str, Any] | None = None) -> dict[str, Any] | None:
    """Load Google service-account credentials from dict, path or env var."""
    if isinstance(source, dict):
        return source
    path = source or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not path:
        return None
    file_path = Path(path).expanduser()
    if not file_path.exists():
        raise FileNotFoundError(f"Google credentials not found: {file_path}")
    data = json.loads(file_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Google credentials JSON must be an object")
    return data


def get_access_token(
    credentials: dict[str, Any] | None,
    scopes: list[str],
    *,
    token: str | None = None,
    transport: Transport | None = None,
    now: float | None = None,
    use_cache: bool = True,
) -> str:
    """Return an OAuth2 access token using explicit token, env var or JWT exchange."""
    if token:
        return token
    if credentials and credentials.get("access_token"):
        return str(credentials["access_token"])
    if not credentials:
        env_token = os.environ.get("GOOGLE_ACCESS_TOKEN")
        if env_token:
            return env_token
        raise RuntimeError(
            "No Google credentials configured. Provide --google-credentials / "
            "GOOGLE_APPLICATION_CREDENTIALS, or --gsc-token / --ga4-token."
        )
    token_uri = credentials.get("token_uri") or DEFAULT_TOKEN_URI
    cache_key = (str(credentials.get("client_email", "")), tuple(scopes), token_uri)
    timestamp = now if now is not None else time.time()
    if use_cache and cache_key in _TOKEN_CACHE:
        cached_token, expires_at = _TOKEN_CACHE[cache_key]
        if expires_at - timestamp > 60:
            return cached_token
    assertion = build_jwt(credentials, scopes, now=timestamp)
    response = _request_json(
        "POST",
        token_uri,
        form={
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": assertion,
        },
        transport=transport,
    )
    access_token = response.get("access_token")
    if not access_token:
        raise RuntimeError("Google token endpoint did not return access_token")
    expires_in = int(response.get("expires_in", 3600))
    if use_cache:
        _TOKEN_CACHE[cache_key] = (access_token, timestamp + expires_in)
    return access_token


# ---------------------------------------------------------------------------
# Search Console
# ---------------------------------------------------------------------------
def _date_range(days: int, end: str | None = None, start: str | None = None) -> tuple[str, str]:
    end_date = date.fromisoformat(end) if end else date.today() - timedelta(days=2)
    start_date = date.fromisoformat(start) if start else end_date - timedelta(days=days - 1)
    return start_date.isoformat(), end_date.isoformat()


def fetch_gsc(
    site_url: str,
    *,
    credentials: str | dict[str, Any] | None = None,
    token: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    row_limit: int = 25,
    transport: Transport | None = None,
) -> dict[str, Any]:
    """Fetch Search Console top queries, top pages and totals for a site."""
    if not site_url:
        return {"ok": False, "error": "GSC site URL not provided"}
    start, end = _date_range(days, end_date, start_date)
    access_token = get_access_token(load_credentials(credentials), [GSC_SCOPE], token=token, transport=transport)
    url = GSC_API.format(site=urllib.parse.quote(site_url, safe=""))
    headers = {"Authorization": f"Bearer {access_token}"}

    def query(dimension: str) -> list[dict[str, Any]]:
        payload = {
            "startDate": start,
            "endDate": end,
            "dimensions": [dimension],
            "rowLimit": row_limit,
            "dataState": "final",
        }
        data = _request_json("POST", url, headers=headers, payload=payload, transport=transport)
        rows: list[dict[str, Any]] = []
        for row in data.get("rows", []):
            keys = row.get("keys") or [""]
            item: dict[str, Any] = {
                dimension: keys[0],
                "clicks": round(float(row.get("clicks", 0)), 2),
                "impressions": round(float(row.get("impressions", 0)), 2),
                "ctr": round(float(row.get("ctr", 0)), 4),
                "position": round(float(row.get("position", 0)), 1),
            }
            rows.append(item)
        return rows

    queries = query("query")
    pages = query("page")
    clicks = sum(row["clicks"] for row in queries)
    impressions = sum(row["impressions"] for row in queries)
    weighted_position = (
        sum(row["position"] * row["impressions"] for row in queries) / impressions if impressions else 0.0
    )
    return {
        "ok": True,
        "site_url": site_url,
        "period": {"start": start, "end": end},
        "totals": {
            "clicks": round(clicks, 2),
            "impressions": round(impressions, 2),
            "ctr": round(clicks / impressions, 4) if impressions else 0.0,
            "position": round(weighted_position, 1),
        },
        "top_queries": queries,
        "top_pages": pages,
    }


# ---------------------------------------------------------------------------
# GA4
# ---------------------------------------------------------------------------
def fetch_ga4(
    property_id: str,
    *,
    credentials: str | dict[str, Any] | None = None,
    token: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    days: int = 28,
    row_limit: int = 25,
    organic_only: bool = False,
    transport: Transport | None = None,
) -> dict[str, Any]:
    """Fetch GA4 sessions/users/pageviews totals and top pages."""
    if not property_id:
        return {"ok": False, "error": "GA4 property ID not provided"}
    prop = str(property_id).strip()
    if prop.startswith("properties/"):
        prop = prop.split("/", 1)[1]
    start, end = _date_range(days, end_date, start_date)
    access_token = get_access_token(load_credentials(credentials), [GA4_SCOPE], token=token, transport=transport)
    url = GA4_API.format(property=urllib.parse.quote(prop, safe=""))
    headers = {"Authorization": f"Bearer {access_token}"}
    date_ranges = [{"startDate": start, "endDate": end}]
    metric_names = ["sessions", "totalUsers", "screenPageViews"]
    metrics = [{"name": name} for name in metric_names]

    def run(dimensions: list[dict[str, Any]], limit: int | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {"dateRanges": date_ranges, "metrics": metrics}
        if dimensions:
            payload["dimensions"] = dimensions
        if limit:
            payload["limit"] = limit
        if organic_only:
            payload["dimensionFilter"] = {
                "filter": {
                    "fieldName": "sessionDefaultChannelGroup",
                    "stringFilter": {"matchType": "CONTAINS", "value": "Organic"},
                }
            }
        return _request_json("POST", url, headers=headers, payload=payload, transport=transport)

    totals_resp = run([])
    totals: dict[str, Any] = {name: 0 for name in metric_names}
    for row in totals_resp.get("rows", []):
        values = row.get("metricValues", [])
        for idx, name in enumerate(metric_names):
            if idx < len(values):
                raw = values[idx].get("value", "0")
                totals[name] = int(float(raw)) if float(raw).is_integer() else round(float(raw), 2)
    pages_resp = run([{"name": "pagePath"}], limit=row_limit)
    top_pages: list[dict[str, Any]] = []
    for row in pages_resp.get("rows", []):
        dims = row.get("dimensionValues", [])
        values = row.get("metricValues", [])
        entry: dict[str, Any] = {"page": dims[0].get("value", "") if dims else ""}
        labels = {"sessions": "sessions", "totalUsers": "users", "screenPageViews": "views"}
        for idx, name in enumerate(metric_names):
            if idx < len(values):
                raw = float(values[idx].get("value", "0"))
                entry[labels[name]] = int(raw) if raw.is_integer() else round(raw, 2)
        top_pages.append(entry)
    return {
        "ok": True,
        "property_id": prop,
        "period": {"start": start, "end": end},
        "totals": {
            "sessions": totals.get("sessions", 0),
            "users": totals.get("totalUsers", 0),
            "views": totals.get("screenPageViews", 0),
        },
        "top_pages": top_pages,
    }


def collect_integrations(
    *,
    gsc_site: str | None = None,
    ga4_property: str | None = None,
    credentials: str | dict[str, Any] | None = None,
    gsc_token: str | None = None,
    ga4_token: str | None = None,
    days: int = 28,
    transport: Transport | None = None,
) -> dict[str, Any]:
    """Collect GSC and/or GA4 data, returning soft errors per integration."""
    result: dict[str, Any] = {}
    if gsc_site:
        try:
            result["gsc"] = fetch_gsc(
                gsc_site,
                credentials=credentials,
                token=gsc_token,
                days=days,
                transport=transport,
            )
        except Exception as exc:  # noqa: BLE001
            result["gsc"] = {"ok": False, "error": str(exc), "site_url": gsc_site}
    if ga4_property:
        try:
            result["ga4"] = fetch_ga4(
                ga4_property,
                credentials=credentials,
                token=ga4_token,
                days=days,
                transport=transport,
            )
        except Exception as exc:  # noqa: BLE001
            result["ga4"] = {"ok": False, "error": str(exc), "property_id": ga4_property}
    return result
