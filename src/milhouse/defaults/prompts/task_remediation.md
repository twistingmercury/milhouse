# Task remediation

A review of this work found problems. They are listed in the findings file `{findings_file}`.

Read that file and fix those findings, and only those findings. Do not change anything else. Do not edit the findings file.

When a finding is a wrong behavior, adding a test for it is part of the fix. Add a test that fails without your fix and passes with it, so the bug cannot come back. Write the test even when the task's own prompt limits which tests to write, and run it both ways to confirm.

The task's own prompt follows the Finish section, under its own heading. It is context only: fix just the findings, and do not redo the task.

## Finish

The last non-blank line of your output must be this JSON object, on a single line, with nothing else on that line:

{"state": "completed", "error": ""}

If you could not fix the findings, use `"state": "failed"` and a one-line `error`.

## The task's own prompt
