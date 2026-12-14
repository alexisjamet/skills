---
name: new-skill
description: "Creates a new Claude skill in its own GitHub repository, installable and released exactly like the user's other skills: Claude Code plugin and marketplace, plain-skill install, claude.ai zip, semantic versions, a CHANGELOG, one README layout, and a GitHub Actions workflow that checks every pull request and publishes each release with its zip. Also brings an existing skill repository up to that standard, and ships a new version of one. Use when the user types /new-skill, asks to create, generate, scaffold or publish a skill or a plugin (« crée un skill », « nouveau skill », « génère un skill »), asks to align or fix the README, install instructions, versioning or release workflow of a skill repository (/new-skill update), or to release a new version of a skill."
allowed-tools: 'Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" *) Bash(python3 .github/scripts/check.py *)'
---

# /new-skill: one standard for every skill repository

Every skill the user publishes lives in its own GitHub repository, laid out, installed, versioned and released the same way. The user should never have to explain that again: this skill holds the standard, and `scripts/scaffold.py` writes it. Do not hand-write the files it generates, and do not improvise install instructions: they come from `assets/readme/` and were checked against the Claude Code CLI.

Read [`references/standard.md`](references/standard.md) once before your first change: it is the specification, and what follows is the procedure.

Three modes, chosen from the request:

| Request | Mode |
| --- | --- |
| `/new-skill` followed by an idea, "create a skill that…" | **create** |
| `/new-skill update [repo or path]`, "align / fix the README / the release of this skill" | **update** |
| "release / publish a new version of the skill", a change to a skill already in the standard | **release** |

## Create

1. **Understand the skill** from the conversation. Ask only what you cannot infer, in one message: what it does and when it should trigger. Then decide, and state in your plan:
   - **name**: kebab-case, short, the command people will type (`/name`); never `claude` or `anthropic` in it;
   - **repository**: `OWNER/<name>-skill` (or `<name>` when the name already ends in `-skill`);
   - **owner**: `gh api user --jq .login`, else the owner of the current repository's `origin`, else ask; **author**: `git config user.name`, else the owner;
   - **language** (`fr` or `en`) of the README and CHANGELOG: the one the user uses with this skill, else the one they are writing in. SKILL.md itself may be in either; write it in the language the skill must answer in when that matters.
2. **Create the repository**, public: plugin users and the zip download need to reach it.
   ```bash
   gh api user/repos -f name=REPO -f description="ONE SENTENCE" -F private=false
   ```
   Check first that it does not exist (`gh api repos/OWNER/REPO`). If the environment only lets you create a private repository, create it private and tell the user to make it public (Settings, General, Danger Zone, Change visibility) before anyone installs it. In a cloud session, attach the new repository to the session before cloning it.
3. **Scaffold** into an empty clone or folder:
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py create DIR --name NAME --owner OWNER --author "AUTHOR" \
     --lang fr --description "ONE SENTENCE" --keywords "k1,k2,k3"
   ```
4. **Write what is the skill's own**, replacing every `TODO` (the check refuses to release while one is left):
   - `skills/NAME/SKILL.md`: see *Writing the skill* below;
   - `README.md`: the pitch, a usage block with real examples, *what it does*, the compatibility table, and any section the skill needs (how it works, configuration, tests). Leave the `skill-kit` blocks as they are;
   - the descriptions in `.claude-plugin/plugin.json` and `marketplace.json`: one sentence, the same in both and in the repository's description; `category` and `keywords` to fit.
   - scripts get tests in `tests/*.test.sh` or `tests/*.test.py`: the workflow runs them all.
5. **Check**, and fix until all pass:
   ```bash
   python3 .github/scripts/check.py && python3 .github/scripts/check.py --build dist
   claude plugin validate --strict .          # when the claude CLI is installed
   ```
6. **Publish**: commit everything as the repository's first commit on `main` and push it. That is the creation of the repository, not a change to review, so no pull request. The workflow then publishes `v1.0.0` with `NAME.zip`. If the session only lets you push another branch, push that one and tell the user to make it the default branch named `main` (or to merge it into `main`), since releases are made from `main`.
7. **Report** in a few lines: the repository URL, the one-line install (`claude plugin install NAME --marketplace OWNER/REPO`), and whether the release is out (`gh api repos/OWNER/REPO/releases/latest --jq '.tag_name, (.assets[].name)'`, once the workflow has run).

## Update

For a skill repository that predates the standard or an older version of it.

1. Run, from its root:
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py update .
   ```
   It rewrites the managed files, normalises the manifests (keeping descriptions, keywords and version), refreshes the README blocks and prints a `todo` line for what needs you.
2. Work through every `todo`:
   - **README without the blocks**: replace its install, update and release sections with `<!-- skill-kit:install LANG -->…<!-- /skill-kit:install -->` and `<!-- skill-kit:release LANG -->…<!-- /skill-kit:release -->` (any content between the markers: update fills it), put the sections in the standard order (references/standard.md), keep the rest of the text, then run update again.
   - **another workflow** that published releases or zips: delete it, the standard one does both. Keep a workflow that does something else.
   - **no CHANGELOG.md**: rebuild it from the releases and tags (`gh api repos/OWNER/REPO/releases`, `git log`), one entry per released version, newest first, in the README's language.
   - tests that only checked what `check.py` now checks (frontmatter, manifests): delete them; keep the others in `tests/`.
3. Check as in *Create*, step 5. A change limited to the repository (README, workflow, manifests) needs no new version; one that touches `skills/` does: see *Release*.
4. Deliver it like any change to that repository: a branch and a pull request, unless the user said otherwise.

## Release

When a change touches `skills/`, it ships with a new version, or plugin users never receive it:

1. raise `version` in `.claude-plugin/plugin.json` (patch for a fix, minor for an addition, major for a breaking change);
2. add `## X.Y.Z — YYYY-MM-DD` at the top of `CHANGELOG.md`, with what changed for the people who use the skill;
3. open the pull request. Once it is merged into `main`, the workflow tags `vX.Y.Z`, publishes the release with those notes and attaches the zip. Never create tags or releases by hand.

On a pull request, the workflow fails when `skills/` changed and the version did not go up.

## Writing the skill

- **Description** (frontmatter): what the skill does and when to use it, in the third person, with the words users will actually type, including the slash command and phrases in the user's language. It decides when the skill triggers, so be concrete and a little pushy. 1024 characters at most, no angle brackets (claude.ai strips them as tags); quote it as one YAML string.
- **Body**: instructions to Claude, imperative, explaining the why. Under 500 lines; move long reference material to `references/`, templates to `assets/`, deterministic work to `scripts/`, and say when to read or run each, with `${CLAUDE_SKILL_DIR}/…` paths.
- **allowed-tools**: one space-separated string listing only what the skill needs without prompting, such as its own scripts.
- Say what happens outside Claude Code (claude.ai and Desktop have no local repository and no `gh`), and mirror it in the README's compatibility table.
