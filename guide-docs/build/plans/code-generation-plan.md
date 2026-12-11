# Code Generation Plan: Module 5

## Implementation Steps

### Step 1: Import required modules
- [x] Add `import hmac` and `import hashlib` at the top of `links.py`

**Why first:** These are the only new dependencies needed. Getting imports right at the start avoids errors in later steps.

### Step 2: Implement `sign(payload, key)`
- [x] Encode `payload` as UTF-8 bytes
- [x] Compute HMAC-SHA256 using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the digest and convert to lowercase hexadecimal with `.hexdigest()`
- [x] Return the 64-character hex string

**Why second:** This is the foundation function. `make_token()` needs it to work, so implementing it first lets us test the signature logic before token assembly.

### Step 3: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Build the payload by joining the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the full token: `f"{payload}.{signature}"`

**Why third:** With `sign()` working, assembling tokens is straightforward. This completes the token creation side before validation.

### Step 4: Implement `check_token(token, key, now)` - structure validation
- [x] Handle empty/None tokens: return `("invalid", "", "")` immediately
- [x] Split the token by dots: `parts = token.strip().split(".")`
- [x] Check there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract: `claim_id, decision, expiry_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `EXP-\d+` (use `re.match(r'^EXP-\d+$', claim_id)`)
- [x] Validate decision is `"approve"` or `"reject"`
- [x] Validate expiry_str is all digits (use `.isdigit()`)
- [x] Validate provided_sig is exactly 64 hex characters (use `len()` and `all(c in '0123456789abcdef' for c in provided_sig)`)
- [x] If any validation fails, return `("invalid", "", "")`

**Why this substep:** Structure validation happens before signature computation. If the format is wrong, we don't waste time computing the signature. This also protects against errors (like converting a non-numeric expiry).

### Step 5: Implement `check_token()` - signature and expiry validation
- [x] Convert `expiry_str` to int: `expires_at = int(expiry_str)`
- [x] Build the payload: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

**Why this substep:** After structure validation passes, we check the cryptographic signature using constant-time comparison, then check expiry. This ordering matches the requirements: invalid structure and bad signatures both return "invalid", but valid expired tokens return "expired".

### Step 6: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute a guarded UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get the cursor result and check `cursor.rowcount`
- [x] Return `True` if rowcount is 1 (this click was first), `False` if 0 (already decided or doesn't exist)

**Why last:** This function is independent of the token functions and uses different logic (database instead of crypto). Implementing it last keeps the crypto code together and lets us test tokens before testing the database guard.

### Step 7: Verify imports and formatting
- [x] Check that `import re` exists (needed for claim_id validation in `check_token`)
- [x] Run `uv run check.py` to ensure code formatting and style pass

**Why final:** A quick pass to catch any missing imports or style issues before running tests.

## Notes

**Constant-time comparison:** Only the final signature comparison uses `hmac.compare_digest()`. Structure checks (claim ID format, decision word) use normal Python operations because they don't involve secret-dependent values.

**No separate commit:** `record_decision()` runs inside a transaction that `approvals.py` manages. The function never calls `conn.commit()`.

**Error handling:** These functions don't raise exceptions for invalid input. They return error outcomes (`"invalid"`, `"expired"`, or `False`) that the caller interprets.
