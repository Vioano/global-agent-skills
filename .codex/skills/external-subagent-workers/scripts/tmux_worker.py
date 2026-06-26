#!/usr/bin/env python3
"""Manage visible tmux-backed external agent workers.

The tmux session is shared state: a human can attach and intervene while Codex
uses tmux capture-pane and paste-buffer to supervise the same worker.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from pathlib import Path


DEFAULT_DONE_PATTERN = r"(WORKER_DONE|Status:\s*(done|partial|blocked)|状态[:：]\s*(完成|部分|阻塞))"


def utc_stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def slug(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_.-]+", "-", value.strip()).strip("-")
    return value[:64] or "worker"


def run(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if check and proc.returncode != 0:
        raise SystemExit(
            f"Command failed ({proc.returncode}): {shlex.join(cmd)}\n"
            f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
        )
    return proc


def tmux_cmd(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return run(["tmux", *args], check=check)


def session_exists(name: str) -> bool:
    return tmux_cmd(["has-session", "-t", name], check=False).returncode == 0


def target(name: str) -> str:
    return f"{name}:0.0"


def state_base(args: argparse.Namespace) -> Path:
    return Path(args.state_dir).expanduser().resolve()


def worker_dir(args: argparse.Namespace, name: str) -> Path:
    return state_base(args) / "tmux" / name


def write_meta(path: Path, meta: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")


def read_prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return Path(args.prompt_file).read_text()
    if args.prompt:
        return args.prompt
    data = sys.stdin.read()
    if data.strip():
        return data
    raise SystemExit("Provide --prompt, --prompt-file, or stdin.")


def build_worker_command(args: argparse.Namespace) -> list[str]:
    if args.command:
        return ["/bin/zsh", "-lc", args.command]
    if args.worker == "qoder":
        cmd = ["qoderclicn"]
        if args.resume_session:
            cmd += ["--resume", args.resume_session]
        if args.model:
            cmd += ["--model", args.model]
        return cmd
    if args.worker == "pi":
        cmd = ["pi"]
        if args.provider:
            cmd += ["--provider", args.provider]
        if args.model:
            cmd += ["--model", args.model]
        if args.thinking:
            cmd += ["--thinking", args.thinking]
        if args.tools:
            cmd += ["--tools", args.tools]
        if args.pi_continue:
            cmd.append("--continue")
        if args.pi_resume:
            cmd += ["--resume", args.pi_resume]
        if args.pi_session:
            cmd += ["--session", args.pi_session]
        if args.pi_session_id:
            cmd += ["--session-id", args.pi_session_id]
        if args.no_session:
            cmd.append("--no-session")
        if args.approve:
            cmd.append("--approve")
        if args.pi_args:
            cmd.extend(args.pi_args)
        return cmd
    if args.worker == "shell":
        return [os.environ.get("SHELL", "/bin/zsh"), "-l"]
    raise SystemExit(f"Unsupported worker: {args.worker}")


def cmd_start(args: argparse.Namespace) -> None:
    name = slug(args.name)
    cwd = Path(args.cwd).expanduser().resolve()
    base = worker_dir(args, name)
    base.mkdir(parents=True, exist_ok=True)
    log_path = base / "pane.log"
    command = build_worker_command(args)

    if session_exists(name):
        if not args.reuse:
            raise SystemExit(f"tmux session already exists: {name}")
    else:
        tmux_cmd(["new-session", "-d", "-s", name, "-c", str(cwd), shlex.join(command)])
        # Log every pane write. The log is not perfect for full-screen TUIs, but
        # it gives Codex a durable audit trail in addition to capture-pane.
        tmux_cmd(["pipe-pane", "-o", "-t", target(name), f"cat >> {shlex.quote(str(log_path))}"])

    meta = {
        "name": name,
        "worker": args.worker,
        "cwd": str(cwd),
        "command": command,
        "model": args.model,
        "resume_session": args.resume_session,
        "tmux_target": target(name),
        "log_path": str(log_path),
        "attach_command": f"tmux attach -t {name}",
        "created_at": utc_stamp(),
    }
    write_meta(base / "meta.json", meta)
    print(json.dumps(meta, indent=2, ensure_ascii=False))


def paste_prompt(name: str, prompt: str) -> None:
    with tempfile.NamedTemporaryFile("w", delete=False) as tmp:
        tmp.write(prompt)
        tmp_path = tmp.name
    buffer_name = f"extw-{name}-{int(time.time())}"
    try:
        tmux_cmd(["load-buffer", "-b", buffer_name, tmp_path])
        tmux_cmd(["paste-buffer", "-d", "-b", buffer_name, "-t", target(name)])
        tmux_cmd(["send-keys", "-t", target(name), "Enter"])
    finally:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass


def cmd_send(args: argparse.Namespace) -> None:
    name = slug(args.name)
    if not session_exists(name):
        raise SystemExit(f"No tmux session: {name}")
    prompt = read_prompt(args)
    base = worker_dir(args, name)
    base.mkdir(parents=True, exist_ok=True)
    with (base / "prompts.md").open("a") as fh:
        fh.write(f"\n\n## {utc_stamp()}\n\n```text\n{prompt}\n```\n")
    paste_prompt(name, prompt)
    print(json.dumps({"sent": True, "name": name, "target": target(name)}, indent=2))


def capture_text(name: str, lines: int) -> str:
    proc = tmux_cmd(["capture-pane", "-p", "-S", f"-{lines}", "-t", target(name)], check=False)
    if proc.returncode != 0:
        return proc.stdout + proc.stderr
    return proc.stdout


def guess_state(text: str) -> str:
    lowered = text.lower()
    if "no server running" in lowered or "can't find" in lowered:
        return "missing"
    if re.search(DEFAULT_DONE_PATTERN, text, re.IGNORECASE):
        return "done_signal"
    if "type your message" in lowered or "ready" in lowered or re.search(r"\n\s*>\s*$", text):
        return "idle_or_waiting"
    if "permission" in lowered and ("allow" in lowered or "approve" in lowered):
        return "needs_input"
    return "busy_or_unknown"


def cmd_capture(args: argparse.Namespace) -> None:
    name = slug(args.name)
    text = capture_text(name, args.lines)
    if args.raw:
        print(text, end="")
        return
    out = {"name": name, "state_guess": guess_state(text), "capture": text}
    print(json.dumps(out, indent=2, ensure_ascii=False))


def cmd_status(args: argparse.Namespace) -> None:
    name = slug(args.name)
    exists = session_exists(name)
    pane_info = ""
    if exists:
        pane_info = tmux_cmd(
            [
                "display-message",
                "-p",
                "-t",
                target(name),
                "#{pane_current_command}\t#{pane_dead}\t#{pane_pid}",
            ],
            check=False,
        ).stdout.strip()
    text = capture_text(name, args.lines) if exists else ""
    meta_path = worker_dir(args, name) / "meta.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
    print(
        json.dumps(
            {
                "name": name,
                "exists": exists,
                "state_guess": guess_state(text) if exists else "missing",
                "pane_info": pane_info,
                "attach_command": f"tmux attach -t {name}",
                "meta": meta,
                "capture_tail": text,
            },
            indent=2,
            ensure_ascii=False,
        )
    )


def cmd_wait(args: argparse.Namespace) -> None:
    name = slug(args.name)
    pattern = re.compile(args.pattern, re.IGNORECASE | re.MULTILINE)
    deadline = time.time() + args.timeout
    last_text = ""
    while time.time() < deadline:
        if not session_exists(name):
            raise SystemExit(f"No tmux session: {name}")
        last_text = capture_text(name, args.lines)
        if pattern.search(last_text):
            print(json.dumps({"name": name, "matched": True, "state_guess": guess_state(last_text)}, indent=2))
            return
        time.sleep(args.interval)
    print(
        json.dumps(
            {
                "name": name,
                "matched": False,
                "state_guess": guess_state(last_text),
                "capture_tail": last_text,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    raise SystemExit(124)


def cmd_list(args: argparse.Namespace) -> None:
    proc = tmux_cmd(["list-sessions", "-F", "#{session_name}\t#{session_windows}\t#{session_attached}"], check=False)
    sessions = []
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                sessions.append({"name": parts[0], "windows": parts[1], "attached": parts[2]})
    print(json.dumps({"sessions": sessions}, indent=2, ensure_ascii=False))


def cmd_kill(args: argparse.Namespace) -> None:
    name = slug(args.name)
    tmux_cmd(["kill-session", "-t", name], check=False)
    print(json.dumps({"killed": name}, indent=2))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Visible tmux worker controller for external agent CLIs.")
    parser.add_argument("--state-dir", default="work/external-workers", help="State/log directory.")
    sub = parser.add_subparsers(dest="command_name", required=True)

    start = sub.add_parser("start", help="Start or reuse a tmux worker session.")
    start.add_argument("--name", required=True)
    start.add_argument("--worker", choices=["qoder", "pi", "shell"], default="qoder")
    start.add_argument("--cwd", default=".")
    start.add_argument("--provider", help="Provider for CLIs that support it, such as pi.")
    start.add_argument("--model")
    start.add_argument("--thinking", help="Thinking level for CLIs that support it, such as pi.")
    start.add_argument("--tools", help="Tool allowlist for CLIs that support it, such as pi.")
    start.add_argument("--resume-session", help="Qoder session id to resume in interactive mode.")
    start.add_argument("--pi-continue", action="store_true", help="Start pi with --continue.")
    start.add_argument("--pi-resume", help="Start pi with --resume <id/path>.")
    start.add_argument("--pi-session", help="Start pi with --session <path|id>.")
    start.add_argument("--pi-session-id", help="Start pi with --session-id <id>.")
    start.add_argument("--no-session", action="store_true", help="Start pi with --no-session.")
    start.add_argument("--approve", action="store_true", help="Start pi with --approve.")
    start.add_argument("--command", help="Custom shell command for the tmux session.")
    start.add_argument("--pi-args", nargs=argparse.REMAINDER, help="Arguments passed after pi.")
    start.add_argument("--reuse", action="store_true")
    start.set_defaults(func=cmd_start)

    send = sub.add_parser("send", help="Paste a prompt into a tmux worker and press Enter.")
    send.add_argument("--name", required=True)
    send.add_argument("--prompt")
    send.add_argument("--prompt-file")
    send.set_defaults(func=cmd_send)

    cap = sub.add_parser("capture", help="Capture recent pane contents.")
    cap.add_argument("--name", required=True)
    cap.add_argument("--lines", type=int, default=120)
    cap.add_argument("--raw", action="store_true")
    cap.set_defaults(func=cmd_capture)

    status = sub.add_parser("status", help="Show worker state and recent pane contents.")
    status.add_argument("--name", required=True)
    status.add_argument("--lines", type=int, default=80)
    status.set_defaults(func=cmd_status)

    wait = sub.add_parser("wait", help="Wait until recent pane contents match a completion pattern.")
    wait.add_argument("--name", required=True)
    wait.add_argument("--pattern", default=DEFAULT_DONE_PATTERN)
    wait.add_argument("--timeout", type=float, default=300)
    wait.add_argument("--interval", type=float, default=2)
    wait.add_argument("--lines", type=int, default=200)
    wait.set_defaults(func=cmd_wait)

    ls = sub.add_parser("list", help="List tmux sessions.")
    ls.set_defaults(func=cmd_list)

    kill = sub.add_parser("kill", help="Kill a tmux worker session.")
    kill.add_argument("--name", required=True)
    kill.set_defaults(func=cmd_kill)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
