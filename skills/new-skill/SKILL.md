---
name: new-skill
description: "Create, align or release a skill repository on the shared standard: plugin, skills.sh, claude.ai zip, versions, release workflow."
disable-model-invocation: true
argument-hint: "[idea for a new skill | update | release]"
allowed-tools: 'Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" *) Bash(python3 .github/scripts/check.py *)'
---

# /new-skill: one standard for every skill repository

Every skill the user publishes lives in its own GitHub repository, laid out, installed, versioned and released the same way. `scripts/scaffold.py` writes that standard and `.github/scripts/check.py` enforces it; the install instructions come from `assets/readme/`, checked against the real CLIs. Let them do their part: generate, then write only what is the skill's own.

`scaffold.py` is in this skill's directory (`${CLAUDE_SKILL_DIR}`). [`references/standard.md`](references/standard.md) is the specification: read it before changing a repository's layout, manifests or workflow.

Pick the mode from what follows `/new-skill`:

| Argument | Mode |
| --- | --- |
| an idea, a description of a skill | **Create** |
| `update`, optionally a repository or a path | **Update** |
| `release` | **Release** |

## Create

1. **Settle the skill.** From the conversation, work out what the skill does and when it runs; ask the user, in one message, only for what you cannot infer. Then decide and state:
   - **invocation**, with the test in [`references/writing.md`](references/writing.md), section 1: model-invoked, or user-invoked for a skill that only runs when typed or that acts outward;
   - **name**: kebab-case, short, the command people will type, without `claude` or `anthropic`;
   - **repository**: `OWNER/<name>-skill`, or `OWNER/<name>` when the name already ends in `-skill`;
   - **owner**: `gh api user --jq .login`, else the owner of the current repository's `origin`; **author**: `git config user.name`, else the owner;
   - **language** of the README and CHANGELOG, `fr` or `en`: the one the user uses with this skill.

   Done when each of these has a value the user has seen.
2. **Create the repository**, public, since plugin users, skills.sh and the zip download all need to reach it. Check that `gh api repos/OWNER/REPO` answers 404, then:
   ```bash
   gh api user/repos -f name=REPO -f description="ONE SENTENCE" -F private=false
   ```
   Where the environment allows only private repositories, create it private and tell the user to make it public (Settings, General, Danger Zone, Change visibility) before anyone installs it. In a cloud session, attach the new repository to the session. Done when the empty repository exists and you can push to it.
3. **Scaffold** into the empty clone:
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py create DIR --name NAME --owner OWNER --author "AUTHOR" \
     --lang fr --invocation model --description "ONE SENTENCE" --keywords "k1,k2,k3"
   ```
4. **Write what is the skill's own**, following [`references/writing.md`](references/writing.md):
   - `skills/NAME/SKILL.md`: description, steps with their completion criteria, `references/` and `scripts/` as the branches need;
   - `README.md`: the pitch, a usage block with real invocations, *what it does*, the compatibility table, and the sections the skill needs. The `skill-kit` blocks stay as generated;
   - the one-sentence description, identical in `plugin.json`, the marketplace entry, `metadata` and the GitHub repository; `category` and `keywords` to fit;
   - a test in `tests/*.test.sh` or `tests/*.test.py` for each script.

   Done when the writing checklist at the end of `references/writing.md` is all yes and no `TODO` is left.
5. **Check**: `python3 .github/scripts/check.py`, `python3 .github/scripts/check.py --build dist`, and `claude plugin validate --strict .` when the `claude` CLI is installed. Done when all three pass.
6. **Publish**: commit everything as the repository's first commit on `main` and push it; this is the repository's creation, so it goes straight to `main`. The workflow then publishes `v1.0.0` with `NAME.zip`. Where the session may push only another branch, push that one and ask the user to make it `main`, since releases are made from `main`. Done when the release exists: `gh api repos/OWNER/REPO/releases/latest --jq '.tag_name, (.assets[].name)'`.
7. **Report** in three lines: the repository URL, `claude plugin install NAME --marketplace OWNER/REPO`, and the release.

## Update

For a repository that predates the standard or an older version of it.

1. From its root, run `python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py update .`. It rewrites the managed files, normalises the manifests (descriptions, keywords and version kept), refreshes the README blocks, and prints a `todo` line for each thing that needs you.
2. Resolve every `todo`:
   - **README without its blocks**: put `<!-- skill-kit:install LANG -->` … `<!-- /skill-kit:install -->` where the install and update sections were, and `<!-- skill-kit:release LANG -->` … `<!-- /skill-kit:release -->` where the release section was (the content between the markers is filled in by `update`), order the sections as `references/standard.md` says, and run `update` again;
   - **another workflow** that publishes releases or zips: delete it, the standard one does both; a workflow with another job stays;
   - **no CHANGELOG.md**: rebuild it from `gh api repos/OWNER/REPO/releases` and `git log`, one entry per released version, newest first, in the README's language;
   - **tests that only check frontmatter or manifests**: delete them, `check.py` covers both.
3. Review each `SKILL.md` against [`references/writing.md`](references/writing.md), invocation and description first. A change to `skills/` ships with a new version: see *Release*.
4. Check as in *Create*, step 5, then deliver as any change to that repository: a branch and a pull request, unless the user said otherwise.

Done when `scaffold.py update .` prints `already up to date`, `check.py` passes, and the pull request is open.

## Release

A change to `skills/` reaches plugin users only with a new version.

1. Raise `version` in `.claude-plugin/plugin.json`: patch for a fix, minor for an addition, major for a breaking change.
2. Add `## X.Y.Z — YYYY-MM-DD` at the top of `CHANGELOG.md`, with what changed for the people who use the skill.
3. Open the pull request. Once it is merged into `main`, the workflow tags `vX.Y.Z`, publishes the release with those notes and attaches the zip; tags and releases come from the workflow only.

Done when `python3 .github/scripts/check.py --base origin/main` passes and the pull request is open.
