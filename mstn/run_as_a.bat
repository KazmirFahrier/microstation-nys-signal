@echo off
rem usage: run_as_a.bat <TaskName> <ps1 path> [args]
powershell -NoProfile -ExecutionPolicy Bypass -Command "$a=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File %2 %3'; $p=New-ScheduledTaskPrincipal -UserId 'a' -LogonType Interactive; Register-ScheduledTask -TaskName '%1' -Action $a -Principal $p -Force | Out-Null; Start-ScheduledTask -TaskName '%1'; 'started %1'"
