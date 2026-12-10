# Code Generation Plan - Module 3a

## Steps

### Step 1: Create the empty input model
- [x] Add `GetMyExpenseClaimsInput` class after `SearchHandbookInput`
- [x] Inherit from `BaseModel`
- [x] Include docstring: "The checked input of get_my_expense_claims."
- [x] Define no fields (empty class body with `pass`)

**Why:** A Pydantic model with no fields enforces that the tool accepts zero inputs. This prevents the AI model from passing an employee_id or any other parameter.

### Step 2: Create CSV helper function
- [x] Add `_read_expense_claims()` function before the tool decorator
- [x] Import `csv` module at top of file
- [x] Open `data/expense_claims.csv` and read with `csv.DictReader`
- [x] Return list of all claims as dictionaries
- [x] Handle potential FileNotFoundError with a clear error message

**Why:** Separating CSV reading into a helper keeps the tool function focused on filtering and security logic. The underscore prefix marks it as internal.

### Step 3: Create the tool function
- [x] Add `@mcp.tool()` decorator
- [x] Define `get_my_expense_claims(ctx: Context) -> str`
- [x] Write comprehensive docstring for the AI model describing:
  - What the tool returns (employee's own expense claims)
  - That it takes no input
  - Each field name and format (expense_date as YYYY-MM-DD, amount in rupees, etc.)
  - That claims are sorted by expense_date, newest first

**Why:** The docstring is what the AI model sees when deciding whether to use this tool. It must be complete and clear.

### Step 4: Implement asker verification
- [x] Read asker with `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if `asker_id is None or not asker_id.strip()`
- [x] If missing/empty, raise `ValueError` with message including "asker"
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** Security guardrail G2 - every request must have an authenticated asker. We check this before reading any data.

### Step 5: Filter and sort claims
- [x] Call `_read_expense_claims()` to get all claims
- [x] Filter: `[c for c in claims if c["employee_id"] == asker_id]`
- [x] Sort: `sorted(filtered, key=lambda c: (c["expense_date"], c["claim_id"]), reverse=True)`
- [x] Return: `json.dumps(sorted_claims, ensure_ascii=False)`

**Why:** This implements FR1 (filter by asker) and FR2 (sort by expense_date descending). The tuple sort key handles the tiebreaker automatically.

### Step 6: Verify no print statements
- [x] Review code to ensure no `print()` calls exist
- [x] Confirm all logging uses `logger.info()` or `logger.error()`

**Why:** Security guardrail G3 - printing to stdout breaks the MCP protocol. All output must go through the logging system (stderr).

### Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Run `uv run tools_check.py --as E017`
- [x] Run `uv run tools_check.py --as E012`
- [x] Run `uv run check.py`
- [x] Verify all pass with real output

**Why:** Tests confirm the tool works correctly and securely before we present it for approval.
