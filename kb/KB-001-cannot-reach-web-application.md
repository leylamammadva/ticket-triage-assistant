---
id: KB-001
title: Cannot reach a web application (page will not load)
applies_to: Windows 10/11 clients, any browser-based application
status: Draft
last_reviewed: 2026-12-10
related: [KB-002, KB-004, KB-008]
---

# KB-001 Cannot reach a web application (page will not load)

## Symptom
The browser shows "This site can't be reached", "Server not found", "Connection timed out" or a blank page. Other websites may or may not work.

## Environment
Windows 10/11, any browser. The application is reached over HTTPS (port 443).

## Cause
The failure is in one of three layers. Finding the layer is the whole job:
1. **Name resolution (DNS):** the name does not turn into an IP address.
2. **Connectivity:** the IP address cannot be reached (network, VPN, firewall).
3. **The application:** the server answers but returns an error.

## Resolution
1. Ask: does it fail for everyone or only this user? Does it fail on another device or network (for example a phone on mobile data)? If it works elsewhere, the cause is local to the user.
2. Test name resolution. In PowerShell: `Resolve-DnsName app.example.com`. If it fails or returns an unexpected address, go to step 3. If it returns an address, go to step 4.
3. Clear the local DNS cache with `ipconfig /flushdns` and test again. If it still fails, check the DNS servers with `ipconfig /all`; if the user is on a VPN, ask them to disconnect and reconnect. If the name still does not resolve, escalate (see below).
4. Test the connection to the port: `Test-NetConnection app.example.com -Port 443`. Read `TcpTestSucceeded`.
   - `True`: the network path is fine. Go to step 6.
   - `False`: something between the user and the server blocks or drops the traffic. Go to step 5.
5. Run `tracert app.example.com` and note where it stops. If it stops inside the customer's own network, the customer's network team must check the firewall or proxy. If it stops outside, it is likely an internet or provider issue.
6. If the port is reachable, try another browser and a private window, then follow KB-004. If the browser shows a certificate warning, follow KB-008.

## Verify
`Test-NetConnection` shows `TcpTestSucceeded : True` and the page loads for the user.

## Escalate when
- DNS returns the wrong address for everyone, or does not resolve for anyone.
- The port is reachable from other networks but never from this customer's network (send the `tracert` output and the time of the test).
- The status page shows an incident. Attach the results of steps 2, 4 and 5 and the exact time of the test.
