#!/usr/bin/env bash
# Install the to-perfection skill by symlinking this repository into an OpenCode
# skills directory. The script never uses sudo, never deletes a real directory,
# and refuses to overwrite anything that is not already a symlink.
set -euo pipefail

usage() {
  cat <<'EOF'
Usage: bash install.sh [TARGET]

TARGET is the skill directory to create as a symlink.
Default: ${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills/to-perfection
EOF
}

case "${1:-}" in
  -h|--help)
    usage
    exit 0
    ;;
esac

if [ "$#" -gt 1 ]; then
  printf 'error: too many arguments\n' >&2
  usage >&2
  exit 2
fi

src_dir=$(CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)

required_files=(
  "SKILL.md"
  "references/audit-matrix.md"
  "references/quality-report-template.md"
)

for rel in "${required_files[@]}"; do
  if [ ! -f "$src_dir/$rel" ] || [ ! -s "$src_dir/$rel" ]; then
    printf 'error: missing or empty file: %s\n' "$src_dir/$rel" >&2
    exit 1
  fi
done

if [ "$#" -eq 1 ]; then
  case "$1" in
    "~")
      : "${HOME:?HOME is not set}"
      target=$HOME
      ;;
    "~/"*)
      : "${HOME:?HOME is not set}"
      target=$HOME/${1#"~/"}
      ;;
    *)
      target=$1
      ;;
  esac
else
  if [ -n "${XDG_CONFIG_HOME:-}" ]; then
    config_home=$XDG_CONFIG_HOME
  else
    : "${HOME:?HOME is not set}"
    config_home=$HOME/.config
  fi
  target=$config_home/opencode/skills/to-perfection
fi

if [ -z "$target" ]; then
  printf 'error: target path is empty\n' >&2
  exit 1
fi

# Strip trailing slashes so a symlink target is never treated as a directory.
while [ "$target" != "/" ] && [ "${target%/}" != "$target" ]; do
  target=${target%/}
done

if [ -e "$target" ] && [ ! -L "$target" ]; then
  printf 'error: target exists and is not a symlink: %s\n' "$target" >&2
  printf 'Move or remove it yourself, then run install.sh again.\n' >&2
  printf 'This installer never deletes or overwrites a real directory.\n' >&2
  exit 1
fi

mkdir -p -- "$(dirname -- "$target")"
ln -sfn -- "$src_dir" "$target"

printf 'Linked %s -> %s\n' "$target" "$src_dir"
printf 'Skill file: %s/SKILL.md\n' "$target"
