# catchup

Skill qui sert à reprendre une session longue dont on a perdu le fil. Le point de reprise est donné **en français**, directement dans la conversation, en 20 lignes au plus.

```text
/catchup
```

Ou, sans nommer le skill : « on en est où ? », « rappelle-moi le contexte », « fais-moi un point ».

## Ce que fait le skill

Une réponse courte, lisible en trente secondes :

- **En bref** : l'objectif de la session et où on en est, en deux phrases ;
- **Depuis le dernier point** : ce qui a changé, quand un point de reprise a déjà été donné ;
- **À toi de jouer** : 5 actions au plus, risques en tête, étiquetées [Risque], [Décider], [Tester], [Relire] ou [Répondre], chacune avec le lien ou la commande exacte ;
- **Choix faits sans toi** : seulement ceux qu'on pourrait vouloir autrement ou coûteux à défaire, avec l'alternative écartée ;
- **Liens** : les livrables à tester ou relire, chacun vérifié ;
- **Avancement** : fait, reste à faire, état git vérifié.

Une ligne n'est gardée que si elle change ce que l'utilisateur va faire ; les décisions qu'il a déjà validées n'y figurent pas. Les listes sont numérotées pour répondre par numéro (« choix 2 : non »).

Le skill tient dans [`skills/catchup/SKILL.md`](../skills/catchup/SKILL.md), sans script. Dans Claude Code, il relit le transcript brut de la session (`~/.claude/projects/…/<session-id>.jsonl`) avec `jq`. La demande initiale reste ainsi exacte même après une compaction du contexte.

## Compatibilité

| | Claude Code | Claude Desktop, claude.ai |
|---|---|---|
| Point de reprise en français, dans la conversation | ✅ | ✅ |
| Relecture du transcript complet, même après compaction | ✅ | ❌ (contexte de la conversation seulement) |
| Vérification git et des liens | ✅ | ❌ (pas d'accès au dépôt local) |

La relecture du transcript utilise `jq` ; sans `jq`, Claude se rabat sur une recherche avec `grep`.

Installation : voir le [README](../README.md#installation). Versions antérieures au regroupement : [historique](history/catchup.md).
