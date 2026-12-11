#!/bin/sh
# Stop hook: if TypeScript files have uncommitted changes and the project has a
# "check-types" or "typecheck" script in package.json, run it before Claude
# finishes. On failure it exits 2 once, which sends the errors back to Claude to
# fix. If Claude is already continuing because of this hook (stop_hook_active),
# it never blocks again: it shows the user a short message instead, so it can
# never loop. Does nothing until dependencies are installed. Runs only in
# projects listed in ~/.claude/dev-workflow/trusted-projects (see trusted-project.sh).

# shellcheck source=trusted-project.sh
. "$(dirname "$0")/trusted-project.sh"
trusted_root || exit 0
input=$(cat)
active=$(printf '%s' "$input" | python3 -I -c '
import json, sys
try:
    print("yes" if json.load(sys.stdin).get("stop_hook_active") else "no")
except Exception:
    print("yes")
' 2>/dev/null) || active=yes

cd "$root" 2>/dev/null || exit 0
[ -f package.json ] && [ -d node_modules ] || exit 0

script=$(python3 -I -c '
import json
scripts = json.load(open("package.json")).get("scripts") or {}
print(next((name for name in ("check-types", "typecheck", "type-check") if name in scripts), ""))
' 2>/dev/null)
[ -n "$script" ] || exit 0

if [ -f pnpm-lock.yaml ]; then runner="pnpm --silent"
elif [ -f yarn.lock ]; then runner="yarn --silent"
elif [ -f bun.lock ] || [ -f bun.lockb ]; then runner="bun run --silent"
else runner="npm run --silent"
fi
command -v "${runner%% *}" >/dev/null 2>&1 || exit 0

changed=$(git status --porcelain -- '*.ts' '*.tsx' '*.mts' '*.cts' 2>/dev/null)
[ -n "$changed" ] || exit 0

if out=$($runner "$script" 2>&1); then
  exit 0
fi

if [ "$active" = "no" ]; then
  {
    echo "The type check failed. Fix these errors before finishing:"
    printf '%s\n' "$out" | tail -n 60
  } >&2
  exit 2
fi

printf '%s\n' "$out" | tail -n 20 | python3 -I -c '
import json, sys
print(json.dumps({"systemMessage": "The type check still fails. Last lines:\n" + sys.stdin.read()}))
' 2>/dev/null || echo '{"systemMessage": "The type check still fails. Run the type check to see the errors."}'
exit 0
