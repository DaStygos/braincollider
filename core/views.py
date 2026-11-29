from django.contrib.auth.models import User
from django.db.models import Q
from django.shortcuts import render

from problems.models import CATEGORY_CHOICES, Problem, Submission
from .physics_reference import PHYSICS_CONSTANTS, PHYSICS_SECTIONS


def formulas(request):
    return render(request, "core/formulas.html", {
        "physics_sections": PHYSICS_SECTIONS,
        "physics_constants": PHYSICS_CONSTANTS,
    })


def home(request):
    accepted_submissions = Submission.objects.filter(
        Q(status="accepted") | Q(is_correct=True),
    )
    context = {
        "problem_categories": CATEGORY_CHOICES,
        "home_metrics": {
            "problem_count": Problem.objects.count(),
            "accepted_submission_count": accepted_submissions.count(),
            "solving_member_count": User.objects.filter(
                Q(submission__status="accepted") | Q(submission__is_correct=True),
            )
            .distinct()
            .count(),
        },
    }
    return render(request, "core/home.html", context)


def _render_error(request, template_name, status_code):
    return render(request, template_name, status=status_code)


def error_400(request, exception=None):
    return _render_error(request, "errors/400.html", 400)


def error_403(request, exception=None):
    return _render_error(request, "errors/403.html", 403)


def error_404(request, exception=None):
    path = request.path.lower()
    if path.startswith("/problems/"):
        error_title = "Problème introuvable"
        error_message = "Le problème demandé n’existe pas ou n’est plus disponible."
    elif path.startswith("/accounts/u/"):
        error_title = "Utilisateur introuvable"
        error_message = "L’utilisateur demandé n’existe pas ou n’est plus disponible."
    elif path.startswith("/groups/"):
        error_title = "Groupe introuvable"
        error_message = "Le groupe demandé n’existe pas ou n’est plus disponible."
    else:
        error_title = "Page introuvable"
        error_message = "La page demandée n’existe pas ou n’est plus disponible."

    return render(
        request,
        "errors/404.html",
        {"error_title": error_title, "error_message": error_message},
        status=404,
    )


def error_500(request):
    return _render_error(request, "errors/500.html", 500)


def _render_static_page(request, title, lead, sections):
    return render(
        request,
        "core/static_page.html",
        {
            "page_title": title,
            "page_lead": lead,
            "page_sections": sections,
        },
    )


def contact(request):
    return _render_static_page(
        request,
        "Contact",
        "Vous pouvez joindre l'équipe via les coordonnées ci-dessous.",
        [
            {
                "title": "Adresse email",
                "content": "contact@braincollider.com",
                "link": "mailto:contact@braincollider.com",
            },
            {
                "title": "Objet du message",
                "content": "Support technique, remarque sur une page ou demande administrative.",
            },
        ],
    )


def legal_notice(request):
    return _render_static_page(
        request,
        "Mentions légales",
        "Informations relatives à l’édition et à l’hébergement du service.",
        [
            {
                "title": "Éditeur et responsable de publication",
                "content": (
                    "Le site braincollider.com est édité à titre personnel et non professionnel par Ulysse Larger. "
                    "Adresse de contact : contact@braincollider.com. La personne responsable de la publication est l’éditeur."
                ),
            },
            {
                "title": "Hébergement",
                "content": (
                    "Le site est hébergé par DigitalOcean LLC, "
                    "101 Avenue of the Americas, 10th Floor, New York, NY 10013, États-Unis."
                ),
            },
            {
                "title": "Objet du site",
                "content": (
                    "Braincollider est une plateforme éducative dédiée à l’entraînement en physique. "
                    "Elle propose des problèmes, des outils de progression, un forum et des espaces de groupe. "
                    "L’accès aux contenus est gratuit."
                ),
            },
            {
                "title": "Propriété intellectuelle",
                "content": (
                    "Les contenus pédagogiques originaux de l’équipe éditoriale sont proposés "
                    "sous licence Creative Commons CC BY-NC-SA 4.0 (Attribution — Pas d’utilisation commerciale — Partage dans les mêmes conditions), "
                    "sauf mention contraire. Les contenus de tiers restent soumis à leurs conditions propres."
                ),
            },
            {
                "title": "Données personnelles",
                "content": (
                    "Les traitements de données sont décrits dans la politique de confidentialité. "
                    "Les demandes relatives aux données peuvent être adressées à contact@braincollider.com."
                ),
            },
            {
                "title": "Cookies",
                "content": (
                    "Le service utilise des cookies nécessaires au fonctionnement des sessions et à la sécurité des formulaires. "
                    "La politique de confidentialité détaille leur rôle."
                ),
            },
            {
                "title": "Liens externes et contact",
                "content": (
                    "Les liens externes sont fournis à titre informatif et leur contenu relève de leurs éditeurs. "
                    "Pour toute question ou signalement : contact@braincollider.com."
                ),
            },
        ],
    )


def privacy(request):
    return _render_static_page(
        request,
        "Politique de confidentialité",
        "Version du 26 novembre 2026. Cette politique décrit les données traitées par le service, leurs usages et vos droits.",
        [
            {
                "title": "Responsable du traitement",
                "content": (
                    "Le responsable du traitement est l’éditeur de Braincollider, Ulysse Larger. "
                    "Pour toute question relative à vos données, contactez-nous à contact@braincollider.com."
                ),
            },
            {
                "title": "Données collectées",
                "content": (
                    "Le compte requiert un nom d’utilisateur et un mot de passe. Le mot de passe est stocké sous forme hachée par Django. "
                    "L’adresse e-mail est facultative dans le parcours d’inscription, mais peut être enregistrée ou utilisée dans certains "
                    "échanges avec le support. Le service enregistre les soumissions, résultats, progression et contenus que vous publiez "
                    "(commentaires, sujets et réponses du forum, groupes). Les signalements transmis au support peuvent contenir une adresse e-mail. "
                    "Des données techniques de requête peuvent également figurer dans les journaux d’hébergement et d’application."
                ),
            },
            {
                "title": "Finalité du traitement",
                "content": (
                    "Les données servent à fournir et sécuriser le compte, enregistrer la progression, afficher les fonctionnalités demandées, "
                    "héberger les publications et traiter les signalements. Le pseudo et les résultats ne sont affichés dans les classements "
                    "que si l’option correspondante est activée dans le profil. Aucune publicité ciblée n’est proposée par le site."
                ),
            },
            {
                "title": "Base légale",
                "content": (
                    "La base légale dépend de la finalité : exécution du service demandé pour le compte et ses fonctions essentielles, "
                    "consentement pour l’affichage facultatif dans le classement, et intérêt légitime pour la sécurité, la prévention des abus "
                    "et le traitement des réclamations. En France, pour les traitements fondés sur le consentement dans le cadre d’un service "
                    "en ligne, un enfant de moins de 15 ans doit consentir conjointement avec le titulaire de l’autorité parentale."
                ),
            },
            {
                "title": "Données rendues publiques",
                "content": (
                    "Lorsque vous activez l’option de classement, votre pseudo, votre profil et vos résultats associés peuvent être visibles "
                    "par les visiteurs. Vous pouvez retirer cette option depuis votre profil. Le nom d’utilisateur reste visible sur les "
                    "publications que vous choisissez de rendre publiques. N’utilisez pas d’information directement identifiante dans votre pseudo."
                ),
            },
            {
                "title": "Durée de conservation",
                "content": (
                    "Les données du compte sont conservées tant qu’il est actif. En cas de demande de suppression, les données du compte "
                    "et son apparition dans le classement sont effacées dans un délai maximal de 30 jours. "
                    "Les comptes inactifs depuis plus de trois ans peuvent être supprimés après notification par e-mail. "
                    "Les journaux techniques et sauvegardes suivent leur cycle de rétention propre."
                ),
            },
            {
                "title": "Cookies",
                "content": (
                    "Les cookies de session et de protection CSRF sont utilisés pour assurer la connexion et sécuriser les formulaires. "
                    "Le cookie de session expire selon la configuration du service; il n’est pas nécessairement supprimé à la déconnexion. "
                    "Les feuilles de style et bibliothèques Bootstrap, Bootstrap Icons et KaTeX sont chargées depuis cdn.jsdelivr.net; "
                    "le navigateur contacte ce fournisseur et lui transmet les données techniques nécessaires à la requête, notamment "
                    "l’adresse IP. Le site n’utilise pas d’outil analytique ou publicitaire."
                ),
            },
            {
                "title": "Hébergement et transfert de données",
                "content": (
                    "Le site est hébergé par DigitalOcean LLC (101 Avenue of the Americas, 10th Floor, New York, NY 10013, États-Unis). "
                    "Les serveurs sont situés dans l’Union européenne. Aucune donnée personnelle n’est transférée hors de l’Union européenne."
                ),
            },
            {
                "title": "Vos droits",
                "content": (
                    "Selon les conditions prévues par le RGPD, vous pouvez demander l’accès, la rectification, l’effacement, la limitation, "
                    "la portabilité ou vous opposer à certains traitements. Pour retirer le consentement au classement, désactivez l’option "
                    "dans votre profil. Pour exercer vos droits ou obtenir des précisions, écrivez à contact@braincollider.com. Vous pouvez "
                    "également adresser une réclamation à la CNIL."
                ),
            },
            {
                "title": "Modifications de cette politique",
                "content": (
                    "Cette politique est mise à jour lorsque les traitements changent. La date de version figure en haut de page. "
                    "L’éditeur informera les utilisateurs par un moyen adapté lorsqu’une évolution importante l’exige."
                ),
            },
        ],
    )


def terms(request):
    return _render_static_page(
        request,
        "Conditions générales d'utilisation",
        "Version du 26 novembre 2026. Les présentes conditions encadrent la création d’un compte et l’utilisation des fonctions interactives.",
        [
            {
                "title": "Objet",
                "content": (
                    "Les présentes CGU régissent l’accès à Braincollider, service éducatif édité par Ulysse Larger. "
                    "La création d’un compte suppose leur acceptation explicite. Les visiteurs sans compte restent soumis aux règles "
                    "applicables à la consultation du site. Le règlement d’usage complète les présentes CGU."
                ),
            },
            {
                "title": "Accès au site",
                "content": (
                    "La consultation des contenus publics est libre. Un compte est requis pour enregistrer sa progression, publier ou utiliser "
                    "certaines fonctions. Le service peut être interrompu pour maintenance, sécurité ou évolution. En cas d’interruption durable, "
                    "l’éditeur s’efforcera d’en informer les utilisateurs par un moyen approprié."
                ),
            },
            {
                "title": "Création de compte",
                "content": (
                    "Vous devez fournir des informations de compte exactes, protéger vos identifiants et signaler toute utilisation non autorisée "
                    "à contact@braincollider.com. Les comptes multiples destinés à contourner une sanction ou fausser les classements sont interdits. "
                    "Le nom d’utilisateur ne doit pas usurper une identité ni enfreindre les droits d’autrui."
                ),
            },
            {
                "title": "Profils publics et classement",
                "content": (
                    "L’affichage dans le classement est facultatif et désactivé par défaut. Vous pouvez l’activer ou le retirer depuis les "
                    "réglages de profil. Les contenus publiés dans le forum, commentaires et groupes peuvent rester visibles selon leur emplacement "
                    "même si vous retirez cette option. Vous pouvez supprimer votre compte depuis les réglages; les effets sur les contenus associés "
                    "sont précisées dans la politique de confidentialité."
                ),
            },
            {
                "title": "Contenu soumis par les utilisateurs",
                "content": (
                    "Vous conservez vos droits sur vos contributions et accordez à l’éditeur une autorisation non exclusive, gratuite et limitée "
                    "à leur hébergement, affichage et diffusion dans les fonctions du service. Vous garantissez disposer des droits nécessaires. "
                    "Le règlement d’usage précise les contenus interdits et le traitement des signalements."
                ),
            },
            {
                "title": "Intégrité du classement",
                "content": (
                    "Il est interdit de manipuler les scores, d’exploiter une faille, d’automatiser abusivement les interactions ou de contourner "
                    "une mesure de modération. Les mesures sont prises selon la gravité, les éléments disponibles et les modalités du règlement."
                ),
            },
            {
                "title": "Propriété intellectuelle",
                "content": (
                    "Les contenus pédagogiques originaux de l’équipe éditoriale sont proposés sous licence Creative Commons CC BY-NC-SA 4.0, "
                    "sauf mention contraire. Cette licence autorise le partage et l’adaptation avec attribution, sans usage commercial et sous "
                    "la même licence. Les contenus de tiers restent soumis à leurs conditions propres."
                ),
            },
            {
                "title": "Responsabilité",
                "content": (
                    "Les contenus pédagogiques sont fournis à des fins d’entraînement et peuvent comporter des erreurs. Ils ne remplacent pas "
                    "les consignes d’un concours ou d’un établissement. Dans les limites prévues par la loi, l’éditeur ne garantit pas une disponibilité "
                    "continue et ne peut exclure sa responsabilité lorsqu’elle ne peut légalement l’être."
                ),
            },
            {
                "title": "Modification des CGU",
                "content": (
                    "La date de version figure en tête de page. En cas de changement substantiel, l’éditeur indiquera la nouvelle version "
                    "et pourra demander une nouvelle acceptation avant l’accès aux fonctions concernées."
                ),
            },
            {
                "title": "Droit applicable",
                "content": (
                    "Les présentes conditions sont soumises au droit français, sous réserve des dispositions impératives applicables. "
                    "Une réclamation peut être adressée à contact@braincollider.com. À défaut de résolution amiable, le litige relève des juridictions compétentes."
                ),
            },
        ],
    )


def rules(request):
    return _render_static_page(
        request,
        "Règlement d’usage et de communauté",
        "Version du 26 novembre 2026. Ces règles s’appliquent aux commentaires, réponses, forums, groupes et échanges avec le service.",
        [
            {
                "title": "Respect et sécurité",
                "content": (
                    "Sont interdits le harcèlement, les menaces, les propos haineux ou discriminatoires, l’usurpation d’identité, "
                    "la divulgation d’informations personnelles sans autorisation, le spam et les sollicitations commerciales non autorisées. "
                    "N’incluez pas de données personnelles sensibles dans votre pseudo ou vos publications."
                ),
            },
            {
                "title": "Contributions pédagogiques",
                "content": (
                    "Publiez des contenus pertinents pour l’apprentissage et respectez les droits d’auteur. Citez vos sources lorsque vous "
                    "reprenez une idée ou un extrait. Ne publiez pas de solution copiée comme si elle était la vôtre. Signalez clairement "
                    "les spoilers et évitez de révéler une solution complète lorsque l’espace est destiné à la discussion."
                ),
            },
            {
                "title": "Intégrité et sécurité du service",
                "content": (
                    "Il est interdit de falsifier les résultats, multiplier les comptes pour contourner une mesure, perturber le service, "
                    "accéder sans autorisation à des données ou utiliser des scripts de façon abusive. Toute vulnérabilité doit être signalée "
                    "de manière responsable à contact@braincollider.com, sans exploitation ni divulgation publique des données concernées."
                ),
            },
            {
                "title": "Signalement et modération",
                "content": (
                    "Vous pouvez signaler un contenu via les outils de signalement disponibles ou écrire à contact@braincollider.com en "
                    "indiquant son emplacement et le motif. Les signalements sont examinés par l’équipe. Selon la situation, celle-ci peut "
                    "demander une correction, retirer ou rendre inaccessible un contenu, adresser un avertissement, limiter temporairement "
                    "certaines fonctions ou suspendre un compte. Une mesure urgente peut être prise sans préavis en cas de risque sérieux; "
                    "l’utilisateur peut ensuite demander un réexamen à contact@braincollider.com."
                ),
            },
            {
                "title": "Contenus illicites et demandes urgentes",
                "content": (
                    "Pour un signalement précis, indiquez le contenu concerné, son URL ou son emplacement, les raisons du signalement et "
                    "un moyen de réponse si vous le souhaitez. En cas de danger immédiat ou d’infraction grave, contactez les autorités compétentes; "
                    "le signalement au site ne remplace pas cette démarche."
                ),
            },
            {
                "title": "Révision du règlement",
                "content": (
                    "Le règlement peut évoluer avec les fonctions du service. Les changements substantiels seront signalés aux utilisateurs "
                    "et, lorsqu’ils modifient les conditions d’utilisation du compte, une nouvelle acceptation pourra être demandée."
                ),
            },
        ],
    )
