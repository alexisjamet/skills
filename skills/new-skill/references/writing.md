# Writing a skill

Rules for the frontmatter and body of a `SKILL.md`, and for the files it points to. They distil Matt Pocock's [`writing-for-agents`](https://github.com/mattpocock/skills/tree/main/skills/productivity/writing-for-agents) and Cloudflare's [contributing guide](https://github.com/cloudflare/skills/blob/main/CONTRIBUTING.md). Apply every rule; the checklist at the end is how you know you are done.

## 1. Frontmatter: what claude.ai accepts

Keep to the keys that Anthropic's skill validator accepts (`quick_validate.py` in the `skill-creator` skill): `name`, `description`, and when needed `allowed-tools` (one space-separated string), `license`, `compatibility`, `metadata`. claude.ai refused this repository as a marketplace while a skill carried Claude Code's own keys (`disable-model-invocation`, `argument-hint`), and `check.py` refuses them.

Every skill can therefore be started by the model as well as by a person typing `/name`, and its description alone decides when. A skill that acts outward (creates repositories, publishes, sends, merges) narrows its triggers to an explicit request: "Use only when the user types /name or asks in so many words to …", and its body ends on something the user reviews (a pull request, a draft) rather than on the outward act itself.

## 2. The description

It is a pointer that stays loaded in every conversation, and its wording alone decides when the skill fires.

- **Lead with what the skill is**, in a few words, then `Use when …` (or the skill's language: `À utiliser quand …`).
- **One trigger per branch**: a branch is a distinct situation the skill handles. Synonyms of one situation are one trigger; keep the clearest wording, or the exact phrase people type (`/name`, « on en est où ? »).
- Give what the body does not: the body already says how.
- Aim for 300 to 500 characters; `check.py` warns above 500 and refuses above 1024. No angle brackets (claude.ai strips them as tags). Quote it as one YAML string.

## 3. The body

**Steps and reference.** Steps are what the agent does, in order; reference is what it consults on demand (rules, formats, tables). Put the steps first and keep each step's reference beside it.

**Completion criteria.** End every step on the condition that tells the agent it is done: "Done when every link in section 3 answered in this run." A clear, demanding criterion is what stops the agent from rushing to the next step; "understand the code" is not one, "every file the diff touches read" is.

**Progressive disclosure by branch.** Keep in `SKILL.md` what every run needs. Move to `references/` what only some branches need (a mode, a fallback, a long template, a procedure for a rare case) and point to it from the branch that needs it, saying when to read it: "Creation only: read [`references/page.html`](references/page.html)." Keep the body under 500 lines.

**Positive instructions.** Write the behaviour you want: "Answer in four lines at most", "Give only links you checked in this run". A prohibition draws attention to what it forbids; keep one only as a hard guardrail you cannot phrase otherwise (never merge, never deploy), and put the positive target next to it.

**Leading words.** When a precise word already names a behaviour (*tracer bullet*, *red*, *triage*), use it, and use it every time: it anchors the behaviour in fewer tokens than a sentence. Define a word you coin, once.

**One source of truth.** Say each thing in one place, and point to it from the others. Leave to the environment what it already says (`--help`, config files, the directory layout), and link to documentation rather than copying signatures, limits or prices that go stale. Write down what the agent cannot look up: the convention, the reason, the gotcha.

**Deterministic work in scripts.** Put in `scripts/` anything a script does more reliably than prose (parsing, formatting, locking, stamping time), call it as `${CLAUDE_SKILL_DIR}/scripts/…`, and add "this skill's directory" as the fallback wording for agents without that variable. List the script in `allowed-tools` so it runs without a prompt, and test it in `tests/`.

**Calling another skill.** Write "Call the Skill tool with `name`", one call per skill (two skills, two calls).

**Outside Claude Code.** Say what the skill does where there is no shell, no repository or no `gh` (claude.ai, Desktop), and mirror it in the README's compatibility table.

## 4. Pruning

Read every line and ask whether it still bears on what the skill does. Remove exposition, repetition, and lines about behaviour that has changed. Shorter documents stay true longer.

## Checklist

Done when every answer is yes:

1. The frontmatter holds only the keys of section 1.
2. The description leads with what the skill is and has one trigger per branch, narrowed to an explicit request when the skill acts outward.
3. Every step ends on a completion criterion you could check.
4. Material only some branches need lives in `references/`, behind a pointer that says when to read it.
5. Every prohibition left is a hard guardrail, with its positive target beside it.
6. No meaning is stated twice, and nothing restates what a command or a file already says.
7. `python3 .github/scripts/check.py` passes.
