# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send a user's question to Google's Gemini API, handle temporary failures with retries, and return the answer with accurate token usage information for cost tracking.

## Functional Requirements

### FR1: Call Gemini API
The function must call the Gemini API using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create an authenticated client
- `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the predefined "gemini-3.5-flash-lite")
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct parameters are passed.

### FR2: Return the reply text
Extract and return the response text from `response.text`. If the response is empty, return an empty string `""`.

**Test:** `test_it_returns_the_answer` checks the reply field contains Gemini's text.

### FR3: Return real token counts
Read token counts from the response's `usage_metadata` and return them in the dict as:
- `input_tokens` from `prompt_token_count`
- `output_tokens` from `candidates_token_count`
- `total_tokens` from `total_token_count`

Never estimate or invent these numbers. LangSmith uses them to calculate the cost of each call.

**Test:** `test_it_returns_the_real_token_counts` verifies the token counts match the response's usage_metadata exactly.

### FR4: Retry on failures
If the API call raises an exception, retry up to **3 attempts total** with exponential backoff:
- 1st attempt: immediate
- 2nd attempt: wait 1 second after 1st failure
- 3rd attempt: wait 2 seconds after 2nd failure

Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

After 3 failed attempts, raise `GeminiAPIError` with a brief message (e.g., "Gemini API failed after 3 attempts").

**Test:** 
- `test_a_failure_is_retried` checks that one failure leads to a retry
- `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError

### FR5: Measure total duration
Return the total elapsed time in seconds as `duration`, including all retry attempts and wait periods between them. Use `time.time()` to measure from the start of the function to the end.

**Test:** `test_it_reports_how_long_the_call_took` verifies duration is a number >= 0.

## Guardrails

### G1: API key security
The API key must only be read from the environment variable `GEMINI_API_KEY` via `os.getenv()`. The key must never be:
- Printed to console or logs
- Written to any file
- Included in error messages
- Returned in the response dict

The existing code already loads `.env` via `load_dotenv()`. Do not add any logging that might expose the key.

**How enforced:** 
- Use `os.getenv("GEMINI_API_KEY")` only in the client initialization
- No logging statements in `call_gemini()` (Answer 4: no extra logging)
- Final check at Finish stage: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing

### G2: Preserve tracing
The existing `@traceable` decorator above `call_gemini()` must remain unchanged. This decorator sends each call to LangSmith with the model name, token counts, and calculated cost. Any change to this line breaks the tracing integration.

**How enforced:** 
- Do not modify or move the `@traceable` line
- Code review: verify the decorator line is exactly as given

### G3: Don't modify given files
Only `gemini_client.py` may be changed (specifically, only the body of `call_gemini()`). The following files must not be modified:
- `handler.py`
- `main.py`
- `ask.py`
- `check.py`
- `ui/` directory
- `tests/test_module1.py` (locked test file)
- `pyproject.toml` (library versions are pinned)

**How enforced:** 
- Execution plan specifies only gemini_client.py changes
- Code review: verify no other files in git diff

## Testing Strategy

All tests are in `tests/test_module1.py` using a fake Gemini client (no API key needed for unit tests):

1. **Unit tests with fake client:** 6 tests covering reply extraction, token counts, parameter passing, duration measurement, retry logic, and failure handling
2. **Live test (skipped by default):** `test_live_gemini_answers` calls the real API when `RUN_LIVE=1` is set
3. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` must print a reply with real token counts > 0
4. **Integration test:** `uv run check.py` runs 7 checks including the Gemini API call and the chat endpoint

**Success criteria:** All unit tests pass, CLI shows real tokens, check.py shows all PASS.
