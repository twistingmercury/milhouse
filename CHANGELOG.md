# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.7.0] - 2026-12-09

### Added

- A task can opt in to a review with `task_review` in `tasks.yaml`. After the
  task's session and actions pass, milhouse reviews the work, remediates the
  findings that need a change, and repeats up to the round cap. The final
  review runs only when the rounds run out with findings still open. Then
  milhouse files a GitHub issue for each finding still open. `shared.max_task_review_rounds`
  sets the cap.
  - A findings file with an unusable line number or a repeated key is
    refused.
  - A line number with a leading zero or a non-ASCII digit, and a merge key,
    are refused too. A number that cannot be read is a findings-file error,
    not a crash.
  - The review prompts are checked only when a task opts in.
  - A symlinked prompt stays a symlink when a placeholder is refreshed.
  - An issue title is always one line, and `@` mentions in finding text are
    defused so they don't ping anyone.
  - A `gh` that exits cleanly but prints no issue URL is reported as not
    filed.
  - The status line counts a reviewed task's actions per pass.
  - Review sessions get the run folder as an added directory.
  - A task remediation adds a test for each wrong behavior it fixes, even when
    the task limits which tests to write. A task review never reports a test of
    behavior the task asks for, so a later round does not remove it.
  - The review prompt asks for double-quoted text values in the findings file,
    with each backslash written as two, so a value that starts with a backtick
    or holds a regex no longer makes the file invalid YAML and fails the task.
  - Filing issues needs `gh`, installed and logged in. milhouse does not check
    for it at startup.
- A stale v0.6.x placeholder prompt in `~/.local/milhouse/prompts` is replaced
  on the next real run. A prompt you edited is never touched.

## [0.6.1] - 2026-12-02

### Added

- Releases are published to PyPI now. A version tag builds the wheel, waits
  for the owner's approval, and uploads it, so `uv tool install milhouse` and
  `uv tool upgrade milhouse` are how you install and update. A release
  candidate tag such as `v0.6.1rc1` goes to TestPyPI instead. The wheel is
  also attached to a GitHub release for the tag.
- A `LICENSE` file (MIT) and the package metadata PyPI shows: the
  description, the author, keywords, classifiers, and links to the
  repository, the wiki, and this changelog.
- `milhouse --version` prints “Everything's coming up Milhouse!” under the
  version line.

### Changed

- The bundled `milhouse-task-file` skill now saves a task file as
  `.milhouse/<name>/tasks.yaml` at the project root, one folder per task list,
  unless you name another place. It validates that folder with
  `milhouse -d .milhouse/<name> --validate`, and tells you to add `.milhouse/`
  to `.gitignore` when git does not already ignore it, since the commit
  actions would otherwise take the run folder's logs.

## [0.6.0] - 2026-11-19

### Changed

- The tool is now called `milhouse` (ADR-041). The command, the package, the
  `MILHOUSE_TASK_FILE`, `MILHOUSE_LOG_DIR`, `MILHOUSE_TASK_ID`, and
  `MILHOUSE_TASK_NAME` variables, `~/.local/milhouse`, and the bundled skills
  (`milhouse-task-file`, `milhouse-task-review`) all use the new name. It's a
  fresh install, so the old `~/.local/alr`, the old `alr-task-file` and
  `alr-task-review` skills, and the installed `alr` stay until you delete
  them. The wheel is `milhouse-<version>-py3-none-any.whl` now. Run folders
  and logs the old tool wrote (`.alr/`) stay where they are, and milhouse does
  not read them. If a task file has an action that reads an `ALR_*` variable,
  change it to the new name. The earlier entries below keep the old name.
- The GitHub repository is now `twistingmercury/milhouse` (and its wiki moved
  with it). GitHub redirects the old address.

## [0.5.6] - 2026-11-18

### Changed

- Internal cleanup of `src/alr` against the code-shape rules (issues #74 to
  #91, PR #92): deeply nested functions are flattened, `_main` and
  `_parse_task` are split into smaller steps, and definitions are ordered so
  public names come first and helpers follow in call order. No flag, message,
  exit code, run-log line, or `tasks.yaml` rule changes.

## [0.5.5] - 2026-11-17

### Fixed

- A SIGHUP, from a closed terminal or a dropped ssh session, now stops a run
  the way SIGTERM does and exits 129, so the hangup no longer leaves a task
  session running (issue #63, ADR-040). This covers a plain run, a dry run,
  `--validate`, and the full-screen view.
- A plain run that ignores SIGHUP, as a script that traps it does, no longer
  ends with a traceback and exit 120 when its terminal closes: it goes on.
- In the full-screen view a second signal of another kind no longer changes the
  exit code: the first stop decides.

### Changed

- The full-screen view quits itself after a SIGTERM or SIGHUP stops a run, as a
  second Stop press does, instead of leaving the summary open; Stop and Ctrl-C
  still leave it open.
- A SIGHUP that was ignored at start (as `nohup` leaves it) is left ignored in
  plain mode, the dry run, and `--validate`, which used to stop on it anyway.
  The view stops on SIGHUP either way.

## [0.5.4] - 2026-11-17

### Added

- A session that exits 0 without a result line is now resumed once and asked
  for only that line (issue #51, ADR-039), so a finished task is no longer
  failed over a dropped last line. Every task session also gets its own
  `--session-id` so it can be resumed, and the run log records a
  `result_retry` line saying whether the follow-up got the result line back.

### Changed

- A session that still has no result line after the follow-up now fails with
  `session exited 0 but wrote no result line, even after one follow-up`. It
  used to say `no valid result line in session output`. A non-zero exit
  fails as before, with no follow-up.

## [0.5.3] - 2026-11-17

### Changed

- Breaking: alr now owns `tight.json` and `large.json` in
  `~/.local/alr/sandboxes/` (ADR-037). On every real run it overwrites a copy
  that differs from the shipped file, with no backup, and prints
  `Updated <path>`. A copy under another name is never touched, so keep a
  tailored sandbox under its own name. `--dry-run` reports the change with
  `sandbox: <path> (updated on a real run)` and writes nothing, and
  `--validate` syncs the files like a real run.

### Fixed

- The shipped Large sandbox can now write the caches of uv, pip, npm, Go,
  Cargo, .NET, Maven, and Gradle, and reach `api.nuget.org` and
  `repo.maven.apache.org` (issue #49, ADR-037). Existing users get it through
  the sync above.
- On Claude Code 2.1.326 a sandboxed session was held for approval on every
  command that is not read-only, such as `uv run pytest` or `make test`, and a
  run cannot answer a prompt, so tasks failed (issue #68, ADR-038). alr now
  forces `sandbox.autoAllowBashIfSandboxed` on, a fourth forced key beside
  `enabled`, `allowUnsandboxedCommands`, and `failIfUnavailable`; a sandbox
  file that sets it to `false` is overridden.

## [0.5.2] - 2026-11-12

### Added

- `--validate` (ADR-036) runs everything `--dry-run` runs, then, when the dry
  run printed no warning, asks a fresh Claude Code session to read the task
  file with the `alr-task-review` skill. The session is limited to reading
  tools and its MCP tools are denied, but your usual Claude settings, hooks
  included, still load. alr prints the reply as it came (one line per
  finding, or `NO FINDINGS`) and keeps it in `logs/review-<timestamp>.log` in
  the run folder. It uses tokens, so it needs `claude` on your PATH. Like a
  real run, it syncs the bundled skills first. If the dry run found warnings,
  the review is skipped and alr prints `review skipped: the dry run found
  problems; fix them and run again`. Findings never change the exit code: it
  is the dry run's own (0, or 3 with `--strict` and a warning, in which case
  there is no review). A review that cannot run, fails, or runs past 10 minutes
  (`--action-timeout` changes that) prints `error: review: <reason>` and exits
  1. The session runs in its own process group, which alr kills when the review
  ends. SIGINT, SIGTERM, and SIGHUP stop a validate and the log says which;
  killing alr with SIGKILL leaves the session running. A sandbox file the real
  run would add is added first, as in a real run. When two reviews start in the
  same second, the second log gets a `-1` suffix
  (`review-<timestamp>-1.log`).

### Changed

- The `alr-task-file` skill now checks a file with `alr -d <run folder>
  --validate` and no longer starts its own reviewer. An older alr that does not
  know `--validate` gets `--dry-run` and the skill tells you the review did not
  run.

## [0.5.1] - 2026-11-10

### Added

- `--dry-run` now reads the prompts and commands too and prints a warning for
  each problem it finds (ADR-034): a task prompt that does not end on a
  `Finish:` block (`finish-block`), one with no `Completion criteria:`
  (`completion-criteria`), an excluded command wrapped in another command
  (`excluded-command-wrapped`), a command that sets a variable inline
  (`inline-variable`), a prompt or command that names `tasks.yaml`
  (`task-file-mentioned`), and a task with no check at all (`no-check`). When
  there is no sandbox file it prints `sandbox rules skipped: no sandbox
  settings file`. A real run is unchanged.
- `--strict` (only with `--dry-run`) turns any of those warnings into a
  refusal: exit 3, reason `task-file-warnings`.
- A second bundled skill, `alr-task-review` (ADR-033). A fresh reviewer reads a
  task file and reports problems with order, size, the sandbox, runs that would
  pass without doing the work, completion criteria, and the shared rules,
  one line each. The `alr-task-file` skill runs it before its final report and changes
  nothing because of what it finds.

### Changed

- The `alr-task-file` skill ends every task prompt with a `Finish:` block that
  names the result line, so a session is less likely to drop it (#51).
- alr keeps its two bundled skills (`alr-task-file` and `alr-task-review`) in
  sync (ADR-035). At every start it copies them into the skills folder
  (`$CLAUDE_CONFIG_DIR/skills` when that is set, else `~/.claude/skills`) and
  prints `Added <path>` or `Updated <path>` for each one it writes.
  `--dry-run` reports what it would do and writes nothing. A symlink or file
  sitting at one of those two names is replaced, with a warning. If the sync
  fails, alr warns and the run goes on.
- Breaking: `--install-skill` is gone. The sync at start replaces it.

## [0.5.0] - 2026-11-04

### Changed

- Sandboxes are files now (ADR-032). Tight and Large ship as `tight.json` and
  `large.json` in `~/.local/alr/sandboxes/`, and any `*.json` there is a
  sandbox you pick by name with `--sandbox <name>`, the config default, or the
  permissions dialog. Edit them, or add your own such as `my_sandbox.json`.
  Every real run adds a shipped file that is missing, prints `Added <path>`,
  and never overwrites a file you edited. `--dry-run` writes nothing and
  reads a missing shipped file from the package.
- Breaking: `--sandbox` takes any sandbox name, not only `tight` or `large`.
- The permissions dialog lists the sandboxes by name, with a preview of the
  selected file. Every file a run would refuse is listed with its reason in
  parentheses after the name (`not valid JSON`, `sandbox is not an object`, or
  `cannot be read`), and OK stays off while it is selected.
- The config's sandbox default now applies with or without `--dir`.
- The dry run's sandbox line is now `sandbox settings: <path> (<name>)` for a
  sandbox picked by name, and `sandbox settings: <path> (<name>; added on a real run)`
  when a real run would first add the shipped file. A file given with
  `--sandbox-settings` still prints `sandbox settings: <path>`.
- A real run with no sandbox flag and no config default now fails with
  `pass --sandbox <name>, --sandbox-settings <path>, or --yolo to run without a sandbox; the sandboxes are: <names>`.
  The error names `--sandbox <name>` and lists the sandboxes (`(none)` when
  there are none). It still exits 2.
- The run log's `run_started.sandbox_settings` holds the absolute path of the
  named file in `~/.local/alr/sandboxes/`, where it held the run folder's
  `sandbox.json` for a preset. A `--sandbox-settings` file still shows the path
  as given.
- Breaking: a plain real run of a run folder that holds only a `sandbox.json`,
  with no `--sandbox`, `--sandbox-settings`, `--yolo`, or config default, now
  exits 2 with the error above instead of running, because the file is no
  longer read. Move it into `~/.local/alr/sandboxes/` and pick it by name.
- A refused sandbox file names the flag and the file. A named sandbox reads
  `error: refused: invalid-sandbox-settings: --sandbox my_sandbox: <path>: must be a JSON object`
  and a settings file reads
  `error: refused: invalid-sandbox-settings: --sandbox-settings <path>: must be a JSON object`.
  Before, the error named only the flag.
- `custom` is a reserved name, like `yolo`. A `custom.json` in
  `~/.local/alr/sandboxes/` is not listed, and `--sandbox custom` fails with
  `--sandbox: no sandbox named custom; the sandboxes are: <names>`, because
  `default: custom` in `config.yaml` is refused as the old mode.
- The bundled `alr-task-file` skill's step 6 now covers sandboxes: how a
  session is sandboxed, how a sandbox file lets named commands out
  (`sandbox.excludedCommands` plus matching `permissions.allow` rules), how a
  prompt must tell the session to run such a command (its own Bash call,
  exactly as listed), and that writes outside the project are blocked.

### Removed

- Breaking: `custom` as the config's sandbox default and the `sandbox_file`
  key are refused as `invalid-config`; move the file into
  `~/.local/alr/sandboxes/` and use its name as `default`.
- Breaking: a run folder's `sandbox.json` is ignored, and alr no longer writes
  one. `--dir` prints `<folder>/sandbox.json is no longer read; pick a sandbox with --sandbox <name>`
  when it finds one.
- Breaking: the three switches (web, Docker, credential folders) are gone;
  edit the sandbox file instead. The `sandbox-file-unwritable` refusal went
  with them.

### Fixed

- The Large sandbox now lets a session actually run Docker (#47). Before,
  `docker` was denied because commands outside the sandbox still need a
  permission check and nobody is there to approve it, and `./build/build.sh` ran
  inside the sandbox where it couldn't reach the Docker socket. The shipped
  `large.json` now lists `docker *`, `./build/build.sh`, and
  `./build/build.sh *` as excluded commands (`sandbox.excludedCommands`) and
  allows the same three under `permissions.allow`.

## [0.4.1] - 2026-11-03

### Changed

- The build gate runs mypy over `src/` beside ruff and the unit tests. Two small
  fixes came with it: the log pane's redraw returns early when no task is
  shown, and the process helper reads asyncio's private pipe transport through
  a typed protocol.
- The e2e tests run in parallel, one worker per CPU, so `./build/build.sh` is
  faster (the e2e step went from 82 seconds to 7).
- The run summary focuses its button. After a clean run the button is Exit and
  Enter ends alr; after a failed or stopped run it is Close and the app stays
  open.

## [0.4.0] - 2026-11-03

### Added

- A config folder, `~/.local/alr`, with a `config.yaml` and the prompt files in
  `prompts/`. The first time you run alr on a machine without it, alr lists what
  it would create and asks `Create them? [y/N]`. Answer `y` and it creates the
  folder and stops, so you run alr again to start your run. Answer anything else,
  run without a terminal, or use `--dry-run`, and alr refuses with
  `config-setup-missing` and creates nothing. So a script on a machine nobody has
  set up gets that refusal, not defaults. Later runs never overwrite the files,
  and the folder is created all at once, so it never exists half made. A key alr
  does not know, a bad value, or a `version` newer than 1.x is refused as
  `invalid-config`; so is a folder alr cannot create, as `config-unwritable`.
  `config.yaml` can set a default sandbox (`tight`, `large`, `yolo`, or `custom`
  with a `sandbox_file`) under `defaults.sandbox`; the file alr ships leaves it
  out, so nothing changes until you add it. It applies only when you pass `--dir`
  and no permission flag, and the run folder has no `sandbox.json`; without
  `--dir` the permissions dialog asks, with Tight pre-selected. The order is:
  command-line flag, then the run folder, then `config.yaml`, then alr's own
  default. The prompt paths and the review cap are read and checked now but
  nothing uses them yet. (#36)

### Changed

- **Breaking:** alr refuses to start until the config folder exists. Run it once in a
  terminal and answer `y`; scripts and CI images need this one-time step, because a
  run without a terminal, and `--dry-run`, are refused with `config-setup-missing`
  (exit 3). `--version` and `--install-skill` are unaffected. The folder is created
  private to you (mode 0700), and the prompt names every folder it will create,
  `~/.local` included when it is missing. (#36)

## [0.3.0] - 2026-11-02

### Added

- A task may carry its own `actions` list. They run after that task's session
  and before `shared.after_task`, with the same entry shape, variables, and
  timeout rules. The first failure in either list fails the task. `--dry-run`
  prints them as `task <id> actions:` lines, and the progress line counts
  both lists. (#22)

### Changed

- A task with a key alr does not know is refused instead of ignored. A task has
  only `id`, `name`, `prompt`, `state`, `error`, and `actions`; a stray key
  used to be dropped on the next save, and a misspelled `actions` would have
  run the task with none of its checks.
- The bundled skill and its template write the commit as three actions, one
  command each, instead of one `&&` chain, so a failed action's reason names
  the command. The skill now says to give every command its own action.
- With a preset chosen and the run not started, the view's `x` shows the preset
  that Start will write, under a header saying so, instead of the folder's old
  `sandbox.json`. (#18)

### Fixed

- When a failed `tasks.yaml` save is followed by a failed restore of
  `sandbox.json`, the refusal now says the file could not be restored and now
  holds the preset. It keeps the `task-file-unwritable` reason. (#19)

## [0.2.0] - 2026-10-30

### Added

- `--sandbox tight|large`: sandbox sessions with a preset. It writes
  `<folder>/sandbox.json` at start, replacing any file there. Tight gives no
  network, no Docker, and hides the credential folders. Large also allows a
  fixed list of web hosts and runs `docker *` outside the sandbox. With
  `--sandbox-settings` or `--yolo` it exits 2. `--dry-run` prints the path and
  writes nothing.
- The view's permissions dialog offers Tight and Large, with switches for the
  web, Docker, and hiding credential folders, and a preview of the file. The
  settings strip reads `sandbox (tight)`, `sandbox (large)`, or
  `sandbox (tight, adjusted)`.
- The refusal reason `sandbox-file-unwritable` (exit 3), for a preset file that
  cannot be written to the run folder.

### Changed

- The permissions dialog's path field is gone. A folder's `sandbox.json` is
  offered as "Use the settings file", and a preset chosen over it replaces it
  on Start.
- **Breaking:** the bundled skill `gralph-docs-writer` is now `alr-task-file`; `--install-skill` installs it under that name and leaves an old `gralph-docs-writer` folder in `~/.claude/skills` alone, so remove that folder yourself.

## [0.1.1] - 2026-10-11

### Added

- `shared.after_task` and `shared.after_run`: lists of actions, each with
  `action` and an optional `timeout`. `after_task` runs after every task's
  session and fails the task if any action fails. `after_run` runs once at the
  end of every run that has no failed task, including a run where every task was
  already completed, so a rerun after an `after_run` failure retries it.
- Every action gets `ALR_TASK_FILE` and `ALR_LOG_DIR` (absolute paths);
  `after_task` actions also get `ALR_TASK_ID` and `ALR_TASK_NAME`.
- The full-screen view's Actions dialog (`a`) holds both lists, "After each
  task" and "After the run".
- The dry run prints an `after_task:` or `after_run:` line for each action.

### Changed

- **Breaking:** a commit is an action now. `--commit` is removed and refused
  (exit 2); put a commit action last in `shared.after_task` instead. The
  bundled skill and template show one that adds everything from the repository
  root, then unstages `tasks.yaml` and the logs with `git reset`, so a
  gitignored run folder works.
- **Breaking:** `shared.gates` is now `shared.after_task`, and a gate's `cmd` is
  now `action`. The old names are refused, naming the new ones.
- **Breaking:** `--gate-timeout` is now `--action-timeout`; the old flag is
  refused (exit 2).
- **Breaking:** exit 4 now means an `after_run` action failed (run log result
  `run_failed`); the tasks stay `completed`. It used to mean a failed commit. A
  failed or timed-out `after_task` action fails the task and exits 1.
- **Breaking:** in the run log, the event `gate_finished` is now
  `action_finished`, and the `run_started` field `gate_timeout` is now
  `action_timeout`.
- **Breaking:** a task is no longer guaranteed its own commit. `alr` does not
  look at git.
- Plain output `gate: <cmd>` is now `action: <cmd>`; the detail-log marker
  `→ gate` is now `→ action`.
- `after_run` output goes to `task-0.log`, and its `action_finished` log lines
  carry `"task": 0`.
- A per-task `after_task` or `after_run` is refused, like a per-task `gates`;
  they are set once for the whole file, under `shared`.
- An `ALR_TASK_ID` or `ALR_TASK_NAME` inherited from an outer alr no longer
  reaches `after_run` actions.
- The view's pane "Gates & commits" is now "Actions", and the `(g)ates` button is
  `(a)ctions`. The Commit dropdown is gone.

### Removed

- The detail-log marker `→ commit`.
- **Breaking:** the commit lock (`alr.lock`), the clean-tree and ignore checks,
  and the refusal reasons `dirty-tree`, `task-file-visible`,
  `log-folder-visible`, `git-error`, and `locked`.
- **Breaking:** the `commit` field of the run log's `run_started`, the result
  `commit_failed`, and the `committed` event.

## [0.1.0] - 2026-10-11

### Changed

- **Breaking:** exit codes. A stop now exits 130 (SIGINT) or 143 (SIGTERM), not
  1; a refusal to start exits 3, not 1; a usage error (a missing `--dir`,
  neither or both of `--sandbox-settings` and `--yolo`, a run folder with no
  `tasks.yaml`) exits 2; a failed commit exits 4. A failed task or gate still
  exits 1.
- **Breaking:** a refusal's first stderr line is now
  `error: refused: <reason>: <message>`, with the reason `dirty-tree`,
  `task-file-visible`, `log-folder-visible`, `failed-tasks`,
  `invalid-task-file`, `invalid-sandbox-settings`, `log-unwritable`,
  `task-file-unwritable` (a save at startup that fails: the `--reset-failed`
  reset or, in the view, the edited gates), `git-error`, or `locked` (another
  committing run holds the repository's commit lock). A refusal leaves
  nothing on disk: no run log, and the task file as it was. `--reset-failed` is
  applied in memory first and saved only after every other check and the log
  folder have passed.
- **Breaking:** `run_started.commit` in the run log is a string, `"none"`,
  `"task"`, or `"run"`, where it was a boolean.
- **Breaking:** `--commit run` saves nothing until the commit lands. If a task
  or gate fails, that task is `failed` and the others that ran are `pending`; if
  the commit fails, the last task is `failed` and the others `pending`; a stop
  leaves every task that ran `pending`. A failed or stopped `run` leaves nothing
  completed, so its leftover work can be discarded and the run repeated. The
  README no longer tells you to commit it by hand.
- **Breaking:** with `--commit task`, `completed` also means committed. A commit
  that fails (git, a hook, a missing identity) marks the task `failed` with
  `commit failed: <reason>`, leaves the work staged, and exits 4.
- **Breaking:** a task name with a line break or any other control character
  (a tab is fine) is rejected when the file loads, with an error that names the
  task id.

### Added

- Commit safety. A committing run (`--commit task` or `run`) takes an exclusive
  lock on `alr.lock` in the repository's git directory until it ends; a second
  committing run, or a dry run with a commit mode, is refused with exit 3 and
  the reason `locked`. The kernel drops the lock when alr dies, so a killed run
  leaves none stuck. The `git add` and `git commit` alr starts run in their own
  session, with no controlling terminal, so a program that prompts on `/dev/tty`
  (a signing program, say) fails instead of waiting. A program that opens a
  terminal by path, or a GUI pinentry, can still wait, and a stop still ends it.
  On Linux the kernel also sends that git SIGTERM if alr dies
  (`PR_SET_PDEATHSIG`); elsewhere a SIGKILL of alr during a commit can still let
  the commit land. Right before every `git add`, alr checks again that git
  ignores the task file and the `logs/` directory: if a task's commands made
  either visible, nothing is staged, the task is `failed` with
  `commit failed: task file visible: <path>` or `commit failed: log folder
  visible: <logs dir>`, and the run exits 4. If git cannot answer that check,
  the task fails the same way with git's message.
- `run_finished` in the run log has `result` (`completed`, `failed`,
  `commit_failed`, or `stopped`) and `exit`, the code alr returns.
- In `run` mode a task whose gates passed is logged and shown as `passed` until
  the commit lands.
- A commit failure's reason is the first line of git's output, up to 200
  characters; `task-N.log` keeps the full text.
- The full-screen view exits with the same codes as plain mode.

### Fixed

- A refused run no longer leaves anything behind. `--reset-failed` used to
  reach the disk before the later checks, so a dirty tree, a visible log folder,
  or an unwritable `logs/` left the file reset; a failed log open left an empty
  run folder; and the view saved the gates and the reset before it opened the
  log. Quitting the view before Start now leaves the file untouched too.
- `--dry-run` refuses like a real run: a task that is `failed` exits 3
  (`failed-tasks`), and with `--commit task` or `--commit run` a log folder git
  can see exits 3 (`log-folder-visible`). Its invalid-file message no longer
  carries `failed to start loop runner:`.
- The full-screen view exits 143 after SIGTERM, not 130, and a second Stop
  press while a run is stopping no longer turns the stop into exit 0.
- A stop that lands after git has already made the commit no longer undoes it:
  the tasks that commit covers are saved `completed` before the stop is
  reported, in `task` and `run` mode, so a rerun never redoes committed work.
- A stop in `run` mode before the commit lands no longer rewrites `tasks.yaml`;
  the file stays byte for byte as it was.
- A commit failure and a failed save together still exit 4, and a successful
  `run` commit whose final save fails names the commit, so a driver does not
  blindly rerun.
- A task `name` with a NUL or another control character could crash a commit;
  it is rejected when the file loads.
- The full-screen view gives `passed` rows their own symbol, returns them to
  pending when a `run` ends other than completed, and marks a task saved
  `failed` with `✖`.
- A run log that cannot be written while another error is already propagating no
  longer hides that error.
- `--dry-run` refuses an unwritable log folder like a real run: a `logs/` that
  is read-only or a regular file exits 3 (`log-unwritable`), and the dry run
  still creates nothing.
- A refused save no longer leaves a `logs/` folder that the run created. Saving
  the task file no longer overwrites, or deletes after a failed save, a
  `tasks.yaml.tmp` of your own: it writes a uniquely named temporary file and
  replaces the task file atomically.
- The full-screen view's stop state resets when a start is refused, so the next
  run's first Stop press stops it gracefully instead of exiting at once, and a
  plain failure is no longer reported as a stop.
- The full-screen view's rows follow the saved state after a stop: a task saved
  `completed` stays completed, and only rows not saved return to pending.
- A failed save after a commit that landed names the commit hash in the error
  and exits 4 in every commit mode. After a stop, that exit 4 replaces the
  stop's 130 or 143.
- Tests now pin the edges of the task name rule (`\x00`, `\x1f`, `\x7f`, `\x9f`,
  with tab, space, and `\xa0` allowed), a failing `discard()` that must not hide
  the refusal, and `--reset-failed` with no failed task leaving `tasks.yaml`
  byte for byte as it was.

## [0.0.10] - 2026-10-08

### Changed

- `--commit` takes `none`, `task`, or `run` and defaults to `none`: `task`
  commits each completed task, and `run` makes one commit after the last task.
- The full-screen view's Commit dropdown gets a `none` option and defaults to
  it, where it used to default to per task. It starts from `--commit`.
- The `run` commit subject says `alr: 1 task completed` for one task, not
  `1 tasks`.
- A committing run whose only dirt is its own log folder now says the log folder
  must be ignored, instead of that the tree is dirty.
- `--version` also shows the OS and architecture, such as
  `alr version: 0.0.9 linux/x86_64`.

### Removed

- `--commit-after-all`; use `--commit run`.
- `--commit` without a value; use `--commit task`.

### Fixed

- A stop (Ctrl-C) that landed while alr was still starting a gate, git, or
  Claude process skipped the gentle stop: only the process itself was killed,
  with SIGKILL, and its children were left running. For git this could leave a
  stale `.git/index.lock`. The whole process group is now stopped the same way
  as for any other stop, SIGTERM first for git.
- The full-screen view could raise an error from a run event delivered after
  the app had already closed its screens; such events are now ignored.
- The README's advice after a failed or stopped committing run could destroy
  the work of tasks already marked completed (stashing or deleting leftovers in
  `run` mode). It now says what is safe in each mode.

## [0.0.9] - 2026-10-08

### Changed

- Plain mode's run log now holds gate output, git output, and Claude's stderr.
  `task-N.log` gets each line as it completes. The terminal shows the same
  output as before, but a gate now sees a pipe, not a terminal, and stdout and
  stderr can interleave slightly differently. The log's format is unchanged.
  A gate or git command that leaves a background process holding its output
  no longer holds the run up beyond 2 seconds after it exits.

## [0.0.8] - 2026-10-08

### Added

- A status line in the full-screen view that ticks every second while a run
  goes, such as `task 2 of 5 · gate 1 of 3: uv run pytest · 12.3s · run 1m 4s`.
- A Time column in the Tasks pane: the running task counts up, and each
  finished task keeps its time.
- `GateStarted` and `CommitStarted` run events, which drive the status line.
  The run log ignores them.

### Changed

- `--skip-permissions` is now `--yolo`: a short, honest name for running
  sessions with no sandbox. It works as before and still wins over a folder's
  `sandbox.json`. The permissions dialog still offers "Skip permissions (no
  sandbox)", the settings strip shows `Permissions: skip`, and the run log still
  records `"permissions": "skip"`.
- `alr` no longer aims for gralph compatibility. It began as a port of gralph,
  and its flags, formats, and behavior now change as its own needs require
  (ADR-022).

### Removed

- `--skip-permissions`, with no alias; it is now an unknown-flag error. Command
  lines that use it, including gralph ones, must use `--yolo`.

## [0.0.7] - 2026-10-08

### Added

- Full-screen terminal view (Textual), now the default on a terminal. It has a
  Tasks pane, a Gates & commits pane, and a full-width Task pane that follows the
  running task. It is keyboard-only, with hotkeys in the menu names.
- Setup dialogs for the folder, permissions, and gates, and a summary pop-up
  when a run ends.
- Runs outside a git repository (no commits; the view shows a note).
- `--commit-after-all` to make one commit at the end instead of one per task.
- `--reset-failed` (and a Reset menu item in the view) to put failed tasks back
  to pending. It cannot be combined with `--dry-run`.
- `--install-skill` to copy the bundled `gralph-docs-writer` skill.
- Plain mode now writes a run log (`run.jsonl` and `task-N.log`) like the view
  does.
- Elapsed times show as hours, minutes, and seconds.

### Changed

- `--no-tui` is now `--plain`.
- Logs always go to `<dir>/logs/<timestamp>/`, in both modes. Two runs started
  in the same second get a `-1`/`-2` suffix.
- The task file is always `<dir>/tasks.yaml`; plain mode requires `-d`.
- The run events and run log writer moved into `alr.record`.
- The unit tests run in parallel with pytest-xdist (`make test` and the Docker
  build use `-n auto`); the e2e tests stay serial.

### Removed

- `-t/--tasks`.
- `--log-dir`.

### Fixed

- Racy and root-only unit tests.
- The plain-mode tee re-copying a long partial line.

## [0.0.6] - 2026-10-06

### Added

- Task file format with a required `shared` block (containing a required `prompt`
  and optional `gates`), and an ordered `tasks` array. Each task has `id`,
  `name`, `prompt`, and optional `state` (`pending`, `completed`, `failed`) and
  `error`.
- `--dir` run folder support: finds `tasks.yaml` and, if present,
  `sandbox.json`.
- `--commit` to commit each completed task after all gates pass.
- `--sandbox-settings` and `--skip-permissions` flags to control session
  permissions; `--skip-permissions` wins over a folder's `sandbox.json`.
- `--gate-timeout <duration>` to set a time limit for every gate (e.g. `90s`,
  `10m`).
- `--dry-run` validates the task file and reports each task and gate without
  starting Claude or writing files.
- Clean stop on SIGINT or SIGTERM: kills the running process group, leaves the
  task file untouched, exits 1.
- Engine infrastructure: stream-json parsing, run events, and the run log
  (internal, not yet exposed through the CLI).

### Changed

- Replaces the previous learning-project runner entirely. This is a breaking
  change from earlier `alr` versions.
- Task file format is now `shared` + `tasks` in one YAML file (no separate
  `-p/--prompt`).
- Task states are now `pending`, `completed`, `failed`. Dropped `abandoned`,
  `in_progress`, `blocked`.
- The `-d` flag now means `--dir` run folder (was `--dry-run` short form);
  use `--dry-run` instead.
- Unit tests (`make test`) and container-based e2e tests (`make build`, `make
  e2e`) are now split and share nothing.

### Removed

- `-p/--prompt` and `prompt.md`. The shared prompt moves into the task file's
  `shared.prompt` block.
- `abandoned` task state.
- `--agent` flag and Codex support. Claude Code is the only agent.
