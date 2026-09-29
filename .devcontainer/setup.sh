#!/usr/bin/env bash
# Runs once at Codespace creation. Fail loudly here, never at interview time.
set -euo pipefail

echo "==> uv"
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

echo "==> copilot CLI"
curl -fsSL https://gh.io/copilot-install | sudo bash
copilot --version

echo "==> claude code CLI"
curl -fsSL https://claude.ai/install.sh | bash
claude --version

echo "==> python deps"
uv sync

echo "==> lock the spec"
chmod 444 README.md AGENTS.md CLAUDE.md
chmod +x .claude/hooks/step-reminder.sh

echo "==> verifying"
uv run python -c "import django; print('django', django.get_version())"
uv run python - <<'PY'
import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tutorlab.settings")
import django; django.setup()
from progress.demo_data import demo_store
s = demo_store()
assert len(s.history("ana")) == 20000, "demo cohort did not build"
print("demo cohort ok")
PY
echo "==> ready. run: uv run python manage.py runserver"
