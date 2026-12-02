"""Antigravity CLI status line: a compact two-line HUD."""

import json
import re
import sys
from pathlib import Path
from subprocess import TimeoutExpired, run

RESET, GRAY, RED, GREEN, YELLOW, MAGENTA, CYAN = (
    f"\033[{c}m" for c in (0, 90, 31, 32, 33, 35, 36)
)
ANSI = re.compile(r"\033\[[0-9;]*m")
DOT = f" {GRAY}·{RESET} "
BAR = f" {GRAY}|{RESET} "
GIT_STATUS = ["--no-optional-locks", "status", "--porcelain=v2", "-b", "-uno"]


def paint(color: str, text: str) -> str:
    return f"{color}{text}{RESET}"


def width_of(text: str) -> int:
    return len(ANSI.sub("", text))


def tokens(n: float) -> str:
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e3:
        return f"{n / 1e3:.1f}k"
    return str(int(n))


def git(vcs: dict, cwd: str) -> tuple[str, bool]:
    if vcs.get("branch"):
        return vcs["branch"], bool(vcs.get("dirty"))
    if not cwd or vcs.get("type") not in (None, "git"):
        return "", False
    cmd = ["git", "-C", cwd, *GIT_STATUS]
    try:
        out = run(cmd, capture_output=True, text=True, timeout=0.4, check=False).stdout
    except (OSError, TimeoutExpired):
        return "", False
    lines = out.splitlines()
    branch = next(
        (line[14:] for line in lines if line.startswith("# branch.head ")), ""
    )
    return branch, any(not line.startswith("#") for line in lines)


def context(ctx: dict) -> str:
    pct = ctx.get("used_percentage") or 0
    if not pct:
        return paint(GRAY, "Ctx: 0")
    win = ctx.get("context_window_size") or 0
    color = RED if pct >= 90 else YELLOW if pct >= 60 else GRAY
    return paint(
        color, f"Ctx: {tokens(pct * win / 100)}" if win else f"Ctx: {pct:.1f}%"
    )


def is_five_hour(name: str, reset: float | None) -> bool:
    return "5h" in name.lower() or (reset is not None and reset <= 5 * 3600 + 60)


def quota(buckets: dict) -> str:
    """The most-used 5h bucket, else the most-used bucket of any length."""
    live = [
        (b["remaining_fraction"], name, b.get("reset_in_seconds"))
        for name, b in buckets.items()
        if not b.get("disabled") and b.get("remaining_fraction") is not None
    ]
    if not live:
        return ""
    five = [q for q in live if is_five_hour(q[1], q[2])]
    frac, name, reset = min(five or live)
    if five:
        label = "5h"
    elif "week" in name.lower() or "7d" in name.lower() or (reset or 0) > 86400:
        label = "7d"
    else:
        label = "quota"
    used = min(100.0, max(0.0, (1 - frac) * 100))
    color = RED if used >= 80 else YELLOW if used >= 25 else GREEN
    return paint(color, f"{label}: {used:.1f}%")


def build(data: dict) -> str:
    width = data.get("terminal_width") or 120
    ws = data.get("workspace") or {}
    cwd = ws.get("current_dir") or data.get("cwd") or ""
    branch, dirty = git(data.get("vcs") or {}, cwd)

    top = [
        branch
        and paint(MAGENTA, f" {branch}") + (paint(YELLOW, "*") if dirty else ""),
        (model := (data.get("model") or {}).get("display_name"))
        and paint(CYAN, f"Model: {model}"),
        context(data.get("context_window") or {}),
        quota(data.get("quota") or {}),
    ]
    top = [p for p in top if p]
    while len(top) > 2 and width_of(BAR.join(top)) > width:
        top.pop()

    vim = (data.get("vim") or {}).get("mode")
    cycle = data.get("cycle_mode")
    mode = " ".join(
        filter(
            None,
            [
                vim
                and paint(GRAY, f"-- {'V-LINE' if vim == 'VISUAL LINE' else vim} --"),
                cycle and paint(YELLOW, f"▸▸ {cycle} mode on"),
                paint(GRAY, "(shift+tab to cycle)"),
            ],
        )
    )

    project = Path(ws.get("project_dir") or cwd).name
    agents = sum(s.get("status") == "running" for s in data.get("subagents") or [])
    tasks = data.get("task_count") or 0
    queued = data.get("pending_input_count") or 0
    extras = [
        p
        for p in (
            project and f"{paint(RED, '❐')} {paint(GRAY, project)}",
            agents and paint(CYAN, f"agents:{agents}"),
            tasks and paint(CYAN, f"tasks:{tasks}"),
            queued and paint(YELLOW, f"queued:{queued}"),
            (data.get("sandbox") or {}).get("enabled") and paint(GREEN, "sandbox"),
        )
        if p
    ]

    bottom = DOT.join([mode, *extras])
    if width_of(bottom) > width:
        bottom = mode
    return f"{BAR.join(top)}\n{bottom}"


if __name__ == "__main__":
    sys.stdout.write(build(json.loads(sys.stdin.read().strip() or "{}")))
