#!/bin/sh
# Shared check for the dev-workflow hooks. The hooks run tools that come from
# the project itself (node_modules, .venv, package.json scripts), so they only
# run in projects the user has trusted. The list lives outside every repository,
# in ~/.claude/dev-workflow/trusted-projects (one absolute path per line), so a
# cloned repository can never trust itself.
# Usage: . trusted-project.sh   then   trusted_root || exit 0

trusted_root() {
  [ -n "$CLAUDE_PROJECT_DIR" ] || return 1
  root=$(cd "$CLAUDE_PROJECT_DIR" 2>/dev/null && pwd -P) || return 1
  list="${HOME}/.claude/dev-workflow/trusted-projects"
  [ -f "$list" ] || return 1
  # A folder name with a line break could pose as two paths: never trust one.
  case "$root" in
    *"
"*) return 1 ;;
  esac
  # Exact whole-line comparison (no pattern matching), so a path is never
  # trusted through a prefix, a pattern or a line break.
  while IFS= read -r line || [ -n "$line" ]; do
    [ "$line" = "$root" ] && return 0
  done < "$list"
  return 1
}
