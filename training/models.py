from datetime import timedelta

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone


class Chapter(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    summary = models.CharField(max_length=300, blank=True)
    content = models.TextField(blank=True)
    category = models.CharField(max_length=20, blank=True)
    position = models.PositiveIntegerField(default=0)
    prerequisites = models.ManyToManyField(
        "self", blank=True, symmetrical=False, related_name="unlocked_chapters"
    )
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["position", "title"]

    def __str__(self):
        return self.title

class Exercise(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="exercises")
    title = models.CharField(max_length=180)
    statement = models.TextField()
    expected_answer = models.CharField(max_length=500)
    accepted_answers = models.TextField(
        blank=True,
        help_text="Réponses alternatives acceptées, une par ligne.",
    )
    explanation = models.TextField(blank=True)
    points = models.PositiveSmallIntegerField(default=5)
    position = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["position", "pk"]

    def __str__(self):
        return f"{self.chapter}: {self.title}"


class ExerciseAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="exercise_attempts")
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="attempts")
    answer = models.CharField(max_length=1000)
    is_correct = models.BooleanField(default=False)
    points_awarded = models.PositiveSmallIntegerField(default=0)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-attempted_at", "-pk"]


class ExerciseCompletion(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="exercise_completions")
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE, related_name="completions")
    points_awarded = models.PositiveSmallIntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["user", "exercise"], name="unique_exercise_completion_per_user"
        )]


class Contest(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    problems = models.ManyToManyField("problems.Problem", related_name="contests", blank=True)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()
    minimum_score = models.PositiveIntegerField(default=0)
    results_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-starts_at", "title"]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "La date de fin doit suivre la date de début."})

    @property
    def is_open(self):
        now = timezone.now()
        return self.starts_at <= now < self.ends_at

    @property
    def is_finished(self):
        return timezone.now() >= self.ends_at


class ContestSubmission(models.Model):
    STATUS_CHOICES = [
        ("pending", "À corriger"),
        ("reviewed", "Corrigée"),
    ]
    contest = models.ForeignKey(Contest, on_delete=models.CASCADE, related_name="submissions")
    problem = models.ForeignKey("problems.Problem", on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="contest_submissions")
    answer = models.TextField()
    correction = models.TextField(blank=True)
    score = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default="pending")
    submitted_at = models.DateTimeField(auto_now=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="reviewed_contest_submissions"
    )

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["contest", "problem", "user"], name="unique_contest_problem_submission"
        )]
        ordering = ["-score", "submitted_at"]


class VirtualTest(models.Model):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    exercises = models.ManyToManyField(Exercise, related_name="virtual_tests", blank=True)
    duration_minutes = models.PositiveSmallIntegerField(default=60, validators=[MinValueValidator(1)])
    prerequisites = models.ManyToManyField(Chapter, blank=True, related_name="unlocked_virtual_tests")
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class VirtualTestAttempt(models.Model):
    test = models.ForeignKey(VirtualTest, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="virtual_test_attempts")
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)

    @property
    def expires_at(self):
        return self.started_at + timedelta(minutes=self.test.duration_minutes)

    @property
    def is_expired(self):
        return timezone.now() >= self.expires_at

    @property
    def is_finished(self):
        return self.completed_at is not None or self.is_expired


class VirtualTestAnswer(models.Model):
    attempt = models.ForeignKey(VirtualTestAttempt, on_delete=models.CASCADE, related_name="answers")
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    answer = models.CharField(max_length=1000, blank=True)
    is_correct = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["attempt", "exercise"], name="unique_answer_per_virtual_test_exercise"
        )]
