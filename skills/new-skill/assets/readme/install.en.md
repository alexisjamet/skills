<!-- skill-kit:install en -->
## Install

### Claude Code: plugin (recommended)

Every skill at once. In a terminal:

```bash
claude plugin install {{PLUGIN}} --marketplace {{OWNER}}/{{REPO}}
```

Or from a Claude Code session, **one command at a time** (press Enter on the first before you paste the second, or both land in the same field):

```text
/plugin marketplace add {{OWNER}}/{{REPO}}
```

```text
/plugin install {{PLUGIN}}@{{MARKET}}
```

Then run `/reload-plugins`, or restart Claude Code. Each skill is `/{{PLUGIN}}:<skill>`; plain `/<skill>` works too unless another command already has that name.

### Other agents, or some skills only: skills.sh

For Cursor, Codex, OpenCode and the other agents that support skills, or to install only some skills in Claude Code:

```bash
npx skills@latest add {{OWNER}}/{{REPO}}                    # pick the skills and the agents
npx skills@latest add {{OWNER}}/{{REPO}} --skill {{EXAMPLE}}     # one skill
```

`-a claude-code` (or `cursor`, `codex`, `opencode`…) picks the agents up front, and `-g` installs for all your projects rather than the current folder. Pick one route, plugin or skills.sh: with both, every skill is installed twice.

### Claude Desktop and claude.ai

1. Download the skill's zip, attached to every [release](https://github.com/{{OWNER}}/{{REPO}}/releases/latest):
{{ZIPS}}
   Do not use GitHub's "Download ZIP" button: its archive holds the whole repository and is not recognised as a skill.
2. Check that code execution is turned on (Settings, Capabilities): skills need it. On a Team or Enterprise plan, an admin turns it on for the organisation.
3. In Customize, Skills, choose Add, then Upload, and pick the zip. One zip per skill.

## Update

| Installed as | To get the latest version |
| --- | --- |
| plugin | `claude plugin marketplace update {{MARKET}} && claude plugin update {{PLUGIN}}@{{MARKET}}`, then restart Claude Code |
| skills.sh | `npx skills@latest update`, and `npx skills@latest add {{OWNER}}/{{REPO}}` again for skills added since |
| Claude Desktop, claude.ai | delete the skill, then upload its new zip |

What changed in each version is in the [changelog](CHANGELOG.md).
<!-- /skill-kit:install -->
