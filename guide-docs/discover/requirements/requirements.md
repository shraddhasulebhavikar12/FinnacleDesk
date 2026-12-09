# Module 2 Requirements: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini for context, and shows only real rule IDs as sources—never made-up IDs like FIN-099.

This is **retrieval-augmented generation (RAG)**: we find relevant documents (retrieval), pass them to the AI (augmentation), and let it generate an answer grounded in those documents.

## Functional Requirements

### FR1: Split handbook into searchable rules
**What:** Parse the handbook text and extract each rule as a separate passage.

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex to find headings like `### **FIN-001 Meals**`. Each rule runs from the end of its heading to the start of the next rule heading (or end of handbook). Rule text is trimmed of leading/trailing whitespace.

**Returns:** A list of dicts, each with:
- `rule_id`: e.g., "FIN-001"
- `title`: e.g., "Meals"
- `text`: the rule's content paragraph(s)
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` verifies 12 rules are found, and `test_each_rule_has_its_id_title_and_text()` checks FIN-001 contains "2,500" but not "FIN-003".

---

### FR2: Find closest passages by meaning
**What:** Given a question, return the TOP_K (5) most relevant handbook passages, ranked best-first by semantic similarity.

**How:** The `search()` function:
1. Calls `embed_question()` to convert the question to a vector
2. Calls `open_collection()` to access the Chroma index
3. Queries Chroma with the vector, requesting TOP_K results
4. Converts each result to a dict with metadata fields plus a `score`
5. Score = `max(0, min(1, 1 - distance))` where distance is Chroma's cosine distance

**Returns:** List of dicts with `rule_id`, `title`, `text`, `source`, and `score` (0 to 1, higher is better).

**Test:** `test_the_closest_rule_comes_first()` verifies the fake embedder points at FIN-003 and it scores > 0.99. `test_passages_are_best_first_with_all_their_fields()` confirms descending score order and all required fields.

---

### FR3: Show only real rule IDs as sources
**What:** Extract rule IDs from Gemini's reply, keeping only IDs that the search actually found, in the order the reply first mentions them.

**How:** The `found_rule_ids()` function:
1. Uses the given `RULE_ID` regex to find all IDs in the reply text (case-sensitive)
2. Builds a set of IDs from the passages list
3. Filters the reply's IDs to those in the passages set
4. Deduplicates, preserving first-mention order

**Returns:** List of strings like `["FIN-001", "FIN-003"]`.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` verifies FIN-099 is filtered out. `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py uses this to build citations.

---

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite a non-existent rule ID like FIN-099, misleading the Finance team.

**Mitigation:** `found_rule_ids()` filters the reply's IDs against the passages the search returned. Only IDs that appear in `passages` are kept. The handler uses this filtered list to build citations, so a made-up ID never appears as a source.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` and the success criterion with `ask.py "What does rule FIN-099 say?"`.

---

### G2: Rule text boundaries are correct
**Risk:** If a rule's text includes the next rule's heading, passages will mix unrelated content and confuse the AI.

**Mitigation:** `split_into_rules()` stops each rule's text at the next heading that matches `RULE_ID_PATTERN`. Section headings like `## Expense rules` are ignored, so they become part of the following rule's context (which is acceptable).

**Test:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001 doesn't contain "FIN-003".

---

### G3: Score range is valid
**Risk:** Cosine distance outside [0, 2] or floating-point errors could produce invalid scores, breaking confidence calculations.

**Mitigation:** `search()` clamps the score with `max(0, min(1, 1 - distance))`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` asserts `0.0 <= score <= 1.0`.

---

### G4: Clear error when index is missing
**Risk:** User calls `search()` before running `build_index.py`, getting a cryptic Chroma error.

**Mitigation:** The given `open_collection()` raises `FileNotFoundError` with message "The handbook index is missing. Please run: uv run build_index.py". The `search()` function does not catch this exception, allowing it to propagate with the helpful message intact.

**Test:** Attempting to search without building the index first shows the clear error message directing the user to run `build_index.py`.

---

## How Requirements Will Be Tested

1. **Unit tests** (`tests/test_module2.py`): All must pass, using the saved handbook and fake embedder
2. **Index building** (`uv run build_index.py`): Must end with "Rules indexed: 12"
3. **Live query** (`uv run ask.py "What is my meal limit?" --as E012`): Must cite FIN-001
4. **Hallucination check** (`uv run ask.py "What does rule FIN-099 say?" --as E012`): Must show no citation for FIN-099
5. **Code quality** (`uv run check.py`): All checks must pass

Each test validates one or more functional requirements or guardrails, ensuring the system works correctly and safely.
