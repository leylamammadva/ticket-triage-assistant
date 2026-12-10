---
id: KB-005
title: A Windows service is stopped or will not start
applies_to: Windows Server 2016 and later, Windows 10/11
status: Draft
last_reviewed: 2026-12-10
related: [KB-006, KB-007]
---

# KB-005 A Windows service is stopped or will not start

## Symptom
A feature stops working, a monitoring alert says a service is down, or starting the service shows "Error 1053: The service did not respond in a timely fashion" or "the service started and then stopped".

## Environment
Windows Server 2016 and later, or Windows 10/11, with administrator rights.

## Cause
A service stops or fails to start for a small number of reasons: a dependency is not running, the account it runs as has an expired password or too few rights, a file or port it needs is unavailable, the disk is full, or a configuration file is broken.

## Resolution
1. Check the state in PowerShell: `Get-Service -Name <service name>`. Note the `Status`.
2. Read the dependencies: `Get-Service -Name <service name> -DependentServices` and `(Get-Service <service name>).ServicesDependedOn`. Start any dependency that is stopped first.
3. Try to start it: `Start-Service -Name <service name>`. Record the exact error.
4. Read the cause in the logs. Open Event Viewer → Windows Logs → System, and filter on source **Service Control Manager**. Or in PowerShell: `Get-WinEvent -LogName System -MaxEvents 50 | Where-Object { $_.LevelDisplayName -eq 'Error' } | Select-Object TimeCreated, Id, Message`. The Application log may contain the application's own error.
5. Match the cause:
   - Logon failure → the service account password changed or expired. The administrator updates it under Services → Properties → Log On.
   - Disk full or file locked → follow KB-006 or KB-007.
   - Port already in use → find the process with `netstat -ano | findstr :<port>`.
6. After the fix, start the service and check the log for a clean start.

## Verify
`Get-Service` shows `Running`, no new errors appear in the System log for ten minutes, and the feature works.

## Escalate when
- The service stops again within minutes after being started.
- The error message points at an application bug. Attach the event IDs, the time of each failure, and the log excerpt (with sensitive data removed).
