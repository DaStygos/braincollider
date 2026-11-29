# accounts/models.py
from django.db import models
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce
from django.contrib.auth.models import User
from django.templatetags.static import static
from django.utils import timezone


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    previous_scores = models.JSONField(default=list, blank=True)
    accepted_terms = models.BooleanField(default=False)
    allow_leaderboard_display = models.BooleanField(default=False)
    age_confirmation = models.BooleanField(default=False)

    def get_avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return static("/images/default_avatar.png")

    def get_submissions(self):
        return self.user.submission_set.all()

    def get_total_score(self):
        from problems.models import Submission, submission_score_expression
        from training.models import ExerciseCompletion

        problem_score = Submission.objects.filter(user=self.user, is_correct=True).aggregate(
            score=Coalesce(Sum(submission_score_expression()), Value(0))
        )["score"]
        exercise_score = ExerciseCompletion.objects.filter(user=self.user).aggregate(
            score=Coalesce(Sum("points_awarded"), Value(0))
        )["score"]
        return problem_score + exercise_score

    def record_score_if_changed(self):
        score = self.get_total_score()
        if not self.previous_scores or self.previous_scores[-1][0] != score:
            self.previous_scores.append((score, timezone.now().isoformat()))
            self.save(update_fields=["previous_scores"])
        return score

    def get_unread_notifications_count(self):
        return self.user.notification_set.filter(read=False).count()

    def __str__(self):
        return self.user.username
