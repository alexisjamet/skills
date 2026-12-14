# catch-up

Skill qui sert à reprendre une session longue dont on a perdu le fil. Le point de reprise est publié **en français** dans un artefact attaché à la session. À chaque nouvel appel, le même artefact est mis à jour, sans recalculer ce qui ne bouge plus, comme la demande initiale.

```text
/catch-up
```

Ou, sans nommer le skill : « on en est où ? », « rappelle-moi le contexte », « fais-moi un point ».

## Ce que fait le skill

Le point de reprise couvre :

1. l'objet de la session : la demande initiale, le problème, le périmètre et ses évolutions ;
2. l'état d'avancement, vérifié dans git ;
3. les liens pour tester et relire : artefacts, interface déployée ou locale, PR, branche, fichiers produits, chacun vérifié ;
4. les décisions validées par l'utilisateur ;
5. les décisions prises par Claude sans validation, à valider ou corriger ;
6. les points d'attention : sécurité, actions irréversibles, travail non poussé, etc. ;
7. **ce que l'utilisateur doit faire maintenant** : une liste priorisée d'actions étiquetées [Décider], [Tester], [Relire], [Relancer] ou [Répondre], chacune avec le lien ou la commande exacte.

Le format est court et entièrement numéroté, pour qu'on puisse répondre par numéro (« OK pour 5.2 »). Dans la conversation, Claude ne donne que le lien de l'artefact, une phrase de synthèse et la première action à mener.

Le skill tient dans [`skills/catch-up/SKILL.md`](../skills/catch-up/SKILL.md), sans script ; le gabarit de la page, qui ne sert qu'à la création, est dans [`references/gabarit.html`](../skills/catch-up/references/gabarit.html). Dans Claude Code, il relit le transcript brut de la session (`~/.claude/projects/…/<session-id>.jsonl`) avec `jq`. La demande initiale reste ainsi exacte même après une compaction du contexte.

## Compatibilité

| | Claude Code | Claude Desktop, claude.ai |
|---|---|---|
| Point de reprise en français, dans un artefact mis à jour | ✅ | ✅ |
| Relecture du transcript complet, même après compaction | ✅ | ❌ (contexte de la conversation seulement) |
| Vérification git et des liens | ✅ | ❌ (pas d'accès au dépôt local) |

La relecture du transcript utilise `jq` ; sans `jq`, Claude se rabat sur une recherche avec `grep`. L'artefact nécessite les outils d'artefacts de Claude : s'ils ne sont pas disponibles, le point de reprise est rédigé dans la conversation.

Installation : voir le [README](../README.md#installation). Versions antérieures au regroupement : [historique](history/catch-up.md).
