"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    ai_calls: int
    tool_results: list[dict]
    steps: list[dict]
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model step inside answer() so it can access session
    async def model_step(state: AgentState) -> AgentState:
        """Call the AI model with the current conversation and available tools."""
        # Get available tools from MCP server
        tools = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools)
        
        # Append model's response to conversation
        state["conversation"].append(result["content"])
        
        # Update counters
        state["ai_calls"] += 1
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Record the AI step
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        # If model returned text (not just tool calls), store it as reply
        if result["text"]:
            state["reply"] = result["text"]
        
        return state
    
    # Define the tools execution step inside answer() so it can access session and asker_id
    async def execute_tools(state: AgentState) -> AgentState:
        """Execute the tools that the model requested."""
        # Get the last message from the model (which contains tool calls)
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Execute each tool call
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                # Call the tool through MCP
                result = await call_tool(session, call.name, dict(call.args), asker_id)
                # Record the tool result
                state["tool_results"].append({"name": call.name, "data": result})
            except Exception as e:
                # If tool fails, record the error
                result = e
            
            elapsed = round(time.time() - start, 2)
            # Record the tool step
            state["steps"].append(tool_step(call.name, result, elapsed))
            # Keep the call and result for tool_reply
            calls_and_results.append((call, result))
        
        # Create the tool reply message for the model
        tool_response = tool_reply(calls_and_results)
        state["conversation"].append(tool_response)
        
        return state
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools, end, or continue."""
        # Safety first: enforce the call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message from the model has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        if has_tool_calls:
            return "tools"
        else:
            return END
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", model_step)
    graph.add_node("tools", execute_tools)
    
    # Add edges
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Compile the graph
    compiled_graph = graph.compile()
    
    # Create initial state with fresh conversation
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "tool_results": [],
        "steps": [],
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    # Run the graph
    final_state = await compiled_graph.ainvoke(initial_state)
    
    # Return the final state as a dict (it already is, but make it explicit)
    return dict(final_state)
