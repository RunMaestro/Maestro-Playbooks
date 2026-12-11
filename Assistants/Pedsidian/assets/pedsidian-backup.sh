#!/usr/bin/env bash
# pedsidian-backup: date-stamped ZIP backup of the whole vault.
#
# Usage: pedsidian-backup [--dry-run]
#
# Writes <BACKUP_DIR>/<vault name>-YYYY-MM-DD-HHMMSS.zip and prints its path.
# Skips .trash/ and .DS_Store. --dry-run prints the path and writes nothing.
# Override the defaults with PEDSIDIAN_VAULT and PEDSIDIAN_BACKUP_DIR.
set -euo pipefail

vault="${PEDSIDIAN_VAULT:-__VAULT_PATH__}"
dest="${PEDSIDIAN_BACKUP_DIR:-__BACKUP_DIR__}"

if [ ! -d "$vault" ]; then
	echo "pedsidian-backup: no vault at $vault" >&2
	exit 1
fi

name="$(basename "$vault")"
archive="$dest/$name-$(date +%Y-%m-%d-%H%M%S).zip"

if [ "${1:-}" = "--dry-run" ]; then
	echo "$archive"
	exit 0
fi

mkdir -p "$dest"
(cd "$(dirname "$vault")" && zip -qr "$archive" "$name" -x "$name/.trash/*" "*.DS_Store")
echo "$archive"
