"""Synchronous Two Bit client. Each method issues a single request."""
import json
import os
import re
from http.client import HTTPSConnection
from urllib.parse import urlencode


class TwoBitError(Exception):
    def __init__(self, status, body, headers):
        self.status = status
        self.body = body
        self.retry_after = headers.get("Retry-After")
        self.trace_id = headers.get("X-Trace-Id")
        super().__init__(f"Two Bit API returned HTTP {status}")


class TwoBit:
    def __init__(self, api_key: str | None = None, *, timeout: float = 90):
        self._key = api_key or os.environ.get("TWO_BIT_API_KEY")
        if not self._key:
            raise ValueError("Set TWO_BIT_API_KEY or supply an API key")
        self.timeout = timeout

    def request(self, method: str, path: str, *, query=None, body=None):
        """Use a public API path including /v1. CSV responses are returned as bytes."""
        if method not in ("GET", "POST") or not re.fullmatch(r"/(?:health|v1/[a-zA-Z0-9_/-]+)", path):
            raise ValueError("Expected GET or POST and a Two Bit path")
        if body is not None and method == "GET":
            raise ValueError("Pass GET parameters as query")
        params = {k: str(v).lower() if isinstance(v, bool) else v
                  for k, v in (query or {}).items() if v is not None}
        if params:
            path += "?" + urlencode(params, doseq=True)
        conn = HTTPSConnection("api.twobit.ai", timeout=self.timeout)
        try:
            payload = None if body is None else json.dumps(body).encode()
            conn.request(method, path, payload, {"X-API-Key": self._key, "Content-Type": "application/json"})
            response = conn.getresponse()
            raw = response.read()
            success = 200 <= response.status < 300
            result = raw
            if "json" in response.getheader("Content-Type", "").lower() and raw:
                try:
                    result = json.loads(raw)
                except ValueError:
                    if success:
                        raise
            if not success:
                raise TwoBitError(response.status, result, response.headers)
            return result
        finally:
            conn.close()

    def check_key(self):
        return self.request("GET", "/health")

    def profile(self, username: str, *, fresh: bool = False):
        if not isinstance(fresh, bool):
            raise TypeError("fresh must be a boolean")
        return self.request("GET", "/v1/people/profile", query={"username": username, "fresh": fresh})

    def company(self, domain: str):
        return self.request("GET", "/v1/companies/details", query={"domain": domain})

    def search_people(self, filters: dict):
        return self.request("POST", "/v1/people/search", body=filters)

    def search_companies(self, filters: dict):
        return self.request("POST", "/v1/companies/search", body=filters)

    def search_jobs(self, filters: dict):
        return self.request("POST", "/v1/jobs/search", body=filters)

    def enrich_by_name(self, people: list[dict]):
        return self.request("POST", "/v1/people/enrich/by-name", body={"people": people})

    def verify_emails(self, emails: list[str]):
        return self.request("POST", "/v1/emails/verify", query={"wait": True}, body={"emails": emails})
