#!/usr/bin/env bash
# Two Bit API examples. Usage: export TWO_BIT_API_KEY=<key>; bash examples/curl.sh
set -euo pipefail

# Search people by role, company and location
curl -s -X POST "https://api.twobit.ai/v1/people/search" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"title": ["CTO", "VP Engineering"], "locations": ["United Kingdom"], "industries": ["Software Development"], "employeeCount": {"min": 50, "max": 500}, "mustHave": ["workEmail"], "exclude": {"companyDomains": ["competitor.com"]}, "page": 1, "limit": 25}'
echo

# Find a person from a name and company
curl -s -X POST "https://api.twobit.ai/v1/people/enrich/by-name" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"people": [{"firstName": "Ada", "lastName": "Lovelace", "companyDomain": "acme.com"}]}'
echo

# Enrich from work emails
curl -s -X POST "https://api.twobit.ai/v1/people/enrich/by-email" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"emails": ["ada@acme.com"]}'
echo

# A full profile from the database
curl -s "https://api.twobit.ai/v1/people/profile?username=williamhgates" \
  -H "X-API-Key: $TWO_BIT_API_KEY"
echo

# Decision makers at a company
curl -s -X POST "https://api.twobit.ai/v1/companies/decision-makers" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"companyDomain": "acme.com", "mustHave": ["workEmail"]}'
echo

# Search companies
curl -s -X POST "https://api.twobit.ai/v1/companies/search" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"industries": ["Software Development"], "countries": ["United States"], "employeeCount": {"min": 51, "max": 200}, "fundingStages": ["Series A"], "exclude": {"domains": ["competitor.com"]}, "limit": 25}'
echo

# Verify email addresses
curl -s -X POST "https://api.twobit.ai/v1/emails/verify" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"emails": ["ada@acme.com", "grace@acme.com"]}'
echo

# Search job postings
curl -s -X POST "https://api.twobit.ai/v1/jobs/search" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"keywords": ["golang"], "country": "United Kingdom", "onsiteRemote": "remote", "datePosted": "pastWeek", "limit": 25}'
echo

# What a company is hiring for
curl -s -X POST "https://api.twobit.ai/v1/companies/hiring" \
  -H "X-API-Key: $TWO_BIT_API_KEY" -H "Content-Type: application/json" \
  -d '{"companies": ["acme.com"], "status": "open", "jobsPerCompany": 5}'
echo

# The same profile fetched live at request time ($0.10)
curl -s "https://api.twobit.ai/v1/people/profile?username=williamhgates&fresh=true" \
  -H "X-API-Key: $TWO_BIT_API_KEY"
echo
