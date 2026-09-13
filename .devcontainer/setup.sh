#!/usr/bin/env bash
# Runs once at Codespace creation. Fail loudly here, never at interview time.
set -euo pipefail

echo "==> uv"
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

echo "==> python deps"
uv sync

echo "==> claude code"
curl -fsSL https://claude.ai/install.sh | bash
for d in "$HOME/.local/bin" "$HOME/.claude/bin" "$HOME/bin"; do
  if [ -x "$d/claude" ]; then
    sudo ln -sf "$d/claude" /usr/local/bin/claude
    break
  fi
done

echo "==> lock the spec"
chmod 444 README.md EXAMPLE.md

echo "==> verifying"
command -v claude >/dev/null || { echo "FATAL: claude not on PATH"; exit 1; }
claude --version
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
