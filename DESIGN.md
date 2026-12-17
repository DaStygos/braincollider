---
name: BrainCollider
description: Indexe des problèmes de physique pour préparer les Olympiades et progresser ensemble.
colors:
  paper: "#f0eee7"
  surface: "#fffefa"
  surface-raised: "#f7f4e9"
  surface-tint: "#e8ecec"
  ink: "#172f40"
  muted-ink: "#526371"
  border: "#c8d0d0"
  control-border: "#aab8bc"
  primary: "#164762"
  primary-hover: "#10384e"
  primary-contrast: "#ffffff"
  navigation-ink: "#142f42"
  active-accent: "#bb4438"
  signal: "#e2bd4b"
  dark-signal: "#e6c45b"
  teal: "#237b79"
  dark-paper: "#101f2a"
  dark-surface: "#182b38"
  dark-ink: "#f0eee6"
  dark-primary: "#a9d0d0"
  dark-accent: "#f17b63"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.02em"
  body:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
  monospace:
    fontFamily: "ui-monospace, SFMono-Regular, Consolas, monospace"
    fontWeight: 400
  label:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontWeight: 700
rounded:
  card: "0.4rem"
  control: "0.32rem"
  button: "0.32rem"
  badge: "0.22rem"
  pill: "999px"
spacing:
  page-gutter-min: "1.25rem"
  page-gutter-max: "2rem"
  content-max: "84rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-contrast}"
    rounded: "{rounded.button}"
    padding: "0.62rem 1rem"
    height: "2.55rem"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    height: "2.7rem"
---

## Overview

**Creative North Star: "L’index scientifique ouvert"**

BrainCollider organise les problèmes de physique comme un index clair pour les Olympiades et pour d’autres parcours d’apprentissage. Son interface reste calme, scientifique et sobre : elle met en avant la recherche, la comparaison des exercices et la lecture attentive des corrections sans ajouter de décoration qui concurrence le contenu.

Les mêmes repères visuels traversent les pages publiques, l’entraînement, la communauté, les espaces staff et Django Admin. Les surfaces sont majoritairement plates; la couleur, les bordures et la typographie structurent l’information. Les commandes restent précises et familières.

**Key Characteristics:**
- Index lisible et scientifique
- Palette papier, encre bleue et accents mesurés
- Surfaces plates et composants précis
- Thèmes clair et sombre cohérents

## Colors

La palette actuelle associe un papier ivoire et une encre bleu profond à des accents rouge, or et turquoise, avec des rôles adaptés au thème sombre.

### Primary
- **Bleu d’encre profond** (`#164762`): actions principales, liens et repères actifs en thème clair.
- **Bleu nuit éclairci** (`#a9d0d0`): couleur primaire du thème sombre.

### Secondary
- **Or de repérage** (`#e2bd4b`, sombre `#e6c45b`): sélection, focus et repères qui doivent rester distincts sans dominer la page.
- **Turquoise scientifique** (`#237b79`): liens et états informatifs, éclairci en thème sombre.

### Tertiary
- **Rouge de signal** (`#bb4438`, sombre `#f17b63`): accent d’état actif et erreurs; ne porte jamais seul le sens d’un état.

### Neutral
- **Papier chaud** (`#f0eee7`): fond général clair.
- **Surface claire** (`#fffefa`) et **surface ivoire** (`#f7f4e9`): contenu et surfaces secondaires.
- **Encre bleutée** (`#172f40`): texte principal; **encre secondaire** (`#526371`): texte de soutien.
- **Ligne d’index** (`#c8d0d0`): bordures et séparateurs.
- **Ardoise nocturne** (`#101f2a`) et **surface nocturne** (`#182b38`): fonds du thème sombre; le texte y devient ivoire (`#f0eee6`).

**The Explicit Status Rule.** Un statut reste compréhensible par son libellé et sa forme, même sans perception de sa couleur.

## Typography

**Display Font:** Barlow Condensed (avec Arial Narrow puis sans sérif comme solutions de repli)
**Body Font:** ui-sans-serif (avec les polices système)
**Label/Mono Font:** sans sérif système pour les libellés; ui-monospace pour les formules, mesures et extraits de code.

**Character:** Les titres condensés donnent aux pages une structure d’index. Le texte système privilégie la lecture prolongée et les formulaires familiers.

### Hierarchy
- **Display** (700, `clamp(2.4rem, 5vw, 4.25rem)`, ligne 1.08): titres de page et grands titres de section.
- **Headline** (700, `clamp(1.7rem, 3vw, 2.45rem)`, ligne 1.08): titres de section.
- **Title** (700, `clamp(1.35rem, 2vw, 1.7rem)`, ligne 1.08): titres de composants et d’entrées.
- **Body** (400, `1rem`, ligne 1.6): interface et contenu; les paragraphes sont limités à environ 72ch.
- **Label** (700, généralement `0.84rem` pour les champs): noms de commandes et métadonnées.

Les rôles CSS correspondants sont `--bc-type-label`, `--bc-type-body`, `--bc-type-title`, `--bc-type-heading`, `--bc-type-display-compact` et `--bc-type-display`. Les libellés compacts et les métadonnées partagent la taille label; les titres et en-têtes suivent les niveaux fluides ci-dessus. Les nombres de statistiques utilisent `--bc-type-metric`. Les compteurs compacts peuvent utiliser le rayon pill; les badges éditoriaux gardent le rayon badge.

**The Measurement Mono Rule.** Réserver la chasse fixe aux formules, mesures et extraits de code.

## Layout

Le shell utilise une largeur maximale de `84rem` et des gouttières fluides de `clamp(1.25rem, 3vw, 2rem)`. L’en-tête place la marque, la recherche globale et les commandes de compte au-dessus d’une navigation secondaire. La zone principale conserve une mesure de lecture confortable; les paragraphes sont limités à `72ch`.

La bibliothèque place les filtres à côté des résultats sur grand écran, puis les réorganise avant les résultats lorsque l’espace se réduit. La navigation se replie sous `1100px`, et les règles plus étroites adaptent l’en-tête et les colonnes jusqu’à une largeur minimale de `320px`. Le contenu et les contrôles restent accessibles sans dépendre d’un effet visuel.

## Elevation & Depth

Les cartes, formulaires et panneaux de contenu sont plats au repos : leurs limites viennent des surfaces tonales et des bordures fines, sans ombre portée. Des ombres discrètes sont réservées aux menus flottants et aux éléments qui se détachent réellement du flux. Le thème sombre conserve la même logique avec des surfaces ardoise.

### Shadow Vocabulary
- **Menu flottant** (`0 8px 24px rgba(23, 47, 64, 0.08)` en clair): séparation du menu de compte et des menus de navigation.
- **Variantes compactes et survol**: les tokens `--bc-shadow-sm` et `--bc-shadow-hover` existent, mais les cartes de contenu restent sans ombre.

**The Flat Content Rule.** Ne pas ajouter d’ombre aux cartes de contenu pour remplacer une hiérarchie déjà portée par la bordure et le ton de surface.

## Shapes

Les formes sont compactes et légèrement adoucies : cartes autour de `0.4rem`, champs et boutons autour de `0.32rem`, badges autour de `0.22rem`. Les contrôles gardent des bordures visibles. Les composants de contenu évitent les grands rayons décoratifs; les menus flottants peuvent suivre le rayon de carte.

## Components

Les composants sont sobres et précis, avec une interaction indiquée par un changement mesuré de couleur, de bordure ou de fond.

### Buttons
- **Shape:** coins de `0.32rem`.
- **Primary:** fond bleu primaire, texte contrasté, hauteur minimale de `2.55rem` et padding de `0.62rem 1rem`.
- **Hover / Focus:** le survol assombrit la couleur primaire; le focus clavier utilise un contour visible de `3px` avec décalage.
- **Secondary:** contour neutre et fond teinté au survol; les actions destructives gardent leur accent distinct.

### Cards / Containers
- **Corner Style:** environ `0.4rem` pour les cartes Bootstrap; les entrées de bibliothèque utilisent une bordure nette.
- **Background:** surface claire ou surface teintée, avec équivalents en thème sombre.
- **Shadow Strategy:** pas d’ombre sur les cartes de contenu; bordure et surface distinguent les niveaux.
- **Border:** une bordure fine et visible, accentuée au survol ou au focus.
- **Internal Padding:** ajusté au rôle, généralement autour de `1rem` pour les panneaux compacts.

### Inputs / Fields
- **Style:** fond de surface, bordure de contrôle, hauteur minimale de `2.7rem`, rayon `0.32rem`.
- **Focus:** bordure primaire et anneau visible; le focus clavier reste identifiable.
- **Error / Disabled:** erreurs textuelles proches du champ; champs désactivés avec fond teinté et bordure en tirets.

### Navigation
L’en-tête conserve la recherche et les commandes de compte près de la marque. Les liens restent compacts; l’état actif est souligné par un trait rouge et du texte renforcé. La navigation se replie sur petit écran et reste utilisable au clavier.

### Problem Index Entry
Une entrée expose le titre, la catégorie, la difficulté, le résumé et l’état. Le pied de l’entrée sépare les métadonnées par une règle; le survol change le fond ou la bordure plutôt que d’ajouter une ombre.

## Do's and Don'ts

### Do:
- **Do** utiliser les tokens `--bc-*` et vérifier les thèmes clair et sombre.
- **Do** garder les statuts lisibles par leur texte et leur forme, en plus de la couleur.
- **Do** préserver les labels, le lien d’évitement, les états `:focus-visible` et la réduction des animations.
- **Do** réserver les polices à chasse fixe aux formules, mesures et extraits de code.
- **Do** conserver les contrôles web natifs et les motifs de navigation déjà établis.

### Don't:
- **Don't** ajouter de texture ou de motif de grille décoratif derrière le contenu scientifique.
- **Don't** coder un statut uniquement par la couleur.
- **Don't** ajouter des ombres aux cartes de contenu plates.
- **Don't** modifier les textes produit, les formulaires, les permissions ou les comportements de page dans le cadre d’un changement visuel.
