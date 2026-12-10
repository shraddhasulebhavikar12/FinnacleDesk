# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` function.

**Changes:**
- Add regex import: `import re`
- Replace the `NotImplementedError` with implementation
- Use pattern `r'\bE\d{3}\b'` to find staff IDs (case-insensitive)
- Return `{"title": "Unauthorized access", "reason": "You can only view your own expense claims."}` if another employee's ID is found
- Return `None` if no ID or only asker's own ID is found

**Why this file:** Handler.py already imports and calls `guard.refusal_for()` before the agent runs.

---

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` function as a LangGraph StateGraph.

**Changes:**
- Add imports: `from langgraph.graph import StateGraph, END`; `from typing import TypedDict`; `import time`
- Import the helpers: `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- Define a state TypedDict with fields: `conversation`, `ai_calls`, `tool_results`, `steps`, `reply`, `input_tokens`, `output_tokens`, `total_tokens`
- Write three functions:
  - `model_step(state)`: calls `call_model()`, appends the result to conversation, updates tokens and ai_calls, creates an ai_step, returns updated state
  - `tool_step(state)`: extracts tool calls from last conversation Content, calls each tool via `call_tool()`, records results and tool_steps, appends `tool_reply()` to conversation, returns updated state
  - `should_continue(state)`: routing function that returns "tools" if model asked for tools and ai_calls < MAX_AI_CALLS, else END
- Build the graph: `model` node → `should_continue` edge → `tools` node → back to `model`
- Compile and invoke with initial state

**Why this file:** Handler.py already imports and calls `agent.answer()` via `run_with_mcp()`.

---

## Tests to Write

**None.** The locked test file `tests/test_module3b.py` already has all required tests. We will not add extra tests for this module.

---

## What We Will NOT Do

Following the module's scope and rules:

1. **No conversation memory**: The agent starts fresh with each message; we don't pass or track conversation history across messages.

2. **No questions back to the user**: If the model's answer is unclear or incomplete, we return what we have; no clarification loop.

3. **No YAML allow-list**: We don't filter which tools are available or which questions are allowed based on configuration files.

4. **No changes to given files**: We will not modify `mcp_runtime.py`, `model_tools.py`, `handler.py`, `main.py`, or the locked test file.

5. **No new dependencies**: We use the pinned versions in `pyproject.toml` without adding packages.

These features are mentioned in the module prompt as being "in the full build that your facilitator shows."

---

## Work Order

1. Implement `guard.refusal_for()` in `guard.py`
2. Implement `agent.answer()` in `agent.py`
3. Run `uv run pytest tests/test_module3b.py`
4. Test through ask.py with the three scenarios
5. Run `uv run check.py`
6. Fix any failures and re-test

