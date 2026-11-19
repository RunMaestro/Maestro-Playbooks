#!/usr/bin/env bash
# pedsidian-save: save whatever is piped in as a new Content Farm note.
#
# Usage: <content> | pedsidian-save [--dry-run] <tag> [title]
#
# Writes <vault>/Content Farm/Inbox/YYYY-MM-DD-<slug>.md with front matter
# (created, tags, consumed: false) and prints its path. Never overwrites: a
# name already taken gets -2, -3, ... appended. --dry-run prints the path and
# writes nothing. Override the vault with PEDSIDIAN_VAULT.
#
# Example: curl -s https://example.com/post | pedsidian-save reading "Example post"
set -euo pipefail

vault="${PEDSIDIAN_VAULT:-__VAULT_PATH__}"
dry_run=0
if [ "${1:-}" = "--dry-run" ]; then
	dry_run=1
	shift
fi

if [ "$#" -lt 1 ] || [ -t 0 ]; then
	echo "usage: <content> | pedsidian-save [--dry-run] <tag> [title]" >&2
	exit 2
fi
tag="$1"
title="${2:-$tag}"

slug=$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]' | tr -cs 'a-z0-9' '-' | sed 's/^-//; s/-$//')
[ -n "$slug" ] || slug="note"
today=$(date +%Y-%m-%d)
inbox="$vault/Content Farm/Inbox"

target="$inbox/$today-$slug.md"
n=2
while [ -e "$target" ]; do
	target="$inbox/$today-$slug-$n.md"
	n=$((n + 1))
done

if [ "$dry_run" -eq 1 ]; then
	cat >/dev/null
	echo "$target"
	exit 0
fi

mkdir -p "$inbox"
{
	printf -- '---\ncreated: %s\ntags:\n  - %s\nconsumed: false\n---\n\n# %s\n\n' "$today" "$tag" "$title"
	cat
} >"$target"
echo "$target"
