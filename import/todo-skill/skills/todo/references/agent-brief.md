# Brief for a parallel agent

What you give the `Agent` tool when you hand it a task of the queue. It knows only what you write. Give it:
- the user's exact request, word for word, with its notes;
- the project (absolute path of its checkout) and the part concerned, with the files to read first: the project's `CLAUDE.md` / `AGENTS.md` (root and in the folder it works in) and the part's own doc if the project has one;
- where to work: a checkout of its own, apart from those the main conversation uses. Current project: it is already in a worktree of its own, so no second one: `git fetch origin <default>`, then `git switch -c claude/<short topic> origin/<default>`. Another project: `git -C <project> fetch origin <default>`, then `git -C <project> worktree add <scratch dir>/<branch> -b claude/<short topic> origin/<default>`. `<default>` is the default branch (`todo.sh -C <project> default`);
- the rules: do the task completely, tests included; update the project's docs as its instructions require; run the project's check command (from its instructions, else its `package.json` scripts, `Makefile`, CI config…) until green; commit, push **its own branch** and **open the PR** with `gh` or the GitHub tool it has. The open PR is its deliverable: it **never merges it, never pushes to the default branch, never deploys**. The to-do queue belongs to the main conversation: the agent reports, and you update the queue;
- if it cannot open the PR: push the branch and say so, you will open it;
- a choice that belongs to the user stays theirs: it pushes what is done and puts the question in its report;
- its final report, short: the PR's URL, its branch and worktree path, what changed, what it could not do, any questions.
