@echo off
REM Скрипт запуска для УВМ (Вариант №6)

if "%~1"=="" (
    echo Использование:
    echo   run.bat assemble ^<source.asm^> ^<output.bin^> [--test]
    echo   run.bat run ^<input.bin^> ^<dump.xml^> ^<start-end^>
    echo   run.bat test
    exit /b 1
)

if "%~1"=="assemble" (
    shift
    python src\assembler.py %1 %2 %3 %4 %5
    exit /b %errorlevel%
)

if "%~1"=="run" (
    shift
    python src\interpreter.py %1 %2 %3
    exit /b %errorlevel%
)

if "%~1"=="test" (
    python tests\test_stage1.py
    python tests\test_stage2.py
    python tests\test_stage3.py
    python tests\test_stage4.py
    python tests\test_stage5.py
    exit /b %errorlevel%
)

echo Неизвестная команда: %1
exit /b 1