#!/usr/bin/env bash
# skills/new-skill/scripts/scaffold.py: init gives a repository that passes check.py once its
# TODOs are written; add puts a skill in the README, the install block and the zips; update is
# idempotent and fixes an old-style repository; the invocation and version rules hold; and the
# managed files of this repository are the ones in assets/.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
scaffold="$here/skills/new-skill/scripts/scaffold.py"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
fail() { echo "FAIL: $*"; exit 1; }
fill_todos() { sed -i 's/^- TODO$/- Something./; s/^| TODO |/| Something |/; s/^TODO: .*/Do it./' "$@"; }
G="git -c user.name=t -c user.email=t@t"

for f in .github/workflows/release.yml .github/scripts/check.py; do
  a=$(sed "s#^\.#dot-#; s#/\.#/dot-#g" <<<"$f")
  cmp -s "$here/$f" "$here/skills/new-skill/assets/repo/$a" || fail "$f differs from assets/repo/$a: run scaffold.py update ."
done
out=$(python3 "$scaffold" update "$here")
grep -q 'already up to date' <<<"$out" || fail "this repository is not up to date: $out"

for lang in fr en; do
  d="$tmp/$lang"
  python3 "$scaffold" init "$d" --owner someone --lang "$lang" --description 'Skills "x": a test.' >/dev/null
  python3 "$scaffold" add "$d" --name demo-thing --description 'Does a thing. Use when the user asks for a thing.' >/dev/null
  python3 "$scaffold" add "$d" --name other --invocation user --description 'Does another thing.' >/dev/null
  r="$d/README.md"
  grep -q 'claude plugin install someone --marketplace someone/skills' "$r" || fail "plugin install ($lang)"
  grep -q 'someone@someone' "$r" || fail "plugin id ($lang)"
  grep -q 'npx skills@latest add someone/skills --skill demo-thing' "$r" || fail "skills.sh ($lang)"
  grep -q 'releases/latest/download/other.zip' "$r" || fail "zip link ($lang)"
  grep -q '| \[demo-thing\](docs/demo-thing.md) | `/demo-thing` .* | Does a thing. |' "$r" || fail "skills table ($lang)"
  grep -q '| \[other\](docs/other.md) | `/other` [a-z]* |' "$r" || fail "user-invoked row ($lang)"
  grep -qx 'disable-model-invocation: true' "$d/skills/other/SKILL.md" || fail "--invocation user ($lang)"
  (cd "$d" && git init -q && git add -A)
  if python3 "$d/.github/scripts/check.py" >/dev/null; then fail "the TODOs of a fresh scaffold must fail the check ($lang)"; fi
  fill_todos "$r" "$d"/skills/*/SKILL.md "$d"/docs/*.md
  (cd "$d" && git add -A)
  python3 "$d/.github/scripts/check.py" >/dev/null || { python3 "$d/.github/scripts/check.py"; fail "check after filling the TODOs ($lang)"; }
  (cd "$d" && python3 .github/scripts/check.py --build dist >/dev/null)
  unzip -l "$d/dist/demo-thing.zip" | grep -q ' demo-thing/SKILL.md$' || fail "zip layout ($lang)"
  [ -f "$d/dist/other.zip" ] || fail "one zip per skill ($lang)"
done

# The invocation and frontmatter rules.
d="$tmp/fr"
sed -i "s/^description: .*/description: \"$(printf 'x%.0s' {1..250})\"/" "$d/skills/other/SKILL.md"
out=$(python3 "$d/.github/scripts/check.py" 2>&1 || true)
grep -q 'user-invoked' <<<"$out" || fail "a long user-invoked description passed"
if python3 -c 'import yaml' 2>/dev/null; then
  printf -- '---\nname: other\nname: twice\ndescription: d\n---\n' > "$d/skills/other/SKILL.md"
  out=$(python3 "$d/.github/scripts/check.py" 2>&1 || true)
  grep -q 'duplicate key' <<<"$out" || fail "a duplicate key passed"
fi
rm -rf "$d/docs/other.md"
out=$(python3 "$d/.github/scripts/check.py" 2>&1 || true)
grep -q 'docs/other.md' <<<"$out" || fail "a skill without its page passed"
mkdir -p "$d/skills/other/assets/.claude-plugin" && echo '{}' > "$d/skills/other/assets/.claude-plugin/plugin.json"
out=$(python3 "$d/.github/scripts/check.py" 2>&1 || true)
grep -q 'hidden files' <<<"$out" || fail "a hidden folder in a skill passed"

# An old-style repository: version in the marketplace, a skills list, no blocks, another workflow.
o="$tmp/old"; mkdir -p "$o/.claude-plugin" "$o/skills/old" "$o/docs" "$o/.github/workflows"
cat > "$o/.claude-plugin/plugin.json" <<'J'
{ "name": "someone", "version": "1.2.0", "description": "Old.", "author": { "name": "someone" }, "repository": "https://github.com/someone/skills", "license": "MIT", "skills": ["./skills/old"] }
J
cat > "$o/.claude-plugin/marketplace.json" <<'J'
{ "name": "someone", "owner": { "name": "someone" }, "description": "Old.", "plugins": [ { "name": "someone", "source": "./", "version": "1.2.0", "description": "Old." } ] }
J
printf -- '---\nname: old\ndescription: Old skill.\n---\nBody.\n' > "$o/skills/old/SKILL.md"
printf '# old\n\nOld.\n' > "$o/docs/old.md"
printf '# Skills\n\n<!-- skill-kit:skills en -->\n<!-- /skill-kit:skills -->\n\n<!-- skill-kit:install en -->\n<!-- /skill-kit:install -->\n\n<!-- skill-kit:release en -->\n<!-- /skill-kit:release -->\n' > "$o/README.md"
printf '# Changelog\n\n## 1.2.0 — 2026-01-01\n\n- Old.\n' > "$o/CHANGELOG.md"
touch "$o/LICENSE" "$o/.github/workflows/zip.yml"
out=$(python3 "$scaffold" update "$o")
grep -q 'todo     .github/workflows/zip.yml' <<<"$out" || fail "update does not flag the other workflow"
(cd "$o" && git init -q && git add -A)
python3 "$o/.github/scripts/check.py" >/dev/null || { python3 "$o/.github/scripts/check.py"; fail "check after update"; }
grep -q '"version"' "$o/.claude-plugin/marketplace.json" && fail "update left a version in the marketplace"
grep -q '"skills":' "$o/.claude-plugin/plugin.json" && fail "update left a skills list in plugin.json"
again=$(python3 "$scaffold" update "$o")
grep -q 'updated' <<<"$again" && fail "update is not idempotent: $again"

# The version rule on a pull request.
(cd "$o" && $G commit -qm base && git branch -q base && echo more >> skills/old/SKILL.md && $G commit -qam change)
if python3 "$o/.github/scripts/check.py" --base base >/dev/null; then fail "a skill change without a new version passed"; fi
echo "scaffold.test.sh: ok"
