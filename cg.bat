echo on
SET CurrentDir = %~dp0
ECHO %CurrentDir%
python cg.py %CurrentDir%
