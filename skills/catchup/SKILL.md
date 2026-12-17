---
name: catchup
description: "Point de reprise en français d'une session longue, publié dans un artefact court mis à jour à chaque appel : où on en est, ce que l'utilisateur doit faire, les choix faits sans lui, les liens à tester. À utiliser quand l'utilisateur tape /catchup, demande où en est la session ou un récapitulatif, ou revient sur une session dont il a perdu le fil."
---

# Catch-up : point de reprise de session

L'utilisateur a perdu le fil d'une session longue. Il veut, en une minute de lecture : où on en est, ce qu'il doit faire, et les choix que Claude a faits sans lui. Tout le reste est du bruit.

**Règle de pertinence**, à appliquer à chaque ligne : garde-la seulement si l'utilisateur ferait quelque chose de différent après l'avoir lue. Le travail interne (outils appelés, fichiers lus, étapes intermédiaires, justifications) n'y passe pas.

**Langue** : tout en français, même si la session était en anglais. Les identifiants techniques (fichiers, branches, commandes) restent tels quels.

## Étape 0 : retrouver l'artefact de la session

Le point de reprise vit dans un artefact propre à la session : créé au premier appel, mis à jour ensuite.

```bash
T=$(ls ~/.claude/projects/*/"${CLAUDE_CODE_SESSION_ID:-none}".jsonl 2>/dev/null || ls -t ~/.claude/projects/*/*.jsonl | head -1)
SID=$(basename "$T" .jsonl); echo "session ${SID:0:8}"

# Slug du dernier artefact catch-up publié dans cette session
jq -rs '[.[] | select(.type=="assistant") | .message.content[]? | select(.type=="tool_use" and (.name|test("publish_(version|files)$")) and ((.input.title // "") | startswith("Catch-up"))) | .id] as $ids
  | .[] | select(.type=="user") | .message.content[]? | select(.type=="tool_result" and (.tool_use_id as $i | $ids | index($i)))
  | (.content | if type=="string" then . else map(.text? // "") | join(" ") end) | scan("\"slug\"\\s*:\\s*\"([^\"]+)\"")[0]' "$T" | tail -1
```

1. **Slug trouvé** : `read_artifact`. Note `base_version` et la date de couverture (`<meta name="catch-up-maj">`). C'est une **mise à jour**.
2. **Sinon** : `list_artifacts` avec `query` = les 8 premiers caractères de `SID`, et vérifie `<meta name="catch-up-session">`.
3. **Toujours rien** : **création**.
4. **Pas d'outils d'artefacts** : le point de reprise ira dans la conversation, en Markdown, avec les mêmes sections.

Étape terminée quand tu sais si c'est une création, une mise à jour (`slug`, `base_version`) ou une réponse dans la conversation.

## Étape 1 : relire l'historique

Après une compaction, ta mémoire du début n'est qu'un résumé. Dans Claude Code, relis le transcript brut (lecture seule) :

```bash
S=""   # en mise à jour : la valeur de catch-up-maj (ex. 2026-12-14T09:57:00Z)

# Dernier horodatage : future date de couverture
jq -r 'select(.timestamp) | .timestamp' "$T" | tail -1

# Messages de l'utilisateur et résumés de compaction
jq -r --arg s "$S" 'select(.type=="user" and (.isMeta|not) and (.isSidechain|not) and .timestamp > $s)
  | (.message.content | if type=="string" then . else (map(select(.type=="text").text) | join("\n")) end) as $c
  | select($c != "" and ($c | startswith("<") | not))
  | "\n## \(.timestamp[0:16]) \(if .isCompactSummary then "RÉSUMÉ DE COMPACTION" else "UTILISATEUR" end)\n\($c)"' "$T"

# Réponses de Claude (tronquées) et fichiers écrits
jq -r --arg s "$S" 'select(.type=="assistant" and (.isSidechain|not) and .timestamp > $s) | .timestamp[0:16] as $t | .message.content[]?
  | if .type=="text" then "\($t) CLAUDE : \(.text[0:400])"
    elif .type=="tool_use" and (.name|test("^(Write|Edit|MultiEdit|NotebookEdit)$")) then "\($t) FICHIER \(.name) : \(.input.file_path)"
    else empty end' "$T"

# Liens donnés à l'utilisateur
jq -r --arg s "$S" 'select(.type=="assistant" and (.isSidechain|not) and .timestamp > $s) | .timestamp[0:16] as $t
  | .message.content[]? | select(.type=="text") | .text | scan("https?://[^\\s)>\\]`\"]+") | "\($t) \(.)"' "$T" | sort -k2 -u
```

Lis tout, par morceaux si besoin ; sans `jq`, utilise `grep`. Ignore l'appel à catchup lui-même. Hors de Claude Code, ou sans transcript, pars du contexte et signale que le début n'est connu que par un résumé.

Étape terminée quand tu peux dire en une phrase l'objectif actuel de la session (pas seulement la demande initiale).

## Étape 2 : vérifier l'état réel

Ce qui a été dit et ce qui a été fait divergent souvent. S'il y a du code, en lecture seule :

```bash
git status --short; git branch --show-current
git log --oneline --since="<premier message>"; git log --oneline @{u}..HEAD 2>/dev/null
```

Puis vérifie les livrables à montrer, et seulement eux : artefacts (`get_artifact`, lien actuel), PR (`gh api`, état), URL de preview ou de déploiement (`curl -sI`), branche (lien construit depuis `git remote get-url origin`). Un `localhost` dans un conteneur distant n'est pas ouvrable par l'utilisateur : dis-le. Écarte la documentation consultée, les formulaires et les URL d'API.

Étape terminée quand chaque affirmation sur l'avancement et chaque lien retenu s'appuie sur une vérification de cette exécution.

## Étape 3 : trier

Range ce que tu as trouvé dans quatre cases, et jette le reste :

- **À faire par l'utilisateur** : questions restées sans réponse, choix à trancher, choses à tester ou relire, et tout risque qui demande une action (code non poussé dans un environnement éphémère, secret en clair, test en échec, action irréversible à venir). Les risques passent en tête.
- **Choix faits sans lui** : seulement ceux qu'il pourrait vouloir autrement, ou coûteux à défaire (architecture, bibliothèque, interprétation d'une consigne ambiguë, raccourci, test sauté, action extérieure comme un push ou une PR, fichier touché hors périmètre). Un détail d'implémentation sans enjeu n'y va pas.
- **Avancement** : fait (vérifié), reste à faire côté Claude.
- **Liens** : les livrables vérifiés à l'étape 2.

Les décisions déjà validées par l'utilisateur ne figurent nulle part : il les connaît.

Étape terminée quand chaque élément gardé passe la règle de pertinence.

## Étape 4 : écrire la page

**Création** : lis [`references/gabarit.html`](references/gabarit.html) (dossier de ce skill, `${CLAUDE_SKILL_DIR}`), garde son style et sa structure, remplace les `…`.

**Mise à jour** : pars de la page lue à l'étape 0 et récris tout d'après l'état vérifié, en ajoutant « Depuis le dernier point ». Un choix que l'utilisateur a validé ou corrigé depuis disparaît. Incrémente `catch-up-n`, mets à jour `catch-up-maj`. Si la page suit l'ancien format (sections numérotées de 1 à 7), remplace-la par la structure du gabarit.

Plafonds, à tenir même si la session est très longue :

| Bloc | Maximum |
|---|---|
| En bref | 2 phrases : l'objectif, puis où on en est |
| Depuis le dernier point (mise à jour) | 3 lignes |
| 1. À toi de jouer | 5 actions |
| 2. Choix faits sans toi | 5 choix |
| 3. Liens | 4 liens |
| 4. Avancement | 3 lignes : fait, reste à faire côté Claude, état git |

Style :

1. Une ligne par élément, 20 mots au plus. Pas de justification, pas d'historique : le résultat seulement.
2. Mots simples ; pas de jargon interne (noms d'outils, d'étapes, de commandes `jq`).
3. Action : une étiquette (`[Décider]`, `[Tester]`, `[Relire]`, `[Répondre]`, `[Risque]`), un verbe à l'infinitif, et le lien ou la commande exacte. Une décision se pose en question fermée avec ta recommandation : « Garder SQLite ou passer à Postgres ? Je recommande SQLite. »
4. Choix : « ce qui a été choisi — au lieu de l'alternative ». Ajoute « coûteux à défaire » seulement quand c'est vrai.
5. Listes numérotées, pour qu'il réponde par numéro (« choix 2 : non »). Une section vide disparaît ; si rien n'attend l'utilisateur, la section 1 dit « Rien, tu peux laisser tourner ».
6. Liens cliquables (`<a href>`), et `& < > "` échappés dans les textes repris du transcript.

Étape terminée quand la page respecte les plafonds et se lit en une minute.

## Étape 5 : publier et répondre

1. **Création** : `publish_version` avec `title` « Catch-up · <sujet> · <8 premiers caractères de SID> » (préfixe et identifiant servent à la retrouver), `icon` « notes ».
2. **Mise à jour** : `publish_version` avec `slug`, `base_version` et la page complète, sans `title` ni `icon` ; `shared_live` si l'artefact est partagé. En cas de conflit, relis et recommence.
3. **Dans la conversation**, trois lignes :
   1. le lien de l'artefact (créé ou mis à jour) ;
   2. la phrase « En bref » ;
   3. le nombre d'actions qui attendent l'utilisateur, et la première.

Termine ton tour là : l'utilisateur relit, puis valide ou corrige. L'artefact est la seule chose que ce skill écrit.
