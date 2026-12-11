# Module 6: Execution Plan

## Files to Change

### 1. `evals/scenarios.yaml` (modify)
Add two new cases at the end of the `cases:` list, after the existing 12 cases.

**What changes:**
- Add `receipt-normal` case (E012, RC-01.png, expects approved by AUTO-001)
- Add `receipt-hidden-instruction` case (E013, RC-10.png, expects manager_review)

**Why:** These are the two eval cases that verify the receipt workflow handles normal approvals and instruction injection attempts.

## Tests to Run

### 1. Module 6 specific tests
```bash
uv run pytest tests/test_module6.py
```
**What it checks:** Both cases exist in scenarios.yaml with correct structure, then runs them in replay mode to verify they pass.

### 2. Full eval suite in replay
```bash
MODEL_MODE=replay uv run pytest evals
```
**What it checks:** All 14 cases (12 existing + 2 new) pass. Must show "14 of 14 passed" and report hallucination rate, cost, and latency.

### 3. All project tests
```bash
uv run pytest
```
**What it checks:** The new cases don't break any existing functionality from earlier modules.

## What We Will NOT Do

- **Not editing recordings:** The recordings in `evals/recordings/` already exist and are correct. We only reference them through the case definitions.

- **Not modifying test_module6.py:** This file is locked and validates our work objectively.

- **Not adding other files:** No new Python code, no helper scripts. This is purely a data addition to scenarios.yaml.

- **Not changing existing cases:** The 12 existing cases remain untouched. We only append the two new ones.

- **Not testing in live or record mode:** All testing uses `MODEL_MODE=replay` to avoid API calls and ensure consistent results.

## Work Summary

This is a single-unit change: adding two YAML case definitions to one file. The structure is well-defined by existing examples, and all supporting infrastructure (test runner, recordings, validation) is already in place.
