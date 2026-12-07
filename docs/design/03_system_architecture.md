---
version: 60
date: 2026-12-07
notes: "The module list names engine/findings.py and engine/issues.py, and the loop.py line mentions the review rounds (ADR-030). Earlier: The tool is renamed to milhouse (ADR-041). Earlier: The module list names plain/terminal.py instead of tui/terminal.py, the exit code after a finished run is stated, and the test table counts the SIGHUP e2e runs (ADR-040). Earlier: The view's output thread survives a terminal that has gone (ADR-040). Earlier: The view quits itself after a SIGTERM or SIGHUP stop, and only the first stop sets the exit code (ADR-040). Earlier: SIGHUP stops a run like SIGTERM and exits 129: the signal handlers, the stop sequence, the Stopped paragraph, the exit code table, the RunCancelledError row, and the view's handler say so (ADR-040). Earlier: The argv, outcome rule, event list, front end table, and fixed-argv row name --session-id, --resume, and ResultRetried (ADR-039). Earlier: The error handling section and the Claude-returns row say a session that exits 0 without a result line is resumed once, and quote the new error (ADR-039). Earlier: The validate paragraph says the review runs on engine/proc.py and which signals stop it (ADR-036). Earlier: The validate paragraph adds the process group, the denied MCP tools, and the skill check (ADR-036). Earlier: Startup step 1 says --validate syncs the skills like a real run (ADR-036). Earlier: The validate paragraph says the review runs only on a clean dry run (ADR-036). Earlier: Adds --validate and the review (ADR-036): review.py in the module list, the validate paragraph under the dry run, and the ReviewError row (exit 1). Earlier: Startup step 1 describes the sync as reviewed: folders and symlinks count toward identical, a replace keeps the old folder until the copy is in, and the symlink warning is on stderr (ADR-035). Earlier: The startup sync uses $CLAUDE_CONFIG_DIR/skills when the variable is set (ADR-035). Earlier: The startup sync of the bundled skills replaces `--install-skill` (ADR-035): the module comment, the CLI responsibilities, the sync inside startup step 1 (the startup steps are renumbered, and their references), the dry-run lines, and the filesystem table. Earlier: The dry run gains a second pass of six warnings and `--strict` (ADR-034): the module list names `plain/dryrun_checks.py`, the dry-run step lists the warning lines, the skipped-sandbox line, and the `task-file-warnings` refusal. Earlier: `--install-skill` copies every bundled skill folder, in sorted order, and prints one path per line; the skillinstall role, the package data line, the startup step, and the filesystem-writes row say so (ADR-033). Earlier: The cli.py role line says routing, resolving --dir and --sandbox <name>; step 4 no longer opens a sandbox file; step 8 quotes the no-choice error and the refusal that names the flag and the file; the dry-run and dialog bullets match the code; a refusal changes nothing in the run folder, though a real run may have added sandbox files. Earlier: Sandbox files (ADR-032) are built: the package layout has sandboxes.py and no presets.py, the CLI adds the missing shipped files and resolves --sandbox <name>, the engine no longer looks in the run folder, the dialog is one list of sandboxes by name, and sandbox-file-unwritable is gone from the refusal list. Earlier: The unit-test gate also runs mypy over src/. Earlier: The finished summary focuses its button; after a clean run the button is Exit and ends milhouse with the run's exit code, after a failed or stopped run it is Close and the app stays open. Earlier: Adds the user config folder (ADR-031): milhouse.config in the package layout, the config setup and config read in the startup order and the CLI responsibilities, the three refusal reasons config-setup-missing, invalid-config, and config-unwritable, exit 0 after a setup, and the boundary rows for reading and creating ~/.local/milhouse. Earlier: Documents the two sandbox follow-ups: a restore that fails after a refused save is reported in the refusal (same reason, and a second part saying the file could not be restored and now holds the preset), and the sandbox viewer shows the chosen preset under a header saying it is written on Start, until the run starts. Earlier: Fixes the statements ADR-029 made false: an unknown task key is an error, completed means every action in both lists, the task variables reach a task's own actions, the sequence diagram and the trust-boundary row name both lists. Earlier: Documents ADR-029: a task's own actions list is checked by the shared lists' checker and its errors name the task (tasks[<index>] (id <id>): actions[<j>]: ...), the per-task after_task and after_run refusal now says a task's own actions go under actions, any other task key is refused as an unknown key, the engine runs the task's own actions and then shared.after_task as one list, the dry run prints task <id> actions: lines before the shared ones, and the progress line counts the running task's own actions plus the shared ones. Earlier: Documents ADR-027: engine/presets.py, the preset write and its rollback in the startup sequence, the view's permissions dialog, and the refusal reason sandbox-file-unwritable. Earlier: Quotes the refusal messages as the code words them: they end \"see the README (Migrating from commit modes and gates)\", and the per-task gates, after_task, and after_run refusals are listed. Earlier: Documents ADR-026: commits are actions. The commit component is gone (engine/commit.py, the commit lock, the pre-add re-check, the repository checks, git's own session, and the commit guards and their known limits), gates.py is actions.py, and the engine description, the front end interface, both sequence diagrams, the startup order, the exit codes (4 is now an after_run failure, result run_failed), the error table (AfterRunFailedError), the view, and the boundary table describe after_task and after_run actions, their MILHOUSE_* variables, and the rule that after_run runs even when every task was already completed. Earlier: Corrects the commit-safety section to ADR-025 after a wording and limits check against the code: the pre-add re-check's exit-4 reasons name the logs directory and git's message when git cannot answer, the log check covers the whole logs directory, the signing-program claim is narrowed to a program that prompts on /dev/tty, and a Known limits list is added. Earlier: Documents ADR-025 stage 2, commit safety, as built: a flock on milhouse.lock in the git directory held for the whole committing run (a second run, or a dry run with a commit mode, is refused as locked, after the task file check and before the log folder and clean tree checks); git add and git commit start in their own session, and on Linux the kernel stops them with SIGTERM when milhouse dies (PR_SET_PDEATHSIG); the task file and log folder are checked again right before every git add, and a path git can now see fails the commit (exit 4); the refusal reason locked is raised, not just listed. Earlier: Corrects the document to ADR-025 after a wording check against the code: log-folder-visible applies to the dry run only with --commit task or run, while failed-tasks and log-unwritable apply to every dry run; the refusal reason list now names locked, which no code raises until ADR-025 stage 2. Earlier: Corrects the document to ADR-025 after the stage 1c re-review: the dry run also refuses an unwritable log folder (log-unwritable) without creating it; a refused start also removes a logs/ folder it created, when it is empty, not only the run folder; task-file-unwritable covers the save of edited gates when the view starts, as well as the --reset-failed save. Earlier: Corrects the document to ADR-025 as amended after the stage 1 review: a refusal leaves nothing on disk, in a fixed order (--reset-failed is applied in memory and saved last, and a failed save is the new reason task-file-unwritable, nine reasons in all); the dry run refuses like a real run (exit 3, failed tasks included); the view carries the stop signal (SIGTERM 143, a second Stop press keeps the code); a stop after the commit landed saves the tasks it covers completed, and a stop in run mode leaves tasks.yaml untouched. Earlier: Documents ADR-025: each MilhouseError class carries its exit code (usage 2, refused 3, commit failed 4, stop 130 or 143) and the new Exit Codes table lists them; refusals name a reason and write no run log; run_done carries the result and exit code; run mode keeps task states in memory, shows passed, and saves tasks.yaml once at the end; task mode completes a task only after its commit lands. The error table lists the classes milhouse has. Earlier: Startup order: argparse rejects a bad --commit value, a bare --commit, and --commit-after-all before every step with exit 2, which is said apart from UsageError exiting 1; the log folder is checked before the clean tree; the run commit says 1 task for one task (ADR-024). Earlier: The view looks for a git work tree only once task or run is chosen, at launch from the flag or from the dropdown; with none git is never run, and the view's responsibilities say so (ADR-024). Earlier: the commit modes are none, task, and run, chosen by one --commit flag (ADR-024); the engine, CLI, and view sections say so, and the view's Commit dropdown has a third option, none, which is the default. Earlier: gate and git reads are bounded: cut off 2 seconds after the process exits, pipes closed, while the session is read to the end (ADR-023). Earlier: plain mode pipes gate, git, and session-stderr output, shows it unchanged, and reports each line as Activity (ADR-023)."
---

# milhouse — System Architecture

[Back to Overview](00_overview.md) | [Back to Project README](../../README.md)

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Package Layout](#package-layout)
- [Component Breakdown](#component-breakdown)
- [The Front End Interface](#the-front-end-interface)
- [Data Flow](#data-flow)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Component Interactions](#component-interactions)
- [Boundary Definitions](#boundary-definitions)

## Architecture Overview

`milhouse` has one engine and two front ends. The engine holds the rules of a run. A front end decides how each subprocess is
run and shown. `milhouse.cli` picks the front end once and hands it to the engine; the engine never asks which one it got.
The plain front end serves scripts and CI. The stream front end serves the full-screen view, `milhouse.tui`, which owns the
terminal.

Imports point one way. `cli` imports everything below it (the first diagram leaves out its direct edges to `engine` and
`tasks`). `plain` and `stream` import `engine` and `record`. `tui` imports `stream`, `record`, `engine`, and `tasks`.
`engine` imports `tasks`. `record` imports only `tasks`, `errors`, and the standard library, and `engine` never imports
it. Nothing imports upward, `plain` and `stream` never import each other, and `tui` never imports `plain`.

```mermaid
---
title: Which package imports which
---
flowchart TD
    cli["milhouse.cli<br/>flags, startup checks, routing"]:::blue
    plain["milhouse.plain<br/>plain front end, dry-run report"]:::green
    tui["milhouse.tui<br/>Textual app, dialogs, run worker"]:::green
    stream["milhouse.stream<br/>stream front end, parser"]:::green
    record["milhouse.record<br/>run events, run log"]:::green
    engine["milhouse.engine<br/>loop, outcome, actions, sandbox, processes"]:::blue
    tasks["milhouse.tasks<br/>parse, validate, save"]:::blue
    cli --> plain
    cli --> tui
    tui --> stream
    tui --> record
    plain --> engine
    plain --> record
    stream --> engine
    stream --> record
    record --> tasks
    engine --> tasks
    classDef blue fill: #9ec5f4, stroke: #6e7781, color: #000000
    classDef green fill: #9fd8a8, stroke: #6e7781, color: #000000
    classDef gray fill: #c4cbd3, stroke: #6e7781, color: #000000
```

The engine does not import a front end. It is handed one and calls it through the `FrontEnd` interface, which `milhouse.cli`
picks once:

```mermaid
---
title: How the engine reaches a front end
---
flowchart TD
    cli["milhouse.cli"]:::blue
    engine["milhouse.engine"]:::blue
    iface(["FrontEnd interface"]):::purple
    plain["milhouse.plain<br/>scripts and CI"]:::green
    stream["milhouse.stream<br/>the full-screen view"]:::green
    tui["milhouse.tui<br/>Textual app"]:::green
    record["milhouse.record<br/>run events, run log"]:::green
    cli -->|" picks the front end once, hands it over "| engine
    engine -->|" calls the front end it was handed "| iface
    iface -.->|implemented by| plain
    iface -.->|implemented by| stream
    tui -->|" builds and hands over "| stream
    plain -->|records through| record
    stream -->|records through| record
    classDef blue fill: #9ec5f4, stroke: #6e7781, color: #000000
    classDef green fill: #9fd8a8, stroke: #6e7781, color: #000000
    classDef purple fill: #c9b2ee, stroke: #6e7781, color: #000000
    classDef gray fill: #c4cbd3, stroke: #6e7781, color: #000000
```

`milhouse.cli` picks the stream front end, inside `milhouse.tui`, when stdin and stdout are terminals, `--plain` is absent, and
the run is not a `--dry-run` (ADR-013). Every other run uses the plain front end.

## Package Layout

```text
src/milhouse/
  main.py          entry point: runs cli, sets the exit code
  cli.py           flags, startup checks in gralph's order, routing, resolving `--dir` and `--sandbox <name>`
  errors.py        MilhouseError and its subclasses, each with its exit code, and the refusal reasons
  durations.py     parse and format durations such as 90s and 1m30.5s
  skillinstall.py  startup sync: add or replace the bundled skills in ~/.claude/skills (ADR-035)
  review.py        --validate: the fresh read-only claude session that reviews the task file, and the review log (ADR-036)
  config.py        the config folder ~/.local/milhouse: create it all at once, read and validate config.yaml (ADR-031)
  sandboxes.py     the sandboxes folder ~/.local/milhouse/sandboxes: add the shipped files that are missing, list the sandboxes, find one by name (ADR-032)
  defaults/        config.yaml, prompts/, and sandboxes/ (tight.json, large.json), as package data: what the config folder starts as
  skills/          the bundled skills (milhouse-task-file, milhouse-task-review), as package data
  tasks.py         task file: the shared block and tasks, parse, validate (a task name is one line), atomic save, timeout parsing, `RunResult` and `PASSED`
  engine/
    frontend.py    the FrontEnd interface
    loop.py        load the task file, the run loop, save after each task (or once, in run mode), the review rounds of an opted-in task, the result and exit code of a run
    findings.py    read and check a task review's findings file (ADR-030)
    issues.py      file one GitHub issue per finding still open, with `gh` (ADR-030)
    stop.py        which signal stopped the run, and the exit code it gives
    result.py      last-line JSON result and the outcome rule
    actions.py     run an action list in order, the MILHOUSE_* variables, effective timeout, first failure
    sandbox.py     session flags from a sandbox settings file or --yolo
    proc.py        process groups, kill on cancel
  plain/
    frontend.py    echo the prompt, tee Claude's stdout, pass output through,
                   print the action lines
    report.py      the task table, the failed-task notice
    start.py       a real run in plain mode: load, check, run
    dryrun.py      the dry-run report: action limits, warnings, and the sandbox settings path
    dryrun_checks.py  the six dry-run warning rules: pure functions over the task list
    terminal.py    guards stdout and stderr when SIGHUP is ignored, so a closed terminal does not end the run (ADR-040)
  record/
    events.py      the event types
    runlog.py      the run log writer: run.jsonl and task-<id>.log
  stream/
    frontend.py    adds the stream-json flags, captures output, emits events
    parser.py      stream-json lines into activity lines and the result text
  tui/
    app.py         the Textual app: states, Start and Stop, the run worker
    adapter.py     the report callback: events into Textual messages
    settings.py    the run settings the strip and the dialogs fill
    progress.py    follows the run events and gives the status line's text (ADR-020)
    screens/       the main screen, the folder, permissions, and actions dialogs, the file viewer,
                   the finished summary
    panes/         the tasks, activity, and actions panes
tests/
  unit/            one test file per module, with its own conftest, helpers, and fakeclaude/
  e2e/             black-box tests that run the installed milhouse command in a container, with
                   their own conftest, helpers, requirements, Dockerfile, and fake claude
  docker-compose.yaml  starts the e2e container
```

How gralph's packages map onto this:

| gralph                                       | milhouse                                             |
| -------------------------------------------- | ---------------------------------------------------- |
| `cmd/main`                                   | `milhouse.main`, `milhouse.cli`                      |
| `internal/tasks`                             | `milhouse.tasks`                                     |
| `internal/looper` (shared rules)             | `milhouse.engine`                                    |
| `internal/looper` (`report == nil` branches) | `milhouse.plain`                                     |
| `internal/looper` (`report != nil` branches) | `milhouse.stream.frontend`, `milhouse.stream.parser` |
| `internal/looper/event.go`                   | `milhouse.record.events`                             |
| `internal/runlog`                            | `milhouse.record.runlog`                             |
| `internal/tui`                               | `milhouse.tui`                                       |
| `internal/skillinstall`, `skills/`           | `milhouse.skillinstall`, `milhouse/skills`           |

## Component Breakdown

### CLI (milhouse.cli, milhouse.main)

**Responsibilities:**

- Parse the flags listed in [Requirements](01_requirements.md#command-line) with `argparse`, prefix abbreviation off
- Run the startup checks in gralph's order: resolve `--dir` (the task file), check
  `--action-timeout`, pick the front end, check plain mode's required flags, build the session flags
- Refuse the removed flags before any other step, with exit 2 and a message naming the replacement: `--commit` (a
  commit is an action now) and `--gate-timeout` (renamed `--action-timeout`) (ADR-026)
- Route to the dry run, the plain real run, or the full-screen view (ADR-013)
- Check the config folder `~/.local/milhouse` before anything else a real run does (ADR-031): when it is missing, ask
  `[y/N]` at a terminal and, on a yes, create it and exit 0 without starting the run; on a no, with no terminal, or
  on a `--dry-run`, refuse with `config-setup-missing`. Then add the shipped sandbox files that are missing, naming each
  as `Added <path>` (ADR-032); read and validate `config.yaml` and let its sandbox default
  fill the permission flag nobody passed; and turn `--sandbox <name>` into the path of the named file, refusing an unknown
  name with the names that exist. `--version` never touches the config
- Install the SIGINT, SIGTERM, and SIGHUP handlers that cancel the run, leaving a SIGHUP that was ignored at start ignored (in plain mode; the view always handles it), and guard stdout and stderr when SIGHUP is ignored so a closed terminal does not end the run (ADR-040)
- Catch `MilhouseError` in one place: print `error: <message>` to stderr and exit with the error's own `exit_code` (ADR-025):
  `UsageError` 2, `RefusedError` 3, `AfterRunFailedError` 4, any other `MilhouseError` 1. argparse rejects a bad flag value
  itself, at parse time, with exit 2
- Record which signal arrived first in a `Stop` and exit 130 (SIGINT), 143 (SIGTERM), or 129 (SIGHUP) when a signal stops the run; a
  second signal changes nothing
- Exit 0 only when every task completed

**Key Characteristics:**

| Characteristic | Value                                      |
| -------------- | ------------------------------------------ |
| Runtime        | Python 3.12+, `argparse`, `asyncio.run`    |
| State          | None; passes values down                   |
| Mode           | Full-screen on a terminal, plain otherwise |

### Task File (milhouse.tasks)

**Responsibilities:**

- Compose the file into YAML nodes with PyYAML's standard safe loader and reject any tag outside the core set, including
  `<<` merge keys, before reading values
- Validate the `shared` block (a required `prompt`, optional `after_task` and `after_run`) and every task with gralph's
  field rules and errors shaped as (`tasks[<index>] (id <id>): <field>: <problem>`, `shared.prompt: <problem>`,
  `shared.after_task[<j>]: <field>: <problem>`)
- Validate a task's optional `actions` list with the same checker as the shared lists (ADR-029), so a bad entry is
  refused as `tasks[<index>] (id <id>): actions[<j>]: <field>: <problem>` and a value that is not a list as
  `tasks[<index>] (id <id>): actions: must be a sequence`. An absent key and `actions: []` both mean none; the save
  writes the key back, after `prompt` and before `state`, only when the list is non-empty
- Allow only `action` (required) and `timeout` (optional) in an action; any other key is an error
- Reject a top-level `gates` key, any other unknown top-level key, and any `shared` key other than `prompt`,
  `after_task`, and `after_run`. A `shared.gates` key and an action's `cmd` key get migration messages naming
  `shared.after_task` and `action`, ending "see the README (Migrating from commit modes and gates)" (ADR-026). A
  per-task `gates` key says gates are set once for the whole file, as `shared.after_task`, with the same ending. A
  per-task `after_task` or `after_run` key is refused too, as `<where>: <key>: not a task key; a task's own actions go
  under actions, and <key> goes under shared`, because a dropped key would run the task without the actions its author
  expected. After those three, any other task key is refused as `<where>: <key>: unknown key; a task has only id, name,
  prompt, state, error, and actions` (ADR-029): `action:` typed for `actions:` must not run the task without its checks
- Keep the difference between an absent `shared.after_task` key (not decided) and `shared.after_task: []` (decided:
  none). `after_run` has no undecided state: absent and `[]` both mean none
- Trim `shared.prompt` on load
- Normalize an empty `state` to `pending`; never alter `name` or `prompt`
- Produce the task text sent to Claude: `<id>: <name>`, a blank line, then the prompt, trimmed
- Parse durations (`90s`, `10m`, `1h30m`) for action timeouts and `--action-timeout`
- Save atomically: write a temp file, then rename over the original; 2-space indent, `shared` above `tasks`

**Key Characteristics:**

| Characteristic   | Value                                         |
| ---------------- | --------------------------------------------- |
| Library          | PyYAML (`yaml.compose`), dataclasses          |
| Validation model | Strict: one invalid element rejects the file  |
| Comments         | Not preserved on save                         |
| Unknown task key | An error, so a typo cannot hide (ADR-029)     |
| Unknown root key | An error, so a typo or a leftover cannot hide |

### Engine (milhouse.engine)

**Responsibilities:**

- Load the task file; the shared prompt is `shared.prompt`, already trimmed and known to be non-empty
- Refuse to run when any task is `failed` (a refusal with the reason `failed-tasks`)
- Walk pending tasks in file order; skip `completed` tasks
- Build the stdin text: `shared.prompt`, a blank line, the task text, a newline
- Build the Claude argv: `claude --print`, then the front end's extra flags, then the session flags, then
  `--session-id <uuid4>`, a new id for each session (ADR-039)
- Ask the front end to run the session, then apply the outcome rule: `completed` only on a zero exit and a last
  non-blank, non-fence line that is JSON with `"state": "completed"`. When a session exits 0 without a valid result
  line, run it once more with `--resume <the same id>` in place of `--session-id`, the same flags, and a fixed prompt
  that asks only for the line; use the answer only when it exited cleanly with a valid line (ADR-039)
- After a completed session, run one list of actions in order: the task's own `actions`, then the file's
  `shared.after_task` actions (ADR-026, ADR-029). Each is `sh -c <action>` in milhouse's working directory with no stdin and
  a time limit (`--action-timeout`, else the action's `timeout`, else 10 minutes); stop at the first failure, which
  fails the task and skips every later action from either list. milhouse does not undo an earlier action, so the order is
  the user's: a commit action goes last, in `shared.after_task`
- Set these environment variables on each action's process, on top of milhouse's own environment, so a value is data to the
  shell and never code: `MILHOUSE_TASK_FILE` and `MILHOUSE_LOG_DIR` (absolute paths) for every action, and `MILHOUSE_TASK_ID` and
  `MILHOUSE_TASK_NAME` for a task's own action and an `after_task` action
- A task is `completed` only when its session reported success and every action in both lists exited 0; a failing or
  timed-out action saves the task `failed` with `action "<action>" failed: <exit text>` or `action "<action>" timed out
  after <limit>` as the error. Save the task file after every task and stop the run at the first failed task
- After the loop, run the file's `shared.after_run` actions once, the same way, with the task-less variables. This
  runs at the end of every run that has no failed task, including a run where every task was already completed, so a
  rerun after an `after_run` failure retries it. A failure raises `AfterRunFailedError` (exit 4); the tasks stay
  `completed`
- Know nothing about git. There is no commit mode, no repository check, and no lock: a commit is whatever the action
  does, and a task is not guaranteed its own commit
- Tell the front end how the run ended in `run_done`: a `result` (`completed`, `failed`, `run_failed`, or `stopped`)
  and the `exit_code` milhouse will return, taken from the error that ended the run or from the `Stop`
- Measure the duration of each session, action, task, and the run
- On cancellation, kill the running process group. The file is left untouched: the interrupted task stays `pending`
  (a stop during an `after_task` action included), and a stop during `after_run` leaves the tasks `completed`
- Never look for a settings file in the run folder: a sandbox is a file picked by name from `~/.local/milhouse/sandboxes/`
  or given with `--sandbox-settings` (ADR-032)
- Build the session flags: for `--sandbox-settings`, merge the file with the four forced sandbox keys and return
  `--permission-mode acceptEdits --settings <merged JSON>`; for `--yolo`, return
  `--dangerously-skip-permissions`

**Known limits of actions:**

- milhouse ends only the process group it started. After a SIGKILL of milhouse, an action or a Claude session can keep running,
  and one still running can write into a later run's work tree.
- Nothing stops two runs in one work tree. milhouse takes no lock, so one run's commit action can commit the other's changes.
- A commit action takes whatever is in the work tree; keeping `tasks.yaml` and the logs out of it is the action's job.
  The template and the bundled skill use `git add -A -- :/` followed by `git reset` of `MILHOUSE_TASK_FILE` and `MILHOUSE_LOG_DIR`.
- An earlier action's effects stay when a later one fails.

**Key Characteristics:**

| Characteristic | Value                                                     |
| -------------- | --------------------------------------------------------- |
| Runtime        | `asyncio`; one task at a time                             |
| Output         | None. The engine never writes to stdout or stderr         |
| Mode knowledge | None. It calls the front end it was handed                |
| Imports        | `milhouse.tasks`, `milhouse.errors`, the standard library |

### Plain Front End (milhouse.plain)

**Responsibilities:**

- Run a session with no extra Claude flags: echo the combined prompt, copy Claude's stdout to the terminal while keeping
  it for the result line; copy stderr to the terminal too. Each completed line of either stream is reported as
  `Activity` (ADR-023). The session's output is read to the end
- Before each action, print `action: <action>`; copy the action's stdout and stderr to the terminal as raw bytes and
  report each line as `Activity` (the action sees a pipe, not a terminal). Once the action has exited, its reads stop
  after 2 seconds, so a background process that still holds the pipe cannot hold the run up (ADR-023)
- Print the failed-task notice and task table when the file already holds a failed task
- Raise the refusals in a fixed order, so a refused run leaves nothing on disk: an unreadable or invalid task file
  (`invalid-task-file`), `--reset-failed` applied to the in-memory list, the failed-task check on
  that list, opening the run log (`log-unwritable`), and last saving the reset (`task-file-unwritable`, after which the
  log is closed and the run folder it made is removed, with the `logs/` folder too when the run created it and it is
  empty). A refusal never leaves a run folder: opening the log removes the folder it made when `run.jsonl` cannot be
  opened, and that cleanup also removes a `logs/` folder it made while empty. The dry run takes the same steps with the
  same `logs/` path it would use, minus the reset and opening the log. It checks that the log folder can be written
  (`log-unwritable`) without creating it, so it refuses as a real run does: a `failed` task prints the table and then
  exits 3 (`failed-tasks`) and an unwritable log folder exits 3 (`log-unwritable`). Only the plain start adds
  `failed to start loop runner:` to an invalid-file message
- Record the run (ADR-019): write the run log in `<dir>/logs/<timestamp>/` on every real run, with the ledger
  (`run.jsonl`) and a detail file per task (`task-<id>.log`) holding the lines of Claude's raw stdout plus the
  `→ action <action>` markers, the action's output, and Claude's stderr (ADR-023)
- Dry run: print the task table, then one line per action with its effective limit and where the limit came from, as
  `<label>: <first line>: <limit> (<source>)`: a `task <id> actions:` line for each task's own action first, in task
  order and list order for every task, completed ones included, then the `after_task:` and `after_run:` lines (ADR-029);
  then the sandbox settings path as `sandbox settings: <path>`, followed by `(<name>)` or `(<name>; added on a real run)` for a sandbox picked by name; never start Claude or write a file, and refuse as a
  real run would
- Dry-run warnings (ADR-034): after the action limits, `plain/dryrun_checks.py` runs six rules over the prompts and
  commands, and the dry run prints one `warning: <where>: <rule>: <text>` line for each problem, in a fixed order
  (`finish-block`, `completion-criteria`, `excluded-command-wrapped`, `inline-variable`, `task-file-mentioned`,
  `no-check`). `excluded-command-wrapped` reads the `excludedCommands` of the sandbox settings file; with no file the
  dry run prints `sandbox rules skipped: no sandbox settings file` in place of the sandbox line and skips that rule.
  A completed task is skipped. With `--strict`, any warning ends the dry run as `task-file-warnings` (exit 3) after
  everything is printed, instead of `<file> is valid`; a real run runs no rule
- Validate (ADR-036): `--validate` runs the dry run above and, when it is clean (no refusal and no warning, with or
  without `--strict`), `review.py` starts a fresh `claude --print` session held to reading tools. The prompt names the
  `milhouse-task-review` skill, the task file, and the sandbox settings file. The log header shows `none` when there is no sandbox file. milhouse prints
  `review: asking Claude to read <file> (this uses tokens)`, the reply as it came, and `review log: <path>` (when warnings stop it, `review skipped: the dry run found problems; fix them and run again`), and writes
  the reply to `<run folder>/logs/review-<timestamp>.log` (mode 600, `logs/` mode 700 when it is created). The time limit is
  10 minutes, or `--action-timeout`; the session runs on `engine/proc.py` in the dry run's async path (own process group, stopped whole on a stop or a time out, reads cut off after exit), with MCP tools denied; SIGINT, SIGTERM, and SIGHUP stop it. A skill that is not in place after the sync fails the review before it starts. Findings never change the exit code; a review that cannot finish raises
  `ReviewError` (exit 1).

**Key Characteristics:**

| Characteristic | Value                                                                           |
| -------------- | ------------------------------------------------------------------------------- |
| Used when      | A run is not full-screen: no terminal, `--plain`, or `--dry-run`                |
| Output         | Plain text on stdout and stderr                                                 |
| Imports        | `milhouse.engine`, `milhouse.record`, `milhouse.tasks`; never `milhouse.stream` |

### Stream Front End (milhouse.stream)

**Responsibilities:**

- Run a session with `--output-format stream-json --verbose`; write nothing to the terminal
- Read stdout and stderr at the same time, line by line with no length limit
- Turn `assistant` events into activity lines (text lines, and `→ <Tool> <target>` for tool use) and keep the `result`
  event's text for the outcome
- Report action output as activity lines, with a `→ action <action>` marker; an action's reads stop 2 seconds after the
  process exits, as in plain mode, while a session's are read to the end (ADR-023)
- Emit events to a `report` callback: `TaskStarted`, `Activity`, `SessionFinished`, `ResultRetried`, `ActionStarted`,
  `ActionFinished`, `TaskFinished`, `RunDone`; `ActionStarted` follows the `→ action` marker (ADR-020); a cancelled session or action
  emits none of the finished kinds. Output from `after_run` actions is reported under a stand-in task with id 0 and the
  name "after the run"; no real task has id 0
- Record the run through `milhouse.record` when the Logging setting is on: the writer creates the run folder (`0700`, files
  `0600`; when two runs start in the same second the later one gets a `-1` suffix, then `-2`, and so on, and the
  caller is not told the final folder name, a known limit), writes `run_started`, appends one ledger line per event to `run.jsonl` with gralph's key order (`ActionStarted` adds
  nothing), and appends
  activity, including the parsed `→ Tool` lines, to `task-<id>.log`

**Key Characteristics:**

| Characteristic | Value                                                                          |
| -------------- | ------------------------------------------------------------------------------ |
| Used when      | The full-screen view, through `milhouse.tui`                                   |
| Output         | Events and log files; nothing on stdout or stderr                              |
| Imports        | `milhouse.engine`, `milhouse.record`, `milhouse.tasks`; never `milhouse.plain` |

### TUI (milhouse.tui)

**Responsibilities:**

- Show one main window: a settings strip (the `Logging:` dropdown, the permissions label, and the Start button), a menu
  row of buttons with their hotkeys in the names (no footer), and three panes: tasks and actions side by side
  on top, a one-row status line, the activity pane across the full width below, then a status bar
- While a run goes, show where it is on the status line, which ticks every second (ADR-020):
  `task 2 of 5 · action 1 of 3: uv run pytest · 12.3s · run 1m 4s`, joined by ` · `: `task n of N` (N counts only the
  tasks pending at Start), the step (`session`, or `action i of n: <first line of the action>`, where n is the running
  task's own actions plus the `after_task` ones, counted from the `TaskStarted` event's task and the shared count given
  at start, ADR-029), the step's time, and `run <time>`. When the line is wider than the widget, the step text is cut
  with a trailing `…` so the timers always show. Between tasks the line is only `task n of N · run <time>`. An
  `after_run` step reads `after the run: <first line of the action>`, and on a rerun where every task was already
  completed the line is that step, its time, and `run <time>`, with no task part. `milhouse.tui.progress` builds the text
  from the run events; the line is empty before the first task starts (or the first `after_run` action) and after the
  run ends
- Give the Tasks pane a `Time` column: the running task's time counts up every second, a finished task keeps the time
  its `TaskFinished` carries, and a task that has not run this time stays blank
- Let the activity pane follow the running task: a task start moves the tasks highlight and shows only that task's
  lines, wrapped and redrawn on resize; the arrow keys can show another task's lines. The pane keeps only the last
  5,000 lines per task and drops older ones without saying so; the run log keeps every line
- Show elapsed times with `format_elapsed` (`1h 2m 3s`) in the summary pop-up, the status bar, the status line, the Time column, and the action times
- Lock the dropdowns at Start for good; while a run goes, make the Start button `Stop (^c)` and grey out Folder,
  Permissions, Reset, and Quit; at the end disable Start again and re-enable Quit (Folder, Permissions, and Reset stay off). The Actions button is not greyed out but does nothing
  while a run is going; the Tasks and Sandbox viewers open any time
- Keep the four states and what each allows: Setup (Start disabled, the reason shown), Ready, Running (settings locked,
  dialogs read-only), and Finished (a summary pop-up with the outcome and time, then, after a failed run, or one stopped with Stop or Ctrl-C, the app stays open until quit, and a run stopped by SIGTERM or SIGHUP quits it, since nobody is at the keyboard; after a clean run its focused Exit button ends milhouse)
- At launch open the folder, permissions, and actions dialogs in that order, each only when the flags and the task file
  leave it open; until Start, reopen any dialog from the menu
- Validate each answer with the functions a run uses, and keep the error in the dialog: `tasks.yaml` loads, the settings
  file loads
- Edit both action lists in one Actions dialog, "After each task" and "After the run", each action with an optional
  timeout; Add and Remove act on the list last focused, and Done with both empty is a decision that there are none
- Fill the same values the flags fill, then on Start run the usual startup checks, save the actions to `tasks.yaml` only
  if they pass, and start the engine as a worker (ADR-012)
- Turn each run event into a Textual message through the adapter, which holds only the function that posts messages, and
  let each pane update itself from those messages
- Bind Stop and Ctrl-C to cancelling the worker; show a run that ends with `RunDone` carrying `None` as done, a run the
  user stopped (the app's stop flag) as stopped, and any other error as failed; the error text of a cancelled run
  varies, so it is not matched
- Open a task file that holds failed tasks (`read_tasks`), show them with a cross, keep Start disabled with the reason
  "press r to reset", and reset them to pending (`reset_failed`) after a confirming pop-up (ADR-018)
- Open `tasks.yaml` and the chosen sandbox file in a read-only viewer from the menu
- Offer the permissions dialog as one list of radios: `Use the settings file <path>` first, only when `--sandbox-settings` was given, then every sandbox by name, then `Skip permissions (no sandbox)`. The selected file is previewed under its path. A file the run would refuse is listed with its problem in parentheses (`not valid JSON`, `sandbox is not an object`, or `cannot be read`), its preview shows the reason, and OK is off while it is selected. The list is read each time the dialog opens. The settings strip reads `Permissions: sandbox (<name>)`, `sandbox (<path>)` for `--sandbox-settings`, `skip`, or `not chosen`. Nothing is written on Start (ADR-032)
- Capture no mouse and take every action from the keyboard: `s` starts a run, Ctrl-C stops it, `q` quits, and `f`, `p`, `a`, `t`, `x` open the Folder, Permissions, and Actions dialogs and the `tasks.yaml` and sandbox file viewers; Esc cancels a dialog; the command palette is off (ADR-013)

**Key Characteristics:**

| Characteristic | Value                                                                                                 |
| -------------- | ----------------------------------------------------------------------------------------------------- |
| Library        | Textual                                                                                               |
| Runtime        | The app's own `asyncio` loop; the engine is one worker in it                                          |
| State          | The run settings, the app state, and the events seen so far                                           |
| Controls       | Keys only, no mouse, no footer, no command palette; Start becomes Stop (^c); no pause, skip, or retry |
| Imports        | `milhouse.stream`, `milhouse.record`, `milhouse.engine`, `milhouse.tasks`; never `milhouse.plain`     |

## The Front End Interface

`milhouse.engine.frontend` defines the one interface both front ends implement. The engine owns when each call happens and
what the result means; the engine, not the front end, applies each action's time limit. The front end owns how output is handled.

| Call                | Engine asks the front end to                                                     | Plain                                                                        | Stream                                                    |
| ------------------- | -------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- | --------------------------------------------------------- |
| extra session flags | Give the Claude flags that follow `--print`                                      | None                                                                         | `--output-format stream-json --verbose`                   |
| run session         | Run Claude with this argv and stdin; return the result text and the exit         | Echo, tee stdout and stderr, emit `Activity`                                 | Capture, parse, emit `Activity`                           |
| run action          | Run this action command with these `MILHOUSE_*` variables added; return the exit | Print `action: <action>`, tee output as `Activity`, and emit `ActionStarted` | Emit marker and output as `Activity`, and `ActionStarted` |
| task started        | Note that a task is starting                                                     | Nothing                                                                      | Emit `TaskStarted`                                        |
| session finished    | Note the session outcome and duration                                            | Nothing                                                                      | Emit `SessionFinished`                                    |
| result retried      | Note that a session dropped its result line and was asked once for it            | Emit `ResultRetried` to the run log                                          | Emit `ResultRetried`                                      |
| action finished     | Note an action's result, limit, and duration                                     | Emit `ActionFinished` to the run log                                         | Emit `ActionFinished`                                     |
| task finished       | Note the final state and duration                                                | Nothing                                                                      | Emit `TaskFinished`                                       |
| run done            | Note the end of the run, with its error, `result`, and `exit_code`               | Emit `RunDone` to the run log                                                | Emit `RunDone`                                            |

Both front ends start processes through `milhouse.engine.proc`, so process groups and the kill-on-cancel rule are the same
for both.

## Data Flow

### A Real Run in Plain Mode

```mermaid
%%{init: {"themeVariables": {"actorTextColor": "#000000"}}}%%
sequenceDiagram
    participant User
    participant CLI as milhouse.cli
    participant Engine as milhouse.engine
    participant Plain as milhouse.plain
    participant Tasks as milhouse.tasks
    participant Claude as claude
    participant FS as Filesystem
    User ->> CLI: milhouse -d feat --sandbox-settings sandbox.json
    CLI ->> Engine: build session flags
    CLI ->> Engine: run(tasks path, options, plain front end)
    Engine ->> FS: read tasks.yaml
    Engine ->> Tasks: parse and validate (shared, tasks)
    loop each pending task, in file order
        Engine ->> Plain: run session (argv, stdin text)
        Plain ->> Claude: start in its own process group
        Claude -->> Plain: stdout, stderr, exit
        Plain -->> Engine: result text, exit
        Engine ->> Engine: outcome rule
        opt session completed and the task has own or after_task actions
            Engine ->> Plain: run each action, one at a time, with the MILHOUSE_* variables
            Plain -->> Engine: exit
        end
        Engine ->> Tasks: save
        Tasks ->> FS: temp file, then rename
    end
    opt no task failed and the file has after_run actions
        Engine ->> Plain: run each action, one at a time
        Plain -->> Engine: exit
    end
    Engine -->> CLI: done, or the error that ended the run
    CLI ->> User: the exit code: 0, 1, 4, 129, 130, or 143
```

### A Real Run in the Full-Screen View

```mermaid
%%{init: {"themeVariables": {"actorTextColor": "#000000"}}}%%
sequenceDiagram
    participant User
    participant CLI as milhouse.cli
    participant App as milhouse.tui app
    participant Adapter as adapter
    participant Engine as milhouse.engine
    participant Stream as milhouse.stream
    participant Panes as panes
    User ->> CLI: milhouse -d .local/feat
    CLI ->> App: start with the flag values
    App ->> User: dialogs for any open step
    User ->> App: answers, then Start
    App ->> Engine: startup checks, save actions
    App ->> Engine: run as a worker, stream front end
    loop each pending task
        Engine ->> Stream: run session, actions
        Stream ->> Adapter: report(event)
        Adapter ->> Panes: Textual message
        Panes -->> User: updated tasks and times, activity, actions
        App -->> User: status line, on each event and every second
    end
    Engine ->> Stream: run done (None, or the error)
    Stream ->> Adapter: RunDone
    Adapter ->> App: message
    App ->> User: summary pop-up; Exit after a clean run, else stays open (SIGTERM or SIGHUP: quits)
    User ->> App: Stop, or Ctrl-C, while running
    App ->> Engine: cancel the worker
```

### Startup Order

Before step 1, argparse checks the command line. A flag it does not know is rejected there and exits 2. `--commit` and
`--gate-timeout` are known only to be refused: the first step after parsing prints `error: --commit: removed; a commit is
an action now: put it in shared.after_task, see the README (Migrating from commit modes and gates)` or
`error: --gate-timeout: renamed to --action-timeout` and exits 2, ahead of every other check (ADR-026). The steps below raise `MilhouseError`s, each of which exits with its own code
(ADR-025): a `UsageError` exits 2 and a `RefusedError` exits 3.

1. Check the config folder (ADR-031), before anything else a real run does, so no later refusal hides the question.
   When `~/.local/milhouse` exists, go on. When it is missing and this is a real run at a terminal (stdin and stdout are
   both terminals), print what would be created and ask `Create them? [y/N]` on stdout; only `y` or `yes` creates the
   folder (all at once: built in a staging folder and renamed into place, so it never exists without its
   `config.yaml`), after which milhouse says where it is and **exits 0 without starting the run**. Any other answer, or the
   end of input, prints `Nothing was created.` and is refused as `config-setup-missing`. With no terminal, and on a
   `--dry-run`, which never writes, it is refused as `config-setup-missing` at once and nothing is asked. A path that
   is a file or a symlink is refused as `invalid-config`, and a home milhouse cannot find or write to as `config-unwritable`.
   On a real run that goes on, milhouse then creates `sandboxes/` when it is missing and copies in each shipped sandbox file
   that is not there (a temporary file, then a link that cannot replace one; losing a race is not an error), and prints
   `Added <path>` for each. A shipped file that differs from its copy is written beside it and renamed over it, with
   `Updated <path>` and no backup; a file under any other name is never touched (ADR-037). A `sandboxes` path that is not a folder is refused as
   `invalid-config`, and a file milhouse cannot write as `config-unwritable`. A `--dry-run` writes nothing (ADR-032)
   Then milhouse syncs the bundled skills (ADR-035) in the skills folder, which is `$CLAUDE_CONFIG_DIR/skills` when that
   variable is set and not empty and `~/.claude/skills` otherwise: for each one, in sorted name order, an identical
   folder `<name>/` (files, folders, and symlinks alike) prints nothing; a missing one is copied in beside the target and renamed into place
   and prints `Added <path>`; a different one (an extra entry counts) is replaced by renaming the old folder aside, renaming the
   copy in, and removing the old one (a failed rename puts the old one back), and prints
   `Updated <path>`. A symlink or file at that name is removed, never followed, and replaced, with
   `warning: <path> was a symlink; replaced it with the bundled skill` on stderr. A skill that cannot be written prints
   `warning: skill <name>: <path>: <reason>` on stderr and the run goes on. A `--dry-run` writes nothing and prints
   `skill: <path> (added on a real run)`, `(updated on a real run)`, or `(replaces a symlink on a real run)` for each
   skill it would change; `--validate` syncs like a real run (ADR-036)
2. Resolve `--dir`: the task file is `<folder>/tasks.yaml`. A folder with no `tasks.yaml` is a usage error and exits 2.
   A `<folder>/sandbox.json` is not read; when `--dir` names a folder that holds one, milhouse prints
   `<folder>/sandbox.json is no longer read; pick a sandbox with --sandbox <name>` on stdout (ADR-032)
3. Read `config.yaml`, which never writes: a missing file, bad YAML, an unknown key, a bad value, or a prompt
   file that cannot be opened is refused as `invalid-config`. A `custom` default or a `sandbox_file` key is
   refused with a message that says to move the file into the sandboxes folder and use its name as `default`, and a
   `default` that names no sandbox is refused too, listing the names. Then, when the config has a `sandbox` section and
   no permission flag was passed, fill the permission flag from it (a sandbox name as `--sandbox`, `yolo` as `--yolo`),
   with or without `--dir`. A `--dry-run` counts a shipped name whose file is missing as there. Then resolve
   `--sandbox <name>` to the path of that file in `sandboxes/`; an unknown name is a usage error that exits 2 with
   `--sandbox: no sandbox named <name>; the sandboxes are: <a, b, c>` (`(none)` when there are none). `--sandbox` beside
   `--sandbox-settings` or `--yolo` is refused first, before the name is looked up
4. Check `--action-timeout` if passed
5. Pick the front end: full-screen when stdin and stdout are terminals, `--plain` is absent, and the run is not a
   `--dry-run`; otherwise plain
6. Check plain mode's required flag, `--dir`; a missing one exits 2. The full-screen view asks for a missing one in a dialog instead
7. Build the session flags: exactly one of a sandbox file (`--sandbox <name>` or `--sandbox-settings`) or
   `--yolo` on a real run. With none, a usage error (exit 2) reads
   `pass --sandbox <name>, --sandbox-settings <path>, or --yolo to run without a sandbox; the sandboxes are: <names>`
   (`(none)` when there are no sandboxes). A dry run needs none but still checks a sandbox file it is given. An
   unreadable or invalid file is refused with the reason `invalid-sandbox-settings`, naming the flag and the file:
   `refused: invalid-sandbox-settings: --sandbox <name>: <path>: <problem>`, or
   `refused: invalid-sandbox-settings: --sandbox-settings <path>: <problem>` for a settings file
8. Dry run, plain real run, or the full-screen view. A task file that cannot be read or parsed is refused first, as
   `invalid-task-file`. milhouse does not look at git at any step. Every refusal prints
   `error: refused: <reason>: <message>` as its first stderr line and leaves nothing changed in the run folder: no run log, and the task
   file as it was (a real run may already have added missing shipped sandbox files to `~/.local/milhouse/sandboxes/`, step 1). With `--reset-failed`, a real run sets failed tasks back to pending silently, in memory first (the view
   does that when it first reads the file, so Start is enabled), and saves the file only after every other check and the
   run log have passed; if that save fails (or, in the view, the save of edited actions does) the run is
   refused as `task-file-unwritable` and the run folder it made is removed, with
   the `logs/` folder too when the run created it and it is empty.
   milhouse writes nothing for permissions: the sandbox file is read where it is, so no restore is needed after a refused save (ADR-032).
   The dry run refuses like a real run (exit 3, including `failed-tasks` and `log-unwritable`), prints its
   warnings after the action limits, and with `--strict` refuses on a warning as `task-file-warnings` (ADR-034);
   `--reset-failed` with `--dry-run` is a usage error (exit 2, ADR-018). The view repeats steps 2 and 4 to 6 on Start with the dialogs' values; steps 1 and 3 run once, before the view opens

### Stopping

SIGINT, SIGTERM, or SIGHUP cancels the run. In the full-screen view, Stop and Ctrl-C do the same through the worker,
and the run ends with a `RunDone` error that the app shows as stopped, since it set its stop flag. The process group of
whatever is running is killed. The interrupted task is not marked failed and the file is not written, so the task is
still `pending` on the next run, even when the stop came during one of its `after_task` actions. A stop during an
`after_run` action leaves the tasks `completed`, since they were saved before it started. The run log's `run_finished`
has the result `stopped`. `milhouse` exits 130 after SIGINT, 143 after SIGTERM, and 129 after SIGHUP; the first signal
decides, and a later one changes nothing (ADR-025). The full-screen view exits with the same codes from the same table.
The app owns one `Stop`: its SIGTERM and SIGHUP handlers set the signal before it stops the run, the worker passes the
same object to the engine, and the exit code is read from it, so SIGTERM exits 143 and SIGHUP 129 whether a run is going or has
not started (a finished run keeps its own code), and Stop or Ctrl-C keeps 130. Only the first stop sets the signal, so a later signal of another kind changes nothing; it only presses Stop again. A SIGTERM or SIGHUP that stops a run also quits the view once the run has stopped, because a supervisor or a closed terminal leaves nobody to dismiss the summary. A second Stop press while the engine is still stopping sets the exit code from the
`Stop` before it closes the app, so a stopped run never exits 0.

### Exit Codes

Exit 0 also ends the config setup (startup step 1): the user answered yes, the config folder was created, and no run
started, so there is no run log.

| Code | Outcome                      | Run log `result` | Reason                                                                                                               |
| ---- | ---------------------------- | ---------------- | -------------------------------------------------------------------------------------------------------------------- |
| 0    | Completed                    | `completed`      | None                                                                                                                 |
| 1    | A task or action failed      | `failed`         | The `after_task` action's or session's own text, in `error`                                                          |
| 2    | Usage error                  | No log           | argparse's message, or the `UsageError` text                                                                         |
| 3    | Refused to start             | No log           | First stderr line `error: refused: <reason>: <message>`; nothing is printed ahead of it                              |
| 4    | An `after_run` action failed | `run_failed`     | `action "<action>" failed: <exit text>` or `action "<action>" timed out after <limit>`; every task stays `completed` |
| 129  | Stopped by SIGHUP            | `stopped`        | None                                                                                                                 |
| 130  | Stopped by SIGINT            | `stopped`        | None                                                                                                                 |
| 143  | Stopped by SIGTERM           | `stopped`        | None                                                                                                                 |

Each `MilhouseError` class carries its `exit_code`, and `milhouse.cli` maps it, so there is no scattered `return 1`. The engine
reports the same `result` and code through `run_done`, and the run log writes them as `run_finished.result` and
`run_finished.exit`. Every action writes an `action_finished` line with its result and the limit it ran under;
`run_started` records `action_timeout` when `--action-timeout` was passed. Exit 4 used to mean a failed commit (ADR-025,
amended by ADR-026).

## Error Handling

Two kinds of failure are kept apart.

**A task that fails is an outcome, not an exception.** A bad or missing result line, a non-zero exit from Claude, or a
failed or timed-out `after_task` action makes the task `failed`, with the reason in its `error` field. A session that
exits 0 without a result line is first resumed once and asked for only that line (ADR-039); the task fails only when
that follow-up fails too, with `session exited 0 but wrote no result line, even after one follow-up`. The file is
saved, the run stops, and `milhouse` exits 1. Error text keeps gralph's shape (for example
`action "<action>" failed: exit status 1` and `action "<action>" timed out after <timeout>`) without having to match it
word for word (ADR-007).

**A problem with the run itself is an exception** under `MilhouseError` in `milhouse.errors`:

| Error                 | Exit             | Raised when                                                                                                                                                                                                                                                                                                                      |
| --------------------- | ---------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `UsageError`          | 2                | A flag is missing, conflicts with another, or has a bad value (argparse's own rejections exit 2)                                                                                                                                                                                                                                 |
| `RefusedError`        | 3                | milhouse declines to start; carries a reason word (`failed-tasks`, `invalid-task-file`, `invalid-sandbox-settings`, `log-unwritable`, `task-file-unwritable`, `invalid-config`, `config-unwritable`, `config-setup-missing`)                                                                                                     |
| `FailedTasksError`    | 3                | The task file already holds a failed task; a kind of `RefusedError`                                                                                                                                                                                                                                                              |
| `TaskFileError`       | 1                | The task file cannot be read, parsed, validated (including `shared.prompt` and task names without line breaks or other control characters), or saved; at startup it is refused as `invalid-task-file`, or as `task-file-unwritable` when a save at startup fails (the `--reset-failed` reset, or the edited actions in the view) |
| `RunLogError`         | 1                | The run log cannot be written mid-run; when it cannot be opened at startup it is refused as `log-unwritable`                                                                                                                                                                                                                     |
| `RunError`            | 1                | A task failed (after its state was saved), or its state cannot be saved                                                                                                                                                                                                                                                          |
| `AfterRunFailedError` | 4                | An `after_run` action failed or timed out; the tasks stay `completed`; a kind of `RunError`                                                                                                                                                                                                                                      |
| `ReviewError`         | 1                | `--validate` could not run or finish the review: no `claude`, a failed or timed-out session, or an empty reply (ADR-036)                                                                                                                                                                                                         |
| `RunCancelledError`   | 129, 130, or 143 | The run was stopped by a signal; a kind of `RunError`, mapped through the `Stop`                                                                                                                                                                                                                                                 |

A failed task is saved as an outcome first. The engine then raises `RunError` so the run stops and the command exits 1
with `error: loop error: task <id>: <name> failed: <reason>`, as gralph does. A failed `after_run` action has no task to
fail: the engine raises `AfterRunFailedError` (exit 4) after every task is saved.

In the full-screen view the same errors are shown, not printed. A problem in a dialog stays in the dialog. A problem
found on Start (a task file that cannot be read, a log folder that cannot be written) opens an error
pop-up and the app stays Ready. A failed or stopped run arrives as `RunDone` and shows in the Finished summary with the
engine's error text. An unexpected exception in the worker shows as a failed run, and Textual restores the terminal.

`milhouse.cli` catches `MilhouseError` once, prints `error: <message>`, and exits with the error's `exit_code` (see
[Exit Codes](#exit-codes)). A flag argparse rejects at parse time (an unknown flag, say) is not an `MilhouseError`: argparse
prints its own usage error and exits 2, before any startup step. Any other exception is a bug and is left to
show its traceback. Lower-level errors are wrapped with `raise ... from ...` so the cause is kept.

## Testing

Tests are ported from gralph before the code they cover is written. There are two suites that share nothing (ADR-010).

| Layer           | Covers                                                                                                                                                                                                                          | Ported from                                                      |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Unit            | Task validation tables, the result rule, stream-json parsing, the sandbox merge, action limits and variables, run log output                                                                                                    | `task_test.go`, `internal/looper/*_test.go`, `runlog_test.go`    |
| Fake `claude`   | A Python script placed first on `PATH`, driven by the same `FAKECLAUDE_*` variables: records argv and stdin, sets output and exit code, can block; one copy per suite                                                           | `testdata/fakeclaude/main.go`                                    |
| End to end      | Runs the installed `milhouse` command as a subprocess, in a container: the loop, results, actions (with real `git commit` actions), `--dir`, dry-run, `--plain`, the run log, sandbox, SIGINT, SIGTERM, SIGHUP (ignored or not) | `tests/e2e/*_test.go`, except wizard, install-skill, skill-check |
| Golden          | The exact stdin text sent to Claude                                                                                                                                                                                             | gralph's golden assertions                                       |
| TUI unit        | Each pane and dialog under Textual's headless `run_test` and `Pilot`, fed by a fake event stream, one case per branch (ADR-011); the state rules, Start and Stop, and the dialogs' checks                                       | New                                                              |
| TUI end to end  | Four pseudo-terminal runs in the container: a happy-path run, a Stop, a SIGHUP stop, and a closed terminal with SIGHUP ignored                                                                                                  | gralph's `wizard_pty` and `wizard_signal` tests                  |
| Import boundary | `engine` imports neither front end; `plain`, `stream`, and `tui` do not import `plain`                                                                                                                                          | New                                                              |

`make test` runs ruff format and lint and mypy over `src/`, then the unit tests in parallel with `pytest-xdist` (`-n auto`). The Docker build
runs ruff, mypy, and the unit tests the same way, and nothing else. To run them one at a time, which is the way to use a debugger, use
`uv run pytest -n 0 tests/unit` (or one test file or `-k`). A `tasks.yaml` action may use `uv run pytest -n auto tests/unit`. The e2e suite runs in a container against the wheel in `dist/`: `make e2e` runs it against the wheel already
built, and `make build` builds the wheel first. The e2e suite finds `milhouse` on `PATH` and never imports from `src/`. No
real Claude and no network are needed.

## Component Interactions

| From            | To            | Protocol                           | Purpose                                  | Data Format                                |
| --------------- | ------------- | ---------------------------------- | ---------------------------------------- | ------------------------------------------ |
| `cli`           | `engine`      | Function call (awaited)            | Session flags, the run                   | Python values                              |
| `cli`           | `plain`       | Function call                      | Build the plain front end; the dry run   | Python values                              |
| `engine`        | front end     | The `FrontEnd` interface (awaited) | Run subprocesses, report progress        | Python values                              |
| `engine`        | `tasks`       | Function call                      | Parse and save the task file             | YAML text, dataclasses                     |
| front end       | `engine.proc` | Function call (awaited)            | Start a process group, kill it on cancel | argv, Unix signals                         |
| front end       | `claude`      | Subprocess, stdin, stdout, stderr  | Run a session                            | Text; stream-json on the stream path       |
| front end       | action        | Subprocess (`sh -c`), exit code    | Check, commit, or finish a run           | Shell command text, `MILHOUSE_*` variables |
| `stream`        | `report`      | Callback                           | Hand each event to a listener            | `milhouse.record.events` values            |
| `cli`           | `tui`         | Function call                      | Open the full-screen view with the flags | Python values                              |
| `tui` adapter   | panes         | Textual messages                   | Update the panes from run events         | One message type per event                 |
| `tui` app       | `engine`      | Worker (awaited), cancel           | Start a run, stop it                     | Run options, the stream front end          |
| `record.runlog` | Filesystem    | File appends                       | Write the ledger and detail files        | JSON lines; text                           |

## Boundary Definitions

The trust and process boundaries are gralph's, unchanged.

```mermaid
graph LR
    subgraph TrustZone["Trust Zone: the milhouse user"]
        MILHOUSE["milhouse process"]
        TaskFile["tasks.yaml"]
        SettingsFile["sandbox settings file"]
        Actions["action commands (sh -c)"]
    end
    subgraph External["Untrusted External"]
        Claude["claude --print"]
    end
    MILHOUSE -->|reads and writes| TaskFile
    MILHOUSE -->|reads once| SettingsFile
    MILHOUSE -->|runs| Claude
    Claude -->|result| MILHOUSE
    MILHOUSE -->|sh -c, unsandboxed, MILHOUSE_* variables| Actions
```

**Boundary Rules:**

| Boundary                         | What Crosses                     | Rules                                                                                                                                                                                                                                                                                                                                                                   |
| -------------------------------- | -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| milhouse reads the filesystem    | Task file                        | Treated as code the user chose to run (its prompts go to Claude, its `shared.after_task` and `shared.after_run` actions to `sh -c`); not sanitized                                                                                                                                                                                                                      |
| milhouse reads the filesystem    | Sandbox settings file            | Read once; only the two shipped files are written (ADR-037); a JSON object; four sandbox keys forced, the rest passed through. Comes from `~/.local/milhouse/sandboxes/` or `--sandbox-settings`, both chosen by the user; a run folder's `sandbox.json` is never read                                                                                                  |
| milhouse reads the filesystem    | Config folder                    | `~/.local/milhouse/config.yaml` and the prompt files it names, read at every start except `--version`; a key milhouse does not know is refused; never written by a read                                                                                                                                                                                                 |
| milhouse writes the filesystem   | Config folder                    | Only after a typed yes at a terminal: `~/.local/milhouse` and `~/.local` are created, the folder all at once, and an existing file is never overwritten, a file or symlink in its place never removed                                                                                                                                                                   |
| milhouse writes the filesystem   | Task state                       | Atomic: temp file, then rename                                                                                                                                                                                                                                                                                                                                          |
| milhouse writes the filesystem   | Run log                          | Both modes write `<dir>/logs/<timestamp>/`, a new folder per run: plain mode always, the TUI through its Logging setting; never on a dry run.                                                                                                                                                                                                                           |
| milhouse writes the filesystem   | Action edits from the TUI        | Only on Start, after the startup checks pass; saved atomically with the task file                                                                                                                                                                                                                                                                                       |
| milhouse writes the filesystem   | Installed skills                 | At every start but `--version`: each bundled skill folder is added or replaced in `$CLAUDE_CONFIG_DIR/skills` (else `~/.claude/skills`), a symlink or file there replaced with a warning, nothing else touched (ADR-035)                                                                                                                                                |
| milhouse starts Claude           | Combined prompt on stdin         | Fixed argv: `--print`, the front end's flags, the session flags, `--session-id <uuid4>` (`--resume <id>` for the one follow-up)                                                                                                                                                                                                                                         |
| milhouse starts an action        | `action` text from the task file | `sh -c <action>` in milhouse's working directory, unsandboxed, no stdin, with `MILHOUSE_TASK_FILE` and `MILHOUSE_LOG_DIR` (and, for a task's own and `after_task` actions, `MILHOUSE_TASK_ID` and `MILHOUSE_TASK_NAME`) set; only the exit code is used. What it does, git included, is the action's own business; milhouse never pushes, resets, or stashes on its own |
| Claude returns to milhouse       | Stdout, stderr, exit code        | Only the last result line and the exit code decide the outcome; a zero exit with no result line is resumed once and asked for it, and `wrote no result line` is the error if that fails too (ADR-039)                                                                                                                                                                   |
| milhouse and its child processes | Signals                          | Each child runs in its own process group; on cancel the group is killed                                                                                                                                                                                                                                                                                                 |
