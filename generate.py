#!/usr/bin/env python3
"""
Scan ~/.claude/projects/*/*.jsonl for Claude Code session transcripts,
extract a human-friendly summary of each session (title, project, last
prompt, timestamps, message count), and bake the result into index.html
so it can be opened directly in a browser with no server required.
"""
import json
from pathlib import Path
from datetime import datetime, timezone

PROJECTS_ROOT = Path.home() / ".claude" / "projects"
TEMPLATE_PATH = Path(__file__).parent / "template.html"
OUTPUT_PATH = Path(__file__).parent / "index.html"

SKIP_TYPES = {
    "queue-operation", "attachment", "file-history-snapshot", "summary",
}


def decode_project_dir(dirname):
    return dirname.lstrip("-").replace("-", "/")


def first_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                return block.get("text", "")
    return ""


def extract_session(path):
    session_id = path.stem
    ai_title = None
    last_prompt = None
    cwd = None
    git_branch = None
    start_ts = None
    end_ts = None
    message_count = 0
    first_user_text = None

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                obj = json.loads(raw_line)
            except json.JSONDecodeError:
                continue

            t = obj.get("type")
            ts = obj.get("timestamp")
            if ts:
                if start_ts is None:
                    start_ts = ts
                end_ts = ts

            if t == "ai-title":
                ai_title = obj.get("aiTitle") or ai_title
            elif t == "last-prompt":
                last_prompt = obj.get("lastPrompt") or last_prompt
            elif t in ("user", "assistant"):
                message_count += 1
                if obj.get("cwd") and cwd is None:
                    cwd = obj["cwd"]
                if obj.get("gitBranch") and git_branch is None:
                    git_branch = obj["gitBranch"]
                if t == "user" and first_user_text is None:
                    text = first_text(obj.get("message", {}).get("content"))
                    text = text.strip()
                    if text and not text.startswith("<"):
                        first_user_text = text

    title = ai_title or first_user_text or last_prompt or "(untitled session)"

    return {
        "sessionId": session_id,
        "project": cwd or None,
        "title": title.strip()[:200],
        "lastPrompt": (last_prompt or "").strip()[:300],
        "gitBranch": git_branch,
        "startTime": start_ts,
        "endTime": end_ts,
        "messageCount": message_count,
    }


def main():
    sessions = []
    project_dirs = sorted(p for p in PROJECTS_ROOT.iterdir() if p.is_dir())

    for project_dir in project_dirs:
        fallback_project = decode_project_dir(project_dir.name)
        for jsonl_path in sorted(project_dir.glob("*.jsonl")):
            try:
                session = extract_session(jsonl_path)
            except Exception as e:
                print(f"WARNING: failed to parse {jsonl_path}: {e}")
                continue
            if session["messageCount"] == 0:
                continue
            if not session["project"]:
                session["project"] = fallback_project
            sessions.append(session)

    sessions.sort(key=lambda s: s["endTime"] or "", reverse=True)

    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    payload = json.dumps(sessions, ensure_ascii=False, indent=2)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    output = template.replace("__SESSION_DATA__", payload).replace(
        "__GENERATED_AT__", generated_at
    )
    OUTPUT_PATH.write_text(output, encoding="utf-8")

    print(f"Wrote {len(sessions)} sessions from {len(project_dirs)} project(s) to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
