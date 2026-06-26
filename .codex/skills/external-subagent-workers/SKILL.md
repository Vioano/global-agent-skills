---
name: external-subagent-workers
description: Delegate simple, repetitive, low-risk coding or analysis work to external CLI subagent workers such as Qoder CLI CN (`qoderclicn`) or Pi/DeepSeek (`pi`). Use when the user asks to use Qoder, Pi, cheap models, external workers, subagents, worker pools, session resume, parallel git branches/worktrees, or to offload mechanical tasks while Codex supervises, verifies, and summarizes.
---

# External Subagent Workers

## Core Model

Treat external CLIs as supervised workers, not as final authorities. Codex remains the orchestrator: define the task, choose the worker/model, monitor completion, resume when needed, inspect actual file changes, run verification, and summarize to the user.

Prefer one of two operating modes:

- **Headless JSON mode** for fast, auditable one-shot jobs and resume loops.
- **Visible tmux mode** when the user wants to watch, intervene, or share control. tmux is the shared source of truth: the user can `tmux attach`, while Codex uses `capture-pane`, `paste-buffer`, and pane logs to see and steer the same agent.

Use this skill mainly for cheap-model work:

- repetitive refactors, migrations, renames, boilerplate, doc/test drafting
- broad codebase search and first-pass summaries
- low-risk bug reproduction or log triage
- parallel exploration across independent git worktrees

Avoid external workers for secrets, credentials, destructive operations, architecture decisions that require high confidence, or final code-review signoff. Verify their outputs yourself.

## Related Open-Source Patterns

GitHub projects with similar architecture validate the tmux/shared-session design:

- AWS CLI Agent Orchestrator (CAO): supervisor-worker orchestration where each real CLI agent runs in an isolated tmux session and humans can attach.
- Agent of Empires (AoE): TUI/web dashboard for many coding-agent sessions, with tmux sessions, git worktrees, status detection, session resume, and notifications.
- Bosun: tmux-native session manager that treats tmux as the source of truth and previews/controls agent terminals.
- claude-tmux-orchestration and tmux-orchestrator variants: lightweight tmux worker sessions, heartbeat/completion files, and file-based coordination.

Do not install these by default. Use the local lightweight scripts first; consider CAO/AoE/Bosun only if the user wants a full dashboard or MCP orchestration layer.

## Worker Commands

For Qoder CLI CN, prefer JSON mode:

```bash
qoderclicn -p "<prompt>" -o json --cwd "<workdir>"
```

Useful options:

```bash
qoderclicn --list-models
qoderclicn --list-sessions
qoderclicn --resume "<session-id>" -p "<follow-up>" -o json --cwd "<workdir>"
qoderclicn -p "<prompt>" -o json --cwd "<workdir>" --model "<model>"
qoderclicn -p "<prompt>" -o json --cwd "<workdir>" --max-output-tokens 2000
```

For Pi/DeepSeek, the user says `pi` starts a DeepSeek-backed agent. First inspect the installed CLI because flags may differ:

```bash
command -v pi
pi --help || pi -h || true
```

If Pi supports non-interactive or JSON output, use that. If it is interactive-only, run it under a transcript (`script -q -F ...`) or a PTY and require it to write progress/report files. Do not invent unsupported Pi flags.

Observed Pi options include `--print/-p`, `--mode text|json|rpc`, `--continue`, `--resume`, `--session`, `--session-id`, `--provider`, `--model`, `--thinking`, `--tools`, and `--name`. Useful patterns:

```bash
# Headless Pi with JSON output
pi --provider deepseek --model "<model-id>" --mode json -p "<prompt>"

# Continue previous Pi session
pi --continue "<follow-up prompt>"

# Use a specific Pi session
pi --session "<path-or-partial-id>" "<follow-up prompt>"

# Read-only cheap review
pi --tools read,grep,find,ls -p "Review this code and report findings only."
```

Use `scripts/external_worker.py` when you want a small local wrapper for Qoder runs, registry entries, raw JSON capture, and resume:

```bash
~/.codex/skills/external-subagent-workers/scripts/external_worker.py \
  --state-dir work/external-workers \
  run --name qoder-scan --cwd "$PWD" \
  --prompt "Inspect the test structure and report only. Do not edit files."

~/.codex/skills/external-subagent-workers/scripts/external_worker.py \
  --state-dir work/external-workers \
  resume --run-id "<recorded-run-id>" --cwd "$PWD" \
  --prompt "Continue from the last reported remaining item. Do not repeat completed work."
```

## Visible tmux Mode

Use visible tmux mode when the user wants to see and interrupt the agent. This gives both parties access to the same process:

- User watches/intervenes with `tmux attach -t <worker-name>` and detaches with `Ctrl+b`, then `d`.
- Codex reads with `tmux capture-pane` or `scripts/tmux_worker.py capture/status`.
- Codex sends prompts with `tmux paste-buffer` via `scripts/tmux_worker.py send`.
- Pane output is logged to `work/external-workers/tmux/<worker-name>/pane.log`.

Start a visible Qoder worker:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py \
  --state-dir work/external-workers \
  start --name qoder-scan --worker qoder --cwd "$PWD"
```

Start a visible Qoder resume session:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py \
  --state-dir work/external-workers \
  start --name qoder-scan --worker qoder --cwd "$PWD" \
  --resume-session "<qoder-session-id>"
```

Start Pi/DeepSeek visibly after inspecting its CLI:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py \
  --state-dir work/external-workers \
  start --name pi-scan --worker pi --cwd "$PWD" \
  --provider deepseek --model "<model-id>"
```

Start a visible Pi continuation/session:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py \
  --state-dir work/external-workers \
  start --name pi-scan --worker pi --cwd "$PWD" \
  --provider deepseek --model "<model-id>" \
  --pi-session "<path-or-id>"
```

Send a task:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py \
  --state-dir work/external-workers \
  send --name qoder-scan --prompt "<bounded task prompt>"
```

Inspect and wait:

```bash
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py status --name qoder-scan
~/.codex/skills/external-subagent-workers/scripts/tmux_worker.py wait --name qoder-scan --timeout 600
```

For reliable completion notification in visible mode, include a sentinel in the worker prompt:

```text
When your final answer is complete, end with exactly:
WORKER_DONE:<worker-name>
```

The sentinel is the notification mechanism. If no sentinel appears, use pane status heuristics and the worker's visible prompt, but treat completion as less certain.

## Prompt Contract

Give every worker a bounded contract. Include:

- role: "You are an external worker; Codex will supervise and verify."
- exact repository/worktree path and branch
- task scope and non-goals
- allowed commands and whether edits are allowed
- files/directories that are in or out of scope
- progress/report file paths when useful
- visible-mode completion sentinel (`WORKER_DONE:<worker-name>`) when running in tmux
- stop conditions and escalation rules
- required final report format

Template:

```text
You are an external CLI worker supervised by Codex.

Workspace: <absolute path>
Branch/worktree: <branch or none>
Task: <specific bounded task>
Allowed changes: <none | specific files/directories>
Allowed commands: <read-only | tests | formatter | explicit list>
Do not: <secrets/destructive actions/out-of-scope files>

If the task is large, write progress to:
work/external-workers/<worker-name>/progress.md

When finished, report:
1. Status: done | partial | blocked
2. Commands run
3. Files inspected
4. Files changed
5. Tests/checks run and results
6. Remaining risks or questions
7. Suggested next prompt if continuation is needed

End with:
WORKER_DONE:<worker-name>
```

For mechanical loops, ask for machine-readable sections and short summaries. Do not ask for long prose unless the user needs it.

## Monitoring And Notification

For headless runs, the notification mechanism is process completion plus JSON output:

1. Start the worker process.
2. Poll/wait for the process.
3. When it exits, parse JSON stdout.
4. Extract `session_id`, `result`, `is_error`, and any worker report.
5. Inspect actual repository state (`git status`, `git diff`, relevant files).
6. Run verification appropriate to the task.

While a worker is running, it is "thinking/working" if the process is still alive. It has returned a complete result only after the process exits and JSON/transcript is captured.

For long jobs, require a progress file and tail it:

```bash
tail -f work/external-workers/<worker-name>/progress.md
```

For visible demos, use Ghostty only as presentation. If Codex also needs reliable state, run the visible session with `script` so output is recorded.

For visible tmux workers, the notification mechanism is:

1. `tmux_worker.py status` to inspect recent pane content and current pane command.
2. `tmux_worker.py wait --pattern ...` to wait for the completion sentinel or `Status: done|partial|blocked`.
3. `tmux_worker.py capture --raw` to inspect exact recent terminal output.
4. Git diff/tests to verify actual side effects.

If the user has intervened in the tmux pane, capture the pane before sending more input. Do not type over an active human interaction.

## Resume Loop

Save every worker's `session_id`, prompt, cwd, model, branch, and result path. Continue work with:

```bash
qoderclicn --resume "<session-id>" -p "<continuation prompt>" -o json --cwd "<same workdir>"
```

Continuation prompts should be explicit:

```text
Continue the previous task. Do not repeat completed work.
Start from the last reported remaining item:
<paste concise prior report>

Before editing, inspect current git diff and current file contents.
Stop and report if the repository state has changed unexpectedly.
```

Use a prompt loop:

1. Assign a bounded task.
2. Wait for completion.
3. Read report and verify.
4. If partial, send one targeted resume prompt.
5. Stop after repeated blockers or unclear state and escalate to the user.

Do not let an external worker endlessly self-direct.

## Git Worktree Parallelism

For parallel development, isolate workers by git worktree and branch. Do not assign two editing workers to the same branch/worktree unless their file scopes are disjoint and verified.

Typical setup:

```bash
git status --short
git worktree add ../repo-qoder-tests -b worker/qoder-tests
git worktree add ../repo-pi-docs -b worker/pi-docs
```

Then run workers with separate cwd values:

```bash
qoderclicn -p "<tests task>" -o json --cwd "$(pwd)/../repo-qoder-tests"
pi <...> # only after inspecting supported Pi invocation
```

Track each worker:

- worker name
- CLI (`qoderclicn`, `pi`, built-in subagent)
- model
- worktree path
- branch
- session id
- status: running | done | partial | blocked | abandoned
- changed files
- verification commands

After workers finish, Codex must review diffs from each worktree, run tests, resolve conflicts, and decide what to merge. Never treat a worker's "done" as sufficient.

## Combining With Built-In Subagents

Use built-in subagents for higher-trust reasoning, review, architecture, and independent validation. Use external Qoder/Pi workers for cheaper first-pass execution or repetitive work. A good pattern is:

1. External worker drafts or migrates.
2. Codex inspects and tests.
3. Built-in subagent reviews high-risk diff if needed.
4. Codex applies final fixes and reports to the user.

## Failure Handling

If a worker hangs, times out, returns malformed output, modifies unexpected files, or cannot explain its changes:

- stop/resume with a narrower prompt once
- inspect `git diff` and filesystem state yourself
- revert only changes made by that worker if safe and user-approved when needed
- preserve logs and reports for diagnosis
- report uncertainty clearly to the user

If the user asks for visible operation, slow down and wait between prompts. Do not race ahead while a TUI worker is still responding.
