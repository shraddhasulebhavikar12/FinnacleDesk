"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1: Helper function to normalize vendor names
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor by lowercasing and collapsing whitespace."""
        return " ".join(vendor.lower().split())
    
    # Step 2: Parse and prepare data
    expense_date = date.fromisoformat(claim["expense_date"])
    normalized_claim_vendor = normalize_vendor(claim["vendor"])
    
    # Build set of (normalized_vendor, date) pairs from earlier claims for O(1) duplicate lookup
    earlier_set = {
        (normalize_vendor(e["vendor"]), e["expense_date"])
        for e in earlier_claims
    }
    
    # Step 3: Check FIN-001 (meal limit by grade)
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if grade in meal_limits:
        limit = meal_limits[grade]
        amount = claim["amount"]
        fin001_passed = amount <= limit
        fin001_checked = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' not found in meal limits"
    
    fin001_check = {
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }
    
    # Step 4: Check FIN-003 (30-day deadline)
    age_days = (today - expense_date).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"expense {age_days} days old, limit {max_age} days"
    
    fin003_check = {
        "rule_id": "FIN-003",
        "name": "Submission deadline",
        "checked": fin003_checked,
        "passed": fin003_passed
    }
    
    # Step 5: Check FIN-008 (duplicate detection)
    is_duplicate = (normalized_claim_vendor, claim["expense_date"]) in earlier_set
    
    if is_duplicate:
        fin008_checked = f"duplicate: earlier claim for {claim['vendor']} on {claim['expense_date']}"
        fin008_passed = False
    else:
        fin008_checked = f"no earlier claim for {claim['vendor']} on {claim['expense_date']}"
        fin008_passed = True
    
    fin008_check = {
        "rule_id": "FIN-008",
        "name": "Duplicate detection",
        "checked": fin008_checked,
        "passed": fin008_passed
    }
    
    # Step 6: Determine decision and decided_by
    # Priority: duplicate > deadline > over-limit/unknown
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif not fin001_passed:
        decision = "manager_review"
        decided_by = ""
    else:
        # All three rules passed
        decision = "approved"
        decided_by = "AUTO-001"
    
    # Step 7: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": [fin001_check, fin003_check, fin008_check]
    }
