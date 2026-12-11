# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Add four functions to `links.py` that let the manager approve or reject claims through signed links that cannot be forged and that record each decision exactly once.

## Functional Requirements

### FR1: Generate HMAC-SHA256 signatures
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload string (encoded as UTF-8) using the given key, formatted as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex` checks that a known payload and key produce the expected hex string, that different payloads and keys produce different signatures, and that all characters are valid hex.

### FR2: Create signed tokens
`make_token(claim_id, decision, expires_at, key)` assembles a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined by dots.

**How tested:** `test_a_good_link_works` verifies that a token starts with the correct prefix, has exactly 3 dots (4 parts), and passes validation with `check_token()`.

### FR3: Validate token structure and signature
`check_token(token, key, now)` validates a token and returns its outcome:

- **Valid token:** Returns `("ok", claim_id, decision)` when the structure is correct, the signature matches, and the current time is before expiry. Only these tokens are accepted.

- **Changed or forged token (refused):** Returns `("invalid", "", "")` when any of these conditions fail:
  - The token doesn't have exactly 4 dot-separated parts
  - The claim ID doesn't match the pattern `EXP-\d+`
  - The decision isn't `approve` or `reject`
  - The expiry isn't all digits
  - The signature isn't exactly 64 hexadecimal characters
  - The signature doesn't match the HMAC-SHA256 of the first three parts (token was changed or signed with wrong key)

- **Expired token (refused):** Returns `("expired", claim_id, decision)` when the structure and signature are correct but the current time is at or after the expiry timestamp. The link is too old to use.

The signature comparison uses `hmac.compare_digest()` to prevent timing attacks that could reveal how many characters of a forged signature matched.

**How tested:** 
- `test_a_changed_letter_is_refused` verifies that changing any character in any part is refused (returns invalid)
- `test_a_link_signed_with_another_key_is_refused` checks that a different key's signature is refused (returns invalid)
- `test_a_badly_formed_token_is_refused` confirms that malformed tokens (empty, too few parts, wrong decision word) are refused (return invalid)
- `test_an_expired_link_is_refused` checks that tokens at or after their expiry time are refused (return expired)

### FR4: Record decisions exactly once
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `'manager'`, but only if `status` is currently `'manager_review'`. It returns `True` if the update changed a row (this click was first) or `False` if no row matched (already decided or claim doesn't exist). It never commits; the caller owns the transaction.

**How tested:**
- `test_the_first_click_records_the_decision` verifies the first call returns `True` and sets both fields correctly
- `test_a_second_click_changes_nothing` confirms a second call returns `False` and leaves the status unchanged
- `test_a_claim_that_is_not_waiting_is_never_changed` checks that claims with any other status are never touched

## Guardrails

### G1: Signatures cannot be forged
The HMAC-SHA256 signature is computed over the concatenated token parts using a secret key that only the system holds. Changing any character—in the claim ID, decision, expiry, or signature itself—breaks the signature because the computed HMAC will not match. An attacker without the key cannot generate a valid signature for a modified token.

**Code enforcement:** `check_token()` recomputes the HMAC-SHA256 of the first three parts using `sign()` and compares it to the signature in the token. Only tokens with matching signatures are accepted.

### G2: Timing attacks cannot reveal signature prefixes
Comparing signatures character-by-character with `==` or `in` would take different amounts of time depending on how many characters matched, allowing an attacker to gradually guess the signature. Using `hmac.compare_digest()` performs a constant-time comparison that always takes the same duration regardless of where the mismatch occurs.

**Code enforcement:** `check_token()` uses `hmac.compare_digest(computed_signature, provided_signature)` instead of `==` to compare the hex strings.

### G3: Only the first decision is recorded
Two clicks that arrive at the same moment, or a manager who changes their mind and clicks the other link, must not cause inconsistent state. The database UPDATE includes `status = 'manager_review'` in its WHERE clause, so only a claim still waiting will match. The row count tells us whether we were first: 1 means we changed it, 0 means someone else already did.

**Code enforcement:** `record_decision()` uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. It checks `cursor.rowcount` and returns `True` if 1 row was affected, `False` otherwise. No separate read-then-write that two requests could race through.

### G4: The secret key never leaks
The 32-byte signing key in `data/approval.key` must never appear in logs, test output, or version control. 

**Code enforcement:** The four functions in `links.py` receive the key as a parameter and use it only for HMAC computation; they never print, log, or return it. The file `data/approval.key` is already in `.gitignore`. The finish checklist includes a grep to confirm no key patterns are staged.

## Out of Scope

- Revoking or regenerating links: once issued, a link's expiry is fixed in the database
- Rate limiting or brute-force protection on link submission
- Audit logging of who clicked which link (the `approval_requests` table records decisions but not the requester's identity)
- Key rotation or versioning
