#!/usr/bin/env bash
# Builds the skills into dist/:
#
#   dist/<name>/                 one self-contained folder per skill in skills/
#   dist/<name>.zip              that folder zipped, with the folder at the zip's root —
#                                the layout Claude and other apps expect when a skill is
#                                uploaded
#   dist/egm-openspec-skills.zip every skill folder at the root, to unzip into a
#                                project's .agents/skills/ (or .claude/skills/)
#
# scripts/bundle_skills.py makes each skill self-contained: files it uses from another
# skill are copied into its references/ folder, and links to other skills name them. The
# repository's LICENSE, which includes the third-party notices, is added to every built skill.
set -euo pipefail
cd "$(dirname "$0")/.."

out="dist"
rm -rf "$out"
mkdir -p "$out"

python3 scripts/bundle_skills.py skills "$out"

find "$out" -name '.DS_Store' -delete
names=()
for dir in "$out"/*/; do
  name="$(basename "$dir")"
  names+=("$name")
  cp LICENSE "$out/$name/LICENSE"
  (cd "$out" && zip -q -r -X "$name.zip" "$name")
done
(cd "$out" && zip -q -r -X egm-openspec-skills.zip "${names[@]}")

ls -l "$out"/*.zip
