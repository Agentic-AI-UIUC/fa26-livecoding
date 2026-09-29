"""Copilot hooks for interview sessions (Copilot CLI and VS Code Copilot Chat).

SessionStart and UserPromptSubmit restate the step-by-step rules so they stay
in force through long sessions. PreToolUse stops the agent from reading the
interviewer's notes or changing the spec, the instructions, or the tests.

Usage: interview_hook.py session-start | prompt | pre-tool
Exit code 2 denies a tool call in both hosts; the reason goes to stderr.
"""

import json
import re
import sys

REMINDER = """\
Step-by-step mode reminder (see .github/copilot-instructions.md):
- Name the part (I/II/III) and the student's step before editing. If unclear, ask.
- Implement only that one step, exactly as the student described it. Nothing from later steps or parts.
- Never point out edge cases, bugs, or missing requirements the student hasn't raised. Don't suggest fixes.
- If a step is too vague, ask for more detail without naming the missing case.
- Every step: restate it, ask which tests the student expects to pass, edit and show the full diff,
  run the tests and report counts and failing names without diagnosis, then stop."""

HIDDEN = "_interviewer"
PROTECTED = (
    "README.md",
    "AGENTS.md",
    "copilot-instructions.md",
    ".github/hooks/",
    "tests/test_acceptance.py",
    "tests/test_voiding.py",
    "tests/test_performance.py",
)
SHELL_TOOLS = {"bash", "powershell", "shell", "run_in_terminal", "runinterminal"}
READ_ONLY_TOOL = re.compile(r"read|view|search|grep|glob|list|find|get|fetch|open")
SHELL_WRITE = re.compile(
    r"\btee\b|\bsed\s+-i|\bperl\s+-i|\bchmod\b|\brm\b|\bmv\b|\bcp\b|\btruncate\b"
    r"|\bgit\s+(checkout|restore|rm|mv|apply)\b"
)


def strings(value: object) -> list[str]:
    """Every string inside a tool's arguments, however they are nested."""
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
        except ValueError:
            return [value]
        return strings(parsed) if not isinstance(parsed, str) else [value]
    if isinstance(value, dict):
        return [s for v in value.values() for s in strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in strings(v)]
    return []


def deny(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def pre_tool(payload: dict) -> None:
    tool = str(payload.get("tool_name") or payload.get("toolName") or "").lower()
    args = payload.get("tool_input", payload.get("toolArgs"))
    text = "\n".join(strings(args))

    if HIDDEN in text:
        deny(f"{HIDDEN}/ is off limits in this session.")

    touched = [p for p in PROTECTED if p in text]
    if not touched:
        return
    if tool in SHELL_TOOLS:
        redirected = any(
            re.search(r">>?\s*['\"]?[\w./-]*" + re.escape(p), text) for p in touched
        )
        if redirected or SHELL_WRITE.search(text):
            deny(f"{', '.join(touched)} is read-only in this session.")
    elif not READ_ONLY_TOOL.search(tool):
        deny(f"{', '.join(touched)} is read-only in this session.")


def main() -> None:
    event = sys.argv[1] if len(sys.argv) > 1 else ""
    raw = sys.stdin.read()
    payload = json.loads(raw) if raw.strip() else {}

    if event == "pre-tool":
        pre_tool(payload)
    elif event in ("session-start", "prompt"):
        name = "SessionStart" if event == "session-start" else "UserPromptSubmit"
        # Copilot CLI reads additionalContext; VS Code reads hookSpecificOutput.
        print(
            json.dumps(
                {
                    "additionalContext": REMINDER,
                    "hookSpecificOutput": {
                        "hookEventName": name,
                        "additionalContext": REMINDER,
                    },
                }
            )
        )


if __name__ == "__main__":
    main()
