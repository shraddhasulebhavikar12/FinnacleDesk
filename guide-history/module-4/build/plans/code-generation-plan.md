# Module 4: Code Generation Plan

## Implementation Steps for `decide_claim()` in `claim_rules.py`

### Step 1: Helper function - normalize vendor
- [x] Write a nested helper function `normalize_vendor(vendor: str) -> str` that converts to lowercase and collapses whitespace: `" ".join(vendor.lower().split())`
- [x] This ensures symmetric comparison: both claim vendor and earlier vendors normalized the same way

### Step 2: Parse and prepare data
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] Normalize the claim's vendor with the helper function
- [x] Build a set of `(normalized_vendor, date)` tuples from `earlier_claims`: iterate through, normalize each vendor, pair with its expense_date

### Step 3: Check FIN-001 (meal limit by grade)
- [x] Look up `claim["grade"]` in `rules["meal_limit"]` dict
- [x] If grade not found (empty string or not in dict), mark check as failed with checked message "grade '{grade}' not found in meal limits"
- [x] If grade found, compare `claim["amount"]` <= limit, mark check passed/failed
- [x] Build check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<what was compared>", "passed": bool}`
- [x] The "checked" message should show the comparison: e.g., "₹2500 against limit ₹2500 for grade 3" or "grade '' not found in meal limits"

### Step 4: Check FIN-003 (30-day deadline)
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Check if age <= `rules["max_age_days"]` (which is 30)
- [x] Build check dict with checked message showing the age and limit: e.g., "expense 2 days old, limit 30 days"
- [x] Mark passed True if age <= 30, False otherwise

### Step 5: Check FIN-008 (duplicate detection)
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the earlier_claims set
- [x] Build check dict with checked message: if duplicate, name the vendor and date; if not, say "no earlier claim for this vendor and date"
- [x] Mark passed False if duplicate found, True otherwise

### Step 6: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate): decision = "refused", decided_by = "FIN-008"
- [x] Else if FIN-003 failed (late): decision = "refused", decided_by = "FIN-003"
- [x] Else if FIN-001 failed (over limit or no known grade): decision = "manager_review", decided_by = ""
- [x] Else all three passed: decision = "approved", decided_by = "AUTO-001"
- [x] This order implements "duplicate wins over deadline" per test_a_duplicate_wins_over_the_deadline

### Step 7: Return the result
- [x] Return dict with three keys: `{"decision": str, "decided_by": str, "checks": [fin001_check, fin003_check, fin008_check]}`
- [x] The checks list must be in order: FIN-001, FIN-003, FIN-008

## Implementation notes

**Why a nested helper for vendor normalization:** Keeps the namespace clean (helper not visible outside decide_claim) and makes the normalization logic clear at both use sites.

**Why check all three rules:** Even if FIN-001 fails, we still check FIN-003 and FIN-008 so the result includes all three checks with their pass/fail status. The desk shows this to the employee.

**Why duplicates win:** A duplicate is a potential fraud case that must be flagged for audit (FIN-008 in the handbook). Even if the duplicate is also late, we report it as a duplicate, not as a late claim.

**Date parsing:** `date.fromisoformat()` works for the "YYYY-MM-DD" format in claim["expense_date"]. It's cleaner than strptime and handles the ISO format directly.

**Amount comparison:** The claim amount is already a number (float or int), so we can compare directly with <=. No need to convert strings.

## Verification after implementation

After writing the code, I'll tick each checkbox above and then:
1. Run `uv run pytest tests/test_module4.py -v` to see all 11 tests pass
2. Run `uv run pytest` to verify earlier modules still pass
3. Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
4. Run `uv run check.py` for code quality
