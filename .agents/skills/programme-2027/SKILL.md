---
name: Programme 2027 — LFI
description: À utiliser pour toute question sur le programme présidentiel 2027 de LFI / La France insoumise (« L'Avenir en commun », plans thématiques, plans d'investissement, Jean-Luc Mélenchon, parties, chapitres, mesures, chiffres). Chercher dans le corpus Markdown avant de répondre, et citer exactement, sans hallucination.
---

# Programme 2027 — corpus et citation

Le corpus rassemble le programme officiel 2027 de LFI (« L'Avenir en commun ») et les
publications officielles qui lui sont associées, converties en Markdown. C'est la seule
source de vérité pour toute question sur leur contenu.

Le dépôt est organisé en trois collections actives sous `programme/` :

- `livre-principal` — le livre-programme : une introduction, 6 parties et 23 chapitres.
  C'est la source centrale pour les engagements et la structure du programme.
- `livrets-thematiques` — 13 plans thématiques officiels, découpés en 40 sections. Ils
  développent la politique d'un thème avec plus de détail que le livre.
- `plans-investissement` — 4 plans sectoriels officiels (BTP et logement, automobile,
  textile, restauration de la nature), découpés en 16 sections. Ils portent les objectifs
  de production, les investissements et leur financement.

Une quatrième collection, `autour-du-programme`, est réservée à d'autres documents
officiels, mais aucune publication n'y est admise : elle n'est pas générée. Ne jamais
supposer qu'un document s'y trouve.

**Un plan thématique ou d'investissement ne modifie pas le livre-programme.** Si deux
sources diffèrent, préserver chacune et signaler la divergence, sans réconcilier ni
réécrire.

## Où regarder

- Dépôt : `https://github.com/lfi-monde/programme2027.md` (branche `main`)
- Accueil du corpus : `programme/index.md` — les trois collections actives
- Sommaire complet : `programme/SITEMAP.md` — toutes les publications et tous les
  fichiers de contenu
- Index lisible par machine : `manifest.json` — collections, publications et pages avec
  `id`, `title`, `collection_id`, `publication_id`, `canonical_url`, `output_path`

### Livre principal

- `programme/livre-principal/index.md` — page du livre : métadonnées de source,
  introduction, 6 parties et 23 chapitres, avec leurs chemins
- `programme/livre-principal/<NN-slug>/index.md` — page de partie : titre, introduction,
  liste des chapitres, lien vers la source officielle
- `programme/livre-principal/<NN-slug>/<NN>-<slug-chapitre>.md` — chapitre : frontmatter
  (`id`, `title`, `source_url`, `collection_id`, `publication_id`, `part_number`,
  `chapter_number`) puis corps fidèle de la page source

### Plans thématiques

- `programme/livrets-thematiques/index.md` — liste des 13 publications
- `programme/livrets-thematiques/<publication-slug>/index.md` — page de la publication :
  titre, collection, URL source, métadonnées et liste ordonnée des sections
- `programme/livrets-thematiques/<publication-slug>/<NN>-<slug-section>.md` — une section
  issue d'un titre H2 de la source ; frontmatter avec `document`, `section_number` et
  `source_url`

### Plans d'investissement

- `programme/plans-investissement/index.md` — liste des 4 publications
- `programme/plans-investissement/<publication-slug>/index.md` — page de la publication
- `programme/plans-investissement/<publication-slug>/<NN>-<slug-section>.md` — une section

### À distance

Sans copie locale, cloner brièvement le corpus :

```sh
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/lfi-monde/programme2027.md /tmp/programme2027
git -C /tmp/programme2027 sparse-checkout set programme
grep -rn -i 'terme' /tmp/programme2027/programme/
```

Les fichiers sont publics : les URL brutes (`raw.githubusercontent.com`) fonctionnent
sans authentification, par exemple
`https://raw.githubusercontent.com/lfi-monde/programme2027.md/main/programme/...`.

## Localiser le corpus

Le corpus `programme/` n'est pas forcément dans le répertoire courant. Dans l'ordre :

1. **Répertoire courant** : si `programme/` existe ici, c'est le dépôt — chercher
   directement.
2. **Copie locale** : chercher une copie du dépôt sur la machine (par exemple
   `~/Projects/programme2027.md`) et l'utiliser comme racine.
3. **À distance** : sans copie locale, utiliser le clone sparse ci-dessus.

## Procédure obligatoire

1. **Chercher avant de répondre.** Ne jamais répondre de mémoire ou de culture générale.
   Chercher d'abord dans le corpus :

   ```sh
   grep -rn -i 'terme' programme/
   ```

   Cibler ensuite la collection pertinente :

   ```sh
   grep -rn -i 'terme' programme/livre-principal/
   grep -rn -i 'terme' programme/livrets-thematiques/
   grep -rn -i 'terme' programme/plans-investissement/
   ```

2. **Choisir la bonne source.** Pour un engagement général du programme, citer d'abord le
   livre. Pour un détail thématique, citer le plan thématique correspondant. Pour un
   objectif de production, un montant ou un financement sectoriel, citer le plan
   d'investissement correspondant.
3. **Ouvrir le fichier cité** et lire le passage exact avant de le citer. Ne jamais citer
   un titre de section ou un résultat de recherche sans avoir ouvert le fichier.
4. **Citer toute affirmation substantielle** : publication, section ou chapitre, chemin du
   fichier et URL du site source (format ci-dessous).
5. **Les citations sont verbatim.** Copier la ligne exacte du fichier. Le corpus préserve
   la ponctuation source (« », espaces typographiques) ; toute paraphrase doit être
   explicitement signalée comme telle.
6. **Les chiffres et listes** (quotas, effectifs, montants, mesures) proviennent uniquement
   des textes lus — jamais complétés ou arrondis depuis ailleurs. Pour un plan
   d'investissement, conserver l'unité et l'année indiquées dans la section.
7. **Signaler les divergences.** Si le livre et un plan ne disent pas la même chose,
   présenter les deux citations et indiquer leurs sources. Ne pas choisir silencieusement.
8. **L'absence est une réponse.** Si la recherche ne trouve rien, dire « ce thème ne figure
   pas dans le corpus » et indiquer la source officielle consultée. Ne jamais extrapoler.

Les pages converties portent `conversion.reviewed: false`. Pour un usage sensible, vérifier
le passage sur le site officiel (`source_url`) et signaler toute différence.

## Format de citation

Chaque citation comporte quatre éléments : la publication, la section ou le chapitre, le
chemin du fichier et l'URL du site source.

### Livre principal

> L'Avenir en commun — Partie 5 – Fonder la 6e République, chapitre 2 : Libertés
> publiques et sûreté
> Fichier : `programme/livre-principal/05-fonder-la-6e-republique/02-libertes-publiques-et-surete.md`
> Source : `https://melenchon2027.fr/programme/livre/fonder-la-6e-republique/chapitre2`

### Plan thématique

> Plans thématiques — Comment nous allons reconstruire notre système de santé, section 3 :
> Comment nous allons reconstruire notre système de santé
> Fichier : `programme/livrets-thematiques/sante/03-comment-nous-allons-reconstruire-notre-systeme-de-sante.md`
> Source : `https://melenchon2027.fr/programme/plans-thematiques/sante/`

### Plan d'investissement

> Plans d'investissement — BTP et logement, section 3 : Les investissements
> supplémentaires
> Fichier : `programme/plans-investissement/btp-logement/03-les-investissements-supplementaires.md`
> Source : `https://melenchon2027.fr/programme/plans-investissement/btp-logement/`

Lire l'URL du site source dans le champ frontmatter `source_url` du fichier cité — jamais
ne la reconstruire de mémoire. Plusieurs sections d'une même publication partagent une
seule URL : c'est le chemin du fichier et le titre de la section qui distinguent la
citation.

## Aides à la recherche

- Texte intégral : `grep -rn -i 'terme' programme/` (UTF-8 ; les accents français passent)
- Titres exacts, identifiants et URL canoniques : chercher dans `manifest.json`
- Structure d'une publication : ouvrir son `index.md`, qui liste les sections dans l'ordre
- Recherche de code GitHub :
  `https://github.com/search?q=repo%3Alfi-monde%2Fprogramme2027.md+terme&type=code`

## Ne jamais

- Jamais inventer une mesure, une citation, un chiffre, une section ou un chapitre.
- Jamais citer un fichier sans l'avoir ouvert.
- Jamais présenter une paraphrase comme une citation : une citation est verbatim, ou elle
  est signalée comme paraphrase.
- Jamais présenter un plan thématique ou d'investissement comme un amendement au
  livre-programme.
- Jamais affirmer qu'un document figure dans `autour-du-programme` : cette collection est
  réservée et vide.
- En cas de conflit entre le corpus Markdown et le site officiel, le site officiel
  (`source_url`) l'emporte ; signaler la divergence.
- Jamais modifier le corpus à la main pour qu'une citation fonctionne : l'arborescence
  `programme/` est générée et validée (`nix run .#tests`,
  `python -m tools.update --check --offline`).
