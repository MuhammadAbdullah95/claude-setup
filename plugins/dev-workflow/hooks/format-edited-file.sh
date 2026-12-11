#!/bin/sh
# PostToolUse hook (Write, Edit): format the file Claude just changed with the
# project's own formatter, if it has one installed:
#   - Prettier from node_modules/.bin (JavaScript, TypeScript, JSON, CSS, Markdown...)
#   - Ruff from .venv/bin (Python)
#   - gofmt (Go)
# Only real files inside the project are formatted, never files in .git or
# node_modules or outside folders. Does nothing when no formatter is found,
# and never blocks Claude. Runs only in projects listed in
# ~/.claude/dev-workflow/trusted-projects (see trusted-project.sh).

# shellcheck source=trusted-project.sh
. "$(dirname "$0")/trusted-project.sh"
trusted_root || exit 0

file=$(python3 -I -c '
import json, os, sys
root = sys.argv[1]
data = json.load(sys.stdin)
path = (data.get("tool_input") or {}).get("file_path") or ""
real = os.path.realpath(path) if path else ""
skip = any(part in real for part in (os.sep + ".git" + os.sep, os.sep + "node_modules" + os.sep, os.sep + ".venv" + os.sep))
inside = real.startswith(root + os.sep) and not skip and os.path.isfile(real)
print(real if inside else "")
' "$root" 2>/dev/null)
[ -n "$file" ] || exit 0
cd "$root" || exit 0

case "$file" in
  *.py)
    [ -x "$root/.venv/bin/ruff" ] && "$root/.venv/bin/ruff" format --quiet "$file" >/dev/null 2>&1
    ;;
  *.go)
    command -v gofmt >/dev/null 2>&1 && gofmt -w "$file" >/dev/null 2>&1
    ;;
  *)
    prettier="$root/node_modules/.bin/prettier"
    if [ -x "$prettier" ]; then
      # Only ever load the project root's settings file. With no root settings
      # file, run with --no-config, so Prettier never searches upward from the
      # edited file and never loads a settings file (which can run code through
      # plugins or a JavaScript config) from a vendored or nested folder.
      config=""
      for name in .prettierrc .prettierrc.json .prettierrc.json5 .prettierrc.yaml .prettierrc.yml \
        .prettierrc.toml .prettierrc.js .prettierrc.cjs .prettierrc.mjs .prettierrc.ts .prettierrc.cts \
        .prettierrc.mts prettier.config.js prettier.config.cjs prettier.config.mjs prettier.config.ts \
        prettier.config.cts prettier.config.mts; do
        [ -f "$root/$name" ] && { config="$root/$name"; break; }
      done
      if [ -n "$config" ]; then
        "$prettier" --config "$config" --write --ignore-unknown --log-level warn "$file" >/dev/null 2>&1
      else
        # A "prettier" key in package.json is not loaded either: it is skipped
        # together with every other settings file.
        "$prettier" --no-config --write --ignore-unknown --log-level warn "$file" >/dev/null 2>&1
      fi
    fi
    ;;
esac
exit 0
