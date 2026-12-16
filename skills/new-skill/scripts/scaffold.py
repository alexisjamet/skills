#!/usr/bin/env python3
"""Creates and maintains a skills repository that follows the new-skill standard:
one GitHub repository, one Claude Code plugin and marketplace, every skill in skills/.

  scaffold.py init DIR --owner OWNER [--repo skills] [--plugin NAME] [--author AUTHOR]
                       [--lang fr|en] [--title TEXT] [--description TEXT]
  scaffold.py add ROOT --name NAME --description TEXT [--invocation model|user] [--lang fr|en]
  scaffold.py update ROOT [--lang fr|en]

init writes a new, empty repository into DIR (empty, or holding only .git).
add creates skills/NAME/SKILL.md and docs/NAME.md, then runs update.
update rewrites the managed files (the workflow, the check script, the README's skills,
install and release blocks, missing .gitignore lines) and the manifests' standard fields,
keeping descriptions, keywords and version. It prints what it changed and a `todo` line
for what needs a person; it never touches an existing SKILL.md, docs page or CHANGELOG.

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
BLOCKS = ("skills", "install", "release")
TABLE = {
    "fr": ("| Skill | Lancement | Ce qu'il fait |", "`/{n}` ou automatique", "`/{n}` seulement"),
    "en": ("| Skill | Started by | What it does |", "`/{n}` or automatically", "`/{n}` only"),
}
TRIGGER = re.compile(r"\s+(Use when|Use it when|À utiliser|A utiliser)\b.*$", re.S)


def asset(*parts):
    with open(os.path.join(ASSETS, *parts), encoding="utf-8") as f:
        return f.read()


# Hidden files and folders sit in assets/repo/ as dot-NAME: a skill that carries a
# .claude-plugin/ or a .github/ of its own fails claude.ai's marketplace validation.
def stored(rel):
    return "/".join("dot-" + p[1:] if p.startswith(".") else p for p in rel.split("/"))


def served(rel):
    return "/".join("." + p[4:] if p.startswith("dot-") else p for p in rel.replace(os.sep, "/").split("/"))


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


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump_json(path, new, old):
    if new == old and os.path.exists(path):
        return False
    write(path, json.dumps(new, indent=2, ensure_ascii=False) + "\n")
    return True


def skill_frontmatter(root, name):
    """name, description and invocation of a skill, read without PyYAML (simple frontmatter only)."""
    text = open(os.path.join(root, "skills", name, "SKILL.md"), encoding="utf-8").read()
    block = text[4:text.find("\n---", 4)] if text.startswith("---\n") else ""
    data = {}
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            v = m.group(2).strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = json.loads(v) if v[0] == '"' else v[1:-1]
            data[m.group(1)] = v
    return data


def summary(description):
    """What the skill does, without its triggers: the description's first sentence."""
    text = TRIGGER.sub("", description).strip()
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    return (m.group(1) if m else text).rstrip(".") + "."


def skills_block(root, lang):
    head, auto, typed = TABLE[lang]
    rows = [head, "| --- | --- | --- |"]
    for name in skill_names(root):
        fm = skill_frontmatter(root, name)
        started = (typed if str(fm.get("disable-model-invocation", "")).lower() == "true" else auto).format(n=name)
        rows.append(f"| [{name}](docs/{name}.md) | {started} | {summary(fm.get('description', ''))} |")
    return f"<!-- skill-kit:skills {lang} -->\n" + "\n".join(rows) + "\n<!-- /skill-kit:skills -->"


def skill_names(root):
    d = os.path.join(root, "skills")
    return sorted(n for n in os.listdir(d) if os.path.isfile(os.path.join(d, n, "SKILL.md"))) if os.path.isdir(d) else []


def install_block(root, lang, values):
    names = skill_names(root)
    zips = "\n".join(f"   - [{n}.zip](https://github.com/{values['OWNER']}/{values['REPO']}/releases/latest/download/{n}.zip)" for n in names)
    return fill(asset("readme", f"install.{lang}.md"), dict(values, ZIPS=zips, EXAMPLE=names[0] if names else "NAME")).strip()


def repo_values(root):
    plugin = read_json(os.path.join(root, ".claude-plugin", "plugin.json"))
    m = re.match(r"https://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", plugin.get("repository") or plugin.get("homepage") or "")
    if not m:
        sys.exit("plugin.json has no repository https://github.com/OWNER/REPO: add it, then run again")
    market_path = os.path.join(root, ".claude-plugin", "marketplace.json")
    market = read_json(market_path) if os.path.exists(market_path) else {}
    return {"PLUGIN": plugin["name"], "MARKET": market.get("name") or plugin["name"], "OWNER": m.group(1), "REPO": m.group(2)}


def init(args):
    target = os.path.abspath(args.dir)
    if os.path.exists(target) and set(os.listdir(target)) - {".git"}:
        sys.exit(f"{target} is not empty: use `update` for an existing repository")
    plugin = args.plugin or args.owner.lower()
    if not KEBAB.match(plugin):
        sys.exit("--plugin must be kebab-case")
    description = args.description or "TODO: one sentence that says what these skills are for."
    author = args.author or args.owner
    values = {
        "PLUGIN": plugin, "MARKET": plugin, "OWNER": args.owner, "REPO": args.repo,
        "AUTHOR": json_str(author), "DESCRIPTION": json_str(description),
        "YEAR": str(datetime.date.today().year), "DATE": datetime.date.today().isoformat(),
    }
    tree = os.path.join(ASSETS, "repo")
    for dirpath, _, files in os.walk(tree):
        for f in files:
            src = os.path.join(dirpath, f)
            rel = os.path.relpath(src, tree)
            text = fill(asset("repo", rel), values if rel.endswith(".json") else dict(values, AUTHOR=author))
            write(os.path.join(target, served(rel)), text, os.stat(src).st_mode & 0o777)
    title = args.title or f"{args.owner} skills"
    write(os.path.join(target, "README.md"), fill(asset("readme", f"README.{args.lang}.md"), {"TITLE": title, "DESCRIPTION": description}))
    write(os.path.join(target, "CHANGELOG.md"), fill(asset("changelog", f"CHANGELOG.{args.lang}.md"), values))
    os.makedirs(os.path.join(target, "skills"), exist_ok=True)
    print(f"created {target} ({args.owner}/{args.repo}, plugin {plugin}@{plugin}, {args.lang})")
    print("next: scaffold.py add for each skill, then python3 .github/scripts/check.py")


def add(args):
    root = os.path.abspath(args.root)
    if not KEBAB.match(args.name) or len(args.name) > 64 or "claude" in args.name or "anthropic" in args.name:
        sys.exit("--name must be kebab-case, 64 characters at most, without 'claude' or 'anthropic'")
    skill = os.path.join(root, "skills", args.name, "SKILL.md")
    if os.path.exists(skill):
        sys.exit(f"skills/{args.name} exists already")
    lang = args.lang or readme_lang(root) or "en"
    values = {
        "NAME": args.name,
        "TITLE": args.name.replace("-", " ").capitalize(),
        "DESCRIPTION": args.description,
        "SKILL_DESCRIPTION": json_str(args.description),
        "INVOCATION": "disable-model-invocation: true\n" if args.invocation == "user" else "",
    }
    write(skill, fill(asset("skill", "SKILL.md.template"), values))
    doc = os.path.join(root, "docs", f"{args.name}.md")
    if not os.path.exists(doc):
        write(doc, fill(asset("skill", f"doc.{lang}.md"), values))
    print(f"added skills/{args.name}/SKILL.md and docs/{args.name}.md ({args.invocation}-invoked)")
    update(argparse.Namespace(root=root, lang=args.lang))


def readme_lang(root):
    path = os.path.join(root, "README.md")
    if not os.path.exists(path):
        return None
    m = re.search(r"<!-- skill-kit:\w+ (\w+) -->", open(path, encoding="utf-8").read())
    return m.group(1) if m else None


def update(args):
    root = os.path.abspath(args.root)
    values = repo_values(root)
    changed, todo = [], []

    for rel in MANAGED:
        src, dst = os.path.join(ASSETS, "repo", stored(rel)), os.path.join(root, rel)
        new = asset("repo", stored(rel))
        old = open(dst, encoding="utf-8").read() if os.path.exists(dst) else None
        if old != new:
            write(dst, new, os.stat(src).st_mode & 0o777)
            changed.append(rel)
    workflows = os.path.join(root, ".github", "workflows")
    for f in sorted(os.listdir(workflows)):
        if f != "release.yml":
            todo.append(f".github/workflows/{f}: not part of the standard; delete it if release.yml now does its job")

    # plugin.json: standard keys, in the standard order, existing values kept.
    plugin_path = os.path.join(root, ".claude-plugin", "plugin.json")
    plugin = read_json(plugin_path)
    owner, repo = values["OWNER"], values["REPO"]
    author = (plugin.get("author") or {}).get("name") or owner
    std = {
        "name": plugin["name"],
        "version": plugin.get("version", "1.0.0"),
        "description": plugin.get("description", ""),
        "author": plugin.get("author") or {"name": author, "url": f"https://github.com/{owner}"},
        "homepage": plugin.get("homepage") or f"https://github.com/{owner}/{repo}",
        "repository": f"https://github.com/{owner}/{repo}",
        "license": plugin.get("license", "MIT"),
        "keywords": plugin.get("keywords", ["skills"]),
    }
    std.update({k: v for k, v in plugin.items() if k not in std and k != "skills"})
    if dump_json(plugin_path, std, plugin):
        changed.append(".claude-plugin/plugin.json")

    market_path = os.path.join(root, ".claude-plugin", "marketplace.json")
    market = read_json(market_path) if os.path.exists(market_path) else {}
    entries = market.get("plugins") or [{}]
    entry = next((p for p in entries if p.get("name") == std["name"]), entries[0])
    entry = {"name": std["name"], "source": "./", "description": entry.get("description") or std["description"],
             **{k: v for k, v in entry.items() if k not in ("name", "source", "description", "version")}}
    entry.setdefault("category", "productivity")
    description = (market.get("metadata") or {}).get("description") or market.get("description") or std["description"]
    new_market = {
        "name": values["MARKET"],
        "owner": market.get("owner") or {"name": author, "url": f"https://github.com/{owner}"},
        "metadata": {**(market.get("metadata") or {}), "description": description},
        "plugins": [entry] + [p for p in entries if p.get("name") not in (std["name"], None)],
    }
    new_market.update({k: v for k, v in market.items() if k not in new_market and k != "description"})
    if dump_json(market_path, new_market, market):
        changed.append(".claude-plugin/marketplace.json")

    gitignore = os.path.join(root, ".gitignore")
    lines = open(gitignore, encoding="utf-8").read().splitlines() if os.path.exists(gitignore) else []
    missing = [l for l in asset("repo", stored(".gitignore")).splitlines() if l and l not in lines]
    if missing:
        write(gitignore, "\n".join(lines + missing) + "\n")
        changed.append(".gitignore")

    readme_path = os.path.join(root, "README.md")
    readme = open(readme_path, encoding="utf-8").read() if os.path.exists(readme_path) else ""
    found = dict(re.findall(r"<!-- skill-kit:(\w+) (\w+) -->", readme))
    new_readme = readme
    for block in BLOCKS:
        lang = args.lang or found.get(block) or next(iter(found.values()), None)
        if block not in found:
            todo.append(f"README.md: add <!-- skill-kit:{block} {lang or 'fr'} --> and <!-- /skill-kit:{block} --> where the {block} "
                        "section belongs, then run update again")
            continue
        if block == "skills":
            text = skills_block(root, lang)
        elif block == "install":
            text = install_block(root, lang, values)
        else:
            text = fill(asset("readme", f"release.{lang}.md"), values).strip()
        new_readme = re.sub(rf"<!-- skill-kit:{block} \w+ -->.*?<!-- /skill-kit:{block} -->", lambda _: text, new_readme, flags=re.S)
    if new_readme != readme:
        write(readme_path, new_readme)
        changed.append("README.md")

    for name in skill_names(root):
        if not os.path.exists(os.path.join(root, "docs", f"{name}.md")):
            todo.append(f"docs/{name}.md is missing: the skill's page for people (assets/skill/doc.LANG.md)")
    for f in ("CHANGELOG.md", "LICENSE"):
        if not os.path.exists(os.path.join(root, f)):
            todo.append(f"{f} is missing")

    print(f"{owner}/{repo} ({std['name']} {std['version']}: {', '.join(skill_names(root)) or 'no skill yet'})")
    for c in changed:
        print(f"  updated  {c}")
    for t in todo:
        print(f"  todo     {t}")
    if not changed and not todo:
        print("  already up to date")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    i = sub.add_parser("init")
    i.add_argument("dir")
    i.add_argument("--owner", required=True)
    i.add_argument("--repo", default="skills")
    i.add_argument("--plugin", help="plugin and marketplace name (default: the owner)")
    i.add_argument("--author")
    i.add_argument("--lang", choices=("fr", "en"), default="en")
    i.add_argument("--title")
    i.add_argument("--description")
    a = sub.add_parser("add")
    a.add_argument("root")
    a.add_argument("--name", required=True)
    a.add_argument("--description", required=True)
    a.add_argument("--invocation", choices=("model", "user"), default="model",
                   help="user: only a person typing /name starts the skill (references/writing.md)")
    a.add_argument("--lang", choices=("fr", "en"))
    u = sub.add_parser("update")
    u.add_argument("root")
    u.add_argument("--lang", choices=("fr", "en"))
    args = parser.parse_args()
    {"init": init, "add": add, "update": update}[args.command](args)


if __name__ == "__main__":
    main()
