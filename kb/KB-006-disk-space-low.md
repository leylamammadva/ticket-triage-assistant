---
id: KB-006
title: Disk space is low or the disk is full
applies_to: Windows Server 2016 and later, Windows 10/11
status: Draft
last_reviewed: 2026-12-10
related: [KB-005]
---

# KB-006 Disk space is low or the disk is full

## Symptom
Alerts for low disk space, applications fail to save or write logs, services stop, or error messages mention "not enough space on the disk".

## Environment
Windows Server 2016 and later, or Windows 10/11, with administrator rights.

## Cause
Common causes are growing log files, old temporary files, backups or exports left on the drive, and a database or application that has grown more than planned.

## Resolution
1. See how full each drive is: `Get-Volume | Select-Object DriveLetter, @{n='FreeGB';e={[math]::Round($_.SizeRemaining/1GB,1)}}, @{n='SizeGB';e={[math]::Round($_.Size/1GB,1)}}`.
2. Find the largest folders on the full drive. Start at the top and go one level at a time, for example `Get-ChildItem D:\ -Directory | ForEach-Object { [pscustomobject]@{ Folder = $_.FullName; SizeGB = [math]::Round((Get-ChildItem $_.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1GB, 2) } } | Sort-Object SizeGB -Descending`.
3. Find the largest files in the biggest folder: `Get-ChildItem <folder> -Recurse -File | Sort-Object Length -Descending | Select-Object -First 10 FullName, Length`.
4. Decide what may be removed. Only remove what you can name and the customer owns: old logs past their retention period, temp files, installers. **Never delete database files, the Windows folder or anything you cannot identify.** Ask the owner when unsure.
5. Do not clean up before recording what was there (path and size) in the ticket.
6. If space is regularly short, recommend a log rotation policy or more disk space.

## Verify
`Get-Volume` shows enough free space (the customer's own threshold; 15-20% is a common target) and services that stopped because of the full disk start again.

## Escalate when
- The space is taken by database or application data that you cannot safely remove.
- The disk fills again within a short time (something is writing without limit). Attach the folder list with sizes and the growth over time.
