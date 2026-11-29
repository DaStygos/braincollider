from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Count, Q, Sum
from django.db.models.functions import Coalesce, TruncDate
from django.shortcuts import render
from django.utils import timezone

from core.rate_limits import rate_limit
from problems.models import (
    CATEGORY_CHOICES,
    Problem,
    Submission,
    SubmissionComment,
    submission_score_expression,
)
from training.models import ExerciseCompletion


def _daily_series(start_date, days, rows, value_key):
    values_by_day = {row["day"]: row[value_key] for row in rows}
    return [
        values_by_day.get(start_date + timedelta(days=offset), 0)
        for offset in range(days)
    ]


@rate_limit("stats", limit=30, period=60)
def dashboard(request):
    today = timezone.localdate()
    days = 30
    start_date = today - timedelta(days=days - 1)
    day_range = [start_date + timedelta(days=offset) for offset in range(days)]

    total_users = User.objects.count()
    active_users = User.objects.filter(
        Q(submission__isnull=False) | Q(exercise_completions__isnull=False)
    ).distinct().count()
    new_users_30d = User.objects.filter(date_joined__date__gte=start_date).count()

    total_problems = Problem.objects.count()
    total_submissions = Submission.objects.count()
    accepted_filter = Q(status="accepted") | Q(is_correct=True)
    correct_submissions = Submission.objects.filter(accepted_filter).count()
    pending_submissions = Submission.objects.filter(
        status="pending",
        is_correct__isnull=True,
    ).count()
    reviewed_submissions = Submission.objects.filter(
        Q(status__in=["accepted", "rejected"]) | Q(is_correct__isnull=False),
    ).count()

    total_points = Submission.objects.filter(accepted_filter).aggregate(
        total=Coalesce(Sum(submission_score_expression()), 0)
    )["total"]
    total_points += ExerciseCompletion.objects.aggregate(
        total=Coalesce(Sum("points_awarded"), 0)
    )["total"]

    top_problems = list(
        Problem.objects.annotate(
            solved_count=Count(
                "submission",
                filter=Q(submission__status="accepted")
                | Q(submission__is_correct=True),
            ),
        )
        .filter(solved_count__gt=0)
        .order_by("-solved_count", "title")[:5]
    )

    comments = SubmissionComment.objects.count()

    for problem in top_problems:
        problem.total_points = problem.solved_count * problem.get_score()

    points_rows = list(
        Submission.objects.filter(accepted_filter, submitted_at__date__gte=start_date)
        .annotate(day=TruncDate("submitted_at"))
        .values("day")
        .annotate(points=Sum(submission_score_expression()), count=Count("id"))
        .order_by("day")
    )
    corrections_rows = list(
        Submission.objects.filter(
            status__in=["accepted", "rejected"], submitted_at__date__gte=start_date
        )
        .annotate(day=TruncDate("submitted_at"))
        .values("day")
        .annotate(count=Count("id"))
        .order_by("day")
    )

    category_rows = list(
        Submission.objects.filter(accepted_filter)
        .values("problem__category")
        .annotate(count=Count("id"), points=Sum(submission_score_expression()))
        .order_by("-points", "problem__category")
    )

    category_labels = dict(CATEGORY_CHOICES)

    activity_labels = [day.strftime("%d/%m") for day in day_range]
    activity_points = _daily_series(start_date, days, points_rows, "points")
    activity_corrections = _daily_series(start_date, days, corrections_rows, "count")

    return render(
        request,
        "stats/dashboard.html",
        {
            "total_users": total_users,
            "active_users": active_users,
            "new_users_30d": new_users_30d,
            "total_problems": total_problems,
            "total_submissions": total_submissions,
            "correct_submissions": correct_submissions,
            "pending_submissions": pending_submissions,
            "reviewed_submissions": reviewed_submissions,
            "total_points": total_points,
            "success_rate": (
                round((correct_submissions / reviewed_submissions) * 100, 1)
                if reviewed_submissions
                else 0
            ),
            "average_points_per_user": (
                round(total_points / active_users, 1) if active_users else 0
            ),
            "activity_labels": activity_labels,
            "activity_points": activity_points,
            "activity_series": list(zip(activity_labels, activity_points)),
            "activity_corrections": activity_corrections,
            "top_problems": top_problems,
            "category_rows": [
                {
                    "label": category_labels.get(
                        row["problem__category"], row["problem__category"]
                    ),
                    "count": row["count"],
                    "points": row["points"],
                }
                for row in category_rows
            ],
            "comments": comments,
        },
    )
