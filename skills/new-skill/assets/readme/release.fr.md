<!-- skill-kit:release fr -->
## Ajouter un skill, publier une version

- **Nouveau skill** : `/new-skill <idée>` crée `skills/<nom>/SKILL.md` et sa page `docs/<nom>.md`, et met à jour ce README.
- **Nouvelle version** : toute modification de `skills/` augmente `version` dans [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) (correctif `X.Y.Z+1`, ajout `X.Y+1.0`, rupture `X+1.0.0`) et ajoute en tête de [`CHANGELOG.md`](CHANGELOG.md) une entrée `## X.Y.Z — AAAA-MM-JJ`. Ce seul numéro fait recevoir la mise à jour aux utilisateurs du plugin ; `/new-skill release` le prépare.
- **Publication** : à la fusion sur `main`, l'action [Release](.github/workflows/release.yml) vérifie le dépôt, crée le tag `vX.Y.Z` et la release avec les notes du changelog, et y joint un zip par skill.

Sur une pull request, la même action refuse une modification de `skills/` sans nouvelle version. Pour vérifier en local : `python3 .github/scripts/check.py --base main`, et `python3 .github/scripts/check.py --build dist` pour construire les zips. Les règles d'écriture d'un skill sont dans [`skills/new-skill/references/writing.md`](skills/new-skill/references/writing.md).
<!-- /skill-kit:release -->
