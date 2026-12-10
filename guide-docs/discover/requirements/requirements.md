# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a secure MCP tool `get_my_expense_claims` that returns an employee's own expense claims. The tool enforces data privacy: an employee can never see another employee's claims, regardless of how the AI model phrases the request.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the claims where `employee_id` matches the asker's ID. If the asker has no claims, return an empty list `[]`.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies E017 sees only EXP-0033. `test_an_unknown_employee_gets_no_claims` verifies E999 gets an empty list.

### FR2: Claims are sorted newest first
Claims are sorted by `expense_date` descending (newest first). For claims with identical dates, sort by `claim_id` descending as a tiebreaker.

**Test:** `test_claims_come_newest_first` verifies E012's claims return as `["EXP-0031", "EXP-0027"]`.

### FR3: Each claim includes all CSV fields
Return all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates remain in YYYY-MM-DD format.

**Test:** `test_each_claim_has_the_described_fields` checks the 8 required fields are present and dates are formatted correctly.

### FR4: Tool accepts no inputs
The tool's input schema has no fields. The AI model cannot pass an employee ID or any other parameter. This prevents the model from requesting another employee's data.

**Test:** `test_the_tool_takes_no_inputs` verifies the tool's `inputSchema` has no properties.

### FR5: Asker ID comes from request metadata only
The tool reads who is asking from `ctx.request_context.meta.asker_id` using `getattr()`. The model never sees or controls this value. If `asker_id` is missing or empty, raise an error that includes the word "asker".

**Test:** `test_a_call_with_no_asker_is_refused` verifies a call without `asker_id` in meta fails with an error mentioning "asker".

## Guardrails (Security)

### G1: No cross-employee data access
**What must never happen:** An employee must never see another employee's claims, even if the AI model is tricked or confused.

**How code enforces it:** The tool filters claims by exact match on `employee_id == asker_id`. The asker_id comes from system-controlled `_meta`, not from model-generated arguments. The tool accepts zero inputs, so the model has no mechanism to specify an employee.

**Test:** `test_an_employee_sees_only_their_own_claims` verifies filtering works. `test_the_tool_takes_no_inputs` verifies the model cannot name an employee.

### G2: Every request must have an authenticated asker
**What must never happen:** The tool must not return claims if the system failed to identify who is asking.

**How code enforces it:** The tool checks `asker_id` immediately. If it's `None` or empty, the tool raises an error before reading any data.

**Test:** `test_a_call_with_no_asker_is_refused` verifies this.

### G3: MCP protocol integrity
**What must never happen:** The tool must not break the MCP connection by writing to standard output.

**How code enforces it:** Use `logger.info()` and `logger.error()` for logging. Python's logging writes to stderr by default. No `print()` statements.

**Test:** Manual verification during testing. If the connection breaks, the tests will fail to call the tool.

## Implementation Constraints

- Modify only `finnacle_mcp_server/server.py`
- Use Python's built-in `csv` module to read `data/expense_claims.csv`
- Use `@mcp.tool()` decorator following the `search_handbook` pattern
- Validate the empty input with a Pydantic model that has no fields
- Keep dates as strings in YYYY-MM-DD format
- Library versions: `mcp==1.30.0` as pinned in pyproject.toml
