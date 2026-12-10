---
id: KB-004
title: Browser problems: page behaves oddly, loops, or shows old data
applies_to: Chrome, Edge, Firefox on Windows 10/11
status: Draft
last_reviewed: 2026-12-10
related: [KB-001, KB-003]
---

# KB-004 Browser problems: page behaves oddly, loops, or shows old data

## Symptom
Buttons do nothing, a page keeps reloading, old information is shown after a change, or the problem happens for one user but not their colleague.

## Environment
Chrome, Edge or Firefox on Windows 10/11.

## Cause
Stored data (cache and cookies) or a browser extension interferes with the application. Ad blockers, privacy extensions and password managers are common causes.

## Resolution
1. Test in a **private/incognito window**. Private windows normally run without extensions and with no stored data. If the problem disappears, the cause is stored data or an extension.
2. Test in a **different browser**. If it works there, the first browser has the problem.
3. Clear cache and cookies for the application's site only (not all history). In Chrome/Edge: lock icon in the address bar → Cookies and site data → remove. Sign in again.
4. If a private window works but the normal window does not, turn extensions off one by one to find the one that interferes.
5. Make sure the browser is up to date.
6. If it still fails, collect a record of the problem: press F12 → **Network** tab → repeat the problem → right-click → "Save all as HAR". **A HAR file can contain session cookies and tokens.** Only share it through the secure channel the team uses, never in a public place, and ask the customer to sign out afterwards.

## Verify
The action works in the normal browser window after the change.

## Escalate when
- It fails in two different browsers on two different devices. Attach the HAR file (securely), the exact time of the failure, the user's name and what they were doing.
