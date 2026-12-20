---
name: code-review-feature
description: Runs parallel security and quality code review for a specific JobTrack feature. Pass the spec name as argument e.g. /code-review-feature 03-login-logout
allowed-tools: shell(git diff), shell(git diff --staged), shell(git status --short)
---

Run the full code review pipeline for the feature 
specified in $ARGUMENTS (the spec name, without the `.md` 
extension). If `$ARGUMENTS` appears empty or unsubstituted, 
use the spec name given in the user's message, if any.

If no spec name is provided, stop immediately and say:
"Please provide a spec name. Usage: /code-review-feature 
<spec-name> e.g. /code-review-feature 03-login-logout"

Check that `.github/specs/$ARGUMENTS.md` exists (use a file 
tool). If it does not exist, stop immediately and say:
"Spec file not found at .github/specs/$ARGUMENTS.md. 
Please check the spec name and try again."

## Pre-flight Check

Before invoking any subagents, collect the changes:
- Run `git diff` for unstaged changes
- Run `git diff --staged` for staged changes
- Run `git status --short` and read any untracked files 
  (`??`) that belong to the feature, since they do not 
  appear in `git diff`. Ignore `jobtrack.db`, caches, and 
  other git-ignored or generated files.
- Combine everything into a single set of changes

If there are no changes at all, stop immediately and say:
"No changes detected. Implement the feature before 
running code review."

---

## Step 1: Parallel Review

Invoke both subagents simultaneously (in the same turn) 
with the same context:

**JobTrack-security-reviewer** receives:
- The combined changes from the pre-flight check
- Spec file for context: `.github/specs/$ARGUMENTS.md`
- Source files to reference: `app.py` and 
  `database/` directory
- Instruction: Review only the changed code for 
  security vulnerabilities. Do not comment on quality 
  or style.

**JobTrack-quality-reviewer** receives:
- The combined changes from the pre-flight check
- Spec file for context: `.github/specs/$ARGUMENTS.md`
- Source files to reference: `app.py`, `database/` 
  directory, and `templates/` directory
- Instruction: Review only the changed code for quality, 
  Flask best practices, and maintainability. Do not 
  comment on security concerns.

Both subagents must run in parallel. Do not wait for 
one to finish before starting the other.

---

## Step 2: Unified Report

Once both subagents have completed, combine their 
findings into a single unified report. De-duplicate 
any overlapping findings — if both agents flagged the 
same line for different reasons, merge them into one 
finding with both perspectives noted.

Structure the combined report as:

```markdown
## Code Review Report — $ARGUMENTS

### Security Findings
<JobTrack-security-reviewer output>

### Quality Findings
<JobTrack-quality-reviewer output>

### Combined Action Plan
Ordered checklist of everything that needs to be fixed,
prioritized by severity:

1. Critical/High security findings
2. Quality CHANGES REQUESTED items
3. Medium/Low security findings
4. Quality APPROVED WITH SUGGESTIONS items

### Overall Verdict
One of:
- APPROVED — ready to commit
- APPROVED WITH SUGGESTIONS — can commit, address
  suggestions in future steps
- CHANGES REQUESTED — must fix before committing,
  see action plan above
```

---

## Step 3: Ask for Approval

After presenting the unified report, ask:

"Do you want me to implement the action plan now?"

Wait for explicit user confirmation before making 
any changes. Do not touch any files until the user 
approves.

---

## Rules
- Do NOT edit any files before user approval
- Do NOT start one reviewer before the other — 
  both must run in parallel
- Do NOT skip the pre-flight check
- Do NOT proceed if the spec file at 
  `.github/specs/$ARGUMENTS.md` does not exist — 
  report it and stop
- If either subagent fails or returns no output, 
  report it and do not present a partial review 
  as complete
