<!-- skill-kit:install fr -->
## Installation

### Claude Code : plugin (recommandé)

Tous les skills d'un coup. Dans un terminal :

```bash
claude plugin install {{PLUGIN}} --marketplace {{OWNER}}/{{REPO}}
```

Ou depuis une session Claude Code, **une commande à la fois** (validez la première avec Entrée avant de coller la seconde, sinon elles se retrouvent dans le même champ) :

```text
/plugin marketplace add {{OWNER}}/{{REPO}}
```

```text
/plugin install {{PLUGIN}}@{{MARKET}}
```

Lancez ensuite `/reload-plugins`, ou redémarrez Claude Code. Chaque skill s'appelle `/{{PLUGIN}}:<skill>` ; `/<skill>` fonctionne aussi tant qu'aucune autre commande ne porte ce nom.

### Autres agents, ou skills à la carte : skills.sh

Pour Cursor, Codex, OpenCode et les autres agents compatibles avec les skills, ou pour n'installer que certains skills dans Claude Code :

```bash
npx skills@latest add {{OWNER}}/{{REPO}}                    # choisit les skills et les agents
npx skills@latest add {{OWNER}}/{{REPO}} --skill {{EXAMPLE}}     # un seul skill
```

`-a claude-code` (ou `cursor`, `codex`, `opencode`…) choisit les agents d'avance, et `-g` installe pour tous vos projets plutôt que pour le dossier courant. Choisissez une seule voie, plugin ou skills.sh : avec les deux, chaque skill est installé deux fois.

### Claude Desktop et claude.ai

1. Téléchargez le zip du skill, joint à chaque [release](https://github.com/{{OWNER}}/{{REPO}}/releases/latest) :
{{ZIPS}}
   N'utilisez pas le bouton « Download ZIP » de GitHub : son archive contient tout le dépôt et n'est pas reconnue comme un skill.
2. Vérifiez que l'exécution de code est activée (Paramètres, Capacités) : les skills en ont besoin. Sur un forfait Team ou Enterprise, un administrateur l'active pour l'organisation.
3. Dans Personnaliser, Skills, choisissez Ajouter, puis Importer, et sélectionnez le zip. Un zip par skill.

## Mettre à jour

| Installé comme | Pour passer à la dernière version |
| --- | --- |
| plugin | `claude plugin marketplace update {{MARKET}} && claude plugin update {{PLUGIN}}@{{MARKET}}`, puis redémarrez Claude Code |
| skills.sh | `npx skills@latest update`, et `npx skills@latest add {{OWNER}}/{{REPO}}` de nouveau pour les skills ajoutés depuis |
| Claude Desktop, claude.ai | supprimez le skill, puis importez son nouveau zip |

Les nouveautés de chaque version sont dans le [CHANGELOG](CHANGELOG.md).
<!-- /skill-kit:install -->
