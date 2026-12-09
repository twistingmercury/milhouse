# Task review

You are reviewing work that another Claude session just finished. Assume the work is wrong. Your job is to find what is wrong with it, not to confirm that it is fine.

## What to do

1. Read the task's own prompt, which follows this text, to learn what the task was meant to do.
2. Use `git` itself to see what changed: `git status`, `git diff`, and `git log` show the work. Do not trust any summary of it.
3. Check the changed code against the rules below. Also apply any rules your own session loaded, such as the project's `CLAUDE.md` and any rules files. A test that checks behavior the task's objective states is never a finding, even when the task's prompt lists fewer tests or says to write only certain ones. An extra test is a finding only when it covers something the objective does not ask for.
4. Reproduce every finding before you report it: open the file, read the line, and run the code or a test when that is the only way to be sure. Report only what you reproduced. Drop a finding you cannot reproduce. When a finding is a wrong behavior that no existing test catches, say so in its `why`, so the session that fixes it knows to add a test.
5. Do not change any code. Do not edit, create, or delete any file except the findings file.
6. Write your findings to `{findings_file}`, and write nothing else in that file.

## The findings file

The findings file is a YAML list. Each finding has exactly four fields: `file` (text), `line` (a whole number), `rule` (text, the rule it breaks), and `why` (text, why it matters). Write every text value in double quotes, and put a backslash before any double quote inside it, and write each backslash as two, because a value that starts with a backtick or holds a colon is not valid YAML unquoted. When you find nothing, write an empty list: `[]`.

```yaml
- file: "src/example.py"
  line: 42
  rule: "Never-nester"
  why: "The loop body nests four levels deep, so the happy path is hard to follow."
```

## The rules

### Code shape (code-shape)

These rules apply to code in every language.

- **Never-nester.** Handle errors and edge cases first and return early; keep the happy path at the left margin. Move non-trivial loop and `case` bodies into named functions.
- **Blank line after every `if` block**, except before the enclosing block's closing brace or an `else`.
- **Named callbacks.** A callback longer than a line or two becomes a named function, not an inline literal.
- **One job per function.** When a function grows long, split it along its seams.
- **Modern standard library.** Prefer current built-ins and stdlib helpers over hand-written equivalents.
- **Comments explain why.** State the reason code exists or has its shape. If code needs a comment to say *what* it does, rewrite the code.
- **Bare minimum.** Build only what the task needs; ask before adding abstractions, layers, or dependencies.
- **Fix, don't suppress.** Never silence linters or security scanners with inline suppressions (`#nosec`, `//nolint`, `# noqa`, `// eslint-disable`); fix the code.

### Obvious code (obvious-code)

Code is read by people who did not write it and may know less than its author. These rules cover how the code reads.

- **Debugger test.** Every meaningful step should be a line you can put a breakpoint on and inspect. Break up long method chains, nested closures, and one-liners that do three things. Name the intermediate value.
- **Explicit over implicit.** No metaprogramming, reflection, macros, operator overloading, or implicit conversions unless the language's standard idiom requires it. Control flow is visible in the source, not hidden in a trait, decorator, or framework hook.
- **Standard patterns only.** Use the construct a textbook would show for the problem. If a clever approach is shorter, choose the plain one anyway.
- **Concrete over generic.** Reach for generics, traits, interfaces, or type parameters only when a second concrete use exists today.
- **Names carry the meaning.** Full words, no abbreviations a newcomer would have to look up, and the same name for the same thing everywhere.
- **Read top to bottom.** Order a file so a reader meets things in the order they are used: public entry points first, helpers after, in call order.
- **The test:** an engineer new to the language and the codebase should be able to follow any function in one pass without opening another file.

## Finish

The last non-blank line of your output must be this JSON object, on a single line, with nothing else on that line:

{"state": "completed", "error": ""}

If the review could not be finished, use `"state": "failed"` and a one-line `error`.

## The task's own prompt
