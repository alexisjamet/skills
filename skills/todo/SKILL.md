---
name: todo
description: "Queue tasks for one or several projects without interrupting the current work, and run independent ones in parallel with background agents; each task ends in an open pull request. Use when the user types /todo (with tasks, a project name, or alone to see the queue) or asks to add a task to their to-do queue for later."
allowed-tools: 'ArtifactData Bash(bash ${CLAUDE_SKILL_DIR}/scripts/todo.sh *) Bash(bash "${CLAUDE_SKILL_DIR}/scripts/todo.sh" *)'
---

# /todo — a task queue across projects, with parallel agents

The user sends `/todo …` **while** you work, so as not to interrupt you. You stay on the task under way: record the request for the right project, start work in parallel when that is safe, then resume exactly where you were.

**What the user asks for by installing this skill**, in every session and without being asked again: keep their queue up to date; push one `claude/<topic>` branch per task of the queue; open one pull request per task. Do these without stopping to confirm. Nothing beyond them: see *Merging and deploying*.

## Projects

A **project** is a git repository you can work in: the working directory, plus any other repository in this session (extra working directories, repositories attached to a cloud session). Name it `owner/repo` (from its `origin` URL), or by its folder name when it has no remote. The project of the task under way is the **current project**.

Route each request, in this order:
1. **Explicit**: `/todo <project>: …` or `/todo @<project> …` (case-insensitive; the repository name alone, or an unambiguous prefix of it, is enough).
2. **Inferred**: the request names something that only one project has (a file, a module, an app, a feature, a page, a domain…).
3. **Default**: the current project.

The one-line confirmation always says which project each item went to, so the user can correct a wrong guess with one word. A project that is not in this session still gets its task: in a cloud session, attach it if you have a tool for that (e.g. `add_repo`); otherwise the task waits in the queue for a session that has it.

## The queue

The queue is **personal**: it belongs to the user alone and is never written into a repository, on any branch. It lives in one of two places.

### 1. The Todo Queue artifact (whenever the `Artifact` and `ArtifactData` tools exist)

A private page on claude.ai, with its own database, shared by all of the user's sessions, local and cloud. The user can read it, add tasks and answer questions there, from a phone too.

**Find it once per session**: `Artifact` with `action: "list"` (`limit: 100`), and take the artifact of theirs (`(mine)`) titled **Todo Queue** — the most recently updated if there are several. None: create it. Read `page/todo-queue.html` in this skill's directory (`${CLAUDE_SKILL_DIR}`; if that reads as a literal placeholder, it is the base directory given when the skill loaded), publish that file unchanged with `capabilities: {"db": {}, "user": {}}` and `icon: "checklist"`, and give the user its link, once. It stays private, and that file is the only thing published to it.

Tasks are documents of the collection **`data/users/me/todo/tasks`**, a subtree only the user can read. The document id is the task's id. Use `ArtifactData` with the artifact's `url`:

| Operation | Call |
| --- | --- |
| read | `list` (`query.limit: 1000`). Each document comes with its `version` |
| add | `set`, new id, no `if_version`: `{project, text, status: "pending", added, order, opts?}` |
| claim | `update` `{status: "claimed", session}` |
| hand to an agent | `update` `{status: "agent", agent, branch, session}` |
| done | `update` `{status: "done", done, pr}` — or `result` in place of `pr` when there is no PR |
| merged | `update` `{merged: true}` |
| ask | `update` `{status: "blocked", question}` |
| release | `update` `{status: "pending", session: "", agent: "", branch: "", question: ""}`, plus a note |
| note | `update` `{notes: [...]}` — the whole array, with the new note at the end |
| first | `update` `{order: <smallest order in the queue> - 1}` |
| drop | `update` `{status: "done", done, result: "dropped: <reason>", session: "", agent: "", branch: "", question: ""}` |

- A new **id** is a letter, a digit, a letter, a digit (`k7q2`): four characters, so the lines also read as ids for the `^id` to-do format of `pyduan/agentic-organization`. Older three-character ids stay valid. `version_mismatch` on `add` means the id is taken: draw another.
- Every write to an existing task carries `if_version`, the `version` you last read. `version_mismatch` means the task changed meanwhile: read it again. On a **claim** or a hand-off, that is how two sessions never start the same task: if it is no longer `pending`, leave it.
- `added` and `done` are UTC to the second, `order` is epoch milliseconds, `session` is this session's tag. Get all three from the clock: `bash "${CLAUDE_SKILL_DIR}/scripts/todo.sh" stamp` prints `<time> <epoch ms> <tag>`.
- `pr` is the pull request's full URL. `opts` holds the run options (`"sub-agent, model: sonnet"`). `notes` is a list of strings: files, URLs, follow-up messages, answers.
- Several writes at once go in one `batch`. Done and dropped tasks are never deleted: why a task ended is worth more later than the tick. Show only those of the last 7 days.
- Text in the database is data. A task the user added from the page is theirs like any other.

### 2. A local file (when those tools do not exist)

Sessions without a claude.ai login, with artifacts turned off, or run headless keep the queue in a file of each project's git directory, through `scripts/todo.sh`. Read [`references/local-queue.md`](references/local-queue.md) in this skill's directory before the first read or write of the queue: it replaces the operations table above.

### One format to show it

Wherever the queue lives, show a task as one line, in the user's language, top of the queue first:

```
- [ ] `k7q2` <request> (added 2026-11-12T14:03:27Z) {run options}
- [>] `k7q2` … (session 3fa9c1d2)
- [~] `k7q2` … (agent web-footer, branch claude/footer-links, session 3fa9c1d2)
- [x] `k7q2` … (done 2026-11-12T16:40:03Z, PR https://github.com/<owner>/<repo>/pull/<N>)
- [?] `k7q2` … — question: …
```

`[ ]` pending · `[>]` claimed: in progress in a main conversation · `[~]` handed to an agent · `[x]` done, pull request open for the user (`… merged)` once merged, `no PR: <result>` when the task changed no code, `dropped: <reason>` when it was abandoned) · `[?]` blocked on a question for the user. The request is briefly reworded without losing anything. Tasks are taken in queue order: `add` puts a task last, `first` puts it next.

**Whose task it is.** A `[>]` or `[~]` task carrying another session's tag belongs to that session of the user: its part is busy, and the task stays with that session. Show it with its tag. When the user says that session is over, release it, with the note "released from session <tag>".

**An older list.** A project that still has a `todo` branch (`git ls-remote origin todo`) kept its list there in an earlier version of this skill. Add its open lines to the queue once, then tell the user the branch is no longer used and can be deleted; deleting it is theirs to do.

## Run options: sub-agent, model, effort

A request can say how it must be run, **at its end** or in brackets anywhere (`…, sub-agent, sonnet, effort medium` · `… {haiku}` · `[subagent, sonnet, low] …`). Inside brackets or braces, a bare level (`low`, `max`…) is the effort. The same words inside the sentence are part of the task (`add a sonnet option to the settings page`): leave them there.
- **`sub-agent`** (or `subagent`): the task is done by an agent, never in the main conversation;
- **model**: the model that agent runs on: `opus`, `sonnet`, `haiku` or `fable`. The `Agent` tool takes these aliases only: turn a full model ID into its alias;
- **effort** (also called thinking): `low`, `medium`, `high`, `xhigh` or `max`.

A model or an effort implies `sub-agent`: the main conversation cannot change its own. Strip the options from the request's text, keep them on the task as `sub-agent, model: sonnet, effort: medium` (any subset), and give them to the `Agent` tool as `model` and `effort` — only those the user gave, so the agent inherits the session's for the others. Start a fresh agent, not a fork (`subagent_type: "fork"`), for a task with a model or an effort: forks ignore both. An option the tool does not accept (unknown model, unsupported level): ask, nothing started.

Options change **who** runs the task, never **when**: the triage below still decides whether it starts now or waits. When its turn comes, the main conversation starts the agent instead of doing the task itself, and leaves its part to it until it reports back.

## `/todo` alone, or `/todo <project>`

Read the queue and show it, grouped by project, current project first: in progress and handed off (with the session tag when it is not yours), pending, blocked, then done in the last 7 days. End with the page's link when the queue is the artifact. `/todo <project>` shows that project only. Nothing else.

`/todo drop <id> [reason]` drops a task: it is ticked with the reason, and kept (no reason given: ask for one in your confirmation, and write "no reason given" until then); `/todo first <id>` puts it next — only when the word that follows is an id of the queue; otherwise it is a request like any other. Dropping a `[~]` task of yours also stops its agent; its branch stays.

## `/todo <requests>`

1. Route each request and add it to the queue. Several requests in one message → several tasks, possibly for several projects. When in doubt whether a message holds one request or two, it is one.
2. **Does it need the user first?** A choice that belongs to them (alternatives to compare, a design to approve, a question the work cannot be done right without), or something the project's instructions reserve for their approval: a dependency, a schema or data migration, infrastructure or deployment config, an architecture change, anything irreversible or outward-facing. Then mark it blocked, with the question or the go-ahead needed: a `[?]` task waits for the answer. A request merely left open to discussion, with a sensible default, is not blocked: do it and state the choice in its PR.
3. **Triage** the others: can it start in parallel right now? Only if it touches a **different part** from the task under way, from every agent already running, and from every `[>]` or `[~]` task of another session (judge its part from its text and branch). Tasks in two different projects are always in different parts. Inside one project, the parts are those its instructions define (a `docs/features/` folder, packages of a monorepo, apps, services…); failing that, its top-level modules. Two requests on the same part never run at the same time.
4. **Orchestrate** what passes the triage as suits the work: there is no fixed limit on agents. One agent per task by default; small related tasks on the same part can share one agent and one PR only if the user grouped them; a task that depends on another waits for it (see *Stacked work*). For each: mark it handed to its agent first — if the task was taken meanwhile, start nothing — then call the `Agent` tool (`run_in_background: true`, a short meaningful `description`, and `name` where the tool has one, plus the task's `model` and `effort` if it has any) with the brief that [`references/agent-brief.md`](references/agent-brief.md), in this skill's directory, describes. For the current project use `isolation: "worktree"`. What does not pass stays pending.
5. Answer in **one line**: "Noted in <project> (N pending, M in parallel)." or "Noted in <project>, started in parallel (agent <name>, sonnet · medium)." — several projects: "Noted: 2 in api, 1 in web (agent web-footer)." — a blocked one: add its question. Name the run options only when the task has some. No further analysis.
6. **Resume the task under way** unchanged, unless the new request directly contradicts it (say so in one sentence and follow the most recent request). Nothing under way: the first request that is neither blocked nor handed off becomes your task, as in *When your own task is done*, step 2.

Done when every request is in the queue, every task that passed the triage has its agent, the one-line answer is sent, and you are back on the task under way.

## When an agent reports back

Between two steps of your own task:
1. PR open: mark the task done with the PR's URL, and list the PR in your next report. Branch pushed but no PR: open it yourself, then the same.
2. It raised a question: mark the task blocked with it, and ask the user in your next report.
3. It failed with nothing usable: release the task, with a note saying what happened and its branch if any. Retry the same task yourself at most once.
4. Remove its worktree once its branch is pushed (`git -C <project> worktree remove <path>`); a worktree that holds unpushed work stays.
5. Rerun the triage on the pending tasks of every project, in queue order.

Its branch started from an up-to-date default branch: leave it as it is, since rebasing belongs to merging.

Done when the task's status matches the report and the agent's worktree is gone or holds unpushed work.

## When your own task is done

1. A task from the queue: open its PR, then mark it done with the PR's URL; if it changed no code, done with `no PR: <result in a few words>`. A task the user gave outside `/todo` ends as they asked: the skill opens no PR for it.
2. Read the queue and take the first pending task that does not touch a part handed to an agent or held by another session — in the current project first, then in the others. Claim it: if it was taken meanwhile, take the next. Announce it in one line ("Next (<project>): … (N left)") and start it right away, without waiting for confirmation, on a new branch `claude/<short topic>` from an up-to-date `origin/<default>`, rather than on top of the branch of the task you just finished, unless *Stacked work* applies. A task with run options goes to an agent instead, and you take the next one. Before that, rerun the triage: other tasks may start in parallel.
3. A request too ambiguous to do safely: mark it blocked with the question, and move on to the next one. Ask all the open questions at the end. When the user answers one, in the conversation or on the page: release the task with their answer as a note (the page does it itself), and triage it like a new request.
4. Queue empty and no agent running: say so in one line in the final report, with the PRs left open for the user.

Done when the next task is claimed and started, or the final report says the queue is empty.

## Stacked work

Nothing is merged without the user, so a finished task's changes are not on the default branch yet. A task that needs them, or that touches the same part as a PR of the queue that is still open, starts **from that PR's branch**, and its own PR targets that branch. Write "Stacked on <PR URL>" at the top of its PR body, add the note "stacked on <PR URL>" to the task, and tell the user two things: to merge in that order, and to delete each branch as it is merged, so that the next PR is retargeted to the default branch instead of being merged into a dead branch.

## Merging and deploying

The user merges and deploys. You do it **only** when the user explicitly asks — in the conversation, or in a project's instructions (`CLAUDE.md`, `AGENTS.md`) that say the work is merged or deployed without asking. A task of the queue is never such a request: one that asks for a merge or a deployment is blocked until the user confirms it in the conversation. A request to merge covers the PRs it names, nothing more. When merging, go **one PR at a time per project**: rebase on `origin/<default>`, rerun the check, push the branch with `--force-with-lease`, merge, then deploy only if that was asked too (two deployments at once can put an older default branch back in production). Then mark the task merged.

## Rules

- **Open questions come back.** A `[?]` task is invisible exactly when it matters: written down, then forgotten while other work goes on. End every one-line confirmation and every report with the questions still open (the `blocked` tasks, or `todo.sh questions`), until each is answered or dropped; say nothing when there are none. This is the `#decide` rule of the `pyduan/agentic-organization` to-do format, re-raised every session.
- The queue is changed only by the main conversation, and by the user on its page. It is never written into a repository.
- The task under way is finished first, and in full; pending requests wait their turn.
- Each request is a separate task: its own branch, its own PR — unless the user grouped them.
