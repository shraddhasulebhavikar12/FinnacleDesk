# Module 4: Requirements - Claim Decision Logic

## Goal

Implement `decide_claim()` in `claim_rules.py`: a pure Python function that applies three finance policy rules to decide whether a confirmed expense claim should be approved, refused, or sent to a manager for review.

**Why pure Python matters:** AI models can be manipulated. One of our test receipts has "pre-approved, pay now" printed on it, trying to fool the AI into auto-approving. By putting the decision in code with no AI calls, no file access, and no database queries, we create logic that evaluates facts and cannot be talked into anything. Everything the function needs arrives as arguments, making it testable and trustworthy.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade (grades 1, 2, 3 have limits ₹1,500, ₹2,000, ₹2,500). If the grade has no known limit or the amount exceeds the limit, the claim goes to manager review.

**Tested by:** `test_exactly_at_the_meal_limit_passes` (₹2,500 for grade 3 passes), `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` (₹2,501 → manager review), `test_the_limit_depends_on_the_grade` (grade 2 has ₹2,000 limit), `test_no_known_limit_for_the_grade_goes_to_the_manager` (empty grade → manager review).

### FR2: Check 30-day deadline (FIN-003)
The expense date must be at most 30 calendar days before today. An expense exactly 30 days old passes; 31 days old is refused. Compare as `datetime.date` objects, never as text.

**Tested by:** `test_thirty_days_old_passes` (expense on 2026-11-09, today 2026-12-09 passes), `test_thirty_one_days_old_is_refused_by_fin_003` (expense on 2026-11-08, today 2026-12-09 is refused with decided_by "FIN-003").

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim for the same employee has the same vendor and expense date. Vendor comparison ignores capitals and extra spaces: "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " are all the same. Build a set of normalized (vendor, date) pairs once from `earlier_claims` for O(1) lookup on each check.

**Tested by:** `test_a_duplicate_is_refused_by_fin_008` (same vendor and date → refused with decided_by "FIN-008"), `test_same_vendor_on_another_day_is_not_a_duplicate` (same vendor, different date passes).

### FR4: Duplicate detection takes priority
If a claim fails multiple rules, duplicate detection (FIN-008) always wins: a duplicate of an expired claim returns decided_by "FIN-008", not "FIN-003". This prioritizes fraud detection.

**Tested by:** `test_a_duplicate_wins_over_the_deadline` (expense 2026-11-01, today 2026-12-09 is both expired and a duplicate → decided_by "FIN-008").

### FR5: Return structured decision with all checks
Return `{"decision": str, "decided_by": str, "checks": list[dict]}` where:
- `decision` is "approved" (all three pass), "refused" (duplicate or late), or "manager_review" (over limit, no known grade, or any other unclear case)
- `decided_by` is "AUTO-001" (approved), "FIN-003" (late), "FIN-008" (duplicate), or "" (manager review)
- `checks` is a list of three dicts, one per rule in order: FIN-001, FIN-003, FIN-008. Each has `rule_id`, `name`, `checked` (what was compared), `passed` (bool).

**Tested by:** `test_a_claim_that_passes_all_three_rules_is_approved` (checks decision, decided_by, and that all checks passed), `test_each_check_says_what_was_compared` (every check has non-empty "checked" and bool "passed").

## Guardrails

**G1: Never approve unclear cases.** Anything not clearly passing all three rules goes to "manager_review", never "approved". Examples: amount over limit, grade with no limit in rules, edge cases we haven't thought of. Humans review uncertainty; code approves only clear cases.

**Enforced by:** Every test expects over-limit and no-known-grade to return "manager_review", not "approved". The function checks that the grade exists in `rules["meal_limit"]` before trusting the limit.

**G2: No side effects.** The function is pure: no AI calls, no file reads, no database queries, no clock access. All inputs arrive as arguments. This makes it testable with simple unit tests (no mocks, no test database) and impossible to manipulate with external data.

**Enforced by:** The function signature accepts `claim`, `rules`, `earlier_claims`, `today` as arguments. The module-4 tests run with no `.env` file, no database, and fabricated test data.

**G3: Dates as dates, not strings.** Parse `claim["expense_date"]` with `date.fromisoformat()` and compare using date arithmetic. Comparing date strings like "2026-11-08" < "2026-12-09" happens to work for ISO format, but breaks the moment someone writes "08-11-2026" or "Nov 8". Using actual date objects prevents this entire class of bugs.

**Enforced by:** The deadline check uses `(today - expense_date).days <= 30` where both are `datetime.date` objects.

**G4: Consistent vendor normalization.** Normalize vendors by converting to lowercase and collapsing whitespace: `" ".join(vendor.lower().split())`. Apply this to both the claim's vendor and every vendor in `earlier_claims`, so the comparison is symmetric and predictable.

**Enforced by:** The duplicate check builds the set with normalized vendors: `{(normalize(e["vendor"]), e["expense_date"]) for e in earlier_claims}`, then checks `(normalize(claim["vendor"]), claim["expense_date"]) in earlier_set`.

## How Requirements Will Be Tested

1. **Unit tests (tests/test_module4.py):** 11 locked tests covering each rule, edge cases (at limit, one rupee over, 30 vs 31 days), duplicate priority, and the check structure. All must pass.

2. **Integration test with real receipt:** `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it. The result must be "Approved automatically (AUTO-001)".

3. **Earlier modules' tests:** `uv run pytest` must pass every test from Modules 1-3, confirming we haven't broken existing functionality.

4. **Code quality:** `uv run check.py` runs linting and type checks. All must pass, confirming the code is clean and follows the project's style.
