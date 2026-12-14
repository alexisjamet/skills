# Changelog

Chaque version est taguée `vX.Y.Z` ; le même numéro est la `version` de `.claude-plugin/plugin.json`, et c'est lui qui fait recevoir la mise à jour aux utilisateurs du plugin. Les versions suivent le [versionnage sémantique](https://semver.org/lang/fr/) : majeure pour une rupture, mineure pour un ajout, correctif sinon.

## 1.1.0 — 2026-12-14

### Ajouté

- `references/writing.md` : les règles d'écriture d'un skill, reprises de mattpocock/skills et cloudflare/skills. Invocation choisie à la création (`--invocation user|model`), description courte avec un déclencheur par situation, critère de fin à chaque étape, détails propres à certains cas dans `references/`, consignes positives.
- `check.py` refuse une description de plus de 200 caractères pour un skill lancé seulement par l'utilisateur, avertit au-delà de 500 pour un skill que le modèle peut lancer, et refuse une clé d'en-tête en double.
- Le README de chaque skill propose skills.sh (`npx skills@latest add OWNER/REPO`) pour Cursor, Codex, OpenCode et les autres agents, à la place de la commande `curl` + `unzip`.

### Modifié

- `/new-skill` ne se lance plus que si l'utilisateur le tape (`disable-model-invocation`) : il crée des dépôts et publie. La nouvelle version se prépare avec `/new-skill release`.

## 1.0.0 — 2026-12-14

- Première version.
