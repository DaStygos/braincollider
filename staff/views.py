from io import BytesIO
from uuid import uuid4

from PIL import Image, ImageOps, UnidentifiedImageError
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.core.exceptions import PermissionDenied
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.http import JsonResponse
from django.db.models import Count, Q
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from datetime import timedelta
from django.contrib.contenttypes.models import ContentType
from notifications.utils import create_notification
from problems.models import Problem, Submission, SubmissionComment
from forum.models import Post, Topic
from groups.models import Group, GroupInvitation, GroupMembership
from notifications.forms import BroadcastNotificationForm
from notifications.models import Notification
from .forms import (
    ProblemSuggestionForm,
    StaffGroupForm,
    StaffInvitationForm,
    StaffMembershipForm,
    StaffNotificationForm,
    StaffPostForm,
    StaffProblemForm,
    StaffProfileForm,
    StaffSubmissionForm,
    StaffTagForm,
    StaffTopicForm,
    StaffUserForm,
    UserModerationActionForm,
)
from .models import ProblemSuggestion, UserModerationAction
from .moderation import contribution_restriction_message
from forum.models import Tag
from .forms import ContentReportForm, ReportReviewForm
from .models import ContentReport
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .permissions import (
    can_access_pending_submissions,
    can_modify_submission,
    can_view_submission,
    get_accessible_pending_submissions,
    get_pending_owner_response_rows,
    get_pending_review_rows,
    get_review_history_rows,
)
from core.rate_limits import rate_limit

MAX_STATEMENT_IMAGE_SIZE = 5 * 1024 * 1024
MAX_STATEMENT_IMAGE_PIXELS = 4096 * 4096
ALLOWED_STATEMENT_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


@staff_member_required
def dashboard(request):
    """Central entry point for staff workflows and operational queues."""
    return render(
        request,
        "staff/dashboard.html",
        {
            "pending_suggestions": ProblemSuggestion.objects.filter(status="pending").count(),
            "open_reports": ContentReport.objects.filter(
                status__in=["pending", "reviewing"]
            ).count(),
            "users_count": User.objects.count(),
            "problems_count": Problem.objects.count(),
            "topics_count": Topic.objects.count(),
            "posts_count": Post.objects.count(),
        },
    )


@staff_member_required
def user_management(request):
    search = request.GET.get("q", "").strip()[:100]
    users = User.objects.order_by("username")
    if search:
        users = users.filter(Q(username__icontains=search) | Q(email__icontains=search))
    return render(
        request,
        "staff/users.html",
        {"users": users[:100], "selected_search": search},
    )


@staff_member_required
def user_edit(request, user_id=None):
    instance = get_object_or_404(User, pk=user_id) if user_id else None
    if instance and (instance.is_staff or instance.is_superuser) and not request.user.is_superuser:
        raise PermissionDenied
    if instance and instance.pk == request.user.pk and request.method == "POST":
        # Staff can edit their own profile, but may not deactivate their own access.
        requested_active = request.POST.get("is_active")
        if requested_active not in {"on", "true", "1"}:
            messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
            return redirect("staff:user_management")
    user_form = StaffUserForm(
        request.POST or None,
        instance=instance,
        can_manage_staff=request.user.is_superuser,
    )
    profile_form = StaffProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=instance.profile if instance else None,
    )
    if request.method == "POST" and user_form.is_valid() and profile_form.is_valid():
        with transaction.atomic():
            account = user_form.save()
            if profile_form.instance.pk is None:
                profile_form.instance = account.profile
            profile = profile_form.save(commit=False)
            profile.user = account
            profile.save()
        messages.success(request, "Le compte a été enregistré.")
        return redirect("staff:user_management")
    return render(
        request,
        "staff/user_edit.html",
        {"user_form": user_form, "profile_form": profile_form, "account": instance},
    )


@staff_member_required
def user_moderation(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if target.pk == request.user.pk or (
        (target.is_staff or target.is_superuser) and not request.user.is_superuser
    ):
        raise PermissionDenied

    if request.method == "POST":
        revoke_id = request.POST.get("revoke_action")
        if revoke_id:
            action = get_object_or_404(
                UserModerationAction,
                pk=revoke_id,
                user=target,
                revoked_at__isnull=True,
            )
            if action.kind == "warning":
                messages.error(request, "Un avertissement reste dans l’historique.")
            else:
                action.revoked_at = timezone.now()
                action.revoked_by = request.user
                action.save(update_fields=["revoked_at", "revoked_by"])
                messages.success(request, "La restriction a été levée.")
            return redirect("staff:user_moderation", user_id=target.pk)

        form = UserModerationActionForm(request.POST)
        if form.is_valid():
            action = form.save(commit=False)
            action.user = target
            action.issued_by = request.user
            days = form.cleaned_data.get("duration_days")
            if days:
                action.expires_at = timezone.now() + timedelta(days=int(days))
            action.save()
            if action.kind == "warning":
                notice = f"Avertissement de l’équipe : {action.reason}"
            else:
                notice = (
                    f"L’équipe a appliqué une mesure à votre compte jusqu’au "
                    f"{action.expires_at:%d/%m/%Y à %H:%M} : {action.reason}"
                )
            create_notification(user=target, message=notice)
            messages.success(request, "La mesure de modération a été enregistrée.")
            return redirect("staff:user_moderation", user_id=target.pk)
    else:
        form = UserModerationActionForm()

    actions = target.moderation_actions.select_related("issued_by", "revoked_by")
    return render(request, "staff/user_moderation.html", {
        "target": target,
        "form": form,
        "actions": actions,
        "now": timezone.now(),
    })


@staff_member_required
def problem_list(request):
    query = request.GET.get("q", "").strip()[:100]
    problems = Problem.objects.select_related("author").order_by("title")
    if query:
        problems = problems.filter(Q(title__icontains=query) | Q(short_description__icontains=query))
    return render(request, "staff/problems.html", {"problems": problems[:100], "query": query})


@staff_member_required
def problem_edit(request, pk=None):
    instance = get_object_or_404(Problem, pk=pk) if pk else None
    form = StaffProblemForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        problem = form.save()
        messages.success(request, "Le problème a été enregistré.")
        return redirect("staff:problem_list")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Modifier le problème" if instance else "Créer un problème",
        "back_url": reverse("staff:problem_list"), "submit_label": "Enregistrer le problème",
        "problem_editor": True,
    })


@staff_member_required
def problem_delete(request, pk):
    problem = get_object_or_404(Problem, pk=pk)
    if request.method == "POST":
        problem.delete()
        messages.success(request, "Le problème a été supprimé.")
        return redirect("staff:problem_list")
    return render(request, "staff/confirm_delete.html", {
        "object_label": problem.title,
        "description": "La suppression effacera aussi les soumissions associées.",
        "back_url": reverse("staff:problem_list"),
    })


@staff_member_required
def submission_records(request):
    query = request.GET.get("q", "").strip()[:100]
    rows = Submission.objects.select_related("user", "problem").order_by("-submitted_at")
    if query:
        rows = rows.filter(Q(user__username__icontains=query) | Q(problem__title__icontains=query))
    return render(request, "staff/submissions.html", {"submissions": rows[:100], "query": query})


@staff_member_required
def submission_record_edit(request, pk):
    submission = get_object_or_404(Submission.objects.select_related("user", "problem"), pk=pk)
    if request.method != "POST":
        return render(request, "staff/submission_edit.html", {
            "submission": submission,
            "form": StaffSubmissionForm(instance=submission),
        })

    with transaction.atomic():
        submission = get_object_or_404(
            Submission.objects.select_for_update().select_related("user", "problem"),
            pk=pk,
        )
        form = StaffSubmissionForm(request.POST, instance=submission)
        if not form.is_valid():
            return render(request, "staff/submission_edit.html", {
                "submission": submission, "form": form,
            })
        was_correct = submission.is_correct is True
        old_status = submission.status
        updated = form.save(commit=False)
        is_correct = updated.is_correct is True
        if was_correct != is_correct:
            problem = Problem.objects.select_for_update().get(pk=submission.problem_id)
            problem.correct_submissions = max(
                0, problem.correct_submissions + (1 if is_correct else -1)
            )
            problem.save(update_fields=["correct_submissions"])
        if updated.status in {"accepted", "rejected"} and updated.reviewed_by_id is None:
            updated.reviewed_by = request.user
        updated.save()
        if old_status != updated.status:
            status_label = updated.get_status_display().lower()
            create_notification(
                user=updated.user,
                message=f"Le statut de votre soumission pour « {updated.problem.title} » a été mis à jour : {status_label}.",
                redirect_url=reverse("problems:problem_detail", kwargs={"pk": updated.problem_id}),
            )
        if was_correct != is_correct:
            updated.user.profile.record_score_if_changed()
    messages.success(request, "La soumission a été mise à jour.")
    return redirect("staff:submission_records")


FORUM_TOOLS = {
    "topics": (Topic, StaffTopicForm, "Sujets du forum"),
    "posts": (Post, StaffPostForm, "Réponses du forum"),
    "tags": (Tag, StaffTagForm, "Étiquettes du forum"),
}


@staff_member_required
def forum_tools(request):
    kind = request.GET.get("kind", "topics")
    if kind not in FORUM_TOOLS:
        kind = "topics"
    model, form_class, label = FORUM_TOOLS[kind]
    query = request.GET.get("q", "").strip()[:100]
    rows = model.objects.all()
    if kind == "topics":
        rows = rows.select_related("author").order_by("-updated_at")
        if query:
            rows = rows.filter(Q(title__icontains=query) | Q(author__username__icontains=query))
    elif kind == "posts":
        rows = rows.select_related("author", "topic").order_by("-created_at")
        if query:
            rows = rows.filter(Q(content__icontains=query) | Q(author__username__icontains=query) | Q(topic__title__icontains=query))
    else:
        rows = rows.order_by("name")
        if query:
            rows = rows.filter(Q(name__icontains=query) | Q(slug__icontains=query))
    return render(request, "staff/forum_tools.html", {
        "kind": kind, "label": label, "rows": rows[:100], "query": query,
    })


@staff_member_required
def forum_edit(request, kind, pk=None):
    if kind not in FORUM_TOOLS:
        raise PermissionDenied
    model, form_class, label = FORUM_TOOLS[kind]
    instance = get_object_or_404(model, pk=pk) if pk else None
    form = form_class(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, f"{label[:-1] if label.endswith('s') else label} enregistré.")
        return redirect(f"{reverse('staff:forum_tools')}?kind={kind}")
    return render(request, "staff/object_form.html", {
        "form": form, "title": f"Modifier · {label}" if instance else f"Créer · {label}",
        "back_url": f"{reverse('staff:forum_tools')}?kind={kind}", "submit_label": "Enregistrer",
    })


@staff_member_required
def forum_delete(request, kind, pk):
    if kind not in FORUM_TOOLS:
        raise PermissionDenied
    model, _, label = FORUM_TOOLS[kind]
    obj = get_object_or_404(model, pk=pk)
    back_url = f"{reverse('staff:forum_tools')}?kind={kind}"
    if request.method == "POST":
        obj.delete()
        messages.success(request, f"Élément supprimé de : {label}.")
        return redirect(back_url)
    return render(request, "staff/confirm_delete.html", {
        "object_label": str(obj), "description": "Cette action est définitive.",
        "back_url": back_url,
    })


@staff_member_required
def group_management(request):
    groups = (
        Group.objects.select_related("created_by")
        .annotate(member_count=Count("groupmembership"))
        .order_by("name")
    )
    return render(request, "staff/groups.html", {
        "groups": groups, "memberships": GroupMembership.objects.select_related("group", "user").order_by("group__name", "user__username")[:100],
        "invitations": GroupInvitation.objects.select_related("group", "invited_user", "invited_by").order_by("-created_at")[:100],
    })


@staff_member_required
def group_edit(request, group_id=None):
    instance = get_object_or_404(Group, pk=group_id) if group_id else None
    form = StaffGroupForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Le groupe a été enregistré.")
        return redirect("staff:group_management")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Modifier le groupe" if instance else "Créer un groupe",
        "back_url": reverse("staff:group_management"), "submit_label": "Enregistrer le groupe",
    })


@staff_member_required
def membership_edit(request, membership_id=None):
    instance = get_object_or_404(GroupMembership, pk=membership_id) if membership_id else None
    form = StaffMembershipForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "L’adhésion a été enregistrée.")
        return redirect("staff:group_management")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Modifier une adhésion" if instance else "Ajouter un membre",
        "back_url": reverse("staff:group_management"), "submit_label": "Enregistrer",
    })


@staff_member_required
def invitation_edit(request, invitation_id=None):
    instance = get_object_or_404(GroupInvitation, pk=invitation_id) if invitation_id else None
    form = StaffInvitationForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "L’invitation a été enregistrée.")
        return redirect("staff:group_management")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Modifier une invitation" if instance else "Créer une invitation",
        "back_url": reverse("staff:group_management"), "submit_label": "Enregistrer",
    })


@staff_member_required
def group_object_delete(request, kind, pk):
    models = {"group": Group, "membership": GroupMembership, "invitation": GroupInvitation}
    if kind not in models:
        raise PermissionDenied
    obj = get_object_or_404(models[kind], pk=pk)
    if request.method == "POST":
        obj.delete()
        messages.success(request, "L’élément a été supprimé.")
        return redirect("staff:group_management")
    return render(request, "staff/confirm_delete.html", {
        "object_label": str(obj), "description": "Cette action est définitive.",
        "back_url": reverse("staff:group_management"),
    })


@staff_member_required
def notification_management(request):
    query = request.GET.get("q", "").strip()[:100]
    notifications = Notification.objects.select_related("user").order_by("-created_at")
    if query:
        notifications = notifications.filter(Q(user__username__icontains=query) | Q(message__icontains=query))
    return render(request, "staff/notifications.html", {
        "notifications": notifications[:100], "query": query,
    })


@staff_member_required
def notification_edit(request, pk=None):
    instance = get_object_or_404(Notification, pk=pk) if pk else None
    form = StaffNotificationForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "La notification a été enregistrée.")
        return redirect("staff:notification_management")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Modifier la notification" if instance else "Créer une notification",
        "back_url": reverse("staff:notification_management"), "submit_label": "Enregistrer",
    })


@staff_member_required
def notification_broadcast(request):
    form = BroadcastNotificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        users = User.objects.all().only("pk")
        with transaction.atomic():
            Notification.objects.bulk_create([
                Notification(
                    user_id=account.pk,
                    message=form.cleaned_data["message"],
                    redirect_url=form.cleaned_data["redirect_url"],
                )
                for account in users
            ])
        messages.success(request, f"Notification envoyée à {users.count()} membres.")
        return redirect("staff:notification_management")
    return render(request, "staff/object_form.html", {
        "form": form, "title": "Envoyer un message à la communauté",
        "back_url": reverse("staff:notification_management"), "submit_label": "Envoyer à tous les membres",
    })


@staff_member_required
def notification_delete(request, pk):
    notification = get_object_or_404(Notification, pk=pk)
    if request.method == "POST":
        notification.delete()
        messages.success(request, "La notification a été supprimée.")
        return redirect("staff:notification_management")
    return render(request, "staff/confirm_delete.html", {
        "object_label": f"Notification de {notification.user.username}",
        "description": "Cette action est définitive.",
        "back_url": reverse("staff:notification_management"),
    })


REPORTABLE_MODELS = {"problem": Problem, "topic": Topic, "post": Post}


@rate_limit("content-report", limit=5, period=60 * 60, methods={"POST"})
def submit_report(request, target_type, object_id):
    model = REPORTABLE_MODELS.get(target_type)
    if model is None:
        raise PermissionDenied
    target = get_object_or_404(model, pk=object_id)
    if request.method == "POST":
        form = ContentReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.content_type = ContentType.objects.get_for_model(model)
            report.object_id = target.pk
            report.reporter = request.user if request.user.is_authenticated else None
            report.save()
            messages.success(request, "Merci. Votre signalement a été transmis à l’équipe.")
            return redirect(request.path)
    else:
        form = ContentReportForm()
    return render(request, "staff/report_form.html", {
        "form": form, "target": target, "target_type": target_type,
    })


@staff_member_required
def report_queue(request):
    status = request.GET.get("status", "pending")
    if status not in {"all", *dict(ContentReport.STATUS_CHOICES)}:
        status = "pending"
    reports = ContentReport.objects.select_related(
        "content_type", "reporter", "reviewed_by"
    ).order_by("-created_at")
    if status != "all":
        reports = reports.filter(status=status)
    return render(request, "staff/reports.html", {
        "reports": reports[:100], "selected_status": status,
        "status_choices": ContentReport.STATUS_CHOICES,
    })


@staff_member_required
def report_detail(request, pk):
    report = get_object_or_404(
        ContentReport.objects.select_related("content_type", "reporter", "reviewed_by"),
        pk=pk,
    )
    form = ReportReviewForm(request.POST or None, instance=report)
    target_url = None
    if report.target is not None:
        if isinstance(report.target, Problem):
            target_url = reverse("problems:problem_detail", kwargs={"pk": report.target.pk})
        elif isinstance(report.target, Topic):
            target_url = reverse("forum:topic_detail", kwargs={"topic_id": report.target.pk})
        elif isinstance(report.target, Post):
            target_url = (
                reverse("forum:topic_detail", kwargs={"topic_id": report.target.topic_id})
                + f"#post-{report.target.pk}"
            )
    if request.method == "POST" and form.is_valid():
        reviewed = form.save(commit=False)
        reviewed.reviewed_by = request.user
        if reviewed.status in {"resolved", "dismissed"}:
            from django.utils import timezone

            reviewed.reviewed_at = timezone.now()
        else:
            reviewed.reviewed_at = None
        reviewed.save()
        messages.success(request, "Le signalement a été mis à jour.")
        return redirect("staff:report_detail", pk=reviewed.pk)
    return render(request, "staff/report_detail.html", {
        "report": report, "form": form, "target_url": target_url,
    })


@staff_member_required
@require_POST
def toggle_user_active(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if target.pk == request.user.pk:
        messages.error(request, "Vous ne pouvez pas modifier votre propre accès.")
    elif target.is_staff or target.is_superuser:
        messages.error(
            request, "Les comptes de l’équipe ne peuvent pas être suspendus ici."
        )
    else:
        target.is_active = not target.is_active
        target.save(update_fields=["is_active"])
        messages.success(
            request,
            f"Le compte {target.username} est maintenant {'actif' if target.is_active else 'suspendu'}.",
        )
    return redirect("staff:user_management")


@staff_member_required
def suggestion_queue(request):
    suggestions = (
        ProblemSuggestion.objects.filter(status="pending")
        .select_related("author")
        .order_by("suggested_at")
    )
    return render(request, "staff/suggestions.html", {"suggestions": suggestions})


@staff_member_required
def suggestion_detail(request, pk):
    suggestion = get_object_or_404(
        ProblemSuggestion.objects.select_related("author"), pk=pk
    )
    if request.method == "POST":
        decision = request.POST.get("decision")
        if decision not in {"accepted", "rejected"}:
            messages.error(request, "Choisissez une décision valide.")
        else:
            with transaction.atomic():
                suggestion = get_object_or_404(
                    ProblemSuggestion.objects.select_for_update(), pk=pk
                )
                if suggestion.status != "pending":
                    messages.info(request, "Cette suggestion a déjà été traitée.")
                else:
                    suggestion.status = decision
                    suggestion.save(update_fields=["status"])
                    messages.success(
                        request,
                        "Suggestion acceptée et publiée."
                        if decision == "accepted"
                        else "Suggestion rejetée.",
                    )
        return redirect("staff:suggestion_queue")
    return render(request, "staff/suggestion_detail.html", {"suggestion": suggestion})


@login_required
@require_POST
@rate_limit("problem-image-upload", limit=20, period=60 * 60)
def upload_statement_image(request):
    image_file = request.FILES.get("image")
    if image_file is None:
        return JsonResponse({"error": "Sélectionnez une image."}, status=400)
    if image_file.size > MAX_STATEMENT_IMAGE_SIZE:
        return JsonResponse({"error": "L’image ne doit pas dépasser 5 Mo."}, status=413)

    try:
        with Image.open(image_file) as uploaded_image:
            if uploaded_image.format not in ALLOWED_STATEMENT_IMAGE_FORMATS:
                return JsonResponse(
                    {"error": "Utilisez une image PNG, JPEG ou WebP."}, status=400
                )
            if (
                uploaded_image.width * uploaded_image.height
                > MAX_STATEMENT_IMAGE_PIXELS
            ):
                return JsonResponse(
                    {"error": "L’image ne doit pas dépasser 4096 × 4096 pixels."},
                    status=400,
                )

            image = ImageOps.exif_transpose(uploaded_image)
            image = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            output = BytesIO()
            image.save(output, format="WEBP", quality=88, method=6)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, ValueError):
        return JsonResponse(
            {"error": "Le fichier sélectionné n’est pas valide."}, status=400
        )

    image_path = default_storage.save(
        f"problem_statement_images/{uuid4().hex}.webp",
        ContentFile(output.getvalue()),
    )
    return JsonResponse({"url": default_storage.url(image_path)})


@login_required
def pending_submissions(request):
    if not can_access_pending_submissions(request.user):
        raise PermissionDenied
    rows = get_pending_review_rows(request.user)
    owner_response_rows = get_pending_owner_response_rows(request.user)
    search = request.GET.get("q", "").strip()
    if search:
        search_casefolded = search.casefold()
        rows = [
            row
            for row in rows
            if search_casefolded in row["submission"].user.username.casefold()
            or search_casefolded in row["submission"].problem.title.casefold()
        ]
        owner_response_rows = [
            row
            for row in owner_response_rows
            if search_casefolded in row["submission"].user.username.casefold()
            or search_casefolded in row["submission"].problem.title.casefold()
        ]

    history_rows = get_review_history_rows(request.user)
    if search:
        history_rows = [
            row
            for row in history_rows
            if search_casefolded in row["submission"].user.username.casefold()
            or search_casefolded in row["submission"].problem.title.casefold()
        ]

    return render(
        request,
        "staff/pending_submissions.html",
        {
            "rows": rows,
            "owner_response_rows": owner_response_rows,
            "history_rows": history_rows,
            "selected_search": search,
        },
    )


@login_required
def submission_detail(request, pk):
    submission = get_object_or_404(Submission, pk=pk)
    if not can_view_submission(request.user, submission):
        raise PermissionDenied

    if request.method == "POST":
        if not can_modify_submission(request.user, submission):
            raise PermissionDenied

        # Unified composer: handle reviewer comment (content) and optional decision
        content = request.POST.get("content", "").strip()
        decision = request.POST.get("decision")

        # If reviewer added content, store it as a SubmissionComment
        comment_obj = None
        # If reviewer provided content but no explicit decision, treat it as a clarification request
        if content and not decision:
            decision = "clarify"

        if content:
            comment_obj = SubmissionComment.objects.create(
                submission=submission,
                author=request.user,
                text=content,
                is_reviewer=True,
            )

            # notify the submission owner about the new comment
            create_notification(
                user=submission.user,
                message=(
                    f"Le correcteur a ajouté un commentaire à votre soumission pour '{submission.problem.title}'."
                ),
                redirect_url=reverse(
                    "problems:problem_detail", kwargs={"pk": submission.problem.pk}
                ),
            )

        # If a decision was made, process it
        if decision:
            if decision == "correct":
                if submission.is_correct is None:
                    submission.problem.correct_submissions += 1
                    submission.problem.save()
                submission.is_correct = True
                submission.status = "accepted"
            elif decision == "clarify":
                # Request clarifications from the submission owner
                submission.is_correct = None
                submission.status = "clarification"
            elif decision == "incorrect":
                submission.is_correct = False
                submission.status = "rejected"

            submission.reviewed_by = request.user
            submission.save()
            if decision == "correct":
                submission.user.profile.record_score_if_changed()

            # Notify user with optional comment included
            if decision == "clarify":
                notif_msg = f"Le correcteur a demandé des précisions pour votre soumission au problème '{submission.problem.title}'."
                if comment_obj:
                    notif_msg += f" Précision demandée: {comment_obj.text}"
            else:
                notif_msg = f"Votre soumission pour le problème '{submission.problem.title}' a été évaluée. "
                if submission.status == "accepted":
                    notif_msg += "Elle a été marquée comme correcte."
                elif submission.status == "rejected":
                    notif_msg += "Elle a été marquée comme incorrecte."

                if comment_obj:
                    notif_msg += f" Commentaire du correcteur: {comment_obj.text}"

            create_notification(
                user=submission.user,
                message=notif_msg,
                redirect_url=reverse(
                    "problems:problem_detail", kwargs={"pk": submission.problem.pk}
                ),
            )

            # After making a decision, navigate the reviewer to the next
            # accessible pending submission in chronological order. If none,
            # return to the pending submissions list.
            accessible = get_accessible_pending_submissions(request.user).order_by(
                "submitted_at", "pk"
            )
            next_submission = accessible.filter(
                Q(submitted_at__gt=submission.submitted_at)
                | Q(submitted_at=submission.submitted_at, pk__gt=submission.pk)
            ).first()

            if next_submission:
                return redirect("staff:submission_detail", pk=next_submission.pk)
            return redirect("reviews:pending_submissions")

        # If no decision, return to the submission detail so the reviewer can continue the discussion
        return redirect("staff:submission_detail", pk=submission.pk)

    return render(
        request,
        "staff/submission_detail.html",
        {
            "submission": submission,
            "can_modify_submission": can_modify_submission(request.user, submission),
        },
    )


@login_required
@rate_limit("problem-suggestion", limit=5, period=60 * 60, methods={"POST"})
def suggest_problem(request):
    restriction = contribution_restriction_message(request.user)
    if restriction:
        messages.error(request, restriction)
        return redirect("problems:index")
    if request.method == "POST":
        form = ProblemSuggestionForm(request.POST, user=request.user)
        if form.is_valid():
            suggestion = form.save()
            create_notification(
                user=suggestion.author,
                message=(
                    f"Merci pour votre suggestion de problème '{suggestion.title}'. "
                    "Elle sera examinée par notre équipe."
                ),
            )
            return redirect("problems:index")
    else:
        form = ProblemSuggestionForm(user=request.user)

    return render(request, "staff/suggest_problem.html", {"form": form})
