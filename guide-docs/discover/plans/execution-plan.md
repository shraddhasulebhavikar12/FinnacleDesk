# Module 4: Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function body. This is the only application code file that changes in this module.

**What it does:**
- Parse the expense date string to a `datetime.date` object
- Normalize the claim's vendor for comparison
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for duplicate detection
- Check FIN-001: amount ≤ meal limit for the grade (or manager review if grade unknown or over limit)
- Check FIN-003: (today - expense_date).days ≤ 30 (or refused if older)
- Check FIN-008: (normalized_vendor, date) not in earlier claims set (or refused if duplicate)
- Build the checks list with rule_id, name, checked, passed for each rule
- Determine decision and decided_by based on which checks passed/failed
- Return the structured result dict

## Tests to Write

The locked test file `tests/test_module4.py` has 11 tests covering all requirements. We will not modify it.

If I want to add extra tests, I can create a new test file (for example `tests/test_module4_extra.py`), but it's not required - the locked tests are sufficient.

## What We Will Not Do

- **Not changing given files:** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, `tests/test_module4.py` are given and work correctly. We use them as-is.

- **Not adding features beyond the three rules:** No category validation, no receipt text parsing, no approval limit checking - `claim_decision.py` handles those desk guardrails. We only implement FIN-001, FIN-003, FIN-008.

- **Not optimizing prematurely:** The function will check all three rules even if one fails, because the result must include all three checks with their pass/fail status. We don't short-circuit.

- **Not adding configuration:** The rules dict is passed in. We don't read config files or environment variables inside `decide_claim()`.

## Work Breakdown

This is one unit of work:
1. Implement the `decide_claim()` function in `claim_rules.py` with vendor normalization, date parsing, all three rule checks, and the decision logic
2. Run `uv run pytest tests/test_module4.py` to verify all 11 tests pass
3. Run `uv run pytest` to verify earlier modules' tests still pass
4. Test with real receipt: `uv run ask.py --receipt receipts/RC-14.png --as E012` then file it
5. Run `uv run check.py` to verify code quality

The function is about 50-60 lines: straightforward logic with clear structure.

## Summary

**Changes:** Only `claim_rules.py` (plus a new test file if I choose to add one).

**Why it's safe:** Pure function with no side effects, fully covered by locked tests, doesn't touch any other code.

**How we'll know it works:** 11 unit tests pass, integration test with RC-14.png approves automatically, all earlier tests still pass, linter gives all PASS.
