# Changelog

Chaque version est taguée `vX.Y.Z` ; le même numéro est la `version` de `.claude-plugin/plugin.json`, partagée par tous les skills, et c'est lui qui fait recevoir la mise à jour aux utilisateurs du plugin. Les versions suivent le [versionnage sémantique](https://semver.org/lang/fr/) : majeure pour une rupture, mineure pour un ajout (un nouveau skill compris), correctif sinon. Chaque ligne nomme son skill.

## 2.3.0 — 2026-12-21

### Modifié

- **catchup** : le point de reprise est donné dans la conversation, en 20 lignes au plus, et ne crée plus d'artefact. Il garde les mêmes blocs : « En bref », « À toi de jouer », « Choix faits sans toi », « Liens » et « Avancement ». Un nouvel appel ne relit que ce qui a suivi le point précédent, et ajoute « Depuis le dernier point ». Les points de reprise déjà publiés en artefact ne sont plus mis à jour.

## 2.2.1 — 2026-12-17

### Modifié

- **catchup** : le point de reprise est beaucoup plus court et se lit en une minute. Quatre sections au lieu de sept, dans l'ordre d'utilité : « À toi de jouer » (5 actions au plus, risques en tête), « Choix faits sans toi » (5 au plus, seulement ceux qu'on pourrait vouloir autrement ou coûteux à défaire), « Liens » (4 au plus) et « Avancement » (3 lignes). Les décisions déjà validées et la section « Points d'attention » disparaissent : un risque devient une action. Chaque ligne fait 20 mots au plus et ne reste que si elle change ce que l'utilisateur va faire. La réponse dans la conversation tient en trois lignes. Un point de reprise publié dans l'ancien format est réécrit dans le nouveau à sa prochaine mise à jour.

## 2.2.0 — 2026-12-16

### Modifié

- **new-skill** : le standard ne propose plus de skill lancé par l'utilisateur seulement. `disable-model-invocation` et `argument-hint` empêchaient claude.ai d'accepter le dépôt comme marketplace. `check.py` refuse désormais toute clé d'en-tête en dehors de celles du validateur de skills d'Anthropic (`name`, `description`, `allowed-tools`, `license`, `compatibility`, `metadata`). Un skill qui agit au dehors (publier, créer un dépôt) limite ses déclencheurs à une demande explicite et finit sur une pull request. `scaffold.py add` perd son option `--invocation`, et le tableau des skills du README dit « `/nom` ou automatique » pour tous.

## 2.1.1 — 2026-12-16

### Corrigé

- **new-skill** : claude.ai refusait d'ajouter le dépôt comme marketplace (« 1 plugin failed validation »), alors que `claude plugin validate --strict` l'acceptait. Deux causes probables sont retirées. D'abord, les modèles de fichiers cachés du skill (`assets/repo/.claude-plugin/`, `.github/`, `.gitignore`) s'appellent maintenant `dot-claude-plugin/`, `dot-github/` et `dot-gitignore` ; `scaffold.py` leur redonne leur nom en les copiant, et `check.py` refuse désormais tout fichier caché dans un skill. Ensuite, l'en-tête du skill ne contient plus `disable-model-invocation` ni `argument-hint`. Claude peut donc aussi lancer new-skill quand on lui demande de créer, mettre à jour ou publier un skill.

## 2.1.0 — 2026-12-16

Repris de la PR #15 de Vincent Vercamer sur `todo-skill`, pour parler le format de liste de tâches de `pyduan/agentic-organization`.

### Modifié

- **todo** : les ids ont quatre caractères, une lettre, un chiffre, une lettre, un chiffre (`k7q2`). Une ligne se lit ainsi aussi comme un id du format `^id` de `pyduan/agentic-organization`, dont l'analyseur en veut de quatre à huit. Les ids à trois caractères déjà dans une file restent valides.
- **todo** : `drop` ne supprime plus la tâche. Elle est cochée avec `dropped: <raison>` et gardée. Les tâches terminées ne sont plus effacées au bout de 7 jours : `/todo` et la page montrent celles de la dernière semaine, parce que la raison de la fin d'une tâche vaut plus, plus tard, que la coche.
- **todo** : le bouton « Remove » de la page devient « Drop » et fait de même.

### Ajouté

- **todo** : les questions ouvertes reviennent. Chaque confirmation et chaque rapport se termine par les tâches `[?]` qui attendent encore une réponse de l'utilisateur.
- **todo** : `todo.sh questions` affiche les lignes bloquées, et rien quand il n'y en a pas ; `todo.sh drop <id> [raison]`.

### Corrigé

- **todo** et **catchup** : la page de la file et le gabarit du point de reprise utilisent les polices du système au lieu de les charger depuis Google Fonts. Ouvrir une de ces pages ne contacte plus aucun serveur tiers. Les points de reprise déjà publiés gardent leur police jusqu'à leur recréation.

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
