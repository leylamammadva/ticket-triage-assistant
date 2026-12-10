---
id: KB-009
title: Application cannot connect to a SQL Server database
applies_to: SQL Server (default and named instances), Windows
status: Draft
last_reviewed: 2026-12-10
related: [KB-001, KB-005]
---

# KB-009 Application cannot connect to a SQL Server database

## Symptom
The application reports "cannot connect to database", "server was not found or was not accessible", "login failed for user" or a timeout.

## Environment
SQL Server (default or named instance) reached from a Windows application server or workstation.

## Cause
The wording of the message separates the cases:
- **"server was not found / not accessible"** → name, network, port or the SQL Server service itself.
- **"Login failed for user"** → the server was reached, but the account or password is wrong, or the account has no access to that database.
- **Timeout** → network or firewall, or the server is overloaded.

## Resolution
1. Record the exact error message, the server name or instance, and the time.
2. Test name resolution and the port from the machine that fails: `Test-NetConnection <server> -Port 1433`. A default instance uses TCP 1433; a named instance uses a dynamic port found through the SQL Browser service (UDP 1434).
3. If the port is not reachable, check that the SQL Server service is running (see KB-005) and that a firewall is not blocking the port.
4. If the port is reachable, test a login with a minimal query: `sqlcmd -S <server> -Q "SELECT 1"` (Windows authentication) or add `-U <user>` for SQL authentication. The result tells you whether the problem is the application or the account.
5. For "login failed", read the state code in the SQL Server error log. State 8 usually means a wrong password; state 38 means the database does not exist or is not accessible to the account; state 18 means the password must be changed.
6. For named instances, confirm that SQL Browser is running if the connection string does not contain a port.

## Verify
`sqlcmd -S <server> -Q "SELECT 1"` returns `1` and the application connects.

## Escalate when
- The SQL Server service is running and the port is reachable, but the login still fails with the right credentials.
- The server shows errors in its log. Attach the error number, state, message and the time.
