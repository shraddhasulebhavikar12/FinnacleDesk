# Code Generation Plan - Module 1

## Goal
Implement the body of `call_gemini()` function in `gemini_client.py`.

## Steps

### Step 1: Set up duration measurement
- [x] Add `start_time = time.time()` at the beginning of the function to capture when execution starts
- [x] This will measure total time including all retries and waits

### Step 2: Create the retry-wrapped API call helper
- [x] Define an inner function that makes the actual Gemini API call
- [x] Create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Decorate the inner function with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This gives us 3 attempts total: immediate, then wait 1 second, then wait 2 seconds

### Step 3: Handle the response
- [x] Call the retry-wrapped function inside a try-except block
- [x] On success, extract `response.text` (the reply text, may be empty string)
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

### Step 4: Handle failures
- [x] Wrap the retry-wrapped function call in a try-except block
- [x] Catch `tenacity.RetryError` (this is what tenacity raises after exhausting all 3 attempts)
- [x] Inside the except block, raise `GeminiAPIError` with a brief message like "Gemini API failed after 3 attempts"
- [x] This converts tenacity's error into the application's expected error type that `handler.py` knows how to handle

### Step 5: Build and return the response dict
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return dict with three keys:
  - `"reply"`: the extracted text (or "" if none)
  - `"usage_metadata"`: dict with `{"input_tokens": ..., "output_tokens": ..., "total_tokens": ...}`
  - `"duration"`: the calculated duration in seconds

### Step 6: Verify the @traceable decorator
- [x] Ensure the existing `@traceable` line above the function remains unchanged
- [x] The decorator needs the `usage_metadata` dict in the return value to report tokens to LangSmith

## Implementation Notes

**Why an inner function for retry?**
If we put `@retry` on the outer `call_gemini()`, we can't accurately measure total duration because the decorator controls the function entry. By putting retry on an inner function, we can start the timer once in the outer function and measure the entire elapsed time including all retry attempts and waits.

**Why wait_exponential with these parameters?**
- `multiplier=1`: base wait time is 1 second
- `min=1`: minimum wait is 1 second (1st retry)
- `max=4`: maximum wait is 4 seconds (but 2nd retry will be ~2 seconds)
- Result: attempt 1 (immediate), attempt 2 (after ~1s), attempt 3 (after ~2s more)

**Why no extra logging?**
The `@traceable` decorator already sends each call to LangSmith with full details. Adding INFO logs would be redundant and might accidentally log the API key or sensitive data.

**What if response.text is None?**
Return empty string `""` as specified in FR2. The docstring explicitly says `"" if there is none`.
