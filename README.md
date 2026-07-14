# session-id-viewer

A small, self-contained HTML dashboard for browsing your [Claude Code](https://claude.com/claude-code) sessions — see every project, session title, and session ID in one place, instead of digging through `~/.claude/projects/*/*.jsonl` filenames by hand.

Pairs well with [context-summoner](https://github.com/geesadbandara/context-summoner)'s `/use-session <session-id>` command: find the session you want here, copy its ID (or the full `/use-session` command) with one click, and paste it into a new Claude Code conversation.

## How it works

- `generate.py` scans `~/.claude/projects/*/*.jsonl` for every session transcript on your machine.
- For each session it extracts the auto-generated title, project path, last prompt, message count, git branch, and timestamps.
- It bakes that data into `template.html`, producing `index.html` — a single file with no server or build step required.

## Requirements

- [Claude Code](https://claude.com/claude-code) CLI (so `~/.claude/projects/` exists)
- Python 3

## Usage

```bash
git clone <this-repo-url> session-id-viewer
cd session-id-viewer
python3 generate.py
open index.html   # or just double-click it
```

Re-run `python3 generate.py` any time to pick up new sessions.

In the viewer you can:
- Search by title, session ID, last prompt, or project path
- Browse sessions grouped by project, or sort by recency / message count
- Click a session to expand its last prompt
- Copy the session ID, or a ready-to-paste `/use-session <id>` command

## Privacy note

`index.html` is a **generated file containing your real session data** — project paths, session titles, and prompt text pulled straight from your local `~/.claude/projects/`. It's excluded via `.gitignore` on purpose. Don't remove that entry or commit a generated `index.html` to a public repo; only `generate.py` and `template.html` (the source) are meant to be shared.

## License

MIT — see [LICENSE](LICENSE).
