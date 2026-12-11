"""A small Two Bit API client and four worked examples.

Usage:
    export TWO_BIT_API_KEY=<key>
    pip install requests
    python examples/twobit.py
"""
import os
import time

import requests

BASE = "https://api.twobit.ai/v1"
RETRY = {429, 500, 502, 503}


def call(method: str, path: str, **kwargs):
    """One request, retried on rate limits and server errors as the API asks."""
    headers = {"X-API-Key": os.environ["TWO_BIT_API_KEY"]}
    for attempt in range(5):
        resp = requests.request(method, f"{BASE}{path}", headers=headers, timeout=90, **kwargs)
        if resp.status_code not in RETRY:
            resp.raise_for_status()
            return resp.json()
        time.sleep(float(resp.headers.get("Retry-After", 2 ** attempt)))
    resp.raise_for_status()


def find_person(first: str, last: str, company_domain: str):
    """A person from a name and company, with work email and phone number when on record."""
    body = {"people": [{"firstName": first, "lastName": last, "companyDomain": company_domain}]}
    return call("POST", "/people/enrich/by-name", json=body)


def decision_makers(company_domain: str):
    """The senior people at a company who have a work email on record."""
    return call("POST", "/companies/decision-makers", json={"companyDomain": company_domain, "mustHave": ["workEmail"]})


def verify(emails: list[str]):
    """Deliverability verdicts for up to 20 addresses, returned in the same call."""
    return call("POST", "/emails/verify", params={"wait": "true"}, json={"emails": emails})


def live_profile(username: str):
    """The profile as it is right now ($0.10). Leave out `fresh` for the database record."""
    return call("GET", "/people/profile", params={"username": username, "fresh": "true"})


if __name__ == "__main__":
    print(find_person("Ada", "Lovelace", "acme.com"))
    print(decision_makers("acme.com"))
    print(verify(["ada@acme.com"]))
