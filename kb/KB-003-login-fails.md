---
id: KB-003
title: User cannot log in
applies_to: Any web application with username/password sign-in
status: Draft
last_reviewed: 2026-12-10
related: [KB-004]
---

# KB-003 User cannot log in

## Symptom
The user enters their credentials and gets "invalid username or password", "account locked", "access denied", or the sign-in page simply reloads.

## Environment
Any web application with username and password sign-in, optionally with multi-factor authentication (MFA).

## Cause
The message determines the cause:
- **Invalid username or password:** typo, wrong account, expired password, or the user is on an old saved password.
- **Account locked:** too many failed attempts.
- **Access denied after a correct sign-in:** the account exists but has no permission.
- **Sign-in page reloads:** browser cookies or cache.

## Resolution
1. Ask for the exact message. Do not ask for the password and never accept it in a ticket or chat.
2. Confirm the username, and that the user is using the correct address of the application for their organization.
3. For a password error: ask the user to type the password in a visible field (for example the show-password icon) to rule out typos and caps lock, and to remove any old saved password from the browser.
4. For a locked account or expired password, a customer administrator must unlock the account or send a reset link. Support never asks for a password and never sets one over chat or email. Direct the user to the self-service reset or to their administrator.
5. For MFA problems, check that the device clock is correct (one-time codes depend on it) and that the user is using the right authenticator entry.
6. For "access denied" after a correct sign-in, this is a permissions question. Ask the customer admin to check the user's group and role.
7. If the sign-in page reloads with no message, follow KB-004.

## Verify
The user signs in and sees their normal start page.

## Escalate when
- Several users cannot sign in at the same time (possible service or identity-provider problem).
- The sign-in service shows an error code instead of a normal message. Attach the code, the time (with time zone), the username (not the password) and the browser.
