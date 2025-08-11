@echo off
echo ========================================
echo Gemini Model Testing Suite
echo ========================================
echo.

echo Running Quick Test...
python quick_gemini_test.py
echo.

echo Running Full Diagnostic Test...
python test_gemini_debugger.py
echo.

echo Tests completed! Check gemini_debug_results.json for detailed results.
pause
