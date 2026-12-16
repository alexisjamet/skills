# The skills repository standard

All of a person's skills live in one public GitHub repository, `OWNER/skills`, which is at once a Claude Code plugin, its own marketplace, a source for skills.sh (every other agent), and the source of one claude.ai zip per skill. How to write a skill is in [`writing.md`](writing.md). Files marked **managed** are written by `scaffold.py` and refreshed by `update`: change them in `skills/new-skill/assets/`, then run `update`.

## Layout

```
OWNER/skills
├── .claude-plugin/
│   ├── plugin.json          the version, and the plugin's identity
│   └── marketplace.json     a marketplace that lists this one plugin
├── .github/
│   ├── workflows/release.yml   managed: checks, then releases
│   └── scripts/check.py        managed: the checks, the zips, the release notes
├── skills/NAME/             one folder per skill, all part of the plugin
│   ├── SKILL.md
│   └── scripts/  references/  assets/   when the skill needs them
├── docs/NAME.md             the skill's page for people
├── docs/history/NAME.md     changelog of a skill from before it joined, when it has one
├── tests/*.test.sh, tests/*.test.py     all run by the workflow
├── evals/                               optional, cases for `claude plugin eval`
├── CHANGELOG.md
├── README.md                its skills, install and release blocks are managed
├── LICENSE                  MIT
└── .gitignore               dist/, evals/results/, __pycache__/, .DS_Store
```

## Names

| What | Value | Example |
| --- | --- | --- |
| repository | `OWNER/skills` | `alexisjamet/skills` |
| plugin (`plugin.json` `name`) and marketplace (`marketplace.json` `name`) | the owner, lower case | `alexisjamet` |
| plugin id | `PLUGIN@MARKETPLACE` | `alexisjamet@alexisjamet` |
| skill (folder and `name:`) | kebab-case, at most 64 characters, no `claude` or `anthropic` | `catchup` |
| commands | `/PLUGIN:NAME` as a plugin, `/NAME` as well when no other command has that name, and with skills.sh | `/catchup` |
| zip | `NAME.zip`, with `NAME/` at its top level | `catchup.zip` |

## Manifests

`plugin.json`: `name`, `version`, `description`, `author` (`name`, `url`), `homepage`, `repository` (`https://github.com/OWNER/REPO`, from which the checks read the owner and repository), `license`, `keywords`. No `skills` list: every folder of `skills/` is part of the plugin.

`marketplace.json`: `name`, `owner`, `metadata.description`, and one entry in `plugins` with `name`, `"source": "./"`, `description`, `category`. **No `version` in the entry**: Claude Code takes the version from `plugin.json` and ignores the entry's, which only drifts.

## Versions and releases

- `version` in `plugin.json` is the only version, shared by all the skills. Claude Code updates an installed plugin only when it changes, so every change to `skills/` raises it: patch for a fix, minor for an addition (a new skill included), major for a breaking change. A change outside `skills/` (README, docs, workflow, tests) does not.
- `CHANGELOG.md` starts with an entry for that version: `## X.Y.Z — YYYY-MM-DD`, then what changed for the people who use the skills, each line naming its skill. The entry is the release's notes.
- The release is made by the workflow when the version reaches `main`: tag `vX.Y.Z`, title `PLUGIN X.Y.Z`, the changelog entry as notes, marked latest, with one `NAME.zip` per folder of `skills/`, so `releases/latest/download/NAME.zip` always serves the latest of each. Nobody creates a tag or a release by hand. A release that exists already only gets the zips it lacks, built from its tag.

## The workflow

`.github/workflows/release.yml`, on every pull request, on every push to `main`, and by hand:

1. **check**: `check.py` (with `--base` on a pull request), `claude plugin validate --strict .` from the published Claude Code package, then every `tests/*.test.sh` and `tests/*.test.py`.
2. **release**, on `main` only and once check has passed: as above.

`check.py` refuses: invalid or incomplete manifests, a `skills` list in `plugin.json`, a marketplace entry that is missing or carries a version; a `SKILL.md` whose frontmatter is not strict YAML or repeats a key, whose `name` is not its folder's, whose description is missing, over 1024 characters or holds angle brackets, or whose frontmatter has a key outside those of Anthropic's skill validator (`disable-model-invocation`, `argument-hint`…: claude.ai refuses the marketplace); a hidden file or folder in a skill; a skill without `docs/NAME.md`; a CHANGELOG whose first entry is not the current version; a README without its managed blocks, its install commands, or each skill's page link and zip; a `TODO` left by the scaffold; and, on a pull request, a change to `skills/` without a higher version. It warns about a `SKILL.md` over 500 lines and a description over 500 characters.

## README

Sections in this order; the blocks between `skill-kit` markers are managed, the rest is the repository's own.

1. `# TITLE`, then one or two sentences: what these skills are for.
2. **Skills block** (`<!-- skill-kit:skills LANG -->`): a table, one row per skill, linking its page, saying who starts it (typed only, or typed and automatic) and what it does (the description's first sentence).
3. **Install block** (`<!-- skill-kit:install LANG -->`): *Installation* with three ways (Claude Code plugin, skills.sh for other agents or some skills only, one zip per skill for Claude Desktop and claude.ai), then *Update*.
4. **Release block** (`<!-- skill-kit:release LANG -->`): adding a skill and publishing a version.
5. *License*.

`LANG` is `fr` or `en`; the README and CHANGELOG are in one language. Each `docs/NAME.md` is in the language that suits its skill: usage with real invocations, what it does, a compatibility table (Claude Code against Claude Desktop and claude.ai), and a link back to the README's install section.

## Install paths, as the README gives them

Run on 2026-12-14, against Claude Code 2.1.346 and skills 1.11.0:

- `claude plugin install PLUGIN --marketplace OWNER/REPO` from a terminal: adds the marketplace if needed and installs every skill, in one step.
- `/plugin marketplace add OWNER/REPO` then `/plugin install PLUGIN@MARKETPLACE` in a session, one at a time: pasted together, the second line lands in the first one's field.
- `claude plugin marketplace update MARKETPLACE && claude plugin update PLUGIN@MARKETPLACE` to update; a restart applies it. Third-party marketplaces do not update themselves by default.
- `npx skills@latest add OWNER/REPO` asks which skills and which agents; `--skill NAME` takes one, `-a claude-code cursor codex opencode …` picks the agents, `-g` installs for every project. Scripts are copied with the skill. `npx skills@latest update` updates, and does not add skills published since: run `add` again for those. It follows `main`, not the releases. Plugin and skills.sh are exclusive: with both, each skill is there twice.
- claude.ai and Desktop: the skill's release zip, imported from Customize, Skills. GitHub's *Download ZIP* does not work: it holds the whole repository.
