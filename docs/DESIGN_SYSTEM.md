# Système graphique Braincollider

## Direction

Braincollider reprend la clarté d’un index de recueil des Olympiades : repères visibles, thèmes hiérarchisés, difficultés et états faciles à comparer. Cette référence s’applique aux pages publiques, aux parcours connectés, à l’espace staff et à Django Admin. Elle ne modifie ni les textes existants, ni les comportements des formulaires, ni les permissions.

## Couleurs et thèmes

Les variables sont définies dans `static/css/_theme.scss` et adaptées par `data-theme="light"` ou `data-theme="dark"` sur `<html>`.

- Fond : `--bc-page`; surface : `--bc-surface`; surface secondaire : `--bc-surface-raised`; sélection : `--bc-surface-tint`.
- Texte : `--bc-text`; texte secondaire : `--bc-muted`; séparateurs : `--bc-border`.
- Encre de navigation : `--bc-navy`; action : `--bc-primary`; repère actif : `--bc-accent`; marqueur de thème : `--bc-signal`; lien scientifique : `--bc-teal`.
- États : `--bc-status-solved*`, `--bc-status-pending*`, `--bc-status-retry*` et `--bc-status-neutral*`. Chaque état conserve son libellé et son icône ; la couleur ne porte jamais l’information seule.
- Les valeurs Bootstrap sont reliées aux mêmes tokens pour que cartes, formulaires, tableaux, onglets et alertes respectent le thème actif.

Les deux thèmes doivent garder un contraste lisible. N’ajoutez pas de couleurs hexadécimales dans les templates ; utilisez les rôles `--bc-*`.

## Rayons

- Contrôles et cartes courants : `--bc-radius-control`, `--bc-radius-button` et `--bc-radius-card`.
- Surfaces éditoriales plus amples : `--bc-radius-feature` (1,25 rem) pour le bandeau principal, `--bc-radius-surface` (0,9 rem) pour les panneaux, `--bc-radius-navigation` (0,85 rem) pour les navigations de section et `--bc-radius-chip` (0,55 rem) pour les commandes intégrées. `--bc-radius-icon` (0,9 rem) unifie les tuiles d’icônes.
- Ces rôles gardent la même valeur en thème clair et sombre; utilisez-les au lieu d’ajouter des rayons littéraux aux composants.

## Typographie et matières

- Titres et index : Barlow Condensed, auto-hébergée dans `static/fonts/`.
- Texte de lecture et contrôles : pile système sans sérif pour une lecture stable sur les interfaces de travail.
- MathJax garde la pile STIX Two Text, Cambria Math, STIX Two Math et DejaVu Serif pour les glyphes de formule; le texte environnant conserve la pile système.
- Monospace seulement pour les données mesurées ou codes réellement présentés comme tels.
- Les repères graphiques sont des règles fines, numéros tabulaires et marques d’enregistrement géométriques. Pas de texture ajoutée, de faux manuscrit ou de motifs de grille décoratifs.

## Composition et navigation

- L’en-tête horizontal aligne la marque, la recherche et les commandes de compte; les destinations sont regroupées par entraînement, communauté et progression. « Problèmes » reste toujours au premier plan.
- La navigation et le contenu partagent une largeur maximale de `--bc-layout-width` et des gouttières `--bc-layout-gutter`; les pages de lecture peuvent définir une mesure plus courte.
- Sur mobile, la recherche reste visible et la navigation se replie sous l’en-tête, avec des sous-menus accessibles au clavier. Les filtres précèdent les résultats.
- La bibliothèque place la recherche et les filtres à côté d’entrées comparables. Thème, difficulté et état sont affichés près du titre.
- Les corrections, les concours, la communauté, les statistiques, les profils et les outils d’administration héritent des mêmes repères, sans transformer leurs commandes en décor. Django Admin conserve ses menus natifs, repliés par défaut derrière un contrôle compact.
- Les boutons, sélecteurs, onglets, tableaux et menus restent des contrôles web conventionnels.

## Composants Django et accessibilité

- Utiliser `templates/includes/_page_header.html`, `_card_header.html`, `_user_link.html` et les navigations d’app existantes quand elles correspondent au contenu.
- Conserver noms d’URL, CSRF, permissions et textes existants. Tout formulaire `POST` contient son `{% csrf_token %}`.
- Tout script inline dans un template porte `nonce="{{ request.csp_nonce }}"`. Ne pas utiliser `|safe` sur un contenu saisi par un membre.
- Les blocs de formule LaTeX gardent `.math-render-pending`; les champs de prévisualisation gardent `data-live-math-preview`.
- Le lien d’évitement, les états `:focus-visible`, les libellés accessibles, le clavier et `prefers-reduced-motion` restent pris en charge.

## Sources et compilation

- Source principale : `static/css/main.scss`; tokens : `_theme.scss`; shell : `_layout.scss`; composants : `_components.scss`; pages : `_pages.scss`.
- Connexion et création de compte : `static/css/auth.scss` et `_auth-surface.scss`.
- Django Admin : `static/css/admin.scss`.
- Ne modifiez pas directement les CSS générées. Après une modification Sass, exécutez `npm run build:all-css`.
