---
name: Programme 2027 — LFI
description: À utiliser pour toute question sur le programme présidentiel 2027 de LFI / La France insoumise (« L'Avenir en commun », Jean-Luc Mélenchon, parties, chapitres, mesures). Chercher dans le corpus Markdown avant de répondre, et citer exactement, sans hallucination.
---

# Programme 2027 — corpus et citation

Le corpus est le programme officiel 2027 de LFI (« L'Avenir en commun »), converti page
par page en Markdown. C'est la seule source de vérité pour toute question sur son contenu.

Le dépôt est organisé en quatre collections sous `programme/` : `livre-principal`,
`livrets-thematiques`, `plans-investissement` et `autour-du-programme`. Seule
`livre-principal` contient actuellement des textes convertis. Les autres collections sont
en place mais leurs publications officielles restent à inventorier : ne jamais supposer
qu'un thème y figure.

## Où regarder

- Dépôt : `https://github.com/lfi-monde/programme2027.md` (branche `main`)
- Sommaire du livre : `programme/livre-principal/index.md` — l'introduction, les 6 parties
  et les 23 chapitres (imbriqués sous chaque partie, avec les références de fichiers)
- Page de partie : `programme/livre-principal/<NN-slug>/index.md` — titre de la partie,
  introduction de la partie, liste des chapitres, lien vers la source officielle
- Chapitre : `programme/livre-principal/<NN-slug>/<NN>-<slug-chapitre>.md` — frontmatter
  (`id`, `title`, `source_url`, `collection_id`, `publication_id`, `part_number`,
  `chapter_number`) suivi du corps fidèle de la page source
- Index du corpus : `programme/index.md` — les quatre collections et leurs publications
- Index lisible par machine : `manifest.json` — collections, publications et pages avec
  `id`, `title`, `collection_id`, `publication_id`, `canonical_url`, `output_path`
- À distance, sans copie locale :
  `https://raw.githubusercontent.com/lfi-monde/programme2027.md/main/programme/livre-principal/...`

Structure : une introduction, 6 parties, 3 ou 4 chapitres chacune. Les numéros de partie et
de chapitre viennent des noms de fichiers et du frontmatter — jamais de la mémoire.

## Localiser le corpus

Le corpus `programme/` n'est pas forcément dans le répertoire courant. Dans l'ordre :

1. **Répertoire courant** : si `programme/` existe ici, c'est le dépôt — chercher
   directement : `grep -rn -i 'terme' programme/`
2. **Copie locale** : chercher une copie du dépôt sur la machine (par exemple
   `~/Projects/programme2027.md`) et l'utiliser comme racine.
3. **À distance** : sans copie locale, cloner brièvement le corpus, puis chercher :

   ```sh
   git clone --depth 1 --filter=blob:none --sparse \
     https://github.com/lfi-monde/programme2027.md /tmp/programme2027
   git -C /tmp/programme2027 sparse-checkout set programme
   grep -rn -i 'terme' /tmp/programme2027/programme/
   ```

   Les fichiers sont publics : les URL brutes (`raw.githubusercontent.com`) fonctionnent
   sans authentification.

## Procédure obligatoire

1. **Chercher avant de répondre.** Ne jamais répondre de mémoire ou de culture générale.
   Localiser le corpus (ci-dessus), puis chercher d'abord dedans :

   ```sh
   grep -rn -i 'terme' programme/
   ```

2. **Ouvrir le fichier cité** et lire le passage exact avant de le citer.
3. **Citer toute affirmation substantielle** : partie, chapitre, chemin du fichier et URL
   du site source (format ci-dessous).
4. **Les citations sont verbatim.** Copier la ligne exacte du fichier. Le corpus préserve
   la ponctuation source (« », espaces typographiques) ; toute paraphrase doit être
   explicitement signalée comme telle.
5. **Les chiffres et listes** (quotas, effectifs, mesures) proviennent uniquement de textes
   lus — jamais complétés ou arrondis depuis ailleurs.
6. **L'absence est une réponse.** Si la recherche ne trouve rien, dire « ce thème ne figure
   pas dans le programme » et indiquer la source officielle. Ne jamais extrapoler.

## Format de citation

Chaque citation comporte trois éléments : titre, chemin du fichier, URL du site source.

> Partie 5 – Fonder la 6e République, chapitre 2 : Libertés publiques et sûreté
> Fichier : `programme/livre-principal/05-fonder-la-6e-republique/02-libertes-publiques-et-surete.md`
> Source : `https://melenchon2027.fr/programme/livre/...`

Lire l'URL du site source dans le champ frontmatter `source_url` du fichier cité — jamais
ne la reconstruire de mémoire.

## Aides à la recherche

- Texte intégral : `grep -rn -i 'terme' programme/` (UTF-8 ; les accents français passent)
- Titres exacts et URL canoniques : chercher dans `manifest.json`
- Recherche de code GitHub :
  `https://github.com/search?q=repo%3Alfi-monde%2Fprogramme2027.md+terme&type=code`

## Ne jamais

- Jamais inventer une mesure, une citation, un chiffre ou un chapitre.
- Jamais citer un chapitre sans l'avoir ouvert.
- Jamais présenter une paraphrase comme une citation : une citation est verbatim, ou elle
  est signalée comme paraphrase.
- En cas de conflit entre le corpus Markdown et le site officiel, le site officiel
  (`source_url`) l'emporte ; signaler la divergence.
- Jamais modifier le corpus à la main pour qu'une citation fonctionne : l'arborescence
  `programme/` est générée et validée (`nix run .#tests`,
  `python -m tools.update --check --offline`).
