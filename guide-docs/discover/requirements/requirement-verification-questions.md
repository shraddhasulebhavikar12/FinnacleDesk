# Requirement Verification Questions: Module 5

## Question 1: Token validation - what constitutes "wrong form"?

The `check_token()` docstring says a token with "wrong form" is invalid. Which parts should be validated?

A. Only check that there are exactly 4 dot-separated parts  
B. Check the structure: claim ID matches `EXP-\d+`, decision is `approve` or `reject`, expiry is digits, signature is 64 hex chars  
C. Check everything in B plus validate the expiry is a reasonable Unix timestamp (not negative, not absurdly large)  
D. Other (please describe)

**Recommended:** B. The tests show that claim IDs follow the `EXP-0035` pattern, decisions are the two words `approve` or `reject`, expiry is digits, and signatures are 64 hex characters. This matches the `TOKEN_PATTERN` regex in `approvals.py`.

[Answer]: B

---

## Question 2: Signature comparison - timing-safe for all string operations?

The rule says to use `hmac.compare_digest` for signatures. Should other comparisons (decision word, claim ID format) also use timing-safe operations?

A. Only the final signature comparison needs `hmac.compare_digest`; everything else can use normal Python `==` or regex  
B. Use timing-safe comparison for the decision word as well  
C. Use timing-safe comparison for all token parts  
D. Other (please describe)

**Recommended:** A. The signature is the secret-dependent value. Claim IDs, decisions, and expiry timestamps are not secret and their format doesn't reveal information about the key. Normal comparisons are fine for structure validation.

[Answer]:A, Invalid wins: check the form and the signature before the expiry. Sign the first three parts joined by dots, and compare signatures with hmac.compare_digest, never == .

---

## Question 3: Expiry boundary - is a token valid AT the expiry timestamp?

The docstring says "expired" when `now` is "at or after the expiry". Should `now == expires_at` count as expired?

A. Yes, expired: `now >= expires_at`  
B. No, still valid at the exact moment: `now > expires_at`  
C. Other (please describe)

**Recommended:** A. The docstring explicitly says "at or after", and the test shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`. A link expires at its stated time, not one second later.

[Answer]: A, at or after the expiry it is expired.

---

## Question 4: record_decision - what if the claim_id doesn't exist?

Should `record_decision()` treat a missing claim_id the same as a claim that's not in `manager_review` status?

A. Yes, return False (not first) - the UPDATE will match zero rows either way  
B. Raise an exception if the claim doesn't exist  
C. Other (please describe)

**Recommended:** A. The test `test_a_claim_that_is_not_waiting_is_never_changed` shows that any non-waiting status returns False. A missing claim_id is just another case where the WHERE clause matches nothing, so the row count is 0 and we return False.

[Answer]:C, record_decision() is one UPDATE with WHERE claim_id = ? AND status = 'manager_review', and the row count says whether it changed a row. No separate read first. approvals.py commits; record_decision() doesn't

---

## Question 5: Empty or whitespace-only tokens

How should `check_token()` handle empty strings or whitespace?

A. Return `("invalid", "", "")` immediately without attempting to parse  
B. Let the parsing fail naturally when splitting by dots  
C. Other (please describe)

**Recommended:** A. The test `test_a_badly_formed_token_is_refused` includes `""` as a bad token. Attempting to split and validate an empty string would fail anyway, but checking explicitly makes the code clearer and avoids potential index errors.

[Answer]: A,for empty strings Return ('invalid', '', ''). For an expired link, return the claim ID and the decision it read. For an invalid link, return '' for both.

---

## Assumptions

1. **The key is always exactly 32 bytes:** `approvals.py` creates it with `secrets.token_bytes(32)`, and all tests use a 32-byte key. I'll assume this, but `hmac` works with any length.

2. **Token components contain no dots:** The token format `claim_id.decision.expiry.signature` splits on dots. I assume claim IDs (like `EXP-0035`), decisions (`approve`, `reject`), and the other parts never contain dots themselves.

3. **UTF-8 encoding for the signature payload:** The `sign()` docstring says "payload (as UTF-8)". All token parts (claim ID, decision, expiry timestamp) are ASCII-compatible, so UTF-8 encoding is straightforward.

4. **record_decision sets decided_by to 'manager':** The docstring says to set `status` to `new_status` and `decided_by` to `'manager'`. The test confirms this: after recording, `decided_by` is `'manager'`.

5. **No logging or error handling in my functions:** These four functions are pure utilities. They return outcomes (`"invalid"`, `"expired"`, `"ok"`) or boolean results. The calling code in `approvals.py` handles logging and transaction management.
