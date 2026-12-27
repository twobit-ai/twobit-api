# Two Bit API

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/twobit-ai-mcp-4de82604/badge.svg)](https://www.tensorblock.co/mcp/servers/twobit-ai-mcp-4de82604)

Two Bit is a B2B data API for people and company data: search 800M+ people and 100M+ companies, enrich contacts with work emails and phone numbers, verify emails, and pull live profiles on demand.

This repository contains the official Python and TypeScript clients, 58 public API operations, workflow examples and the MCP server setup. The full reference is at [twobit.ai/docs](https://twobit.ai/docs).

| | |
|---|---|
| Base URL | `https://api.twobit.ai/v1` |
| Authentication | `X-API-Key` header |
| Free plan | 100 credits on sign-up, no card |
| Pro | $129/month for solopreneurs and small teams: unlimited database search, enrichment, contact data, email verification and exports (fair use: 5 non-live requests a minute) |
| Enterprise | $399/month: everything in Pro plus live fetches at no extra charge, up to 1 per minute |
| A profile with work email and phone number | 1 credit ($0.10) on Free, included in Pro and Enterprise |
| Live pull at request time | `fresh=true`, $0.10 on Free and Pro, included in Enterprise |
| MCP server | `https://api.twobit.ai/mcp`, registry name `ai.twobit/twobit` |
| OpenAPI | [`openapi.json`](openapi.json) (OpenAPI 3.1) |

## Python and TypeScript clients

Set `TWO_BIT_API_KEY` in your server environment. Both clients send one request per call and never retry automatically. The account check is free. A database company lookup uses one credit on Free and is included on Pro and Enterprise.

### Python 3.10+

```sh
python -m pip install "twobit-api @ git+https://github.com/twobit-ai/twobit-api.git@v0.1.0"
```

```python
from twobit_api import TwoBit
client = TwoBit()
print(client.check_key())
print(client.company("microsoft.com"))
```

### Node.js 20+ with TypeScript or JavaScript (ES modules)

```sh
npm install github:twobit-ai/twobit-api#v0.1.0
```

```ts
import { TwoBit } from "twobit-api";
const client = new TwoBit();
console.log(await client.checkKey());
console.log(await client.company("microsoft.com"));
```

| Task | Python | TypeScript |
|---|---|---|
| Look up a profile | `profile(username)` | `profile(username)` |
| Match names to employers | `enrich_by_name(people)` | `enrichByName(people)` |
| Search people | `search_people(filters)` | `searchPeople(filters)` |
| Search companies | `search_companies(filters)` | `searchCompanies(filters)` |
| Search openings | `search_jobs(filters)` | `searchJobs(filters)` |
| Verify addresses | `verify_emails(emails)` | `verifyEmails(emails)` |

For a live profile, use `profile(username, fresh=True)` in Python or `profile(username, {fresh: true})` in TypeScript. Each successful live profile costs $0.10. Other operations use the exact path from the [API reference](https://twobit.ai/docs), for example `client.request("GET", "/v1/people/fields")`. Pass `query` and `body` as keyword arguments in Python or as properties of the third argument in TypeScript. CSV downloads return bytes. Catch `TwoBitError` for HTTP errors and check `status`, `body` and `retry_after` (Node uses `retryAfter`).

## Workflow examples

- **LangChain** — install `langchain-core` alongside the Python client. Pass [company_by_domain](examples/langchain_company.py) to your agent or run `company_by_domain.invoke({"domain": "microsoft.com"})`. [Tool documentation](https://docs.langchain.com/oss/python/langchain/tools)
- **n8n** — import [the workflow JSON](examples/n8n-company.json). Open **Look up company**, select a Header Auth credential with name `X-API-Key` and your key as the value, edit the domain and run manually. The file contains no credentials. [HTTP Request documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/)

## Quickstart

1. [Sign up](https://twobit.ai/signup) and create a key in the dashboard.
2. Export it: `export TWO_BIT_API_KEY=<key>`
3. Make a request:

```bash
# Find a person from a name and company, with work email and phone number
curl -s -X POST "https://api.twobit.ai/v1/people/enrich/by-name" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"people": [{"firstName": "Ada", "lastName": "Lovelace", "companyDomain": "acme.com"}]}'
```

More in [`examples/`](examples): people search, enrichment, decision makers, email verification, live pulls and job postings, in curl and Python.

## MCP server

Every endpoint is a tool on a Streamable HTTP MCP server. It takes the same key and spends the same credits as the REST API.

In Claude Code:

```bash
claude mcp add --transport http twobit https://api.twobit.ai/mcp --header "X-API-Key: <key>"
```

In clients that take a JSON configuration, such as Cursor ([`mcp/mcp.json`](mcp/mcp.json)):

```json
{
  "mcpServers": {
    "twobit": {
      "url": "https://api.twobit.ai/mcp",
      "headers": { "X-API-Key": "<key>" }
    }
  }
}
```

The registry entry is in [`mcp/server.json`](mcp/server.json). More at [twobit.ai/mcp](https://twobit.ai/mcp).

## What you can do

| Question | How |
|---|---|
| Who holds this role at these companies? | `POST /v1/people/search` |
| What is this person's work email and phone number? | `POST /v1/people/enrich/by-name`, `by-email`, `by-url` |
| Where does this person work today? | `GET /v1/people/profile?fresh=true` |
| Who are the decision makers at this company? | `POST /v1/companies/decision-makers` |
| Can these addresses receive mail? | `POST /v1/emails/verify` |
| What is this company hiring for, and who runs the search? | `POST /v1/companies/hiring`, `GET /v1/jobs/hiring-team` |
| Which companies match these filters? | `POST /v1/companies/search` |

## 58 public endpoints

### People

Search people, read a full profile, enrich lists from a profile URL, work email, name, phone or personal email, and read a person's posts and engagement. [Reference](https://twobit.ai/docs/people).

| Endpoint | What it does |
|---|---|
| `GET /v1/people/profile` | Profile |
| `GET /v1/people/posts` | Posts |
| `GET /v1/people/comments` | Comments |
| `GET /v1/people/likes` | Reactions |
| `GET /v1/people/activity-time` | Last activity |
| `GET /v1/people/post` | One post |
| `GET /v1/people/post-comments` | Comments on a post |
| `GET /v1/people/interests/{tab}` | Interests |
| `GET /v1/people/connection-count` | Connections and followers |
| `GET /v1/people/position-skills` | Experience |
| `GET /v1/people/similar-profiles` | Similar people |
| `GET /v1/people/recommendations/given` | Recommendations given |
| `GET /v1/people/recommendations/received` | Recommendations received |
| `GET /v1/people/about` | About this member |
| `POST /v1/people/search` | Search people |
| `POST /v1/people/count` | Count matching people |
| `GET /v1/people/count/{countId}` | People count status |
| `POST /v1/people/exports` | Export people |
| `GET /v1/people/exports/{exportId}` | People export status |
| `GET /v1/people/exports/{exportId}/file` | Download people export |
| `GET /v1/people/fields` | People fields |
| `GET /v1/people/field-values` | People field values |
| `POST /v1/people/by-phone` | People by phone (batch) |
| `POST /v1/people/by-personal-email` | People by personal email (batch) |
| `POST /v1/people/enrich/by-url` | Enrich by profile URL |
| `POST /v1/people/enrich/by-email` | Enrich by work email |
| `POST /v1/people/enrich/by-name` | Enrich by name and company |
| `POST /v1/people/enrich/csv` | Enrich CSV |

### Companies

Look up a company by username, ID or website domain, search and count companies, export them, and find a company's people and decision makers. [Reference](https://twobit.ai/docs/companies).

| Endpoint | What it does |
|---|---|
| `GET /v1/companies/details` | Company |
| `GET /v1/companies/affiliated-pages` | Affiliated pages |
| `GET /v1/companies/similar` | Similar companies |
| `POST /v1/companies/search` | Search companies |
| `POST /v1/companies/count` | Count matching companies |
| `POST /v1/companies/exports` | Export companies |
| `GET /v1/companies/exports/{exportId}` | Company export status |
| `GET /v1/companies/exports/{exportId}/file` | Download company export |
| `GET /v1/companies/fields` | Company fields |
| `GET /v1/companies/field-values` | Company field values |
| `GET /v1/companies/employees-count` | Employee counts |
| `GET /v1/companies/posts` | Posts |
| `GET /v1/companies/post-comments` | Comments on a post |
| `POST /v1/companies/people` | Find colleagues |
| `POST /v1/companies/decision-makers` | Find decision makers |

### Jobs

Search job postings, see what a company is hiring for, and read a posting's details and hiring team. [Reference](https://twobit.ai/docs/jobs).

| Endpoint | What it does |
|---|---|
| `POST /v1/jobs/search` | Search jobs |
| `POST /v1/companies/hiring` | Company hiring |
| `GET /v1/jobs/details` | Job |
| `GET /v1/jobs/hiring-team` | Hiring team |

### Emails

Check whether lists of email addresses can receive mail. [Reference](https://twobit.ai/docs/emails).

| Endpoint | What it does |
|---|---|
| `POST /v1/emails/verify` | Verify emails |
| `GET /v1/emails/verify/{jobId}` | Email verification status |
| `GET /v1/emails/verify/{jobId}/results` | Email verification results |

### Posts

Read who reacted to a post and who reposted it. [Reference](https://twobit.ai/docs/posts).

| Endpoint | What it does |
|---|---|
| `GET /v1/posts/reactions` | Reactions |
| `GET /v1/posts/reposts` | Reposts |

### Articles

Read a published article, its comments and reactions, and a person's articles. [Reference](https://twobit.ai/docs/articles).

| Endpoint | What it does |
|---|---|
| `GET /v1/articles/details` | Article |
| `GET /v1/articles/comments` | Comments |
| `GET /v1/articles/reactions` | Reactions |
| `GET /v1/articles/user-articles` | A person's articles |

### Locations

Find the location names and IDs the search filters accept. [Reference](https://twobit.ai/docs/locations).

| Endpoint | What it does |
|---|---|
| `GET /v1/locations/search` | Search locations |

### Your account

Check that your key works and see the credits you have left. [Reference](https://twobit.ai/docs/account).

| Endpoint | What it does |
|---|---|
| `GET /health` | Check your key |

## Pricing

- **Free:** 100 credits on sign-up. More credits are $0.10 each. A database lookup is 1 credit per record returned.
- **Pro:** $129/month, for solopreneurs and small teams only. Unlimited database search, enrichment, contact data, email verification and bulk exports, under fair use of 5 non-live requests a minute per account. If we determine your organization is an enterprise, we notify you before moving you to Enterprise.
- **Enterprise:** $399/month. Everything in Pro plus live fetches at no extra charge, up to 1 live request a minute per account.
- **Live pulls on Free and Pro:** $0.10 per successful call; a few multi-call lookups cost $0.20 to $0.30. Errors are free.

Details at [twobit.ai/pricing](https://twobit.ai/pricing).

## Errors and retries

Retry `429 RATE_LIMITED` and `500` errors with exponential backoff, respecting `Retry-After`. For `429 QUOTA_EXCEEDED`, wait the number of seconds in `Retry-After`. Do not retry `400`, `401`, `403` or `404`.

## More

- [Guides](https://twobit.ai/guides): choosing a B2B data API for enrichment, contact data, live profiles and AI agents
- [Comparisons](https://twobit.ai/compare): Two Bit beside fourteen other B2B data APIs on price, data age and contact data
- [B2B Data Review](https://b2bdatareview.com/): December 2026 provider freshness benchmark (`counts.csv`) and testing protocol
- [Enrichment API Handbook](https://enrichmentapihandbook.com/): curl/Python enrichment recipes, MCP server setup, and live-refresh cost calculator
- [GTM Engineering Weekly](https://gtmengineeringweekly.com/): CRM job-change models, hiring-signal plays, and email verification workflows
- [FAQ](https://twobit.ai/faq)
- [For agents](https://twobit.ai/agents) and [llms.txt](https://twobit.ai/llms.txt)
- Contact: hi@twobit.ai

The examples in this repository are released under the MIT licence.
