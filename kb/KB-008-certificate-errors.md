---
id: KB-008
title: Browser shows a certificate or "connection is not private" warning
applies_to: Any HTTPS site, Chrome/Edge/Firefox on Windows 10/11
status: Draft
last_reviewed: 2026-12-10
related: [KB-001]
---

# KB-008 Browser shows a certificate or "connection is not private" warning

## Symptom
The browser shows "Your connection is not private", `NET::ERR_CERT_DATE_INVALID`, `NET::ERR_CERT_COMMON_NAME_INVALID` or `NET::ERR_CERT_AUTHORITY_INVALID`.

## Environment
Any HTTPS site, Chrome, Edge or Firefox on Windows 10/11.

## Cause
A certificate must be valid in time, issued for the name that is being visited, and issued by an authority the device trusts. Each error code matches one of these checks. Rarely, a wrong date on the user's own device causes the date error.

## Resolution
1. Read the error code, not just the warning. Do **not** tell the user to click "Proceed anyway"; the warning is the purpose of the check.
2. Check the device date, time and time zone first. A wrong clock makes valid certificates appear expired or not yet valid.
3. Match the error code:
   - `ERR_CERT_DATE_INVALID` → the certificate is expired (or the device clock is wrong). Open the certificate (lock icon → Connection is secure → Certificate) and read **Valid from / to**.
   - `ERR_CERT_COMMON_NAME_INVALID` → the certificate does not cover the name in the address bar. Check that the user typed the correct address.
   - `ERR_CERT_AUTHORITY_INVALID` → the issuer is not trusted. This is common behind a company proxy or an inspecting firewall that substitutes its own certificate. Ask whether the user is on the company network or a public Wi-Fi.
4. Compare with another network. If the warning disappears on a different network, the network (proxy, public Wi-Fi) is changing the certificate.
5. For a system that you own, check the certificate from the command line: `openssl s_client -connect app.example.com:443 -servername app.example.com` and read the `Not After` date with `openssl x509 -noout -dates`.
6. An expired or mismatched certificate on the server side must be renewed or corrected by the owner of that server.

## Verify
The page opens with no warning and the lock icon shows a valid certificate.

## Escalate when
- The certificate is expired or issued for the wrong name on the service itself, for all users. Attach the error code, the "Valid to" date, and the address.
