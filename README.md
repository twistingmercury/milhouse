# Agentic Loop Runner (milhouse)

![Maturity](https://img.shields.io/badge/maturity-emerging-orange)
![Version](https://img.shields.io/github/v/tag/twistingmercury/milhouse?sort=semver)

> **Maturity Level**: Emerging - in active, initial development; expect breaking changes.</br>
> **Version**: v0.7.0
>
> *“Everything's coming up Milhouse!”*
>
> - **Emerging**: Prototype, not production-ready, expect breaking changes
> - **Basic**: Production-ready but actively evolving, expect minor version changes
> - **Mature**: Stable, battle-tested, changes are rare

---

## Full disclosure

I actually use milhouse to develop and improve milhouse. So, milhouse heavily
"eats its own dogfood" :-)

## Table of Contents

- [Install](#install)
- [Usage](#usage)
- [How it works](#how-it-works)
- [Key Considerations](#key-considerations)
- [Development Considerations](#development-considerations)
- [Versioning](#versioning)

## Install

You need [uv](https://docs.astral.sh/uv/) and the `claude` CLI on your PATH. Task review
also needs the [GitHub CLI](https://cli.github.com/) (`gh`), logged in.

```sh
uv tool install milhouse
```

To update later:

```sh
uv tool upgrade milhouse
```

Each release is also on the [releases page](https://github.com/twistingmercury/milhouse/releases)
as a wheel, and the wiki's [Install](https://github.com/twistingmercury/milhouse/wiki/Install)
page has the details. To build from source instead, see
[Contributing](https://github.com/twistingmercury/milhouse/wiki/Contributing).

## Usage

`milhouse` runs ["ralph loops"](https://ghuntley.com/loop/) with Claude Code: it works through
a `tasks.yaml` list, one fresh Claude session per task. It began as the Python port of
[gralph](https://github.com/twistingmercury/gralph) and has since evolved beyond it
([ADR-022](https://github.com/twistingmercury/milhouse/blob/develop/docs/design/02_architectural_decisions.md#adr-022-alr-has-evolved-beyond-gralph)).

Everything a user needs lives in the [wiki](https://github.com/twistingmercury/milhouse/wiki):

| To do this                                 | Read                                                                                                        |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| Install milhouse                           | [Install](https://github.com/twistingmercury/milhouse/wiki/Install)                                         |
| Make a first run                           | [Your first run](https://github.com/twistingmercury/milhouse/wiki/Your-first-run)                           |
| Write a task file                          | [Write a task file](https://github.com/twistingmercury/milhouse/wiki/Write-a-task-file)                     |
| Run commands around tasks (tests, commits) | [Actions](https://github.com/twistingmercury/milhouse/wiki/Actions)                                         |
| Have a task's work reviewed and fixed      | [Task review](https://github.com/twistingmercury/milhouse/wiki/Task-review)                                 |
| Choose what sessions may touch             | [Permissions and the sandbox](https://github.com/twistingmercury/milhouse/wiki/Permissions-and-the-sandbox) |
| Use the full-screen view                   | [Reading the screen](https://github.com/twistingmercury/milhouse/wiki/Reading-the-screen)                   |
| Script it, read the logs and exit codes    | [Plain mode and the run log](https://github.com/twistingmercury/milhouse/wiki/Plain-mode-and-the-run-log)   |
| Look up a flag, an exit code, a refusal    | [Command-line reference](https://github.com/twistingmercury/milhouse/wiki/Command-line-reference)           |
| Recover from a failed task                 | [When a task fails](https://github.com/twistingmercury/milhouse/wiki/When-a-task-fails)                     |

[CHANGELOG.md](https://github.com/twistingmercury/milhouse/blob/develop/CHANGELOG.md) records every release and every break.

## How it works

Tasks run one at a time, in file order, each in a fresh `claude --print` session. The
shared prompt and the task go to Claude on stdin. The runner owns task state: Claude
reports its outcome as one JSON line at the end of its output. When a task completes,
its own `actions` and then the file's `shared.after_task` actions run, and the task
counts as done only if every action exits zero. The file is saved after every task, and
the first failed task stops the run. After the last task, `shared.after_run` runs once.

A task that opts in with `task_review` gets a review, then a remediation of what the review
found, and a final review when the rounds run out. Findings still open at the end become
GitHub issues.

Full design: [docs/design/00_overview.md](https://github.com/twistingmercury/milhouse/blob/develop/docs/design/00_overview.md). Decisions are
recorded as ADRs in [docs/design/02_architectural_decisions.md](https://github.com/twistingmercury/milhouse/blob/develop/docs/design/02_architectural_decisions.md),
and each build plan is in [docs/plans/](https://github.com/twistingmercury/milhouse/tree/develop/docs/plans/).

## Key Considerations

- Supported platforms are Linux and macOS only.
- No automatic retries: at most one attempt per task per run. An opted-in task gets
  more than one session, since its review and remediation each run in their own. The one
  other exception is a session that exits 0 without a result line: milhouse resumes it
  once and asks for only that line.
- The first run on a machine needs a one-time setup: `milhouse` asks before creating
  `~/.local/milhouse` (its `config.yaml` and prompt files) and then stops. Without a
  terminal, or with `--dry-run`, it refuses with `config-setup-missing` and creates
  nothing, so run `milhouse` once in a terminal on any machine or CI image before scripting it.
- Claude Code is the only supported agent. It uses your installed CLI's own model and
  authentication settings; `milhouse` adds no model-selection flags.
- The task file is code: its prompts go to Claude and its actions run through `sh -c`.
  Do not run `milhouse` on a task file you do not trust.
- `milhouse` ends only what it started, takes no lock, and promises no commit per task. The
  [Actions](https://github.com/twistingmercury/milhouse/wiki/Actions) page
  lists these limits.

## Development Considerations

Requires Python >= 3.12 and [uv](https://docs.astral.sh/uv/). The e2e tests need Docker.
Contribution rules and the release process are on the
[Contributing](https://github.com/twistingmercury/milhouse/wiki/Contributing)
wiki page.

### Quick Start

```sh
uv sync
uv run milhouse -d path/to/run-folder --dry-run
```

### Testing

```sh
make test       # format, lint, and run the unit tests
make build      # build the wheel, then run the e2e tests in a container
make analyze    # format and auto-fix lint findings
make install    # install the locally built wheel as a uv tool
make uninstall  # remove it
make help       # list available targets
```

`make test` runs the unit tests in parallel with `pytest-xdist` (`-n auto`), and so does
the Docker build. To run them one at a time, which is the way to use a debugger, use
`uv run pytest -n 0 tests/unit` (or point it at one test file or use `-k`).

The e2e tests are black-box: they share nothing with the unit tests and run in a
container against the installed wheel.

### Versioning

This project follows [Semantic Versioning 2.0.0](https://semver.org/).

Version is determined from git tags:

```bash
git describe --tags --always
```
