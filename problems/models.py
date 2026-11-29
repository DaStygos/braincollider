from django.db import models
from django.db.models import Case, IntegerField, Value, When
from django.contrib.auth.models import User

CATEGORY_CHOICES = [
    ("meca", "Mécanique"),
    ("opt", "Optique"),
    ("ond", "Ondes"),
    ("thermo", "Thermodynamique"),
    ("elec", "Électromagnétisme"),
    ("autre", "Autre"),
]

DIFFICULTY_CHOICES = [
    (1, "1 sur 5"),
    (2, "2 sur 5"),
    (3, "3 sur 5"),
    (4, "4 sur 5"),
    (5, "5 sur 5"),
]

BAREME = {
    1: 100,
    2: 300,
    3: 500,
    4: 750,
    5: 1000,
}


def submission_score_expression(prefix=""):
    """Build the ORM expression used to score a correct submission."""
    difficulty_lookup = f"{prefix}problem__difficulty"
    return Case(
        *[
            When(**{difficulty_lookup: difficulty}, then=Value(points))
            for difficulty, points in BAREME.items()
        ],
        default=Value(0),
        output_field=IntegerField(),
    )


class Problem(models.Model):
    title = models.CharField(max_length=200)
    updated_at = models.DateTimeField(auto_now=True)
    short_description = models.CharField(max_length=300, blank=True)
    statement = models.TextField()
    author = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="authored_problems",
    )
    category = models.CharField(
        max_length=10, choices=CATEGORY_CHOICES, default="autre"
    )
    solution = models.TextField()
    difficulty = models.PositiveSmallIntegerField(choices=DIFFICULTY_CHOICES, default=1)
    total_submissions = models.PositiveIntegerField(default=0)
    correct_submissions = models.PositiveIntegerField(default=0)
    prerequisites = models.ManyToManyField(
        "training.Chapter",
        blank=True,
        related_name="unlocked_problems",
        db_table="problems_problem_chapter_prerequisites",
    )
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return self.title

    def get_score(self):
        return BAREME.get(self.difficulty, 0)


class Submission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    answer = models.TextField()
    is_correct = models.BooleanField(null=True, blank=True)
    STATUS_CHOICES = [
        ("pending", "En attente"),
        ("accepted", "Acceptée"),
        ("rejected", "Refusée"),
        ("clarification", "Précisions demandées"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    reviewed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_submissions",
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.problem.title}"


class SubmissionComment(models.Model):
    submission = models.ForeignKey(
        Submission, on_delete=models.CASCADE, related_name="comments"
    )
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    is_reviewer = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Commentaire de {self.author.username} sur {self.submission_id}"


class SavedProblem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_problems")
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "problem"], name="unique_saved_problem_per_user")]
        ordering = ["-saved_at"]
