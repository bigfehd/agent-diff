import sys
import os
import json
from datetime import datetime


AGENT_DIFF_DIR = ".agent-diff"
SESSIONS_DIR = os.path.join(AGENT_DIFF_DIR, "sessions")
INDEX_FILE = os.path.join(AGENT_DIFF_DIR, "index.json")


def init_agent_diff():
    if os.path.exists(AGENT_DIFF_DIR):
        print("agent-diff already initialized")
        return

    os.makedirs(SESSIONS_DIR)

    index_data = {
        "project": os.path.basename(os.getcwd()),
        "created_at": datetime.utcnow().isoformat(),
        "sessions": []
    }

    with open(INDEX_FILE, "w") as f:
        json.dump(index_data, f, indent=2)

    print("✔ Initialized agent-diff")
    print("✔ Created .agent-diff/")
    print("✔ Ready to track agent changes")


def print_help():
    print("agent-diff commands:")
    print("  init    Initialize agent-diff in this repo")


def main():
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1]

    if command == "init":
        init_agent_diff()
    else:
        print(f"Unknown command: {command}")
        print_help()


if __name__ == "__main__":
    main()
