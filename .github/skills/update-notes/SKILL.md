---
name: update-notes
description: Update notes.txt in the project root with a neatly formatted log of what we are working on
argument-hint: "[optional focus or extra note]"
allowed-tools: Read, Edit, Bash(git:*)
---

Maintain `notes.txt` in the project root as a running, easy-to-read log of the work done in this repository.

User input: $ARGUMENTS

## Step 1 — Gather context
- Review what was done in the current conversation (features, fixes, decisions).
- Run `git branch --show-current` and `git status --short` to capture the branch and changed files.
- If `notes.txt` exists, read it first. If not, create it with the header from Step 3.

## Step 2 — Write the entry
Add a new dated entry at the TOP of the log section (newest first). Never delete or rewrite earlier entries. If an entry for the same topic and date already exists, update it instead of duplicating it.

Use this exact layout:

```
==================================================
 <YYYY-MM-DD> — <Short title of what we are doing>
==================================================

Branch : <branch name>
Status : <In progress | Done | Blocked>

WHAT WE ARE DOING
-----------------
<1-3 plain-English sentences on the goal.>

WHAT WAS DONE
-------------
- <change 1>
- <change 2>

FILES TOUCHED
-------------
- <path> — <what changed>

DECISIONS / NOTES
-----------------
- <why something was done a certain way, gotchas>

NEXT STEPS
----------
- <what remains>
```

Omit a section only if it has nothing to say. If $ARGUMENTS is provided, include it under DECISIONS / NOTES or use it as the focus of the entry.

## Step 3 — File header (only when creating notes.txt)
```
JOBTRACK — PROJECT NOTES
Running log of what we are working on. Newest entries first.
```

## Rules
- Plain text only, no markdown tables; keep lines under ~80 characters.
- Simple, non-technical wording where possible; short bullets.
- Do not include secrets, passwords or personal data.
- Never edit any file other than `notes.txt`.

## Step 4 — Confirm
Reply with one line: the entry title and that `notes.txt` was updated.
