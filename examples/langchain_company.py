"""Run with langchain-core and twobit-api installed. Requires TWO_BIT_API_KEY."""
from langchain_core.tools import tool
from twobit_api import TwoBit


@tool
def company_by_domain(domain: str) -> dict:
    """Retrieve one company by its website domain, such as example.com, using a database lookup."""
    return TwoBit().company(domain)
