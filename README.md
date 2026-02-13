# agent-diff

agent-diff is a lightweight CLI tool designed to track and report structured development changes during AI-assisted coding workflows.

It introduces session-based tracking for AI-generated or AI-refactored code changes, providing transparency beyond traditional diff tools.

---

##  Problem

When developers use AI tools like ChatGPT or Codex, code is often modified directly without structured tracking.

Traditional tools like `git diff`:
- Show line-by-line differences
- Do not associate changes with AI prompts
- Do not group modifications into logical AI sessions

There is no lightweight transparency layer for AI-assisted coding.

---

##  Solution

agent-diff adds a session-based CLI workflow:

1. Record a session with a prompt
2. Make code changes (manually or using AI)
3. Finalize the session
4. Generate a structured change report

This creates an auditable and organized AI development workflow.

---

##  Features

- Session recording (`record`)
- Structured change finalization (`finalize`)
- CLI-based reporting (`report`)
- Organized session history stored locally
- Works alongside Git (not a replacement)

---

##  How It’s Different

agent-diff is NOT:

- A traditional diff viewer
- A Git replacement
- A code generator
- An AI autocomplete tool

Instead, it focuses on:

- Tracking AI-assisted change sessions
- Organizing code modifications by prompt
- Producing structured change logs
- Increasing transparency in AI-driven development

---

##  Installation

Clone the repository:

```bash
git clone https://github.com/bigfehd/agent-diff.git
cd agent-diff
pip install -e .
```

---

##  CLI Usage

Start a session:

```bash
agent-diff record "Refactor app.py with validation and logging"
```

Make your changes.

Finalize session:

```bash
agent-diff finalize
```

Generate a report:

```bash
agent-diff report
```

---

##  Example Workflow

```bash
agent-diff record "Improve validation"
# edit files
agent-diff finalize
agent-diff report
```

---

##  Why This Matters

As AI becomes embedded in development workflows, transparency and structured tracking of AI-driven changes become critical.

agent-diff introduces a minimal, practical approach to solving this problem via a simple CLI interface.
