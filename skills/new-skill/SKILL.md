---
name: new-skill
description: "Add a skill to the user's skills repository, align that repository on the shared standard, or prepare a release: plugin, skills.sh, claude.ai zips, versions, release workflow. Use when the user types /new-skill, asks to create or publish a new skill, or asks to update or release their skills repository."
allowed-tools: 'Bash(python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py *) Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" *) Bash(python3 .github/scripts/check.py *)'
---

# /new-skill: every skill in one repository, on one standard

The user's skills live together in one GitHub repository (`OWNER/skills`), which is at once a Claude Code plugin, its marketplace, a source for skills.sh, and the source of one claude.ai zip per skill. `scripts/scaffold.py` writes the standard, `.github/scripts/check.py` enforces it, and the README's skill list and install instructions are generated. Let them do their part: generate, then write only what is the skill's own.

`scaffold.py` is in this skill's directory (`${CLAUDE_SKILL_DIR}`). [`references/standard.md`](references/standard.md) is the specification: read it before changing the repository's layout, manifests or workflow.

Pick the mode from what follows `/new-skill`, or from what the user asked:

| Argument | Mode |
| --- | --- |
| an idea, a description of a skill | **Add** |
| `update` | **Update** |
| `release` | **Release** |

All three work in the **skills repository**: the current repository when it has `.claude-plugin/plugin.json` and `skills/`, else a clone of `OWNER/skills` (`OWNER` from `gh api user --jq .login`). When the user has none yet, create it first: *New repository* at the end. Each mode ends in a pull request on a `claude/<topic>` branch, which is what the user asks for by typing `/new-skill`; the user merges it.

## Add

1. **Settle the skill.** From the conversation, work out what the skill does and when it runs; ask the user, in one message, only for what you cannot infer. Then decide and state:
   - **invocation**, with the test in [`references/writing.md`](references/writing.md), section 1: model-invoked, or user-invoked for a skill that only runs when typed or that acts outward;
   - **name**: kebab-case, short, the command people will type, not already in `skills/`, without `claude` or `anthropic`;
   - **description**, written by the rules of `references/writing.md`, section 2.

   Done when each of these has a value the user has seen.
2. **Scaffold** from the repository's root:
   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py add . --name NAME --invocation model --description "DESCRIPTION"
   ```
   It creates `skills/NAME/SKILL.md` and `docs/NAME.md`, and adds the skill to the README's list and install instructions.
3. **Write what is the skill's own**, following [`references/writing.md`](references/writing.md):
   - `skills/NAME/SKILL.md`: steps with their completion criteria, `references/` and `scripts/` as the branches need;
   - `docs/NAME.md`, for people, in the README's language: usage with real invocations, what it does, the compatibility table;
   - a test in `tests/*.test.sh` or `tests/*.test.py` for each script.

   Done when the writing checklist at the end of `references/writing.md` is all yes and no `TODO` is left.
4. **Version**: raise the minor version in `.claude-plugin/plugin.json` and add the `CHANGELOG.md` entry that announces the skill (*Release*, steps 1 and 2).
5. **Check**: `python3 .github/scripts/check.py --base origin/main`, `python3 .github/scripts/check.py --build dist`, and `claude plugin validate --strict .` when the `claude` CLI is installed. Done when all three pass.
6. **Deliver** on a branch and open the pull request. Report in three lines: the pull request, the skill's command, and that the release with its zip follows the merge.

## Update

1. From the repository's root, run `python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py update .`. It rewrites the managed files, normalises the manifests (descriptions, keywords and version kept), regenerates the README's skills, install and release blocks, and prints a `todo` line for each thing that needs you.
2. Resolve every `todo`:
   - **README without a block**: put the two markers it names where that section belongs, then run `update` again;
   - **another workflow** that publishes releases or zips: delete it, the standard one does both; a workflow with another job stays;
   - **a skill without its page**: write `docs/NAME.md` from `assets/skill/doc.LANG.md`.
3. Review each `SKILL.md` against [`references/writing.md`](references/writing.md), invocation and description first. A change to `skills/` ships with a new version: see *Release*.
4. Check as in *Add*, step 5, and deliver on a branch with a pull request.

Done when `scaffold.py update .` prints `already up to date`, `check.py` passes, and the pull request is open.

## Release

A change to `skills/` reaches plugin users only with a new version.

1. Raise `version` in `.claude-plugin/plugin.json`: patch for a fix, minor for an addition (a new skill included), major for a breaking change.
2. Add `## X.Y.Z — YYYY-MM-DD` at the top of `CHANGELOG.md`, with what changed for the people who use the skills, each line naming its skill.
3. Open the pull request. Once it is merged into `main`, the workflow tags `vX.Y.Z`, publishes the release with those notes and attaches one zip per skill; tags and releases come from the workflow only.

Done when `python3 .github/scripts/check.py --base origin/main` passes and the pull request is open.

## New repository

Only when the user has no skills repository yet.

1. Check that `gh api repos/OWNER/skills` answers 404, then create it public, since plugin users, skills.sh and the zip downloads all need to reach it: `gh api user/repos -f name=skills -f description="ONE SENTENCE" -F private=false`. Where the environment allows only private repositories, create it private and tell the user to make it public (Settings, General, Danger Zone, Change visibility). In a cloud session, attach it to the session.
2. In the empty clone: `python3 ${CLAUDE_SKILL_DIR}/scripts/scaffold.py init . --owner OWNER --author "AUTHOR" --lang fr --title "TITLE" --description "ONE SENTENCE"`. The plugin and the marketplace take the owner's name, so the install is `claude plugin install OWNER --marketplace OWNER/skills`.
3. Add the first skill as in *Add*, steps 1 to 3, keep version `1.0.0`, check, and push this first commit straight to `main`: it is the repository's creation. Done when the workflow has published `v1.0.0`: `gh api repos/OWNER/skills/releases/latest --jq '.tag_name, (.assets[].name)'`.
