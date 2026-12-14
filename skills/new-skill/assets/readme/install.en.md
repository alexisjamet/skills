<!-- skill-kit:install en -->
## Install

### Claude Code: plugin (recommended)

In a terminal:

```bash
claude plugin install {{NAME}} --marketplace {{OWNER}}/{{REPO}}
```

Or from a Claude Code session, **one command at a time** (press Enter on the first before you paste the second, or both land in the same field):

```text
/plugin marketplace add {{OWNER}}/{{REPO}}
```

```text
/plugin install {{NAME}}@{{REPO}}
```

Then run `/reload-plugins`, or restart Claude Code. The skill is `/{{NAME}}:{{NAME}}`; plain `/{{NAME}}` works too unless another command already has that name.

### Claude Code: plain skill

Without a plugin, for the short `/{{NAME}}` command:

```bash
D=~/.claude/skills   # or .claude/skills, at the root of a repository, for that project only
mkdir -p "$D" && curl -fsSL -o /tmp/{{NAME}}.zip https://github.com/{{OWNER}}/{{REPO}}/releases/latest/download/{{NAME}}.zip \
  && rm -rf "$D/{{NAME}}" && unzip -q /tmp/{{NAME}}.zip -d "$D" && rm /tmp/{{NAME}}.zip
```

### Claude Desktop and claude.ai

1. Download **[{{NAME}}.zip](https://github.com/{{OWNER}}/{{REPO}}/releases/latest/download/{{NAME}}.zip)**, attached to every [release](https://github.com/{{OWNER}}/{{REPO}}/releases/latest). Do not use GitHub's "Download ZIP" button: its archive puts a folder above the skill and is not recognised.
2. Check that code execution is turned on (Settings, Capabilities): skills need it. On a Team or Enterprise plan, an admin turns it on for the organisation.
3. In Customize, Skills, choose Add, then Upload, and pick `{{NAME}}.zip`.

## Update

| Installed as | To get the latest version |
| --- | --- |
| plugin | `claude plugin marketplace update {{REPO}} && claude plugin update {{NAME}}@{{REPO}}`, then restart Claude Code |
| plain skill | run the install command again |
| Claude Desktop, claude.ai | delete the skill, then upload the new `{{NAME}}.zip` |

What changed in each version is in the [changelog](CHANGELOG.md).
<!-- /skill-kit:install -->
