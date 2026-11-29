from django.shortcuts import render
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count, F, OuterRef, Q, Subquery, Sum, Value
from django.db.models.functions import Coalesce

from core.rate_limits import rate_limit
from problems.models import submission_score_expression
from training.models import ExerciseCompletion


@rate_limit("leaderboard", limit=30, period=60)
def leaderboard(request):
    users = (
        User.objects.filter(
            profile__allow_leaderboard_display=True,
        )
        .annotate(
            exercise_score=Coalesce(
                Subquery(
                    ExerciseCompletion.objects.filter(user_id=OuterRef("pk"))
                    .values("user_id").annotate(total=Sum("points_awarded")).values("total")[:1]
                ),
                Value(0),
            ),
            exercise_solved=Coalesce(
                Subquery(
                    ExerciseCompletion.objects.filter(user_id=OuterRef("pk"))
                    .values("user_id").annotate(total=Count("pk")).values("total")[:1]
                ),
                Value(0),
            ),
        )
        .annotate(
            problem_score=Coalesce(
                Sum(
                    submission_score_expression("submission__"),
                    filter=Q(submission__is_correct=True),
                ),
                Value(0),
            ),
            solved_problems=Count("submission", filter=Q(submission__is_correct=True), distinct=True),
        )
        .annotate(total_score=F("problem_score") + F("exercise_score"), solved_count=F("solved_problems") + F("exercise_solved"))
        .filter(total_score__gt=0)
        .order_by("-total_score", "username")
    )
    page_obj = Paginator(users, 100).get_page(request.GET.get("page"))
    leaderboard_data = [
        {
            "user": user,
            "total_score": user.total_score,
            "solved_count": user.solved_count,
        }
        for user in page_obj.object_list
    ]

    return render(
        request,
        "leaderboard/leaderboard.html",
        {
            "leaderboard": leaderboard_data,
            "page_obj": page_obj,
        },
    )
