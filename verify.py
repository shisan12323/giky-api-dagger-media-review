#!/usr/bin/env python3
"""Verify the Dagger module through the native CLI with synthetic task snapshots."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


cli = sys.argv[1]
module = sys.argv[2]
task_id = "5f08bede-d94c-4b79-8933-43d86a322ce9"
different_id = "00000000-0000-0000-0000-000000000000"


def call(snapshot, expected_id=task_id, human_approved=False, field="decision"):
    command = [cli, "-m", module, "call", "review-task", "--snapshot", str(snapshot),
               "--expected-task-id", expected_id]
    if human_approved:
        command += ["--human-approved=true"]
    command.append(field)
    result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=300)
    return result


with TemporaryDirectory(prefix="giky-dagger-review-") as folder:
    root = Path(folder)
    main = root / "success.json"
    main.write_text(json.dumps({"id": task_id, "status": "succeeded", "prompt": "fixture secret", "output_url": "https://example.invalid/sample"}))
    waiting = root / "wait.json"
    waiting.write_text(json.dumps({"id": task_id, "status": "submitting"}))
    manual = root / "manual.json"
    manual.write_text(json.dumps({"id": task_id, "status": "needs_review"}))
    invalid = root / "invalid.json"
    invalid.write_text(json.dumps({"id": task_id, "status": "unsafe-unknown"}))
    oversized = root / "large.json"
    oversized.write_text(" " * 262145)
    for label, source, approved, decision in [
        ("checks_human_review", main, False, "ready_for_review"),
        ("acknowledges_authorized_human_approval", main, True, "approved"),
        ("waits_for_pending_task", waiting, True, "wait"),
        ("preserves_manual_review", manual, True, "manual_check"),
    ]:
        result = call(source, human_approved=approved)
        assert result.returncode == 0 and result.stdout.strip() == decision, (label, result.stderr[-2200:], result.stdout)
        print(f"{label}: {decision}", flush=True)
    for label, source, expected_id, detail in [
        ("rejects_unrelated_task", main, different_id, "does not match"),
        ("rejects_unknown_status", invalid, task_id, "unknown status"),
        ("rejects_oversized_snapshot", oversized, task_id, "exceeds 256 KiB"),
    ]:
        result = call(source, expected_id=expected_id)
        assert result.returncode != 0 and detail in result.stderr, (label, result.stderr[-2200:], result.stdout)
        print(f"{label}: passed", flush=True)
    result = call(main, field="task-id")
    assert result.returncode == 0 and result.stdout.strip() == task_id, (result.stderr[-2200:], result.stdout)
    print("returns_only_expected_id: passed", flush=True)
print("Dagger native review checks passed: 8", flush=True)
