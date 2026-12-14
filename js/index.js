export class TwoBitError extends Error {
  constructor(response, body) {
    super(`Two Bit API returned HTTP ${response.status}`);
    this.status = response.status;
    this.body = body;
    this.retryAfter = response.headers.get("retry-after");
    this.traceId = response.headers.get("x-trace-id");
  }
}

export class TwoBit {
  #key;
  #timeout;
  constructor(apiKey = process.env.TWO_BIT_API_KEY, timeoutMs = 90000) {
    if (!apiKey) throw new Error("Set TWO_BIT_API_KEY or supply an API key");
    this.#key = apiKey;
    this.#timeout = timeoutMs;
  }

  async request(method, path, {query = {}, body} = {}) {
    if (!["GET", "POST"].includes(method) || !/^\/(health|v1\/[a-zA-Z0-9_/-]+)$/.test(path)) {
      throw new Error("Expected GET or POST and a Two Bit path");
    }
    const url = new URL(path, "https://api.twobit.ai");
    for (const [name, value] of Object.entries(query)) {
      if (value != null) url.searchParams.set(name, String(value));
    }
    const response = await fetch(url, {
      method, redirect: "error", signal: AbortSignal.timeout(this.#timeout),
      headers: {"X-API-Key": this.#key, "Content-Type": "application/json"},
      body: JSON.stringify(body),
    });
    if (!response.ok) {
      let data = await response.text();
      try { data = JSON.parse(data); } catch { /* Preserve plain text errors. */ }
      throw new TwoBitError(response, data);
    }
    return response.headers.get("content-type")?.includes("json")
      ? response.json() : new Uint8Array(await response.arrayBuffer());
  }

  checkKey() { return this.request("GET", "/health"); }
  profile(username, {fresh = false} = {}) {
    if (typeof fresh !== "boolean") throw new TypeError("fresh must be a boolean");
    return this.request("GET", "/v1/people/profile", {query: {username, fresh}});
  }
  company(domain) { return this.request("GET", "/v1/companies/details", {query: {domain}}); }
  searchPeople(body) { return this.request("POST", "/v1/people/search", {body}); }
  searchCompanies(body) { return this.request("POST", "/v1/companies/search", {body}); }
  searchJobs(body) { return this.request("POST", "/v1/jobs/search", {body}); }
  enrichByName(people) { return this.request("POST", "/v1/people/enrich/by-name", {body: {people}}); }
  verifyEmails(emails) { return this.request("POST", "/v1/emails/verify", {query: {wait: true}, body: {emails}}); }
}
