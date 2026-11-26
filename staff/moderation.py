from django.utils import timezone
from django.db.models import Q

from .models import UserModerationAction


def active_moderation_action(user, kinds):
    if not getattr(user, "is_authenticated", False):
        return None
    return (
        UserModerationAction.objects.filter(
            user=user,
            kind__in=kinds,
            revoked_at__isnull=True,
        )
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=timezone.now()))
        .order_by("expires_at", "-created_at")
        .first()
    )
def contribution_restriction_message(user, *, forum=False):
    kinds = ["contribution_restriction"]
    if forum:
        kinds.append("forum_mute")
    action = active_moderation_action(user, kinds)
    if not action:
        return None
    if action.kind == "forum_mute":
        return "Votre accès à la publication sur le forum est temporairement suspendu."
    return "Votre participation est temporairement limitée. Vous ne pouvez pas publier de contenu ni envoyer de réponses."
