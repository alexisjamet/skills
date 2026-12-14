# new-skill

Crée un skill Claude dans son propre dépôt GitHub, installable et publié comme tous les autres : plugin Claude Code, zip claude.ai, versions, changelog et GitHub Action de release ; aligne aussi un dépôt existant sur ce standard.

```text
/new-skill un skill qui résume les PR ouvertes de mes dépôts chaque matin
/new-skill update
/new-skill release
```

La première ligne crée le dépôt `alexisjamet/pr-digest-skill` (par exemple), écrit le skill, le vérifie et le publie en `v1.0.0`. La deuxième aligne le dépôt courant sur le standard : README, manifestes, workflow, écriture du `SKILL.md`. La troisième prépare une nouvelle version. Le skill ne se lance que si vous tapez `/new-skill` : il crée des dépôts et publie, ce qui ne doit arriver que sur demande.

## Ce que fait le skill

- **Un dépôt par skill, toujours le même** : `.claude-plugin/plugin.json` et `marketplace.json`, `skills/NOM/SKILL.md`, `CHANGELOG.md`, `README.md`, `LICENSE`, et le workflow `.github/workflows/release.yml`. Le détail est dans [`references/standard.md`](skills/new-skill/references/standard.md).
- **Les mêmes instructions d'installation partout**, vérifiées avec les vrais outils : plugin Claude Code en une commande, [skills.sh](https://skills.sh) pour les autres agents (Cursor, Codex, OpenCode…) ou un skill seul, zip de la release pour claude.ai. Elles vivent dans des blocs `<!-- skill-kit:… -->` du README, que `/new-skill update` régénère.
- **Des skills bien écrits** : [`references/writing.md`](skills/new-skill/references/writing.md) fixe les règles, reprises de [mattpocock/skills](https://github.com/mattpocock/skills) et [cloudflare/skills](https://github.com/cloudflare/skills). Chaque skill choisit qui peut le lancer (vous seul, ou aussi le modèle), avec une description courte et un déclencheur par situation ; chaque étape finit sur un critère de fin vérifiable ; ce dont seuls certains cas ont besoin part dans `references/` ; les consignes disent quoi faire plutôt que quoi éviter. `check.py` vérifie ce qui se vérifie (longueur et forme de la description selon l'invocation).
- **Des versions qui arrivent chez les utilisateurs** : `plugin.json` porte la seule version, et sur une pull request le workflow refuse un changement de `skills/` sans nouvelle version.
- **Des releases sans intervention** : à chaque fusion sur `main`, le workflow vérifie le dépôt (`check.py`, `claude plugin validate --strict`, `tests/`), crée le tag `vX.Y.Z`, la release avec les notes du `CHANGELOG.md` et y joint `NOM.zip` pour claude.ai.
- **Les fichiers générés ne s'écrivent pas à la main** : [`scripts/scaffold.py`](skills/new-skill/scripts/scaffold.py) les produit depuis [`assets/`](skills/new-skill/assets/). Pour faire évoluer le standard, on modifie `assets/`, puis on lance `/new-skill update` dans chaque dépôt de skill.

Les trois modes :

| Demande | Ce qui se passe |
| --- | --- |
| `/new-skill` + une idée | crée le dépôt public, génère les fichiers, écrit le skill, vérifie, pousse sur `main` : le workflow publie `v1.0.0` |
| `/new-skill update` | réécrit les fichiers gérés d'un dépôt existant, liste ce qu'il reste à reprendre à la main et relit chaque `SKILL.md` selon les règles d'écriture |
| `/new-skill release` | monte la version, ajoute l'entrée du changelog, ouvre la pull request ; la release part à la fusion |

<!-- skill-kit:install fr -->
## Installation

### Claude Code : plugin (recommandé)

Dans un terminal :

```bash
claude plugin install new-skill --marketplace alexisjamet/new-skill
```

Ou depuis une session Claude Code, **une commande à la fois** (validez la première avec Entrée avant de coller la seconde, sinon elles se retrouvent dans le même champ) :

```text
/plugin marketplace add alexisjamet/new-skill
```

```text
/plugin install new-skill@new-skill
```

Lancez ensuite `/reload-plugins`, ou redémarrez Claude Code. Le skill s'appelle `/new-skill:new-skill` ; `/new-skill` fonctionne aussi tant qu'aucune autre commande ne porte ce nom.

### Autres agents, ou skill seul dans Claude Code : skills.sh

Pour Cursor, Codex, OpenCode et les autres agents compatibles avec les skills, ou pour la commande courte `/new-skill` dans Claude Code sans plugin :

```bash
npx skills@latest add alexisjamet/new-skill
```

L'installeur demande pour quels agents installer ; `-a claude-code` (ou `cursor`, `codex`, `opencode`…) les choisit d'avance, et `-g` installe pour tous vos projets plutôt que pour le dossier courant. Choisissez une seule voie, plugin ou skills.sh : avec les deux, le skill est installé deux fois.

### Claude Desktop et claude.ai

1. Téléchargez **[new-skill.zip](https://github.com/alexisjamet/new-skill/releases/latest/download/new-skill.zip)**, joint à chaque [release](https://github.com/alexisjamet/new-skill/releases/latest). N'utilisez pas le bouton « Download ZIP » de GitHub : son archive ajoute un dossier au-dessus du skill et n'est pas reconnue.
2. Vérifiez que l'exécution de code est activée (Paramètres, Capacités) : les skills en ont besoin. Sur un forfait Team ou Enterprise, un administrateur l'active pour l'organisation.
3. Dans Personnaliser, Skills, choisissez Ajouter, puis Importer, et sélectionnez `new-skill.zip`.

## Mettre à jour

| Installé comme | Pour passer à la dernière version |
| --- | --- |
| plugin | `claude plugin marketplace update new-skill && claude plugin update new-skill@new-skill`, puis redémarrez Claude Code |
| skills.sh | `npx skills@latest update new-skill` |
| Claude Desktop, claude.ai | supprimez le skill, puis importez le nouveau `new-skill.zip` |

Les nouveautés de chaque version sont dans le [CHANGELOG](CHANGELOG.md).
<!-- /skill-kit:install -->

## Compatibilité

| | Claude Code | Claude Desktop, claude.ai |
| --- | --- | --- |
| Créer ou mettre à jour un dépôt de skill | ✅ | ❌ (ni dépôt local, ni `gh`) |
| Rédiger un `SKILL.md` selon les règles du standard | ✅ | ✅ |

<!-- skill-kit:release fr -->
## Publier une version

1. Modifiez le skill dans [`skills/new-skill/`](skills/new-skill/).
2. Augmentez `version` dans [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json) : correctif `X.Y.Z+1`, ajout `X.Y+1.0`, rupture `X+1.0.0`. C'est ce seul numéro qui fait recevoir la mise à jour aux utilisateurs du plugin ; `marketplace.json` n'en porte pas.
3. Ajoutez en tête de [`CHANGELOG.md`](CHANGELOG.md) une entrée `## X.Y.Z — AAAA-MM-JJ`.
4. Fusionnez sur `main`. L'action [Release](.github/workflows/release.yml) vérifie le dépôt, crée le tag `vX.Y.Z` et la release GitHub avec les notes du changelog, et y joint `new-skill.zip`.

Sur une pull request, la même action refuse une modification de `skills/` sans nouvelle version. Pour vérifier en local : `python3 .github/scripts/check.py --base main`, et `python3 .github/scripts/check.py --build dist` pour construire le zip.
<!-- /skill-kit:release -->

## Licence

[MIT](LICENSE)
