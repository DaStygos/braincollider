"""Curated physics formulas and constants for the public reference page."""

PHYSICS_SECTIONS = [
    {"id": "mecanique", "title": "Mécanique", "intro": "Cinématique, dynamique et énergie pour les systèmes classiques.", "formulas": [
        {"title": "Mouvement à accélération constante", "math": r"v = v_0 + at \qquad x = x_0 + v_0t + \frac{1}{2}at^2", "description": "Décrit un mouvement rectiligne lorsque l’accélération a est constante.", "variables": "x en m, t en s, v en m·s⁻¹, a en m·s⁻²."},
        {"title": "Deuxième loi de Newton", "math": r"\sum \vec{F} = m\vec{a}", "description": "Dans un référentiel galiléen, la somme vectorielle des forces extérieures exercées sur un système vaut sa masse multipliée par l’accélération de son centre de masse.", "variables": "F en N, m en kg, a en m·s⁻²."},
        {"title": "Travail et énergie cinétique", "math": r"W_{A\to B}(\sum \vec{F}) = \Delta E_c = \frac{1}{2}m(v_B^2-v_A^2)", "description": "Le travail de la résultante des forces est égal à la variation d’énergie cinétique.", "variables": "W et E_c en J, m en kg, v en m·s⁻¹."},
        {"title": "Énergie potentielle de pesanteur", "math": r"E_p = mgh", "description": "Près de la surface terrestre, cette formule s’applique lorsque g varie peu sur la hauteur étudiée.", "variables": "E_p en J, m en kg, g ≈ 9,81 m·s⁻², h en m."},
        {"title": "Gravitation universelle", "math": r"F = G\frac{m_1m_2}{r^2}", "description": "Norme de la force entre masses ponctuelles ou à symétrie sphérique.", "variables": "F en N, masses en kg, distance r en m."},
    ]},
    {"id": "electricite", "title": "Électricité et électromagnétisme", "intro": "Relations utiles pour les circuits et les champs électrostatiques simples.", "formulas": [
        {"title": "Loi d’Ohm", "math": r"U = RI", "description": "Dans un conducteur ohmique, U et I sont proportionnels si la température et les autres conditions restent fixes.", "variables": "U en V, R en Ω, I en A."},
        {"title": "Puissance électrique", "math": r"P = UI = RI^2 = \frac{U^2}{R}", "description": "En régime continu, les expressions sont équivalentes. Celles avec R supposent un dipôle ohmique.", "variables": "P en W, U en V, I en A, R en Ω."},
        {"title": "Énergie électrique", "math": r"E = Pt = UIt", "description": "E = Pt si la puissance P reste constante. E = UIt si la tension U et le courant I restent constants.", "variables": "E en J, P en W, t en s."},
        {"title": "Force électrique", "math": r"\vec{F} = q\vec{E}", "description": "Une charge q placée dans un champ électrique subit une force électrique.", "variables": "F en N, q en C, E en N·C⁻¹ ou V·m⁻¹."},
        {"title": "Condensateur idéal", "math": r"Q = CU \qquad E = \frac{1}{2}CU^2", "description": "Dans ce modèle linéaire, l’énergie électrique est stockée dans le champ du condensateur.", "variables": "Q en C, C en F, U en V, E en J."},
    ]},
    {"id": "ondes-optique", "title": "Ondes et optique", "intro": "Propagation, périodicité, interférences et réfraction.", "formulas": [
        {"title": "Célérité, longueur d’onde et fréquence", "math": r"v = \lambda f = \frac{\lambda}{T}", "description": "Pour une onde périodique se propageant dans un milieu donné.", "variables": "v en m·s⁻¹, λ en m, f en Hz, T en s."},
        {"title": "Diffraction par une ouverture", "math": r"\theta \simeq \frac{\lambda}{a}", "description": "Le demi-angle θ est approximativement égal à λ/a lorsque la largeur a de l’ouverture est très supérieure à λ.", "variables": "θ en rad, λ et a en m."},
        {"title": "Interfrange des fentes de Young", "math": r"i = \frac{\lambda D}{b}", "description": "L’interfrange i est la distance entre deux franges successives. Pour de petits angles, D est la distance écran-fentes et b leur séparation.", "variables": "i, λ, D et b en m."},
        {"title": "Loi de Snell-Descartes", "math": r"n_1\sin i_1 = n_2\sin i_2", "description": "Cette relation décrit la réfraction à la surface séparant deux milieux transparents isotropes.", "variables": "n sans unité ; angles mesurés par rapport à la normale."},
        {"title": "Lentille mince", "math": r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", "description": "Relation de conjugaison avec distances algébriques, dans les conditions de Gauss.", "variables": "Distances et focale en m, sur l’axe optique orienté."},
    ]},
    {"id": "thermodynamique", "title": "Thermodynamique", "intro": "Gaz parfaits, transferts thermiques et premier principe.", "formulas": [
        {"title": "Équation d’état du gaz parfait", "math": r"pV = nRT", "description": "Modèle adapté à un gaz suffisamment dilué, loin de la liquéfaction.", "variables": "p en Pa, V en m³, n en mol, T en K."},
        {"title": "Gaz parfait monoatomique", "math": r"U = \frac{3}{2}nRT", "description": "L’énergie interne ne dépend que de la température pour ce modèle.", "variables": "U en J, n en mol, T en K."},
        {"title": "Premier principe", "math": r"\Delta U = Q + W", "description": "Convention de signe : Q est la chaleur reçue par le système et W le travail qu’il reçoit.", "variables": "ΔU, Q et W en J."},
        {"title": "Échauffement sans changement d’état", "math": r"Q = mc\Delta T", "description": "Valable si c est approximativement constante sur l’intervalle.", "variables": "Q en J, m en kg, c en J·kg⁻¹·K⁻¹, ΔT en K."},
    ]},
]

PHYSICS_CONSTANTS = [
    {"symbol": "g", "name": "Accélération de la pesanteur terrestre", "value": "≈ 9,81", "unit": "m·s⁻²", "note": "Valeur approchée près de la surface terrestre ; elle varie selon le lieu et l’altitude."},
    {"symbol": "c", "name": "Vitesse de la lumière dans le vide", "value": "299 792 458", "unit": "m·s⁻¹", "note": "Valeur définie exactement par le SI."},
    {"symbol": "G", "name": "Constante gravitationnelle", "value": "6,67430(15) × 10⁻¹¹", "unit": "m³·kg⁻¹·s⁻²", "note": "Valeur recommandée par CODATA 2022 ; les chiffres entre parenthèses indiquent l’incertitude-type sur les derniers chiffres."},
    {"symbol": "h", "name": "Constante de Planck", "value": "6,626 070 15 × 10⁻³⁴", "unit": "J·s", "note": "Valeur définie exactement par le SI."},
    {"symbol": "e", "name": "Charge élémentaire", "value": "1,602 176 634 × 10⁻¹⁹", "unit": "C", "note": "Valeur définie exactement par le SI. Le proton porte la charge +e et l’électron la charge −e."},
    {"symbol": "k_B", "name": "Constante de Boltzmann", "value": "1,380 649 × 10⁻²³", "unit": "J·K⁻¹", "note": "Valeur définie exactement par le SI."},
    {"symbol": "R", "name": "Constante des gaz parfaits", "value": "8,314 462 618 153 24", "unit": "J·mol⁻¹·K⁻¹", "note": "Valeur exacte : R = N_A k_B, où N_A est la constante d’Avogadro et k_B la constante de Boltzmann (toutes deux définies exactement par le SI)."},
]

PROBLEM_CATEGORY_SECTION = {"meca": "mecanique", "elec": "electricite", "opt": "ondes-optique", "ond": "ondes-optique", "thermo": "thermodynamique"}
