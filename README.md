# global-agent-skills

Global AI agent skills synced from local machine. Contains skills for three platforms:

| Directory | Source | Platform |
|---|---|---|
| `.codex/skills/` | `~/.codex/skills/` | [OpenAI Codex CLI](https://github.com/openai/codex) |
| `.agents/skills/` | `~/.agents/skills/` | Antigravity / Gemini agents |
| `.claude/skills/` | `~/.claude/skills/` | Claude Code |

> **Note**: This repo is auto-synced via `sync-global-skills.sh`. Codex built-in skills (`.system/`) and Python virtual environments (`.venv/`) are excluded.

## Usage

```bash
# Sync and push
./sync-global-skills.sh

# Dry-run (preview only)
./sync-global-skills.sh --dry-run

# Custom commit message
./sync-global-skills.sh -m "added new skill"
```

## Project-specific skills

Project-specific agent skills for the myLectures video production project are in a separate repo: [myLectures-agents](https://github.com/Vioano/myLectures-agents).
