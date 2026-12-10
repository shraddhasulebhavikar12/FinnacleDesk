"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims."""
    pass


def _read_expense_claims() -> list[dict]:
    """Read all expense claims from the CSV file.
    
    Returns a list of dictionaries, each representing one claim.
    """
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    try:
        with open(claims_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            return list(reader)
    except FileNotFoundError:
        logger.error("Expense claims file not found: %s", claims_file)
        raise RuntimeError(f"Expense claims data file not found: {claims_file}")


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Input: None. This tool takes no input at all.
    
    Returns: A JSON list of the employee's own expense claims, sorted by expense_date 
    (newest first). Each claim has these fields:
    - claim_id: the claim identifier (e.g. "EXP-0027")
    - employee_id: the employee who filed the claim (e.g. "E012")
    - expense_date: when the expense occurred, in YYYY-MM-DD format (e.g. "2026-11-20")
    - vendor: where the expense was incurred (e.g. "Chai Point")
    - category: expense type (e.g. "meal", "local_conveyance", "client_entertainment")
    - amount: expense amount in rupees as a number (e.g. 420)
    - status: claim status (e.g. "approved", "pending")
    - decided_by: who approved/rejected the claim, may be empty for pending claims
    - submitted_on: when the claim was filed, in YYYY-MM-DD format (e.g. "2026-11-21")
    
    Security: This tool returns only the claims of the employee who is asking. It cannot 
    be used to view another employee's claims.
    """
    # Step 1: Verify who is asking (security requirement)
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None or not asker_id.strip():
        logger.error("get_my_expense_claims called with no asker")
        raise ValueError("No asker identified. The request must include who is asking.")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 2: Read all claims from CSV
    all_claims = _read_expense_claims()
    
    # Step 3: Filter to only this employee's claims
    my_claims = [c for c in all_claims if c["employee_id"] == asker_id]
    
    # Step 4: Sort by expense_date descending, then claim_id descending
    sorted_claims = sorted(
        my_claims,
        key=lambda c: (c["expense_date"], c["claim_id"]),
        reverse=True
    )
    
    # Step 5: Return as JSON
    return json.dumps(sorted_claims, ensure_ascii=False)

