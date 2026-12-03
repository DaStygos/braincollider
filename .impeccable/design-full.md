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
  primary: "#164762"
  primary-hover: "#10384e"
  primary-contrast: "#ffffff"
  navigation-ink: "#142f42"
  active-accent: "#bb4438"
  signal: "#e2bd4b"
  dark-signal: "#e6c45b"
  active-icon: "#fff2d6"
  teal: "#237b79"
  retry-border: "#bb5548"
  star-rating: "#a36a10"
  dark-star-rating: "#f0d48b"
  mobile-scrim: "rgba(10, 25, 34, 0.42)"
  dark-paper: "#101f2a"
  dark-surface: "#182b38"
  dark-ink: "#f0eee6"
  dark-primary: "#a9d0d0"
  dark-accent: "#f17b63"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontWeight: 700
  body:
    fontFamily: "ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif"
    fontWeight: 400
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
  micro: "0.2rem"
  chip: "0.22rem"
  compact: "0.25rem"
  admin-field: "0.28rem"
  bootstrap-card: "0.45rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "#ffffff"
    rounded: "{rounded.button}"
  card:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.card}"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
---

## Overview

BrainCollider est un index de problèmes de physique et un espace de préparation aux Olympiades. Le langage visuel donne la priorité à la recherche, à la comparaison des exercices et à la lecture des corrections. Élèves de lycée et de classes préparatoires, physiciens correcteurs et communauté partagent une même interface de travail. Cette direction s’étend aux pages publiques, aux espaces connectés, au staff et à Django Admin.

## Colors

Le thème clair évoque le papier chaud et l’encre bleu profond. Le rouge signale la sélection, l’or les repères et le turquoise les liens scientifiques. Le thème sombre reprend ces rôles avec des surfaces bleu ardoise et des accents éclaircis. Les statuts utilisent des fonds et textes dédiés; leur sens reste aussi explicite dans le libellé et l’icône.

Les variables normatives et les deux palettes sont définies dans `static/css/_theme.scss`. Utiliser les rôles `--bc-*` dans les nouvelles règles et conserver la lisibilité dans les deux thèmes.

## Typography

Barlow Condensed donne aux titres une silhouette d’index imprimé; elle est auto-hébergée dans `static/fonts/`. Le texte courant et les contrôles utilisent la pile sans sérif du système. Réserver les caractères à chasse fixe aux formules, mesures et extraits de code.

## Layout

Sur ordinateur, un en-tête horizontal aligne la marque, la recherche et les commandes de compte; une seconde ligne regroupe les destinations sous les parcours principaux, avec « Problèmes » toujours visible. La zone de travail, la navigation et le pied de page partagent une largeur maximale de 84 rem. Les pages de lecture peuvent garder une mesure plus courte. La bibliothèque met les filtres à portée des résultats et rend les thèmes, difficultés et états rapidement comparables.

Sous 1100 px, la navigation se replie sous l’en-tête et la zone de travail reprend toute la largeur. Garder la recherche visible et placer les filtres avant les résultats. Sur les écrans étroits, réduire les colonnes plutôt que l’espace des contrôles.

## Elevation & Depth

Les panneaux sont principalement distingués par des surfaces tonales et des bordures fines. Les ombres `--bc-shadow`, `--bc-shadow-sm` et `--bc-shadow-hover` sont réservées à la séparation des cartes et panneaux flottants. Éviter les couches décoratives profondes.

## Shapes

Les cartes utilisent `--bc-radius-card`; les commandes et boutons utilisent `--bc-radius-control` et `--bc-radius-button`. Les angles restent légèrement adoucis, avec des contours lisibles. Les champs gardent une bordure visible, un état de focus accentué et des erreurs textuelles distinctes.

## Components

- **Navigation :** liens compacts avec icône, libellé et état actif contrasté. Le menu mobile reste opérable au clavier.
- **Recherche :** champ global visible dans la barre supérieure; les suggestions conservent leurs rôles accessibles.
- **Filtres :** commandes conventionnelles, groupées avant la liste, avec application automatique lorsqu’elle existe déjà.
- **Entrée de problème :** titre, thème, difficulté et état alignés pour le balayage visuel; l’action secondaire reste distincte.
- **Formulaires :** fond de surface, bordure de contrôle et anneau de focus. Garder les erreurs et aides près du champ associé.
- **Administration :** mêmes couleurs et marque; tables et contrôles Django gardent leur densité de travail.

Les composants partagés sont stylés dans `static/css/_components.scss`; le shell est dans `_layout.scss`, les pages dans `_pages.scss`, l’authentification dans `_auth-surface.scss` et l’administration dans `admin.scss`.

## Do's and Don'ts

### Do:
- Do garder la recherche de problèmes comme action la plus visible des pages d’entrée.
- Do reprendre les tokens `--bc-*` et vérifier les thèmes clair et sombre.
- Do préserver les textes, les liens, les formulaires, les permissions, les états KaTeX et les commandes Django existants.
- Do conserver le lien d’évitement, les libellés, les états `:focus-visible` et la réduction des animations.

### Don't:
- Don't ajouter de texture ou de motif de grille décoratif derrière le contenu scientifique.
- Don't coder un statut uniquement par la couleur.
- Don't remplacer les contrôles web natifs par des commandes non conventionnelles.
- Don't modifier les textes produit sans demande explicite.
