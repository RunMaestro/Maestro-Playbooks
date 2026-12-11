#!/usr/bin/env bash
# pedsidian-journal-context: print the last N days of journal entries, oldest
# first: your daily notes (Journal/) and the agent's (__AGENT_FOLDER__/Journal/).
#
# Usage: pedsidian-journal-context [days]     (default 7)
#
# Pipe it into an agent or a Fabric pattern to hand it recent context.
# Override the vault with PEDSIDIAN_VAULT.
set -euo pipefail

vault="${PEDSIDIAN_VAULT:-__VAULT_PATH__}"
days="${1:-7}"

case "$days" in
	'' | *[!0-9]*)
		echo "usage: pedsidian-journal-context [days]" >&2
		exit 2
		;;
esac

# The date N days ago, on macOS (BSD date) or Linux (GNU date).
day_offset() {
	date -v-"$1"d +%Y-%m-%d 2>/dev/null || date -d "-$1 day" +%Y-%m-%d
}

found=0
for dir in "$vault/Journal" "$vault/__AGENT_FOLDER__/Journal"; do
	[ -d "$dir" ] || continue
	i=$((days - 1))
	while [ "$i" -ge 0 ]; do
		file="$dir/$(day_offset "$i").md"
		if [ -f "$file" ]; then
			echo "===== ${file#"$vault"/} ====="
			cat "$file"
			echo
			found=$((found + 1))
		fi
		i=$((i - 1))
	done
done

if [ "$found" -eq 0 ]; then
	echo "pedsidian-journal-context: no journal entries in the last $days day(s)" >&2
fi
