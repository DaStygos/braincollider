from django.urls import path

from . import views

app_name = "training"

urlpatterns = [
    path("chapters/", views.chapter_list, name="chapters"),
    path("chapters/<slug:slug>/", views.chapter_detail, name="chapter_detail"),
    path("exercises/<int:exercise_id>/answer/", views.submit_exercise_answer, name="submit_exercise_answer"),
    path("contests/", views.contest_list, name="contests"),
    path("contests/review/", views.contest_review_queue, name="contest_review_queue"),
    path("contests/review/<int:submission_id>/", views.review_contest_submission, name="review_contest_submission"),
    path("contests/<slug:slug>/problems/<int:problem_id>/submit/", views.submit_contest_solution, name="submit_contest_solution"),
    path("contests/<slug:slug>/", views.contest_detail, name="contest_detail"),
    path("virtual-tests/", views.virtual_test_list, name="virtual_tests"),
    path("virtual-tests/<slug:slug>/start/", views.start_virtual_test, name="start_virtual_test"),
    path("virtual-tests/attempts/<int:attempt_id>/", views.virtual_test_attempt, name="virtual_test_attempt"),
    path("archived-problems/<int:problem_id>/solutions/", views.archived_problem_solutions, name="archived_solutions"),
]
