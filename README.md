# Skills d'Alexis Jamet

Skills pour Claude Code, Claude Desktop et claude.ai : reprendre une session longue, mettre des tâches en file d'attente pendant que Claude travaille, créer et publier de nouveaux skills.

<!-- skill-kit:skills fr -->
| Skill | Lancement | Ce qu'il fait |
| --- | --- | --- |
| [catchup](docs/catchup.md) | `/catchup` ou automatique | Point de reprise en français d'une session longue, publié dans un artefact mis à jour à chaque appel : objet, avancement vérifié, liens à tester, décisions validées ou prises par Claude, points d'attention, actions à mener. |
| [new-skill](docs/new-skill.md) | `/new-skill` ou automatique | Add a skill to the user's skills repository, align that repository on the shared standard, or prepare a release: plugin, skills.sh, claude.ai zips, versions, release workflow. |
| [todo](docs/todo.md) | `/todo` ou automatique | Queue tasks for one or several projects without interrupting the current work, and run independent ones in parallel with background agents; each task ends in an open pull request. |
<!-- /skill-kit:skills -->

<!-- skill-kit:install fr -->
## Installation

### Claude Code : plugin (recommandé)

Tous les skills d'un coup. Dans un terminal :

```bash
claude plugin install alexisjamet --marketplace alexisjamet/skills
```

Ou depuis une session Claude Code, **une commande à la fois** (validez la première avec Entrée avant de coller la seconde, sinon elles se retrouvent dans le même champ) :

```text
/plugin marketplace add alexisjamet/skills
```

```text
/plugin install alexisjamet@alexisjamet
```

Lancez ensuite `/reload-plugins`, ou redémarrez Claude Code. Chaque skill s'appelle `/alexisjamet:<skill>` ; `/<skill>` fonctionne aussi tant qu'aucune autre commande ne porte ce nom.

### Autres agents, ou skills à la carte : skills.sh

Pour Cursor, Codex, OpenCode et les autres agents compatibles avec les skills, ou pour n'installer que certains skills dans Claude Code :

```bash
npx skills@latest add alexisjamet/skills                    # choisit les skills et les agents
npx skills@latest add alexisjamet/skills --skill catchup     # un seul skill
```

`-a claude-code` (ou `cursor`, `codex`, `opencode`…) choisit les agents d'avance, et `-g` installe pour tous vos projets plutôt que pour le dossier courant. Choisissez une seule voie, plugin ou skills.sh : avec les deux, chaque skill est installé deux fois.

### Claude Desktop et claude.ai

1. Téléchargez le zip du skill, joint à chaque [release](https://github.com/alexisjamet/skills/releases/latest) :
   - [catchup.zip](https://github.com/alexisjamet/skills/releases/latest/download/catchup.zip)
   - [new-skill.zip](https://github.com/alexisjamet/skills/releases/latest/download/new-skill.zip)
   - [todo.zip](https://github.com/alexisjamet/skills/releases/latest/download/todo.zip)
   N'utilisez pas le bouton « Download ZIP » de GitHub : son archive contient tout le dépôt et n'est pas reconnue comme un skill.
2. Vérifiez que l'exécution de code est activée (Paramètres, Capacités) : les skills en ont besoin. Sur un forfait Team ou Enterprise, un administrateur l'active pour l'organisation.
3. Dans Personnaliser, Skills, choisissez Ajouter, puis Importer, et sélectionnez le zip. Un zip par skill.

## Mettre à jour

| Installé comme | Pour passer à la dernière version |
| --- | --- |
| plugin | `claude plugin marketplace update alexisjamet && claude plugin update alexisjamet@alexisjamet`, puis redémarrez Claude Code |
| skills.sh | `npx skills@latest update`, et `npx skills@latest add alexisjamet/skills` de nouveau pour les skills ajoutés depuis |
| Claude Desktop, claude.ai | supprimez le skill, puis importez son nouveau zip |

Les nouveautés de chaque version sont dans le [CHANGELOG](CHANGELOG.md).
<!-- /skill-kit:install -->

<!-- skill-kit:release fr -->
## Ajouter un skill, publier une version

- **Nouveau skill** : `/new-skill <idée>` crée `skills/<nom>/SKILL.md` et sa page `docs/<nom>.md`, et met à jour ce README.
- **Nouvelle version** : toute modification de `skills/` augmente `version` dans [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) (correctif `X.Y.Z+1`, ajout `X.Y+1.0`, rupture `X+1.0.0`) et ajoute en tête de [`CHANGELOG.md`](CHANGELOG.md) une entrée `## X.Y.Z — AAAA-MM-JJ`. Ce seul numéro fait recevoir la mise à jour aux utilisateurs du plugin ; `/new-skill release` le prépare.
- **Publication** : à la fusion sur `main`, l'action [Release](.github/workflows/release.yml) vérifie le dépôt, crée le tag `vX.Y.Z` et la release avec les notes du changelog, et y joint un zip par skill.

Sur une pull request, la même action refuse une modification de `skills/` sans nouvelle version. Pour vérifier en local : `python3 .github/scripts/check.py --base main`, et `python3 .github/scripts/check.py --build dist` pour construire les zips. Les règles d'écriture d'un skill sont dans [`skills/new-skill/references/writing.md`](skills/new-skill/references/writing.md).
<!-- /skill-kit:release -->

## Licence

[MIT](LICENSE)
