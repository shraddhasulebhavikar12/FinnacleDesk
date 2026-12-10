# Requirement Verification Questions - Module 3b

## Questions

### 1. Staff ID pattern matching strictness
When checking for other employees' staff IDs, should the guard match only the exact pattern E### (letter E followed by 3 digits), or should it also catch variations like "employee 012" or "staff member E12"?

**Options:**
- A. Only exact pattern E### (case-insensitive) 
- B. Also catch "employee NNN" or similar phrases
- C. Also catch E## (two digits)
- D. Other (please describe)

**Recommended:** A - The test file shows exact patterns like "E012", "e012", "E013", so we should match only letter E followed by exactly 3 digits, case-insensitive.

[Answer]:A,The letter E, in capitals or not, followed by three or four digits, as a whole word." Why: Kiro has recommended "E and 1 or more digits", which is looser than our staff IDs need and could refuse a harmless message.

---

### 2. What refusal message should the guard show?
When someone asks about another employee's claims, what title and reason should be shown?

**Options:**
- A. Title: "Unauthorized access", Reason: "You can only view your own expense claims."
- B. Title: "Access denied", Reason: "Questions about other employees' data are not permitted."
- C. Title: "Privacy restriction", Reason: "You cannot access information about employee [ID]."
- D. Other (please describe)

**Recommended:** A - Clear and direct, focuses on the self-service nature of the desk.

[Answer]:A,Title 'Only your own claims', reason 'You can only see your own expense claims. Other employees' claims are private.' Don't repeat the other person's ID.

---

### 3. LangGraph state structure
What fields should the state dictionary contain? The agent needs to track the conversation, results, and limits.

**Options:**
- A. conversation (list of Content), ai_calls (int), tool_results (list), reply (str), steps (list)
- B. messages (list), call_count (int), tools_used (list), answer (str)
- C. contents (list), num_calls (int), data (list), response (str), trace (list)
- D. Other (please describe)

**Recommended:** A - Matches the test expectations: `reply`, `steps`, `ai_calls`, `tool_results`, `input_tokens`, `output_tokens`, `total_tokens`. Use `conversation` for the Gemini Content list.

[Answer]:A

---

### 4. How should the routing edge decide where to go next?
After the model step, should we route to tools, end, or back to model?

**Options:**
- A. If tool_calls present AND ai_calls < MAX_AI_CALLS → tools; otherwise → END
- B. If tool_calls present → tools; if ai_calls >= MAX_AI_CALLS → END; otherwise → model again
- C. Always check MAX_AI_CALLS first, then check for tool_calls
- D. Other (please describe)

**Recommended:** C - Safety first: always enforce the 4-call limit, then check if the model asked for tools. If it asked for tools and we're under the limit, route to tool step. After tool step, always go back to model. If model gives text or we hit the limit, route to END.

[Answer]:C,The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model." Why: Kiro has recommended checking the limit after the tool step. Then a tool still runs at the 4th call and its result is thrown away. LangGraph also ignores any state that an edge changes, so a reply set inside an edge comes back empty.

---

### 5. Token counting across multiple AI calls
The test expects `input_tokens`, `output_tokens`, and `total_tokens` summed across all AI calls. Should we track these in the state?

**Options:**
- A. Yes, add input_tokens, output_tokens, total_tokens to state and sum them after each call
- B. Yes, but only track total_tokens
- C. Calculate them at the end from the conversation history
- D. Other (please describe)

**Recommended:** A - Each `call_model()` result includes `usage_metadata` with these three counts. We add them to the state after each model step.

[Answer]:A

---

### 6. When the agent hits the 4-call limit without a text reply
If the model keeps requesting tools and we stop at 4 calls, the reply should be empty string, correct?

**Options:**
- A. Yes, return empty string "" as the reply
- B. Return a fallback message like "I couldn't complete the request"
- C. Return the last tool result as text
- D. Other (please describe)

**Recommended:** A - The test checks that `result.get("reply") or FINANCE_TEAM_REPLY` in handler.py handles this. An empty reply triggers the fallback message there.

[Answer]:D, Stop even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'."

---

## Assumptions

1. **Staff ID format**: E followed by exactly 3 digits (E012, E017, etc.), case-insensitive when matching.

2. **Guard runs synchronously**: The `refusal_for()` function is a plain Python function (not async), returns dict or None.

3. **Agent is async**: The `answer()` function is async and uses LangGraph's async execution.

4. **Tool errors are handled**: If a tool call fails, we capture the exception and pass it to `tool_reply()` as the test shows (tool_step handles Exception).

5. **LangGraph version**: Using LangGraph 1.2.16 as pinned. This version uses `StateGraph` from `langgraph.graph`.

6. **Initial conversation**: Start with the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.

7. **Steps order matters**: The test explicitly checks that steps appear in the order they happened (ai, tool, ai for a 2-call scenario).

8. **No conversation memory**: This module doesn't implement conversation history (mentioned in the rules as being in the full build only).

