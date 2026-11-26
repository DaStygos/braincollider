from django.db import models
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.urls import reverse
from notifications.models import Notification
from problems.models import CATEGORY_CHOICES, DIFFICULTY_CHOICES
from django.db.models.signals import post_save, pre_save
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

STATUS_CHOICES = [
    ("pending", "En attente"),
    ("accepted", "Acceptée"),
    ("rejected", "Rejetée"),
]


class ProblemSuggestion(models.Model):
    title = models.CharField(max_length=200)
    short_description = models.CharField(max_length=300, blank=True)
    statement = models.TextField()
    solution = models.TextField(blank=True)
    category = models.CharField(
        max_length=10, choices=CATEGORY_CHOICES, default="autre"
    )
    difficulty = models.PositiveSmallIntegerField(choices=DIFFICULTY_CHOICES, default=1)

    author = models.ForeignKey(User, on_delete=models.CASCADE)
    suggested_at = models.DateTimeField(auto_now_add=True)

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")

    def __str__(self):
        return f"[{self.get_status_display()}] {self.title}"


class ContentReport(models.Model):
    REASON_CHOICES = [
        ("inaccurate", "Contenu inexact"),
        ("inappropriate", "Contenu inapproprié"),
        ("spam", "Spam ou publicité"),
        ("abuse", "Harcèlement ou abus"),
        ("other", "Autre problème"),
    ]
    STATUS_CHOICES = [
        ("pending", "À examiner"),
        ("reviewing", "En cours d’examen"),
        ("resolved", "Traité"),
        ("dismissed", "Classé sans suite"),
    ]

    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    target = GenericForeignKey("content_type", "object_id")
    reporter = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="content_reports",
    )
    contact_email = models.EmailField(blank=True)
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    details = models.TextField(blank=True, max_length=2000)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="pending")
    staff_notes = models.TextField(blank=True, max_length=4000)
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="reviewed_content_reports",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["content_type", "object_id"], name="staff_rpt_ct_obj_idx")]

    def __str__(self):
        return f"{self.get_reason_display()} — {self.target}"


class UserModerationAction(models.Model):
    KIND_CHOICES = [
        ("warning", "Avertissement"),
        ("forum_mute", "Exclusion temporaire du forum"),
        ("contribution_restriction", "Restriction temporaire de participation"),
    ]

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="moderation_actions"
    )
    kind = models.CharField(max_length=32, choices=KIND_CHOICES)
    reason = models.TextField(max_length=1000)
    issued_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="issued_moderation_actions"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="revoked_moderation_actions",
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "kind", "expires_at"], name="staff_mod_user_kind_exp_idx"),
        ]

    def __str__(self):
        return f"{self.get_kind_display()} — {self.user.username}"

    def is_active(self, at=None):
        from django.utils import timezone

        at = at or timezone.now()
        return (
            self.kind != "warning"
            and self.revoked_at is None
            and (self.expires_at is None or self.expires_at > at)
        )


@receiver(pre_save, sender=ProblemSuggestion)
def remember_suggestion_status(sender, instance, **kwargs):
    if instance.pk:
        instance._previous_status = (
            sender.objects.filter(pk=instance.pk)
            .values_list("status", flat=True)
            .first()
        )
    else:
        instance._previous_status = None


@receiver(post_save, sender=ProblemSuggestion)
def create_problem_on_acceptance(sender, instance, created, **kwargs):
    if (
        not created
        and instance._previous_status == "pending"
        and instance.status == "accepted"
    ):
        from problems.models import Problem

        problem = Problem.objects.create(
            title=instance.title,
            short_description=instance.short_description,
            statement=instance.statement,
            author=instance.author,
            solution=instance.solution,
            category=instance.category,
            difficulty=instance.difficulty,
        )
        Notification.objects.create(
            user=instance.author,
            message=f"Votre suggestion de problème '{instance.title}' a été acceptée et ajoutée à la base de problèmes. Merci de votre contribution !",
            redirect_url=reverse("problems:problem_detail", kwargs={"pk": problem.pk}),
        )
    elif (
        not created
        and instance._previous_status == "pending"
        and instance.status == "rejected"
    ):
        Notification.objects.create(
            user=instance.author,
            message=f"Votre suggestion de problème '{instance.title}' a été rejetée.",
        )
