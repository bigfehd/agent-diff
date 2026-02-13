import sys
import os
import json
import subprocess
import hashlib
from datetime import datetime

AGENT_DIFF_DIR = ".agent-diff"
SESSIONS_DIR = os.path.join(AGENT_DIFF_DIR, "sessions")
INDEX_FILE = os.path.join(AGENT_DIFF_DIR, "index.json")


# ------------------ Initialization ------------------ #
def init_agent_diff():
    os.makedirs(SESSIONS_DIR, exist_ok=True)

    if not os.path.exists(INDEX_FILE):
        index_data = {
            "project": os.path.basename(os.getcwd()),
            "created_at": datetime.utcnow().isoformat(),
            "sessions": []
        }
        with open(INDEX_FILE, "w", encoding="utf-8") as f:
            json.dump(index_data, f, indent=2)

    print("✔ agent-diff initialized")


# ------------------ Helpers ------------------ #
def hash_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def snapshot_project():
    snapshot = {}
    for root, _, files in os.walk("."):
        if root.startswith(f"./{AGENT_DIFF_DIR}") or root.startswith("./.git"):
            continue
        for file in files:
            if file.endswith((".py", ".js", ".ts", ".md", ".json")):
                full_path = os.path.join(root, file)
                snapshot[full_path] = hash_file(full_path)
    return snapshot


def get_latest_session_dir():
    if not os.path.exists(SESSIONS_DIR):
        return None

    sessions = sorted(
        d for d in os.listdir(SESSIONS_DIR)
        if os.path.isdir(os.path.join(SESSIONS_DIR, d))
    )
    if not sessions:
        return None

    return os.path.join(SESSIONS_DIR, sessions[-1])


def get_git_diff():
    result = subprocess.run(
        ["git", "diff", "--cached"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    return result.stdout


# ------------------ Record Session ------------------ #
def record_session(prompt: str):
    if not os.path.exists(AGENT_DIFF_DIR):
        print("Run `agent-diff init` first.")
        return

    session_id = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    session_dir = os.path.join(SESSIONS_DIR, f"session_{session_id}")
    os.makedirs(session_dir, exist_ok=True)

    meta = {
        "id": session_id,
        "prompt": prompt,
        "timestamp": datetime.utcnow().isoformat(),
        "status": "recording"
    }

    with open(os.path.join(session_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    with open(os.path.join(session_dir, "snapshot.json"), "w", encoding="utf-8") as f:
        json.dump(snapshot_project(), f, indent=2)

    print(f"Session started: {session_id}")
    print("Make AI/code changes, then stage files and run `agent-diff finalize`")


# ------------------ Finalize Session ------------------ #
def finalize_session():
    session_dir = get_latest_session_dir()
    if not session_dir:
        print("No active session.")
        return

    diff_output = get_git_diff()
    if not diff_output.strip():
        print("No staged changes detected. Run `git add` first.")
        return

    file_changes = {}
    current_file = None
    line_number = 0

    for line in diff_output.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
            if current_file != "/dev/null":
                file_changes[current_file] = []
                line_number = 0
        elif current_file:
            if line.startswith("+") and not line.startswith("+++"):
                line_number += 1
                file_changes[current_file].append({
                    "line": line_number,
                    "type": "ADDED",
                    "content": line[1:]
                })
            elif line.startswith("-") and not line.startswith("---"):
                line_number += 1
                file_changes[current_file].append({
                    "line": line_number,
                    "type": "REMOVED",
                    "content": line[1:]
                })

    # Update meta.json
    meta_path = os.path.join(session_dir, "meta.json")
    with open(meta_path, "r", encoding="utf-8") as f:
        meta = json.load(f)

    meta["status"] = "finalized"

    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    # Write result.json
    result = {
        "diff": diff_output,
        "changes": file_changes
    }

    with open(os.path.join(session_dir, "result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)

    print("✔ Session finalized")
    print(f"✔ {len(file_changes)} files changed")


# ------------------ Report Sessions ------------------ #
def report_sessions():
    if not os.path.exists(SESSIONS_DIR):
        print("No sessions found.")
        return

    print("\nAgent-Diff Sessions\n")

    for session in sorted(os.listdir(SESSIONS_DIR)):
        session_dir = os.path.join(SESSIONS_DIR, session)
        if not os.path.isdir(session_dir):
            continue

        meta_path = os.path.join(session_dir, "meta.json")
        result_path = os.path.join(session_dir, "result.json")

        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        print(f"Session ID : {meta['id']}")
        print(f"Timestamp  : {meta['timestamp']}")
        print(f"Prompt     : {meta['prompt']}")
        print(f"Status     : {meta['status']}")

        if not os.path.exists(result_path):
            print("  No finalized changes")
            print("-" * 50)
            continue

        with open(result_path, "r", encoding="utf-8") as f:
            result = json.load(f)

        for filename, edits in result["changes"].items():
            print(f"\n  {filename}")
            for edit in edits:
                print(
                    f"    Line {edit['line']} | {edit['type']:7} | {edit['content']}"
                )

        print("-" * 50)


# ------------------ CLI ------------------ #
def main():
    if len(sys.argv) < 2:
        print("agent-diff commands: init | record | finalize | report")
        return

    cmd = sys.argv[1]

    if cmd == "init":
        init_agent_diff()
    elif cmd == "record":
        record_session(" ".join(sys.argv[2:]))
    elif cmd == "finalize":
        finalize_session()
    elif cmd == "report":
        report_sessions()
    else:
        print("Unknown command")


if __name__ == "__main__":
    main()
