"""Curated physics formulas and constants for the public reference page."""

PHYSICS_SECTIONS = [
    {"id": "mecanique", "title": "Mécanique", "intro": "Cinématique, dynamique et énergie pour les systèmes classiques.", "formulas": [
        {"title": "Mouvement à accélération constante", "math": r"v = v_0 + at \qquad x = x_0 + v_0t + \frac{1}{2}at^2", "description": "Décrit un mouvement rectiligne lorsque l’accélération a est constante.", "variables": "x en m, t en s, v en m·s⁻¹, a en m·s⁻²."},
        {"title": "Deuxième loi de Newton", "math": r"\sum \vec{F} = m\vec{a}", "description": "La résultante des forces extérieures détermine l’accélération du centre de masse.", "variables": "F en N, m en kg, a en m·s⁻². Valable dans un référentiel galiléen."},
        {"title": "Travail et énergie cinétique", "math": r"W_{A\to B}(\sum \vec{F}) = \Delta E_c = \frac{1}{2}m(v_B^2-v_A^2)", "description": "Le travail de la résultante des forces est égal à la variation d’énergie cinétique.", "variables": "W et E_c en J, m en kg, v en m·s⁻¹."},
        {"title": "Énergie potentielle de pesanteur", "math": r"E_p = mgh", "description": "Approximation près de la surface terrestre, où g varie peu sur la hauteur étudiée.", "variables": "E_p en J, m en kg, g ≈ 9,81 m·s⁻², h en m."},
        {"title": "Gravitation universelle", "math": r"F = G\frac{m_1m_2}{r^2}", "description": "Norme de la force entre masses ponctuelles ou à symétrie sphérique.", "variables": "F en N, masses en kg, distance r en m."},
    ]},
    {"id": "electricite", "title": "Électricité et électromagnétisme", "intro": "Relations utiles pour les circuits et les champs électrostatiques simples.", "formulas": [
        {"title": "Loi d’Ohm", "math": r"U = RI", "description": "Relation d’un conducteur ohmique à température et conditions fixées.", "variables": "U en V, R en Ω, I en A."},
        {"title": "Puissance électrique", "math": r"P = UI = RI^2 = \frac{U^2}{R}", "description": "En régime continu ; les formes avec R supposent un dipôle ohmique.", "variables": "P en W, U en V, I en A, R en Ω."},
        {"title": "Énergie électrique", "math": r"E = Pt = UIt", "description": "Pour une puissance constante ; la forme UIt suppose une tension et un courant constants.", "variables": "E en J, P en W, t en s."},
        {"title": "Force électrique", "math": r"\vec{F} = q\vec{E}", "description": "Force exercée sur une charge q placée dans un champ électrique E.", "variables": "F en N, q en C, E en N·C⁻¹ ou V·m⁻¹."},
        {"title": "Condensateur idéal", "math": r"Q = CU \qquad E = \frac{1}{2}CU^2", "description": "Modèle linéaire ; l’énergie est stockée dans le champ électrique.", "variables": "Q en C, C en F, U en V, E en J."},
    ]},
    {"id": "ondes-optique", "title": "Ondes et optique", "intro": "Propagation, périodicité, interférences et réfraction.", "formulas": [
        {"title": "Célérité, longueur d’onde et fréquence", "math": r"v = \lambda f = \frac{\lambda}{T}", "description": "Pour une onde périodique se propageant dans un milieu donné.", "variables": "v en m·s⁻¹, λ en m, f en Hz, T en s."},
        {"title": "Diffraction par une ouverture", "math": r"\theta \simeq \frac{\lambda}{a}", "description": "Ordre de grandeur du demi-angle pour une ouverture de largeur a, lorsque λ ≪ a.", "variables": "θ en rad, λ et a en m."},
        {"title": "Interfrange des fentes de Young", "math": r"i = \frac{\lambda D}{b}", "description": "Approximation des petits angles ; D est la distance écran-fentes et b leur séparation.", "variables": "i, λ, D et b en m."},
        {"title": "Loi de Snell-Descartes", "math": r"n_1\sin i_1 = n_2\sin i_2", "description": "Réfraction à une interface entre deux milieux transparents isotropes.", "variables": "n sans unité ; angles mesurés par rapport à la normale."},
        {"title": "Lentille mince", "math": r"\frac{1}{\overline{OA'}}-\frac{1}{\overline{OA}}=\frac{1}{f'}", "description": "Relation de conjugaison avec distances algébriques, dans les conditions de Gauss.", "variables": "Distances et focale en m, sur l’axe optique orienté."},
    ]},
    {"id": "thermodynamique", "title": "Thermodynamique", "intro": "Gaz parfaits, transferts thermiques et premier principe.", "formulas": [
        {"title": "Équation d’état du gaz parfait", "math": r"pV = nRT", "description": "Modèle adapté à un gaz suffisamment dilué, loin de la liquéfaction.", "variables": "p en Pa, V en m³, n en mol, T en K."},
        {"title": "Gaz parfait monoatomique", "math": r"U = \frac{3}{2}nRT", "description": "L’énergie interne ne dépend que de la température pour ce modèle.", "variables": "U en J, n en mol, T en K."},
        {"title": "Premier principe", "math": r"\Delta U = Q + W", "description": "Convention : Q et W sont les énergies reçues par le système.", "variables": "ΔU, Q et W en J."},
        {"title": "Échauffement sans changement d’état", "math": r"Q = mc\Delta T", "description": "Valable si c est approximativement constante sur l’intervalle.", "variables": "Q en J, m en kg, c en J·kg⁻¹·K⁻¹, ΔT en K."},
    ]},
]

PHYSICS_CONSTANTS = [
    {"symbol": "g", "name": "Accélération de la pesanteur terrestre", "value": "≈ 9,81", "unit": "m·s⁻²", "note": "Valeur usuelle près de la surface terrestre ; elle dépend du lieu et de l’altitude."},
    {"symbol": "c", "name": "Vitesse de la lumière dans le vide", "value": "299 792 458", "unit": "m·s⁻¹", "note": "Valeur exacte dans le SI."},
    {"symbol": "G", "name": "Constante gravitationnelle", "value": "6,67430(15) × 10⁻¹¹", "unit": "m³·kg⁻¹·s⁻²", "note": "Valeur recommandée CODATA 2022 ; l’incertitude-type porte sur les deux derniers chiffres."},
    {"symbol": "h", "name": "Constante de Planck", "value": "6,626 070 15 × 10⁻³⁴", "unit": "J·s", "note": "Valeur exacte dans le SI."},
    {"symbol": "e", "name": "Charge élémentaire", "value": "1,602 176 634 × 10⁻¹⁹", "unit": "C", "note": "Valeur exacte dans le SI ; charge du proton +e, celle de l’électron −e."},
    {"symbol": "k_B", "name": "Constante de Boltzmann", "value": "1,380 649 × 10⁻²³", "unit": "J·K⁻¹", "note": "Valeur exacte dans le SI."},
    {"symbol": "R", "name": "Constante des gaz parfaits", "value": "8,314 462 618 153 24", "unit": "J·mol⁻¹·K⁻¹", "note": "Valeur exacte dérivée de R = N_A k_B à partir des constantes définissant le SI."},
]

PROBLEM_CATEGORY_SECTION = {"meca": "mecanique", "elec": "electricite", "opt": "ondes-optique", "ond": "ondes-optique", "thermo": "thermodynamique"}
