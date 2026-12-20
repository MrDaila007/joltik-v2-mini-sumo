#!/usr/bin/env python3
"""Shared helpers for the git snapshot of the local Paseo Tasks board."""

from __future__ import annotations

import csv
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
TASKS_DIR = REPO_ROOT / "tasks"
ITEMS_DIR = TASKS_DIR / "items"
BOARD_CSV = TASKS_DIR / "board.csv"
LABELS_CSV = TASKS_DIR / "labels.csv"
BOARD_MD = TASKS_DIR / "BOARD.md"
PROJECT_JSON = TASKS_DIR / "project.json"

DEFAULT_CLI = Path.home() / ".paseo/plugin-data/tasks/bin/paseo-tasks"
BOARD_FIELDS = [
    "key",
    "number",
    "title",
    "status",
    "priority",
    "due_date",
    "parent_key",
    "labels",
    "doc",
    "updated_at",
]
LABEL_FIELDS = ["name", "color"]
STATUSES = (
    "backlog",
    "todo",
    "in_progress",
    "on_hold",
    "in_review",
    "done",
    "canceled",
)
PRIORITIES = ("urgent", "high", "medium", "low", "none")
FRONT_MATTER_RE = re.compile(r"\A---\n(.*?)\n---\n?", re.S)


class BoardSyncError(RuntimeError):
    pass


def find_cli() -> str:
    env = os.environ.get("PASEO_TASKS_CLI")
    if env:
        return env
    which = shutil.which("paseo-tasks")
    if which:
        return which
    if DEFAULT_CLI.is_file():
        return str(DEFAULT_CLI)
    raise BoardSyncError(
        "paseo-tasks was not found. Install the Paseo Tasks plugin or set PASEO_TASKS_CLI."
    )


def run_cli(args: list[str], *, check: bool = True) -> dict | list | str:
    cli = find_cli()
    env = os.environ.copy()
    env["NO_COLOR"] = "1"
    env.pop("FORCE_COLOR", None)
    proc = subprocess.run(
        [cli, *args, "--json"],
        cwd=REPO_ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    stdout = proc.stdout.strip()
    stderr = proc.stderr.strip()
    if proc.returncode != 0:
        detail = stdout or stderr or f"exit {proc.returncode}"
        raise BoardSyncError(f"paseo-tasks {' '.join(args)} failed: {detail}")
    if not stdout:
        return {}
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise BoardSyncError(f"paseo-tasks returned non-JSON output: {stdout}") from exc
    if isinstance(payload, dict) and payload.get("ok") is False:
        error = payload.get("error") or {}
        raise BoardSyncError(error.get("message") or stdout)
    if check and isinstance(payload, dict) and "error" in payload and "task" not in payload:
        raise BoardSyncError(str(payload["error"]))
    return payload


def portable_text(text: str, repo_root: Path = REPO_ROOT) -> str:
    if not text:
        return ""
    root = str(repo_root.resolve())
    out = text
    out = out.replace("file://" + root + "/", "")
    out = out.replace(root + "/", "")
    out = out.replace("file://" + root, ".")
    out = out.replace(root, ".")
    return out


def localize_text(text: str, repo_root: Path = REPO_ROOT) -> str:
    if not text:
        return ""
    root = str(repo_root.resolve())

    def replace_link(match: re.Match[str]) -> str:
        target = match.group(1)
        if target.startswith("<"):
            return match.group(0)
        if target.startswith(("http://", "https://", "mailto:", "/")):
            return match.group(0)
        candidate = (repo_root / target).resolve()
        try:
            candidate.relative_to(repo_root.resolve())
        except ValueError:
            return match.group(0)
        return f"](<{root}/{target}>)"

    out = re.sub(r"\]\(<([^>]+)>\)", replace_link, text)
    out = re.sub(r"\]\(([^)]+)\)", replace_link, out)
    return out


def parse_front_matter(text: str) -> tuple[dict[str, str], str]:
    match = FRONT_MATTER_RE.match(text)
    if not match:
        raise BoardSyncError("task document is missing YAML front matter")
    meta: dict[str, str] = {}
    for raw in match.group(1).splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if ":" not in raw:
            raise BoardSyncError(f"invalid front matter line: {raw}")
        key, value = raw.split(":", 1)
        meta[key.strip()] = value.strip().strip('"')
    return meta, text[match.end() :]


def extract_named_section(body: str, name: str, following: list[str]) -> str:
    start_token = f"## {name}"
    start = body.find(start_token)
    if start < 0:
        return ""
    start = body.find("\n", start)
    if start < 0:
        return ""
    end = len(body)
    for other in following:
        marker = f"\n## {other}\n"
        pos = body.find(marker, start)
        if pos >= 0:
            end = min(end, pos)
    return body[start:end].strip()


def split_labels(value: str) -> list[str]:
    if not value:
        return []
    return [part.strip() for part in value.split(",") if part.strip()]


def join_labels(labels: list[str]) -> str:
    return ", ".join(labels)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, fieldnames: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in fieldnames})


def item_path(key: str) -> Path:
    return ITEMS_DIR / f"{key}.md"


def load_snapshot() -> dict:
    if not BOARD_CSV.is_file() or not LABELS_CSV.is_file() or not PROJECT_JSON.is_file():
        raise BoardSyncError("tasks snapshot is incomplete; run tasks/scripts/export_board.py first")
    project = json.loads(PROJECT_JSON.read_text(encoding="utf-8"))
    labels = read_csv(LABELS_CSV)
    rows = read_csv(BOARD_CSV)
    tasks = []
    for row in rows:
        key = row["key"]
        doc = TASKS_DIR / row["doc"]
        if not doc.is_file():
            raise BoardSyncError(f"missing task document {row['doc']}")
        meta, body = parse_front_matter(doc.read_text(encoding="utf-8"))
        description = extract_named_section(body, "Description", ["Subtasks", "Comments"])
        if description == "(none)":
            description = ""
        comments = parse_comments(extract_named_section(body, "Comments", []))
        tasks.append(
            {
                "key": key,
                "number": int(row["number"]),
                "title": row["title"],
                "status": row["status"],
                "priority": row["priority"],
                "due_date": row["due_date"],
                "parent_key": row["parent_key"],
                "labels": split_labels(row["labels"]),
                "doc": row["doc"],
                "updated_at": row["updated_at"],
                "description": description,
                "comments": comments,
                "meta": meta,
            }
        )
        if meta.get("key") and meta["key"] != key:
            raise BoardSyncError(f"{doc} key {meta['key']} does not match CSV {key}")
        if meta.get("title") and meta["title"] != row["title"]:
            raise BoardSyncError(f"{doc} title does not match board.csv")
        if meta.get("status") and meta["status"] != row["status"]:
            raise BoardSyncError(f"{doc} status does not match board.csv")
    tasks.sort(key=lambda item: item["number"])
    return {"project": project, "labels": labels, "tasks": tasks}


def parse_comments(section: str) -> list[dict[str, str]]:
    if not section or section == "(none)":
        return []
    comments = []
    chunks = re.split(r"^### ", section, flags=re.M)
    for chunk in chunks:
        chunk = chunk.strip()
        if not chunk:
            continue
        header, _, body = chunk.partition("\n")
        comments.append({"header": header.strip(), "body": body.strip()})
    return comments


def list_project_tasks(prefix: str) -> list[dict]:
    tasks: list[dict] = []
    cursor = None
    while True:
        args = ["list", "--project", prefix, "--limit", "100", "--sort", "manual"]
        if cursor:
            args.extend(["--cursor", cursor])
        payload = run_cli(args)
        tasks.extend(payload.get("tasks") or [])
        cursor = payload.get("nextCursor")
        if not cursor:
            break
    return tasks


def find_project(prefix: str) -> dict | None:
    payload = run_cli(["project", "list"])
    for project in payload.get("projects") or []:
        if project.get("prefix") == prefix:
            return project
    return None
