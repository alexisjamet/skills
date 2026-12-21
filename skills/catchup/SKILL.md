---
name: catchup
description: "Point de reprise en français d'une session longue, donné dans la conversation en quelques lignes : où on en est, ce que l'utilisateur doit faire, les choix faits sans lui, les liens à tester. À utiliser quand l'utilisateur tape /catchup, demande où en est la session ou un récapitulatif, ou revient sur une session dont il a perdu le fil."
---

# Catch-up : point de reprise de session

L'utilisateur a perdu le fil d'une session longue. Il veut, en trente secondes : où on en est, ce qu'il doit faire, et les choix que Claude a faits sans lui. La réponse tient dans la conversation, sans artefact ni fichier.

**Règle de pertinence**, à appliquer à chaque ligne : garde-la seulement si l'utilisateur ferait quelque chose de différent après l'avoir lue. Le travail interne (outils appelés, fichiers lus, étapes intermédiaires, justifications) n'y passe pas.

**Langue** : tout en français, même si la session était en anglais. Les identifiants techniques (fichiers, branches, commandes) restent tels quels.

## Étape 1 : relire l'historique

Après une compaction, ta mémoire du début n'est qu'un résumé. Dans Claude Code, relis le transcript brut (lecture seule) :

```bash
T=$(ls ~/.claude/projects/*/"${CLAUDE_CODE_SESSION_ID:-none}".jsonl 2>/dev/null || ls -t ~/.claude/projects/*/*.jsonl | head -1)

# Point de reprise précédent (vide s'il n'y en a pas) : on ne relit que ce qui suit
S=$(jq -r 'select(.isSidechain|not) | select(
    (.type=="assistant" and any(.message.content[]?; .type=="tool_use" and .name=="Skill" and ((.input.skill // "") | test("catch-?up"))))
    or (.type=="user" and ((.message.content | tostring) | test("<command-name>/(alexisjamet:)?catch-?up</command-name>"))))
  | .timestamp' "$T" | sed '$d' | tail -1); echo "depuis : ${S:-début}"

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

Quand `S` n'est pas vide, un point de reprise a déjà été donné dans la conversation : pars de lui et ne relis que la suite. Lis tout, par morceaux si besoin ; sans `jq`, utilise `grep`. Ignore l'appel à catchup lui-même. Hors de Claude Code, ou sans transcript, pars du contexte et signale en une ligne que le début n'est connu que par un résumé.

Étape terminée quand tu peux dire en une phrase l'objectif actuel de la session (pas seulement la demande initiale).

## Étape 2 : vérifier l'état réel

Ce qui a été dit et ce qui a été fait divergent souvent. S'il y a du code, en lecture seule :

```bash
git status --short; git branch --show-current
git log --oneline --since="<premier message>"; git log --oneline @{u}..HEAD 2>/dev/null
```

Puis vérifie les livrables à montrer, et seulement eux : PR (`gh api`, état), artefacts (`get_artifact`, lien actuel), URL de preview ou de déploiement (`curl -sI`), branche (lien construit depuis `git remote get-url origin`). Un `localhost` dans un conteneur distant n'est pas ouvrable par l'utilisateur : dis-le. Écarte la documentation consultée, les formulaires et les URL d'API.

Étape terminée quand chaque affirmation sur l'avancement et chaque lien retenu s'appuie sur une vérification de cette exécution.

## Étape 3 : trier

Range ce que tu as trouvé dans ces cases, et jette le reste :

- **À faire par l'utilisateur** : questions restées sans réponse, choix à trancher, choses à tester ou relire, et tout risque qui demande une action (code non poussé dans un environnement éphémère, secret en clair, test en échec, action irréversible à venir). Les risques passent en tête.
- **Choix faits sans lui** : seulement ceux qu'il pourrait vouloir autrement, ou coûteux à défaire (architecture, bibliothèque, interprétation d'une consigne ambiguë, raccourci, test sauté, action extérieure comme un push ou une PR, fichier touché hors périmètre). Un détail d'implémentation sans enjeu n'y va pas.
- **Liens** : les livrables vérifiés à l'étape 2.
- **Avancement** : fait (vérifié), reste à faire côté Claude, état git.

Les décisions déjà validées par l'utilisateur, et les choix qu'il a validés depuis le point précédent, ne figurent nulle part : il les connaît.

Étape terminée quand chaque élément gardé passe la règle de pertinence.

## Étape 4 : répondre

Réponds avec ce format, et rien d'autre : pas d'introduction, pas de conclusion, pas de titre.

```markdown
**En bref** : <objectif, en une phrase>. <Où on en est, en une phrase>.

**Depuis le dernier point** : <ce qui a changé, une phrase ; seulement si S n'est pas vide>

**À toi de jouer**
1. [Risque] <verbe à l'infinitif + quoi, avec le lien ou la commande>
2. [Décider] <question fermée> ? Je recommande <option>.
3. [Tester] <quoi>, sur <lien> : <ce qu'il faut vérifier>.

**Choix faits sans toi**
1. <ce qui a été choisi>, au lieu de <alternative> (coûteux à défaire)

**Liens** : [<livrable>](<url>) · [<livrable>](<url>)

**Avancement** : fait <…> ; reste <…> ; branche `<…>`, <poussée / non poussée>.
```

Plafonds, à tenir même si la session est très longue :

1. « À toi de jouer » : 5 actions ; « Choix faits sans toi » : 5 choix ; « Liens » : 4 liens. Le tout tient en 20 lignes.
2. Une ligne par élément, 20 mots au plus. Le résultat seulement : pas de justification, pas d'historique.
3. Étiquettes d'action : `[Risque]`, `[Décider]`, `[Tester]`, `[Relire]`, `[Répondre]`. « (coûteux à défaire) » seulement quand c'est vrai.
4. Mots simples ; pas de jargon interne (noms d'outils, d'étapes, de commandes `jq`).
5. Un bloc vide disparaît. Si rien n'attend l'utilisateur, « À toi de jouer » dit « Rien, tu peux laisser tourner. »
6. Les listes sont numérotées pour qu'il réponde par numéro (« choix 2 : non »).

Étape terminée quand la réponse suit le format, respecte les plafonds et se lit en trente secondes.

Termine ton tour là : l'utilisateur relit, puis valide ou corrige. Ce skill n'écrit rien d'autre que cette réponse.
