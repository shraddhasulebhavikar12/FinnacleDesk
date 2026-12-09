# Module 2: Requirements Verification Questions

## Question 1: Rule text boundaries
When splitting the handbook into rules, where does each rule's text end?

A. At the next heading that starts with `###` (any heading, including those without rule IDs)  
B. At the next heading that matches RULE_ID_PATTERN (only headings with rule IDs like FIN-001)  
C. At the next section heading (## level)  
D. Other (please describe)

**Recommended: B** - The prompt says "A rule's text runs from the end of its heading to the start of the next heading", and the pattern matches rule headings specifically. This keeps section headings (like "## Expense rules") out of a rule's text.

[Answer]:B,From the end of its heading to the next rule heading, or to the end of the handbook.

---

## Question 2: Score calculation from Chroma distance
Chroma returns a cosine distance. How should we ensure the score stays between 0 and 1?

A. `score = 1 - distance` (assume Chroma always returns valid distances)  
B. `score = max(0, 1 - distance)` (clamp negative results to 0)  
C. `score = max(0, min(1, 1 - distance))` (clamp to [0, 1] range)  
D. Other (please describe)

**Recommended: C** - Cosine distance should be in [0, 2] range, but clamping protects against edge cases or floating-point errors that could give us scores outside [0, 1].

[Answer]:C,1 minus the cosine distance, kept between 0 and 1.

---

## Question 3: Order of rule IDs in found_rule_ids()
When the reply mentions the same rule ID multiple times, how many times should it appear in the returned list?

A. Once per mention (duplicates allowed)  
B. Only once (deduplicated, first mention wins)  
C. Only once (deduplicated, highest-scored passage wins)  
D. Other (please describe)

**Recommended: B** - The prompt says "in the order the reply first names them", which implies deduplication with first mention preserved. This matches how citations typically work.

[Answer]:B,Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 4: Whitespace handling in rule text
Should the extracted rule text be trimmed of leading/trailing whitespace?

A. Yes, trim both leading and trailing whitespace  
B. No, preserve all whitespace exactly as it appears  
C. Trim leading only  
D. Other (please describe)

**Recommended: A** - The prompt mentions "with spaces trimmed", and clean text is better for embedding and display. The full_content format shows we want clean, readable passages.

[Answer]:A

---

## Question 5: Empty or malformed passages
What should happen if RULE_ID_PATTERN matches a heading but there's no text before the next heading?

A. Include the rule with empty text  
B. Skip the rule entirely  
C. Include the rule with text = "(no text)"  
D. Other (please describe)

**Recommended: A** - Include it with empty text. The handbook shouldn't have empty rules, but if it does, the index builder shouldn't silently skip data. The embedder will handle it.

[Answer]:A,Kiro may recommend returning an empty list in every case. Check this against the list above. Suggested answer: "Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.
---

## Question 6: Case sensitivity for rule ID matching in found_rule_ids()
Should we match rule IDs case-sensitively when scanning the reply?

A. Case-sensitive only (FIN-001 matches, fin-001 doesn't)  
B. Case-insensitive (FIN-001 and fin-001 both match)  
C. Normalize to uppercase before matching  
D. Other (please describe)

**Recommended: A** - Rule IDs in the handbook are always uppercase (FIN-001, AUTO-001), and the RULE_ID pattern enforces this. Gemini should return them correctly, and we should match exactly what the search found.

[Answer]:A,Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does.

---

## Assumptions

1. **The handbook format is stable**: The pattern `### **RULE-ID Title**` won't change during this module
2. **Chroma query returns results sorted best-first**: We don't need to re-sort by distance
3. **The embedder always succeeds**: Error handling for embedding failures is in the given code
4. **TOP_K is sufficient**: 5 passages will cover most questions adequately
5. **Rule IDs are unique**: No two rules share the same ID in the handbook
