@echo off
echo ===GAMES===
tasklist /FO CSV | findstr /I "steam epic ubisoft origin battle java Unity UnrealEditor"
if errorlevel 1 echo NO_GAME_LAUNCHERS
echo ===PORT===
netstat -ano | findstr "LISTENING" | findstr ":8080"
if errorlevel 1 echo NO_8080_LISTENER
echo ===LLAMA===
tasklist /FO CSV | findstr /I "llama"
if errorlevel 1 echo NO_LLAMA_PROCESS
echo ===DONE===
