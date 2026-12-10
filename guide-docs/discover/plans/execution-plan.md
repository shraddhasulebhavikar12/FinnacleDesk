# Execution Plan - Module 3a

## Files to modify (in order)

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the existing `search_handbook` tool.

**Why:** This is the MCP server file where all tools are registered. The module prompt specifies to add the tool here, following the pattern of `search_handbook`.

**What we'll add:**
- An empty Pydantic input model `GetMyExpenseClaimsInput` to enforce zero inputs
- A helper function to read and filter CSV data
- The `@mcp.tool()` decorated function `get_my_expense_claims` with detailed docstring

## Tests to run

### Existing tests (locked - do not modify)
1. **`tests/test_module3a.py`** - Run with `uv run pytest tests/test_module3a.py`
   - Verifies the tool exists
   - Verifies filtering by employee_id
   - Verifies sorting (newest first)
   - Verifies field structure
   - Verifies no-input requirement
   - Verifies error when asker is missing

### Manual verification commands
2. **`uv run tools_check.py --as E017`** - Verifies E017 sees only EXP-0033
3. **`uv run tools_check.py --as E012`** - Verifies E012 sees only their claims
4. **`uv run check.py`** - Verifies all system checks pass

## What we will NOT do

1. **Not modifying handler.py or the agent** - Part 3b (later) builds the agent that decides when to call this tool. For now, the tool is tested directly through MCP, not through the chat page.

2. **Not changing mcp_runtime.py** - It already correctly passes `asker_id` in `_meta`. No changes needed.

3. **Not modifying the test file** - `tests/test_module3a.py` is locked. Any additional tests would go in a new file.

4. **Not adding new dependencies** - We'll use Python's built-in `csv` module and the already-installed `mcp` library.

5. **Not changing data files** - `data/expense_claims.csv` and `data/employees.csv` are given fixtures.

## Work scope

This is a one-unit module: add one tool function to one file. The tool reads CSV data, filters it, sorts it, and returns JSON. Total estimated lines: approximately 50-60 lines including the input model, helper function, and the tool itself.
