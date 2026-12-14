<!-- skill-kit:release en -->
## Releasing

1. Change the skill in [`skills/{{NAME}}/`](skills/{{NAME}}/).
2. Raise `version` in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json): a fix `X.Y.Z+1`, an addition `X.Y+1.0`, a breaking change `X+1.0.0`. This number alone makes plugin users receive the update; `marketplace.json` carries none.
3. Add an entry `## X.Y.Z — YYYY-MM-DD` at the top of [`CHANGELOG.md`](CHANGELOG.md).
4. Merge into `main`. The [Release](.github/workflows/release.yml) workflow checks the repository, creates the tag `vX.Y.Z` and the GitHub release with the changelog notes, and attaches `{{NAME}}.zip`.

On a pull request, the same workflow refuses a change to `skills/` without a new version. To check locally: `python3 .github/scripts/check.py --base main`, and `python3 .github/scripts/check.py --build dist` to build the zip.
<!-- /skill-kit:release -->
