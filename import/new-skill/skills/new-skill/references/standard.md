# The skill repository standard

One skill, one public GitHub repository, which is at once a Claude Code plugin, its own marketplace, a source for skills.sh (every other agent), and the source of the zip that claude.ai imports. How to write the skill itself is in [`writing.md`](writing.md). Files marked **managed** are written by `scaffold.py` and refreshed by `update`: never edit them in a skill repository, change them in `new-skill`'s `assets/` instead and run `update` everywhere.

## Layout

```
OWNER/REPO
├── .claude-plugin/
│   ├── plugin.json          the version, and the plugin's identity
│   └── marketplace.json     a marketplace that lists this one plugin
├── .github/
│   ├── workflows/release.yml   managed: checks, then releases
│   └── scripts/check.py        managed: the checks, the zip, the release notes
├── skills/NAME/
│   ├── SKILL.md
│   ├── scripts/  references/  assets/   when the skill needs them
├── tests/*.test.sh, tests/*.test.py     optional, all run by the workflow
├── evals/                               optional, cases for `claude plugin eval`
├── CHANGELOG.md
├── README.md                its install and release blocks are managed
├── LICENSE                  MIT
└── .gitignore               dist/, evals/results/, __pycache__/, .DS_Store
```

## Names

| What | Value | Example |
| --- | --- | --- |
| skill (folder and `name:`) | kebab-case, at most 64 characters, no `claude` or `anthropic` | `catch-up` |
| plugin (`plugin.json` `name`) | the skill's name | `catch-up` |
| repository | `NAME-skill`, or `NAME` when it ends in `-skill` | `catch-up-skill`, `new-skill` |
| marketplace (`marketplace.json` `name`) | the repository's name | `catch-up-skill` |
| plugin id | `NAME@REPO` | `catch-up@catch-up-skill` |
| commands | `/NAME:NAME` as a plugin, `/NAME` as a plain skill (and as a plugin when no other command has the name) | `/catch-up` |
| zip | `NAME.zip`, with `NAME/` at its top level | `catch-up.zip` |

## Manifests

`plugin.json`: `name`, `version`, `description`, `author` (`name`, `url`), `homepage`, `repository` (`https://github.com/OWNER/REPO`, from which the checks read the owner and repository), `license`, `keywords`.

`marketplace.json`: `name` (the repository), `owner`, `metadata.description`, and one entry in `plugins` with `name`, `"source": "./"`, `description`, `category`. **No `version` in the entry**: Claude Code takes the version from `plugin.json` and ignores the entry's, which only drifts.

The same one-sentence description goes in `plugin.json`, the marketplace entry, `metadata` and the GitHub repository.

## Versions and releases

- `version` in `plugin.json` is the only version. Claude Code updates an installed plugin only when it changes, so every change to `skills/` raises it: patch for a fix, minor for an addition, major for a breaking change. A change outside `skills/` (README, workflow, tests) does not.
- `CHANGELOG.md` starts with an entry for that version: `## X.Y.Z — YYYY-MM-DD`, then what changed for the people who use the skill. The entry is the release's notes.
- The release is made by the workflow when the version reaches `main`: tag `vX.Y.Z`, title `NAME X.Y.Z`, the changelog entry as notes, marked latest, with one `SKILL.zip` per folder of `skills/`. Nobody creates a tag or a release by hand. A release that exists already only gets the zips it lacks, built from its tag.

## The workflow

`.github/workflows/release.yml`, on every pull request, on every push to `main`, and by hand:

1. **check**: `check.py` (with `--base` on a pull request), `claude plugin validate --strict .` from the published Claude Code package, then every `tests/*.test.sh` and `tests/*.test.py`.
2. **release**, on `main` only and once check has passed: as above.

`check.py` refuses: invalid or incomplete manifests; a frontmatter key given twice; a user-invoked skill (`disable-model-invocation: true`) whose description is not one line of 200 characters at most; a marketplace whose name is not the repository's or whose entry carries a version; a skill folder whose `SKILL.md` frontmatter is not strict YAML, whose `name` is not the folder's, whose description is missing, over 1024 characters or holds angle brackets; no `skills/NAME/` for the plugin; a CHANGELOG whose first entry is not the current version; a README without its managed blocks or the right install commands; a `TODO` left by the scaffold; and, on a pull request, a change to `skills/` without a higher version. It warns about a `SKILL.md` over 500 lines and a model-invoked description over 500 characters.

## README

Sections in this order; the blocks between `skill-kit` markers are managed, the rest is the skill's own.

1. `# NAME`, then one or two sentences: what it does for whom.
2. A usage block with real invocations, then a short explanation.
3. *What it does* / *Ce que fait le skill*, and any section the skill needs (how it works, configuration, where data lives, tests).
4. **Install block** (`<!-- skill-kit:install LANG -->`): *Installation* with three ways (Claude Code plugin, skills.sh for other agents or a plain skill, Claude Desktop and claude.ai), then *Update*.
5. *Compatibility*: a table, one row per capability, Claude Code against Claude Desktop and claude.ai.
6. **Release block** (`<!-- skill-kit:release LANG -->`): how to publish a version.
7. *License*.

`LANG` is `fr` or `en`; a README is in one language, and so is its CHANGELOG.

## Install paths, as the README gives them

Run on 2026-12-14, against Claude Code 2.1.346 and skills 1.11.0:

- `claude plugin install NAME --marketplace OWNER/REPO` from a terminal: adds the marketplace if needed and installs, in one step.
- `/plugin marketplace add OWNER/REPO` then `/plugin install NAME@REPO` in a session, one at a time: pasted together, the second line lands in the first one's field.
- `claude plugin marketplace update REPO && claude plugin update NAME@REPO` to update; a restart applies it. Third-party marketplaces do not update themselves by default.
- `npx skills@latest add OWNER/REPO`: copies `skills/NAME/` (scripts included) for the agents chosen (`-a claude-code cursor codex opencode …`, `-g` for every project), and `npx skills@latest update NAME` updates it. It follows `main`, not the releases. Plugin and skills.sh are exclusive: with both, the skill is there twice.
- claude.ai and Desktop: the release zip, imported from Customize, Skills. GitHub's *Download ZIP* does not work: it adds a folder above the skill.
