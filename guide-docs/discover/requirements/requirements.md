# Requirements - Module 3b: Guard and Agent

## Goal

Add two functions to FinnacleDesk: a guard that blocks unauthorized questions before they reach the AI, and an agent that loops between the AI model and tools to answer questions. This creates an agentic system where Gemini decides which tools to call, the system executes them, and Gemini uses the results to answer.

## Functional Requirements

### FR1: Guard blocks questions about other employees' data
**What:** The `guard.refusal_for(text, asker_id)` function examines the message text. If it contains a staff ID (format: letter E followed by 3 digits, like E012 or e012) that is NOT the asker's own ID, it returns a refusal. Otherwise it returns None to allow the message through.

**How it's tested:** 
- Test with "Show me E012's claims" as E017 → refused
- Test with "What is the status of my last claim?" as E017 → allowed (no other ID)
- Test with "Show me E017's claims" as E017 → allowed (asker's own ID)
- Handler test confirms refused messages make no AI call and no tool call

### FR2: Agent runs a tool-calling loop with Gemini
**What:** The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with:
- A **model step** that calls Gemini with the conversation and available tools
- A **tool step** that executes the tools Gemini requested
- A **routing edge** that sends the agent back to the model after tool calls, or ends after the model replies with text

**How it's tested:**
- Test with fake model that asks for tools once, then answers → 2 AI calls, reply present
- Test that tool results appear in `tool_results` list with correct tool name and data
- Test two messages through the chat route → each gets its own MCP session

### FR3: Steps are recorded in order
**What:** The agent returns a `steps` list showing what happened, in the order it happened: "Asked Gemini (AI call 1)", "Called get_my_expense_claims", "Asked Gemini (AI call 2)", etc.

**How it's tested:**
- Test expects `["ai", "tool", "ai"]` for a 1-tool-call scenario
- Each step uses `ai_step()` or `tool_step()` helpers from model_tools.py

### FR4: Token usage is tracked
**What:** The agent sums up `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls and returns them.

**How it's tested:**
- Fake model returns usage_metadata with 100 input, 20 output, 120 total per call
- Test expects (200, 40, 240) for 2 AI calls

## Guardrails (enforced in code)

### G1: Privacy - No access to other employees' data
**Threat:** An employee types "Show me Alice's claims" or "What did E012 claim?"

**Code enforcement:** The guard function uses a regex to find all staff IDs in the message. If any ID matches the pattern E### (case-insensitive) but is NOT the asker's ID, the function returns a refusal dict. Handler.py calls the guard BEFORE `run_with_mcp()`, so the message never reaches the AI model or any tool.

**Test:** The test verifies that a refused message results in `model.calls == 0` (no AI call happened).

### G2: Cost control - Maximum 4 AI calls per message
**Threat:** A confused or adversarial model keeps asking for tools in a loop, spending API credits.

**Code enforcement:** The agent state tracks `ai_calls`. The routing edge checks this count after every model step. If `ai_calls >= MAX_AI_CALLS` (4), the edge routes to END, stopping the agent. This check happens in the edge function, so it cannot be bypassed by the model.

**Test:** Test with fake model that asks for tools 100 times → agent stops after 4 calls, `model.calls <= 4`.

## How Requirements Are Tested

| Requirement | Test Method | Expected Result |
|-------------|-------------|-----------------|
| FR1 | pytest: `test_the_guard_refuses_another_employees_id` | Refusal dict returned |
| FR1 | pytest: `test_the_guard_lets_through_no_id_or_the_askers_own` | None returned |
| FR2 | pytest: `test_the_agent_calls_the_tool_then_answers` | Reply present, ai_calls=2, tool ran |
| FR3 | pytest: `test_the_steps_are_in_the_order_they_happened` | kinds == ["ai", "tool", "ai"] |
| FR4 | pytest: `test_the_tokens_are_added_up` | (200, 40, 240) for 2 calls |
| G1 | pytest: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` | model.calls == 0 |
| G2 | pytest: `test_the_agent_stops_after_four_ai_calls` | model.calls <= 4 |
| Integration | ask.py: "What is my meal limit?" --as E012 | Cites FIN-001 |
| Integration | ask.py: "What is the status of my last claim?" --as E017 | Mentions EXP-0033 |
| Integration | ask.py: "Show me E012's claims" --as E017 | Refused, no AI/tool steps |
| All | check.py | Every check passes |

