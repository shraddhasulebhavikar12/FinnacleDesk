import sys
print("Checking syntax...")

try:
    import guard
    print("[OK] guard.py imports successfully")
except Exception as e:
    print(f"[ERROR] guard.py: {e}")
    sys.exit(1)

try:
    import agent
    print("[OK] agent.py imports successfully")
except Exception as e:
    print(f"[ERROR] agent.py: {e}")
    sys.exit(1)

print("\n[SUCCESS] Both modules import without errors")
