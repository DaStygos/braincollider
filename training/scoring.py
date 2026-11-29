from django.db.models import Sum, Value
from django.db.models.functions import Coalesce

from problems.models import Submission, submission_score_expression
from .models import ExerciseCompletion


def total_user_score(user):
    problem_score = Submission.objects.filter(user=user, is_correct=True).aggregate(
        total=Coalesce(Sum(submission_score_expression()), Value(0))
    )["total"]
    exercise_score = ExerciseCompletion.objects.filter(user=user).aggregate(
        total=Coalesce(Sum("points_awarded"), Value(0))
    )["total"]
    return problem_score + exercise_score
