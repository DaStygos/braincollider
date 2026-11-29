# Charte Graphique & Règles UI — Braincollider

## 1. Tokens CSS & Thèmes (`static/css/_theme.scss` et `main.scss`)
Braincollider supporte deux thèmes via `data-theme="light"` et `data-theme="dark"` sur `<html>` :
- **Surfaces & Texte** :
  - Fond de page : `var(--bc-page)` (`#f6f4fb` light / `#171721` dark)
  - Surface carte/panneau : `var(--bc-surface)` (`#ffffff` light / `#20202c` dark)
  - Surface surélevée (inputs, éléments actifs) : `var(--bc-surface-raised)`
  - Surface teintée (headers de carte/tableau, hover) : `var(--bc-surface-tint)`
  - Texte principal : `var(--bc-text)`
  - Texte secondaire / muted : `var(--bc-muted)`
  - Bordures : `var(--bc-border)`
- **Couleurs d'action & Statuts** :
  - Primaire : `var(--bc-primary)` (`#6854a6` light / `#b7a4f4` dark) et `var(--bc-primary-hover)` / `var(--bc-primary-contrast)`
  - Accent : `var(--bc-accent)` (`#287d78` light / `#72d2c5` dark)
  - Statuts problèmes (`.status-chip`) : `--bc-status-solved*`, `--bc-status-pending*`, `--bc-status-retry*`, `--bc-status-neutral*`
- **Interdiction** : Aucune couleur hexadécimale en dur dans les templates HTML ou nouveaux partials SCSS ; utiliser exclusivement les variables `--bc-*`.

## 2. Géométrie, Typographie & Composants
- **Police** : `Inter, ui-sans-serif, system-ui, sans-serif`.
- **Rayons & Ombres** : Les cartes et panneaux utilisent un rayon de `0.9rem` avec l’ombre de thème `var(--bc-shadow)`. Les boutons et champs utilisent des rayons de `0.65rem` et `0.6rem` respectivement. Les composants qui ont besoin d’angles plus serrés peuvent définir leur rayon localement.
- **Partials réutilisables (`templates/includes/`)** :
  - `_page_header.html` pour les en-têtes de page
  - `_card_header.html` pour les en-têtes de cartes
  - `_user_link.html` pour l'affichage cohérent des liens profils utilisateurs

## 3. Règles Templates Django, KaTeX & CSP
- **Héritage** : Toutes les pages étendent `base_generic.html` (sauf pages d'erreur `templates/errors/` et admin `templates/admin/`).
- **Assets** : Utiliser `{% load custom_tags %}` et `{% static_versioned '...' %}` pour les fichiers statiques.
- **Sécurité CSP** : Tout `<script>` inline dans un template DOIT porter `nonce="{{ request.csp_nonce }}"`.
- **Formules mathématiques (KaTeX)** : Les blocs contenant du LaTeX utilisateur doivent utiliser la classe `.math-render-pending` (ou `data-live-math-preview` pour les textareas avec prévisualisation).
- **Styles SCSS** : Ne jamais éditer `static/css/main.css`, `auth.css` ou `admin.css` directement ; éditer les `.scss` dans `static/css/` puis compiler avec `npm run build:all-css`.
