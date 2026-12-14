<!-- skill-kit:release fr -->
## Publier une version

1. Modifiez le skill dans [`skills/{{NAME}}/`](skills/{{NAME}}/).
2. Augmentez `version` dans [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) : correctif `X.Y.Z+1`, ajout `X.Y+1.0`, rupture `X+1.0.0`. C'est ce seul numéro qui fait recevoir la mise à jour aux utilisateurs du plugin ; `marketplace.json` n'en porte pas.
3. Ajoutez en tête de [`CHANGELOG.md`](CHANGELOG.md) une entrée `## X.Y.Z — AAAA-MM-JJ`.
4. Fusionnez sur `main`. L'action [Release](.github/workflows/release.yml) vérifie le dépôt, crée le tag `vX.Y.Z` et la release GitHub avec les notes du changelog, et y joint `{{NAME}}.zip`.

Sur une pull request, la même action refuse une modification de `skills/` sans nouvelle version. Pour vérifier en local : `python3 .github/scripts/check.py --base main`, et `python3 .github/scripts/check.py --build dist` pour construire le zip.
<!-- /skill-kit:release -->
