# Surface: Bibliothèque de problèmes

## Mode

Operate

## Scope

Première surface de la refonte globale : aider les lycéens et élèves de classes préparatoires à trouver un problème de physique, puis préserver le même système de repères dans l’entraînement, les corrections, la communauté, l’espace staff et Django Admin.

## Direction contract

**THESIS:** Un recueil des Olympiades doit permettre de trouver immédiatement le bon problème parmi des thèmes et des niveaux distincts.

**OWN-WORLD:** Un index de concours contemporain : bleu profond et ivoire, accents rouge concours et jaune de repérage, titres sans sérif condensés, chiffres tabulaires et index serré. La grille de repères borde les résultats sans remplacer les commandes web familières.

**STORY:** L’élève recherche ou filtre par thème, difficulté, auteur et état, compare les repères utiles, ouvre un problème, répond et suit sa correction. Les liens vers les problèmes restent visibles dans les échanges et dans les outils de correction.

**FIRST VIEWPORT:** Une navigation latérale persistante donne accès aux problèmes, à l’entraînement, à la communauté, à la progression, aux corrections et au compte selon les permissions. La zone de travail ouvre sur « Bibliothèque de problèmes », son texte actuel, une recherche évidente, des filtres utilisables et une liste de résultats lisible. Sur mobile, la navigation se replie et les filtres restent accessibles avant les résultats.

**SIGNATURE INTERACTION:** Des repères d’index attachés aux entrées relient thème, difficulté et état ; la sélection suit les filtres déjà existants et l’état demeure lisible par son libellé et sa forme, pas uniquement par sa couleur.

**MOTION:** Une transition courte et discrète accompagne la sélection d’un filtre ou d’une entrée. La réduction des animations système désactive les mouvements non essentiels.

**RISK:** L’index éditorial pourrait rendre l’apprentissage trop statique. Le contenu, les commandes et les états d’interaction doivent rester visuellement prioritaires.

## Seed

`seed:fbac5faa0631b1c5`

## Constraints

Refonte complète de toutes les interfaces, y compris staff, modération et Django Admin. Conserver les faits produit, les textes existants, les routes, les permissions et tous les comportements. Le nom Braincollider reste ; les logos peuvent être redessinés. Maintenir les thèmes clair et sombre, le rendu des formules, l’accessibilité et les comportements responsive.
