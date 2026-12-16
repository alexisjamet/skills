# The queue as a local file

For sessions where the `Artifact` and `ArtifactData` tools do not exist. It replaces the operations table of *The queue* in `SKILL.md`; everything else there still holds.

Sessions without a claude.ai login, with artifacts turned off, or run headless keep the queue in `<git-dir>/todo.md` of each project: never committed, shared by the clone's worktrees, private to the machine. Say once that the queue is local to this machine. The helper does everything, under a lock:

`bash "${CLAUDE_SKILL_DIR}/scripts/todo.sh" -C <project> <command>` — `read` · `add [--for <project>] [--opts "<run options>"] <text>` · `claim <id>` · `agent <id> <name> <branch>` · `done <id> <PR URL>` or `done <id> "no PR: <result>"` · `merged <id>` · `ask <id> <question>` · `release <id> [note]` · `note <id> <text>` · `first <id>` · `drop <id> [reason]` · `questions` (the `[?]` lines, nothing if none) · `default` (the default branch).

`<id>` is the line's id, or a few words found in that line only. Exit **3**: the task is taken, leave it. **4**: no such line. **2**: the list cannot be read or written: say so in one line and carry on. A task for a project that is not in this session goes in the current project's list with `--for <project>`.
