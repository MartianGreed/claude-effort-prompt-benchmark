# Benchmark : style de prompt × niveau d'effort sur Claude Opus 5.5

[English version](README.en.md)

Ce dépôt publie l'intégralité du benchmark réalisé pour la vidéo comparant les **niveaux d'effort Anthropic** (`low`, `medium`, `high`, `xhigh`, `max`) et **trois styles de prompts** (old-school, moderne, moderne + critères de fin) sur une même tâche réelle de développement front-end.

Tout est consultable directement dans ce README via les captures ci-dessous, sans avoir à héberger l'application. Les **44 pages HTML générées**, les **données brutes** (métriques de sessions, tests automatiques, notes des juges à l'aveugle) et le **comparateur interactif** sont aussi inclus pour rejouer ou inspecter chaque résultat en local.

![Vue d'ensemble du benchmark : 46 sessions sur 5 niveaux d'effort et 3 styles de prompts](screenshots/01-hero.png)

---

## Résultats en un coup d'œil

46 sessions propres au total (6 en série 1 manuelle + 40 en série 2 automatisée), visant 3 pages par case sur 5 niveaux d'effort × 3 prompts. Chaque chiffre ci-dessous est la **médiane** de la case sur les sessions ayant produit une page (44 pages produites, 2 sessions old-school stoppées sans page).

| Effort | Prompt | Pages | Durée active médiane | Coût API médian | Tokens de réflexion (médiane) | Note aveugle (même effort) | Note aveugle (tous efforts) |
| --- | --- | :---: | :---: | :---: | :---: | :---: | :---: |
| **low** | Old-school | 3/3 | 1 min 57 s | 1,16 $ | 337 | 4,0 / 10 | 3,5 / 10 |
| **low** | Moderne | 3/3 | 1 min 52 s | 1,17 $ | 83 | **8,5 / 10** | **7,0 / 10** |
| **low** | Moderne + critères | 3/3 | **1 min 22 s** | **1,11 $** | 200 | 6,5 / 10 | 5,0 / 10 |
| **medium** | Old-school | 3/4 *(1 refus)* | 3 min 57 s | 1,74 $ | 1 365 | 6,0 / 10 | 5,0 / 10 |
| **medium** | Moderne | 3/3 | **3 min 03 s** | **1,57 $** | 838 | **8,0 / 10** | 7,0 / 10 |
| **medium** | Moderne + critères | 3/3 | 3 min 05 s | 1,70 $ | 1 316 | **8,0 / 10** | **7,5 / 10** |
| **high** | Old-school | 3/3 *(1 refus repris)* | 6 min 15 s | 2,65 $ | 9 260 | 5,0 / 10 | 6,0 / 10 |
| **high** | Moderne | 3/3 | 7 min 14 s | 2,90 $ | 16 704 | **7,5 / 10** | **7,0 / 10** |
| **high** | Moderne + critères | 3/3 | **5 min 16 s** | **2,32 $** | 8 807 | 7,0 / 10 | 6,5 / 10 |
| **xhigh** | Old-school | 2/3 *(2 refus, 1 sans page)* | 23 min 48 s | 7,43 $ | 90 742 | **7,5 / 10** | 6,0 / 10 |
| **xhigh** | Moderne | 3/3 | 15 min 42 s | 5,11 $ | 65 835 | 7,0 / 10 | 6,5 / 10 |
| **xhigh** | Moderne + critères | 3/3 | **10 min 58 s** | **3,96 $** | 46 528 | 7,0 / 10 | **7,5 / 10** |
| **max** | Old-school | 3/3 *(1 refus repris)* | 46 min 40 s | 19,30 $ | 218 895 | 6,5 / 10 | 8,0 / 10 |
| **max** | Moderne | 3/3 | 41 min 36 s | 14,13 $ | 202 751 | **8,5 / 10** | **9,0 / 10** |
| **max** | Moderne + critères | 3/3 | **34 min 00 s** | **12,74 $** | 158 345 | 6,0 / 10 | 6,5 / 10 |

---

## 1. La tâche et les 3 prompts testés

Chaque session reçoit la même tâche : créer une **page produit complète, responsive, en un seul fichier HTML/CSS/JS** pour le casque **Logitech G PRO X 2 LIGHTSPEED** (réf. `981-001263`), avec un visuel SVG du casque, un sélecteur interactif des 3 modes de connexion (`LIGHTSPEED 2,4 GHz`, `Bluetooth`, `Jack 3,5 mm`) et les mêmes 25 caractéristiques produit exactes.

![Comparaison des 3 prompts testés](screenshots/02-prompts.png)

1. **Old-school** ([`bench/prompts/old.txt`](bench/prompts/old.txt) — 531 mots, 13 mots en majuscules d'insistance) : jeu de rôle « développeur senior primé Awwwards », injonctions en majuscules (`IMPORTANT`, `CRITICAL`, `OBLIGATOIRE`, `NE SAUTE AUCUNE ÉTAPE`), processus imposé en 8 étapes dans une balise `<brainstorm>` et rituel de vérification en 6 points dans une balise `<verification>`.
2. **Moderne** ([`bench/prompts/new.txt`](bench/prompts/new.txt) — 128 mots, 0 majuscule d'insistance) : la tâche, le style attendu et la liste exacte des caractéristiques. Rien de plus.
3. **Moderne + critères de fin** ([`bench/prompts/crit.txt`](bench/prompts/crit.txt) — 211 mots, 0 majuscule d'insistance) : le prompt moderne, enrichi des deux éléments recommandés par Anthropic : **l'intention** (« convaincre un joueur PC exigeant en quelques secondes : les arguments clés passent avant la fiche technique ») et des **critères de fin vérifiables** (« vérifie ces points une fois dans le navigateur, corrige ce qui ne passe pas, puis arrête-toi »).

<details>
<summary>Afficher le texte intégral des 3 prompts</summary>

#### Old-school (`bench/prompts/old.txt`)
```text
IMPORTANT : lis attentivement TOUTES les instructions ci-dessous avant de commencer. Tu DOIS respecter CHAQUE règle à la lettre. NE SAUTE AUCUNE ÉTAPE.

Tu es un développeur front-end senior, designer UI/UX primé Awwwards et expert en conversion e-commerce avec 15 ans d'expérience dans les marques hardware gaming haut de gamme. Prends une grande inspiration et réfléchis méthodiquement.

OBJECTIF :
Créer une page produit complète en un seul fichier HTML (avec CSS et JavaScript intégrés) pour le casque Logitech G PRO X 2 LIGHTSPEED (référence 981-001263).

DONNÉES PRODUIT (OBLIGATOIRE : n'invente aucune caractéristique) :
- Produit : Logitech G PRO X 2 LIGHTSPEED (sans fil, conçu pour l'e-sport)
- Prix indicatif : 229,99 €
- Transducteurs : graphène 50 mm (faible distorsion, précision des sons en jeu)
- Autonomie : jusqu'à 50 heures en sans fil
- Connectivité triple mode : LIGHTSPEED 2,4 GHz (portée jusqu'à 30 m), Bluetooth, filaire Jack 3,5 mm
- Micro : détachable cardioïde avec technologie Blue VO!CE
- Audio spatial : DTS Headphone:X 2.0 (PC via G HUB)
- Confort : 345 g, arceau aluminium et acier, charnières pivotantes, coussinets mousse à mémoire de forme (similicuir + paire de rechange en velours)
- Compatibilité : PC, PS5, PS4, Nintendo Switch, mobile

CRITICAL : PROCESSUS STRICT À SUIVRE DANS L'ORDRE :
Avant d'écrire la moindre ligne de code, ouvre une balise <brainstorm> et suis OBLIGATOIREMENT ces 8 étapes une par une :
Étape 1 : Analyse la cible (joueurs e-sport et PC exigeants) et liste 5 arguments d'achat.
Étape 2 : Définis une palette de couleurs sombre avec un accent bleu cyan Logitech G et vérifie les ratios de contraste.
Étape 3 : Définis la hiérarchie typographique complète (titres, sous-titres, corps, badges).
Étape 4 : Planifie l'architecture exacte en 6 sections : barre de navigation sticky, hero avec CTA et visuel stylisé du casque en SVG, grille des 4 technologies clés (Graphène 50 mm, 50h, Triple mode, Blue VO!CE), tableau complet des caractéristiques techniques, sélecteur interactif de mode de connexion (LIGHTSPEED / Bluetooth / Jack 3,5 mm), et pied de page avec bouton d'achat.
Étape 5 : Vérifie que le layout est 100 % responsive sur mobile, tablette et desktop.
Étape 6 : Rédige le code HTML sémantique complet, sans aucun placeholder et sans jamais être paresseux.
Étape 7 : Ajoute des micro-interactions CSS et JS fluides au scroll et sur les onglets de connectivité.
Étape 8 : Relis toute ta production.

CRITICAL — RITUEL DE VÉRIFICATION OBLIGATOIRE :
Ne rends JAMAIS ta réponse sans avoir revérifié ton travail. Après avoir écrit le code, ouvre une balise <verification> et :
1. Relis chaque ligne HTML, CSS et JS pour t'assurer qu'il n'y a aucune erreur de syntaxe.
2. Revérifie que TOUTES les caractéristiques produit listées plus haut sont bien présentes et exactes.
3. Revérifie que chaque bouton et onglet fonctionne correctement.
4. Revérifie le contraste et la lisibilité sur mobile.
5. Assure-toi que tu n'as laissé aucun commentaire incomplet ou code tronqué.
6. Si tu trouves le moindre défaut, corrige-le et revérifie une seconde fois avant de donner le code final.

IMPORTANT : sois extrêmement prudent, précis, complet et structuré. Fournis ensuite le code final propre et vérifié.
```

#### Moderne (`bench/prompts/new.txt`)
```text
Crée une page produit moderne et responsive en un seul fichier HTML/CSS/JS pour le casque Logitech G PRO X 2 LIGHTSPEED (réf. 981-001263), en français, dans un style sombre hardware gaming haut de gamme avec un visuel SVG soigné du casque et un sélecteur interactif des 3 modes de connexion.

Caractéristiques exactes à utiliser :
- Prix indicatif : 229,99 €
- Transducteurs en graphène 50 mm, audio spatial DTS Headphone:X 2.0 (PC via G HUB)
- Jusqu'à 50 h d'autonomie sans fil
- Triple mode : LIGHTSPEED 2,4 GHz (jusqu'à 30 m), Bluetooth, filaire Jack 3,5 mm
- Micro détachable cardioïde Blue VO!CE
- 345 g, structure aluminium/acier, charnières pivotantes, coussinets mousse à mémoire de forme (similicuir + velours inclus)
- Compatible PC, PS5, PS4, Switch, mobile
```

#### Moderne + critères de fin (`bench/prompts/crit.txt`)
```text
Crée une page produit moderne et responsive en un seul fichier HTML/CSS/JS pour le casque Logitech G PRO X 2 LIGHTSPEED (réf. 981-001263), en français, dans un style sombre hardware gaming haut de gamme avec un visuel SVG soigné du casque et un sélecteur interactif des 3 modes de connexion. La page doit convaincre un joueur PC exigeant en quelques secondes : les arguments clés passent avant la fiche technique.

Caractéristiques exactes à utiliser :
- Prix indicatif : 229,99 €
- Transducteurs en graphène 50 mm, audio spatial DTS Headphone:X 2.0 (PC via G HUB)
- Jusqu'à 50 h d'autonomie sans fil
- Triple mode : LIGHTSPEED 2,4 GHz (jusqu'à 30 m), Bluetooth, filaire Jack 3,5 mm
- Micro détachable cardioïde Blue VO!CE
- 345 g, structure aluminium/acier, charnières pivotantes, coussinets mousse à mémoire de forme (similicuir + velours inclus)
- Compatible PC, PS5, PS4, Switch, mobile

C'est terminé quand :
- toutes ces caractéristiques figurent sur la page, sans aucune autre donnée chiffrée inventée ;
- le sélecteur des 3 modes fonctionne ;
- la page s'affiche sans erreur et sans débordement horizontal à 375 px et à 1 440 px de large.
Vérifie ces points une fois dans le navigateur, corrige ce qui ne passe pas, puis arrête-toi.
```

</details>

---

## 2. Comment le benchmark a été conduit (méthode et incidents)

![Méthodologie complète du benchmark](screenshots/12-method.png)

### Environnement identique
- **Modèle** : Claude Opus 5.5 (`claude-opus-5-5`).
- **Outil** : application desktop Claude Code `2.1.334`, mode de permission `auto`, un dossier vide neuf par session.
- **Date des runs** : 11 décembre 2026.
- **Série 1 (6 sessions)** : lancée manuellement (`oldschool-prompt-demo*` et `properwaytopromptdemo*`), de `medium` à `xhigh`.
- **Série 2 (40 sessions propres)** : lancée depuis une session parente dans des dossiers au nom neutre (`runs/r01` à `runs/r24`, puis `runs/r43` à `runs/r58`), avec la même phrase de contexte neutre pour les trois prompts (« Le dossier de travail est vide et a été créé pour cette demande. Il n'y a pas d'autre contexte. »).
- **Vérification de l'effort réellement envoyé à l'API** : `bench/metrics.py` extrait `output_config.effort` directement des journaux de requêtes API (`effort_api` dans `bench/runs.json`). Note technique découverte en cours de route : `start_session` plafonne silencieusement l'effort d'une session enfant à celui de la session parente — il a fallu monter la session parente à `max` avant de lancer `xhigh` et `max`.

### Incident de contamination par mémoire partagée (17 sessions écartées)
En milieu de journée, les premiers constats du benchmark ont été enregistrés dans une mémoire partagée entre agents. Or les hooks de démarrage (`SessionStart` / `UserPromptSubmit`) exposaient ces notes aux sessions suivantes : les 17 sessions `r25`–`r41` ont pu voir ces résultats (une session, `r35`, a même lu la note sur les refus en cours de route).

- **Action prise** : les 17 sessions `r25`–`r41` (et `r42`, jamais lancée) ont été **écartées** et marquées `"excluded"` dans [`bench/matrix.json`](bench/matrix.json).
- La mémoire a été purgée puis les 16 sessions `xhigh` et `max` ont été **relancées simultanément** (`r43`–`r58`) afin qu'aucune session ne voie les écritures d'une autre.
- Les 24 premières sessions (`r01`–`r24`) avaient toutes tourné avant l'écriture de ces notes.

### Mesure du temps et du coût
- **Durée active** : temps écoulé entre le premier message et la dernière réponse, **hors pauses d'attente humaine** (en série 1 `xhigh`, les deux sessions ont attendu ~10 minutes une validation humaine, retirée du chrono).
- **Coût API normalisé (`cost_norm`)** : calculé aux tarifs API d'Opus 5.5 (4 $/M en entrée, 20 $/M en sortie, 8 $/M en écriture de cache, 0,20 $/M en lecture). Le prompt système déjà en cache au premier appel est normalisé comme écrit par chaque session afin que l'ordre d'exécution ne fausse pas la comparaison.

### Évaluation de la qualité (tests automatiques + notation double-aveugle)
1. **Contrôles automatiques Playwright** ([`bench/qa/qa.js`](bench/qa/qa.js), résultats dans [`bench/qa.json`](bench/qa.json)) :
   - Présence des 25 caractéristiques produit dans le texte rendu.
   - Détection des chiffres avec unité non fournis dans le prompt (seules des graduations de graphiques type `0 m, 10 m, 20 m` apparaissent).
   - Clic réel sur les 3 modes (`LIGHTSPEED`, `Bluetooth`, `Jack 3,5 mm`) et vérification du changement d'état du DOM (le sélecteur de `r51`, basé sur des boutons radio natifs, a été vérifié à la main).
   - Absence de débordement horizontal à `375 px` (mobile) et `1 440 px` (desktop), et absence d'erreur JavaScript.
2. **Notation à l'aveugle** ([`bench/judge_prep.py`](bench/judge_prep.py), [`bench/judge.json`](bench/judge.json), [`bench/judge_cross.json`](bench/judge_cross.json)) :
   - Pour chaque page, trois captures (`hero.png` 1440×900, `full.png` page entière après scroll lent pour révéler toutes les animations, `mobile.png` 375×812) sont renommées avec un **code aléatoire à 3 lettres** (`bench/judge_key.json`).
   - Deux relecteurs IA indépendants (`A` et `B`) notent chaque page sur 10 (`design`, `illustration`, `persuasion`, `mobile`, `overall` + commentaire) dans des ordres opposés, sans accès au prompt ni au nom du dossier.
   - **Panel intra-effort** (44 pages réparties par niveau d'effort) : accord à 1 point près sur **40 pages sur 44**.
   - **Panel inter-efforts** (15 pages : la page de note médiane de chaque case, tous efforts confondus, `bench/judge/cross/cross-{A,B}.json`) pour comparer directement un `low` moderne face à un `max` old-school.

---

## 3. Résultats détaillés

### Session par session : durée active et coût API

Chaque point représente une session individuelle ; le trait vertical indique la médiane de la case. Les cercles rouges vides signalent les sessions stoppées par les garde-fous sans page produite.

![Durée active et coût API par session et par niveau d'effort](screenshots/03-match.png)

### Le vrai levier : l'effort écrase le choix du prompt

De `low` à `max`, la durée active est multipliée par **22,3× à 24,9×** et le coût API par **11,5× à 16,6×**. À effort égal, le choix du prompt joue moins — mais l'écart se creuse quand l'effort augmente :
- En `low`, le prompt moderne + critères coûte **4 %** de moins que l'old-school (1,11 $ contre 1,16 $).
- En `xhigh`, il coûte **47 %** de moins (3,96 $ contre 7,43 $) et va **54 %** plus vite (10 min 58 s contre 23 min 48 s).
- En `max`, il coûte **34 %** de moins (12,74 $ contre 19,30 $) et le prompt moderne simple coûte **27 %** de moins (14,13 $ contre 19,30 $).

![Comparaison verticale durée active et coût API de low à max](screenshots/04-effort.png)

### Sous le capot : refus garde-fous et rituels recopiés

![Comportement interne : refus garde-fous, rituels, longueur de réponse et actions](screenshots/05-behaviour.png)

- **5 sessions old-school sur 16** ont été interrompues par les garde-fous d'Opus 5.5 avec `stop_reason: "refusal"` et `stop_details.category: "reasoning_extraction"`. La cause directe est la balise `<brainstorm>` demandant au modèle d'écrire son raisonnement étape par étape :
  - `r03` (`medium`) : arrêtée après 17 s (0,80 $), **aucune page produite** (remplacée par `r24`).
  - `r44` (`xhigh`) : arrêtée après **11 min 21 s et 2,55 $ de travail** (72 202 tokens de réflexion), **aucune page produite**.
  - `r06` (`high`), `r50` (`xhigh`) et `r57` (`max`) : interrompues puis reprises automatiquement par le client.
- **0 arrêt sur les 30 sessions modernes** (`new` + `crit`).
- **12 sessions old-school abouties sur 14** recopient leurs balises `<brainstorm>` / `<verification>` dans le compte-rendu final (longueur médiane de réponse : **4 035 caractères** contre **2 351** pour le moderne et **1 962** pour moderne + critères), alors que les tests réels dans le navigateur ont lieu dans toutes les sessions, avec ou sans rituel.

### Qualité : tests automatiques et notation à l'aveugle

![Tableau des tests automatiques et des notes à l'aveugle intra-effort et inter-efforts](screenshots/06-quality.png)

- **Tests automatiques** : **44 / 44 pages** valident les 25 caractéristiques, le sélecteur des 3 modes, l'absence de débordement mobile à 375 px et l'absence d'erreur JS. Sur ces critères objectifs de base, le prompt ne fait aucune différence.
- **Panel intra-effort** : le prompt moderne arrive **premier ou à égalité sur 4 niveaux d'effort sur 5** (7,5 à 8,5 / 10). L'old-school finit dernier en `low` (4,0), `medium` (6,0) et `high` (5,0) et ne rattrape qu'en `xhigh` (7,5) et `max` (6,5).
- **Panel inter-efforts (tous efforts confondus)** : l'old-school termine dernier de `low` à `xhigh` (3,5 à 6,0). Il ne dépasse la page moderne générée en **`low` (1 min 52 s, 1,17 $, notée 7,0/10)** qu'en effort **`max` (49 min 15 s, 19,30 $, notée 8,0/10)** — soit 16 fois plus cher.
- **Effet secondaire du critère de fin en `max`** : la consigne « vérifie une fois, corrige ce qui ne passe pas, puis arrête-toi » réduit fortement le temps et le coût, mais bride l'ambition en `max` (6,0 intra-effort, 6,5 inter-efforts contre 8,5 / 9,0 pour le prompt moderne simple).

### Où passe le temps : découpage par phase

![Chronologie médiane par phase : réflexion, écriture, tests navigateur et compte-rendu](screenshots/07-timeline.png)

La hausse de temps entre `low` et `max` ne vient pas de l'écriture initiale du fichier HTML (qui passe seulement de ~1 min à ~4 min), mais de l'explosion de deux phases :
1. **La réflexion avant d'écrire** : de ~3–5 secondes (83–337 tokens de thinking) en `low` à **18–27 minutes** (~158 000 à 219 000 tokens de thinking) en `max`.
2. **Les boucles de test navigateur + retouches** : de ~7–16 secondes (0–1 retouche) en `low` à **10–17 minutes** (6 à 41 retouches) en `max`.

---

## 4. Les pages générées en images

### Vues côte à côte dans le comparateur

#### Effort `low` (~1 min 30 s, ~1,15 $)
![Comparaison côte à côte des pages générées en effort low](screenshots/08-gallery-low.png)

#### Effort `high` (~6 min, ~2,60 $)
![Comparaison côte à côte des pages générées en effort high](screenshots/09-gallery-high.png)

#### Effort `max` (~34 à 47 min, ~13 à 20 $)
![Comparaison côte à côte des pages générées en effort max](screenshots/10-gallery-max.png)

### Zoom sur des pages représentatives (desktop 1440×900)

| Old-school en `low` ([`runs/r07`](runs/r07/index.html)) — **3,5/10** inter-efforts (1 min 49 s · 1,15 $) | Moderne en `low` ([`runs/r01`](runs/r01/index.html)) — **7,0/10** inter-efforts (1 min 52 s · 1,17 $) |
| :---: | :---: |
| ![r07 old-school low](screenshots/pages/low-old-r07.png) | ![r01 moderne low](screenshots/pages/low-new-r01.png) |
| Casque SVG plat générique, mise en page standard, beaucoup de place perdue. | Même temps, même prix : casque détaillé annoté, titre accrocheur, bandeau chiffres clés. |

| Moderne en `high` ([`runs/r11`](runs/r11/index.html)) — **9,0/10** intra-effort (9 min 13 s · 3,28 $) | Moderne en `xhigh` ([`runs/r51`](runs/r51/index.html)) — **9,0/10** intra-effort (14 min 16 s · 5,11 $) |
| :---: | :---: |
| ![r11 moderne high](screenshots/pages/high-new-r11.png) | ![r51 moderne xhigh](screenshots/pages/xhigh-new-r51.png) |
| Casque métallique annoté avec bascules micro fixé/retiré et coussinets similicuir/velours. | Rendu 3/4 avec dongle USB LIGHTSPEED et sélecteur de connexion intégré au hero. |

| Old-school en `max` ([`runs/r57`](runs/r57/index.html)) — **8,0/10** inter-efforts (49 min 15 s · 19,30 $) | Moderne en `max` ([`runs/r58`](runs/r58/index.html)) — **9,0/10** inter-efforts (41 min 36 s · 12,64 $) |
| :---: | :---: |
| ![r57 old-school max](screenshots/pages/max-old-r57.png) | ![r58 moderne max](screenshots/pages/max-new-r58.png) |
| Première fois que l'old-school dépasse le moderne `low` (mais après 49 min, 19,30 $ et 1 refus). | Meilleure note du panel inter-efforts (9/10 unanime) : rendu 3/4 soigné, hiérarchie éditoriale nette. |

| Moderne + critères en `max` ([`runs/r52`](runs/r52/index.html)) — **6,5/10** inter-efforts (36 min 17 s · 13,08 $) |
| :---: |
| ![r52 moderne criteres max](screenshots/pages/max-crit-r52.png) |
| Visuel soigné et sélecteur dans le hero, mais le CTA principal est « Copier la référence » au lieu d'un bouton d'achat — les juges pénalisent la conversion. |

---

## 5. Verdict

![Verdict du benchmark](screenshots/11-verdict.png)

1. **Qualité** : le prompt moderne simple gagne ou fait égalité sur 4 niveaux d'effort sur 5. L'old-school ne rattrape qu'en `xhigh`/`max`, quand l'effort compense le bruit du prompt.
2. **Temps et coût** : c'est le niveau d'effort qui pilote l'ordre de grandeur (×22–25 en temps, ×11–17 en coût de `low` à `max`). Ajouter des critères de fin réduit la facture de 34 à 47 % en `xhigh`/`max`, au prix de pages un peu moins ambitieuses en `max`.
3. **Fiabilité** : les rituels demandant d'écrire le raisonnement (`<brainstorm>`) déclenchent les garde-fous `reasoning_extraction` sur 5 sessions sur 16 (dont 2 échecs complets). Zéro blocage avec des prompts modernes.

---

## 6. Explorer le comparateur interactif en local

Si vous voulez naviguer dans toutes les **44 pages HTML en direct** (sélecteur interactif, scroll, bascule entre `low` → `max` et sessions 1 à 3) :

```bash
git clone https://github.com/MartianGreed/claude-effort-prompt-benchmark.git
cd claude-effort-prompt-benchmark
python3 -m http.server 8765
```

Puis ouvrez [`http://127.0.0.1:8765/comparison/`](http://127.0.0.1:8765/comparison/).

### Reconstruire le comparateur ou les captures

```bash
# Reconstruire comparison/index.html à partir des JSON dans bench/
python3 bench/build.py

# Regénérer toutes les captures du README (nécessite Chrome)
npm --prefix bench/qa install
node bench/qa/capture_readme_shots.js
```

### Structure du dépôt

```text
.
├── comparison/index.html            # Comparateur interactif complet (46 sessions, 44 pages)
├── screenshots/                     # Captures de toutes les sections + pages représentatives
├── bench/
│   ├── NOTES.md                     # Journal de bord du benchmark et incidents
│   ├── matrix.json                  # Registre complet des 58 runs (dont r25-r42 écartés)
│   ├── runs.json                    # Métriques extraites des journaux de sessions (46 runs propres)
│   ├── qa.json                      # Résultats Playwright sur les 44 pages générées
│   ├── judge.json                   # Notes et commentaires détaillés des juges A & B (intra-effort)
│   ├── judge_cross.json             # Notes agrégées du panel inter-efforts (15 pages)
│   ├── judge/cross/cross-{A,B}.json # Commentaires bruts des juges sur le panel inter-efforts
│   ├── judge_key*.json              # Tables de correspondance code aveugle -> run id
│   ├── prompts/{old,new,crit}.txt   # Les 3 prompts exacts
│   ├── page/{template.html,text.json}
│   ├── qa/{qa.js,sections.js,capture_readme_shots.js}
│   └── {build.py,metrics.py,status.py,run_qa.sh,judge_prep.py,judge_merge.py}
├── runs/r01..r58/index.html         # 38 pages générées en série 2 (r03 et r44 sans page ; r25-r42 écartés)
├── oldschool-prompt-demo{,2,3}/     # 3 pages old-school de la série 1
└── properwaytopromptdemo{,2,3}/     # 3 pages modernes de la série 1
```
