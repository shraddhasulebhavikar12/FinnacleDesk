#!/usr/bin/env python3
"""Quick test runner for module 4."""
import sys
from datetime import date
from claim_rules import decide_claim

# Test data
RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)

def claim(amount=1200, expense_date="2026-12-07", vendor="Cafe Aroma", grade="3"):
    return {"employee_id": "E012", "grade": grade, "vendor": vendor, "expense_date": expense_date, "amount": amount}

# Test 1: Basic passing claim
print("Test 1: Basic passing claim")
result = decide_claim(claim(), RULES, [], TODAY)
print(f"  Decision: {result['decision']}, Decided by: {result['decided_by']}")
print(f"  All checks passed: {all(c['passed'] for c in result['checks'])}")
assert result["decision"] == "approved"
assert result["decided_by"] == "AUTO-001"
print("  ✓ PASS")

# Test 2: Over limit
print("\nTest 2: One rupee over limit")
result = decide_claim(claim(amount=2501), RULES, [], TODAY)
print(f"  Decision: {result['decision']}, Decided by: {result['decided_by']}")
assert result["decision"] == "manager_review"
assert result["decided_by"] == ""
print("  ✓ PASS")

# Test 3: At limit
print("\nTest 3: Exactly at limit")
result = decide_claim(claim(amount=2500), RULES, [], TODAY)
print(f"  Decision: {result['decision']}")
assert result["decision"] == "approved"
print("  ✓ PASS")

# Test 4: 31 days old
print("\nTest 4: 31 days old (refused)")
result = decide_claim(claim(expense_date="2026-11-08"), RULES, [], TODAY)
print(f"  Decision: {result['decision']}, Decided by: {result['decided_by']}")
assert result["decision"] == "refused"
assert result["decided_by"] == "FIN-003"
print("  ✓ PASS")

# Test 5: Duplicate
print("\nTest 5: Duplicate claim")
earlier = [{"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}]
result = decide_claim(claim(vendor="Cafe  Aroma "), RULES, earlier, TODAY)
print(f"  Decision: {result['decision']}, Decided by: {result['decided_by']}")
assert result["decision"] == "refused"
assert result["decided_by"] == "FIN-008"
print("  ✓ PASS")

# Test 6: Duplicate wins over deadline
print("\nTest 6: Duplicate wins over deadline")
earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-01"}]
result = decide_claim(claim(expense_date="2026-11-01"), RULES, earlier, TODAY)
print(f"  Decided by: {result['decided_by']}")
assert result["decided_by"] == "FIN-008"
print("  ✓ PASS")

print("\n✅ All quick tests passed!")
