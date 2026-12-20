---
name: test-feature
description: Writes and runs tests for a specific JobTrack feature. Pass the spec name as argument e.g. /test-feature 05-backend-connection
allowed-tools: shell(python -m pytest)
---

Run the full testing pipeline for the feature specified 
in $ARGUMENTS (the spec name, without the `.md` extension).
If `$ARGUMENTS` appears empty or unsubstituted, treat it as 
the spec name given in the user's message, if any.

Define `<slug>` as the spec name with hyphens replaced by 
underscores (e.g. `05-backend-connection` becomes 
`05_backend_connection`). The test file is always 
`tests/test_<slug>.py`.

If no spec name is provided, stop immediately and say:
"Please provide a spec name. Usage: /test-feature 
<spec-name> e.g. /test-feature 05-backend-connection"

Check that `.github/specs/$ARGUMENTS.md` exists (use a file 
tool, not a guess). If it does not exist, stop 
immediately and say:
"Spec file not found at .github/specs/$ARGUMENTS.md. 
Please check the spec name and try again."

---

## Step 1: Write Tests

Invoke the **JobTrack-test-writer** subagent with the 
following context:

- Spec file to base tests on: 
  `.github/specs/$ARGUMENTS.md`
- Source files to read for structure:
  - `app.py`
  - `database/` directory
- Output test file to create:
  `tests/test_<slug>.py`
- If `tests/` or `tests/conftest.py` does not exist, create 
  them. The conftest must provide a Flask test-client fixture 
  that uses a temporary SQLite DB, never the real `jobtrack.db`.
- Instruction: Write tests based on what the spec says 
  the feature SHOULD do. Do NOT derive test logic from 
  reading the implementation. Cover happy paths, edge 
  cases, auth guards, validation errors, and DB side 
  effects.

Wait for JobTrack-test-writer to fully complete and 
confirm the test file has been written before 
proceeding to Step 2.

---

## Step 2: Run Tests

Once JobTrack-test-writer has finished, invoke the 
**JobTrack-test-runner** subagent with the following 
context:

- Test file to execute:
  `tests/test_<slug>.py`
- Spec file for context:
  `.github/specs/$ARGUMENTS.md`
- Source files to analyze against when diagnosing 
  failures:
  - `app.py`
  - `database/` directory
- Run command:
  `python -m pytest tests/test_<slug>.py -v`
- Instruction: Run ONLY the specified test file. Do 
  NOT run the full test suite. Analyze any failures by 
  cross-referencing the test code, the spec, and the 
  source files. Classify each failure as a bug or a 
  missing feature.

---

## Handoff Rules

- Do NOT start Step 2 until Step 1 is fully complete
- Do NOT attempt to fix any code regardless of what 
  the test results show
- Do NOT run any tests beyond `tests/test_<slug>.py`
- If JobTrack-test-writer reports it could not write 
  the test file, stop and report the reason — do NOT 
  proceed to Step 2

---

## Final Output

After both subagents complete, produce a combined 
summary:

### Testing Pipeline Report — $ARGUMENTS

**Step 1 — Tests Written**
- List each test written with a one-line description 
  of which spec requirement it validates

**Step 2 — Test Results**
- Mirror the JobTrack-test-runner's structured report

**Verdict**
One of:
- ✅ Ready for code review — all tests pass
- ❌ Needs fixes — list the failing tests and their root causes