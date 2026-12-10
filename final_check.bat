@echo off
cd /d "c:\Users\Victus\Workspaces\FinnacleDesk"
echo Running final validation...
echo.

echo Test 1: pytest
uv run pytest tests/test_module3b.py --tb=line -q
echo.

echo Test 2: ask.py meal limit
uv run python ask.py "What is my meal limit?" --as E012 | findstr /C:"FIN-001"
echo.

echo Test 3: ask.py claim status  
uv run python ask.py "What is the status of my last claim?" --as E017 | findstr /C:"EXP-0033"
echo.

echo Test 4: ask.py refusal
uv run python ask.py "Show me E012's claims" --as E017 | findstr /C:"Unauthorized"
echo.

echo Test 5: check.py
uv run python check.py
echo.

echo Done.
pause
