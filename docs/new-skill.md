# new-skill

Ajoute un skill à ce dépôt, aligne le dépôt sur le standard, ou prépare une nouvelle version, sans redonner à chaque fois les consignes d'installation, de version et de publication.

```text
/new-skill un skill qui résume les PR ouvertes de mes dépôts chaque matin
/new-skill update
/new-skill release
```

La première ligne crée `skills/pr-digest/` (par exemple), sa page `docs/pr-digest.md` et sa ligne dans le README, écrit le skill selon les règles d'écriture, monte la version et ouvre la pull request. À la fusion, la release part avec un zip par skill. La deuxième remet les fichiers gérés à jour. La troisième prépare une version. Claude le lance aussi quand vous lui demandez de créer, mettre à jour ou publier un skill. Chaque mode finit sur une pull request que vous relisez, sauf la création d'un dépôt neuf, dont le premier commit va directement sur `main`.

## Ce que fait le skill

- **Un dépôt, un plugin, un dossier par skill** : `.claude-plugin/plugin.json` et `marketplace.json`, `skills/<nom>/`, `docs/<nom>.md`, `CHANGELOG.md`, `README.md`, et le workflow `.github/workflows/release.yml`. La spécification est dans [`references/standard.md`](../skills/new-skill/references/standard.md).
- **Le README se tient à jour tout seul** : la liste des skills, les instructions d'installation (plugin Claude Code, [skills.sh](https://skills.sh) pour les autres agents ou un choix de skills, zips pour claude.ai) et la marche à suivre pour publier sont des blocs `<!-- skill-kit:… -->` que `/new-skill update` régénère. Les commandes ont été vérifiées avec les vrais outils.
- **Des skills bien écrits** : [`references/writing.md`](../skills/new-skill/references/writing.md) fixe les règles, reprises de [mattpocock/skills](https://github.com/mattpocock/skills) et [cloudflare/skills](https://github.com/cloudflare/skills). L'en-tête de chaque skill s'en tient aux clés que claude.ai accepte, et sa description, courte, donne un déclencheur par situation, limité à une demande explicite quand le skill agit au dehors (publier, créer un dépôt) ; chaque étape finit sur un critère vérifiable ; ce dont seuls certains cas ont besoin part dans `references/` ; les consignes disent quoi faire plutôt que quoi éviter.
- **Des versions qui arrivent chez les utilisateurs** : `plugin.json` porte la seule version, et sur une pull request le workflow refuse une modification de `skills/` sans nouvelle version.
- **Des releases sans intervention** : à chaque fusion sur `main`, le workflow vérifie le dépôt (`check.py`, `claude plugin validate --strict`, `tests/`), crée le tag `vX.Y.Z` et la release avec les notes du `CHANGELOG.md`, et y joint un zip par skill.
- **Les fichiers gérés ne s'écrivent pas à la main** : [`scripts/scaffold.py`](../skills/new-skill/scripts/scaffold.py) les produit depuis [`assets/`](../skills/new-skill/assets/). Pour faire évoluer le standard, modifiez `assets/`, puis lancez `/new-skill update`.

## Compatibilité

| | Claude Code | Claude Desktop, claude.ai |
| --- | --- | --- |
| Ajouter un skill, aligner le dépôt, préparer une version | ✅ | ❌ (ni dépôt local, ni `gh`) |
| Rédiger un `SKILL.md` selon les règles d'écriture | ✅ | ✅ |

Installation : voir le [README](../README.md#installation). Versions antérieures au regroupement : [historique](history/new-skill.md).
