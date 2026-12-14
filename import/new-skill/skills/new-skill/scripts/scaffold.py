#!/usr/bin/env python3
"""Creates a skill repository that follows the new-skill standard, or brings one up to it.

  scaffold.py create DIR --name NAME --owner OWNER [--repo REPO] [--author AUTHOR]
                         [--lang fr|en] [--description TEXT] [--category CATEGORY]
                         [--keywords a,b,c] [--invocation model|user]
  scaffold.py update DIR [--lang fr|en]

create writes every file of a new repository into DIR (empty, or holding only .git).
update rewrites the managed files of an existing one: the workflow, the check script,
the README's install and release blocks, missing .gitignore lines, and the manifests'
standard fields (their descriptions, keywords and version are kept). It prints what
it changed and what needs a person; it never touches skills/ or CHANGELOG.md.

Standard library only.
"""
import argparse
import datetime
import json
import os
import re
import sys

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
MANAGED = [".github/workflows/release.yml", ".github/scripts/check.py"]
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
BLOCK = re.compile(r"<!-- skill-kit:(install|release) (\w+) -->.*?<!-- /skill-kit:\1 -->", re.S)


def asset(*parts):
    with open(os.path.join(ASSETS, *parts), encoding="utf-8") as f:
        return f.read()


def fill(text, values):
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values.get(m.group(1), m.group(0)), text)


def json_str(text):
    return json.dumps(text, ensure_ascii=False)[1:-1]


def write(path, text, mode=None):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    if mode is not None:
        os.chmod(path, mode)


def readme_blocks(lang, values):
    return {b: fill(asset("readme", f"{b}.{lang}.md"), values).strip() for b in ("install", "release")}


def create(args):
    target = os.path.abspath(args.dir)
    if os.path.exists(target) and set(os.listdir(target)) - {".git"}:
        sys.exit(f"{target} is not empty: use `update` for an existing repository")
    if not KEBAB.match(args.name) or len(args.name) > 64 or "claude" in args.name or "anthropic" in args.name:
        sys.exit("--name must be kebab-case, 64 characters at most, without 'claude' or 'anthropic'")
    repo = args.repo or (args.name if args.name.endswith("-skill") else f"{args.name}-skill")
    description = args.description or "TODO: one sentence that says what the skill does."
    keywords = [k.strip() for k in (args.keywords or "").split(",") if k.strip()] or ["skill"]
    values = {
        "NAME": args.name,
        "TITLE": args.name.replace("-", " ").capitalize(),
        "OWNER": args.owner,
        "REPO": repo,
        "AUTHOR": json_str(args.author or args.owner),
        "DESCRIPTION": json_str(description),
        "SKILL_DESCRIPTION": json_str(description),
        "CATEGORY": args.category,
        "INVOCATION": "disable-model-invocation: true\n" if args.invocation == "user" else "",
        "KEYWORDS": json.dumps(keywords, ensure_ascii=False),
        "YEAR": str(datetime.date.today().year),
        "DATE": datetime.date.today().isoformat(),
    }
    tree = os.path.join(ASSETS, "repo")
    for dirpath, _, files in os.walk(tree):
        for f in files:
            src = os.path.join(dirpath, f)
            rel = os.path.relpath(src, tree).replace("__NAME__", args.name).removesuffix(".template")
            write(os.path.join(target, rel), fill(asset("repo", os.path.relpath(src, tree)), values), os.stat(src).st_mode & 0o777)
    plain = dict(values, AUTHOR=args.author or args.owner, DESCRIPTION=description)
    blocks = readme_blocks(args.lang, plain)
    readme = fill(asset("readme", f"README.{args.lang}.md"), dict(plain, INSTALL=blocks["install"], RELEASE=blocks["release"]))
    write(os.path.join(target, "README.md"), readme)
    write(os.path.join(target, "CHANGELOG.md"), fill(asset("changelog", f"CHANGELOG.{args.lang}.md"), values))
    print(f"created {target} ({args.owner}/{repo}, plugin and skill {args.name}, {args.lang})")
    print("next: write skills/%s/SKILL.md, the README's TODO parts and the descriptions, then run "
          "python3 .github/scripts/check.py" % args.name)


def update(args):
    target = os.path.abspath(args.dir)
    plugin_path = os.path.join(target, ".claude-plugin", "plugin.json")
    market_path = os.path.join(target, ".claude-plugin", "marketplace.json")
    if not os.path.exists(plugin_path):
        sys.exit(f"{plugin_path} is missing: not a plugin repository (use `create`)")
    plugin = json.load(open(plugin_path, encoding="utf-8"))
    market = json.load(open(market_path, encoding="utf-8")) if os.path.exists(market_path) else {}
    name = plugin["name"]
    m = re.match(r"https://github\.com/([^/]+)/([^/.]+)", plugin.get("repository") or plugin.get("homepage") or "")
    if not m:
        sys.exit("plugin.json has no repository https://github.com/OWNER/REPO: add it, then run update again")
    owner, repo = m.groups()
    author = (plugin.get("author") or {}).get("name") or owner
    changed, todo = [], []

    for rel in MANAGED:
        src, dst = os.path.join(ASSETS, "repo", rel), os.path.join(target, rel)
        new = asset("repo", rel)
        old = open(dst, encoding="utf-8").read() if os.path.exists(dst) else None
        if old != new:
            write(dst, new, os.stat(src).st_mode & 0o777)
            changed.append(rel)
    workflows = os.path.join(target, ".github", "workflows")
    for f in sorted(os.listdir(workflows)):
        if f != "release.yml":
            todo.append(f".github/workflows/{f}: not part of the standard; delete it if release.yml now does its job")

    # plugin.json: standard keys, in the standard order, existing values kept.
    std = {
        "name": name,
        "version": plugin.get("version", "1.0.0"),
        "description": plugin.get("description", ""),
        "author": plugin.get("author") or {"name": author, "url": f"https://github.com/{owner}"},
        "homepage": plugin.get("homepage") or f"https://github.com/{owner}/{repo}",
        "repository": f"https://github.com/{owner}/{repo}",
        "license": plugin.get("license", "MIT"),
        "keywords": plugin.get("keywords", ["skill"]),
    }
    std.update({k: v for k, v in plugin.items() if k not in std})
    if dump(plugin_path, std, plugin):
        changed.append(".claude-plugin/plugin.json")

    entries = market.get("plugins") or [{}]
    entry = next((p for p in entries if p.get("name") == name), entries[0])
    entry = {"name": name, "source": "./", "description": entry.get("description") or std["description"],
             **{k: v for k, v in entry.items() if k not in ("name", "source", "description", "version")}}
    entry.setdefault("category", "productivity")
    description = (market.get("metadata") or {}).get("description") or market.get("description") or std["description"]
    new_market = {
        "name": repo,
        "owner": market.get("owner") or {"name": author, "url": f"https://github.com/{owner}"},
        "metadata": {**(market.get("metadata") or {}), "description": description},
        "plugins": [entry] + [p for p in entries if p.get("name") not in (name, None)],
    }
    new_market.update({k: v for k, v in market.items() if k not in new_market and k != "description"})
    if dump(market_path, new_market, market):
        changed.append(".claude-plugin/marketplace.json")

    gitignore = os.path.join(target, ".gitignore")
    lines = open(gitignore, encoding="utf-8").read().splitlines() if os.path.exists(gitignore) else []
    missing = [l for l in asset("repo", ".gitignore").splitlines() if l and l not in lines]
    if missing:
        write(gitignore, "\n".join(lines + missing) + "\n")
        changed.append(".gitignore")

    readme_path = os.path.join(target, "README.md")
    readme = open(readme_path, encoding="utf-8").read() if os.path.exists(readme_path) else ""
    found = {b: l for b, l in BLOCK.findall(readme)}
    values = {"NAME": name, "OWNER": owner, "REPO": repo}
    new_readme = readme
    for block in ("install", "release"):
        lang = args.lang or found.get(block) or next(iter(found.values()), None)
        if block not in found:
            todo.append(f"README.md: put the {block} block where it belongs (assets/readme/{block}.{lang or 'fr'}.md, "
                        f"with {{{{NAME}}}}={name}, {{{{OWNER}}}}={owner}, {{{{REPO}}}}={repo}), then run update again")
            continue
        text = readme_blocks(lang, values)[block]
        new_readme = re.sub(rf"<!-- skill-kit:{block} \w+ -->.*?<!-- /skill-kit:{block} -->", lambda _: text, new_readme, flags=re.S)
    if new_readme != readme:
        write(readme_path, new_readme)
        changed.append("README.md")
    for f in ("CHANGELOG.md", "LICENSE"):
        if not os.path.exists(os.path.join(target, f)):
            todo.append(f"{f} is missing")

    print(f"{owner}/{repo} ({name} {std['version']})")
    for c in changed:
        print(f"  updated  {c}")
    for t in todo:
        print(f"  todo     {t}")
    if not changed and not todo:
        print("  already up to date")


def dump(path, new, old):
    if new == old and os.path.exists(path):
        return False
    write(path, json.dumps(new, indent=2, ensure_ascii=False) + "\n")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("create")
    c.add_argument("dir")
    c.add_argument("--name", required=True)
    c.add_argument("--owner", required=True)
    c.add_argument("--repo")
    c.add_argument("--author")
    c.add_argument("--lang", choices=("fr", "en"), default="en")
    c.add_argument("--description")
    c.add_argument("--category", default="productivity")
    c.add_argument("--keywords")
    c.add_argument("--invocation", choices=("model", "user"), default="model",
                   help="user: only a person typing /name starts the skill (references/writing.md)")
    u = sub.add_parser("update")
    u.add_argument("dir")
    u.add_argument("--lang", choices=("fr", "en"))
    args = parser.parse_args()
    create(args) if args.command == "create" else update(args)


if __name__ == "__main__":
    main()
