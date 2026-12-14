<!-- skill-kit:release en -->
## Adding a skill, releasing

- **New skill**: `/new-skill <idea>` creates `skills/<name>/SKILL.md` and its page `docs/<name>.md`, and updates this README.
- **New version**: every change to `skills/` raises `version` in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) (a fix `X.Y.Z+1`, an addition `X.Y+1.0`, a breaking change `X+1.0.0`) and adds an entry `## X.Y.Z — YYYY-MM-DD` at the top of [`CHANGELOG.md`](CHANGELOG.md). This number alone makes plugin users receive the update; `/new-skill release` prepares it.
- **Publishing**: once merged into `main`, the [Release](.github/workflows/release.yml) workflow checks the repository, creates the tag `vX.Y.Z` and the release with the changelog notes, and attaches one zip per skill.

On a pull request, the same workflow refuses a change to `skills/` without a new version. To check locally: `python3 .github/scripts/check.py --base main`, and `python3 .github/scripts/check.py --build dist` to build the zips. How to write a skill is in [`skills/new-skill/references/writing.md`](skills/new-skill/references/writing.md).
<!-- /skill-kit:release -->
