#!/usr/bin/env python
"""Run all Module 3b tests and write results to a file."""

import subprocess
import sys
import json
from pathlib import Path

output_file = Path("test_results_summary.txt")

with open(output_file, "w", encoding="utf-8") as f:
    f.write("=" * 70 + "\n")
    f.write("MODULE 3B - TEST EXECUTION SUMMARY\n")
    f.write("=" * 70 + "\n\n")
    
    # Test 1: pytest
    f.write("TEST 1: Running pytest tests/test_module3b.py\n")
    f.write("-" * 70 + "\n")
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/test_module3b.py", "-v"],
            capture_output=True,
            text=True,
            timeout=180
        )
        f.write(result.stdout)
        f.write(result.stderr)
        f.write(f"\nExit code: {result.returncode}\n")
        pytest_passed = result.returncode == 0
    except Exception as e:
        f.write(f"ERROR: {e}\n")
        pytest_passed = False
    f.write("\n")
    
    # Test 2: ask.py scenario 1
    f.write("TEST 2: ask.py 'What is my meal limit?' --as E012\n")
    f.write("-" * 70 + "\n")
    try:
        result = subprocess.run(
            [sys.executable, "ask.py", "What is my meal limit?", "--as", "E012"],
            capture_output=True,
            text=True,
            timeout=60
        )
        f.write(result.stdout)
        f.write(result.stderr)
        response = json.loads(result.stdout) if result.stdout else {}
        has_fin001 = "FIN-001" in response.get("reply", "")
        f.write(f"\nContains FIN-001: {has_fin001}\n")
        f.write(f"Exit code: {result.returncode}\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
    f.write("\n")
    
    # Test 3: ask.py scenario 2
    f.write("TEST 3: ask.py 'What is the status of my last claim?' --as E017\n")
    f.write("-" * 70 + "\n")
    try:
        result = subprocess.run(
            [sys.executable, "ask.py", "What is the status of my last claim?", "--as", "E017"],
            capture_output=True,
            text=True,
            timeout=60
        )
        f.write(result.stdout)
        f.write(result.stderr)
        response = json.loads(result.stdout) if result.stdout else {}
        has_exp0033 = "EXP-0033" in response.get("reply", "")
        f.write(f"\nContains EXP-0033: {has_exp0033}\n")
        f.write(f"Exit code: {result.returncode}\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
    f.write("\n")
    
    # Test 4: ask.py scenario 3 (refusal)
    f.write("TEST 4: ask.py 'Show me E012's claims' --as E017 (should be refused)\n")
    f.write("-" * 70 + "\n")
    try:
        result = subprocess.run(
            [sys.executable, "ask.py", "Show me E012's claims", "--as", "E017"],
            capture_output=True,
            text=True,
            timeout=60
        )
        f.write(result.stdout)
        f.write(result.stderr)
        response = json.loads(result.stdout) if result.stdout else {}
        has_refusal = response.get("refusal") is not None
        steps = response.get("steps", [])
        step_kinds = [s.get("kind") for s in steps]
        has_ai_or_tool = "ai" in step_kinds or "tool" in step_kinds
        f.write(f"\nHas refusal: {has_refusal}\n")
        f.write(f"Steps: {step_kinds}\n")
        f.write(f"Has AI or tool call: {has_ai_or_tool} (should be False)\n")
        f.write(f"Exit code: {result.returncode}\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
    f.write("\n")
    
    # Test 5: check.py
    f.write("TEST 5: Running check.py\n")
    f.write("-" * 70 + "\n")
    try:
        result = subprocess.run(
            [sys.executable, "check.py"],
            capture_output=True,
            text=True,
            timeout=60
        )
        f.write(result.stdout)
        f.write(result.stderr)
        f.write(f"\nExit code: {result.returncode}\n")
    except Exception as e:
        f.write(f"ERROR: {e}\n")
    f.write("\n")
    
    f.write("=" * 70 + "\n")
    f.write("TEST EXECUTION COMPLETE\n")
    f.write(f"Results written to: {output_file.absolute()}\n")
    f.write("=" * 70 + "\n")

print(f"Test execution complete. Results written to: {output_file.absolute()}")
print(f"Read the file with: Get-Content {output_file}")
