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

### Claude Code : skill seul

Sans plugin, pour la commande courte `/{{NAME}}` :

```bash
D=~/.claude/skills   # ou .claude/skills, à la racine d'un dépôt, pour ce seul projet
mkdir -p "$D" && curl -fsSL -o /tmp/{{NAME}}.zip https://github.com/{{OWNER}}/{{REPO}}/releases/latest/download/{{NAME}}.zip \
  && rm -rf "$D/{{NAME}}" && unzip -q /tmp/{{NAME}}.zip -d "$D" && rm /tmp/{{NAME}}.zip
```

### Claude Desktop et claude.ai

1. Téléchargez **[{{NAME}}.zip](https://github.com/{{OWNER}}/{{REPO}}/releases/latest/download/{{NAME}}.zip)**, joint à chaque [release](https://github.com/{{OWNER}}/{{REPO}}/releases/latest). N'utilisez pas le bouton « Download ZIP » de GitHub : son archive ajoute un dossier au-dessus du skill et n'est pas reconnue.
2. Vérifiez que l'exécution de code est activée (Paramètres, Capacités) : les skills en ont besoin. Sur un forfait Team ou Enterprise, un administrateur l'active pour l'organisation.
3. Dans Personnaliser, Skills, choisissez Ajouter, puis Importer, et sélectionnez `{{NAME}}.zip`.

## Mettre à jour

| Installé comme | Pour passer à la dernière version |
| --- | --- |
| plugin | `claude plugin marketplace update {{REPO}} && claude plugin update {{NAME}}@{{REPO}}`, puis redémarrez Claude Code |
| skill seul | relancez la commande d'installation |
| Claude Desktop, claude.ai | supprimez le skill, puis importez le nouveau `{{NAME}}.zip` |

Les nouveautés de chaque version sont dans le [CHANGELOG](CHANGELOG.md).
<!-- /skill-kit:install -->
