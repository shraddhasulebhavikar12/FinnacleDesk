# Requirements Verification Questions - Module 3a

## Question 1: Sorting order for claims with identical dates
If multiple claims have the same `submitted_on` date, how should they be ordered?

A. Sort by claim_id ascending (EXP-0027 before EXP-0031) **(Recommended)**  
B. Sort by claim_id descending (EXP-0031 before EXP-0027)  
C. Sort by expense_date as a secondary key  
D. Order doesn't matter for same-date claims  
E. Other (please describe)

**Why A:** The test expects `["EXP-0031", "EXP-0027"]` for E012, suggesting that when both have dates close together, the higher claim ID (more recent) comes first. Sorting by submitted_on descending, then claim_id descending as a tiebreaker, matches this.

[Answer]:E,Sort by expense_date descending. Do not use submitted_on or claim ID as the primary sorting key. The expense date, so 'my last claim' is the first one." Kiro may recommend the date submitted and say the test requires it. The test doesn't require it. Keep the expense date.

---

## Question 2: Return format for empty results
When an employee has no claims (like E999 in the tests), should the tool return an empty list `[]` or raise an error?

A. Return an empty list `[]` **(Recommended)**  
B. Raise an error saying "No claims found"  
C. Return `null`  
D. Other (please describe)

**Why A:** The test `test_an_unknown_employee_gets_no_claims` expects `claims_for("E999") == []`, so an empty list is the correct return.

[Answer]:A,An empty list, as the test expects.

---

## Question 3: CSV reading approach
Which library should be used to read the expense claims CSV?

A. Python's built-in `csv` module **(Recommended)**  
B. pandas  
C. Read the file manually line-by-line  
D. Other (please describe)

**Why A:** The project has no pandas in its dependencies, and the built-in csv module is simple, reliable, and matches the project's minimal dependency approach.

[Answer]:A

---

## Question 4: Date parsing from CSV
The CSV has dates like "2026-12-07". Should they be parsed into datetime objects or kept as strings?

A. Keep as strings in YYYY-MM-DD format for sorting and return **(Recommended)**  
B. Parse to datetime objects for sorting, then format back to strings  
C. Other (please describe)

**Why A:** The dates are already in ISO format (YYYY-MM-DD), which sorts correctly as strings. Keeping them as strings is simpler and matches the test expectations.

[Answer]:A,YYYY-MM-DD, as in the file.

---

## Question 5: Handling malformed or missing asker_id
If `asker_id` is present but empty (empty string), should this be treated the same as missing?

A. Yes, both None and empty string should raise an error **(Recommended)**  
B. No, empty string is a valid employee_id  
C. Other (please describe)

**Why A:** An empty string is not a valid employee ID in the data. The security requirement is that every request must have a real asker. Treating empty string as missing is more secure.

[Answer]:C,the option that says the asker is missing, such as "No asker_id in request metadata". Why: the regression test looks for the word "asker" in the error. Kiro has recommended "Authentication required: unable to determine who is asking", which fails that test. No inputs at all. The tool reads who is asking from _meta and returns only that person's claims."

---

## Question 6: Field inclusion in returned claims
The test checks for 8 specific fields. Should any other fields from the CSV (like `decided_by`) be included or excluded?

A. Include all fields from the CSV **(Recommended)**  
B. Include only the 8 fields the test checks  
C. Exclude decided_by since it may be empty  
D. Other (please describe)

**Why A:** Including all fields provides complete information and doesn't hurt. The test validates presence of required fields but doesn't forbid extra ones.

[Answer]:A,Every column in data/expense_claims.csv.Keep it as an empty value. The tests check that every field is there.

---

## Assumptions

1. **CSV file location**: The expense_claims.csv file is at `data/expense_claims.csv` relative to the project root, as seen in the existing data files.

2. **CSV structure**: The CSV has a header row and the columns match what's shown in the sample data read earlier.

3. **Error message content**: When no asker is provided, a simple, clear error message mentioning "asker" is sufficient (the test checks for "asker" in the message, case-insensitive).

4. **Logger configuration**: The existing logger setup in server.py is sufficient; we just need to use `logger.info()` or `logger.error()` which write to stderr by default in Python.

5. **Tool registration**: Following the `@mcp.tool()` decorator pattern from search_handbook is the correct way to register the new tool.

6. **Input validation**: An empty Pydantic model (with no fields) is the right way to enforce "no inputs" while still having type checking.
