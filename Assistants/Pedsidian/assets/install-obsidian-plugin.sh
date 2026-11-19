#!/usr/bin/env bash
# Install one Obsidian community plugin from its latest GitHub release, then
# enable it in the vault's community-plugins.json.
#
# Usage: install-obsidian-plugin.sh <vault> <plugin-id> <owner/repo>
#
# An installed plugin (manifest.json present) is left as it is and only enabled.
# The download is checked: the release's manifest id must equal <plugin-id>.
# Obsidian must be reloaded to load a new plugin, and Restricted mode must be
# off (Settings > Community plugins > Turn on community plugins).
set -euo pipefail

if [ "$#" -ne 3 ]; then
	echo "usage: $0 <vault> <plugin-id> <owner/repo>" >&2
	exit 2
fi
vault=$1
id=$2
repo=$3

if [ ! -d "$vault" ]; then
	echo "no such vault: $vault" >&2
	exit 2
fi

obsidian_dir="$vault/.obsidian"
dest="$obsidian_dir/plugins/$id"
mkdir -p "$obsidian_dir/plugins"

manifest_field() {
	python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get(sys.argv[2],""))' "$1" "$2"
}

if [ -f "$dest/manifest.json" ]; then
	result="SKIP $id: already installed ($(manifest_field "$dest/manifest.json" version))"
else
	tmp=$(mktemp -d)
	trap 'rm -rf "$tmp"' EXIT
	base="https://github.com/$repo/releases/latest/download"
	curl -fsSL "$base/main.js" -o "$tmp/main.js"
	curl -fsSL "$base/manifest.json" -o "$tmp/manifest.json"
	# styles.css is optional; not every plugin ships one.
	curl -fsSL "$base/styles.css" -o "$tmp/styles.css" 2>/dev/null || rm -f "$tmp/styles.css"

	got=$(manifest_field "$tmp/manifest.json" id)
	if [ "$got" != "$id" ]; then
		echo "release manifest id \"$got\" does not match \"$id\"; nothing installed" >&2
		exit 1
	fi
	mkdir -p "$dest"
	cp "$tmp"/* "$dest/"
	result="INSTALLED $id $(manifest_field "$dest/manifest.json" version)"
fi

python3 - "$obsidian_dir/community-plugins.json" "$id" <<'PY'
import json, os, sys
path, plugin_id = sys.argv[1], sys.argv[2]
ids = json.load(open(path)) if os.path.exists(path) else []
if plugin_id not in ids:
	ids.append(plugin_id)
	with open(path, "w") as handle:
		json.dump(ids, handle, indent=2)
PY

echo "$result"
