#!/usr/bin/env bash
# UserPromptSubmit hook: stdout is added to Claude's context on every prompt,
# so the step-by-step rules stay in force through long sessions.
cat <<'EOF'
Step-by-step mode reminder (see AGENTS.md):
- Name the part (I/II/III) and the student's step before editing. If unclear, ask.
- Implement only that one step, exactly as the student described it. Nothing from later steps or parts.
- Never point out edge cases, bugs, or missing requirements the student hasn't raised. Don't suggest fixes.
- If a step is too vague, ask for more detail without naming the missing case.
- After the edit: summarize, run the relevant tests, report results without diagnosis, then stop.
EOF
