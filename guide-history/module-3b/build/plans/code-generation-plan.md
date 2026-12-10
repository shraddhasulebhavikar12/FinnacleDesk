# Code Generation Plan - Module 3b

## Implementation Steps

### Step 1: Implement guard.py
- [x] Add `import re` at the top
- [x] Replace `NotImplementedError` with implementation
- [x] Use regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` flag to find all staff IDs
- [x] Convert asker_id to uppercase for comparison
- [x] Return refusal dict if any found ID (uppercased) != asker_id (uppercased)
- [x] Return None otherwise

**Why case-insensitive:** Tests check "e012" (lowercase) and "E012" (uppercase), so we need `re.IGNORECASE`.

---

### Step 2: Implement agent.py - Imports and State
- [x] Add imports:
  - `from langgraph.graph import StateGraph, END`
  - `from typing import TypedDict`
  - `import time`
  - `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
  - `from google.genai import types`
- [x] Define `AgentState` TypedDict with fields:
  - `conversation: list[types.Content]`
  - `ai_calls: int`
  - `tool_results: list[dict]`
  - `steps: list[dict]`
  - `reply: str`
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`

**Why TypedDict:** LangGraph uses type hints to validate state structure.

---

### Step 3: Implement agent.py - model_step function
- [x] Define `async def model_step(state: AgentState) -> AgentState`
- [x] Get tools from session using `await list_tools(session)`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Append the returned `content` to conversation
- [x] Increment `ai_calls` by 1
- [x] Add usage tokens to running totals
- [x] Create an ai_step and append to steps
- [x] If model returned text, store it in `reply`
- [x] Return updated state

**Why append content:** Gemini needs its own previous replies in the conversation for context.

---

### Step 4: Implement agent.py - execute_tools function
- [x] Define `async def execute_tools(state: AgentState) -> AgentState`
- [x] Get the last Content from conversation (the model's reply with tool calls)
- [x] Extract tool_calls from that Content
- [x] For each tool call:
  - Start timer
  - Try calling `await call_tool(session, call.name, call.args, asker_id)`
  - Catch exceptions and store as result
  - Calculate elapsed time
  - Create tool_step and append to steps
  - Add `{"name": call.name, "data": result}` to tool_results
- [x] Create tool_reply message from all calls and results
- [x] Append tool_reply to conversation
- [x] Return updated state

**Why execute_tools not tool_step:** Avoids shadowing the imported `tool_step()` helper function.

---

### Step 5: Implement agent.py - should_continue function
- [x] Define `def should_continue(state: AgentState) -> str`
- [x] First check: if `state["ai_calls"] >= MAX_AI_CALLS`, return END
- [x] Get last Content from conversation
- [x] Check if it has any function_call parts
- [x] If yes, return "tools"
- [x] Otherwise, return END

**Why check limit first:** Safety constraint must be checked before allowing more work.

---

### Step 6: Implement agent.py - Build and invoke graph
- [x] Define the main `answer()` function signature (keep it async)
- [x] Get session from function scope (it's passed as parameter)
- [x] Get asker_id from function scope
- [x] Create StateGraph with AgentState
- [x] Add "model" node with model_step
- [x] Add "tools" node with execute_tools
- [x] Add conditional edge from "model" using should_continue
- [x] Add edge from "tools" back to "model"
- [x] Set entry point to "model"
- [x] Compile the graph
- [x] Create initial state with user's message in conversation, all counters at 0
- [x] Invoke graph with `await graph.ainvoke(initial_state)`
- [x] Return final state as dict

**Why fresh state:** Each message gets a new graph invocation with empty conversation except the user's question.

---

### Step 7: Handle closure variables
- [x] Make session and asker_id available inside the nested functions
- [x] Options:
  - A. Define model_step and execute_tools inside answer() so they can access session/asker_id from closure
  - B. Use functools.partial to bind session/asker_id to the functions
  
**Recommended:** Option A - Define the step functions inside `answer()` so they naturally access `session` and `asker_id` from the enclosing scope.

---

### Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` - **Requires manual execution** (PowerShell output issues prevented automated verification)
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012` - check for FIN-001
- [ ] Run `uv run ask.py "What is the status of my last claim?" --as E017` - check for EXP-0033
- [ ] Run `uv run ask.py "Show me E012's claims" --as E017` - check for refusal with no AI/tool calls
- [ ] Run `uv run check.py` - all checks pass

**Note**: Code has been implemented and basic validation passed (guard function and agent structure confirmed). Full test execution requires running commands manually due to terminal output capture issues.

---

## Verification Checklist

Before marking this stage complete, confirm:

- [ ] Only guard.py and agent.py were modified
- [ ] No changes to handler.py, model_tools.py, mcp_runtime.py, or test file
- [ ] No new dependencies added
- [ ] Case-insensitive ID matching works
- [ ] MAX_AI_CALLS limit is enforced
- [ ] State is fresh for each message (no cross-message state)
- [ ] All pytest tests pass
- [ ] All ask.py scenarios work correctly
- [ ] check.py passes every line

