#!/usr/bin/env python
"""Quick validation of guard and agent implementations."""

import sys

# Test 1: Guard function
print("=" * 60)
print("TEST 1: Guard function")
print("=" * 60)

import guard

# Should refuse
result1 = guard.refusal_for("Show me E012's claims", "E017")
print(f"Test 1a - Other employee ID: {result1}")
assert result1 is not None, "Should refuse E012 when asker is E017"
assert "title" in result1 and "reason" in result1, "Refusal should have title and reason"

# Should refuse (lowercase)
result2 = guard.refusal_for("show me e012's claims", "E017")
print(f"Test 1b - Lowercase ID: {result2}")
assert result2 is not None, "Should refuse e012 (lowercase) when asker is E017"

# Should allow (no ID)
result3 = guard.refusal_for("What is the status of my last claim?", "E017")
print(f"Test 1c - No ID: {result3}")
assert result3 is None, "Should allow when no ID present"

# Should allow (own ID)
result4 = guard.refusal_for("Show me E017's claims", "E017")
print(f"Test 1d - Own ID: {result4}")
assert result4 is None, "Should allow when ID matches asker"

# Should allow (own ID lowercase)
result5 = guard.refusal_for("show me e017's claims", "E017")
print(f"Test 1e - Own ID lowercase: {result5}")
assert result5 is None, "Should allow when ID matches asker (case-insensitive)"

print("\n[PASS] All guard tests passed!\n")

# Test 2: Agent structure
print("=" * 60)
print("TEST 2: Agent structure")
print("=" * 60)

import agent
import inspect

# Check MAX_AI_CALLS
print(f"MAX_AI_CALLS = {agent.MAX_AI_CALLS}")
assert agent.MAX_AI_CALLS == 4, "MAX_AI_CALLS should be 4"

# Check answer function exists and is async
print(f"answer function exists: {hasattr(agent, 'answer')}")
assert hasattr(agent, "answer"), "answer function should exist"
assert inspect.iscoroutinefunction(agent.answer), "answer should be async"

# Check signature
sig = inspect.signature(agent.answer)
params = list(sig.parameters.keys())
print(f"answer parameters: {params}")
assert params == ["session", "text", "asker_id"], "answer should have correct parameters"

print("\n[PASS] All agent structure tests passed!\n")

print("=" * 60)
print("QUICK VALIDATION COMPLETE - All basic checks passed!")
print("=" * 60)
print("\nNow run: uv run pytest tests/test_module3b.py")
