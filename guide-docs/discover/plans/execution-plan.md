# Module 2 Execution Plan

## Overview
Implement three functions to enable retrieval-augmented generation (RAG) over the Finance handbook. 

**Scope:** Only `split_into_rules()` in `build_index.py`, and `search()` and `found_rule_ids()` in `handbook_search.py` will change, plus a new test file if needed (none planned).

## Files to Change

### 1. `build_index.py` - Add `split_into_rules()`
**What changes:** Fill the `split_into_rules()` function (currently raises `NotImplementedError`)

**Why:** Parse the cleaned handbook markdown into individual rule passages for embedding

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract text between each heading and the next (or end of document)
- Trim whitespace from extracted text
- Build dict for each rule with `rule_id`, `title`, `text`, and `full_content`
- Return list in handbook order

**Lines affected:** Approximately lines 54-67 (the function body)

---

### 2. `handbook_search.py` - Add `search()`
**What changes:** Fill the `search()` function (currently raises `NotImplementedError`)

**Why:** Query the vector index to find passages closest to the question

**Implementation approach:**
- Call `embed_question(question)` to get query vector
- Call `open_collection()` to access Chroma index
- Use `collection.query()` with the embedding and `n_results=TOP_K`
- Extract `ids`, `distances`, and `metadatas` from query results
- Build result dicts with metadata fields plus `score = max(0, min(1, 1 - distance))`
- Return list (already sorted best-first by Chroma)

**Lines affected:** Approximately lines 46-56

---

### 3. `handbook_search.py` - Add `found_rule_ids()`
**What changes:** Fill the `found_rule_ids()` function (currently raises `NotImplementedError`)

**Why:** Filter Gemini's cited rule IDs to only those the search actually found

**Implementation approach:**
- Use `RULE_ID.findall(reply)` to extract all IDs from the reply text
- Build a set of valid IDs from `passages` list (extract `rule_id` field)
- Filter reply IDs to only those in the valid set
- Deduplicate while preserving first-mention order (dict.fromkeys() trick)
- Return list of strings

**Lines affected:** Approximately lines 59-67

---

## Tests to Write

**Unit tests:** All tests already exist in `tests/test_module2.py` (locked file)

**No new test files planned** - The existing tests cover all requirements:
- Splitting: `test_the_handbook_splits_into_its_12_rules()`, `test_each_rule_has_its_id_title_and_text()`
- Searching: `test_the_closest_rule_comes_first()`, `test_passages_are_best_first_with_all_their_fields()`
- Filtering: `test_only_rule_ids_the_search_found_are_kept()`, `test_a_made_up_rule_is_never_shown_as_a_source()`

---

## What Will NOT Change

As specified in the module prompt:

- ✗ `build_index.py`: download, cleaning, embedding, or storing logic
- ✗ `handbook_search.py`: `open_collection()` or `embed_question()`
- ✗ `handler.py`: message handling or Gemini integration
- ✗ `main.py` or `ui/`: server or UI code
- ✗ `tests/test_module2.py`: locked test file
- ✗ Dependencies: `chromadb` stays at version 1.5.9

---

## Work Sequence

1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run `uv run pytest tests/test_module2.py` to verify all pass
5. Run `uv run build_index.py` to build the index (should show 12 rules)
6. Run `uv run check.py` to verify code quality
7. Test with `ask.py` to verify end-to-end behavior

Total scope: **3 functions, approximately 60 lines of code**
