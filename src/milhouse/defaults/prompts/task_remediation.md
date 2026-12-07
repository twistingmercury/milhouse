# Task remediation

A review of this work found problems. They are listed in the findings file `{findings_file}`.

Read that file and fix those findings, and only those findings. Do not change anything else. Do not edit the findings file.

## Finish

The last non-blank line of your output must be this JSON object, on a single line, with nothing else on that line:

{"state": "completed", "error": ""}

If you could not fix the findings, use `"state": "failed"` and a one-line `error`.
