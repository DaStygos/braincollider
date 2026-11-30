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

# Design

<!-- impeccable:design-map -->
Name: BrainCollider
Colors: primary: primary #164762; secondary: signal #e2bd4b; tertiary: active-accent #bb4438; neutral: paper #f0eee7; secondary: dark-signal #e6c45b; secondary: active-icon #fff2d6 (+5 more in the sidecar)
Fonts: Barlow Condensed (display); ui-sans-serif (body, label); ui-monospace (monospace)
Radius: card 0.4rem, control 0.32rem, button 0.32rem, micro 0.2rem, chip 0.22rem, compact 0.25rem, admin-field 0.28rem, bootstrap-card 0.45rem
Don't:
- Don't ajouter de texture ou de motif de grille décoratif derrière le contenu scientifique.
- Don't coder un statut uniquement par la couleur.
- Don't remplacer les contrôles web natifs par des commandes non conventionnelles.
- Don't modifier les textes produit sans demande explicite.
Do:
- Do garder la recherche de problèmes comme action la plus visible des pages d’entrée.
- Do reprendre les tokens `--bc-*` et vérifier les thèmes clair et sombre.
- Do préserver les textes, les liens, les formulaires, les permissions, les états KaTeX et les commandes Django existants.
- Do conserver le lien d’évitement, les libellés, les états `:focus-visible` et la réduction des animations.
Map: static/css/_theme.scss
Map: static/fonts/
Map: static/css/_components.scss
Full: .impeccable/design-full.md (read a section when you need its detail)
