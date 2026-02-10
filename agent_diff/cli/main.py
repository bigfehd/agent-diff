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
    if os.path.exists(AGENT_DIFF_DIR):
        print("agent-diff already initialized")
        return

    os.makedirs(SESSIONS_DIR, exist_ok=True)

    index_data = {
        "project": os.path.basename(os.getcwd()),
        "created_at": datetime.utcnow().isoformat(),
        "sessions": []
    }

    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2)

    print("✔ Initialized agent-diff")
    print("✔ Created .agent-diff/")
    print("✔ Ready to track AI-driven changes")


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


def get_latest_session_file():
    if not os.path.exists(SESSIONS_DIR):
        return None
    sessions = sorted(os.listdir(SESSIONS_DIR))
    if not sessions:
        return None
    return os.path.join(SESSIONS_DIR, sessions[-1])


def get_git_diff():
    try:
        result = subprocess.run(
            ["git", "diff", "--cached"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return result.stdout
    except Exception as e:
        print("Failed to get git diff:", e)
        return ""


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

    snapshot = snapshot_project()

    with open(os.path.join(session_dir, "meta.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    with open(os.path.join(session_dir, "snapshot.json"), "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)

    print(f"Session started: {session_id}")
    print("Make AI/code changes, then run `agent-diff finalize`")


# ------------------ Finalize Session ------------------ #
def finalize_session():
    session_file = get_latest_session_file()
    if not session_file:
        print("No active session.")
        return

    diff_output = get_git_diff()
    if not diff_output.strip():
        print("No staged changes detected. Stage files before finalizing.")
        return

    # Parse diff into structured changes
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

    # Save changes to session file
    with open(session_file, "r", encoding="utf-8") as f:
        session_data = json.load(f)

    session_data["status"] = "finalized"
    session_data["diff"] = diff_output
    session_data["changes"] = file_changes

    with open(session_file, "w", encoding="utf-8") as f:
        json.dump(session_data, f, indent=2)

    print("Session finalized")
    print(f"{len(file_changes)} files changed")


# ------------------ Report Sessions ------------------ #
def report_sessions():
    if not os.path.exists(SESSIONS_DIR):
        print("No sessions found.")
        return

    print("\nAgent-Diff Sessions\n")

    for file in sorted(os.listdir(SESSIONS_DIR)):
        session_path = os.path.join(SESSIONS_DIR, file)
        with open(session_path, "r", encoding="utf-8") as f:
            session = json.load(f)

        print(f"Session ID : {session['id']}")
        print(f"Timestamp  : {session['timestamp']}")
        print(f"Prompt     : {session['prompt']}")
        print(f"Status     : {session.get('status','')}")
        print("Changes:")

        changes = session.get("changes", {})
        if not changes:
            print("  No changes recorded")
            print("-" * 50)
            continue

        for filename, edits in changes.items():
            print(f"\n  {filename}")
            for edit in edits:
                line_info = f"Line {edit['line']}" if edit.get('line') else "Line ?"
                print(f"    {line_info} | {edit['type']:7} | {edit['content']}")
        print("-" * 50)


# ------------------ Help ------------------ #
def print_help():
    print("agent-diff commands:")
    print("  init                 Initialize agent-diff in this repo")
    print("  record \"<prompt>\"     Start a tracked AI session")
    print("  finalize             Finalize session and capture diff")
    print("  report               Show session history and changes")


# ------------------ CLI Entry ------------------ #
def main():
    if len(sys.argv) < 2:
        print_help()
        return

    cmd = sys.argv[1]

    if cmd == "init":
        init_agent_diff()
    elif cmd == "record":
        if len(sys.argv) < 3:
            print('Usage: agent-diff record "<prompt>"')
            return
        record_session(" ".join(sys.argv[2:]))
    elif cmd == "finalize":
        finalize_session()
    elif cmd == "report":
        report_sessions()
    else:
        print(f"Unknown command: {cmd}")
        print_help()


if __name__ == "__main__":
    main()
