# catchup

Skill qui sert à reprendre une session longue dont on a perdu le fil. Le point de reprise est publié **en français** dans un artefact attaché à la session. À chaque nouvel appel, le même artefact est mis à jour, sans recalculer ce qui ne bouge plus, comme la demande initiale.

```text
/catchup
```

Ou, sans nommer le skill : « on en est où ? », « rappelle-moi le contexte », « fais-moi un point ».

## Ce que fait le skill

Une page courte, lisible en une minute, en quatre sections :

1. **À toi de jouer** : 5 actions au plus, risques en tête, étiquetées [Risque], [Décider], [Tester], [Relire] ou [Répondre], chacune avec le lien ou la commande exacte ;
2. **Choix faits sans toi** : seulement ceux qu'on pourrait vouloir autrement ou coûteux à défaire, avec l'alternative écartée ;
3. **Liens** : les livrables à tester ou relire, chacun vérifié ;
4. **Avancement** : fait, reste à faire, état git vérifié.

En tête, deux phrases : l'objectif de la session et où on en est. Une ligne n'est gardée que si elle change ce que l'utilisateur va faire ; les décisions qu'il a déjà validées n'y figurent pas. Tout est numéroté pour répondre par numéro (« choix 2 : non »). Dans la conversation, Claude ne donne que le lien de l'artefact, la phrase de synthèse et la première action.

Le skill tient dans [`skills/catchup/SKILL.md`](../skills/catchup/SKILL.md), sans script ; le gabarit de la page, qui ne sert qu'à la création, est dans [`references/gabarit.html`](../skills/catchup/references/gabarit.html). Dans Claude Code, il relit le transcript brut de la session (`~/.claude/projects/…/<session-id>.jsonl`) avec `jq`. La demande initiale reste ainsi exacte même après une compaction du contexte.

## Compatibilité

| | Claude Code | Claude Desktop, claude.ai |
|---|---|---|
| Point de reprise en français, dans un artefact mis à jour | ✅ | ✅ |
| Relecture du transcript complet, même après compaction | ✅ | ❌ (contexte de la conversation seulement) |
| Vérification git et des liens | ✅ | ❌ (pas d'accès au dépôt local) |

La relecture du transcript utilise `jq` ; sans `jq`, Claude se rabat sur une recherche avec `grep`. L'artefact nécessite les outils d'artefacts de Claude : s'ils ne sont pas disponibles, le point de reprise est rédigé dans la conversation.

Installation : voir le [README](../README.md#installation). Versions antérieures au regroupement : [historique](history/catchup.md).
