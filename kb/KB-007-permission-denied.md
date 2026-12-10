---
id: KB-007
title: "Access is denied" when opening a file or network share
applies_to: Windows 10/11 and Windows Server file shares
status: Draft
last_reviewed: 2026-12-10
related: [KB-005, KB-003]
---

# KB-007 "Access is denied" when opening a file or network share

## Symptom
A user or a service sees "Access is denied", "You do not have permission", or cannot save or open a file or folder, although the same path works for a colleague.

## Environment
Windows 10/11 and Windows Server, files on a local disk or a shared folder (`\\server\share`).

## Cause
For a shared folder, **two** sets of permissions apply: the **share permissions** and the **NTFS permissions**. The effective access is the **more restrictive** of the two. A missing group membership, a permission set only on the parent folder, or a deny entry is the usual cause.

## Resolution
1. Confirm the exact path and the exact user (or service account) that fails, and the exact message.
2. Check whether the account is in the expected groups: run `whoami /groups` as that user. A group added recently only applies after the user signs out and in again.
3. Check the NTFS permissions on the folder: `icacls "D:\Data\Project"`. Look for the user or one of their groups, and for any `(DENY)` entry. A deny entry overrides an allow.
4. For a network share, also check the share permissions: `Get-SmbShareAccess -Name <ShareName>`.
5. Compare with a colleague who has access: their groups and the entries that apply to them show the difference.
6. The folder owner or administrator changes the permission. Support does not widen access on its own; grant the **smallest** permission that solves the need (for example Modify on one folder, not Full Control on the drive).
7. Ask the user to sign out and in so that the new group membership is used.

## Verify
The user can open and save in the folder, and no broader access was granted than requested.

## Escalate when
- The permissions look correct but access is still denied (possible inheritance, encryption or antivirus issue). Attach the `icacls` and `Get-SmbShareAccess` output and the exact message.
