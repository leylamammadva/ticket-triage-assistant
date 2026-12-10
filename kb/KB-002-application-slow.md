---
id: KB-002
title: Application is slow (finding where the delay is)
applies_to: Windows 10/11 clients, any browser-based application
status: Draft
last_reviewed: 2026-12-10
related: [KB-001, KB-004]
---

# KB-002 Application is slow (finding where the delay is)

## Symptom
"The system is slow." Pages take a long time to load, actions hang, or it was fast yesterday and is slow today.

## Environment
Windows 10/11, any browser. Works, but slowly.

## Cause
Slowness has three possible locations: the **user's device**, the **network**, or the **server**. "Slow" on its own is not a diagnosis, so the first task is to make it measurable.

## Resolution
1. Make it concrete. Ask: which action is slow, how many seconds, since when, for whom, and does it happen at the same time of day?
2. Check scope. If only one user is affected, look at the device and network. If everyone on the same site is affected, look at the network. If everyone everywhere is affected, suspect the server.
3. Check the device. Open Task Manager (Ctrl+Shift+Esc) and look at CPU, memory and disk. A device at 90%+ memory or disk usage is slow for every application. Close heavy programs and test again.
4. Check the network latency. Run `ping app.example.com -n 20` and read the average and the packet loss. Packet loss above 0%, or an average that jumps around, points at the network (Wi-Fi, VPN).
5. Compare networks. Ask the user to test on a wired connection or on another network. If it is fast there, the original network is the cause.
6. Measure the application itself. In the browser press F12, open the **Network** tab, repeat the slow action and sort by **Time**. A request that spends most of its time waiting for the first byte is slow on the server side; a request that downloads slowly is a bandwidth or network problem.
7. Record the slow request (URL, time, duration) without any passwords or tokens.

## Verify
The user repeats the same action and the measured time is back to normal, or the cause is identified and named in the ticket.

## Escalate when
- Several users report the same slow action and the device and network checks are clean.
- The slow request is a server-side wait. Attach the request URL, time of day (with time zone), how long it took, and how many users are affected.
