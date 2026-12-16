# Changelog

Chaque version est taguée `vX.Y.Z` ; le même numéro est la `version` de `.claude-plugin/plugin.json`, partagée par tous les skills, et c'est lui qui fait recevoir la mise à jour aux utilisateurs du plugin. Les versions suivent le [versionnage sémantique](https://semver.org/lang/fr/) : majeure pour une rupture, mineure pour un ajout (un nouveau skill compris), correctif sinon. Chaque ligne nomme son skill.

## 2.0.0 — 2026-12-16

### Modifié

- **catchup** : le skill `catch-up` s'appelle désormais `catchup`, sans tiret. Les commandes deviennent `/catchup` et `/alexisjamet:catchup`, le zip `catchup.zip` et l'option skills.sh `--skill catchup`. C'est une rupture pour qui tapait `/catch-up`, d'où la version majeure. Les points de reprise déjà publiés restent reconnus et mis à jour : leur titre et leurs balises `catch-up-*` ne changent pas.

## 1.0.0 — 2026-12-14

Les skills sont regroupés dans un seul dépôt et un seul plugin, `alexisjamet`, qui remplace les dépôts `catch-up-skill`, `todo-skill` et `new-skill`. L'historique git de chacun est conservé, et leurs anciens changelogs sont dans `docs/history/`.

### Ajouté

- Installation de tous les skills en une commande : `claude plugin install alexisjamet --marketplace alexisjamet/skills`. Pour les autres agents ou pour n'en prendre que certains : `npx skills@latest add alexisjamet/skills`. Un zip par skill est joint à chaque release pour claude.ai.
- Une page par skill dans `docs/`, et dans le README un tableau des skills tenu à jour automatiquement.

### Modifié

- **catch-up** (repris de la version 1.2.1) et **todo** (repris de la version 2.1.2) : sans changement de comportement. Les commandes deviennent `/alexisjamet:catch-up` et `/alexisjamet:todo` ; `/catch-up` et `/todo` fonctionnent toujours.
- **new-skill** (repris de la version 1.1.0) : il ajoute un skill à ce dépôt (`skills/NOM/`, `docs/NOM.md`, ligne du README) au lieu de créer un dépôt par skill, et aligne ou publie ce dépôt. `check.py` vérifie que chaque skill a sa page et figure dans le README avec son zip.

### Corrigé

- **todo** : sous charge, une écriture concurrente dans la file locale (`todo.sh`) pouvait abandonner avec « cannot write » et perdre la tâche, quand le verrou se libérait juste au moment où elle le testait. Elle réessaie désormais. Et sur certains Linux, deux sessions pouvaient prendre le verrou en même temps et réclamer la même tâche : `todo.sh` sérialise maintenant ses écritures avec `flock` quand il existe, le verrou par dossier restant la solution portable (macOS). Le test de concurrence, lancé pour la première fois en CI, a révélé les deux.
