from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from problems.models import Problem, Submission
from staff.models import UserModerationAction
from .models import (
    Chapter,
    Contest,
    ContestSubmission,
    Exercise,
    ExerciseCompletion,
    VirtualTest,
    VirtualTestAnswer,
    VirtualTestAttempt,
)


class LearningPathTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="learner", password="pass")
        self.first = Chapter.objects.create(title="Bases", slug="bases", is_published=True)
        self.second = Chapter.objects.create(title="Suite", slug="suite", is_published=True)
        self.second.prerequisites.add(self.first)
        self.exercise = Exercise.objects.create(
            chapter=self.first,
            title="Énergie",
            statement="Combien font 6 × 7 ?",
            expected_answer="42",
            accepted_answers="42 J\nquarante-deux",
            points=7,
            is_published=True,
        )
        self.following_exercise = Exercise.objects.create(
            chapter=self.second,
            title="Exercice verrouillé",
            statement="Question secrète",
            expected_answer="secret",
            is_published=True,
        )

    def test_chapter_prerequisite_unlocks_only_after_all_exercises_are_solved(self):
        self.client.force_login(self.user)
        locked = self.client.get(reverse("training:chapter_detail", args=["suite"]))
        self.assertRedirects(locked, reverse("training:chapters"))
        self.assertEqual(
            self.client.post(
                reverse("training:submit_exercise_answer", args=[self.following_exercise.pk]),
                {"answer": "secret"},
            ).status_code,
            403,
        )

        moderator = User.objects.create_user(username="moderator", password="pass", is_staff=True)
        restriction = UserModerationAction.objects.create(
            user=self.user,
            kind="contribution_restriction",
            reason="Test de modération",
            issued_by=moderator,
            expires_at=timezone.now() + timedelta(days=1),
        )
        answer_url = reverse("training:submit_exercise_answer", args=[self.exercise.pk])
        self.client.post(answer_url, {"answer": "42"})
        self.assertFalse(ExerciseCompletion.objects.filter(user=self.user).exists())
        restriction.delete()
        self.client.post(answer_url, {"answer": "quarante-deux"})
        self.client.post(answer_url, {"answer": "wrong"})
        self.assertEqual(ExerciseCompletion.objects.filter(user=self.user).count(), 1)
        self.assertEqual(self.user.profile.get_total_score(), 7)
        self.exercise.points = 50
        self.exercise.save(update_fields=["points"])
        chapter_page = self.client.get(reverse("training:chapter_detail", args=["bases"]))
        self.assertContains(chapter_page, "Réussi · 7 pts")
        self.assertNotContains(chapter_page, "Réussi · 50 pts")
        self.assertEqual(
            self.client.get(reverse("training:chapter_detail", args=["suite"])).status_code,
            200,
        )
        self.client.post(answer_url, {"answer": "42"})
        self.assertEqual(self.user.profile.get_total_score(), 7)

    def test_problem_prerequisites_are_enforced_in_list_and_detail(self):
        problem = Problem.objects.create(title="Dynamique", statement="Énoncé", solution="Solution")
        problem.prerequisites.add(self.first)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("problems:problem_detail", args=[problem.pk])).status_code, 302)
        self.assertNotContains(self.client.get(reverse("problems:index")), "Dynamique")
        self.client.post(
            reverse("training:submit_exercise_answer", args=[self.exercise.pk]),
            {"answer": "42"},
        )
        self.assertContains(self.client.get(reverse("problems:index")), "Dynamique")


class ContestAndArchiveTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="participant", password="pass")
        self.staff = User.objects.create_user(username="reviewer", password="pass", is_staff=True)
        self.problem = Problem.objects.create(title="Concours", statement="Énoncé", solution="Solution")
        now = timezone.now()
        self.contest = Contest.objects.create(
            title="Concours test", slug="concours-test", starts_at=now - timedelta(hours=1),
            ends_at=now + timedelta(hours=1), minimum_score=0,
        )
        self.contest.problems.add(self.problem)

    def test_contest_submission_closes_at_deadline_and_review_is_staff_only(self):
        self.client.force_login(self.user)
        url = reverse("training:submit_contest_solution", args=[self.contest.slug, self.problem.pk])
        restriction = UserModerationAction.objects.create(
            user=self.user,
            kind="contribution_restriction",
            reason="Test de modération",
            issued_by=self.staff,
            expires_at=timezone.now() + timedelta(days=1),
        )
        self.client.post(url, {"answer": "Une solution détaillée suffisamment longue."})
        self.assertFalse(ContestSubmission.objects.filter(contest=self.contest, user=self.user).exists())
        restriction.delete()
        self.client.post(url, {"answer": "Une solution détaillée suffisamment longue."})
        submission = ContestSubmission.objects.get(contest=self.contest, user=self.user)
        self.assertEqual(submission.status, "pending")
        self.contest.ends_at = timezone.now() - timedelta(seconds=1)
        self.contest.save()
        self.client.post(url, {"answer": "Une seconde solution détaillée suffisamment longue."})
        submission.refresh_from_db()
        self.assertEqual(submission.answer, "Une solution détaillée suffisamment longue.")

        review_url = reverse("training:review_contest_submission", args=[submission.pk])
        self.assertEqual(self.client.post(review_url, {"score": 7}).status_code, 403)
        self.client.force_login(self.staff)
        self.client.post(review_url, {"score": 7, "correction": "Bonne démarche."})
        submission.refresh_from_db()
        self.assertEqual(submission.status, "reviewed")
        self.assertEqual(submission.reviewed_by, self.staff)

    def test_archived_problem_is_read_only_and_publishes_validated_solutions(self):
        self.problem.is_archived = True
        self.problem.save()
        Submission.objects.create(
            user=self.user, problem=self.problem, answer="Solution validée", is_correct=True, status="accepted"
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse("training:archived_solutions", args=[self.problem.pk]))
        self.assertContains(response, "Solution validée")
        self.client.post(reverse("problems:problem_detail", args=[self.problem.pk]), {"content": "Nouvelle solution"})
        self.assertEqual(Submission.objects.filter(problem=self.problem).count(), 1)


class VirtualTestTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="pass")
        self.other_user = User.objects.create_user(username="other", password="pass")
        chapter = Chapter.objects.create(title="Test", slug="test", is_published=True)
        self.exercise = Exercise.objects.create(
            chapter=chapter, title="Réponse", statement="Deux plus deux ?", expected_answer="4",
            explanation="Additionner les deux termes.", is_published=True,
        )
        self.test = VirtualTest.objects.create(title="Épreuve", slug="epreuve", duration_minutes=10, is_published=True)
        self.test.exercises.add(self.exercise)

    def test_test_answers_are_private_until_finish_and_attempts_are_user_scoped(self):
        self.client.force_login(self.user)
        start = reverse("training:start_virtual_test", args=[self.test.slug])
        response = self.client.post(start)
        attempt = VirtualTestAttempt.objects.get(user=self.user)
        attempt_url = reverse("training:virtual_test_attempt", args=[attempt.pk])
        self.assertRedirects(response, attempt_url)
        active_page = self.client.get(attempt_url)
        self.assertNotContains(active_page, "Additionner les deux termes.")
        self.client.post(attempt_url, {"exercise_id": self.exercise.pk, "answer": "4"})
        self.assertTrue(VirtualTestAnswer.objects.get(attempt=attempt).is_correct)

        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(attempt_url).status_code, 404)
        self.client.force_login(self.user)
        self.client.post(attempt_url, {"finish": "1"})
        result_page = self.client.get(attempt_url)
        self.assertContains(result_page, "Correcte")
        self.assertContains(result_page, "Additionner les deux termes.")
