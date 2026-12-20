#!/usr/bin/env python3
"""Import the git snapshot in tasks/ into the local Paseo Tasks board."""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

from board_sync import (
    BoardSyncError,
    find_project,
    list_project_tasks,
    load_snapshot,
    localize_text,
    run_cli,
)


def ensure_project(snapshot: dict, dry_run: bool) -> dict:
    project = snapshot["project"]
    local = find_project(project["prefix"])
    if local:
        return local
    if dry_run:
        print(f"Would create project {project['prefix']} ({project['name']})")
        return {
            "prefix": project["prefix"],
            "name": project["name"],
            "nextTaskNumber": 1,
        }
    payload = run_cli(
        [
            "project",
            "create",
            "--name",
            project["name"],
            "--prefix",
            project["prefix"],
            "--color",
            project.get("color") or "blue",
        ]
    )
    return payload["project"]


def ensure_labels(prefix: str, labels: list[dict], dry_run: bool) -> None:
    local = {
        label["name"]: label
        for label in (run_cli(["label", "list", "--project", prefix]).get("labels") or [])
    } if find_project(prefix) else {}
    for label in labels:
        if label["name"] in local:
            continue
        if dry_run:
            print(f"Would create label {label['name']}")
            continue
        run_cli(
            [
                "label",
                "create",
                "--project",
                prefix,
                "--name",
                label["name"],
                "--color",
                label.get("color") or "gray",
            ]
        )


def write_description_file(text: str) -> str:
    handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, suffix=".md")
    handle.write(text)
    handle.close()
    return handle.name


def current_labels(task_key: str) -> list[str]:
    shown = run_cli(["show", task_key])
    return [label["name"] for label in shown.get("labels") or []]


def create_task(prefix: str, task: dict, dry_run: bool) -> None:
    if dry_run:
        print(f"Would create {task['key']} {task['title']}")
        return
    description = localize_text(task["description"])
    path = write_description_file(description)
    try:
        args = [
            "create",
            "--project",
            prefix,
            "--title",
            task["title"],
            "--description-file",
            path,
            "--priority",
            task["priority"],
            "--status",
            task["status"],
        ]
        if task["due_date"]:
            args.extend(["--due", task["due_date"]])
        for label in task["labels"]:
            args.extend(["--label", label])
        payload = run_cli(args)
    finally:
        Path(path).unlink(missing_ok=True)
    created = payload["task"]["key"]
    if created != task["key"]:
        raise BoardSyncError(
            f"created {created}, expected {task['key']}. "
            "Create missing cards in key order on a project whose next number matches the snapshot."
        )


def update_task(local: dict, task: dict, dry_run: bool) -> None:
    changes = []
    if local.get("title") != task["title"]:
        changes.append("title")
    local_description = (local.get("description") or "").strip()
    wanted_description = localize_text(task["description"]).strip()
    if local_description != wanted_description:
        changes.append("description")
    if local.get("status") != task["status"]:
        changes.append("status")
    if local.get("priority") != task["priority"]:
        changes.append("priority")
    if (local.get("dueDate") or "") != (task["due_date"] or ""):
        changes.append("due_date")
    local_labels = local.get("labels")
    if local_labels is None:
        local_labels = current_labels(task["key"])
    if sorted(local_labels) != sorted(task["labels"]):
        changes.append("labels")
    if not changes:
        return
    if dry_run:
        print(f"Would update {task['key']}: {', '.join(changes)}")
        return
    args = ["update", task["key"]]
    if "title" in changes:
        args.extend(["--title", task["title"]])
    path = None
    if "description" in changes:
        path = write_description_file(wanted_description)
        args.extend(["--description-file", path])
    if "status" in changes:
        args.extend(["--status", task["status"]])
    if "priority" in changes:
        args.extend(["--priority", task["priority"]])
    if "due_date" in changes:
        if task["due_date"]:
            args.extend(["--due", task["due_date"]])
        else:
            args.append("--no-due")
    if "labels" in changes:
        for label in task["labels"]:
            if label not in local_labels:
                args.extend(["--add-label", label])
        for label in local_labels:
            if label not in task["labels"]:
                args.extend(["--remove-label", label])
    try:
        run_cli(args)
    finally:
        if path:
            Path(path).unlink(missing_ok=True)
    print(f"Updated {task['key']}: {', '.join(changes)}")


def set_parents(snapshot_tasks: list[dict], dry_run: bool) -> None:
    local_tasks = {task["key"]: task for task in list_project_tasks(snapshot_tasks[0]["key"].split("-")[0])} if snapshot_tasks and not dry_run else {}
    id_to_key = {task["id"]: task["key"] for task in local_tasks.values()}
    for task in snapshot_tasks:
        wanted = task["parent_key"]
        if dry_run:
            if wanted:
                print(f"Would set parent of {task['key']} to {wanted}")
            continue
        local = local_tasks.get(task["key"])
        if local is None:
            raise BoardSyncError(f"missing local task {task['key']} while setting parents")
        current = id_to_key.get(local.get("parentTaskId") or "", "")
        if current == wanted:
            continue
        if wanted:
            run_cli(["update", task["key"], "--parent", wanted])
        else:
            run_cli(["update", task["key"], "--no-parent"])
        print(f"Set parent of {task['key']} to {wanted or '(none)'}")


def import_comments(task: dict, dry_run: bool) -> None:
    if not task["comments"]:
        return
    shown = {"comments": []} if dry_run else run_cli(["show", task["key"]])
    existing = {(comment.get("body") or "").strip() for comment in shown.get("comments") or []}
    for comment in task["comments"]:
        body = comment["body"].strip()
        if not body or body in existing:
            continue
        if dry_run:
            print(f"Would add comment on {task['key']}")
            continue
        path = write_description_file(localize_text(body))
        try:
            run_cli(["comment", task["key"], "--body-file", path, "--author", "git-sync"])
        finally:
            Path(path).unlink(missing_ok=True)


def import_board(dry_run: bool, with_comments: bool) -> int:
    snapshot = load_snapshot()
    prefix = snapshot["project"]["prefix"]
    project = ensure_project(snapshot, dry_run)
    if find_project(prefix) or not dry_run:
        ensure_labels(prefix, snapshot["labels"], dry_run)
    elif dry_run:
        for label in snapshot["labels"]:
            print(f"Would create label {label['name']}")

    local_list = [] if dry_run and find_project(prefix) is None else list_project_tasks(prefix)
    local_by_key = {task["key"]: task for task in local_list}
    next_number = int(project.get("nextTaskNumber") or 1)
    if local_list:
        next_number = max(int(task["number"]) for task in local_list) + 1
        shown_project = find_project(prefix)
        if shown_project:
            next_number = int(shown_project["nextTaskNumber"])

    extras = sorted(set(local_by_key) - {task["key"] for task in snapshot["tasks"]})
    if extras:
        print("Local tasks not in the snapshot (left unchanged): " + ", ".join(extras))

    for task in snapshot["tasks"]:
        local = local_by_key.get(task["key"])
        if local is None:
            expected = f"{prefix}-{next_number}"
            if task["key"] != expected:
                raise BoardSyncError(
                    f"cannot create {task['key']}: local next key is {expected}. "
                    "Import onto an empty project or a board that already has the earlier keys."
                )
            create_task(prefix, task, dry_run)
            next_number += 1
        else:
            update_task(local, task, dry_run)

    set_parents(snapshot["tasks"], dry_run)
    if with_comments:
        for task in snapshot["tasks"]:
            import_comments(task, dry_run)
    print(
        ("Dry run complete. " if dry_run else "Import complete. ")
        + f"{len(snapshot['tasks'])} snapshot tasks processed for {prefix}."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--with-comments",
        action="store_true",
        help="Replay snapshot comments that are not already present locally",
    )
    args = parser.parse_args()
    os.environ.setdefault("PASEO_TASKS_REQUIRE_EVIDENCE", "0")
    try:
        return import_board(args.dry_run, args.with_comments)
    except BoardSyncError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
