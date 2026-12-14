<!-- skill-kit:install fr -->
## Installation

### Claude Code : plugin (recommandé)

Dans un terminal :

```bash
claude plugin install {{NAME}} --marketplace {{OWNER}}/{{REPO}}
```

Ou depuis une session Claude Code, **une commande à la fois** (validez la première avec Entrée avant de coller la seconde, sinon elles se retrouvent dans le même champ) :

```text
/plugin marketplace add {{OWNER}}/{{REPO}}
```

```text
/plugin install {{NAME}}@{{REPO}}
```

Lancez ensuite `/reload-plugins`, ou redémarrez Claude Code. Le skill s'appelle `/{{NAME}}:{{NAME}}` ; `/{{NAME}}` fonctionne aussi tant qu'aucune autre commande ne porte ce nom.

### Autres agents, ou skill seul dans Claude Code : skills.sh

Pour Cursor, Codex, OpenCode et les autres agents compatibles avec les skills, ou pour la commande courte `/{{NAME}}` dans Claude Code sans plugin :

```bash
npx skills@latest add {{OWNER}}/{{REPO}}
```

L'installeur demande pour quels agents installer ; `-a claude-code` (ou `cursor`, `codex`, `opencode`…) les choisit d'avance, et `-g` installe pour tous vos projets plutôt que pour le dossier courant. Choisissez une seule voie, plugin ou skills.sh : avec les deux, le skill est installé deux fois.

### Claude Desktop et claude.ai

1. Téléchargez **[{{NAME}}.zip](https://github.com/{{OWNER}}/{{REPO}}/releases/latest/download/{{NAME}}.zip)**, joint à chaque [release](https://github.com/{{OWNER}}/{{REPO}}/releases/latest). N'utilisez pas le bouton « Download ZIP » de GitHub : son archive ajoute un dossier au-dessus du skill et n'est pas reconnue.
2. Vérifiez que l'exécution de code est activée (Paramètres, Capacités) : les skills en ont besoin. Sur un forfait Team ou Enterprise, un administrateur l'active pour l'organisation.
3. Dans Personnaliser, Skills, choisissez Ajouter, puis Importer, et sélectionnez `{{NAME}}.zip`.

## Mettre à jour

| Installé comme | Pour passer à la dernière version |
| --- | --- |
| plugin | `claude plugin marketplace update {{REPO}} && claude plugin update {{NAME}}@{{REPO}}`, puis redémarrez Claude Code |
| skills.sh | `npx skills@latest update {{NAME}}` |
| Claude Desktop, claude.ai | supprimez le skill, puis importez le nouveau `{{NAME}}.zip` |

Les nouveautés de chaque version sont dans le [CHANGELOG](CHANGELOG.md).
<!-- /skill-kit:install -->
