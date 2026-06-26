#!/usr/bin/env python3
"""Small wrapper for Qoder CLI worker runs and resume tracking."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def slugify(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9_.-]+", "-", value.strip()).strip("-")
    return value[:48] or "worker"


def now_id() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def load_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text()
    if args.prompt:
        return args.prompt
    data = sys.stdin.read()
    if not data.strip():
        raise SystemExit("Provide --prompt, --prompt-file, or stdin prompt text.")
    return data


def registry_path(base: Path) -> Path:
    return base / "registry.json"


def load_registry(base: Path) -> dict:
    path = registry_path(base)
    if path.exists():
        return json.loads(path.read_text())
    return {"runs": []}


def save_registry(base: Path, registry: dict) -> None:
    base.mkdir(parents=True, exist_ok=True)
    registry_path(base).write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n")


def run_command(cmd: list[str], cwd: Path | None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, text=True, capture_output=True)


def parse_json_stdout(stdout: str) -> dict | None:
    text = stdout.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def run_qoder(args: argparse.Namespace, resume_session: str | None = None) -> dict:
    prompt = load_prompt(args)
    cwd = Path(args.cwd).expanduser().resolve() if args.cwd else Path.cwd()
    base = Path(args.state_dir).expanduser().resolve()
    run_name = slugify(args.name or ("resume" if resume_session else "qoder"))
    run_id = f"{now_id()}-{run_name}"
    run_dir = base / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    cmd = ["qoderclicn"]
    if resume_session:
        cmd += ["--resume", resume_session]
    cmd += ["-p", prompt, "-o", "json", "--cwd", str(cwd)]
    if args.model:
        cmd += ["--model", args.model]
    if args.max_output_tokens:
        cmd += ["--max-output-tokens", str(args.max_output_tokens)]
    if args.permission_mode:
        cmd += ["--permission-mode", args.permission_mode]

    (run_dir / "prompt.txt").write_text(prompt)
    (run_dir / "command.json").write_text(json.dumps(cmd, indent=2, ensure_ascii=False) + "\n")

    completed = run_command(cmd, cwd=None)
    (run_dir / "stdout.txt").write_text(completed.stdout)
    (run_dir / "stderr.txt").write_text(completed.stderr)

    parsed = parse_json_stdout(completed.stdout)
    if parsed is not None:
        (run_dir / "result.json").write_text(json.dumps(parsed, indent=2, ensure_ascii=False) + "\n")

    entry = {
        "run_id": run_id,
        "worker": "qoder",
        "name": args.name or run_name,
        "cwd": str(cwd),
        "model": args.model,
        "returncode": completed.returncode,
        "session_id": parsed.get("session_id") if isinstance(parsed, dict) else resume_session,
        "is_error": parsed.get("is_error") if isinstance(parsed, dict) else None,
        "result_path": str(run_dir / ("result.json" if parsed is not None else "stdout.txt")),
        "created_at": now_id(),
    }

    registry = load_registry(base)
    registry["runs"].append(entry)
    save_registry(base, registry)
    print(json.dumps(entry, indent=2, ensure_ascii=False))
    return entry


def cmd_run(args: argparse.Namespace) -> None:
    if args.worker != "qoder":
        raise SystemExit("Only qoder is implemented. Inspect Pi CLI flags before adding it.")
    run_qoder(args)


def cmd_resume(args: argparse.Namespace) -> None:
    if args.worker != "qoder":
        raise SystemExit("Only qoder resume is implemented. Inspect Pi CLI flags before adding it.")
    session_id = args.session_id
    if not session_id and args.run_id:
        registry = load_registry(Path(args.state_dir).expanduser().resolve())
        matches = [run for run in registry.get("runs", []) if run.get("run_id") == args.run_id]
        if not matches:
            raise SystemExit(f"No run_id found: {args.run_id}")
        session_id = matches[-1].get("session_id")
    if not session_id:
        raise SystemExit("Provide --session-id or --run-id with a recorded session_id.")
    run_qoder(args, resume_session=session_id)


def cmd_list(args: argparse.Namespace) -> None:
    registry = load_registry(Path(args.state_dir).expanduser().resolve())
    print(json.dumps(registry, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run and track external Qoder workers.")
    parser.add_argument("--state-dir", default="work/external-workers", help="Registry/output directory.")
    sub = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--worker", default="qoder", choices=["qoder"], help="External worker CLI.")
    common.add_argument("--name", help="Human-readable worker name.")
    common.add_argument("--cwd", default=".", help="Worker cwd.")
    common.add_argument("--prompt", help="Prompt text.")
    common.add_argument("--prompt-file", help="Prompt file.")
    common.add_argument("--model", help="Qoder model name.")
    common.add_argument("--max-output-tokens", type=int, help="Qoder max output tokens.")
    common.add_argument("--permission-mode", help="Qoder permission mode.")

    run_p = sub.add_parser("run", parents=[common], help="Start a new Qoder worker.")
    run_p.set_defaults(func=cmd_run)

    resume_p = sub.add_parser("resume", parents=[common], help="Resume an existing Qoder session.")
    resume_p.add_argument("--session-id", help="Qoder session id.")
    resume_p.add_argument("--run-id", help="Recorded run id to resume.")
    resume_p.set_defaults(func=cmd_resume)

    list_p = sub.add_parser("list", help="Print registry.")
    list_p.set_defaults(func=cmd_list)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
