@echo off
echo ===START_INFERENCE===
schtasks /Run /TN GillsystemsInferenceServer
ping -n 26 127.0.0.1 >nul
echo ===AFTER===
netstat -ano | findstr "LISTENING" | findstr ":8080"
if errorlevel 1 echo NO_8080_LISTENER
tasklist /FO CSV | findstr /I "llama"
if errorlevel 1 echo NO_LLAMA_PROCESS
echo ===DONE===
