# Module 4: Requirement Verification Questions

These questions clarify edge cases in the claim decision logic before we write the requirements.

## Question 1: Duplicate check - same vendor, different spacing and case
When comparing vendors for duplicates, "Cafe Aroma", "CAFE AROMA", and "Cafe  Aroma " (with extra spaces) should all be treated as the same vendor.

**Options:**
- A. Normalize by converting to lowercase and removing all extra whitespace, then compare ✓ **Recommended**
- B. Compare exactly as written (case-sensitive, space-sensitive)
- C. Use fuzzy matching (allow small typos)
- D. Other (please describe)

**Why recommended:** The docstring says "ignoring capitals and extra spaces". Option A does this cleanly: `vendor.lower().split()` splits on whitespace and joins with single spaces, normalizing both case and spacing for comparison.

[Answer]:D,Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

---

## Question 2: Deadline calculation - what counts as "30 days"?
For FIN-003, an expense on 2026-11-09 and today 2026-12-09 is exactly 30 days old. The docstring says "30 days passes, 31 fails".

**Options:**
- A. Count calendar days: (today - expense_date).days <= 30 ✓ **Recommended**
- B. Count by adding 30 days: expense_date + timedelta(30) >= today
- C. Other (please describe)

**Why recommended:** Both give the same answer, but option A is clearer: we're checking if the age in days is within the limit.

[Answer]:A,Today (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003

---

## Question 3: Expense date format
The claim dict has `expense_date` as a string "YYYY-MM-DD". To compare as dates, not text:

**Options:**
- A. Parse with `datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()` ✓ **Recommended**
- B. Use `datetime.date.fromisoformat(claim["expense_date"])`
- C. Other (please describe)

**Why recommended:** Both work for ISO format dates. Option B is simpler and was added in Python 3.7 specifically for ISO dates.

[Answer]:C,Dates stay as YYYY-MM-DD, as in the file.

---

## Question 4: Multiple rules fail - which decided_by?
If a claim is both over the limit (FIN-001 fails) and past the deadline (FIN-003 fails), what should decided_by be?

**Options:**
- A. Report the first rule that fails: "" (empty) because over-limit goes to manager_review, not refused ✓ **Recommended**
- B. Report all failed rules
- C. Report only refusal rules (FIN-003, FIN-008), ignore manager_review reasons
- D. Other (please describe)

**Why recommended:** The docstring says duplicates return "refused" with "FIN-008", late claims return "refused" with "FIN-003", and anything else (over limit, no known grade) returns "manager_review" with "". So only FIN-003 and FIN-008 set decided_by; failures that go to manager_review have decided_by = "".

[Answer]:A,A claim over the meal limit goes to manager_review, and so does a claim from a grade that has no limit on the rule card. Neither is ever approved. A claim exactly at the limit passes, and one rupee over goes to the manager.

---

## Question 5: Duplicate check priority
The docstring says check rules "in this order": FIN-001, FIN-003, FIN-008. But it also says "refused if a duplicate" and "a duplicate wins over the deadline" (test_a_duplicate_wins_over_the_deadline).

**Options:**
- A. Check all three rules, but if FIN-008 fails (duplicate), return refused with FIN-008 regardless of other failures ✓ **Recommended**
- B. Stop at the first failed rule
- C. Check in order and return the first refusal or manager_review
- D. Other (please describe)

**Why recommended:** The test shows a duplicate of an expired claim should return FIN-008, not FIN-003. This makes sense for security: duplicates are flagged for audit. So we check all three, record all results, but duplicates always win for the final decision.

[Answer]:A,Yes, record all three checks. If a claim is both a duplicate and late, refuse it under FIN-008. What is decided_by when all three rules pass? Suggested answer: "AUTO-001.

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The `checks` list always contains all three rules** in order (FIN-001, FIN-003, FIN-008), regardless of which one causes a refusal or manager_review. The desk shows the employee which checks passed and which didn't.

2. **Date comparison is straightforward:** An expense 30 days old passes, 31 days old is refused. No business days, no timezone adjustments - the course's `get_app_now()` gives us "today" as a date.

3. **Empty or missing grade:** If `claim["grade"]` is `""` or not in the meal_limit dict, we can't verify the limit, so it goes to manager_review. We never approve something we can't verify.

4. **Vendor normalization is defensive:** We normalize both the claim's vendor and all earlier vendors the same way, so the comparison is consistent.

5. **The function is called only after the employee confirms the data,** so we trust the claim dict's contents as the employee's intent. We're checking policy rules, not data validity.
