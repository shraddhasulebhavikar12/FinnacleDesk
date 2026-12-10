# Module 3b Implementation Summary

## What Was Implemented

### 1. guard.py
- **Function**: `refusal_for(text, asker_id)`
- **Implementation**: 
  - Uses regex pattern `r'\bE\d{3}\b'` with `re.IGNORECASE` to find staff IDs
  - Compares found IDs (case-insensitive) against asker's ID
  - Returns refusal dict if another employee's ID is found
  - Returns None to allow message through if no ID or only asker's own ID
- **Validation**: Quick test confirmed all 5 test cases passed:
  - Refuses E012 when asker is E017 ✓
  - Refuses e012 (lowercase) when asker is E017 ✓
  - Allows when no ID present ✓
  - Allows E017 when asker is E017 ✓
  - Allows e017 (lowercase) when asker is E017 ✓

### 2. agent.py
- **Function**: `answer(session, text, asker_id)`
- **Implementation**: LangGraph StateGraph with:
  - **AgentState TypedDict**: conversation, ai_calls, tool_results, steps, reply, input_tokens, output_tokens, total_tokens
  - **model_step**: Async function that:
    - Gets tools from MCP session
    - Calls Gemini via `call_model()`
    - Appends response to conversation
    - Increments ai_calls counter
    - Sums token usage
    - Records ai_step
    - Stores reply text if present
  - **execute_tools**: Async function that:
    - Extracts tool calls from last conversation Content
    - Executes each tool via `call_tool(session, name, args, asker_id)`
    - Handles exceptions
    - Records tool_step with timing
    - Stores tool results
    - Appends tool_reply to conversation
  - **should_continue**: Routing function that:
    - **Safety first**: Returns END if ai_calls >= MAX_AI_CALLS (4)
    - Returns "tools" if model requested tools
    - Returns END otherwise
  - **Graph structure**:
    - Entry point: "model"
    - Nodes: "model" (model_step), "tools" (execute_tools)
    - Conditional edge from "model" via should_continue
    - Direct edge from "tools" back to "model"
  - **Execution**:
    - Creates fresh initial state with user message
    - Invokes graph with `await compiled_graph.ainvoke()`
    - Returns final state as dict
- **Validation**: Structure test confirmed:
  - MAX_AI_CALLS = 4 ✓
  - answer function exists and is async ✓
  - Correct parameters: session, text, asker_id ✓

## Key Design Decisions

###  1. Closure for session and asker_id
Defined model_step and execute_tools **inside** answer() so they can access session and asker_id from the enclosing scope. This avoids needing to pass these through the state or use functools.partial.

### 2. Safety-first routing
The should_continue function checks ai_calls >= MAX_AI_CALLS **before** checking for tool calls, ensuring the limit cannot be bypassed.

### 3. Fresh state per message
Each invocation of answer() creates a brand new state with only the user's current message, ensuring no cross-message state leakage.

### 4. No name shadowing
Used execute_tools instead of tool_step for the graph node to avoid shadowing the imported tool_step() helper function.

### 5. State changes only in nodes
All state modifications happen inside model_step and execute_tools. The should_continue edge function only returns routing decisions, never modifies state.

## Files Changed

- `guard.py`: Implemented refusal_for()
- `agent.py`: Implemented answer() with LangGraph StateGraph

## Files NOT Changed (as required)

- `handler.py`
- `model_tools.py`
- `mcp_runtime.py`
- `tests/test_module3b.py`
- `pyproject.toml`

## Testing Status

**Completed locally:**
- ✓ Guard function validation (all 5 cases passed)
- ✓ Agent structure validation (imports, signature, MAX_AI_CALLS)

**Requires manual execution** (PowerShell output issues):
- pytest tests/test_module3b.py
- ask.py scenarios (3 tests)
- check.py

## To Run Tests Manually

```powershell
cd c:\Users\Victus\Workspaces\FinnacleDesk

# Run pytest
uv run pytest tests/test_module3b.py

# Test scenarios
uv run python ask.py "What is my meal limit?" --as E012
uv run python ask.py "What is the status of my last claim?" --as E017
uv run python ask.py "Show me E012's claims" --as E017

# Run validation
uv run python check.py
```

Or run the batch file:
```
final_check.bat
```

## Expected Results

1. **pytest**: 7 tests pass
2. **ask.py meal limit**: Response cites FIN-001
3. **ask.py claim status**: Response mentions EXP-0033
4. **ask.py refusal**: Shows "Unauthorized access", no AI/tool steps
5. **check.py**: All checks pass
