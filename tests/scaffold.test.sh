#!/usr/bin/env bash
# scaffold.py create gives a repository that passes check.py and builds its zip;
# update brings an old-style repository up to the standard and is idempotent;
# the managed files of this repository are the ones in assets/.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
scaffold="$here/skills/new-skill/scripts/scaffold.py"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*"; exit 1; }

for f in .github/workflows/release.yml .github/scripts/check.py; do
  cmp -s "$here/$f" "$here/skills/new-skill/assets/repo/$f" || fail "$f differs from assets/repo/$f: run scaffold.py update ."
done

for lang in fr en; do
  d="$tmp/$lang"
  python3 "$scaffold" create "$d" --name demo-thing --owner someone --lang "$lang" --description 'Does "x": a test.' >/dev/null
  [ -f "$d/skills/demo-thing/SKILL.md" ] || fail "no SKILL.md ($lang)"
  grep -q 'claude plugin install demo-thing --marketplace someone/demo-thing-skill' "$d/README.md" || fail "install command ($lang)"
  (cd "$d" && git init -q && git add -A)
  if python3 "$d/.github/scripts/check.py" >/dev/null; then fail "the TODOs of a fresh scaffold must fail the check ($lang)"; fi
  sed -i 's/^- TODO$/- Something./; s/^| TODO |/| Something |/; s/^TODO: .*/Do it./' "$d/README.md" "$d/skills/demo-thing/SKILL.md"
  python3 "$d/.github/scripts/check.py" >/dev/null || { python3 "$d/.github/scripts/check.py"; fail "check after filling the TODOs ($lang)"; }
  (cd "$d" && python3 .github/scripts/check.py --build dist >/dev/null)
  unzip -l "$d/dist/demo-thing.zip" | grep -q ' demo-thing/SKILL.md$' || fail "zip layout ($lang)"
done

# An old-style repository: version in the marketplace, no blocks, another workflow.
o="$tmp/old"; mkdir -p "$o/.claude-plugin" "$o/skills/old/" "$o/.github/workflows"
cat > "$o/.claude-plugin/plugin.json" <<'J'
{ "name": "old", "version": "1.2.0", "description": "Old.", "author": { "name": "someone" }, "repository": "https://github.com/someone/old-skill", "license": "MIT" }
J
cat > "$o/.claude-plugin/marketplace.json" <<'J'
{ "name": "old-skill", "owner": { "name": "someone" }, "description": "Old.", "plugins": [ { "name": "old", "source": "./", "version": "1.2.0", "description": "Old." } ] }
J
printf -- '---\nname: old\ndescription: Old skill.\n---\nBody.\n' > "$o/skills/old/SKILL.md"
printf '# old\n\n<!-- skill-kit:install en -->\n<!-- /skill-kit:install -->\n\n<!-- skill-kit:release en -->\n<!-- /skill-kit:release -->\n' > "$o/README.md"
printf '# Changelog\n\n## 1.2.0 — 2026-01-01\n\n- Old.\n' > "$o/CHANGELOG.md"
touch "$o/LICENSE" "$o/.github/workflows/zip.yml"
out=$(python3 "$scaffold" update "$o")
grep -q 'todo     .github/workflows/zip.yml' <<<"$out" || fail "update does not flag the other workflow"
(cd "$o" && git init -q && git add -A)
python3 "$o/.github/scripts/check.py" >/dev/null || { python3 "$o/.github/scripts/check.py"; fail "check after update"; }
grep -q '"version"' "$o/.claude-plugin/marketplace.json" && fail "update left a version in the marketplace"
again=$(python3 "$scaffold" update "$o")
grep -q 'updated' <<<"$again" && fail "update is not idempotent: $again"

# The version rule on a pull request.
(cd "$o" && git -c user.name=t -c user.email=t@t commit -qm base && git branch -q base && echo more >> skills/old/SKILL.md && git -c user.name=t -c user.email=t@t commit -qam change)
if python3 "$o/.github/scripts/check.py" --base base >/dev/null; then fail "a skill change without a new version passed"; fi
echo "scaffold.test.sh: ok"
