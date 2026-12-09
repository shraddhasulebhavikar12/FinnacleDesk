# Requirements Verification Questions - Module 1

## Question 1: Retry behavior on different error types
When Gemini returns an error, should we retry on all exception types, or only specific ones (like rate limits, timeouts, server errors)?

**Options:**
- A. Retry on all exceptions from the Gemini API
- B. Retry only on specific error types (503, rate limits, network errors)
- C. Retry based on HTTP status codes only
- D. Other (please describe)

**Recommended:** A
**Reason:** The tests use `RuntimeError("503 The model is overloaded")` and expect retries, suggesting we retry on any exception during the API call.

[Answer]:A,Any error from the call. Make at most 3 attempts in all, waiting 1 second and then 2 seconds between them.

## Question 2: Empty response handling
If Gemini returns a successful response but with empty text, should we return an empty string or treat it as an error?

**Options:**
- A. Return empty string "" in the reply field
- B. Raise GeminiAPIError
- C. Retry the call
- D. Other (please describe)

**Recommended:** A
**Reason:** The docstring says `reply: the answer's text ("" if there is none)`, explicitly allowing empty strings.

[Answer]:A,Return the empty string as it is.

## Question 3: Duration measurement scope
Should the duration field include only the final successful call time, or the total time including all retry attempts and waits?

**Options:**
- A. Only the final successful call time
- B. Total time including all retry attempts and wait periods
- C. Sum of all attempt times, excluding wait periods
- D. Other (please describe)

**Recommended:** B
**Reason:** The docstring says "the seconds the call took, including any retries", making it clear the total elapsed time is needed.

[Answer]:B,Yes: the total time, including the retries and waits, as the docstring says.

## Question 4: Logging during retries
Should we log retry attempts for debugging, or stay silent to keep output clean?

**Options:**
- A. Log each retry attempt at INFO level
- B. Log each retry attempt at DEBUG level
- C. Log only the final failure at ERROR level
- D. Other (please describe)

**Recommended:** A
**Reason:** Since logging is already configured in the module and this is a learning environment, INFO level helps students see what's happening.

[Answer]:A,No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

## Assumptions

1. **API Key presence:** We assume `GEMINI_API_KEY` is set in `.env`. If missing, the client initialization will fail naturally.

2. **Tenacity decorator placement:** We'll use `@retry` decorator from tenacity on the internal call logic, not on the outer `call_gemini()` function, to properly measure total duration including retries.

3. **Response structure:** We assume the Gemini response always has a `usage_metadata` attribute with `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields when successful.

4. **Error message brevity:** "Brief message" for GeminiAPIError means one sentence describing the issue (e.g., "Gemini API failed after 3 attempts").

5. **Text extraction:** We'll use `response.text` to get the reply text, as shown in the test's FakeClient.
