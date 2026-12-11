# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()` - compute HMAC-SHA256 and return as hex
- `make_token()` - assemble the four-part token string
- `check_token()` - validate structure, signature, and expiry
- `record_decision()` - guarded UPDATE with row count check

**Why in this order:** The functions build on each other: `sign()` is used by `make_token()`, which is validated by `check_token()`. `record_decision()` is independent but tested last.

## Tests

### Module 5 tests (locked, already exist)
`tests/test_module5.py` has 9 tests covering:
- Signature generation and format
- Token creation and validation
- Changed/forged/expired token rejection
- First-click-wins database behavior

**Run with:** `uv run pytest tests/test_module5.py`

### All existing tests
Verify that the changes don't break earlier modules.

**Run with:** `uv run pytest`

### Manual terminal tests
- `uv run approvals.py list` - shows waiting claims with links
- `uv run approvals.py decide "<link>"` - records a decision once

### Code quality
`uv run check.py` - runs all configured linters and formatters

## What We Will Not Do

- Change any of the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or error handling inside the four functions (the calling code handles this)
- Validate that the secret key is exactly 32 bytes (the system creates it that way, and `hmac` works with any length)
- Add extra tests (the locked tests are comprehensive; additional tests would go in a separate file)
- Modify the token format or add versioning
- Add database migrations (the `claims` table already has the required fields from Module 4)
