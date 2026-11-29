import re
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.rate_limits import rate_limit
from problems.models import Problem, Submission
from staff.moderation import contribution_restriction_message
from .forms import ContestReviewForm, ContestSubmissionForm, ExerciseAnswerForm
from .models import (
    Chapter,
    Contest,
    ContestSubmission,
    ExerciseCompletion,
    Exercise,
    ExerciseAttempt,
    VirtualTest,
    VirtualTestAnswer,
    VirtualTestAttempt,
)
from .scoring import total_user_score


def _normalize_answer(answer):
    return re.sub(r"\s+", " ", answer.strip()).casefold()


def _answer_is_correct(exercise, answer):
    accepted = [exercise.expected_answer, *exercise.accepted_answers.splitlines()]
    return _normalize_answer(answer) in {_normalize_answer(value) for value in accepted if value.strip()}


def _accessible_chapter_ids(user):
    chapters = list(Chapter.objects.filter(is_published=True).prefetch_related("prerequisites"))
    all_chapter_ids = [chapter.pk for chapter in chapters]
    exercise_ids_by_chapter = {chapter_id: set() for chapter_id in all_chapter_ids}
    for chapter_id, exercise_id in Exercise.objects.filter(
        chapter_id__in=all_chapter_ids, is_published=True
    ).values_list("chapter_id", "pk"):
        exercise_ids_by_chapter[chapter_id].add(exercise_id)
    completed = set()
    if user.is_authenticated:
        solved_ids = set(ExerciseCompletion.objects.filter(
            user=user, exercise_id__in=[id for ids in exercise_ids_by_chapter.values() for id in ids]
        ).values_list("exercise_id", flat=True))
        for chapter in chapters:
            ids = exercise_ids_by_chapter[chapter.pk]
            if ids and ids.issubset(solved_ids):
                completed.add(chapter.pk)
    accessible = set()
    for chapter in chapters:
        required_chapters = list(chapter.prerequisites.all())
        required = {item.pk for item in required_chapters if item.is_published}
        if all(item.is_published for item in required_chapters) and required.issubset(completed):
            accessible.add(chapter.pk)
    return accessible, completed


def chapter_list(request):
    accessible, completed = _accessible_chapter_ids(request.user)
    chapters = Chapter.objects.filter(is_published=True).prefetch_related("prerequisites")
    exercise_totals = dict(Exercise.objects.filter(chapter__in=chapters, is_published=True)
        .values_list("chapter_id").annotate(total=Count("pk")))
    solved_totals = {}
    if request.user.is_authenticated:
        solved_totals = dict(ExerciseCompletion.objects.filter(
            user=request.user, exercise__chapter__in=chapters, exercise__is_published=True
        ).values_list("exercise__chapter_id").annotate(total=Count("pk")))
    rows = []
    for chapter in chapters:
        total = exercise_totals.get(chapter.pk, 0)
        solved = solved_totals.get(chapter.pk, 0)
        rows.append({
            "chapter": chapter,
            "available": chapter.pk in accessible,
            "completed": chapter.pk in completed,
            "solved": solved,
            "total": total,
            "prerequisites": [item for item in chapter.prerequisites.all() if item.is_published],
        })
    return render(request, "training/chapter_list.html", {"chapter_rows": rows})


def chapter_detail(request, slug):
    chapter = get_object_or_404(Chapter, slug=slug, is_published=True)
    accessible, completed = _accessible_chapter_ids(request.user)
    if chapter.pk not in accessible:
        if not request.user.is_authenticated:
            messages.info(request, "Connectez-vous et terminez les chapitres prérequis pour accéder à ce contenu.")
        else:
            messages.info(request, "Terminez d’abord les chapitres prérequis pour débloquer ce contenu.")
        return redirect("training:chapters")
    exercises = chapter.exercises.filter(is_published=True)
    completion_points = {}
    if request.user.is_authenticated:
        completion_points = dict(ExerciseCompletion.objects.filter(
            user=request.user, exercise__in=exercises
        ).values_list("exercise_id", "points_awarded"))
    return render(request, "training/chapter_detail.html", {
        "chapter": chapter,
        "exercises": exercises,
        "solved_ids": set(completion_points),
        "completion_points": completion_points,
        "completed": chapter.pk in completed,
    })


@login_required
@rate_limit("exercise-answer", limit=90, period=60 * 60, methods={"POST"})
@require_POST
def submit_exercise_answer(request, exercise_id):
    exercise = get_object_or_404(Exercise.objects.select_related("chapter"), pk=exercise_id, is_published=True, chapter__is_published=True)
    accessible, _ = _accessible_chapter_ids(request.user)
    if exercise.chapter_id not in accessible:
        raise PermissionDenied
    restriction = contribution_restriction_message(request.user)
    if restriction:
        messages.error(request, restriction)
        return redirect("training:chapter_detail", slug=exercise.chapter.slug)
    form = ExerciseAnswerForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Saisissez une réponse valide.")
        return redirect("training:chapter_detail", slug=exercise.chapter.slug)
    answer = form.cleaned_data["answer"]
    correct = _answer_is_correct(exercise, answer)
    with transaction.atomic():
        completion_created = False
        if correct:
            _, completion_created = ExerciseCompletion.objects.get_or_create(
                user=request.user,
                exercise=exercise,
                defaults={"points_awarded": exercise.points},
            )
        ExerciseAttempt.objects.create(
            user=request.user,
            exercise=exercise,
            answer=answer,
            is_correct=correct,
            points_awarded=exercise.points if completion_created else 0,
        )
    if correct:
        messages.success(request, "Bonne réponse !" + (" Les points sont ajoutés à votre progression." if completion_created else " Cet exercice était déjà validé."))
    else:
        messages.warning(request, "Ce n’est pas encore la bonne réponse. Vous pouvez réessayer.")
    return redirect("training:chapter_detail", slug=exercise.chapter.slug)


def contest_list(request):
    contests = Contest.objects.prefetch_related("problems").all()
    now = timezone.now()
    return render(request, "training/contest_list.html", {
        "contests": contests,
        "now": now,
        "user_score": total_user_score(request.user) if request.user.is_authenticated else 0,
    })


def contest_detail(request, slug):
    contest = get_object_or_404(Contest.objects.prefetch_related("problems"), slug=slug)
    submissions = {}
    if request.user.is_authenticated:
        submissions = {
            item.problem_id: item for item in contest.submissions.filter(user=request.user)
        }
    show_ranking = contest.results_published and contest.is_finished
    ranking = []
    public_solutions = {}
    if show_ranking:
        ranking = list(contest.submissions.filter(status="reviewed").values(
            "user_id", "user__username"
        ).annotate(total=Sum("score"), solved=Count("id", filter=Q(score=7))).order_by("-total", "user__username"))
        for solution in contest.submissions.filter(status="reviewed", score=7).select_related("user", "problem"):
            public_solutions.setdefault(solution.problem_id, []).append(solution)
    return render(request, "training/contest_detail.html", {
        "contest": contest,
        "submissions": submissions,
        "can_participate": request.user.is_authenticated and total_user_score(request.user) >= contest.minimum_score,
        "ranking": ranking,
        "show_ranking": show_ranking,
        "public_solutions": public_solutions,
    })


@login_required
@rate_limit("contest-submission", limit=30, period=60 * 60, methods={"POST"})
@require_POST
def submit_contest_solution(request, slug, problem_id):
    contest = get_object_or_404(Contest, slug=slug)
    problem = get_object_or_404(contest.problems, pk=problem_id)
    if not contest.is_open:
        messages.error(request, "Les soumissions de ce concours ne sont pas ouvertes.")
        return redirect("training:contest_detail", slug=slug)
    restriction = contribution_restriction_message(request.user)
    if restriction:
        messages.error(request, restriction)
        return redirect("training:contest_detail", slug=slug)
    if total_user_score(request.user) < contest.minimum_score:
        raise PermissionDenied("Votre score ne permet pas encore de participer à ce concours.")
    form = ContestSubmissionForm(request.POST)
    if form.is_valid():
        ContestSubmission.objects.update_or_create(
            contest=contest, problem=problem, user=request.user,
            defaults={"answer": form.cleaned_data["answer"], "status": "pending", "score": 0, "correction": "", "reviewed_at": None, "reviewed_by": None},
        )
        messages.success(request, "Votre solution a été enregistrée pour correction.")
    else:
        messages.error(request, "La solution doit contenir entre 20 et 20 000 caractères.")
    return redirect("training:contest_detail", slug=slug)


def virtual_test_list(request):
    _, completed = _accessible_chapter_ids(request.user)
    tests = VirtualTest.objects.filter(is_published=True).prefetch_related("exercises", "prerequisites")
    return render(request, "training/virtual_test_list.html", {
        "tests": [
            test for test in tests
            if all(chapter.is_published and chapter.pk in completed for chapter in test.prerequisites.all())
        ],
    })


@login_required
@rate_limit("virtual-test-start", limit=5, period=60 * 60, methods={"POST"})
@require_POST
def start_virtual_test(request, slug):
    test = get_object_or_404(VirtualTest, slug=slug, is_published=True)
    _, completed = _accessible_chapter_ids(request.user)
    required = set(test.prerequisites.filter(is_published=True).values_list("id", flat=True))
    if not required.issubset(completed) or test.prerequisites.filter(is_published=False).exists():
        raise PermissionDenied("Terminez d’abord les prérequis de ce test virtuel.")
    if not test.exercises.filter(is_published=True).exists():
        messages.error(request, "Ce test ne contient pas encore d’exercices.")
        return redirect("training:virtual_tests")
    attempt = VirtualTestAttempt.objects.create(test=test, user=request.user)
    return redirect("training:virtual_test_attempt", attempt_id=attempt.pk)


@login_required
@rate_limit("virtual-test-answer", limit=240, period=60 * 60, methods={"POST"})
def virtual_test_attempt(request, attempt_id):
    attempt = get_object_or_404(
        VirtualTestAttempt.objects.select_related("test").prefetch_related("test__exercises", "answers"),
        pk=attempt_id,
        user=request.user,
    )
    if request.method == "POST":
        if request.POST.get("finish") == "1":
            if attempt.completed_at is None:
                attempt.completed_at = timezone.now()
                attempt.save(update_fields=["completed_at"])
            return redirect("training:virtual_test_attempt", attempt_id=attempt.pk)
        if attempt.is_finished:
            messages.error(request, "Le temps de ce test est écoulé.")
            return redirect("training:virtual_test_attempt", attempt_id=attempt.pk)
        exercise_id = request.POST.get("exercise_id", "")
        exercise = get_object_or_404(attempt.test.exercises.filter(is_published=True), pk=exercise_id)
        form = ExerciseAnswerForm(request.POST)
        if form.is_valid():
            answer = form.cleaned_data["answer"]
            VirtualTestAnswer.objects.update_or_create(
                attempt=attempt,
                exercise=exercise,
                defaults={"answer": answer, "is_correct": _answer_is_correct(exercise, answer)},
            )
        return redirect("training:virtual_test_attempt", attempt_id=attempt.pk)
    answers = {item.exercise_id: item for item in attempt.answers.all()}
    return render(request, "training/virtual_test_attempt.html", {
        "attempt": attempt,
        "exercises": attempt.test.exercises.filter(is_published=True),
        "answers": answers,
        "remaining_seconds": max(0, int((attempt.expires_at - timezone.now()).total_seconds())),
    })


@login_required
def contest_review_queue(request):
    if not request.user.is_staff:
        raise PermissionDenied
    submissions = ContestSubmission.objects.filter(status="pending").select_related("contest", "problem", "user")
    return render(request, "training/contest_review_queue.html", {"submissions": submissions})


@login_required
@rate_limit("contest-review", limit=120, period=60 * 60, methods={"POST"})
@require_POST
def review_contest_submission(request, submission_id):
    if not request.user.is_staff:
        raise PermissionDenied
    submission = get_object_or_404(ContestSubmission.objects.select_related("contest"), pk=submission_id, status="pending")
    form = ContestReviewForm(request.POST)
    if form.is_valid() and submission.contest.is_finished:
        submission.score = form.cleaned_data["score"]
        submission.correction = form.cleaned_data["correction"]
        submission.status = "reviewed"
        submission.reviewed_at = timezone.now()
        submission.reviewed_by = request.user
        submission.save(update_fields=["score", "correction", "status", "reviewed_at", "reviewed_by"])
        messages.success(request, "La soumission a été corrigée.")
    else:
        messages.error(request, "La correction est invalide ou le concours est encore en cours.")
    return redirect("training:contest_review_queue")


def archived_problem_solutions(request, problem_id):
    problem = get_object_or_404(Problem, pk=problem_id, is_archived=True)
    _, completed = _accessible_chapter_ids(request.user)
    if problem.prerequisites.filter(is_published=False).exists() or not set(problem.prerequisites.filter(is_published=True).values_list("id", flat=True)).issubset(completed):
        raise Http404
    solutions = Submission.objects.filter(problem=problem, is_correct=True).select_related("user").prefetch_related("comments")
    return render(request, "training/archived_solutions.html", {"problem": problem, "solutions": solutions})
