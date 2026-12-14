import test from "node:test";
import assert from "node:assert/strict";
import { TwoBit, TwoBitError } from "twobit-api";

const client = new TwoBit("dummy");
test("profile and search use explicit credentials and database by default", async t => {
  const call = t.mock.method(globalThis, "fetch", async () => Response.json({data: {}}));
  assert.deepEqual(await client.profile("a+b"), {data: {}});
  const [url, opts] = call.mock.calls[0].arguments;
  assert.equal(url.href, "https://api.twobit.ai/v1/people/profile?username=a%2Bb&fresh=false");
  assert.equal(opts.headers["X-API-Key"], "dummy");
  assert.equal(opts.redirect, "error");
  await client.searchPeople({limit: 1});
  const [target, post] = call.mock.calls[1].arguments;
  assert.equal(target.pathname, "/v1/people/search");
  assert.equal(post.method, "POST");
  assert.deepEqual(JSON.parse(post.body), {limit: 1});
});

test("CSV bytes, retry metadata, no retries", async t => {
  const call = t.mock.method(globalThis, "fetch", async () => new Response("id,name"));
  const csv = await client.request("GET", "/v1/people/exports/1/file");
  assert.equal(new TextDecoder().decode(csv), "id,name");
  call.mock.mockImplementation(async () => Response.json({code:"RATE_LIMITED"}, {status:429,headers:{"Retry-After":"5"}}));
  await assert.rejects(client.checkKey(), e => e instanceof TwoBitError && e.status === 429 && e.retryAfter === "5");
  assert.equal(call.mock.callCount(), 2);
});

test("reject invalid options before sending", async () => {
  await assert.rejects(client.request("GET", "//example.org"));
  assert.throws(() => client.profile("a", {fresh:"false"}));
});
