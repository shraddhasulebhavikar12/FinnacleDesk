# Module 2: Code Generation Plan

## Step 1: Implement split_into_rules() in build_index.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with positions
- [x] Extract rule_id (group 1) and title (group 2) from each match
- [x] For each rule, extract text from end of heading to start of next heading (or end of text)
- [x] Strip leading/trailing whitespace from text
- [x] Build dict with rule_id, title, text, and full_content = f"{rule_id} {title}\n\n{text}"
- [x] Return list of dicts in handbook order
- [x] Verify: handles last rule correctly (text goes to end of document)
- [x] Verify: empty text between headings results in empty string, not error

## Step 2: Implement search() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Call `embed_question(question)` to get query vector
- [x] Call `open_collection()` to get Chroma collection
- [x] Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` 
- [x] Extract ids, distances, and metadatas from query result
- [x] Build list of dicts, each with rule_id, title, text, source from metadata
- [x] Add score field: `max(0, min(1, 1 - distance))` for each passage
- [x] Return list (Chroma returns results best-first, so no sorting needed)
- [x] Verify: score is clamped between 0 and 1
- [x] Verify: all required fields present (rule_id, title, text, source, score)

## Step 3: Implement found_rule_ids() in handbook_search.py
- [x] Read the existing function signature and docstring
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs from reply text
- [x] Build set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs to only those in valid set
- [x] Deduplicate while preserving order: `list(dict.fromkeys(filtered_ids))`
- [x] Return list of strings
- [x] Verify: made-up IDs (like FIN-099) are filtered out
- [x] Verify: order matches first mention in reply
- [x] Verify: duplicates are removed

## Step 4: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass except the live test (which is skipped)
- [x] If any test fails, debug and fix before proceeding

## Step 5: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify output ends with "Rules indexed: 12"
- [x] Check that chroma_data/ directory is created

## Step 6: Run code quality checks
- [ ] Run `uv run check.py`
- [ ] Verify all checks pass
- [ ] Fix any linting or formatting issues

## Step 7: Test end-to-end with ask.py
- [ ] Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] Verify FIN-001 appears in citations
- [ ] Verify only rule IDs mentioned in reply appear as citations
- [ ] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [ ] Verify no citation for FIN-099 (made-up ID)

## Step 8: Write test report
- [ ] Document test results with actual output
- [ ] Quote pytest summary line
- [ ] Quote build_index.py final line
- [ ] Quote check.py results
- [ ] Include ask.py output samples
