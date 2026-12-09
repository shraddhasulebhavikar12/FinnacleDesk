# Execution Plan - Module 1

## Overview
Implement the body of `call_gemini()` in `gemini_client.py` to call Google's Gemini API with retry logic and return the response with token counts.

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function (currently raises NotImplementedError).

**Why:** This is the only deliverable for Module 1. The function signature, imports, `@traceable` decorator, and error class are already provided.

**How:**
- Create Gemini client with API key from environment
- Call the API with the message and system instruction
- Extract reply text and token counts from the response
- Wrap the call in retry logic (3 attempts with exponential backoff)
- Measure total duration including retries
- Return dict with reply, usage_metadata, and duration
- Raise GeminiAPIError after 3 failed attempts

## Tests to Write

**No new tests needed.** All tests already exist in `tests/test_module1.py`:
- 6 unit tests using a fake Gemini client (no API key required)
- 1 live test (skipped unless `RUN_LIVE=1` is set)

The tests are locked and must not be modified. They already cover:
- Reply extraction
- Token count accuracy
- Parameter passing
- Duration measurement
- Retry on failure
- Giving up after 3 attempts

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module1.py` - All unit tests must pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - Must return reply with real token counts
3. `uv run check.py` - All 7 checks must pass

## What We Will NOT Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` remain unchanged
- **No new dependencies:** All required libraries are already in `pyproject.toml`
- **No new test files:** The existing tests are sufficient
- **No logging additions:** The `@traceable` decorator already handles tracing; no extra logging needed
- **No key validation:** If the key is missing or invalid, the client initialization will fail naturally
- **No configuration files:** Settings stay in `.env` as already configured

## Implementation Order

1. Read the existing test file to understand expected behavior
2. Implement the core API call logic
3. Add retry wrapper with tenacity
4. Add duration measurement
5. Format the return dict
6. Run unit tests to verify
7. Test with real API using ask.py
8. Run check.py for full validation
