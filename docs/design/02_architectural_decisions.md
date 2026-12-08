---
version: 94
date: 2026-12-08
notes: "ADR-030 says the missing-marker refusal holds when a task in the file opts in, and otherwise the prompts are not read. Earlier: ADR-030 is amended: the task is saved completed before issues are filed, and a v0.6.x placeholder prompt is replaced on the next real run; ADR-031's status drops the placeholder sentence. Earlier: ADR-030 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted. Earlier: ADR-030 is amended: the task remediation is given only the findings that need a change, and the lifecycle is confirmed as drawn. Earlier: ADR-028 carries an Amended by note for ADR-041: read milhouse where it says alr, and the rehearsal and final tags are v0.6.1rc1, v0.6.1rc2, and v0.6.1. Earlier: ADR-041 after the review of the built rename: no lock file is named (the tool takes none, ADR-026), the checks for the variable names are the ones that exist, and `.gitignore` keeps `.alr/` for the old run folders. Earlier: Adds ADR-041 (Proposed): the tool is renamed from alr to milhouse as a fresh install, with no migration and no old names kept; the written history stays as it was and the living docs change; one build-passing task for the code and tests; the title carries a note about the old name. Earlier: ADR-040 says the view always stops on SIGHUP and why, that plain mode keeps a run alive past a closed terminal when SIGHUP is ignored, and corrects its limits; ADR-013 carries an Amended by note. Earlier: ADR-040 records that the view's output thread no longer freezes alr when its terminal goes away. Earlier: ADR-040 says what the view does after a signal stop, that only the first stop sets the exit code, that --validate and the dry run share the ignore rule, and its limits; ADR-036 carries an Amended by note, and the two older ADRs that name only SIGINT and SIGTERM point to ADR-040. Earlier: ADR-040 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted; ADR-025's Stopped row names 129 (SIGHUP); ADR-036 no longer says task sessions do not handle SIGHUP and says a real run handles SIGHUP (ADR-040). Earlier: Adds ADR-040 (Proposed): SIGHUP stops a run like SIGTERM, in plain mode and the view, exit 129 (issue #63); ADR-025 carries an Amended by note. Earlier: ADR-039 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted. Earlier: Adds ADR-039 (Proposed): alr gives every task session its own id and, when a session exits 0 without a result line, resumes it once to ask for only that line; a session still without one fails with its own error (issue #51); ADR-025 carries an Amended by note. Earlier: ADR-037 carries an Amended by note for ADR-038 and no longer says three forced keys. Earlier: ADR-037 is Accepted and built. Earlier: ADR-038 is Accepted and built. Earlier: ADR-038 is new and Proposed: alr forces autoAllowBashIfSandboxed on for a sandboxed run (issue #68), a fourth forced key; ADR-032 carries an Amended by note. Earlier: ADR-037 says a read-only folder, not a read-only file, is what stops an update, since the new file is renamed over the old. Earlier: ADR-037 is new and Proposed: alr owns the shipped sandbox files (tight.json and large.json), overwrites them when they differ, and the shipped Large gains the cache folders and hosts from issue #49; ADR-032 carries an Amended by note. Earlier: ADR-036 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted. Earlier: ADR-036 after the fourth review round: a reply without a trailing newline survives a cancelled read, a dead terminal cannot replace the review's result, a skill the sync could not update fails the review, and the review session states the limit that a process started with `setsid` is not stopped. Earlier: ADR-036 after the third review round: the first mention of the stop lines in the review log now names SIGHUP too, and the review session states the limit that a SIGTERM landing during a very large synchronous print is not seen until the print ends. Earlier: ADR-036 has the review run on engine/proc.py in the dry run's async path instead of its own process handling: stops at any point write the log, SIGHUP is handled for --validate (task sessions are #63), SIGKILL is a stated limit, replies print safely under any encoding, paths are quoted, signal deaths read like task sessions', and the writing skill runs --validate in the background. Earlier: ADR-036 has the review session use temporary files instead of pipes, which fixes a finished review turning into a time out when a background child holds the output open (#61). Earlier: ADR-036 after the review of the built flag: --validate also adds missing sandbox files; a missing skill after the sync fails the review before it starts; the reply prints before the log is written and a log failure is a warning; log names get a suffix and are created exclusively; a stop writes a stopped by line; the session has its own process group and MCP tools are denied; the writing skill reports a Bash time out. Earlier: ADR-036 has --validate sync the bundled skills first, as a real run does, so the review always uses the current skill; ADR-035 carries an Amended by note. Earlier: ADR-036 follows the owner's rule that the review runs only when the dry run is clean (no refusal, no warning, with or without --strict) and says so with a review-skipped line; it also fixes when a missing claude is found, adds the read access for the run folder and sandbox folder, limits the skill's fallback to exit 2, and records that Claude's usual settings load. Earlier: Adds ADR-036 (Proposed): --validate runs the dry run and then a fresh read-only claude session with the alr-task-review skill; the findings print as they came and go to logs/review-<timestamp>.log; a review that cannot finish exits 1; a --strict refusal skips the review; step 9 of alr-task-file goes. It amends ADR-033. Earlier: ADR-035 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted. Earlier: ADR-035 after the review of the built sync: a replace renames the old folder aside and puts it back on failure, identical compares folders and symlinks too, warning and Updated lines are on different streams and not ordered, and a missing home folder gets one skills-folder warning. Earlier: ADR-035 records why a symlink at a bundled name is replaced. Earlier: ADR-035 marks the CLAUDE_CONFIG_DIR skills folder as unverified against the Claude Code docs. Earlier: ADR-035 follows CLAUDE_CONFIG_DIR for the skills folder and records that the last alr to run wins when two versions share a machine. Earlier: Adds ADR-035 (Proposed): alr syncs its bundled skills at startup by name, replaces a symlink or file at those names with a warning, warns and goes on when a sync fails, reports in a dry run, and removes --install-skill; it supersedes ADR-016 and the installer paragraph of ADR-033. Earlier: ADR-034 is Accepted and built: its status reads Accepted. Built., and its Decision Summary row says Accepted. Earlier: ADR-034 after a builder check: a --strict refusal exits 3 like every refusal; rules 3 and 4 also read the shared prompt; completed tasks are skipped; --yolo prints the skipped-rules line; rule 3 cuts a span at its operators and globs each part; the text field has fixed phrases for what is missing; each line of a fenced block is a code span. Earlier: Adds ADR-034 (Proposed): --dry-run gets a second pass of six deterministic warnings over the prompts and commands (finish-block, completion-criteria, excluded-command-wrapped, inline-variable, task-file-mentioned, no-check), a skipped-sandbox line, and --strict, which refuses with the new reason task-file-warnings; real runs are unchanged. Earlier: Adds ADR-033 (Accepted): a second bundled skill, alr-task-review, reads a task file before a run and reports six kinds of problem as one-line findings; alr-task-file runs it as its step 9 and acts on nothing; --install-skill copies every bundled skill folder. ADR-016 carries an Amended by note. Earlier: ADR-032 matches the code: the dry-run line is `sandbox settings: <path> (<name>; added on a real run)`, a refused sandbox file names the flag and the file, and the dialog marks every file the run would refuse (`not valid JSON`, `sandbox is not an object`, or `cannot be read`). Earlier: ADR-032 reserves the sandbox name `custom` beside `yolo`: custom.json is not listed and --sandbox custom is an unknown name, because `default: custom` is refused as the old config mode and the same name must not work by flag. Earlier: ADR-032 is Accepted: sandbox files are built. ADR-009 and ADR-027 are Superseded by ADR-032 (status lines and Decision Summary), ADR-031 carries an Amended by note, and the text of ADR-032 says what the code does: the flag conflicts are raised when the permissions are resolved, not by argparse; the run folder notice prints after the files are added and only for a --dir folder; added files print as Added <path> and are linked into place from a dot-named temporary file; the plain no-choice message and the dialog labels are quoted. Earlier: Adds ADR-032 (Proposed): sandboxes are files in ~/.local/alr/sandboxes/, tight.json and large.json shipped and added when missing, never overwritten, picked by name with --sandbox, the config default, or the dialog; the run log keeps sandbox_settings; a dry run reads a missing shipped file from the package; on acceptance it supersedes ADR-009 and ADR-027 (switches, presets in code, writing the run folder's sandbox.json) and amends ADR-031. Earlier: ADR-027 \"Run Docker\" also sets sandbox.excludedCommands to docker *, ./build/build.sh, and ./build/build.sh *, and a top-level permissions.allow for the same three commands as Bash rules (#47): an excluded command still goes through the permission check, which an unattended session cannot answer, and build.sh calls docker, so it must run outside the sandbox too. The weakening is no larger than before, since docker run -v /:/host already reached everything. Earlier: ADR-031 \"Created all at once\" says what the code does: the atomic rename, not the copy order, keeps a folder whole; the loser of a race exits 0 and asks for a rerun rather than reading the winner's folder; the folder is created with mode 0700. Earlier: ADR-031 rewritten for the first-run flow as built: a startup check, a [y/N] question, exit 0 after setup, the refusal config-setup-missing on no or no terminal (and for --dry-run), nothing printed ahead of a refusal, the sandbox default applied only when a folder is known with Tight pre-selected otherwise, a shipped config.yaml without a sandbox section (the section is optional), and the folder created all at once; its Decision Summary row is Accepted. Earlier: ADR-031 is Accepted: the config folder is built; its prompt files are placeholders until the task review work replaces them, so no release in between. Earlier: Documents ADR-031 (Proposed): a config directory at ~/.local/alr with config.yaml and prompt files, created on first run; ADR-030 now reads its prompts and default cap from it. Earlier: Documents ADR-030 (Proposed): an opted-in task gets a task review and a task remediation, repeated up to a maximum, and alr files an issue for each finding left open. Earlier: Documents the two sandbox follow-ups: a restore that fails after a refused save is reported in the refusal (same reason, and a second part saying the file could not be restored and now holds the preset), and the sandbox viewer shows the chosen preset under a header saying it is written on Start, until the run starts. Earlier: ADR-029 is Accepted: a task's own actions are built and documented; the requirements and system architecture describe the per-task list, its order before shared.after_task, the unknown-key refusal, the dry-run lines, and the progress count. Earlier: ADR-029 after its adversarial review: an unknown task key is refused (the owner's call), the per-task after_task/after_run message no longer denies per-task actions exist, the Status line lists every ADR-026 rule it amends, completed tasks and stops and duplicates are decided, the dry run lists every task's actions, the progress count's source is named, actions: [] is not kept, and four negatives are added. Earlier: ADR-029's example shows after_run too, so nobody reads the per-task list as replacing it. Earlier: Adds ADR-029 (Proposed): a task may carry its own actions list, same entry shape as the shared lists, run before shared.after_task; absent and [] both mean none; errors name the task; the save keeps the list; the dry run prints task <id> actions: lines first; the view's step count covers both lists; ADR-026 carries an Amended by note. Earlier: ADR-028: the TestPyPI rehearsal install uses --index-strategy unsafe-best-match so stale dependencies on TestPyPI cannot fail it. Earlier: ADR-028 after the builder check: rc tags publish to TestPyPI and final tags to PyPI, so the rehearsal burns no public version; MIT license and real package metadata land before the first rc tag; a pending publisher does not reserve the name, and alr-cli is the fallback; docs change with the first final tag. Earlier: Adds ADR-028 (Proposed): publish releases to PyPI with trusted publishing from a tag-triggered release.yaml, a build job that runs build.sh and a publish job that waits for the owner's approval in the pypi environment; rehearsal on TestPyPI first; the GitHub release keeps the wheel as a download. Earlier: ADR-027 is Accepted: sandbox presets are built and documented, and the web switch writes the fixed domain list, not a bare *; the README, CHANGELOG, requirements, and system architecture describe them. Earlier: Adds ADR-027 (Proposed): sandbox presets; the permissions dialog offers Tight and Large with three switches and a preview, writes <folder>/sandbox.json on Start, offers the folder's file when one exists, and plain mode gets --sandbox tight|large; a new refusal reason sandbox-file-unwritable. Earlier: The Inherited Decisions rows for gralph ADR-019 and ADR-020 name ADR-026 as well as ADR-008, since the gate list is now the after_task list. Earlier: ADR-026 amended after the final whole-branch review: the documented commit action is now git add -A -- :/ followed by git reset of the run folder's files, because the :(exclude) form exits 1 for a gitignored run folder and `-- .` misses changes outside the current directory; ADR-009, ADR-013, ADR-020, and ADR-023 carry Amended by notes, the two inherited gralph rows (ADR-013, ADR-015) name ADR-026, and its status line lists every amended and superseded ADR. Earlier: ADR-026 is Accepted: commits are actions, built and documented. It supersedes ADR-014 and ADR-024 (their status lines and the Decision Summary say so) and carries Amended by notes on ADR-008, ADR-015, ADR-019, and ADR-025 (its exit table row 4 and its commit parts). Its git example uses the long :(exclude) form, because git silently ignores the short :! form when the path is absolute, as ALR_TASK_FILE and ALR_LOG_DIR are, and its lifecycle says after_run runs at the end of every run with no failed task, even when every task was already completed, so a rerun after an after_run failure retries it. Earlier: adds ADR-026 (Proposed): commits become actions; the task file gets after_task and after_run lists of actions, --commit goes, exit 4 now means an after_run action failed, and the TUI's Commit dropdown becomes an actions dialog with two lists; it supersedes ADR-014 and ADR-024 on acceptance. Earlier: ADR-025 after a wording and limits check against the code: the pre-add re-check's exit-4 reasons are named (task file visible, log folder visible naming the logs directory, and git's message when git cannot answer), a check-ignore failure during a run is a commit failure, the signing-program claim is narrowed to a program that prompts on /dev/tty, the re-check's log test covers the whole logs directory, a SIGKILL during a post-commit hook is a stated limit, and the Positive line no longer claims no duplicate commit. Earlier: ADR-025 is Accepted: stage 2, commit safety, is built, and its text now says what the code does. The lock is a flock on alr.lock in the git directory (a linked worktree has its own), taken after the task file check and before the log folder and clean tree checks, and a dry run with a commit mode only looks at it; a lock file alr cannot open or lock is git-error; only the git add and git commit alr starts get their own session and, on Linux, the kernel stop; the pre-add re-check runs before every task commit and once before the run commit, and its reasons are task file visible and log folder visible, exit 4. Earlier: ADR-025 after a wording check against the code: the dry run applies its failed-task and log-unwritable checks with or without --commit, and only --commit task or run adds the repository checks, log-folder-visible among them. Earlier: ADR-025 after the stage 1c re-review: a save that fails after a landed commit exits 4 and names the commit in every mode, including after a stop, where it replaces the stop's 130 or 143; task-file-unwritable also covers the save of edited gates when the view starts, not only the --reset-failed save. Earlier: ADR-025 after the stage 1b re-review: a name with a line break or any other control character except tab is rejected; a refusal leaves nothing behind, not even a `logs/` it created, and the two refusals decided as the log opens (`log-unwritable`, `task-file-unwritable`) remove what they made, which ends the contradiction with \"refusals are raised before the run log opens\"; the dry run also refuses an unwritable log folder; the save of the task file uses a uniquely named temporary file. Earlier: ADR-025 after the stage 1 review: adds the refusal reason task-file-unwritable; the dry run exits 3 on a failed task like a real run; a refusal leaves nothing on disk in plain mode and the view; a stop after a commit landed saves the tasks completed; a stop in run mode before the commit leaves tasks.yaml untouched; the view carries the stop signal. Earlier: Adds ADR-025 (Proposed): every outcome has an exit code and a reason; completed means complete. Earlier: ADR-024's known limit no longer advises stashing or removing leftovers: in run mode that destroys the work of completed tasks. Earlier: ADR-024's run commit subject gets the singular form (alr: 1 task completed for one task) at its decision line, to agree with the README, the bundled gralph-docs-writer skill, and 03_system_architecture.md. Earlier: ADR-024 gets the run commit subject (alr: 1 task completed for one task), the log folder checked before the clean tree, and the known limit after a failed run. Earlier: Adds ADR-024: one --commit flag with three modes (none, task, run), default none; the old flags are removed with no alias; --version shows the OS and architecture; the view looks for a work tree only when a mode other than none is chosen. Amended by ADR-024, with notes or corrected sentences: ADR-007 (the compatibility list), ADR-009 (a positive example), ADR-013 (the layout bullet), ADR-014 (its Flags, No work tree, Negative, and Consequences bullets, beside its earlier In the TUI note), ADR-015 (context), and ADR-019 (committing runs, now with --commit none). Earlier: ADR-023 gets the bounded-read rule for gates and git and the carriage-return log note. Earlier: adds ADR-023: plain mode records gate, git, and session-stderr output; ADR-022: alr has evolved beyond gralph."
---

# milhouse — Architectural Decisions

[Back to Overview](00_overview.md) | [Back to Project README](../../README.md)

The tool was called `alr` until v0.5.6 ([ADR-041](#adr-041-the-tool-is-renamed-from-alr-to-milhouse)). The entries before ADR-041 are kept as they were written and say `alr`.

## Table of Contents

- [Decision Record Format](#decision-record-format)
- [Decision Summary](#decision-summary)
- [Inherited Decisions](#inherited-decisions)
- [Decisions](#decisions)

## Decision Record Format

Each architectural decision is recorded as an ADR with the following structure:

- **Title**: Short descriptive name for the decision
- **Status**: Proposed | Accepted | Deprecated | Superseded by ADR-NNN
- **Context**: The situation, forces at play, and why a decision is needed
- **Decision**: What was decided and the rationale
- **Consequences**: Both positive outcomes and trade-offs accepted

## Decision Summary

| ADR #                                                                                    | Title                                                                      | Status                | Date       |
| ---------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- | --------------------- | ---------- |
| [001](#adr-001-port-gralph-to-python-drop-in-compatible)                                 | Port gralph to Python, drop-in compatible (goal superseded by 022)         | Accepted              | 2026-10-04 |
| [002](#adr-002-engine-first-the-tui-is-the-next-design)                                  | Engine first; the TUI is the next design                                   | Accepted              | 2026-10-04 |
| [003](#adr-003-an-async-engine)                                                          | An async engine                                                            | Accepted              | 2026-10-04 |
| [004](#adr-004-one-engine-two-front-ends)                                                | One engine, two front ends                                                 | Accepted              | 2026-10-04 |
| [005](#adr-005-pyyaml-nodes-and-hand-written-validation-no-pydantic)                     | PyYAML nodes and hand-written validation, no pydantic                      | Accepted              | 2026-10-04 |
| [006](#adr-006-port-the-tests-first-with-a-fake-claude-on-path)                          | Port the tests first, with a fake claude on PATH                           | Accepted              | 2026-10-04 |
| [007](#adr-007-compatible-in-use-python-native-inside)                                   | Compatible in use, Python-native inside (goal superseded by 022)           | Accepted              | 2026-10-04 |
| [008](#adr-008-the-shared-prompt-and-gates-live-in-the-task-file)                        | The shared prompt and gates live in the task file                          | Accepted              | 2026-10-06 |
| [009](#adr-009-the-run-folders-sandboxjson-answers-the-permission-choice)                | The run folder's sandbox.json answers the permission choice                | Superseded by ADR-032 | 2026-10-06 |
| [010](#adr-010-unit-tests-under-make-test-e2e-tests-in-a-container)                      | Unit tests under `make test`, e2e tests in a container                     | Accepted              | 2026-10-06 |
| [011](#adr-011-the-unit-tests-keep-one-case-per-branch)                                  | The unit tests keep one case per branch                                    | Accepted              | 2026-10-06 |
| [012](#adr-012-the-tui-runs-the-engine-in-process-as-a-textual-worker)                   | The TUI runs the engine in-process as a Textual worker                     | Accepted              | 2026-10-07 |
| [013](#adr-013-setup-in-modal-dialogs-over-one-main-window-with-an-explicit-start)       | Setup in modal dialogs over one main window, with an explicit Start        | Accepted              | 2026-10-07 |
| [014](#adr-014-commits-in-the-tui-per-task-or-after-all-tasks-when-there-is-a-work-tree) | Commits in the TUI: per task or after all tasks, when there is a work tree | Superseded by ADR-026 | 2026-10-07 |
| [015](#adr-015-logging-is-a-toggle-on-by-default-the-gate-timeout-has-no-dialog)         | Logging is a toggle, on by default; the gate timeout has no dialog         | Accepted              | 2026-10-07 |
| [016](#adr-016---install-skill-installs-the-bundled-skill-and-exits)                     | `--install-skill` installs the bundled skill and exits                     | Superseded by ADR-035 | 2026-10-07 |
| [017](#adr-017-the-task-file-is-always-the-run-folders-tasksyaml)                        | The task file is always the run folder's tasks.yaml                        | Accepted              | 2026-10-07 |
| [018](#adr-018-failed-tasks-are-reset-from-the-menu-or-with---reset-failed)              | Failed tasks are reset from the menu or with --reset-failed                | Accepted              | 2026-10-07 |
| [019](#adr-019-the-run-log-always-goes-in-the-run-folders-logs-folder-in-both-modes)     | The run log always goes in the run folder's logs folder, in both modes     | Accepted              | 2026-10-07 |
| [020](#adr-020-the-view-shows-a-ticking-status-line-and-a-time-column)                   | The view shows a ticking status line and a Time column                     | Accepted              | 2026-10-08 |
| [021](#adr-021-the-bypass-flag-is---yolo)                                                | The bypass flag is `--yolo`                                                | Accepted              | 2026-10-08 |
| [022](#adr-022-alr-has-evolved-beyond-gralph)                                            | alr has evolved beyond gralph                                              | Accepted              | 2026-10-08 |
| [023](#adr-023-plain-mode-records-gate-git-and-session-stderr-output)                    | Plain mode records gate, git, and session-stderr output                    | Accepted              | 2026-10-08 |
| [024](#adr-024-one---commit-flag-with-three-modes-none-task-and-run)                     | One `--commit` flag with three modes: none, task, and run                  | Superseded by ADR-026 | 2026-10-08 |
| [025](#adr-025-every-outcome-has-an-exit-code-and-a-reason)                              | Every outcome has an exit code and a reason                                | Accepted              | 2026-10-08 |
| [026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run)           | Commits are actions: the task file has `after_task` and `after_run`        | Accepted              | 2026-10-11 |
| [027](#adr-027-sandbox-presets-alr-writes-the-run-folders-sandboxjson)                   | Sandbox presets: alr writes the run folder's `sandbox.json`                | Superseded by ADR-032 | 2026-10-29 |
| [028](#adr-028-publish-releases-to-pypi-with-trusted-publishing-and-manual-approval)     | Publish releases to PyPI with trusted publishing and manual approval       | Proposed              | 2026-10-30 |
| [029](#adr-029-a-task-may-carry-its-own-actions-run-before-sharedafter_task)             | A task may carry its own `actions`, run before `shared.after_task`         | Accepted              | 2026-11-01 |
| [030](#adr-030-a-task-may-opt-in-to-a-task-review-and-a-task-remediation)                | A task may opt in to a task review and a task remediation                  | Accepted              | 2026-11-02 |
| [031](#adr-031-a-user-config-directory-with-a-config-file-and-prompt-files)              | A user config directory with a config file and prompt files                | Accepted              | 2026-11-03 |
| [032](#adr-032-sandboxes-are-files-in-the-config-folder-picked-by-name)                  | Sandboxes are files in the config folder, picked by name                   | Accepted              | 2026-11-04 |
| [033](#adr-033-bundle-a-task-review-skill-and-install-every-bundled-skill)               | Bundle a task-review skill, and install every bundled skill                | Accepted              | 2026-11-09 |
| [034](#adr-034---dry-run-warns-about-what-prompts-and-commands-say---strict-refuses)     | `--dry-run` warns about what prompts and commands say; `--strict` refuses  | Accepted              | 2026-11-09 |
| [035](#adr-035-alr-keeps-its-bundled-skills-in-sync-and---install-skill-goes)            | alr keeps its bundled skills in sync, and `--install-skill` goes           | Accepted              | 2026-11-10 |
| [036](#adr-036---validate-runs-the-dry-run-then-a-fresh-review-of-the-task-file)         | `--validate` runs the dry run, then a fresh review of the task file        | Accepted              | 2026-11-12 |
| [037](#adr-037-alr-owns-the-shipped-sandbox-files-and-keeps-them-in-sync)                | alr owns the shipped sandbox files and keeps them in sync                  | Accepted              | 2026-11-17 |
| [038](#adr-038-alr-forces-autoallowbashifsandboxed-on-for-a-sandboxed-run)               | alr forces `autoAllowBashIfSandboxed` on for a sandboxed run               | Accepted              | 2026-11-17 |
| [039](#adr-039-a-session-that-drops-its-result-line-is-asked-once-for-it)                | A session that drops its result line is asked once for it                  | Accepted              | 2026-11-17 |
| [040](#adr-040-sighup-stops-a-run-like-sigterm)                                          | SIGHUP stops a run like SIGTERM                                            | Accepted              | 2026-11-17 |
| [041](#adr-041-the-tool-is-renamed-from-alr-to-milhouse)                                 | The tool is renamed from `alr` to `milhouse`                               | Proposed              | 2026-11-19 |

## Inherited Decisions

These gralph decisions apply to `alr` unchanged. Their full text is in gralph's
`docs/architecture/02_architectural_decisions.md` at v0.12.0. Where a later gralph ADR amends one of them, the last
column says which `alr` ADR carries the change.

| gralph ADR | Title                                                         | Amended by                                                        |
| ---------- | ------------------------------------------------------------- | ----------------------------------------------------------------- |
| ADR-001    | Claude Code only, no agent abstraction                        |                                                                   |
| ADR-002    | YAML task file + shared prompt, strict parsing                | ADR-008: one file                                                 |
| ADR-003    | One fresh session per task, no retry                          | ADR-030: an opted-in task gets more sessions                      |
| ADR-004    | The runner owns task state, atomic writes                     |                                                                   |
| ADR-005    | Outcome from JSON result line, not exit code                  |                                                                   |
| ADR-006    | Failed task blocks run until manual reset                     |                                                                   |
| ADR-007    | Unix only, process group lifecycle management                 |                                                                   |
| ADR-013    | The runner runs the gates after a completed session           | ADR-026: `shared.after_task`                                      |
| ADR-014    | Sessions run in Claude Code's sandbox; bypass only on request | ADR-009: found in the run folder; ADR-021: the flag is `--yolo`   |
| ADR-015    | The runner commits a completed task on request                | ADR-026: a commit is an action                                    |
| ADR-016    | The runner logs a run on request                              | ADR-008: no `prompt_file`; ADR-019: the ledger and the run folder |
| ADR-019    | One gate list per task file                                   | ADR-008: `shared.gates`; ADR-026: `shared.after_task`             |
| ADR-020    | The shared prompt and gates live in the task file             | ADR-008 is `alr`'s version; ADR-026: actions                      |
| ADR-021    | The run folder's sandbox.json answers the permission choice   | ADR-009 is `alr`'s version                                        |

gralph's ADR-008 (Docker-first CI) is already met by this repository's own build. ADR-009 to ADR-012, ADR-017, and
ADR-018 cover the skill, the TUI, releases, and the wizard, and are left to later designs. gralph's ADR-022 (no check of
the installed skill) supersedes its ADR-010 and needs nothing here: `alr` has no skill check, and the next design's
`--install-skill` will not add one. gralph's ADR-018 is partly ported already: `-d` finds `tasks.yaml` (and, by ADR-009,
`sandbox.json`); the wizard is left to the next design.

## Decisions

### ADR-001: Port gralph to Python, drop-in compatible

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; the drop-in compatibility goal and the plan to grow into an agent are superseded by ADR-022, what the goal covered was narrowed by ADR-007, and
its reference version moves to gralph v0.12.0 under ADR-008 and ADR-009

**Context:**

The runner is meant to grow into a full agent on a Python framework such as LangGraph or CrewAI. gralph is Go. `alr` was
started as a simpler Python runner written by hand as a learning project, with a different task model. Three levels of
faithfulness were considered: drop-in compatible, the same behavior with warts tidied, and a rethink shaped around the
future agent.

**Decision:**

Port gralph to Python in this repository, replacing the existing `alr` code and keeping the name `alr`. The port is
drop-in compatible: same flags, task file format, result line, gates, commit, sandbox behavior, run log, and error text.
gralph at commit `170dc6f` is the behavioral reference. The code is written by Claude and reviewed by the owner; the
earlier rule that the owner writes every line no longer applies.

Tidying was rejected because every tidy-up is a compatibility decision that slows the port. A rethink was rejected
because it has no acceptance tests and guesses at what the agent will need.

**Consequences:**

*Positive:*

- Existing task files, prompts, sandbox settings, and scripts work unchanged
- gralph's unit and e2e tests define done
- The agent work starts from known, tested behavior

*Negative:*

- gralph's quirks come along, including Go-flavored details such as duration syntax and `exit status 1` error text
- The `abandoned` state and the `-d` short form for `--dry-run` from the old `alr` are gone
- Two implementations exist until gralph is retired, and they can drift

### ADR-002: Engine first; the TUI is the next design

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; its plans for an agent layer are superseded by ADR-022

**Context:**

gralph is about 14,700 lines of Go, roughly half tests. It includes a full-screen view and a setup wizard on Bubble Tea.
The owner wants a TUI, and a more capable one than the Go version, because plain command-line use is tedious. Porting
everything at once makes one very large change to review.

**Decision:**

Split the work. This design covers the task file, the engine, plain mode, dry-run, and the engine side of the
full-screen path (stream-json parsing, events, the run log). The Textual view, the wizard, `--install-skill`, and the
skill check are the next design.

Until the view exists, `alr` always runs plain mode: gralph's `--no-tui` flag was accepted and did nothing (it is now
`--plain`, ADR-013). (`--log-dir` was refused on a real run in plain mode until ADR-019 removed it.)

**Consequences:**

*Positive:*

- Each step is small enough to review
- The TUI is designed for Textual's strengths instead of being a line-by-line copy of the Bubble Tea view
- The engine the TUI and the agent build on is finished and tested first

*Negative:*

- The stream path and the run log are built and tested but not reachable from the command line until the next step
- `alr` is not a full replacement for gralph in a terminal until the TUI lands

### ADR-003: An async engine

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; its plans for an agent layer are superseded by ADR-022

**Context:**

The engine runs subprocesses, reads two pipes at once on the stream path, enforces gate timeouts, and must stop cleanly
on a signal. gralph does this with goroutines and context cancellation. In Python the choice is `asyncio` or synchronous
code with threads. The planned TUI library (Textual) is built on `asyncio`, and LangGraph is designed for async use.

**Decision:**

Build the engine on `asyncio`: `asyncio` subprocesses, task cancellation for stopping, and loop signal handlers for
SIGINT and SIGTERM (and SIGHUP, ADR-040). A synchronous port with reader threads was rejected: it would be simpler to read today, but the TUI
and agent layer would have to run it in a worker thread, and a thread blocked on a subprocess cannot be canceled
without hand-built machinery.

**Consequences:**

*Positive:*

- Textual and an async agent framework can await the engine directly
- Cancellation has one mechanism, with cleanup in one place
- Events are emitted from one thread, so the run log needs no lock

*Negative:*

- `async` and `await` spread through every function that touches the engine
- The code maps less directly onto the Go source
- Tests need pytest-asyncio

### ADR-004: One engine, two front ends

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; its plans for an agent layer are superseded by ADR-022

**Context:**

gralph has two ways to run a task, picked by whether a `report` hook is set. The plain path prints and passes output
through. The stream path captures output and reports events. The choice is checked inside the looper, the gate runner,
and the committer, so plain-only and TUI-only logic are mixed into the same functions. The owner wants a clean, clear
line between what the plain path runs and what the TUI path runs.

**Decision:**

Split the package three ways. `alr.engine` holds the shared rules and never prints. `alr.plain` holds only what plain
mode does. `alr.stream` holds only what the full-screen path does. The engine is handed a front end object and calls it
to run a session, a gate, or a git command and to hear about progress. `alr.cli` picks the front end once.

Import rules, enforced by a test: `engine` imports neither `plain`, `stream`, nor `tui`; `plain` and `stream` do not
import each other.

*Amended by [ADR-019](#adr-019-the-run-log-always-goes-in-the-run-folders-logs-folder-in-both-modes):* the run events
and the run log writer live in `alr.record`, which the plain front end also uses.

**Consequences:**

*Positive:*

- `plain/` can be read top to bottom to see exactly what a no-TUI run does
- The outcome rule, gate rule, commit rule, and save happen in one place, so the two paths cannot drift apart
- The TUI and the agent layer plug in without changing the engine

*Negative:*

- One abstraction, the front end interface, that gralph does not have
- Files do not map one-to-one onto gralph's, so comparing against the Go source takes more care

### ADR-005: PyYAML nodes and hand-written validation, no pydantic

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

gralph validates the task file on raw YAML nodes: it rejects any tag outside the core set, requires `id` to be a real
YAML integer, detects duplicate keys, and reports errors as `tasks[<index>] (id <id>): <field>: <problem>`. The old
`alr` used pydantic models. Matching gralph's rules and exact error text through pydantic means fighting its own error
format.

**Decision:**

Parse with PyYAML's node API (`yaml.compose`), validate with hand-written checks, and hold the result in plain
dataclasses. Remove pydantic. Parse flags with the standard library's `argparse`, with prefix abbreviation turned off.

**Consequences:**

*Positive:*

- Validation rules and error text can match gralph exactly
- One runtime dependency
- The checks port almost directly from `task.go`

*Negative:*

- More validation code than a schema library would need
- `--help` text differs from gralph's

### ADR-006: Port the tests first, with a fake claude on PATH

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; its last sentence is amended by ADR-010, and its port-every-case approach by ADR-011

**Context:**

Drop-in compatibility needs proof. gralph has unit tests per package and a black-box e2e suite that runs the real binary
against a scriptable fake `claude` placed first on `PATH` and driven by `FAKECLAUDE_*` environment variables.

**Decision:**

For each module, port gralph's tests to pytest first, then write the code to pass them. Port the fake `claude` as a
Python script that honors the same environment variables. Port the e2e scenarios as pytest tests that run the installed
`alr` command as a subprocess. The wizard, TUI, install-skill, and skill-check tests are left to the next design. All
tests run under `make test` and inside the Docker build.

**Consequences:**

*Positive:*

- gralph's tests are the definition of compatible
- No real Claude and no network in any test
- The e2e suite exercises the real command line, signals included

*Negative:*

- A large amount of test code to port before features appear
- A gralph test that asserts Go-specific detail needs judgment to translate

### ADR-007: Compatible in use, Python-native inside

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; the compatibility goal described here is superseded by ADR-022

**Context:**

ADR-001 called the port "drop-in compatible" and listed error text among the things that must match. The first five
tasks read that strictly: the task file loader was given a custom YAML resolver so plain values such as `yes` and
`12:30` load the way gralph's Go YAML library loads them, and the saver was taught to quote strings that library would
read as numbers. The owner then clarified the intent. `alr` replaces gralph; the two are not meant to run side by side
on the same files. "Drop-in" was about what a person using the tool sees and types, not about reproducing how the Go
code represents things inside.

**Decision:**

Compatibility covers the surface a user works with:

- The command-line flags and what they mean
- The task file format and its field rules, the shared prompt, and the text sent to Claude
- The result line and the outcome rule
- What gates, `--commit` (now `none`, `task`, or `run`, ADR-024), and the sandbox flags do
- Exit codes and the shape of plain-mode output
- The full-screen view's behavior, when it is built

Compatibility does not cover internal representation:

- YAML is read and written with PyYAML's standard safe loader and dumper rules. A plain value that YAML 1.1 reads as a
  boolean or a number (`yes`, `on`, `12:30`) must be quoted to be a string; `alr` rejects it with a clear message
  otherwise
- Error messages must be clear and name the task and field. They do not have to match gralph's wording, and a ported
  test that asserts Go-specific wording may be adapted
- No new code is added only to imitate a Go library. The `alr.gocompat` module from the first tasks is removed: duration
  parsing and formatting live in `alr.durations` because that is the task file's own format, and the few message helpers
  live where they are used

The saver keeps two behaviors because they serve `alr`'s own users: multi-line text is written as a `|` block, and lists
are indented under their key.

**Consequences:**

*Positive:*

- Less code, and none that exists only to mirror another library
- The task file behaves the way anyone who knows YAML and PyYAML expects

*Negative:*

- A gralph task file with an unquoted name such as `yes` or `12:30` needs quotes added before `alr` accepts it
- Error text can drift from gralph's, so the Go tests are a guide to behavior and no longer an exact oracle for messages

### ADR-008: The shared prompt and gates live in the task file

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Amended by ADR-026 and ADR-039.

*Amended by [ADR-039](#adr-039-a-session-that-drops-its-result-line-is-asked-once-for-it):* a session that exits 0 without a valid result line is resumed once and asked for it; only when that fails is the task `failed`, with the error `session exited 0 but wrote no result line, even after one follow-up` (it was `no valid result line in session output`). A non-zero exit is unchanged.

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* `shared.gates` is now `shared.after_task` and a gate's `cmd` is now `action`; the old names are refused. `shared.after_run` is new.

**Context:**

The first version of these documents read the shared prompt from a second file, `prompt.md`, passed with `-p`, and kept
the gates as a top-level key of the task file. gralph v0.11.0 (its ADR-020) merged them: one `tasks.yaml` holds a
required `shared` block with the `prompt` and the optional `gates`, and `-p/--prompt` is gone. The two files always
traveled together, the skill wrote both in one pass, and every consumer had to find, load, and report two paths. `alr`
follows gralph here because ADR-001 makes gralph the reference. It also settles the "single-file input" step that the
overview's roadmap listed for later.

**Decision:**

The task file has two top-level keys, `shared` and `tasks`, and nothing else.

```yaml
shared:
  prompt: |
    You are working on the widget service...
  gates:
    - cmd: uv run pytest
      timeout: 10m
tasks:
  - id: 1
    name: Add the widget repository
    prompt: |
      Objective: ...
```

- **`shared.prompt` is required.** A missing `shared` block, or a prompt that is missing, not a string, empty, or only
  whitespace, fails parsing. The text is trimmed on load.
- **`shared.gates` is optional, with gralph ADR-019's rules unchanged.** Absent means not decided, `[]` means no gates, and a
  save keeps whichever the file had. Error names read `shared.gates[<j>]`.
- **Unknown keys are errors.** A top-level `gates` key is an error that says gates live under `shared.gates`, as is a
  task-level `gates`. Any other top-level key, and any `shared` key other than `prompt` and `gates`, is rejected too.
  Quietly ignoring an old top-level `gates` list would leave a run with no checks.
- **`-p/--prompt` is removed** with no compatibility path. Passing it is the unknown-flag error.
- **`-d <folder>` means `<folder>/tasks.yaml`.** The "no prompt.md" error goes. `-t` stayed as the override for a folder
  holding two task files (it is gone: ADR-017). A dry run needs nothing the real run does not, so the prompt carve-out goes.
- **The run log drops `prompt_file`** from `run_started`. `tasks_file` stays.
- **The wire contract is unchanged.** Claude gets `shared.prompt`, a blank line, the task text, then a newline. Gates
  and `error` are never sent.
- **A save keeps `shared`.** `shared` is written above `tasks`, with the prompt intact.
- **`PromptError` goes** with the file it described. A bad `shared.prompt` is a `TaskFileError`.

Keeping `-p` as an override was rejected: it keeps the two-file code path this removes, and the project is too young to
need a compatibility path.

**Consequences:**

*Positive:*

- One file is the whole run: prompt, gates, and tasks
- One path to name, load, and report; the `-p` flag and the prompt half of the run log go away
- Room for more shared settings under `shared` without new flags

*Negative:*

- A breaking change for any `tasks.yaml` and `prompt.md` pair from before: they must be merged by hand, and a top-level
  `gates` moved under `shared`
- The shared prompt is YAML now: indentation matters, and it loses Markdown editor support
- A save rewrites the file and does not keep comments or the prompt's own formatting (ADR-005's saver rules)

### ADR-009: The run folder's sandbox.json answers the permission choice

[Back to Decision Summary](#decision-summary)

**Status:** Superseded by [ADR-032](#adr-032-sandboxes-are-files-in-the-config-folder-picked-by-name). alr no longer reads a run folder's `sandbox.json`.

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* `--commit` is gone, so the `--commit task` example no longer applies; a commit is an action in `shared.after_task`.

**Context:**

gralph v0.12.0 (its ADR-021) lets a run folder carry its own sandbox settings, found by a fixed name as `tasks.yaml` is.
Without it, a run has to repeat `--sandbox-settings <folder>/sandbox.json` even though the file sits beside the task
file. `alr` already has `-d`, so the lookup costs little. The same safety rule as ADR-014 applies: a run never ends up
unsandboxed by accident.

**Decision:**

A `sandbox.json` in a `-d` run folder is the run's `--sandbox-settings`.

- **When it applies.** `-d <folder>` was given, `<folder>/sandbox.json` is a regular file, and neither
  `--sandbox-settings` nor `--skip-permissions` was passed. A directory of that name is ignored. The path is
  `<folder>/sandbox.json` as `-d` was given, not made absolute. Only `-d` looks (there is no `-t` any more: ADR-017).
- **Precedence.** An explicit `--sandbox-settings` wins. An explicit `--skip-permissions` also wins, with no error: it
  is how a run opts out of a folder's sandbox. The "both flags" error is for the two explicit flags only.
- **It never leads to an unsandboxed run.** It only supplies the sandboxed choice. With no file, nothing changes: a real
  run still exits 1 with the neither-flag error. A found file that is unreadable or not a JSON object fails through the
  existing validation, exit 1, and never falls back to going without a sandbox.
- **Plain output.** Nothing new is printed. `--dry-run -d <folder>` names and validates the file on its existing
  `sandbox settings:` line.
- **Startup order.** The file is resolved with the task file, in the `--dir` step, so every later check sees the final
  value.

**Consequences:**

*Positive:*

- `alr -d .local/feat --commit task` is a whole command for a folder that holds its task file and sandbox settings
- A command that names the folder reproduces the run

*Negative:*

- A settings file in a run folder is applied without being named on the command line, so it is as trusted as the
  folder's `tasks.yaml`, which is already code the run executes
- The only way to run a folder that holds a `sandbox.json` unsandboxed is `--skip-permissions`

*Amended by [ADR-021](#adr-021-the-bypass-flag-is---yolo):* `--skip-permissions` is now `--yolo`, with no alias. Read
`--skip-permissions` above as `--yolo`; the rules are unchanged.

### ADR-010: Unit tests under `make test`, e2e tests in a container

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

ADR-006 put every test under `make test` and inside the Docker build, with the e2e tests running the installed `alr`
command. In practice the e2e tests shared helpers and fixtures with the unit tests, so they could pass against code a
user never installs, and they ran against the working tree rather than the built wheel.

**Decision:**

Split the suites so they share nothing.

- `tests/unit/` has its own conftest, helpers, and fake `claude`. `make test` runs the ruff format and lint steps, then
  `pytest tests/unit`. The Docker build runs the unit tests only.
- `tests/e2e/` has its own conftest, helpers, requirements, `pytest.ini`, and fake `claude`. It finds `alr` on `PATH`
  and runs the real command as a subprocess. It never imports from `src/`.
- The e2e suite runs in a container (`tests/e2e/Dockerfile`, started by `tests/docker-compose.yaml`) against the wheel
  installed from `dist/`. `make e2e` runs it against the wheel already in `dist/`, and `make build` builds the wheel and
  then runs it. `build/build.sh` drives both.

This amends ADR-006's last sentence only: the tests are still ported first, the fake `claude` is still driven by
`FAKECLAUDE_*` variables, and no test needs a real Claude or the network.

**Consequences:**

*Positive:*

- The e2e tests check what a user installs, not the working tree
- A helper fixed for one suite cannot quietly make the other pass
- `make test` is fast, with no Docker needed

*Negative:*

- A little test code is duplicated between the suites: the fake `claude` exists twice
- The e2e suite needs Docker and a built wheel, so it does not run under plain `make test`

### ADR-011: The unit tests keep one case per branch

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

ADR-006 ported gralph's tests case by case. By the time the stream path was built, the unit suite held 608 tests: 274
test functions and 334 rows in parametrized tables. A review of the suite found about 180 of them redundant. It judged
each one two ways: breaking the source on purpose and seeing whether a test noticed, and comparing branch coverage with
and without the test. The redundant ones fell into four groups:

- Table rows that push different bad values through one branch, so one row proves the rule as well as ten.
- Tests of the fake `claude` on their own, which the tests that rely on it already prove.
- Tests of constants and of helpers a refactor should be free to change.
- About 40 tests that pinned exact error wording or the operating system's own message text, which ADR-007 does not
  require and which differs between Linux and macOS.

They cost upkeep, and the count made the suite look more thorough than it was.

**Decision:**

The unit suite keeps one case per distinct branch or user-visible rule, not one per ported gralph case.

- A test or row earns its place if removing it loses a branch (checked with branch coverage) or lets a deliberate bug
  survive. It is not enough that it reads as a duplicate: the review found three tests it wrongly called duplicates, and
  branch coverage caught each.
- A test asserts the exception type and the field, flag, task, or path the message must name. It does not assert the
  full sentence, hints, or operating system text.
- The fake `claude` is tested through the code that uses it. A test of the fake itself stays only for behavior no other
  test exercises.
- A test written for a real bug stays, with a name or comment that says which bug. Tests that look like duplicates but
  guard such a bug (the process tests for a descendant that holds a pipe open) are judged by re-breaking the fix, not by
  reading.
- A prune is checked by comparing branch coverage of the whole suite before and after, and by a set of deliberate bugs.
  Reading alone is not enough.

This amends ADR-006: gralph's tests still guide the port and define what a user sees, but they are not copied row for
row. It does not change ADR-010: the e2e suite stays black-box and separate.

**Consequences:**

*Positive:*

- A smaller, faster suite that is cheaper to change and does not break on rewording a message
- A test count that says more about what is covered
- A way to check any future prune that does not depend on judgment

*Negative:*

- Less direct traceability from a `alr` test to the gralph test it came from
- Branch coverage does not prove two inputs expose the same bug: an input that reaches an existing branch can still
  reveal a different fault (a byte order mark in a settings file is one), so such a case needs its own row
- A few small checks, such as the leading whitespace of the first line of a gate command, are no longer pinned

### ADR-012: The TUI runs the engine in-process as a Textual worker

[Back to Decision Summary](#decision-summary)

**Status:** Accepted; its plans for an agent layer are superseded by ADR-022

**Context:**

Step 2 adds a full-screen view. The engine is `asyncio`, Textual runs on `asyncio`, and the stream front end already
reports each run event to a `report` callback. The view has to start a run, show it live, and stop it. Three ways to
host the engine were weighed: an async worker in the app's own event loop, the engine as a child process printing JSON
lines, and the engine in a separate thread.

**Decision:**

Run the engine as an async Textual worker in the app's own event loop.

- An adapter in `alr.tui` is the `report` callback. It turns each `alr.stream.events` value into a Textual message. It
  holds only the function that posts messages, never the app or a widget, so the engine's front end cannot pin the app
  in memory.
- Each pane listens for those messages and knows nothing about the engine.
- **Stop** and Ctrl-C both cancel the worker. Textual receives Ctrl-C as a key press, so the app binds it to Stop. The
  engine's cancel path reports `RunDone` with an error, and a clean finish reports `None`. The app decides the outcome
  from `RunDone.error` and its own stop flag: a run the user stopped is "stopped", any other error is "failed", and
  `None` is "done". The text of a cancelled run's error varies (`task 1: name: stopped`, or a bare `stopped` between
  tasks), so it is never matched. SIGTERM also stops the run, and so does SIGHUP (ADR-040).
- During a run the only control is Stop. Pause, skip, and retry would change how the engine records task state, so they
  are left for a later design.

**Consequences:**

*Positive:*

- The least new code: the events and the stream front end already exist
- One event loop, so the engine's process handling and cancellation behave as they do in plain mode
- The same adapter can feed the agent layer later

*Negative:*

- Ctrl-C needs a binding, and the cancel path needs a test under Textual's own input handling
- A bug that blocks the event loop freezes the screen, as it would any Textual app
- No pause, skip, or retry yet

### ADR-013: Setup in modal dialogs over one main window, with an explicit Start

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-040](#adr-040-sighup-stops-a-run-like-sigterm):* a SIGTERM or SIGHUP that stops a running view also quits it once the run has stopped, so the summary does not stay open for a signal stop; Stop and Ctrl-C still leave it open.

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* the Gates dialog and its `g` key are now the Actions dialog and `a`, the "Gates & commits" pane is "Actions", and the Commit dropdown is gone.

**Context:**

Gralph's setup wizard is a separate sequence of full-screen steps (its ADR-018 and ADR-021). The wanted view is one
window that is always there, with the setup as pop-ups, and a run that begins only when the user presses Start.

**Decision:**

One main window and modal dialogs on top of it.

- **Layout.** A labelled settings strip reading `Commit: [none ▾]  Permissions: skip  Logging: [on ▾]  (s)tart`:
  the Commit and Logging controls are dropdowns, and both lock once Start is pressed and stay locked after the run
  (the Commit dropdown offers none, per task, and after all, and starts from `--commit`, ADR-024; outside a git work tree
  its note shows when a mode other than none is chosen). The reason Start is disabled has its
  own row beneath. Under it is a menu row of flat, one-row buttons that carry their hotkeys in their names, `(f)older
  (p)ermissions (g)ates (r)eset (t)asks sandbo(x) (q)uit`, since Textual has no menu-bar widget; there is no footer. Then
  come three titled panes: Tasks (3fr) and Gates & commits (2fr) side by side in a top row of about 40% of the height,
  and Task (the activity pane) across the full width below, about 60%. Long task names end in an ellipsis, and the tasks pane scrolls
  and keeps the running task visible. A status bar closes the screen. The layout fits 80x24 and 110x32.
- **Activity pane.** It shows the lines of one task and follows the running task: when a task starts, the tasks pane
  moves its highlight to that row and the activity pane clears and shows that task's lines. The arrow keys can
  highlight another task to read its lines (every task's last 5,000 lines are kept); the next task start moves the highlight
  again. The title names the task, `Task: 3 Add the folder dialog`. Long lines wrap, print raw (no markup), and are
  redrawn from the kept raw lines when the pane is resized. Each task keeps only its last 5,000 lines in the pane;
  older ones drop without a notice, while the run log keeps every line.
- **Elapsed times.** The summary pop-up, the status line, and the gate times show elapsed time with
  `format_elapsed`: one decimal under a minute (`12.3s`), then whole seconds with the leading zero units dropped
  (`1m 30s`, `1h 2m 3s`, `2h 0m 0s`). The run log's ledger keeps its own format.
- **Keyboard only.** The view is driven entirely from the keyboard and never captures the mouse (`App.run(mouse=False)`),
  so the terminal's own selection, copy, and scroll work. `s` starts a run, Ctrl-C stops it, `q` quits, and `f`, `p`, `g`, `t`, `x` open the Folder, Permissions, and Gates dialogs and the `tasks.yaml` and `sandbox.json` viewers. Esc cancels any dialog, and Enter in a text
  field submits it. The menu buttons are a visual menu: Tab and Enter work on them too. The command palette is turned
  off, so Ctrl-P does nothing.
- **States.** Setup (something is missing, Start disabled with the reason shown), Ready, Running (the Start button
  reads `Stop (^c)` and does what Ctrl-C does; the dropdowns are locked; the Folder, Permissions, Reset, and Quit
  buttons are greyed out and cannot take focus), and Finished (a summary pop-up with the outcome and time, then
  the app stays open until quit; Start is disabled again, Quit is enabled, and Folder, Permissions, and Reset stay
  disabled). The Gates, Tasks, and Sandbox buttons are never changed by a run. There is no second run in the same session.
- **When dialogs open.** At launch, only for a step the flags and the task file leave open: folder, permissions, then
  gates. A folder given on the command line, a folder `sandbox.json`, or a task file with `shared.gates` each hides its
  step. If nothing is open, the app starts in Ready. Until Start, any dialog can be reopened from the menu.
- **Folder dialog.** A folder picker that starts in the working directory and shows hidden entries. It checks the answer
  with the functions a run uses: it loads `tasks.yaml`. A folder outside a git work tree is accepted: the run then makes no
  commits (ADR-014). The error for a bad answer shows in the dialog.
- **Permissions.** Sandbox or skip. A folder `sandbox.json` makes sandbox the default. With no such file nothing is
  pre-selected and Start stays disabled until a settings file is picked or skip is chosen, so nobody runs unsandboxed by
  accident (gralph ADR-014). An explicit skip wins over the folder file (ADR-009).
- **Gates dialog.** Add and remove the shared gates, each a command and an optional timeout; a gate is changed by
  removing it and adding it again. Done with no gates is a decision that there are none.
- **File viewer.** The menu opens `tasks.yaml` or `sandbox.json` read-only, at any time. Once Start is pressed the
  Folder, Permissions, and Gates buttons do nothing. Gates is not greyed out like the others, so pressing it (or `g`)
  during a run simply does nothing; the Tasks and Sandbox viewers still open any time. With a preset chosen and the
  run not started, the Sandbox viewer shows the preset Start will write, under a header saying so, not the folder's
  old file.
- **Nothing is written before Start.** Gate edits stay in memory. Start runs the usual startup checks, and the gates are
  saved to `tasks.yaml` only if they pass. The one exception is resetting failed tasks, which the user asks for
  (ADR-018). The dialogs fill the same values the flags fill, and the startup checks run
  again on those values.
- **When the view is used.** `alr` opens the TUI when stdin and stdout are terminals, `--plain` is absent, and the run
  is not a `--dry-run`. Otherwise, it runs plain mode, as before.

**Consequences:**

*Positive:*

- Nothing starts by accident, and the settings are visible together
- A typo in a gate or a wrong folder is fixed without restarting
- The dialogs reuse the run's own checks, so the view cannot accept what a run would refuse

*Negative:*

- A new third-party dependency, Textual, to track and scan
- A second run needs a relaunch
- A folder that holds a `sandbox.json` can still be run unsandboxed from the permissions setting, by an explicit choice
- Nothing in the view can be clicked: every action needs its key, so the menu names have to keep showing them

### ADR-014: Commits in the TUI: per task or after all tasks, when there is a work tree

[Back to Decision Summary](#decision-summary)

**Status:** Superseded by ADR-026. (Before that, ADR-024 amended the flags and the view's setting: `--commit {none,task,run}` replaced `--commit` and `--commit-after-all`, and the view's Commit dropdown gained none, the default.) The text below is kept as it was.

**Context:**

The engine commits per task when `--commit` is passed, and not at all otherwise. The wanted view commits whenever it
can, and offers a choice of one commit per task or one commit when every task is done. The second mode does not exist.
Requiring a git repository for the view would be too limiting, and plain mode already runs without commits when
`--commit` is passed outside one.

**Decision:**

Add an engine commit mode, `per_task` (the existing behavior) or `after_all`. (ADR-024 renames them `task` and `run` and adds `none`.)

- **After all.** Each task still runs its session and gates as before. When the last task has completed, the engine runs
  `git add -A` and one `git commit`, with the first line `alr: <n> tasks completed` (`alr: 1 task completed` for one task) and a body listing `<id>: <name>`
  for each task. A failed or stopped run makes no commit, so the work stays in the tree.
- **Same checks.** The startup checks are the ones `--commit` has: a clean work tree, and a task file that is ignored or
  outside the repository.
- **Flags.** `--commit` keeps its meaning, one commit per task. A new `--commit-after-all` asks for the second mode.
  Passing both is a usage error. Plain mode accepts both, since the engine is shared. (Amended by ADR-024: one
  `--commit {none,task,run}` replaces both flags, with no alias for `--commit-after-all`.)
- **In the TUI** the commit setting is a choice of the two modes, per task by default, with no way to turn commits off
  while there is a work tree. A passed flag pre-selects its mode. (Amended by ADR-024: the dropdown also offers none,
  and none is the default.)
- **No work tree.** When the working directory is not inside a git work tree there is nothing to commit to. The setting
  is disabled with the note "no git repository: nothing will be committed", and the run makes no commits, as plain mode
  does with `--commit` outside a repository. (Amended by ADR-024: the setting is not disabled. The dropdown stays usable,
  the note shows only when a mode other than none is chosen, and with none the view never looks for a work tree.)

**Consequences:**

*Positive:*

- One commit per feature is possible without squashing afterward
- `--commit` and every command line that uses it behave as before (Amended by ADR-024: a bare `--commit` is now a usage
  error, and `--commit task` is the old `--commit`.)

*Negative:*

- After a failed or stopped run, the completed tasks' work is uncommitted, and the dirty-tree check blocks the next
  start until it is committed or discarded
- Outside a git work tree the view runs but commits nothing, so the changes stay in the folder; only the note beside the
  commit setting says so (Amended by ADR-024: with the default none there is no note at all, and the note shows only
  when a mode other than none is chosen)
- Resuming an after-all run after committing the earlier work by hand gives a commit title with a smaller `n` and a
  body that lists only the tasks that ran in the resumed session

### ADR-015: Logging is a toggle, on by default; the gate timeout has no dialog

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* the gate timeout is now the action timeout: `--gate-timeout` is `--action-timeout`, and it applies to both action lists.

**Context:**

Gralph asks about logging and about a default gate timeout
as wizard steps. Since the TUI could commit whenever it was inside a work tree (ADR-014; ADR-024 later made none the default), a log folder inside the repository would dirty the
tree unless it is git-ignored.

**Decision:**

- **Logging.** A dropdown in the settings strip (`on` or `off`), on by default, writing the run log to `<folder>/logs`. There is no
  `--log-dir` ([ADR-019](#adr-019-the-run-log-always-goes-in-the-run-folders-logs-folder-in-both-modes)). Inside a work
  tree, Start is blocked, with the line to add to `.gitignore`, when the log folder is not ignored; outside one there is
  nothing to ignore. Plain mode always logs (ADR-019); the setting stays in the view.
- **Gate timeout.** No dialog and no setting. Each gate keeps its own optional timeout, edited in the Gates dialog, and
  the 10-minute default covers the rest. `--gate-timeout` still works when passed.

**Consequences:**

*Positive:*

- A finished run can be looked at again through its logs
- The strip and the dialogs stay small

*Negative:*

- A folder that is not ready for logs needs a `.gitignore` edit before the first run, or the Logging setting off
- Setting one default timeout for every gate needs the flag, or editing each gate

### ADR-016: `--install-skill` installs the bundled skill and exits

[Back to Decision Summary](#decision-summary)

**Status:** Superseded by ADR-035. Amended by ADR-033.

*Amended by [ADR-033](#adr-033-bundle-a-task-review-skill-and-install-every-bundled-skill):* `--install-skill` copies every bundled skill folder, not only `alr-task-file`, and prints one path per line. Where this ADR says "the bundled skill", read each bundled skill.

**Context:**

Gralph v0.12.0 has `--install-skill`, which copies its embedded `gralph-docs-writer` skill into `~/.claude/skills/`. It
no longer checks the install afterward (gralph ADR-022). `alr` reads the same `tasks.yaml`, so the same skill applies.

**Decision:**

- `alr --install-skill` copies the bundled `alr-task-file` skill folder (taken from gralph v0.12.0) to
  `~/.claude/skills/alr-task-file/`, replacing any existing copy, prints the path, and exits 0. It runs before the
  other startup checks and opens no screen. An error finding the home folder or writing the files exits 1.
- The skill ships as package data inside the wheel.
- Nothing compares the installed copy with the bundled one later, so a missing or edited skill never stops a run.

**Consequences:**

*Positive:*

- One command sets up the helper that writes task files
- The behavior matches gralph v0.12.0

*Negative:*

- The bundled copy has to be refreshed by hand when gralph's skill changes
- An installed skill can go stale without any warning

### ADR-017: The task file is always the run folder's tasks.yaml

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

`-t/--tasks` named a task file anywhere, while `-d/--dir` already names the run folder that holds `tasks.yaml`, an
optional `sandbox.json`, and now the run log. Two ways to name one input let a task file and its siblings drift apart,
and the full-screen view already asks for a folder rather than a file.

**Decision:**

Remove `-t/--tasks`. The task file is always `<folder>/tasks.yaml`, and `-d/--dir` is the only way to name it on the
command line.

- **Plain mode and the dry run** require `--dir`: without it the command prints `error: required flag --dir not set`
  and exits 1.
- **The full-screen view** asks for the folder in its folder dialog when `--dir` is absent.
- **`-t` and `--tasks`** are unknown-flag errors, with no alias.
- **The folder's `sandbox.json`** is always considered when no permission flag is passed, and the log folder default
  `<folder>/logs` always sits beside the task file.

This amends gralph's ADR-018 and ADR-020 (`-t` as the override) as carried by ADR-008, and ADR-009's "only `-d`
looks".

**Consequences:**

*Positive:*

- One way to name the task file, and its sandbox settings and logs always sit beside it
- Less to explain and to test

*Negative:*

- Gralph command lines that use `-t` stop working, which relaxes the drop-in goal of ADR-007 for this one flag (ADR-022);
  the CHANGELOG records the break
- A folder holding two task files needs two folders

### ADR-018: Failed tasks are reset from the menu or with --reset-failed

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

A run refuses to start while the task file holds a failed task (gralph ADR-002 as carried here). The way out is to fix
the cause and set the task's `state` back to `pending` by hand in the file. The full-screen view could not even open
such a file: the folder dialog rejected it and the tasks pane stayed empty. The wanted behavior is a reset the user can
do from the view, and a flag that does it without asking.

**Decision:**

- **Engine.** `read_tasks` reads and validates the task file without refusing failed tasks; `load_tasks` is
  `read_tasks` plus the refusal, so a run behaves as before. `reset_failed` sets every failed task back to `pending`,
  clears its `error`, saves the file atomically only when something changed, and returns how many it reset. Completed and
  pending tasks are left alone.
- **The view opens a file with failed tasks.** The tasks pane shows them with a cross, and Start stays disabled with the
  reason "N failed tasks: press r to reset".
- **Reset menu item.** `r` (and a Reset item in the menu) opens a pop-up that lists the failed tasks and asks to reset
  them: Enter confirms, Esc cancels. On confirm the file is saved with the tasks reset and the view refreshes. It does
  nothing when no task has failed, and while a run is going or finished.
- **`--reset-failed`.** The same reset without asking, in plain mode and in the view: it runs when the task file is first
  read, before the failed-task check, and prints nothing. It cannot be combined with `--dry-run`, which writes nothing.
- **An exception to "nothing is written before Start" (ADR-013).** A confirmed Reset and `--reset-failed` write
  `tasks.yaml` at once. Gate edits stay in memory until Start.

**Consequences:**

*Positive:*

- A failed run is recoverable from the view without editing the file by hand
- The flag makes scripted retries a one-liner

*Negative:*

- The reset discards the failed task's error text, so the reason for the failure is gone from the file
- A task that fails for the same reason each time is reset each time without a word when `--reset-failed` is used
- Reset writes the task file before Start, which is the one exception to ADR-013's rule

### ADR-019: The run log always goes in the run folder's logs folder, in both modes

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* the run log has no `commit` field, no `committed` event, and no `commit_failed` result; `gate_finished` is now `action_finished` and `gate_timeout` is `action_timeout`; `run_failed` is a new result.

**Context:**

`--log-dir` only worked with the full-screen view, and plain mode refused it. A run that an agent or script drives is
plain mode, so it had no record to read afterwards. Two ways to name the log folder (the flag, the view's default) also
meant two sets of rules.

**Decision:**

- **No `--log-dir`.** The flag is removed; passing it is an unknown-flag error, like `-t` and `--no-tui`.
- **One place.** Both modes write to `<dir>/logs/<YYYYMMDDTHHMMSS>/`, where `<dir>` is the folder that holds
  `tasks.yaml`.
- **Plain mode always logs.** There is no way to turn it off. The view keeps its Logging setting (default on). A dry run
  never logs, because it writes nothing.
- **Committing runs.** When a plain run commits (`--commit task` or `--commit run`; ADR-024) inside a work tree and the log
  folder is visible to git, the run refuses to start with the engine's `check_log_dir` error. Outside a work tree, or
  with `--commit none` (the default), there is nothing to check.
- **Shared record code.** The run events and the run log writer move from `alr.stream` to a neutral package,
  `alr.record`, which imports only `alr.tasks`, `alr.errors`, and the standard library. `alr.plain`, `alr.stream`, and
  `alr.tui` may import it; `alr.engine` may not.
- **Plain mode's detail log is thinner.** Plain mode does not ask Claude for stream-json, so there are no parsed
  `→ Tool` lines. `task-<id>.log` holds the lines of Claude's raw stdout and the `→ gate <cmd>` and
  `→ commit <first line of name>` markers. (ADR-023 later added the gates' and git's output and Claude's stderr to
  that file.) The ledger (`run.jsonl`) is the same in both modes.
- **Same-second runs.** If the folder already exists, the writer takes the first free name with a `-1` suffix, then
  `-2`, and so on, so one run never writes into another's record. The final name is not reported back to the caller (a
  known limit). `check_log_dir` checks the unsuffixed name, which the same ignore rule for `logs/` covers.

This amends ADR-004 (the plain front end now records events through `alr.record`) and ADR-015 (no `--log-dir`; the
Logging setting stays in the view).

*Amended by [ADR-023](#adr-023-plain-mode-records-gate-git-and-session-stderr-output):* plain mode's detail log
also holds the gates' and git's output and Claude's stderr.

**Consequences:**

*Positive:*

- Logs are in one place, so orchestration can rely on them for every real run
- One rule for the folder, instead of a flag plus a default

*Negative:*

- No way to put the logs elsewhere, or to turn them off in plain mode
- The plain detail log is thinner than the view's: no parsed tool activity (gate, git, and session-stderr lines were
  added by ADR-023)
- Another departure from gralph's `--log-dir`
- A committing run needs `logs/` ignored by git, or it will not start

### ADR-020: The view shows a ticking status line and a Time column

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* the `GateStarted` and `CommitStarted` events are `ActionStarted`, the status line says "action i of n" instead of "gate i of n", and the commit progress step is gone.

**Context:**

The view only redrew when a run event came in. A Claude session or a long gate can go minutes without one, so a run sat
still and felt dead: nothing said which step was going or for how long, and the Tasks pane showed no times at all. The
events also could not tell the view when a gate or a commit began, only when a gate finished and when a commit landed.

**Decision:**

- **Two new run events.** `alr.record.events` gains `GateStarted` (the task and the gate) and `CommitStarted` (the
  task). Both front ends emit them, right after the `→ gate <cmd>` and `→ commit <name>` activity lines. The run log
  writer ignores them, so `run.jsonl` and `task-<id>.log` are unchanged.
- **Progress lives in `alr.tui.progress`.** A `Progress` object is fed every run event and returns the status line's
  text. It counts tasks from `TaskStarted`, gates from `GateStarted` (reset at each task), and marks the commit step at
  `CommitStarted`. It takes a clock, so tests never wait. The view only feeds it events and asks for the text.
- **The status line.** One row between the top panes and the Task pane, in the form
  `task 2 of 5 · gate 1 of 3: uv run pytest · 12.3s · run 1m 4s`. The parts are joined by ` · `: `task n of N`, where N
  counts only the tasks pending at Start; then the step (`session`, `gate i of n: <first line of the command>`, or
  `commit`), the step's time, and `run <time>`. When the line is wider than its widget, the step text is cut with a
  trailing `…` so the two timers always show. Between tasks, and before an after-all commit begins, the line is only
  `task n of N · run <time>`; once the commit begins it is `task n of N · commit · <time> · run <time>`. The line is
  empty before the first task starts and after the run ends.
- **The Time column.** The Tasks pane gains a `Time` column, 11 characters wide so `10h 59m 59s` fits. The running
  task's time counts up from its `TaskStarted`; at `TaskFinished` the cell keeps the event's `seconds`. Tasks that have
  not run this time stay blank.
- **One ticker.** At Start the view sets a one-second interval that redraws the status line and the running task's
  time; every run event also redraws the line at once. The ticker stops when the run ends or the app unmounts. Times
  use `format_elapsed`: tenths under a minute (`31.0s`), then `1m 4s`, `1h 2m 3s`.

**Consequences:**

*Positive:*

- A run looks alive between events, and the user sees which step is going and how long it has taken
- The progress logic is plain Python, tested apart from Textual with a fake clock
- The run log format does not change

*Negative:*

- Two more event types that every consumer of `Event` must handle or ignore
- One more row of screen space taken from the Task pane
- The tick redraws the screen every second for the whole run

### ADR-021: The bypass flag is `--yolo`

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

gralph's flag for running sessions without a sandbox is `--skip-permissions`. It is long, and it reads like a minor
setting, when it actually hands Claude the whole machine with `--dangerously-skip-permissions`. The switch is unsafe,
and its name should say so in a word a user will remember. `alr` is still pre-1.0, so the break is cheap now.

**Decision:**

- **The flag is `--yolo`.** It does what `--skip-permissions` did: sessions run with `--dangerously-skip-permissions`,
  it wins over a folder's `sandbox.json` with no error (ADR-009), and with `--sandbox-settings` it is a usage error. Its
  help text says what it does and that what the sessions do is on the user.
- **No alias.** `--skip-permissions` is not accepted; it is an unknown-flag error, like `--no-tui` and `--log-dir`. One
  name keeps the help, the errors, and the docs simple.
- **Only the flag changes.** The view's permissions dialog keeps its "Skip permissions (no sandbox)" choice, and the run
  log keeps `"permissions": "skip"`, so logs from earlier runs read the same.

**Consequences:**

*Positive:*

- A short, honest name for an unsafe switch: nobody passes `--yolo` thinking it is harmless
- One name for the flag everywhere a user types it

*Negative:*

- Another break from gralph: a gralph command line using `--skip-permissions` must change to `--yolo`
- The flag (`--yolo`) and the words in the view and the run log (`skip`) no longer match

### ADR-022: alr has evolved beyond gralph

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

**Context:**

gralph was the starting point for `alr`. ADR-001 ported it to Python and made it the behavioral reference, and the first
tasks held `alr` to gralph's command lines, task files, and error text so the port could be checked against gralph's
tests. The port is done, and `alr` now has needs of its own. ADR-017, ADR-019, and ADR-021 already changed flags and
formats: the task file's name and place, the run log folder, and the bypass flag. Treating every gralph surface as a goal
would make each of those changes an argument about compatibility.

**Decision:**

- **gralph is the starting point and reference, not a constraint.** Compatibility with gralph's command lines, task files,
  and error text is no longer a goal. `alr` changes flags, formats, and behavior as its own needs require.
- **The CHANGELOG records the breaks.** A change that a gralph user would notice goes under `Changed` or `Removed` in
  the CHANGELOG, with the new form.
- **Rules from gralph ADRs stay as written while they are in force.** A rule that a gralph ADR set, and that this
  document set still follows, is unchanged and still says where it came from.
- **alr is a tool, not an agent.** The agent that comes later is a separate program with its own framework. It uses
  `alr` as a tool: it runs `alr --plain` and reads the exit code and the run log (`<dir>/logs/<timestamp>/run.jsonl`
  and `task-N.log`). Plain mode always writes the run log (ADR-019), so the outside agent can rely on it. `alr` embeds
  no agent framework.
- **This ADR supersedes the drop-in parts of ADR-001 and ADR-007.** Their Status lines point here. Their bodies stay as
  they were written, as history.

**Consequences:**

*Positive:*

- A flag, a format, or a message can change when `alr` needs it, without a compatibility argument
- The CHANGELOG is the one list of breaks
- `alr` stays small: no agent framework or its dependencies are carried in the runner

*Negative:*

- A gralph command line, task file, or script can stop working with `alr`; the CHANGELOG says what to change
- A reader who knows gralph cannot assume `alr` behaves the same; this document set and the CHANGELOG are the reference
- Plain mode, its exit codes, and the run log are the interface the outside agent depends on. Changing them needs care,
  a CHANGELOG entry, and the agent program updated with them

### ADR-023: Plain mode records gate, git, and session-stderr output

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* gate output is action output, and there is no git output to record, since alr starts no git commands.

**Context:**

In plain mode the gates, git, and Claude's stderr wrote straight to the terminal through inherited file descriptors, so
`task-<id>.log` held only Claude's stdout and the `→ gate` and `→ commit` markers (ADR-019). The outside agent
(ADR-022) reads that log after a failed task. It could see which gate failed but not why.

**Decision:**

- **Pipe the three streams.** The plain front end pipes a gate's, git's, and the session's stdout and stderr (the
  session's stdout was already piped) and copies them to the terminal as raw bytes, stdout to stdout and stderr to
  stderr, in the order read, so a progress bar that uses carriage returns still works.
- **Report each line as `Activity`.** Each completed line (and a last line with no newline) is reported as an `Activity`
  event, so the run log writer puts it in `task-<id>.log`. The stream front end already does the same for the view.
  Only stdout is kept for the result line; stderr never reaches it.
- **Bounded reads for gates and git.** Once a gate or git command has exited, its output is read for at most 2 seconds
  more (the grace period in `alr.engine.proc`). Then the read is cut off and the process's pipes are closed. A gate that
  starts a dev server or a daemon in the background, or one that leaves the process group with `setsid`, can keep the
  pipes open after its own exit. Before this change the gate inherited the terminal, so nothing waited for the pipe.
  With pipes and no limit, the run would hang until the gate's time limit stopped it. The gate's exit status is its
  result. Lines completed before the cut-off are reported. A partial line still waiting for its newline is dropped (it
  has already reached the terminal), and output a leftover process writes later is not logged.
- **The session is read to the end.** Its output is not cut off, because the result line is in that output and the
  outcome rule reads it.
- **The log format does not change.** `run.jsonl` and the `task-<id>.log` line shapes are as before; the file only has
  more lines.

This amends ADR-019 (its plain detail log), and keeps the interface ADR-022 names.

**Consequences:**

*Positive:*

- The outside agent sees why a gate or a commit failed from the log alone
- Plain and stream front ends now record the same kinds of output
- A gate that starts a background process (a dev server, say) no longer hangs or times out; the run moves on about 2
  seconds after the gate exits

*Negative:*

- Bigger logs, as gate output can be long
- A gate that checks for a terminal (`isatty`) now sees a pipe, so it may drop color or progress output
- Stdout and stderr are read separately, so on the terminal they can interleave slightly differently than with a shared
  terminal
- Output a leftover background process writes after a gate's or git's cut-off is not logged, and a partial line at the
  cut-off is dropped
- A session that leaves a background process holding its output still holds the run up, since the session is read to
  the end
- A progress bar that redraws its line with carriage returns shows normally on the terminal, but `task-<id>.log` holds
  it as one line with the carriage returns inside. It is reported when the next newline or the end of the stream arrives.
  The full-screen view's log already behaves this way
- Plain mode's exit codes and log format are the interface the outside agent depends on; changing them needs the care
  ADR-022 asks for

### ADR-024: One `--commit` flag with three modes: none, task, and run

[Back to Decision Summary](#decision-summary)

**Status:** Superseded by ADR-026. The text below is kept as it was.

**Context:**

Two flags, `--commit` and `--commit-after-all`, chose when to commit, and passing both was a usage error. Two flags that
conflict are one choice. The view had a matching dropdown with no way to turn commits off, so a plain run touched git
only on request while the view committed by default. The mode names also need a vocabulary: the task file talks about
tasks, and "session" already means each task's Claude session, so "session" would mislead.

**Decision:**

One flag, `--commit {none,task,run}`, default `none`.

- **Modes.** `none` never touches git, as a run without a commit flag did. `task` commits each completed task after its
  gates pass (the old `--commit`). `run` makes one commit after the last task, and none on a failed or stopped run (the
  old `--commit-after-all`, ADR-014). Its subject is `alr: <n> tasks completed`, or `alr: 1 task completed` for one task,
  and its body lists `<id>: <name>` for each task. `CommitMode` becomes `NONE`, `TASK`, and `RUN`, with the values `"none"`,
  `"task"`, and `"run"` (it was `PER_TASK` and `AFTER_ALL`).
- **Names.** `run` and not `session`, because a session is each task's Claude session. `task` and `run` follow the task
  file's own words.
- **Default.** `none`, so plain mode touches git only when asked. The view's default changes from per task to none, and
  its Commit dropdown offers none, per task, and after all. The dropdown starts from the flag and locks once Start is
  pressed. Outside a git work tree the dropdown stays usable, and the note "no git repository: nothing will be
  committed" shows when a mode other than none is chosen.
- **The view's work-tree lookup.** The view looks for a work tree only when a mode other than none is chosen: at launch
  when the flag gives `task` or `run`, or when the user picks one of them in the dropdown. With `none` git is never
  touched at mount, the note is never shown, and no lookup runs until the user picks `task` or `run`. Once the lookup
  has answered, the answer is kept and no lookup is repeated. Picking `none` again hides the note at once, and a lookup
  still running cannot show it. A failed lookup leaves the note hidden and the view running, and the next pick of
  `task` or `run` tries again. Start still opens the repository for `task` and `run` only, and reports its own errors.
- **No alias.** The old `--commit-after-all` and a bare `--commit` with no value are usage errors, as `--no-tui`, `-t`,
  `--log-dir`, and `--skip-permissions` already are.
- **Check order.** A committing run checks the repository, then the log folder, then the clean tree. A tree dirty only
  with the run's own `logs/` folder is told that the log folder must be ignored, not that the tree is dirty.
- **`--version`.** It also prints the OS and architecture after the version, such as `alr version: 0.0.9 linux/x86_64`.
  This is a separate, small change made in the same loop.

This amends ADR-014 (the flags and the view's commit setting) and ADR-019 (its commit flags).

**Consequences:**

*Positive:*

- One choice, one flag: the conflicting-flags error no longer exists
- A run in the view no longer commits unless asked
- The mode names match the task file's words

*Negative:*

- Scripts that use `--commit` alone or `--commit-after-all` change to `--commit task` or `--commit run`
- Someone used to the view committing per task by default has to pick it
- A `none` run can leave an unignored `logs/` folder in the tree; the next committing run now says the log folder must
  be ignored (it used to say the tree is dirty)
- Known limit, inherited from before the single flag: after a failed run in a commit mode the work stays in the tree,
  and the next committing run refuses a dirty tree until the user cleans it up. In `task` mode only the failed task's
  partial work is left, and it can be discarded. In `run` mode the tree also holds the work of every task already
  marked `completed`, and alr never redoes a `completed` task, so that work must be committed by hand first and never
  stashed or cleaned (the README has the steps); it is then in the user's commit, not in a single `run` commit. A
  failed final `run` commit also leaves the work staged and every task `completed`

### ADR-025: Every outcome has an exit code and a reason

[Back to Decision Summary](#decision-summary)

**Status:** Accepted

*Amended by [ADR-040](#adr-040-sighup-stops-a-run-like-sigterm):* a SIGHUP stops a run like a SIGTERM and exits 129; the Stopped row of the exit table gains it.

*Amended by [ADR-026](#adr-026-commits-are-actions-the-task-file-has-after_task-and-after_run):* exit code 4 now means an `after_run` action failed (it meant a failed commit), and its result is `run_failed`. Everything commit-specific is gone: the commit lock, the clean-tree, ignore, and pre-add checks, the refusal reasons `dirty-tree`, `task-file-visible`, `log-folder-visible`, `git-error`, and `locked`, the `commit_failed` result, and the commit modes' rules for when a task is `completed` (a task is `completed` when its session and every `after_task` action succeed). The other codes and reasons stand.

**Context:**

The outer agent drives `alr --plain`, reads the exit code and `logs/<timestamp>/`, reviews a failure, remediates it, and
restarts the loop with a retry cap. Before this ADR almost every failure exited 1, a commit failure was labeled `stopped`, a refusal
to start looked like a failed task, the log could not say which commit mode ran, and a failed commit left tasks marked
`completed` whose work was never committed. Two adversarial reviews found these. The owner's rule: **`completed` means
complete.** A commit is a step like a gate; if it fails, the task failed, and the failure carries a logged reason.

**Principle: deterministic and idempotent.** The same command on the same inputs (task file, flags, work tree,
repository state) gives the same outcome, and rerunning after any outcome is safe: it redoes the work from a
well-defined state or refuses with a reason, and never builds on a half-finished state. Known exceptions: Claude's
output can differ between runs; on platforms without `PR_SET_PDEATHSIG` a SIGKILL of alr during a commit can still let
the commit land afterwards; a SIGKILL during a post-commit hook leaves a commit that `tasks.yaml` does not record (see
Limits); log folder names carry a timestamp and a `-1` suffix, so they never collide but are not
identical.

**Decision:**

*The contract.*

| Outcome                  | Exit                                      | Log                                          | Reason                                                                                                                                                                                                                                                                  |
| ------------------------ | ----------------------------------------- | -------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Completed                | 0                                         | `run_finished` result `completed`            | none                                                                                                                                                                                                                                                                    |
| A task or gate failed    | 1                                         | result `failed`                              | the gate's or session's own text, in `error`                                                                                                                                                                                                                            |
| Usage error (a bad flag) | 2                                         | none                                         | argparse's message                                                                                                                                                                                                                                                      |
| Refused to start         | 3                                         | none                                         | first stderr line: `error: refused: <reason>: <message>`                                                                                                                                                                                                                |
| A commit failed          | 4                                         | result `commit_failed`; the task is `failed` | `error`: `commit failed: <first line of git's or the hook's output>`; from the pre-add re-check, `commit failed: task file visible: <path>` or `commit failed: log folder visible: <logs dir>`; or `commit failed: <git's message>` when git cannot answer the re-check |
| Stopped                  | 130 (SIGINT), 143 (SIGTERM), 129 (SIGHUP) | result `stopped`                             | none                                                                                                                                                                                                                                                                    |

Refusal reasons: `dirty-tree`, `task-file-visible`, `log-folder-visible`, `failed-tasks`, `invalid-task-file`,
`invalid-sandbox-settings`, `log-unwritable`, `task-file-unwritable`, `git-error`, `locked` (another committing run holds
the repository's commit lock). Whenever alr can tell for sure why it will not
start, it names the reason; a refusal never falls back to a bare exit 1. `git-error` covers git failing while alr looks
at the repository before the run starts (`rev-parse`, `status`, `check-ignore`), or alr failing to open or lock the
commit lock file (a `check-ignore` that fails during a run is a commit failure instead),
`invalid-sandbox-settings` an unreadable or invalid sandbox
settings file, `log-unwritable` a run log folder that cannot be created or opened at startup, and `task-file-unwritable` a
save of the task file at startup that fails: the `--reset-failed` reset, or, in the view, the edited gates saved at the same point
(a log write that fails mid-run is a run failure, exit 1, and its text carries the cause). The text after the reason is the existing message. A refusal leaves nothing behind: no run log, no `logs/` folder it had to create, and the task file as it was. Nothing
ran, and a log for a "log folder visible" refusal would create the dirt it refused over. The two refusals that can only
be known once the log is being opened, `log-unwritable` and `task-file-unwritable`, remove the run folder and any `logs/`
folder they made (the latter only while it is empty).

*Log fields.*

- `run_started`: `"commit": "none" | "task" | "run"` (was a boolean). With no repository found, the field still names
  the requested mode and the existing stdout note says nothing will be committed.
- `run_finished`: `result` in `completed | failed | commit_failed | stopped`, `error` as today, and `exit`, the code
  alr is about to return.
- `task_finished`: in `run` mode a task whose gates passed is `passed` (not yet committed); the successful run's
  `run_finished` completes them. In `none` and `task` modes it says `completed` or `failed`, and in `task` mode
  `completed` is written only after the commit succeeds.
- `committed`: unchanged (task id and hash); in `run` mode it names the last task.

*Task lifecycle.*

- `none`: `completed` when the gates pass (unchanged).
- `task`: before each commit alr re-checks that the task file and the run's log directory (when the run keeps a log) are
  still ignored. The log check covers the whole `logs/` directory, so a visible older run's folder counts too. If a path
  is visible, the task fails with that reason (`task file visible: <path>` or `log folder visible: <logs dir>`) and
  nothing is staged or committed. If git cannot answer the check, the task fails with git's message. `run` mode does the
  same once, before its one commit. A task is `completed` only after its commit succeeds. A failed commit (git,
  a hook, a missing identity, git's own lock, a signing program) marks the task `failed` with the reason, leaves the work
  staged, and exits 4.
- `run`: all-or-nothing. In-memory state drives the live view; `tasks.yaml` is written once, at the end. If the single
  commit succeeds, every task that ran becomes `completed`. If a task or gate fails, that task is `failed` and the
  others `pending`. If the commit fails, the last task is `failed` with the reason and the others stay `pending`. A
  failed or stopped `run` leaves nothing marked completed, so the leftover work may be discarded and the run repeated.
- A stop leaves the interrupted task `pending`, as today. In `run` mode a stop before the commit lands leaves
  `tasks.yaml` untouched, byte for byte. A stop that arrives after `git commit` has already made the commit (a
  post-commit hook, the hash lookup) does not undo it: the tasks that commit covers are saved `completed` before the
  stop is re-raised, so a rerun never redoes committed work. A save of those
  tasks that fails exits 4 (commit failed) in every mode, in place of a stop's
  129, 130, or 143 when a stop led to it, and its error names the commit. The
  full-screen view exits with the same codes: it carries the signal that stopped it (SIGTERM is 143, SIGHUP 129), and a
  second Stop press exits with the code of the stop under way. `run_finished.error` for a failed `task`-mode commit
  carries the usual `task N: <name> failed:` prefix, as a gate failure does.

*Implementation.*

- Each error class carries its exit code and `main` maps it: refused (with the reason word), commit failed, stopped
  (with the signal), run failed. No scattered `return 1`.
- Every refusal except the two named above is raised before the run log opens. `--reset-failed` is applied only after
  the refusal checks pass, so a refused run changes nothing on disk. `--dry-run` runs the same refusal checks in the
  same order as a real run, with or without `--commit`: a failed task (`failed-tasks`: the table is printed, then
  exit 3), and whether the log folder can be written (`log-unwritable`, decided from the nearest existing folder, since
  a dry run creates nothing). With `--commit task|run` it first runs the repository checks: the task file (`task-file-visible`), the commit lock
  (`locked`, which a dry run only looks at), the log folder (`log-folder-visible`), and the clean tree (`dirty-tree`). In plain mode and the view alike, `--reset-failed` is
  applied in memory first and saved to disk only after every other refusal check has passed and the run
  log has opened; a
  `task-file-unwritable` refusal then removes the folder the log made, and the `logs/` folder too when the log created
  it and it is empty. The save writes a uniquely named temporary file beside the task file and replaces the task file
  atomically, so a file of the user's own such as `tasks.yaml.tmp` is never touched.
- The commit failure reason is the first non-empty line of git's combined output, trimmed to 200 characters; the full
  text is in `task-N.log`.
- A task `name` containing a line break (anything `str.splitlines` splits on) or any other control character except
  tab (`\x00` to `\x08`, `\x0a` to `\x1f`, `\x7f` to `\x9f`) is rejected at load, with an error naming the task id:
  a name becomes a commit subject in git's argv, where a NUL crashes the call, and a one-line log field. The bundled
  skill documents the rule.
- Commit safety: a committing run holds an exclusive `flock` on `alr.lock` in the repository's absolute git directory
  (`.git/alr.lock`; a linked worktree has its own git directory, so its own lock) for the whole run, however it ends,
  and a second committing run is refused as `locked`. The kernel's lock, not the file's existence, is the guard, so it
  is gone when alr dies by any signal and the file a finished run leaves is no lock. It is taken after the task file
  check and before the log folder and clean tree checks, since a run that holds it leaves the tree dirty. A dry run
  with a commit mode only looks, with a shared lock and without making the file. The `git add` and `git commit` alr
  starts run in their own session, so they have no controlling terminal: a program that prompts on `/dev/tty` (a
  signing program, say) fails instead of waiting on a person. A program that opens a terminal by path (`GPG_TTY`) or a
  GUI pinentry through gpg-agent is not stopped by this and can still wait; a stop still gets it out. On Linux they also
  get SIGTERM from the kernel when alr dies (`PR_SET_PDEATHSIG`), so git removes its index lock and no `git add` or
  `git commit` alr started lands afterwards; elsewhere that is a documented limit. Right before every `git add`, the
  task file and the `logs/` directory are checked against git's ignore rules again, because a task's own commands can
  edit `.gitignore`.

*Limits.* The guards above do not cover these cases:

- PDEATHSIG reaches only the `git add` and `git commit` alr starts. The hooks git runs, the gates, and the Claude
  sessions do not get it. After a SIGKILL of alr they can keep running, and a gate or session still running can write
  into a later run's commits once the lock is free.
- A SIGKILL while a post-commit hook runs leaves the commit landed while `tasks.yaml` still says `pending`; the next run
  redoes that task. No `git add` or `git commit` that alr started lands after alr is gone, but a commit that landed
  before a post-commit hook finished is not recorded.
- The lock stops only another alr run that commits. A `--commit none` run in the same work tree is not stopped, and
  what it writes can be committed by the other run.
- The re-check covers the task file and the `logs/` directory only. Another ignored file that a task un-ignores (`.env`,
  build output) is staged by `git add -A` and committed. A pre-commit hook that edits `.gitignore` and runs `git add`
  after the check is not caught.
- The minimum git is 2.13 (`git rev-parse --absolute-git-dir`); an older git refuses every committing run with
  `git-error`.
- The dry run's lock check takes a brief shared lock, so a real run starting at that instant can be refused `locked`
  and should be rerun.
- The view's redundant mount-time work-tree lookup is dropped.

*Staging.* Stage 1 is the contract and lifecycle (exit codes, refusals, log fields, the `run` and `task` lifecycles,
name validation). Stage 2 is commit safety (the lock, git's own session, `PR_SET_PDEATHSIG`, the pre-add ignore
re-check); both stages are built.

*Testing.* A unit test per exit code, refusal reason, log field and `run_finished` result; the `run` states (failed task,
failed commit, stopped, success); a failed `task` commit keeps the work staged and the task `failed`; one e2e test per
exit code. Each new test is proven by breaking the code it covers, and a final adversarial review runs before the PR.

This amends ADR-024 (the lifecycle and log of each commit mode) and ADR-019 (the run log fields).

**Consequences:**

*Positive:*

- One unambiguous answer per outcome for a driving program
- No task is complete unless it is
- A failed or stopped `run` is safe to discard and repeat; the README's lost-work warning goes away
- On Linux, a SIGKILL of alr cannot land a commit that alr started after alr is gone; the one window that remains, a
  SIGKILL during a post-commit hook, is under Limits

*Negative:*

- Breaking changes to exit codes (a stop and a refusal were 1), to the `commit` field's type, and to the saved state of
  `run` mode; all pre-1.0 and allowed by ADR-022
- A long `run` that fails late is repeated from the start
- `completed` in `task` mode now also means committed
- One more word, `passed`, in the log
- On platforms without `PR_SET_PDEATHSIG` a SIGKILL during a commit can still land the commit
- The lock stops only another alr run; a person's own git commands in the work tree are not blocked by it

### ADR-026: Commits are actions: the task file has `after_task` and `after_run`

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. It supersedes ADR-014 and ADR-024 and amends ADR-008, ADR-009, ADR-013, ADR-015, ADR-019, ADR-020, ADR-023, and ADR-025. Amended by ADR-029.

*Amended by [ADR-029](#adr-029-a-task-may-carry-its-own-actions-run-before-sharedafter_task):* a task may carry its own `actions` list, run before `shared.after_task`. Where this ADR says "every `after_task` action" read every action in both lists; `ALR_TASK_ID` and `ALR_TASK_NAME` are set for a task's own actions too; the progress step count covers both lists; the per-task refusal names the new key; and a task with an unknown key is refused.

**Context:**

`--commit none|task|run` (ADR-024) put git inside alr: about 450 lines in `engine/commit.py`, a lock, a clean-tree
refusal, an ignore re-check, five refusal reasons, a log field, and the TUI's Commit dropdown. The owner's idea (2026-10-08)
is that a commit is not special: it is one more command that must succeed, so it belongs beside the gates. The same idea
gives the post-run step that `make build` or a push needs. alr keeps one rule from ADR-025: **`completed` means
complete**. A word problem came with it. "Gate" means a check that decides a pass, and a commit or a push decides nothing.

**Decision:**

*Vocabulary.* An **action** is a command alr runs through `sh -c`; if it fails, the run stops. Where a list sits in
the task file says when its actions run. "Gate" leaves the vocabulary.

*The task file.* `shared.gates` and its `cmd` key are replaced by two optional lists. Each entry has `action`
(required) and `timeout` (optional); nothing else is allowed.

```yaml
shared:
  prompt: ...
  after_task:
    - action: ./build/build.sh
      timeout: 10m
    - action: >-
        git add -A -- :/ && git reset -q -- "$ALR_TASK_FILE" "$ALR_LOG_DIR" &&
        (git diff --cached --quiet || git commit -s -m "$ALR_TASK_NAME")
  after_run:
    - action: git push --dry-run
```

`after_task` keeps the undecided/decided rule of `gates`: an absent key is undecided and the view asks; `[]` is a decision
that there are none. `after_run` has no prompt: absent and `[]` both mean none.

*The lifecycle.*

```mermaid
flowchart TD
    A[session for task] --> B[after_task actions, in order]
    B -->|any fails| X["task failed, run stops, exit 1"]
    B -->|all pass| C["task saved completed"]
    C --> D{another task?}
    D -->|yes| A
    D -->|no| E[after_run actions, in order]
    E -->|any fails| Y["run stops, exit 4, tasks stay completed"]
    E -->|all pass| F["exit 0"]
```

- A task is `completed` only after its session reported success and every `after_task` action exited 0. A failing or
  timed-out action saves the task as `failed` with that action's text as the reason, and later actions do not run.
  alr does not undo what earlier actions did, so a commit action goes last in the list.
- `after_run` runs at the end of every run that has no failed task, including a run where every task was already completed, so a rerun after an `after_run` failure retries it. Its failure changes no task's state: the tasks stay `completed`.
- Each action has a timeout: `--action-timeout`, else its own `timeout`, else 10 minutes (the flag wins).
- alr sets these environment variables on the action's process, so a value is data to the shell and never code:
  `ALR_TASK_ID` and `ALR_TASK_NAME` (`after_task` only), and `ALR_TASK_FILE` and `ALR_LOG_DIR` (both lists).
  Names are single-line (ADR-025), so a commit subject stays one line.
- alr has no commit concept. It checks nothing about git, takes no lock, and a task is not guaranteed its own commit:
  a commit action takes whatever is in the tree. Keeping `tasks.yaml` and the logs out of a commit is the action's job;
  the template and the bundled skill show the `git add` above. It adds everything from the repository root (`:/`), then unstages the run folder's own files by variable, so an ignored run folder (the layout alr has always asked for, such as `.local/` in `.gitignore`) works and a visible one is still kept out. The `git diff --cached --quiet ||` part is there because a task that changed nothing has nothing to commit; without it a clean tree makes the action fail (a verify-only task, or a rerun after a stop between the commit and the save). The run folder must be inside the work tree for this action: if it is outside, git refuses the `git reset` paths (exit 128), so that step is dropped and the run folder is kept out of the repository. An `:(exclude)` pathspec was rejected because git exits 1 when it names an ignored path.

*Exit codes.* 0, 1, 2, 3, 130 and 143 are unchanged. **4 now means an `after_run` action failed** (it meant a failed
commit); the table stays contiguous, and alr's own codes stay below 64, clear of `sysexits` and `timeout(1)`. The log
result for it is `run_failed`. The result `commit_failed` and the `commit` log field go. The refusal reasons `dirty-tree`,
`task-file-visible`, `log-folder-visible`, `git-error`, and `locked` go with the code that raised them; the others stay.

*Breaking changes, no aliases (the repo is private; ADR-022).* `--commit` is refused with a message that says commits are
now actions; `shared.gates` and `cmd` are refused naming `shared.after_task` and `action`; `--gate-timeout` is renamed
`--action-timeout`.

*The view.* The Commit dropdown and its no-repository note go. The Gates dialog becomes an Actions dialog with two
stacked lists, "After each task" and "After the run", and the `(g)ates` button becomes `(a)ctions`. The "Gates & commits"
pane becomes "Actions" and shows action results, with no commit hashes: alr no longer sees a commit, and git's own
output is the action's output in the log. The progress line loses its commit step, and its step count is the number of
`after_task` actions.

*Code.* `engine/commit.py`, the lock, the pre-add re-check, and the `Committed` and `CommitStarted` events are removed.
`engine/gates.py` becomes `engine/actions.py`; one `run_actions` function runs either list and returns the first
failure, so the timeout, the cancellation, and the log lines are shared. `tasks.py` parses and saves both lists.

*Testing.* A unit test per rule: key validation, each migration error, the environment variables, order and first-failure
stop, and exit 4. The e2e tests (black-box, in a container against the wheel; they share nothing with the unit tests)
replace `test_commit*.py` with real `git commit` actions: a commit per task, commit-last ordering, a failing action
failing its task, an `after_run` failure with exit 4 and tasks still completed, and the safe `git add` leaving out
`tasks.yaml` and `logs`. Each new test is proven by breaking the code it covers, and a final adversarial review runs
before the PR.

**Consequences:**

*Positive:*

- About 450 lines of git code, the lock, and five refusal reasons go; alr touches git nowhere
- A failed commit fails the task with no special case: `completed` still means complete
- Users own the commit message, the signing, the hooks, and the push
- A post-run step exists for a build or a push, and an outer agent can tell a failed task (1) from a failed final step (4)
- One word for every command alr runs, and the key names say when

*Negative:*

- Breaking changes to the task file, a flag, an exit code's meaning, and the log; allowed pre-1.0 (ADR-022)
- A task no longer gets its own commit by guarantee: a clean-tree check cannot run as an action
- A careless `git add -A` commits `tasks.yaml` and the logs; only the template and the skill prevent it
- An earlier action's side effects stay when a later one fails, so order is the user's to get right
- The safety ADR-025 added around committing (the lock, the ignore re-check, `PR_SET_PDEATHSIG`, the commit session) is gone; two runs in one work tree can commit at once, and a SIGKILL of alr can leave an action still running

### ADR-027: Sandbox presets: alr writes the run folder's `sandbox.json`

[Back to Decision Summary](#decision-summary)

**Status:** Superseded by [ADR-032](#adr-032-sandboxes-are-files-in-the-config-folder-picked-by-name). Presets live in files, the switches are gone, and alr no longer writes the run folder's `sandbox.json`. It had amended ADR-009 (alr now writes the file ADR-009 reads) and ADR-021 (a third answer to the permissions question).

**Context:**

A sandboxed run needs a Claude Code settings file, and alr forces three keys on it (ADR-009, the wiki's Permissions page).
The rest of the file is the user's. In practice nobody writes one: the owner reports never getting past the sandbox docs
and running every loop with `--yolo` (issue #14; both voyager runs on 2026-10-29 logged `"permissions":"skip"`). The
pain is not JSON. It is granularity: the sandbox settings reference asks for paths, domains, and socket rules, when
the question the user can answer is "may sessions reach the web?". A tool whose design says a run never ends up
unsandboxed by accident has, in effect, a sandbox nobody turns on.

Three places could ask the questions: the `alr-task-file` skill while it writes `tasks.yaml`, a wiki page of files to
copy, or alr's own permissions dialog. The owner wants to answer them in alr's screen, before Start.

**Decision:**

*Vocabulary.* A **preset** is a named, fixed answer to the permissions question that alr turns into a settings file.
There are two: **Tight** and **Large**. A **switch** is one of three yes/no adjustments to a preset. The same preset and
switches always produce the same bytes.

*The presets and switches.*

| Switch                  | Tight | Large | What it sets in `sandbox`                                   |
| ----------------------- | ----- | ----- | ----------------------------------------------------------- |
| Reach the web           | off   | on    | `network.allowedDomains`: the fixed list below              |
| Run Docker              | off   | on    | `excludedCommands` and top-level `permissions.allow`: below |
| Hide credential folders | on    | on    | `filesystem.denyRead`: the fixed list below                 |

- The credential list is `~/.ssh`, `~/.aws`, `~/.gnupg`, `~/.config/gh`, `~/.netrc`, and `~/.claude`.
- The web list is `github.com`, `*.githubusercontent.com`, `crates.io`, `*.crates.io`, `pypi.org`,
  `files.pythonhosted.org`, `registry.npmjs.org`, `proxy.golang.org`, `sum.golang.org`, and `storage.googleapis.com`.
  Decided at build: the web switch writes this fixed list, not a bare `*`. Either way the switch is one deterministic
  value.
- "Run Docker" writes `sandbox.excludedCommands: ["docker *", "./build/build.sh", "./build/build.sh *"]` and, beside
  `sandbox`, `permissions: {"allow": ["Bash(docker *)", "Bash(./build/build.sh)", "Bash(./build/build.sh *)"]}`. Both
  are needed (#47). An excluded command still goes through Claude Code's normal permission check, and an unattended
  session has nobody to approve it, so `docker *` alone was denied. The allow rules answer that check. `build.sh` is
  listed because it calls Docker: left in the sandbox, it could not reach the Docker socket.
- "Run Docker" is the only switch that weakens the sandbox: an excluded command runs with the user's full access, and
  `docker *` covers everything Docker can do, including a compose file the session just wrote. Running `build.sh`
  outside the sandbox adds no new reach. The session can edit `build.sh`, but `docker run -v /:/host` already gave it
  the host. The dialog says so next to the switch. It is off in Tight for that reason.
- The file alr writes also carries the three forced keys (`enabled`, `allowUnsandboxedCommands`, `failIfUnavailable`),
  so the file alone describes the box; `sandbox_args` still forces them at run time, so a hand edit cannot weaken them.
- Serialization is `json.dumps(settings, indent=2, sort_keys=True)` plus a newline. A key a switch turns off is absent,
  not `false` or `[]`.

The Tight preset, with no switch moved, is therefore:

```json
{
  "sandbox": {
    "allowUnsandboxedCommands": false,
    "enabled": true,
    "failIfUnavailable": true,
    "filesystem": {
      "denyRead": ["~/.ssh", "~/.aws", "~/.gnupg", "~/.config/gh", "~/.netrc", "~/.claude"]
    }
  }
}
```

*The file.* A preset is written to `<folder>/sandbox.json`, the path ADR-009 already reads, so the next run of that
folder needs no flag and the folder still reproduces the run. alr owns this file: a preset replaces whatever is there.
There is no round-trip from file to preset, no marker key, and no attempt to tell alr's file from a hand-written one.

*When it is written.* On Start, in the same startup step as the `tasks.yaml` save (the `--reset-failed` reset and the
view's action edits): after every check has passed and the run log has opened, where `task-file-unwritable` is raised
today. The order inside the step is: write `sandbox.json` atomically (temporary file, then rename, as `save_for_start`
does), then save `tasks.yaml`. If that save fails, alr puts the previous `sandbox.json` back from the bytes it read
before writing, or removes the new file when there was none, then raises `task-file-unwritable` as today. If that
restore fails too (a full disk, say), the refusal keeps the
reason and its message and adds that the file could not be restored and now holds the preset. A
`sandbox.json` alr cannot write is a new refusal reason, `sandbox-file-unwritable`, exit 3, and like every refusal
decided after the log opens it removes the log folder it created. So a refused run still leaves the folder as it was
(ADR-025), and nothing is written when the user cancels the dialog or quits. The dialog says this in words under its
preview: "Written to `<folder>/sandbox.json` when you press Start. Cancel or Quit discards it."

*Plain mode: `--sandbox tight|large`.* The flag is the third answer to the permissions question, beside
`--sandbox-settings` and `--yolo`. With either of those it is a usage error, exit 2, like `--sandbox-settings` with
`--yolo`. It writes the preset to `<folder>/sandbox.json` at Start, as the view does, then runs with it. It wins over an
existing `<folder>/sandbox.json`, which it replaces. The command line has the two presets and no switches: an outer
agent driving `alr --plain` picks Tight or Large. The flag does not change the plain `sandbox settings:` line's format.

*Dry run.* `--dry-run --sandbox tight` validates as a real run would, prints
`sandbox settings: <folder>/sandbox.json (tight preset; written on a real run)`, and writes nothing.

*The view.* The permissions dialog becomes one screen:

- Radio choices, in this order: **Use the settings file `<path>`** (present only when a file answered the question:
  the folder's `sandbox.json`, or the `--sandbox-settings` file, whose path it shows), **Tight sandbox**, **Large
  sandbox**, **Skip permissions (no sandbox)**. The old path field goes.
- Pre-selection follows whatever answered the question: the file radio when a file did, Large or Tight when `--sandbox`
  did, Skip when `--yolo` did, and Tight when nothing did.
- Launch behavior is unchanged: when a flag or the folder's file answers the question, the dialog does not open at
  launch and Start is available at once. `p` opens it any time before Start, as today, and the user may change the
  answer there; a preset chosen over a folder file replaces that file on Start.
- An unreadable or invalid folder `sandbox.json` is refused before the view opens, exit 3 with `invalid-sandbox-settings`,
  as today. The file is alr's own output, so this means someone edited it; the fix is to delete it or pass `--sandbox`.
- The three switches sit under the radios. Choosing a preset sets them; moving one departs from the preset. They are
  greyed when the folder's file or Skip is chosen.
- A read-only preview shows the JSON a preset would write, or the folder's file as it is. Under it, the note above for a
  preset, or "Nothing is written. Pick a preset to replace it." for the folder's file.
- The strip reads `Permissions: sandbox (tight)`, `sandbox (large)`, `sandbox` (the folder's file), or `skip`. A preset
  with a moved switch reads `sandbox (tight, adjusted)`.
- OK stores the choice in the view's settings; Start writes the file. Esc and Cancel leave the choice unset as today.

*Precedence (replaces the wiki's list).* `--sandbox-settings`, `--yolo`, and `--sandbox` are each one answer; any two
together exit 2. One flag answers the question and the dialog does not open at launch. With no flag,
`<folder>/sandbox.json` answers it in both front ends. With neither, plain mode exits 2 and the view asks. The view has
to keep "a file answered" apart from "a preset answered" in its settings, which `resolve_sandbox` does not today.

*Run log.* Unchanged: `"permissions":"sandbox"` or `"skip"`. The file in the folder is the record of which preset ran.

*Out of scope.* Presets beyond two, per-project domain lists, editing the folder's file in the view (the viewer stays
read-only), recognizing alr's own file, and any change to `sandbox_args` or the forced keys.

*Testing.* A unit test per rule: each preset and switch combination produces the stated bytes; the conflicts exit 2;
the dry run writes nothing; a refusal leaves no file; `sandbox-file-unwritable` removes its log folder; a failed
`tasks.yaml` save puts the previous `sandbox.json` back or removes the new one; the dialog's pre-selection for each
answer; `p` after a flag; greyed switches; the strip text. The e2e tests (black-box, against the wheel) cover `--sandbox tight`
writing the exact file and the fake claude receiving the forced keys, `--sandbox large` replacing an existing file,
and the two flag conflicts.

**Consequences:**

*Positive:*

- A sandboxed run is two keystrokes from the dialog, with nothing to read first; `--yolo` stops being the easy path
- The same answers give the same file, so a preset run is as reproducible as any other
- The folder keeps working as ADR-009 designed: the second run needs no flag
- Plain mode and the view answer the question the same way, with the same file

*Negative:*

- alr now writes a file it did not before, which the view's "nothing is written until Start" promise has to carry
- alr owns `<folder>/sandbox.json`: a hand edit survives only until someone picks a preset again
- The web list is an opinion that will need updating as toolchains change
- "Run Docker" punches a hole the rest of the sandbox cannot close; the dialog can only say so
- The command line gets the presets but not the switches

### ADR-028: Publish releases to PyPI with trusted publishing and manual approval

[Back to Decision Summary](#decision-summary)

**Status:** Proposed. This is the first written release process for alr; it amends no earlier ADR. A tag still marks a release, and now the release workflow also publishes the wheel.

*Amended by [ADR-041](#adr-041-the-tool-is-renamed-from-alr-to-milhouse):* the tool is `milhouse`, so wherever this ADR says `alr`, read `milhouse`: the PyPI project is `milhouse` (the fallback is `milhouse-cli`), the repository is `twistingmercury/milhouse`, the install and update commands are `uv tool install milhouse` and `uv tool upgrade milhouse`, the CI workflow is `milhouse-ci.yaml`, and the wheel is `milhouse-<version>-py3-none-any.whl`. The tag `v0.6.0` was pushed before the release workflow existed, so the rehearsal tags are `v0.6.1rc1` and `v0.6.1rc2` and the first real release is `v0.6.1`. The plan is `docs/plans/2026-11-19-milhouse-pypi-release.md`. The rest of the text below is kept as written.

**Context:**

Installing alr today means cloning the repository, checking out the tag, and running the Docker build (the wiki's Install page). The audience the owner has in mind is a developer who is not a Python developer, who wants to install alr once and update it with one command, and who should never see a build step. Three things stand in the way:

- Nothing is published. The v0.2.0 tag has no release assets, and `alr` is not on PyPI (a 404 on 2026-10-30).
- Installing from the git tag (`uv tool install git+https://...@v0.2.0`) works but reports `alr version: 0.0.1`, because the version is stamped only inside the Docker build (`uv version ${BUILD_VER}` in `build/Dockerfile`). A wheel built any other way carries the placeholder from `pyproject.toml`.
- A wheel attached to a GitHub release gives install-once but no update path: uv pins the URL, so `uv tool upgrade alr` does nothing. A private index on GitHub Pages would fix that without PyPI but adds more moving parts than either option.

The owner accepts uv as the one prerequisite for the first release, and wants every upload to wait for their approval.

**Decision:**

*What the user types.* Install is `uv tool install alr`; update is `uv tool upgrade alr`. Nothing else. This is the only option under which both commands are the ones a non-Python developer would guess, and it is why PyPI is the registry and not a GitHub release alone.

*Trusted publishing, no stored token.* The repository is registered on PyPI as a trusted publisher of the project `alr`: owner `twistingmercury`, repository `agentic_loop_runner`, workflow file `release.yaml`, environment `pypi`. PyPI issues a short-lived upload credential to that workflow at run time by verifying GitHub's OIDC token. No API token is created, stored as a secret, or passed through a settings file. The same registration is made on TestPyPI.

*A pending publisher, and the name.* The project `alr` does not exist on PyPI yet, so the registration is made as a pending publisher from the owner's account settings. The first upload creates the project and converts the publisher to a normal one. A pending publisher does not reserve the name: only the first successful upload claims it, and PyPI may refuse a name it judges too close to an existing project. `alr` is free on PyPI and TestPyPI as of 2026-10-30. If it is taken or refused by the time of the first upload, the package is named `alr-cli` (the owner's choice): `[project] name` changes, both pending publishers are re-registered under that name, and the install command in the docs becomes `uv tool install alr-cli`. The command users run stays `alr` either way, since `[project.scripts]` does not change.

*License and metadata.* The repository has no license file and `pyproject.toml` carries placeholder metadata. PyPI freezes a version's metadata at upload, so before the first tag that reaches the new workflow, rc tags included, the repository gets a `LICENSE` file with the MIT license (the owner's choice) and `pyproject.toml` gets `license`, `authors`, a `description` that matches the wiki's one-line summary, and `[project.urls]` for the repository, the wiki, and the changelog. The README stays the long description; its relative links do not resolve on PyPI, and that is accepted for the first release.

*The release workflow.* A new workflow, `.github/workflows/release.yaml`, separate from `alr-ci.yaml`, triggered only by a push of a tag of one of two shapes: a final tag `v[0-9]+.[0-9]+.[0-9]+` or a release-candidate tag `v[0-9]+.[0-9]+.[0-9]+rc[0-9]+`. The tag's shape picks the destination, permanently: an rc tag publishes to TestPyPI and creates a GitHub release marked as a prerelease; a final tag publishes to PyPI and creates a normal GitHub release. Both wait for approval. It has two jobs:

1. `build`: checks out the tag with full history and runs `./build/build.sh`, exactly as `alr-ci.yaml` does on develop. This is the only way the wheel is built: `build.sh` derives the version from `git describe --tags`, so the wheel carries the tag's version and the e2e tests have run against that wheel. The job uploads `dist/` as a workflow artifact and holds `contents: read` only.
2. `publish`: needs `build`, runs in the GitHub environment `pypi`, and holds `id-token: write` and `contents: write` only. It downloads the `dist/` artifact and does two things: uploads it with the PyPA publish action `pypa/gh-action-pypi-publish`, pinned to a version tag and digest, to TestPyPI (`repository-url: https://test.pypi.org/legacy/`) for an rc tag or to PyPI for a final tag, and creates a GitHub release for the tag with `gh release create`, attaching the wheel and the sdist and taking the body from the tag's `CHANGELOG.md` section. It never builds and never checks out source beyond what `gh` needs.

*Manual approval.* The `pypi` environment has the owner as a required reviewer. A tag push therefore builds, then waits. The upload happens only when the owner approves the run in GitHub; a run left unapproved publishes nothing and leaves the tag as it was. This is the owner's decision, in place of fully automatic publishing on tag.

*Rehearsal with rc tags.* The rehearsal is two rc tags, say `v0.2.1rc1` and `v0.2.1rc2`, both to TestPyPI. After the first, the owner installs from TestPyPI with `uv tool install --index https://test.pypi.org/simple/ --index-strategy unsafe-best-match alr` and checks that `alr --version` prints the tag's version; after the second, `uv tool upgrade alr` must move to it. The index-strategy flag is there because uv stops at the first index that has a package at all, and TestPyPI holds stale or missing copies of alr's dependencies (Textual, PyYAML); without it the rehearsal can fail on a bad Textual and look like a pipeline fault. The flag is for the rehearsal only and never appears in user-facing docs, since on PyPI the default strategy is the safe one. Then the final tag `v0.2.1` is the first version on PyPI. No workflow edit sits between rehearsal and production, no public version is burned on a rehearsal, and rc tags remain available for any later release that wants a dry run. The version in the wheel follows the tag, so `uv version` in the Docker build must accept the rc form; `0.2.1rc1` is a valid Python version and needs no change there. An rc tag gets a `CHANGELOG.md` note only if the owner wants one; the final tag's entry is the one that counts.

*Why the PyPA action and not `uv publish`.* The uv docs show `uv publish` behind `astral-sh/setup-uv`, which installs a tool on the runner. This repository's build rule is that CI calls scripts and tools directly, with every tool run from a pinned Docker image and nothing installed on the runner. The PyPA publish action is itself a Docker action, so pinning it by digest keeps that rule. `uv publish` could instead run inside the build image with the OIDC request variables forwarded, but that is more plumbing for the same upload.

*Version numbers are burned.* PyPI never accepts the same version twice, even after a delete. A bad 0.2.0 is fixed by 0.2.1. The two-job split and the build gate mean nothing reaches the upload step without a green build, and the manual approval gives the owner a last look.

*Docs.* These change together with the first final tag, not before, so they are never ahead of what PyPI has. The wiki's Install page leads with the two uv commands and drops the clone-and-build steps, which move to the Contributing page. The README gets an Install section with the same two commands (it has none today). The Contributing page's release section says what a tag does now: an rc tag rehearses on TestPyPI, a final tag publishes to PyPI, and both wait for the owner's approval. The wiki is a separate repository; the builder edits it in the local clone and the owner pushes it, as for every wiki change.

*Alternatives rejected.*

- A wheel on a GitHub release only: no update command. Kept as a secondary artifact, not the install path.
- A private index on GitHub Pages: both commands work with an extra `--index` flag, no PyPI account. Rejected as more parts (a static index generator, a Pages deploy) for a worse user experience than PyPI.
- An RPM, as the owner's voyager project ships: the `dnf install` feel without needing uv. Deferred: a Python tool's RPM wraps a built wheel anyway, so it would sit on top of this pipeline, and uv is acceptable for the first release.
- Automatic publish on tag with no approval: rejected by the owner.

*Out of scope.* Any installer that does not need uv (RPM, Homebrew). Automatic version bumps. Publishing from develop or from pull requests. PEP 740 attestations, which can be added to the publish job later without changing the rest.

*Set-up the owner does by hand, once.* A PyPI account with two-factor authentication; a pending publisher for `alr` with the four values above; the same on TestPyPI, which is a separate account; a `pypi` environment in the GitHub repository with the owner as required reviewer. None of this is in the repository.

*Testing.* The rehearsal on TestPyPI is the test: the uploaded wheel installs with `uv tool install`, `alr --version` prints the tag's version, and `uv tool upgrade alr` after the second rc tag moves to it. Nothing in CI lints workflow files today, and adding a workflow linter is out of scope; a mistake in `release.yaml` shows up on the first rc tag, which is what the rehearsal is for. `build.sh` is not changed.

**Consequences:**

*Positive:*

- Install and update are the two commands a non-Python developer would guess, with uv as the only prerequisite
- The published wheel is the one the e2e tests ran against, with the right version in it
- No secret anywhere: not in the repository, not in GitHub secrets, not in a settings file
- Nothing is published without the owner pressing approve
- The GitHub release keeps a plain download and a visible changelog per tag

*Negative:*

- A version number, once uploaded, can never be reused; a mistake costs a patch release
- The owner carries two more accounts (PyPI, TestPyPI) with two-factor auth, and the offboarding of a trusted publisher is a manual review on PyPI
- Users still need uv; the `dnf install` experience waits for an RPM
- The package name is not reserved until the first upload; `alr-cli` is the fallback if `alr` is gone by then
- Two release workflows in `.github/workflows/` instead of one, by design, so the publishing permission stays in the smallest job

### ADR-029: A task may carry its own `actions`, run before `shared.after_task`

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. It amends ADR-026 in these places: the task file gains one optional key per task; the per-task refusal that ADR-026 added now names the new key; "completed only after every `after_task` action exited 0" becomes every action in both lists; `ALR_TASK_ID` and `ALR_TASK_NAME` are set for a task's own actions too, not for `after_task` only; the progress line's step count covers both lists; the lifecycle diagram gains a step; and `tasks.py` parses and saves three lists, not two. It also ends the rule, from ADR-001's drop-in days, that an unknown task key is ignored: a task with an unknown key is now refused, as `shared` and an action already are.

**Context:**

ADR-026 put every action in two shared lists: `shared.after_task` runs after every task, `shared.after_run` once at the end. That fits a file whose tasks all want the same checks, and it keeps the commit action in one place. It does not fit a file whose tasks touch different things. Issue #22 (2026-10-30) gives the case: one task changes code, one changes docs, one changes a shell script, and the author wants unit tests after the first, a Markdown lint after the second, and ShellCheck plus BATS after the third. With ADR-026 as written, every task runs all three, or the author gives up the task-specific checks and keeps only the commit.

Three shapes were weighed:

1. **A per-task list that runs before the shared list.** A task may carry its own actions; they run first, then `shared.after_task` as today. Smallest change, and the shared commit still runs last. The one thing it cannot do is run something after the shared list.
2. **A per-task list that replaces the shared list when present.** Full control per task, but a task whose author forgets the commit action quietly skips it. That is the foot-gun ADR-026 removed; a task that skips its commit is exactly the "completed does not mean complete" case.
3. **Named shared actions and a per-task list of names.** No duplicated commands across tasks, one place to edit. A new concept and an indirection for a case that needs two or three short commands per task.

The owner chose the first. The issue's sketch is an idea, not a spec: here an entry's key is `action`, the key the shared lists already use, and the list is named `actions`.

**Decision:**

*The task file.* A task may have an optional `actions` key: a sequence of entries with the same shape as the shared lists, `action` (required) and `timeout` (optional); nothing else is allowed. The key is named `actions`, not `after_task`, so the file reads as "this task's actions" and "after every task", and so the error for a per-task `after_task` key stays an error. An absent `actions` and `actions: []` both mean none; there is no undecided state, since the view already asks about `shared.after_task` and a task list needs no prompt.

```yaml
shared:
  prompt: ...
  after_task:
    - action: git add -A -- :/
    - action: git reset -q -- "$ALR_TASK_FILE" "$ALR_LOG_DIR"
    - action: git diff --cached --quiet || git commit -s -m "$ALR_TASK_NAME"
  after_run:
    - action: git push --dry-run
tasks:
  - id: 1
    name: Update the source
    prompt: ...
    actions:
      - action: uv run ruff format --check
      - action: uv run pytest -n auto tests/unit
        timeout: 15m
  - id: 2
    name: Update the README
    prompt: ...
    actions:
      - action: markdownlint README.md
  - id: 3
    name: Update build.sh
    prompt: ...
    actions:
      - action: shellcheck build/build.sh
      - action: bats tests/build
```

*The lifecycle.* After a task's session reports success, alr runs one list: the task's own `actions` in order, then `shared.after_task` in order. A task that is already `completed` is skipped whole, its own actions included, as today. A stop during any action saves nothing, so the rerun repeats the task's session and both lists; that is ADR-026's rule, and a task's own list adds no new save point. The same command in both lists runs twice, on purpose: alr does not compare actions. The first action that fails or times out saves the task `failed` with that action's text as the reason, and no later action runs, from either list. A task is `completed` only when every action in both lists exited 0. `after_run` is unchanged. The order is fixed on purpose: the task's checks come first because they are the ones that can say the task's own work is wrong, and the shared commit comes last because alr does not undo what earlier actions did (ADR-026).

```mermaid
flowchart TD
    A[session for task] --> B[the task's own actions, in order]
    B -->|any fails| X["task failed, run stops, exit 1"]
    B -->|all pass| C[shared.after_task actions, in order]
    C -->|any fails| X
    C -->|all pass| D["task saved completed"]
    D --> E{another task?}
    E -->|yes| A
    E -->|no| F[after_run actions, in order]
```

*Everything else is the same action.* A per-task action runs through `sh -c` in alr's working directory with the same environment variables as an `after_task` action: `ALR_TASK_ID`, `ALR_TASK_NAME`, `ALR_TASK_FILE`, and `ALR_LOG_DIR`. The same timeout rule applies: `--action-timeout`, else the action's own `timeout`, else 10 minutes. The run log reports it as an `action_finished` event under its task, as it does today; the log format does not change. Plain mode and the view show its output where they show an `after_task` action's output.

*Errors name the task.* A bad per-task action is refused like a bad shared one, with the task's position in the message: `tasks[<i>] (id <id>): actions[<j>]: <field>: <problem>`, `tasks[<i>] (id <id>): actions: must be a sequence`, and the unknown-key and `cmd` messages that `shared.after_task[<j>]` already gets. One checker serves all three lists, so the `cmd` migration hint appears on a per-task entry too, even though no per-task list ever had `cmd`; that is accepted over a second checker. A per-task `after_task` or `after_run` key is still refused, with a message that no longer denies per-task actions exist: `<where>: <key>: not a task key; a task's own actions go under actions, and <key> goes under shared`.

*Unknown task keys are refused.* Until now a task key alr did not know was ignored on read and dropped on the next save (a leftover from ADR-001, when gralph files carried keys alr had no use for). With a per-task list that is a trap: `action:` typed for `actions:` would run the task with none of its checks and then erase the evidence. A task may have only `id`, `name`, `prompt`, `state`, `error`, and `actions`; any other key is refused as `tasks[<i>] (id <id>): <key>: unknown key; a task has only id, name, prompt, state, error, and actions`. The `gates`, `after_task`, and `after_run` keys keep their own messages, checked first. This is the rule `shared` and an action entry already follow.

*The save keeps the list.* `save_tasks` writes a task's `actions` back when it has any, after `prompt` and before `state`, so a run that saves a task's state does not erase its actions. A task with no actions gets no `actions` key, so `actions: []` is not kept as written; this differs from the shared lists, which keep an empty key, because a task's list has no undecided state to record.

*The dry run.* `--dry-run` prints a line per action with its effective limit and where the limit came from, as it does for the shared lists. Per-task actions print first, in task order and list order, labelled by the task: `task <id> actions: <first line>: <limit> (<source>)`. The `after_task:` and `after_run:` lines follow, unchanged. Every task's actions are listed, completed tasks included, as the shared lines are listed whether or not a task will run; the dry run reports the file, not the run. `--action-timeout` overrides the per-task lines as it does the shared ones.

*The view.* The Actions dialog keeps editing the two shared lists only; a task's own actions are written in the file, not in the view. The progress line's step count becomes the number of actions the running task has: its own plus the shared ones, so "action 2 of 5" counts both lists. The count comes from the `TaskStarted` event, whose task copy carries the list, plus the shared count given at start. The copy the front end gets is shallow, so the list object is shared with the engine; that is harmless because nothing changes a task's actions after the file is parsed. The pane that shows action results needs no change, since it already groups by task.

*The skill and the template.* The bundled skill explains per-task `actions` beside the shared lists: use them for checks that only one task needs, keep the shared commit in `shared.after_task` so every task is committed the same way, and never put a commit in a task's own list. The template gains a commented, optional `actions` entry under the task.

*Alternatives rejected.* Options 2 and 3 above. Also rejected: letting a task put its actions after the shared list (a per-task `after_shared` or an ordering flag), because the only action that wants to run last is the commit, and it is already last.

*Out of scope.* Editing a task's own actions in the view. Per-task `after_run`, which has no meaning. Any way to skip the shared list for one task.

*Testing.* Unit tests per rule: a task's `actions` parse with the same key checks as the shared lists and errors name the task; absent and `[]` both read as none; an unknown task key is refused with the message above, and the three old keys keep theirs; the save writes the list back and omits an empty one; a per-task action's own `timeout` and the `--action-timeout` flag apply, and a timed-out per-task action fails the task and skips the shared list; the engine runs the task's actions before the shared ones and stops at the first failure in either list; the environment variables are set; the progress step count includes both lists; the dry run lines appear in the stated order. E2e tests (black-box, against the wheel): a file where only one of two tasks has actions runs them for that task alone, before the shared action, as the run log shows; a failing per-task action fails its task and skips the shared actions; a bad per-task action is refused with the task named; the dry run prints the per-task lines, under the flag too. Each new test is proven by breaking the code it covers, the e2e tests included.

**Consequences:**

*Positive:*

- A task runs only the checks it needs, so a docs task does not wait for the unit tests
- The shared commit still runs for every task, last, so `completed` still means committed where the file says so
- One shape for every action, one runner, one set of variables and timeout rules; nothing new to learn beyond one key
- A per-task list is plain data in the file, visible in a diff and in the dry run

*Negative:*

- A task cannot run anything after the shared list; the fixed order is the price of a shared commit that cannot be skipped
- The same check repeated in several tasks is written several times; a named-action form would remove that, if the need shows up
- A file written for v0.2.0 that happened to carry an `actions` key per task had it ignored and dropped on save; from this version it is read and run
- The view's progress count depends on the running task now, not on the file alone
- A file that carried a stray task key, such as a leftover `agent:` from a hand-written file, is refused from this version; the key must go
- The run log's `action_finished` event does not say which list an action came from, so the same command in both lists cannot be told apart by an outer agent
- A stop between a task's own actions and the shared list reruns the whole task, session included; a mutating per-task action, such as a formatter, runs again
- A file that uses only per-task actions still gets the view's undecided prompt unless it writes `shared.after_task: []`

### ADR-030: A task may opt in to a task review and a task remediation

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It depends on ADR-031 (the config directory that holds its prompts and default cap). It amends ADR-003 (one fresh session per task, no retry): a task that opts in gets more than one session. It builds on ADR-026 and ADR-029 (actions) and ADR-019 (the run log).

*Amended 2026-12-07 in a design talk that went through the lifecycle again.* The lifecycle below was confirmed as drawn (actions first, rounds up to the cap, a final review, then issues), and the owner added one rule: the task remediation gets only the findings that need a change (see *What the task remediation is given*). Everything else stands.

*Amended 2026-12-07 after an adversarial review of the built work.* The task is saved `completed` before any issue is filed, so a stop while issues are being filed keeps it `completed`, a rerun skips it, and the run ends with a cancelled error that says the stop came while filing issues; the issues missed that way are filed by hand from the findings file. A task whose `after_task` fails files no issues. `shared.max_task_review_rounds` wins over the config file's cap. A prompt file that is byte-identical to the placeholder shipped in v0.6.0 and v0.6.1 is replaced with the current shipped copy on the next real run, which says so; the dry run accepts it, and a file you edited is never replaced. A prompt with no `{findings_file}` marker is refused, with a message naming the file; this holds when a task in the file opts in, and otherwise the prompts are not read.

**Context:**

Today a task is `completed` when its session reports success and its actions pass. Nothing checks that the code follows the project's rules (`code-shape.md`, `obvious-code.md`, and the language rules). The owner wants a task not called complete until a review has looked at it, with the review done by a fresh session that assumes the work is wrong.

Words used below (the owner's, settled in the design talk):

| Term                       | Meaning                                                                                        |
| -------------------------- | ---------------------------------------------------------------------------------------------- |
| **task**                   | One entry in `tasks.yaml`, as today                                                            |
| **task session**           | The Claude session that does the work; "session" in older ADRs means this                      |
| **task review**            | A fresh Claude session that inspects the result against the rules and writes the findings file |
| **finding**                | One rule violation: file, line, rule, why it matters                                           |
| **findings file**          | The YAML file the task review writes and alr reads                                             |
| **task remediation**       | A Claude session that fixes the findings from a task review                                    |
| **task review round**      | One task review followed by one task remediation                                               |
| **max task review rounds** | The cap on how many task review rounds a task gets                                             |
| **actions**                | alr's existing term (ADR-026, ADR-029); the build and tests are actions                        |
| **unresolved finding**     | A finding still open after the last task review                                                |

**Decision:**

*Opt-in.* A task opts in with its own key; a task that does not behaves exactly as before. The cap is set once, in the shared section, or as a default in the config file (ADR-031). **My call:** the key names are `task_review: true` on a task and `shared.max_task_review_rounds`, an integer of at least 1. The default is 1, set in `config.yaml` (ADR-031), so a max of 1 means up to two task reviews and one remediation.

*The lifecycle of an opted-in task.*

```mermaid
sequenceDiagram
    participant A as alr
    participant C as Claude
    participant G as gh
    A->>C: task session
    C-->>A: session end
    A->>A: run the task's own actions (fail: task failed now)
    loop up to max task review rounds
        A->>C: task review (writes the findings file)
        C-->>A: session end
        alt findings file is empty
            A->>A: task complete, stop looping
        else findings
            A->>C: task remediation
            C-->>A: session end
            A->>A: run the task's own actions (fail: task failed now)
        end
    end
    A->>C: final task review, only if the rounds ran out
    C-->>A: session end
    A->>A: run shared.after_task once (fail: task failed now)
    A->>A: task completed
    A->>G: gh auth status, then gh issue create per unresolved finding
```

1. The task session runs, then the task's own `actions` run. If they fail, the task fails there, with no task review, as ADR-029 already has it.
2. A task review runs in a fresh session and writes the findings file. If it lists no findings, the task is complete and alr moves to the next task.
3. If it lists findings, a task remediation runs in a fresh session, then the task's own `actions` run again. If they fail, the task fails there; no more rounds.
4. Steps 2 and 3 repeat up to the max. **My call:** if the rounds run out, one final task review runs with no remediation after it, so the unresolved findings are the ones in the code as it stands. A max of 2 therefore means up to two remediations and three task reviews.
5. Once the last task review is done (clean, or the final one), `shared.after_task` runs once. If it passes, the task is `completed`; findings left open do not stop completion.

*Prompts.* The task review and the task remediation each have a markdown prompt file. alr ships them in the package and copies them into the config directory on first run (ADR-031); alr reads the copies from there, so the owner can edit them. Neither is set in `tasks.yaml`. The rules (`code-shape` and `obvious-code`, which are language-agnostic) are written into the prompt text itself, so a review needs no skill and no rules files. Language-specific rules are not included; whoever needs them edits the prompt. The task review prompt tells the reviewer to assume the work is wrong, to reproduce each finding before reporting it, to check the rules in the prompt, and to change no code. **My call:** the prompts carry the findings file's path, and the sessions get the same sandbox flags as the task session.

*What the task remediation is given.* Only the findings from the latest task review: the contents of that round's findings file, and nothing else from the review. It gets no praise, no summary of what the task session did, and no account of what the reviewer checked and found fine, because every word of that is something to misread as a reason to change nothing, or to change more than asked. **My call:** the findings file is the whole hand-off, which is why it holds only `file`, `line`, `rule`, and `why`; the task remediation prompt carries the findings file's path and tells the session to fix those findings and nothing else.

*The findings file.* YAML, one file per task per round, in the run's log folder. It is a list of findings, each with `file`, `line`, `rule`, and `why`. A clean review writes an empty list. **My call:** a missing or unparseable file means the review did not finish, so the task fails there, with the reason in the log.

*Filing issues.* When a task completes with unresolved findings, alr runs `gh auth status`. If it does not come back OK, alr logs a note and files nothing. If it does, alr runs `gh issue create` once per unresolved finding and logs each issue's URL in the task's log. **My call:** the title is built from the rule and the file, and a failed `gh issue create` is logged and skipped, like the auth case. The body format is left for later. A failed task files no issues.

*What alr does not do.* It does not check for `gh` at startup; `gh` is a documented prerequisite. It does not skip issues that already exist, because a `completed` task is never rerun. It does not file issues for a task that was already `completed`, so an issue missed for any reason (no auth, a kill during filing) is filed by hand from the findings file.

*A stop.* A stop during a task review, a task remediation, or the actions leaves the task not `completed`, so a rerun starts the task over from its task session, as ADR-029 already says for the actions.

*Out of scope.* The issue body format. Any command that files issues from existing findings files. An `issues_filed` field in `tasks.yaml`. A startup check for `gh`. Reviews for tasks that do not opt in. Editing the opt-in or the cap in the view.

*More calls of mine, from the builder check.* A task review and a task remediation each end with the same JSON result line a task session does; `failed` or no result line fails the task, and a valid findings file does not rescue a review that reported `failed`. A non-zero exit or crash is a failure, as for a task session. The fixed issue body holds the four fields (file, line, rule, why) and nothing more, because `gh issue create` needs some body; the issue goes to the repo `gh` picks from alr's working directory. The log gets new events for each task review, task remediation, and issue, tagged with the kind and the round, and the issue URLs and a note for a skipped filing go in the task's log. The task review prompt tells the reviewer to apply the rules its own session loaded (the project's `CLAUDE.md` and any rules files), to read the task's prompt for intent, and to use `git` itself to see what changed; alr still never looks at git. Whether a sandboxed session can write the findings file is for the builder to prove early, with a spike.

*Decided by the owner.* Two questions came out of the builder check:

1. *Which actions run when.* A task's own `actions` (ADR-029) run before the first task review and after each task remediation. `shared.after_task` runs once, after the last task review, so the commit holds the reviewed code. If `shared.after_task` fails, the task fails, as ADR-029 already says.
2. *Where the findings file goes when logging is off.* A task that opts in forces the run folder's `logs` folder on, so the findings file always has a home. Plain mode already always logs (ADR-019).

**Consequences:**

*Positive:*

- A task is not called complete until a fresh, adversarial session has looked at it
- The review is deterministic where it can be: fixed prompts, a fixed findings file, a fixed cap
- Findings that survive the rounds are not lost; each becomes an issue in the project's tracker
- A task that does not opt in is untouched

*Negative:*

- An opted-in task costs up to `2 × max + 2` sessions, so a run can be several times slower and more expensive
- ADR-003's "one session per task, no retry" no longer holds for opted-in tasks, and the requirements' non-goal of retries needs a clarifying note
- Issues missed because `gh` was not ready, or because alr was killed while filing, are never filed by alr
- `gh` becomes a prerequisite for anyone using the feature, and needs a mention in the docs and the wiki
- A task can complete with findings still open, so "completed" means the build passed, not that the review was clean
- Nothing yet stops a task review from editing code; only its prompt asks it not to

### ADR-031: A user config directory with a config file and prompt files

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. Tracked in issue #36.

*Amended by [ADR-032](#adr-032-sandboxes-are-files-in-the-config-folder-picked-by-name):* the config folder gains `sandboxes/`, missing shipped files are added on later real runs, and the sandbox default names a sandbox file or `yolo` (`custom` and `sandbox_file` are gone, and the default applies with or without `--dir`).

**Context:**

alr has no user-level configuration: everything comes from flags, the run folder's `tasks.yaml`, and the run folder's `sandbox.json`. ADR-030's prompts ship as markdown files, and people with a different process are expected to edit them. Once alr is installed from PyPI (ADR-028) those files sit inside the installed package, which is a poor place to edit. The owner proposed a config directory.

A package install cannot create it. A wheel only unpacks files and has no post-install step; the only code that runs during an install is a build backend building from source. So alr creates the directory itself, the first time it runs.

**Decision:**

*Where.* `~/.local/alr`, with `config.yaml` at the top and prompt files in `prompts/`. (The owner's choice. `~/.config/alr` is the more usual spot for settings; not taken.)

*The first version.* Two things only: the sandbox preset and the task review prompt with its cap. The task remediation prompt sits beside the task review prompt, because the two ship and change together (**my call**; it has no cap of its own). The `sandbox` section is optional: without it no sandbox mode is chosen for the user, and a run behaves as it did before the config folder existed. The `config.yaml` that alr ships leaves it out (**my call**: a shipped `tight` would change every user's behavior), so a user adds it to opt in. The `prompts` section is required.

```yaml
version: 1.0.0
defaults:
  sandbox:                  # optional; the shipped file leaves it out
    permissiveness:
      default: tight        # tight | large | yolo | custom
      sandbox_file: PATH    # only when custom
  prompts:
    task_review:
      prompt: ./prompts/task_review.md
      max_task_review_rounds: 1
    task_remediation:
      prompt: ./prompts/task_remediation.md
```

Paths in the file are relative to the config directory. The preset names are alr's own (ADR-027): `tight` and `large`, with `yolo` for the bypass flag (ADR-021).

*First run.* alr checks for the config folder at startup, before any other step of a real run, so no later refusal can hide the question. If `~/.local/alr` does not exist and a person is at a terminal (stdin and stdout are both terminals), alr lists every folder and file it would create and asks `Create them? [y/N]`. Only `y` or `yes` creates anything. After a yes alr creates the folder (and `~/.local` too, if that is missing), writes `config.yaml` and the default prompt files from the package, says where the configuration is, and **exits 0 without starting the run**: the user runs alr again. After a no, an empty answer, or the end of input, alr prints `Nothing was created.` and refuses with the reason `config-setup-missing` (exit 3). With no terminal nobody can answer, so alr refuses with `config-setup-missing` at once and asks nothing. A refusal is always the first thing on stderr: the question, the list, and the notices go to stdout, and nothing is printed ahead of a refusal. `--dry-run` never writes (requirement 9), so it cannot offer the setup and refuses the same way, with `config-setup-missing`, when the folder is missing. After the setup, alr reads the copies in the config folder and never overwrites them.

*Created all at once.* alr builds the folder in a hidden staging folder beside it and renames it into place, so a folder that exists always holds a `config.yaml` and the prompt files it names. The staging folder is made with mode 0700 and the rename keeps it, so the config folder is private to the user. A killed run leaves nothing half-made, and two alr processes that start together both succeed: the loser discards its copy, exits 0, and tells the user to run alr again, which finds the winner's folder. A path that is a file or a symlink is refused as `invalid-config`, and a home alr cannot find or write to is refused as `config-unwritable`; alr never deletes or replaces what it did not make. A folder that exists without its `config.yaml` is refused as `invalid-config`, naming the file; nothing is repaired on its own.

*Precedence.* As for any configuration, the more specific place wins: a command-line flag, then the run folder's `tasks.yaml`, then `config.yaml`, then the default shipped with alr. **My call:** for the sandbox, the config default applies only when no flag and no run folder `sandbox.json` choose one, so it sits below what ADR-009 and ADR-027 already do. **My call:** it also applies only when the run folder is known, that is when `--dir` was passed. Without `--dir` the folder the user picks in the full-screen view may hold its own `sandbox.json`, which must win, so nothing is filled in; the permissions dialog asks, with Tight pre-selected. With no `sandbox` section in the config, nothing is filled in either way.

*Strict reading.* As with `tasks.yaml` (ADR-029), a key alr does not know is refused. **My call:** the `version` field is the config format's version, and alr refuses a newer one than it understands. A bad file is refused at startup, before any task runs, as `invalid-config`, naming the file: bad YAML, a file that is not a mapping, an unknown key, a bad value, or a `prompt` or `sandbox_file` path alr cannot open. That way a typo does not wait for a review to read it hours later.

*Prompts hold their rules.* The rules a prompt enforces are written into the prompt file. There is no separate `rules` list in the config, because a list of rule files the prompts refer to is an abstraction nothing needs yet (the owner's call).

*Out of scope for the first version.* Anything else in `defaults`. Later, once this is in, `defaults` could also carry the shared prompt, default per-task `actions`, and default `after_task` and `after_run` actions; the precedence above would apply to them unchanged. Also out: a command that recreates or resets the config directory, and any migration when a new alr ships newer default prompts (the copies are never overwritten, so the owner updates them by hand).

**Consequences:**

*Positive:*

- Prompts and the default cap are editable in one place, with no fork and no edit inside the installed package
- The same precedence rule covers every setting that moves here later
- Nothing is written to the home folder without a typed yes
- A new user answers one question, once, and runs alr again

*Negative:*

- A first run on a machine nobody has set up does not run: it asks and exits 0, or refuses with `config-setup-missing`. An outside script, such as an agent that calls `alr --plain`, and a `--dry-run` get that refusal and not defaults, so someone must run alr in a terminal once per machine and user
- A run writes outside the project, into the home folder, once the user agrees
- Because the copies are never overwritten, a new alr's improved default prompts do not reach someone who already has a config directory
- A second place to look when a run behaves unexpectedly
- The config directory is Linux-first; alr is Unix only (ADR-007), so no Windows path is needed

### ADR-032: Sandboxes are files in the config folder, picked by name

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. *Amended by [ADR-038](#adr-038-alr-forces-autoallowbashifsandboxed-on-for-a-sandboxed-run):* alr forces a fourth key, `autoAllowBashIfSandboxed`, so "the three forced keys" below are four. *Amended by [ADR-037](#adr-037-alr-owns-the-shipped-sandbox-files-and-keeps-them-in-sync):* the two shipped files are now overwritten when they differ, so "never overwritten" below holds only for files under other names. It supersedes ADR-009 (a run folder's `sandbox.json` no longer answers the permission choice) and ADR-027 (presets built in code, the three switches, and alr writing `<folder>/sandbox.json`), and amends ADR-031 (the config folder gains `sandboxes/`, missing files are added on later runs, and the sandbox default names a file).

**Context:**

ADR-027's Tight and Large live in code (`engine/presets.py`), with three switches that adjust them. Issue #47 showed the cost: Large's Docker switch had to learn the owner's build script name, `./build/build.sh`, before Docker worked in an unattended session, because an excluded command still goes through Claude Code's permission check. Another user's build is `make ci` or `scripts/build`, and their package hosts and secret folders differ too. Anything baked into code can only be changed by changing alr.

The owner wants the sandboxes out of code, so each user can shape them to their own projects, and wants to add their own (a `my_sandbox.json`) and pick it like a preset. The config folder (ADR-031) already holds editable defaults that alr copies once and never overwrites; sandboxes fit there.

Once the presets are files, two other pieces stop earning their keep. The switches cannot know what "Docker on" means in someone's edited file. And alr writing the chosen preset into `<folder>/sandbox.json`, so a rerun of the folder reuses it, protects a case the owner says does not happen: a finished run folder is kept only as a record and is not run again.

**Decision:**

*Vocabulary.* A **sandbox** is a Claude Code settings file in `~/.local/alr/sandboxes/`. Its **name** is the file name without `.json`. `tight` and `large` are the two that ship with alr; they are ordinary sandboxes, with no special handling once copied.

*The shipped files.* alr's package carries `defaults/sandboxes/tight.json` and `defaults/sandboxes/large.json`. Their contents are exactly what ADR-027's code writes today for Tight and Large with no switch moved, #47's Docker rules included, so a user who never edits them sees no change. The files keep the three forced keys (`enabled`, `allowUnsandboxedCommands`, `failIfUnavailable`) so a file alone describes its box.

*Adding missing files.* The first-run setup (ADR-031) creates `sandboxes/` with the shipped files, inside the same all-at-once staging folder. On every later real run, right after the config folder check, alr creates `sandboxes/` if it is missing and copies in each shipped file that is not there. It never overwrites, renames, or deletes a file in `sandboxes/`. **My call:** this happens without the `[y/N]` question, since the user already agreed to the config folder and this only adds alr's own defaults beside their edits; each file added is named on stdout as `Added <path>`. Each copy is written atomically (a dot-named temporary file in `sandboxes/`, then a hard link that cannot replace an existing file) so a killed run leaves no partial file, and a copy that loses a race to another alr process is not an error. A `sandboxes` path that is not a directory is refused as `invalid-config`; a copy alr cannot write is refused as `config-unwritable`. `--dry-run` never writes (requirement 9), so it adds nothing. **My call:** so that a dry run still answers as a real run would, a shipped name whose file is missing is read from the package copy, the same bytes the real run would add first; the dry run's line reads `sandbox settings: <path> (<name>; added on a real run)`, naming the path the real run would read. A user who deletes `tight.json` gets it back on the next run; to stop using a sandbox they stop picking it.

*What counts as a choice.* Every regular file matching `sandboxes/*.json`, not in subfolders, not dotfiles. **My call:** a file whose name is not made of letters, digits, `-`, and `_`, or is `yolo` or `custom`, is not listed, so every name can be typed as a flag value, `yolo` keeps meaning the bypass, and `custom`, the old config mode that `config.yaml` still refuses, cannot be picked by flag while it is refused as a default. Names are case-sensitive and sorted with Python's default string order.

*Reading a sandbox.* alr reads the chosen file directly, each run, and passes it through `sandbox_args` as today, so the three forced keys still win over whatever the file says. Nothing is copied into the run folder, so an edit to `large.json` reaches the next run of every folder. A file that cannot be read, is not a JSON object, or has a non-object `sandbox` key is refused as `invalid-sandbox-settings`, exit 3, naming the flag and the file: `error: refused: invalid-sandbox-settings: --sandbox <name>: <path>: <problem>` for a sandbox picked by name, and `error: refused: invalid-sandbox-settings: --sandbox-settings <path>: <problem>` for a `--sandbox-settings` file. The problem is `is not accessible: <reason>`, `must be a JSON object`, or `sandbox: must be a JSON object`.

*Command line.* `--sandbox <name>` picks a sandbox by name. A name with no file, or a name that is not listed, is a usage error, exit 2, whose message lists the names that exist. **My call on order:** the flag conflicts keep their messages and exit 2, and `--sandbox` beside `--sandbox-settings` or `--yolo` is refused when the permissions are resolved, before the name is looked up. The name itself can only be checked once the folder exists, so it is checked after the config folder check, after missing files are added, and after the config read: on a machine that is not set up, `--sandbox typo` gets the setup question or `config-setup-missing`, and a broken `config.yaml` is `invalid-config` before the name is looked at. The conflicts are unchanged: `--sandbox`, `--sandbox-settings`, and `--yolo` are each one answer and any two exit 2. `--sandbox-settings <path>` stays for a file kept anywhere else and is read as it is. `--dry-run --sandbox large` prints `sandbox settings: <path to large.json> (large)` and writes nothing.

*Config.* `defaults.sandbox.permissiveness.default` takes a sandbox name or `yolo`. The `custom` value and the `sandbox_file` key go: a custom file now lives in `sandboxes/` and is picked by name. A config that still has them is refused as `invalid-config`, naming the key, with a message saying to move the file into `sandboxes/` and use its name. **My call:** a default naming a sandbox that does not exist is refused as `invalid-config` at startup, like any bad value, rather than waiting for the run to need it. Because no run folder file can answer the question any more, the default applies whenever no flag chose, with or without `--dir` (ADR-031 limited it to `--dir` only so a folder's file could win).

*Precedence.* A flag (`--sandbox`, `--sandbox-settings`, or `--yolo`), then the config default, then the dialog in the view. In plain mode with no flag and no default, a real run exits 2 as today, and the message reads `pass --sandbox <name>, --sandbox-settings <path>, or --yolo to run without a sandbox; the sandboxes are: <names>`.

*The run folder's `sandbox.json`.* alr no longer reads or writes it. **My call:** a folder named with `--dir` that still holds one gets a notice line on stdout at startup, after the missing sandbox files are added and before the config is read (`<folder>/sandbox.json is no longer read; pick a sandbox with --sandbox <name>`), so a user upgrading is not surprised; the file is left alone. A folder picked in the view gets no notice. The `sandbox.json` viewer in the view goes; the menu's sandbox viewer shows the chosen sandbox file, read-only.

*The view.* The permissions dialog has one list of radios: every sandbox by name, then **Skip permissions (no sandbox)**, and, only when `--sandbox-settings` was given, **Use the settings file `<path>`** first. The three switches go. Pre-selection follows what answered the question: the `--sandbox-settings` file, skip, or the sandbox the flag or config default named, then `tight` when it exists, else the first name. Beside the list, a read-only preview shows the selected file exactly as it is on disk, under its path. A file that fails the reading rules above is still listed, with its problem in parentheses after its name (`not valid JSON` when the text is not a JSON object, `sandbox is not an object` when its `sandbox` key is not an object, or `cannot be read`), so the dialog marks every file the run would refuse, and its preview shows the reason; **my call:** OK is disabled while it is selected, so the refusal is seen in the dialog instead of ending the app. The list is read when the dialog opens, so a file added while alr is running shows up the next time the dialog opens. The strip reads `Permissions: sandbox (<name>)`, `sandbox (<path>)` for `--sandbox-settings`, or `skip`. Nothing is written on Start.

*What goes.* `Switches`, `render`, `switches_for`, and the preset write and restore (`write_preset`, `restore_previous`, `restore_after_refusal`) in `engine/presets.py`; the refusal reason `sandbox-file-unwritable`; `folder_sandbox` and the `--dir` lookup of `sandbox.json`; the config's `custom` mode and `sandbox_file`. The `Preset` enum goes too: a name is a string checked against the folder.

*Run log.* `"permissions":"sandbox"` or `"skip"` as today, and no new field. **My call:** `run_started`'s existing `sandbox_settings` field holds the path of the file read: for a sandbox picked by name, its absolute path in `sandboxes/` (the folder no longer holds a copy); for `--sandbox-settings`, the path as given, as today. The field's name and type do not change, so a reader of the log keeps working.

*Breaking changes.* The CHANGELOG lists them: `custom` and `sandbox_file` are refused, a run folder's `sandbox.json` is ignored, `--sandbox` takes any name, and the switches are gone.

*Out of scope.* Editing a sandbox in the view, a command that resets `sandboxes/` to the shipped files, updating a user's copy when a new alr ships changed defaults (the copies are never overwritten, as with the prompts), subfolders in `sandboxes/`, and any change to `sandbox_args` or the forced keys.

*Testing.* Unit tests per rule: the shipped files equal ADR-027's Tight and Large bytes after #47; missing files are added and existing ones untouched; a non-directory `sandboxes` path and an unwritable folder are refused; the dry run adds nothing; listing skips subfolders, dotfiles, bad names, and `yolo`; an unknown `--sandbox` name exits 2 listing names; a bad file is `invalid-sandbox-settings`; the forced keys win over a file that weakens them; `custom` and `sandbox_file` are refused; a default naming a missing sandbox is refused; the default applies without `--dir`; the run folder notice; the dialog lists files, marks broken ones, disables OK on them, pre-selects as stated, and writes nothing; the strip text; the run log's `sandbox_settings` path for a named sandbox; a dry run with a shipped file missing reads the package copy and writes nothing. The e2e tests (black-box, against the wheel) cover a first run creating `sandboxes/`, a later run adding a deleted `tight.json` back without touching an edited `large.json`, `--sandbox my_sandbox` passing that file's settings (plus the forced keys) to the fake claude, an unknown name, and a run folder `sandbox.json` being ignored.

**Consequences:**

*Positive:*

- Each user shapes Tight and Large, and adds their own, without changing alr
- Project specifics such as a build script name leave the code
- One place holds every sandbox, and an edit there reaches every later run
- alr writes nothing into the run folder for permissions, so the atomic write, the restore after a refusal, and one refusal reason go
- The config default works with or without `--dir`

*Negative:*

- Breaking: `custom`, `sandbox_file`, a run folder's `sandbox.json`, and the switches all stop working, and old configs are refused until edited
- A run folder no longer records which sandbox ran beyond the run log's `sandbox_settings` path; an edited file cannot be recovered from the folder
- Because copies are never overwritten, a fix to the shipped Tight or Large (like #47) does not reach users who already have the files
- Deleting a shipped file does not remove it; it comes back on the next run
- One more folder in `~/.local/alr` to look in when a run behaves unexpectedly

### ADR-033: Bundle a task-review skill, and install every bundled skill

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. Its installer paragraph is superseded by ADR-035. It amends ADR-016 (`--install-skill` installs every bundled skill, not one). It is part of issue #52; the `--review` flag that would run the skill from alr is a separate issue (#56) and is not decided here.

**Context:**

A task file is written by the `alr-task-file` skill and then run with no check in between. Two loops on 2026-11-04 failed or went wrong for reasons a look before the run could have caught: a build command written with a redirect and an `echo`, which kept it inside the sandbox where Docker is out of reach, and a task whose prompt ended on its verification section, so the session finished its work and dropped the result line (#51). The writing skill's own closing step was tightened first (a Finish block ends every task prompt, PR #55). A reviewer is the second piece.

Whether a task depends on a later one, is too big for one session, uses a command the sandbox blocks, or would pass without doing the work takes judgement, so it cannot live in `--dry-run`, which stays free, offline, and the same every time. And `--install-skill` was written for one skill: it hardcoded the name `alr-task-file`, so a second bundled skill would never reach the user's skills folder.

**Decision:**

*The skill.* alr bundles a second skill, `alr-task-review`. A fresh reviewer, one that had no part in writing the file, reads a `tasks.yaml`, the project, and the sandbox file the run will use, and changes nothing. For every task it checks six points: **order** (uses something only a later task creates, or calls a missing file "existing"), **size** (more than about five files, or two independent deliverables), **sandbox** (an inline `VAR=value`, a redirect, pipe, `;`, `&&`, or `echo` around an excluded command, Docker when nothing excludes it, a host outside `allowedDomains`, a write outside the project), **false-pass** (every check for the task still passes with the work tree unchanged; a check that already fails on unchanged code is enough), **criteria** (the prompt ends in a Finish block, has observable Completion criteria, and keeps report asks to one line each), and **rules** (a task told to edit or commit `tasks.yaml`, a named path or command that does not exist, or required checks that fail only because of the task's place in the order). It judges every task as if it were pending, because `state` and `error` belong to alr.

*The report.* One line per finding, `task=<id> | <order|size|sandbox|false-pass|criteria|rules> | <problem> | <evidence>`, with `task=all` for the whole file, and `NO FINDINGS` when there are none. A task with nothing wrong gets no line.

*The writing skill calls it.* Step 9 of `alr-task-file` runs the review in a fresh agent when one can be started, using the run's sandbox file, puts the findings in the final report, and changes nothing because of them until the user says so. If the review skill is not installed, the writer tells the user to run `alr --install-skill` and goes on.

*The installer.* `--install-skill` copies every folder under the package's `skills/` folder to `~/.claude/skills/<name>/`, in sorted name order, skipping anything that is not a folder or whose name starts with `.` or `_`. It prints one path per line. Each skill goes through the rules ADR-016 set: refuse a symlink or a plain file at the target, copy beside the target first, replace the old copy. The first failure stops the rest and exits 1; skills installed before it stay installed, and no path is printed for them.

*Out of scope.* A model call inside alr: `--dry-run` is unchanged and makes none. The `--review` flag (#56) and the mechanical subset of these checks in `--dry-run` (#52, piece 3) are decided separately.

*Testing.* The skill was tested against 15 task files (12 with known defects, 3 clean) across two small projects, with 36 reviewer runs per arm. A reviewer with the skill found 46 of 49 seeded defects against 42 for a bare prompt, and raised 6 findings on the clean files against 37. It caught an inline `VAR=value` in two of three runs that the bare prompt missed in all three. It missed 3 of 49 seeded defects, among them a forward dependency the bare prompt caught every time. On the task file from the #51 failure it flagged the missing Completion criteria and the do-nothing risk. The writing skill's new step was tested with three writers, each of which ran the review and reported its findings without acting on them. Unit tests cover the installer: both skills installed, the order of the returned paths, and a symlink at the second skill's target after the first was installed.

**Consequences:**

*Positive:*

- A task file gets a skeptical read before it runs, and the most common failures (a dropped result line, a blocked command, a do-nothing pass) have a named check
- The reviewer reports far fewer false alarms than a bare prompt, so its findings are worth reading
- `--install-skill` needs no change to add the next bundled skill
- `--dry-run` stays free and the same every time

*Negative:*

- The review is a model and can differ between runs; in the tests it missed 3 of 49 seeded defects, and raised an unverified sandbox worry on one clean file
- It reads the sandbox file the writer names, so a different file at run time makes its sandbox findings wrong
- A user who ran `--install-skill` once must run it again to get the second skill, and nothing warns when an installed skill goes stale
- A failure on the second skill leaves the first installed and prints no path for it

### ADR-034: `--dry-run` warns about what prompts and commands say; `--strict` refuses

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It is piece 3 of issue #52. It adds one refusal reason to ADR-025's list and changes nothing else in it; like every refusal, it exits 3.

**Context:**

Today `--dry-run` is a structural check. It reads the file with the parser a real run uses and refuses unknown keys, duplicate ids and names, a missing or blank `shared.prompt`, a bad `state`, and a name with a line break. Then it lists the tasks and their actions and prints `<file> is valid`. It does not look at what the prompts and commands say. Run on four task files seeded with known problems (a build command wrapped in a redirect and an `echo`, an inline `VAR=value`, a task with no Completion criteria or Finish block, and a task told to edit and commit `tasks.yaml`), it answered `is valid` for every one. Those are the shapes behind the failures of 2026-11-04.

The owner does not write task files by hand; the `alr-task-file` skill does. They want `--dry-run` to do more deterministic checks than "the YAML is good", as an independent check on the skill's output and on any later hand edit. The review skill (ADR-033) covers what takes judgement; this ADR covers only rules that are either right or wrong on the text.

**Decision:**

*One more pass.* After the structural checks pass, `--dry-run` runs a second pass over the prompts and commands and prints one line per problem, then the existing sandbox line, then `<file> is valid`. A problem is a warning: the dry run still ends with `is valid` and exits 0. A real run does not run the pass, and prints nothing new.

*The line.* `warning: <where>: <rule>: <text>`, where `<where>` is `task <id>` for a task prompt or a task's own actions, `shared prompt`, `after_task`, or `after_run`, and `<text>` is the offending text, shortened to its first line. The rule names are fixed: `finish-block`, `completion-criteria`, `excluded-command-wrapped`, `inline-variable`, `task-file-mentioned`, and `no-check`.

*The rules*, each a fixed test on the file's text, so one file always gets one answer:

1. **`finish-block`.** A task prompt's last heading is not `Finish:`. A heading is a line that starts at column 0 with a letter and ends with a colon. This is the heading the `alr-task-file` template writes; a prompt that says the same thing under another heading is warned.
2. **`completion-criteria`.** A task prompt has no `Completion criteria:` heading.
3. **`excluded-command-wrapped`.** Needs the sandbox file. A code span in a prompt holds an operator (`>`, `<`, `|`, `;`, `&&`, `||`, `$(`) or an `echo` command, and one of its parts, the span cut at those operators, matches an `excludedCommands` entry read as a glob (`docker *` matches `docker run x`). Such a call stays inside the sandbox, where the exclusion does not apply.
4. **`inline-variable`.** A code span in a prompt has the shape `NAME=value command`. Actions run outside the sandbox, so only prompts are checked.
5. **`task-file-mentioned`.** The text `tasks.yaml` appears in a task prompt or in any action command (`after_task`, `after_run`, or a task's own `actions`). The shared prompt is exempt: it may keep the line "Never edit or commit `tasks.yaml`". Commands reach the file through `$ALR_TASK_FILE`.
6. **`no-check`.** A task has no `actions` of its own and `shared.after_task` is absent. An explicit `after_task: []` is a decision and stays silent.

*Where each rule looks.* Rules 1, 2, and 6 look at task prompts and tasks. Rules 3 and 4 look at task prompts and at the shared prompt, which reaches every session. Rule 5 looks at task prompts and at every action command. A task whose `state` is `completed` is skipped by every rule that looks at a task prompt or a task: its prompt will not run again, so an older file does not fail `--strict` over it. (A failed task is refused before this pass, as today.)

*Code spans.* A code span is text between single backticks on one line, or one line inside a fenced block. Prose outside backticks is not checked by rules 3 and 4.

*The `<text>` field.* It is the offending text, shortened to its first line. A rule that flags something missing has nothing to quote and uses a fixed phrase: `finish-block` shows the last heading found, or `(no heading)`; `completion-criteria` shows `missing`; `no-check` shows `no actions of its own and no after_task`.

*The sandbox rules.* Rule 3 reads the sandbox settings file the dry run already names on its `sandbox settings:` line. When there is no such file (no `--sandbox`, no `--sandbox-settings`, no config default, or `--yolo`), the dry run prints `sandbox rules skipped: no sandbox settings file` in place of the sandbox line and does not run rule 3. The other five rules do not need a sandbox.

*`--strict`.* A new flag, accepted only with `--dry-run` (using it alone is a usage error, exit 2). With it, any warning ends the dry run as a refusal: the warnings print, then `error: refused: task-file-warnings: <n> warnings`, the new refusal reason, with exit 3, as every refusal does, and without the `is valid` line. A file with no warnings passes. Without the flag, nothing changes for anyone.

*Calls made while writing this ADR.* The owner has not confirmed these: the shared prompt is checked by rules 3 and 4; completed tasks are skipped; `--yolo` prints the skipped-rules line; rule 3 cuts a span at its operators and globs each part; the `<text>` phrases above; and each line of a fenced block is a span. They came out of a read of the design by an engineer who had not seen the conversation.

*The skill.* `alr-task-file` gets one sentence: do not name `tasks.yaml` in a task prompt or a command; use `$ALR_TASK_FILE` in a command. Its template and the shared prompt's line are unchanged.

*Out of scope.* Running the pass in a real run, anything that takes judgement (order, size, do-nothing passes, which stay with the review skill and #56), turning a rule off, and fixing a file automatically.

*Testing.* A unit test per rule that fires on a file with the problem and stays silent on a clean one; `--strict` with and without warnings and without `--dry-run`; the skipped-sandbox line; and an e2e test against the wheel. The owner's corpus of 15 seeded and clean task files (kept at `.local/task-review-tests/` in the maintainer's checkout) is the reference for what each rule must catch: rule 3 on the file with a redirect and `echo`, rule 4 on the file with an inline variable, rules 1 and 2 on the file with no Completion criteria or Finish block, and rule 5 on the file told to edit `tasks.yaml`.

**Consequences:**

*Positive:*

- `--dry-run` now catches the shapes behind the 2026-11-04 failures, before a run, in any file however it was written
- The pass is deterministic and free: no model call, the same answer every time
- Warnings first and refusal behind a flag means nothing existing breaks
- The review skill keeps the judgement checks, so the two do not overlap

*Negative:*

- A rule tied to a heading (`Finish:`, `Completion criteria:`) warns on a hand-written file that says the same thing differently
- Rule 3 reads code spans in prose, so a command written outside backticks is not seen
- Rule 5 also warns on a harmless mention such as "don't touch `tasks.yaml`" in a task prompt
- A real run still starts on a file that `--dry-run --strict` would refuse

### ADR-035: alr keeps its bundled skills in sync, and `--install-skill` goes

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It supersedes ADR-016 and the installer paragraph of ADR-033. It is issue #54.

**Context:**

`--install-skill` copies the bundled skills into `~/.claude/skills/` only when someone remembers to run it, and nothing checks the copy afterward. The owner's installed `alr-task-file` already differs from the bundled one. A stale skill writes task files the installed alr refuses, or misses a fix such as the rule to run `./build/build.sh` as its own Bash call (PR #53). The sandbox files (ADR-032) are added and never overwritten because they belong to the user; the skills are the opposite, since each must match the task-file rules of the alr that is installed. The owner decided alr keeps them in sync.

**Decision:**

*The skills folder.* It is `$CLAUDE_CONFIG_DIR/skills` when that environment variable is set and not empty, because Claude Code then keeps its configuration there; otherwise it is `~/.claude/skills`. The Claude Code docs say the variable moves "all settings, session history, and plugins" and describe personal skills only as `~/.claude/skills/<name>/`, so that Claude then reads skills from `$CLAUDE_CONFIG_DIR/skills` is **unverified** (checked 2026-11-10). Everywhere else this ADR says `~/.claude/skills`, read the folder this paragraph names.

*Ownership is by name.* alr owns the folders in the skills folder that are named after the skills it bundles: today `alr-task-file` and `alr-task-review`. It never reads, writes, or deletes anything else there. A team that wants a tailored skill copies it under another name; a symlink to a versioned skill under another name is also left alone.

*The sync.* On every start except `--version`, after the config folder check and the sandbox files and before the task file is resolved, alr compares each bundled skill, in sorted name order, with its folder in the skills folder:

- Identical (the same relative paths, files, folders, and symlinks alike, with the same bytes in each file; modes and times are not compared): nothing happens and nothing is printed.
- Missing: the bundled skill is copied beside the target and renamed into place, and alr prints `Added <path>`.
- Different, including an extra or missing entry: the old folder is renamed aside beside the target, the staged copy is renamed into place, the old folder is removed, and alr prints `Updated <path>`. If either rename fails the old folder is put back, so a failure never leaves the user without the skill. A file alr shipped in an older version and no longer ships goes away with the old folder.

*A symlink or a plain file at an owned name* is replaced like a different folder. The link is removed, never followed, so what it pointed at is untouched. alr prints `warning: <path> was a symlink; replaced it with the bundled skill` (or `was a file`) on stderr and `Updated <path>` on stdout; the two streams are not ordered against each other. The Claude Code docs say a symlinked skill works, but the owner has had trouble with symlinked skills and agents and copies them in full, so there is no case for keeping one.

*A failure warns and the run goes on.* If a skill cannot be synced (the folder is not writable, the home folder cannot be found, a copy fails), alr prints `warning: skill <name>: <path>: <reason>` to stderr (when the home folder cannot be found there is no path to name, so one `warning: skills folder: <reason>` line stands for every skill) and carries on with the next skill and the run. The exit code is unchanged. The copy is staged beside the target, so a failed copy leaves the old skill in place. When two alr processes start together, the one whose rename loses prints that warning; the winner has put the same skill there.

*The dry run reports and writes nothing*, as it does for the sandbox files (ADR-032). For each skill a real run would change it prints one line: `skill: <path> (added on a real run)` or `skill: <path> (updated on a real run)`; for a symlink or file, `skill: <path> (replaces a symlink on a real run)` or `(replaces a file on a real run)`. An identical skill prints nothing. *Amended by [ADR-036](#adr-036---validate-runs-the-dry-run-then-a-fresh-review-of-the-task-file):* `--validate` syncs like a real run instead of reporting.

*The flag goes.* `--install-skill` is removed with no alias. argparse rejects it as an unknown flag and exits 2.

*The skills' text.* Step 9 of `alr-task-file` (ADR-033) says to run `alr --install-skill` when the review skill is missing. It now says to upgrade alr and run it once.

*Docs.* The README, the wiki (Install, Command-line reference, Write a task file), the requirements, and the system architecture drop the flag and say that alr owns the two skill names and overwrites them, symlinks included, on the next run. The CHANGELOG `[Unreleased]` lists the removal as breaking.

*Calls made while writing this ADR.* The owner has not confirmed these: the sync runs after the config folder check and not on `--version`; a `CLAUDE_CONFIG_DIR` value is used as given, with no `~` expansion and no check that it exists, and an empty one counts as unset; "different" counts extra files and ignores modes; a plain file is treated like a symlink; the symlink warning and `Updated` line both print; the dry-run line wording; the unknown-flag rejection has no special message (unlike `--commit`); a skill alr stops bundling is left where it is.

*Out of scope.* Checking which alr version wrote the installed copy (the owner chose "the last alr to run wins"), syncing any other file (`config.yaml`, prompts, sandbox files), removing a skill alr stops bundling, skills for other tools, and the `--review` flag (#56).

*Testing.* Unit tests cover missing, identical, different (with an extra file), symlink, plain file, and unwritable targets, the dry run for each, and a skill under another name left untouched. The end-to-end tests check that a first run adds both skills, a second run prints nothing about them, an edited copy is updated, and `--install-skill` exits 2.

**Consequences:**

*Positive:*

- An upgraded alr leaves the skills matching its own task-file rules, with no step to remember
- One fewer flag and one fewer way to hold a stale skill
- An unwritable skills folder never blocks a run

*Negative:*

- Breaking: `--install-skill` stops working
- Edits made to the two bundled skills in place are overwritten on the next run
- A failed sync is only a warning, so a stale skill can still survive it
- Every start compares the skill files, a small read each time
- Two alr versions on one machine (a release and a development checkout) share the skills folder, and the one that ran last wins, so an older alr can put older skill text over a newer one's

### ADR-036: `--validate` runs the dry run, then a fresh review of the task file

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It is issue #56. It amends ADR-035 (`--validate` syncs the skills where a plain dry run only reports) and ADR-033 (a model call inside alr is out of scope there; here it is in scope, behind one flag) and builds on ADR-034 (the dry run). The in-run task review of ADR-030 is a different design and is not touched. Whether the flag names should change to match other tools is a separate research issue (#60); this ADR does not wait for it.

*Amended by [ADR-040](#adr-040-sighup-stops-a-run-like-sigterm):* a real run handles SIGHUP too, and `--validate` leaves a SIGHUP that was ignored at start ignored.

**Context:**

The `alr-task-review` skill (ADR-033) reads a task file and reports problems the dry run cannot see: order, size, the sandbox, a pass without work, criteria. Today it runs only when someone asks, and mostly through step 9 of the `alr-task-file` skill, where the writer starts a reviewer. That has two weaknesses. The writer has spent a conversation justifying its task list, and its context is the worst place to read the list from; the skill says "in a fresh agent when you can start one", so without a subagent tool the writer reviews its own file. And a file edited by hand never meets the review at all. A review from a fresh process fixes both. It also makes the writing skill shorter, since the review stops being one of its jobs.

The owner wants one way to say "check this file as thoroughly as you can", and wants alr's flags to be easy to learn. `--dry-run` stays free, offline, and the same every time (ADR-034). So the model call goes behind a new flag that includes the dry run.

**Decision:**

*The flag.* `alr -d <run folder> --validate` runs everything `--dry-run` runs, with its output, its refusals, and its exit codes, and then, when the dry run is clean, asks a fresh Claude Code session to review the file. `--validate` implies the dry run: passing `--dry-run` as well is allowed and means the same. It follows the dry run's rules: `-d` is required, the output is plain text (no full-screen view), `--reset-failed` is a usage error, and it writes only the skills, the sandbox files, and the review log. Unlike a plain dry run, it syncs the bundled skills first, exactly as a real run does (ADR-035: the same point in the startup order, the same `Added <path>` and `Updated <path>` lines, the same warnings), and adds the shipped sandbox files that are missing, as a real run does (ADR-032: `Added <path>`), so the reviewer always uses the skill that came with this alr and reads a sandbox file that exists. If the sync could not put `alr-task-review` in place, the review fails as a skill that is not installed (see Failure). `--strict` works as it does for the dry run: a warning refuses the run (`task-file-warnings`, exit 3). The review runs only when the dry run is clean, meaning it did not refuse and printed no warning, with or without `--strict`: a problem the free checks can see makes the review pointless until it is fixed, and a file that fails them costs no tokens. When warnings stop the review, alr prints `review skipped: the dry run found problems; fix them and run again` after the dry run's lines, and the exit code is the dry run's own (0, or 3 with `--strict`).

*The review session.* A new `claude --print` process with no part in writing the file and nothing carried over from any other session. It may read files and may not change anything or run commands: the builder picks the exact Claude Code flags and checks them against the current Claude Code documentation, and the session is held to reading tools only. Claude Code loads its usual settings, `CLAUDE.md`, and skills for it; only session history is not carried over (no `--resume` or `--continue`). Its working directory is alr's own and is taken to be the project, as for a task session; the run folder and the sandbox settings file's folder are added to what it may read, since they are often outside the project. The prompt names the `alr-task-review` skill, the task file, and the sandbox settings file the run would use, or says there is none (no `--sandbox`, `--sandbox-settings`, or config default, or `--yolo`). The paths are quoted (as JSON strings) in the prompt and in the log header, so a path with a line break cannot add a line to either. A session killed by a signal is reported the way a task session is (`signal: SIGKILL`), not as a negative status. The model is Claude Code's default; alr passes no `--model`. The reading-only limit also covers MCP tools, which Claude Code's tool list does not (its documentation says to deny them with `--disallowedTools "mcp__*"`), so alr denies them that way; the builder confirms the spelling against the current documentation. The session is started and stopped by `engine/proc.py`, as a task session is: in its own process group, the whole group stopped on a stop or a time out, a spawn that is cancelled halfway cleaned up, and reads cut off shortly after `claude` exits so that a leftover background child that still holds an output open cannot turn a finished review into a time out (#61). Nothing the session started outlives the review, with one stated limit: alr itself being killed with SIGKILL, which no program can catch, leaves the session running. The review runs in the same asynchronous path as the dry run, so SIGINT and SIGTERM stop it as they stop any run (exit 130 and 143), and so does SIGHUP (exit 129), closing the terminal included, unless SIGHUP was ignored at start; a real run handles SIGHUP the same way (ADR-040). Known limit: a SIGTERM that lands during a very large synchronous print is not seen until the print ends. Known limit: a process the session starts in a session of its own (`setsid`) is not in the group and is not stopped.

*Output.* After the dry run's lines, alr prints `review: asking Claude to read <tasks file> (this uses tokens)`, then the reviewer's reply exactly as it came (the skill's one-line findings, `task=<id> | <kind> | <problem> | <evidence>`, or `NO FINDINGS`), then `review log: <path>`. alr does not parse the reply. Findings never change the exit code: a validate that finds problems exits 0 if the dry run passed.

*The review log.* `<run folder>/logs/review-<timestamp>.log`, with the timestamp in the run log's form (`20261110T143822`). The `logs/` folder is made if it is missing, with mode 700, and the file has mode 600. A second review in the same second gets a suffix, `review-<timestamp>-1.log`, then `-2`, as run folders do, and the file is created exclusively, so one review never replaces another and the mode is always 600. The file holds a header (time, task file, sandbox file or `none`), then the reviewer's reply, or the failure line when the review failed or was stopped (`stopped by SIGINT`, `stopped by SIGTERM`, or `stopped by SIGHUP`). It is written every time the review starts, including for `NO FINDINGS` and when the review is stopped at any point after the `review:` line (`stopped by SIGINT`, `stopped by SIGTERM`, or `stopped by SIGHUP`). The reply is printed before the log is written, and a reply the terminal's encoding cannot show is printed with replacement characters instead of crashing, so neither a bad terminal nor a log that cannot be written costs the user the reply or the log: alr prints `warning: review log: cannot write <path>: <reason>` on stderr and the result is unchanged; a failed review keeps its own error, with the same warning beside it. A dry run that skips the review writes no review log.

*Time limit.* 10 minutes, the default of an action. `--action-timeout` overrides it. A review that runs out of time is stopped.

*Failure.* If the review cannot run or does not finish (`claude` is not on the PATH, the `alr-task-review` skill is not installed, the session exits non-zero, it times out, or it replies with nothing), alr prints `error: review: <reason>` and exits 1, with a new `ReviewError` (any other `AlrError` is exit 1, ADR-025). The failure is also written to the review log when the review had started. The dry run's output above it stays. A missing `claude`, and a missing skill (`SKILL.md` is not in the skills folder after the sync, say because it could not be written), are found right after the dry run comes back clean, before the `review:` line, so the dry run's lines print first, then the one-line error (`error: review: claude is not on the PATH` or `error: review: the alr-task-review skill is not installed in <folder>`), and no review log is written. The same check fails for an installed copy the sync could not update.

*The writing skill.* Step 9 of `alr-task-file` (ADR-033) goes. Step 8 runs `alr -d <run folder> --validate`, with the sandbox flag the user will run with (the skill asks when it does not know), and puts what it prints in the report, changing nothing because of the findings until the user says so. The skill runs it as a background Bash command and waits for it to finish, so the tool's own time limit, which is as long as the review's and starts earlier, can never kill alr and strand the session. If this alr is too old to know `--validate` (it exits 2 with `unrecognized arguments`), the skill falls back to `--dry-run`, says the review did not run, and tells the user to run `alr --validate` themselves. Any `error: review:` line is reported as it is, with no fallback.

*Docs.* The README needs nothing. The CHANGELOG `[Unreleased]` lists the new flag. The wiki (Command-line reference, Write a task file, Plain mode and the run log) describes it.

*Calls made after the review of the built flag.* The owner has not confirmed these: a missing skill after the sync fails the review before it starts; `--validate` adds missing sandbox files like a real run; the reply is printed before the log is written and a log failure is only a warning; a stop writes a `stopped by` line to the log; the child runs in its own process group; MCP tools are denied with `--disallowedTools`; the writing skill runs `alr --validate` in the background so the Bash time limit cannot kill it; the review runs on `engine/proc.py` in the dry run's async path; `--validate` handles SIGHUP (exit 129) unless it was ignored at start, and a real run handles SIGHUP the same way (ADR-040); SIGKILL of alr is a stated limit; #61 is fixed by `engine/proc.py`'s bounded reads, not by temporary files.

*Calls made while writing this ADR.* The owner has not confirmed these: any dry-run warning, not only a `--strict` refusal, skips the review (the owner's rule); the review session keeps Claude Code's usual settings and is limited to reading tools; the run folder and sandbox file folder are added with `--add-dir`; the skill's fallback is for exit 2 only; `--validate` syncs the skills where a dry run only reports (the owner's rule that alr keeps its own files up to date); the review log is a file in `logs/`, not a folder; the log is written for a failed review too; a failure to review exits 1 and not 3; the exact line texts; the review session is held to reading tools and the sandbox settings file is passed to the reviewer as data, not applied to the session; the working directory is alr's own; `claude` missing is checked first; `--validate` with `--dry-run` is allowed.

*Out of scope.* Running the review inside a real run or before one; any automatic change to the file; choosing a model; parsing or scoring the findings; a remediation step (ADR-030); renaming flags (#60).

*Testing.* Unit tests with the fake `claude` (`tests/unit/fakeclaude/`) for the review's prompt and arguments, the printed lines, the review log (with findings, `NO FINDINGS`, failure, timeout), the exit codes, a warning skipping the review with and without `--strict` (and the `review skipped:` line), `--reset-failed` and a missing `-d` refused, and no review log on a refused or warned dry run. An end-to-end test against the installed wheel with a fake `claude` on the PATH. One manual run with the real `claude` on a task file with a known defect, which the builder reports.

**Consequences:**

*Positive:*

- The review reads the file from a context that did not write it, every time, for hand edits as well as generated files
- One flag to remember for "check everything"; `--dry-run` is unchanged and still free
- The writing skill loses a step, and its report carries the same findings
- Findings are kept in a log beside the run logs

*Negative:*

- The first model call inside alr, with a cost: tokens, a `claude` requirement, and an answer that can differ between runs
- A review that fails exits 1 even though the file may be fine
- `--validate` is a second name for a dry run plus something, and #60 may rename it
- The reply is printed as it came, so a malformed reply is shown, not caught

### ADR-037: alr owns the shipped sandbox files and keeps them in sync

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. *Amended by [ADR-038](#adr-038-alr-forces-autoallowbashifsandboxed-on-for-a-sandboxed-run):* alr forces a fourth key, so the forced keys below are four. It is issue #49, the second half. It amends ADR-032 (the copies in `sandboxes/` are no longer never-overwritten) and applies to sandbox files what ADR-035 decided for skills.

**Context:**

Issue #49: a session under the shipped Large could not write the caches the build tools keep under the home folder, so `uv run` and `make test` failed with a read-only file system. The fix is a change to the shipped `large.json`: a writable list (`sandbox.filesystem.allowWrite`) for the caches of uv, pip, npm, Go, Cargo, .NET, Maven, and Gradle, and two more hosts (`api.nuget.org`, `repo.maven.apache.org`) in the network list. Each path was checked in a real sandboxed `claude -p` session on 2026-11-17: the command fails under the old file and passes under the new one.

ADR-032 copies the shipped files into `~/.local/alr/sandboxes/` once and never touches them again, so a user who already ran alr keeps the old Large and never gets the fix. ADR-032 listed that as a consequence (a fix like #47 does not reach existing users) and put "updating a user's copy" out of scope. The owner now reverses that for the two shipped files, as ADR-035 did for the bundled skills: a shipped sandbox must match the alr that is installed, and a user who wants a tailored one copies it under another name.

**Decision:**

*Ownership is by name.* alr owns the files in `sandboxes/` named after the sandboxes it ships: today `tight.json` and `large.json`. It never reads, writes, or deletes any other file there. A user who wants their own Large copies it to `my_large.json` and picks that.

*The sync.* On every real run, at the step where ADR-032 added missing files (right after the config folder check), alr compares each shipped file, in sorted name order, with the file of that name in `sandboxes/`:

- Identical bytes: nothing happens and nothing is printed.
- Missing: the shipped file is copied in, as ADR-032 does, and alr prints `Added <path>`.
- Different: the shipped file is written beside the target and renamed over it, and alr prints `Updated <path>`. A failed write leaves the old file in place. There is no backup of the file that was replaced (the owner's decision).
- A symlink at an owned name is replaced like a different file. The link is removed, never followed, so what it pointed at is untouched. alr prints `warning: <path> was a symlink; replaced it with the shipped sandbox` on stderr and `Updated <path>` on stdout.

*A failure.* **My call:** a missing file that cannot be written is refused as `config-unwritable`, exactly as ADR-032 refuses it, because a run cannot pick a sandbox that is not there. A file that cannot be updated (the folder is read-only; a read-only file in a writable folder is replaced, since the new file is renamed over it) is only a warning, `warning: sandbox <name>: <path>: <reason>` on stderr, and the run goes on with the file that is there, because the user can still run with it. A directory at an owned name cannot be replaced and gets the same warning.

*The dry run reports and writes nothing.* For each file a real run would change it prints one line: `sandbox: <path> (added on a real run)` or `sandbox: <path> (updated on a real run)`. An identical file prints nothing. **My call:** where a dry run reads a shipped sandbox (the `sandbox settings:` line and the checks on it), it reads the shipped text, since a real run would have put that text there first. *`--validate`* syncs sandbox files like a real run, as it already syncs skills (ADR-036).

*What does not change.* The shipped contents of Tight stay as they are; Large gains the cache folders and hosts above. The forced keys (ADR-038 adds a fourth), the names a user can pick, the listing, the config default, the dialog, and the run log are untouched. alr still never writes any other file in `sandboxes/`.

*Docs.* The wiki's Permissions-and-the-sandbox page says alr owns `tight.json` and `large.json` and overwrites them on the next run, how to keep a tailored copy under another name, which caches Large can write, and how to run Maven and Gradle under Large (the sandbox's proxy asks for a login, which Java tools do not read from the environment: split the proxy URL into a user and a password and pass them on; Maven also needs `-Dmaven.resolver.transport=wagon` and its temporary folder set to `$TMPDIR`). The README line on sandboxes follows. The CHANGELOG `[Unreleased]` lists the change as breaking: edits made to `tight.json` or `large.json` in place are overwritten on the next run.

*Calls made while writing this ADR.* The owner has not confirmed these: the failure rules above (refuse a missing file, warn on an update); a symlink is replaced with a warning; the dry run's line wording and its reading of the shipped text; `--validate` syncs.

*Out of scope.* A backup of the replaced file, a command that resets the folder, syncing any other file, removing a file alr stops shipping, and caches that were not checked: Cargo's `~/.cargo/git`, and the Gradle plugin hosts.

*Testing.* Unit tests cover missing, identical, different, symlink, directory, and unwritable targets for the sync; the dry run for each; a file under another name left untouched; and that the shipped Large holds the nine cache folders and the two hosts. The end-to-end tests check that a first run adds both files, a second run prints nothing about them, an edited `large.json` is updated and a `my_large.json` beside it is not, and `--dry-run` reports the update and changes nothing.

**Consequences:**

*Positive:*

- A fix to a shipped sandbox reaches every user on their next run, with no step to remember
- Large works with the common build tools out of the box
- One rule for everything alr ships and a user did not write: skills and sandbox files

*Negative:*

- Breaking: edits made in place to `tight.json` or `large.json` are lost on the next run, with no backup, and users who relied on them must move them to another name
- A failed update is only a warning, so an old file can survive it
- Two alr versions on one machine share the folder, and the one that ran last wins
- A writable package cache lets a session poison it for later builds; Large accepts that
- Java builds under Large need the proxy login passed by hand

### ADR-038: alr forces `autoAllowBashIfSandboxed` on for a sandboxed run

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It is issue #68. It amends ADR-032 (alr forces four keys on a sandbox file, not three).

**Context:**

A sandboxed run starts each session with `--permission-mode acceptEdits` and the sandbox settings (ADR-032). Until Claude Code 2.1.323 a Bash command that ran inside the sandbox needed no approval. On 2.1.326 it does: every `uv run`, `pytest`, and `make test` came back "This command requires approval", and a task that could not run its own checks failed (issue #68, reproduced on 2026-11-17 without alr: 2.1.321 and 2.1.323 run `uv --version`, 2.1.326 refuses it). Adding `"autoAllowBashIfSandboxed": true` under `sandbox` makes 2.1.326 run it again. A run has nobody to answer a prompt, so without the setting a sandboxed run cannot work at all. Whether the default changed in 2.1.324 or 2.1.325 is unverified (those versions are not installed here).

**Decision:**

*A fourth forced key.* Where `sandbox_args` already sets `enabled` to `true`, `allowUnsandboxedCommands` to `false`, and `failIfUnavailable` to `true` whatever the file says, it now also sets `sandbox.autoAllowBashIfSandboxed` to `true`. A sandbox file or a `--sandbox-settings` file that says `false` is overridden, as for the other three. **My call:** it is forced, not just shipped in `tight.json` and `large.json`, because a user's own sandbox and a `--sandbox-settings` file would otherwise hit the same wall, and because no run can answer a prompt.

*What it does not widen.* The setting only skips the prompt for a command that runs inside the sandbox, and the sandbox's file and network limits still apply. A command that is excluded from the sandbox (`excludedCommands`) is still governed by `permissions.allow`, exactly as before.

*Docs.* The wiki's sandbox page and the CHANGELOG name four forced keys. ADR-032's text says three and carries an Amended by note pointing here.

*Out of scope.* Changing `--permission-mode`, adding any key to the shipped files (the forced key makes that unnecessary), and finding the exact Claude Code version where the default changed.

*Testing.* A unit test that the settings passed to claude carry `autoAllowBashIfSandboxed: true` for a file that omits it and for a file that sets it `false`; the existing unit and e2e tests that pin the forced settings now include the fourth key.

**Consequences:**

*Positive:*

- A sandboxed run works on Claude Code 2.1.326 and later, and on the older versions, which behaved this way already
- Every sandbox, shipped or the user's own, gets the same behavior

*Negative:*

- A user cannot turn the setting off for a run (the same trade-off as the other three keys)
- alr now depends on the setting's name in Claude Code; a rename there would need a new ADR

### ADR-039: A session that drops its result line is asked once for it

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It is issue #51. It amends ADR-025 (the outcome of a session that exits 0 with no result line).

**Context:**

A session ends with a JSON result line, and that line alone says whether the task is `completed` or `failed` (ADR-025). On 2026-11-04 the `sandbox-review-fixes` loop failed at task 3 with `no valid result line in session output`. The session had done the work: the change, the tests, two mutation proofs, and a passing `./build/build.sh`. Its last message was a summary without the line. alr marked the task `failed`, skipped `after_task` (so nothing was committed), and stopped; about four minutes of verified work sat uncommitted until the owner reran with `--reset-failed`. Every other session in that run printed the line, so the miss is the session's nondeterminism, not a gap in the prompt. The Finish section that now ends every task prompt (issue #52, piece 1) makes the miss rarer; it cannot remove it.

Letting the checks decide instead (a missing line passes when `after_task` passes) was rejected: a session that stopped halfway with a green build would be `completed`, and a run with `after_task: []` would accept any session that exits 0. That breaks "completed means complete" (ADR-025).

I checked on 2026-11-17 against the installed Claude Code that `claude --print --session-id <uuid>` starts a session with that id in both the text output and `stream-json`, that `claude --print --resume <uuid>` continues it, and that the stream-json `result` event carries the same `session_id`.

**Decision:**

*Every task session gets an id.* `_run_task` adds `--session-id <uuid4>` to the session's argv, one new id per session. alr knows the id before the session starts, so it needs no parsing of the output and plain mode (which reads text, not stream-json) works the same as the view. **My call:** alr chooses the id rather than reading it back from the `result` event, because the plain front end has no events to read.

*One follow-up, only for a clean exit with no line.* When a session exits 0 and its last line is not a valid result line, alr runs the session once more with the same flags and the same `session_args` (so the same sandbox and permissions), `--resume <id>` in place of `--session-id <id>`, and this fixed prompt on stdin:

```text
Your last message did not end with the result line. Do not run any tools and do not change anything. Reply with only the result line: {"state": "completed", "error": ""} if the task is done, or {"state": "failed", "error": "<why>"} if it is not.
```

The prompt is not configurable. **My call:** a fixed text keeps a rerun the same, and the follow-up can still call tools (it is sandboxed like the original, so it cannot widen what the session may do), which is why the prompt says not to.

*What the follow-up decides.*

| Follow-up                                                    | Task                                                                                |
| ------------------------------------------------------------ | ----------------------------------------------------------------------------------- |
| A valid `completed` line                                     | The line is the session's result; `after_task` runs and decides as always           |
| A valid `failed` line                                        | `failed` with its error, as a first-time `failed` line                              |
| No valid line, a non-zero exit, a signal, or it cannot start | `failed` with `session exited 0 but wrote no result line, even after one follow-up` |

*When it does not run.* A session that exits non-zero or dies by a signal gets no follow-up, and a first `completed` or `failed` line is used as today. A stop (cancel) during the follow-up leaves the task untouched, as a stop during the session does. Exactly one attempt, so the run is bounded and repeatable; `after_task` still decides completion.

*The named error.* The generic `no valid result line in session output` goes: a clean exit with no line, after the follow-up, now says `session exited 0 but wrote no result line, even after one follow-up`. It tells the person at once that the work may be done and a rerun is safe.

*Visible in the run.* The run log gets a `result_retry` event with the task id, the session id, and `recovered` (true or false). The view and plain mode print the follow-up's output as they print a session's, under the same task. `session_finished` is called once, after the follow-up, and its duration covers both calls. How the event reaches the log and the front ends is left to the builder.

*Docs.* ADR-025 carries an Amended by note (done above). The CHANGELOG, `03_system_architecture.md` (the outcome rule), and the wiki's "When a task fails" page say it.

*Out of scope.* Capturing the result line from anywhere but the last line, a retry for a non-zero exit, more than one follow-up, completing a task whose line is still missing because the checks pass, and a "changed nothing" rule for a do-nothing session.

*Testing.* Unit tests with the fake claude (which learns `--session-id` and `--resume`): a missing line recovered; a missing line not recovered (no line, then a non-zero exit); a follow-up that says `failed`; a session that exits non-zero (no follow-up, `claude` run once); every session argv carries a `--session-id`; the follow-up carries the same id after `--resume` and no `--session-id`. An e2e test against the installed wheel for the recovered case.

**Consequences:**

*Positive:*

- A dropped result line no longer forces a manual rerun, and both signals stay: the session says it finished and the gate passes
- "Completed means complete" holds: a task still needs a valid `completed` line and passing actions
- When recovery fails, the error says the work may be done

*Negative:*

- One extra Claude call, and its cost, whenever a session drops the line
- A follow-up that can still call tools; the fixed prompt and the sandbox limit it, nothing more
- A session id is random, so the run log's ids differ between runs (the outcome does not)
- alr now depends on `--session-id` and `--resume` in Claude Code

### ADR-040: SIGHUP stops a run like SIGTERM

[Back to Decision Summary](#decision-summary)

**Status:** Accepted. Built. It is issue #63. It amends ADR-025 (the Stopped row of the exit table), ADR-036 (a real run handles SIGHUP, and `--validate` leaves an ignored SIGHUP alone), and ADR-013 (a signal that stops a running view quits it).

**Context:**

A closed terminal or a dropped ssh session sends SIGHUP. alr handles SIGINT and SIGTERM for a run (exit 130 and 143) and `--validate` also handles SIGHUP (exit 129, ADR-036), but a real run does not. I reproduced it on 2026-11-17 with a plain run and a fake `claude` that blocks and starts a descendant: after SIGHUP alr ended with the default action of the signal (return code -1, which a shell shows as 129) and ran none of its own code, while the `claude` session and its descendant kept running. A task session is in its own process group (`engine/proc.py`), so a hangup aimed at alr's group never reaches it. The person who closed the terminal has a Claude session still working, and spending, with nothing left to save its result or stop it. Reviews closed a real pseudo-terminal under plain mode and under the view and saw exit 129, no session left, and the task file unchanged.

**Decision:**

*SIGHUP is a stop signal for every run.* `_RUN_SIGNALS` in `cli.py` gains `signal.SIGHUP`, and `_VALIDATE_SIGNALS`, which then equals it, goes. A SIGHUP in plain mode takes the path SIGINT and SIGTERM take: the run is cancelled, every session's process group is stopped, nothing is saved for the task in progress, and alr exits 129 (`Stop.exit_code()` already gives 128 plus the signal number). Only the first signal counts, so a later one cannot change the exit code. This covers every path that uses `_run`: a plain run, a `--dry-run`, and `--validate`, which no longer has a set of its own.

*The view handles it as it handles SIGTERM.* `tui/app.py` gets a SIGHUP handler beside the SIGTERM one, and the two share one method that takes the signal (**my call**, instead of a second copy). Only the first stop records its signal in `Stop`, so SIGHUP then SIGTERM exits 129, SIGTERM then SIGHUP exits 143, and a later signal only presses Stop again. A signal that stops a running view also quits it once the run has stopped, as a second Stop press does: a closed terminal leaves nobody to dismiss the summary, and a supervisor's SIGTERM never did either. **That changes SIGTERM too**: before, a SIGTERM during a run left the summary open until quit. Stop and Ctrl-C keep the summary open, since someone is there. A signal in Setup or Ready is the whole outcome and ends the view with its code; a signal after the run has finished keeps the run's own code.

*The view stops on SIGHUP even when it was ignored at start.* A view cannot go on without its terminal, and `nohup` never reaches it: `nohup` redirects stdin and stdout when they are terminals, so alr finds no terminal and runs in plain mode (checked on 2026-11-17: `isatty` is false for both under `nohup`). An earlier build left an ignored SIGHUP alone in the view too, and a closed terminal then froze it: Textual's output thread ended at the first failed write, its queue of 30 writes filled, and the next write blocked the view for good, and its input thread spun a core on the dead terminal. Patching Textual's threads would only have built a view that runs without a screen, so that case was removed instead.

*A hangup that is ignored stays ignored in plain mode.* `nohup` starts a program with SIGHUP ignored, and that is how people keep a run alive after the terminal closes. Python reports an inherited ignore (`signal.getsignal(SIGHUP)` is `SIG_IGN` under `nohup`). alr installs its SIGHUP handler for a plain run, a dry run, and `--validate` only when SIGHUP is not ignored at start. **That changes `--validate`**: it used to handle SIGHUP whether or not it was ignored. SIGINT and SIGTERM are always handled, even if they were ignored at start (a program started with `&` in a script has SIGINT ignored).

*A plain run whose terminal closes goes on.* When SIGHUP is ignored and stdout or stderr is a terminal (a script that traps SIGHUP, since `nohup` sends them to a file), the run's next printed line to the closed terminal failed with EIO and ended it with a traceback and exit 120 (reproduced on 2026-11-17). `plain/terminal.py` swaps those streams for ones that report a write that fails because the terminal is gone (EIO or EPIPE) as done and drop the rest, for the length of the run; any other write error is raised as before.

*The code is documented.* ADR-025's Stopped row reads `130 (SIGINT), 143 (SIGTERM), 129 (SIGHUP)`, ADR-036's two notes that a real run lacks SIGHUP handling go, ADR-013 says a signal quits the view, and the requirements, the system architecture, the CHANGELOG, and the wiki's exit codes say it.

*Limits.* A SIGHUP that arrives before the handlers are installed, such as at the first-run `[y/N]` question, kills alr with the signal's default action; no session exists yet, so nothing is left running. When a run ends, the handlers asyncio installed are removed: SIGINT goes back to Python's `KeyboardInterrupt` handler and the others to their default action, not to a handler some other code had set. A SIGINT sent to the view from outside (not Ctrl-C) is not a stop signal there and is not changed by this ADR. A run killed with SIGKILL (no program can catch it) and a process a session starts with `setsid` (outside the group, as ADR-036 states) are not stopped.

*Testing.* Unit tests for the loop's cancel path, the view's handler, a second signal of another kind, the ignore rule for each of the three signals, the view quitting after a stop, and the plain output guard. E2E tests against the installed wheel: SIGHUP to a plain run with a blocking fake `claude` exits 129, the session and its descendant are gone, the task file is unchanged, and the next task never starts; the run log ends `stopped` with exit 129; a pseudo-terminal run of the view stopped with SIGHUP, and one started with SIGHUP ignored whose terminal is closed, each exits 129 and leaves no session; a plain run started with SIGHUP ignored is not stopped by it, and one whose terminal is closed finishes and exits 0.

**Consequences:**

*Positive:*

- A closed terminal or a dropped ssh session no longer leaves a session running unseen
- All three stop signals behave the same, and `--validate` needs no special case
- A plain run meant to outlive its terminal does, even when it still writes to it

*Negative:*

- A person who relied on alr dying at a hangup, with the session left running, loses that; it was never a feature, and `nohup`, `tmux`, or `screen` keep a run alive on purpose
- A SIGTERM during a run now ends the view instead of leaving the summary open
- `--validate` under `nohup` is no longer stopped by a SIGHUP
- One more place where alr reads the signal's starting state

### ADR-041: The tool is renamed from `alr` to `milhouse`

[Back to Decision Summary](#decision-summary)

**Status:** Proposed. Not built. It amends ADR-028 (the package name and the tag shapes' first example) and ADR-031 (the config folder), and it renames the names in every ADR it does not touch, without changing what they decided.

**Context:**

`alr` is the initials of "agentic loop runner". The owner wants a name people remember, and decided on 2026-11-19 to rename before the first publish (ADR-028, issue #67): nothing is on PyPI yet, so no other user has the old name installed, and a PyPI name is effectively permanent once the first file is uploaded.

The candidates were checked on 2026-11-19 against PyPI, npm, crates.io, Homebrew, GitHub, and the owner's PATH. `milhouse` is free as a plain name on PyPI, free on Homebrew, and not a command on the owner's machine. It is taken on npm and crates.io (a Rust merkle-tree library, `sigp/milhouse`, which is unrelated), and two GitHub repositories with no stars are named `milhouse` for Claude Code tools, one of them marked legacy. Passed over: `hermes` (taken on PyPI, and Hermes Agent is a large agent tool), `jeff`, `kevin`, `morty` (taken on PyPI, and a Claude Code tool already has the name), `scruffy` and `skinner` (taken on PyPI), `brannigan` and `loopbot` (free, but not liked as much). Milhouse is Ralph's friend, which keeps the nod to the Ralph loop.

**Decision:**

*Everything that carries the name changes together, and no old name is kept.* The command `alr` becomes `milhouse`; the Python package `alr` (`src/alr`) becomes `milhouse`, and so does the distribution, so the wheel is `milhouse-<version>-py3-none-any.whl`; the environment variables `ALR_TASK_FILE`, `ALR_LOG_DIR`, `ALR_TASK_ID`, `ALR_TASK_NAME`, and `ALR_WHEEL` become `MILHOUSE_TASK_FILE`, `MILHOUSE_LOG_DIR`, `MILHOUSE_TASK_ID`, `MILHOUSE_TASK_NAME`, and `MILHOUSE_WHEEL`; the config folder `~/.local/alr` becomes `~/.local/milhouse`; the two bundled skills become `milhouse-task-file` and `milhouse-task-review`; the class names `AlrApp` and `AlrError` become `MilhouseApp` and `MilhouseError`, and the helpers and fixtures that carry `alr` in their names follow; the build image tag, `.gitignore` (it gains `.milhouse/` and keeps `.alr/`, so the run folders the old tool left on disk stay out of git), the Makefile, the CI workflow file and its name (`milhouse-ci.yaml`), the messages, and the bundled prompts say `milhouse`. The replacement is by name, not by letters: `already` and every other word that merely contains `alr` stays as it is (**my call**: a word-bounded replacement for `alr`, `Alr`, and `ALR`, then a search for what is left).

*It is a fresh install.* Owner's call, 2026-11-19. There is no migration, no read of `~/.local/alr`, no fallback to an old variable name, no alias for the old command, and no removal of anything the old tool left behind. `milhouse` asks its first-run question (ADR-031) and creates `~/.local/milhouse` like a machine that never had `alr`. The owner's old `~/.local/alr`, the `alr-task-file` and `alr-task-review` skill folders in Claude's skills folder, and the installed `alr` tool stay where they are until the owner deletes them. A `tasks.yaml` whose actions read `$ALR_TASK_FILE` or another old variable stops working until the name is changed; that is a stated cost, not a thing the code detects.

*The written history stays as written.* Owner's call, 2026-11-19 ("the path of least resistance"). ADR-001 to ADR-040, the plans in `docs/plans/`, and the CHANGELOG entries up to 0.5.6 keep saying `alr`; this ADR is how a reader learns that `alr` was `milhouse`. The living text changes: the README, the CHANGELOG's new entry, `00_overview.md`, `01_requirements.md`, `03_system_architecture.md`, the title of this document (with the line under it), and the wiki. **My call:** ADR-028 gets an Amended by note when its plan is refreshed, since its package name and its example tags change; its text is not rewritten.

*How it is built.* One loop on `feature/rename-milhouse`. A half-renamed tree cannot build, so the move, the imports, the variables, the folder names, the skills, the build files, and the tests are **one task**, gated on `./build/build.sh` (the quality gates, the build, and the e2e tests in a container). Separate tasks follow for the living docs and the CHANGELOG, each with its own check. A search for `alr` as a name over the tracked files, minus the history named above, must find nothing (**my call**: that search is the check, run with a pattern that skips `already`). The unit and e2e tests that start a run check `~/.local/milhouse` from a fresh `HOME`, and a unit test checks that every variable set for an action starts with `MILHOUSE_`, and an e2e test reads the new ones back from an action.

*What stays outside the loop.* Renaming the GitHub repository from `agentic_loop_runner` to `milhouse` (GitHub redirects the old address), the wiki (edited by the main session, pushed when the owner says), the GitHub release, and every push belong to the owner. The version is still taken from the git tag: the first tag after the rename is `v0.6.0` (**my call**: a breaking change before 1.0 moves the minor), and `pyproject.toml` stays at `0.0.1` as it does now. Earlier tags and their wheels keep the old name. Issue #67 and its plan (ADR-028) are refreshed after the rename lands: package `milhouse`, rehearsal tags `v0.6.0rc1` and `rc2`, final tag `v0.6.0`.

*Limits.* A project with a `.alr/` folder or a run log written by the old tool keeps it; the new tool does not read or move it. The old names live on in history, in old release notes, and in every old run log, so a search of those finds `alr`.

**Consequences:**

*Positive:*

- A name that is easy to say and to find, chosen before the first publish, while no other user is affected
- No migration or fallback code, so the new tool has one name everywhere and nothing to explain
- History is kept honest: an old ADR still describes the tool as it was then

*Negative:*

- One large change touches about 110 files, and its one build-passing task is long
- The owner's old config, skills, and any `tasks.yaml` that use `ALR_*` stop working until they are changed by hand
- A search for `alr` in the written history finds an old name; this ADR is the bridge
- `milhouse` is 8 letters to type where `alr` was 3, and the name is taken on npm and crates.io, which matters only if the tool is ever published there

**Next:** [System Architecture](03_system_architecture.md)
