import base64
import hashlib
import json

import pytest

from seo_geo_mega_skills import integrations
from seo_geo_mega_skills.integrations import (
    build_jwt,
    collect_integrations,
    fetch_ga4,
    fetch_gsc,
    get_access_token,
    parse_rsa_private_key,
    rsa_sign_sha256,
)

# Throwaway 1024-bit RSA keys generated only for tests (not a secret).
TEST_PKCS8 = """-----BEGIN PRIVATE KEY-----
MIICdgIBADANBgkqhkiG9w0BAQEFAASCAmAwggJcAgEAAoGBANhtBDj7ITXgxdFQ
VWo9yMnZfmJgnOxeuif2iPx8VClBevupeItpJ567hAO4/Kt+p009UB2+2nP77UeY
lBlDE1135fYBx9H6EUYQijnYgqBhBUUjE9atF0qVirczihEzciRL0uwKomzH6vgi
bEEKhjGyN4egncazQN82V4gg8S4NAgMBAAECgYBnBs6ByZqvqUbCM7nVj3/sButR
LajGJPn9WDEx8IWn9hHzh2NpCi/gMmfP1doCUZKXBF8FKfuYRw9Xi9zEgdfPQM4K
iDFdfyOnnTHqL5fWSpsQTgTEOSSkrc07wJqP/LOxxQ3L+xum4m9jIWqHtjGUACNq
oetTHp/b3h1mvDaBgQJBAO0Zui15E22zi+Qft020b0zrwbx/vIITbZfHuMePW43y
ijqP7utdH4sr3Mb8BZFYiCnKeiQF7qKPpsIpzLfKwB0CQQDprWb9OMneMyqiGvxe
DTZLLmnwGLQfjYoHR+3ZA3OyCg9m8tw5+ZR6YpmR6QsJovPHrhFl5YsDuCRd2U4p
8KKxAkBaT7llxr+KwqAfZaFJnNfkQczKwxEHruTIso+Em+twtxjF07tatV7lgPCY
brikM0eyO2iovgW2r+cCAC/1NepVAkAczJctzCrs7KdrdSH3QW+Ykm7R/WltnhcN
0KqanVdL8Pt296V2q7DF6JL+rZcDqAadbHGOelzIp5Ar1NVSS+rxAkEAu5fZbEzb
h9oPykrWmMuVLjIvJGw4UWFWEOGkDX5WRS27GqFE+v8UARNQxK09STvRGjEN2MuA
4qdoHC8O4VMOkw==
-----END PRIVATE KEY-----"""

TEST_PKCS1 = """-----BEGIN RSA PRIVATE KEY-----
MIICXAIBAAKBgQDYbQQ4+yE14MXRUFVqPcjJ2X5iYJzsXron9oj8fFQpQXr7qXiL
aSeeu4QDuPyrfqdNPVAdvtpz++1HmJQZQxNdd+X2AcfR+hFGEIo52IKgYQVFIxPW
rRdKlYq3M4oRM3IkS9LsCqJsx+r4ImxBCoYxsjeHoJ3Gs0DfNleIIPEuDQIDAQAB
AoGAZwbOgcmar6lGwjO51Y9/7AbrUS2oxiT5/VgxMfCFp/YR84djaQov4DJnz9Xa
AlGSlwRfBSn7mEcPV4vcxIHXz0DOCogxXX8jp50x6i+X1kqbEE4ExDkkpK3NO8Ca
j/yzscUNy/sbpuJvYyFqh7YxlAAjaqHrUx6f294dZrw2gYECQQDtGboteRNts4vk
H7dNtG9M68G8f7yCE22Xx7jHj1uN8oo6j+7rXR+LK9zG/AWRWIgpynokBe6ij6bC
Kcy3ysAdAkEA6a1m/TjJ3jMqohr8Xg02Sy5p8Bi0H42KB0ft2QNzsgoPZvLcOfmU
emKZkekLCaLzx64RZeWLA7gkXdlOKfCisQJAWk+5Zca/isKgH2WhSZzX5EHMysMR
B67kyLKPhJvrcLcYxdO7WrVe5YDwmG64pDNHsjtoqL4Ftq/nAgAv9TXqVQJAHMyX
Lcwq7Oyna3Uh90FvmJJu0f1pbZ4XDdCqmp1XS/D7dveldquwxeiS/q2XA6gGnWxx
jnpcyKeQK9TVUkvq8QJBALuX2WxM24faD8pK1pjLlS4yLyRsOFFhVhDhpA1+VkUt
uxqhRPr/FAETUMStPUk70RoxDdjLgOKnaBwvDuFTDpM=
-----END RSA PRIVATE KEY-----"""

SERVICE_ACCOUNT = {
    "type": "service_account",
    "client_email": "test@example.iam.gserviceaccount.com",
    "private_key": TEST_PKCS8,
    "token_uri": "https://oauth2.googleapis.com/token",
}


def _decode_segment(segment: str) -> dict:
    padded = segment + "=" * (-len(segment) % 4)
    return json.loads(base64.urlsafe_b64decode(padded))


def test_parse_rsa_keys_pkcs8_and_pkcs1_match():
    n8, d8 = parse_rsa_private_key(TEST_PKCS8)
    n1, d1 = parse_rsa_private_key(TEST_PKCS1)
    assert n8 == n1
    assert d8 == d1
    assert n8.bit_length() == 1024


def test_rsa_sign_sha256_is_verifiable():
    n, d = parse_rsa_private_key(TEST_PKCS8)
    message = b"hello model-agnostic world"
    signature = rsa_sign_sha256(message, n, d)
    assert len(signature) == 128
    # Verify PKCS#1 v1.5 with public exponent e=65537 (openssl default).
    verified = pow(int.from_bytes(signature, "big"), 65537, n).to_bytes(128, "big")
    digest = hashlib.sha256(message).digest()
    prefix = bytes.fromhex("3031300d060960864801650304020105000420")
    expected = b"\x00\x01" + b"\xff" * (128 - 3 - len(prefix) - len(digest)) + b"\x00" + prefix + digest
    assert verified == expected


def test_build_jwt_claims_and_signature():
    token = build_jwt(SERVICE_ACCOUNT, [integrations.GSC_SCOPE], now=1_700_000_000)
    header_b64, claims_b64, sig_b64 = token.split(".")
    header = _decode_segment(header_b64)
    claims = _decode_segment(claims_b64)
    assert header == {"alg": "RS256", "typ": "JWT"}
    assert claims["iss"] == SERVICE_ACCOUNT["client_email"]
    assert claims["scope"] == integrations.GSC_SCOPE
    assert claims["aud"] == SERVICE_ACCOUNT["token_uri"]
    assert claims["iat"] == 1_700_000_000
    assert claims["exp"] == 1_700_003_600
    n, _ = parse_rsa_private_key(TEST_PKCS8)
    sig = base64.urlsafe_b64decode(sig_b64 + "=" * (-len(sig_b64) % 4))
    verified = pow(int.from_bytes(sig, "big"), 65537, n).to_bytes(128, "big")
    digest = hashlib.sha256(f"{header_b64}.{claims_b64}".encode("ascii")).digest()
    prefix = bytes.fromhex("3031300d060960864801650304020105000420")
    assert verified.endswith(prefix + digest)
    assert verified.startswith(b"\x00\x01\xff")


def test_get_access_token_caches_and_uses_transport():
    integrations._TOKEN_CACHE.clear()
    calls = []

    def transport(method, url, headers, data):
        calls.append((method, url, data))
        return 200, json.dumps({"access_token": "tok-123", "expires_in": 3600}).encode()

    token = get_access_token(SERVICE_ACCOUNT, [integrations.GSC_SCOPE], transport=transport, now=1000)
    assert token == "tok-123"
    assert len(calls) == 1
    assert calls[0][0] == "POST"
    assert b"grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer" in calls[0][2]
    # Cached within expiry.
    assert get_access_token(SERVICE_ACCOUNT, [integrations.GSC_SCOPE], transport=transport, now=1200) == "tok-123"
    assert len(calls) == 1
    # Expired triggers refresh.
    assert get_access_token(SERVICE_ACCOUNT, [integrations.GSC_SCOPE], transport=transport, now=5000) == "tok-123"
    assert len(calls) == 2


def test_get_access_token_explicit_and_missing():
    assert get_access_token(None, [integrations.GSC_SCOPE], token="explicit") == "explicit"
    integrations._TOKEN_CACHE.clear()
    with pytest.raises(RuntimeError):
        get_access_token(None, [integrations.GSC_SCOPE])


def test_fetch_gsc_and_ga4_with_mocked_transport():
    requests_seen = []

    def transport(method, url, headers, data):
        body = json.loads(data.decode()) if data else {}
        requests_seen.append((url, headers.get("Authorization"), body))
        if "searchAnalytics/query" in url:
            dim = body["dimensions"][0]
            if dim == "query":
                rows = [
                    {"keys": ["seo barcelona"], "clicks": 10, "impressions": 100, "ctr": 0.1, "position": 4.0},
                    {"keys": ["geo audit"], "clicks": 5, "impressions": 50, "ctr": 0.1, "position": 8.0},
                ]
            else:
                rows = [{"keys": ["https://example.com/"], "clicks": 15, "impressions": 150, "ctr": 0.1, "position": 6.0}]
            return 200, json.dumps({"rows": rows}).encode()
        if "runReport" in url:
            if body.get("dimensions") == [{"name": "pagePath"}]:
                return 200, json.dumps({"rows": [
                    {"dimensionValues": [{"value": "/"}], "metricValues": [{"value": "40"}, {"value": "30"}, {"value": "90"}]}
                ]}).encode()
            return 200, json.dumps({"rows": [{"metricValues": [{"value": "120"}, {"value": "95"}, {"value": "300"}]}]}).encode()
        raise AssertionError(f"unexpected url {url}")

    gsc = fetch_gsc("sc-domain:example.com", token="tok", start_date="2026-01-01", end_date="2026-01-28", transport=transport)
    assert gsc["ok"] is True
    assert gsc["totals"]["clicks"] == 15
    assert gsc["totals"]["impressions"] == 150
    assert gsc["totals"]["ctr"] == pytest.approx(0.1)
    assert gsc["totals"]["position"] == pytest.approx(5.3, abs=0.01)
    assert gsc["top_queries"][0]["query"] == "seo barcelona"
    assert gsc["top_pages"][0]["page"] == "https://example.com/"
    assert gsc["period"] == {"start": "2026-01-01", "end": "2026-01-28"}
    assert all(auth == "Bearer tok" for _, auth, _ in requests_seen)

    ga4 = fetch_ga4("properties/123456", token="tok4", start_date="2026-01-01", end_date="2026-01-28", transport=transport)
    assert ga4["ok"] is True
    assert ga4["property_id"] == "123456"
    assert ga4["totals"] == {"sessions": 120, "users": 95, "views": 300}
    assert ga4["top_pages"] == [{"page": "/", "sessions": 40, "users": 30, "views": 90}]


def test_missing_site_or_property_returns_soft_error():
    assert fetch_gsc("", token="x")["ok"] is False
    assert fetch_ga4("", token="x")["ok"] is False


def test_collect_integrations_soft_errors(monkeypatch):
    integrations._TOKEN_CACHE.clear()
    result = collect_integrations(gsc_site="sc-domain:example.com", ga4_property="123")
    assert result["gsc"]["ok"] is False
    assert "No Google credentials" in result["gsc"]["error"]
    assert result["ga4"]["ok"] is False
    assert collect_integrations() == {}
