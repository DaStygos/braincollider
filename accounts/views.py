import json
from django.core.serializers.json import DjangoJSONEncoder
from django.http import JsonResponse
from django.urls import reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .forms import AccountDeletionForm, SignUpForm, UserUpdateForm, ProfileUpdateForm
from problems.models import Submission, Problem
from forum.models import Topic
from dateutil import parser
from core.rate_limits import rate_limit

User = get_user_model()
MAX_SEARCH_LENGTH = 100


def _minimum_query_length(query, minimum=2):
    return len(query) >= minimum


def _generic_search(queryset, query, filters, limit=8, order_by="id"):
    if not _minimum_query_length(query):
        return []

    search_filter = Q()
    for filter_name in filters:
        search_filter |= Q(**{filter_name: query})

    return list(queryset.filter(search_filter).order_by(order_by)[:limit])


def _build_profile_context(user, record_score=False):
    submissions = (
        Submission.objects.filter(user=user)
        .select_related("problem")
        .order_by("-submitted_at")[:20]
    )
    user_submissions = Submission.objects.filter(user=user)
    total_submissions = user_submissions.count()
    correct_submissions = user_submissions.filter(is_correct=True).count()
    total_score = (
        user.profile.record_score_if_changed()
        if record_score
        else user.profile.get_total_score()
    )
    score_history = user.profile.previous_scores
    chart_labels = [
        parser.parse(entry[1]).strftime("%Y-%m-%d") for entry in score_history
    ]
    chart_data = [entry[0] for entry in score_history]

    return {
        "profile_user": user,
        "submissions": submissions,
        "total_submissions": total_submissions,
        "correct_submissions": correct_submissions,
        "success_rate": (
            round((correct_submissions / total_submissions) * 100, 1)
            if total_submissions > 0
            else 0
        ),
        "total_score": total_score,
        "chart_labels": json.dumps(chart_labels, cls=DjangoJSONEncoder),
        "chart_data": json.dumps(chart_data, cls=DjangoJSONEncoder),
        "chart_points": list(zip(chart_labels, chart_data)),
    }


def _search_users(query, limit=8):
    return _generic_search(
        queryset=User.objects,
        query=query,
        filters=[
            "username__icontains",
            "first_name__icontains",
            "last_name__icontains",
        ],
        limit=limit,
        order_by="username",
    )


def _search_problems(query, limit=8):
    return _generic_search(
        queryset=Problem.objects,
        query=query,
        filters=["title__icontains", "statement__icontains", "category__icontains"],
        limit=limit,
        order_by="title",
    )


def _search_topics(query, limit=8):
    return _generic_search(
        queryset=Topic.objects.select_related("author"),
        query=query,
        filters=["title__icontains", "description__icontains"],
        limit=limit,
        order_by="-updated_at",
    )


@rate_limit("signup", limit=5, period=60 * 60, methods={"POST"})
def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("accounts:profile")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    context = _build_profile_context(request.user, record_score=True)
    return render(request, "accounts/profile.html", context)


def public_profile(request, username):
    if request.user.is_authenticated and request.user.username == username:
        return redirect("accounts:profile")

    profile_user = get_object_or_404(User, username=username)
    context = _build_profile_context(profile_user)
    return render(request, "accounts/public_profile.html", context)


@rate_limit("global-search", limit=60, period=60)
def user_search(request):
    query = request.GET.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    users = _search_users(query, limit=30)
    problems = _search_problems(query, limit=30)
    topics = _search_topics(query, limit=30)

    if len(users) == 1 and users[0].username.lower() == query.lower():
        return redirect("accounts:public_profile", username=users[0].username)

    exact_problem = next(
        (problem for problem in problems if problem.title.lower() == query.lower()),
        None,
    )
    if exact_problem:
        return redirect("problems:problem_detail", pk=exact_problem.pk)

    exact_topic = next(
        (topic for topic in topics if topic.title.lower() == query.lower()),
        None,
    )
    if exact_topic:
        return redirect("forum:topic_detail", topic_id=exact_topic.pk)

    return render(
        request,
        "accounts/user_search.html",
        {
            "query": query,
            "users": users,
            "problems": problems,
            "topics": topics,
        },
    )


@login_required
def edit_profile(request):
    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(
            request.POST, request.FILES, instance=request.user.profile
        )
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            return redirect("accounts:profile")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=request.user.profile)

    return render(
        request,
        "accounts/edit_profile.html",
        {"user_form": user_form, "profile_form": profile_form},
    )


@rate_limit("user-suggestions", limit=60, period=60)
def matching_users(request):
    query = request.GET.get("q", "").strip()[:MAX_SEARCH_LENGTH]
    results = []

    if _minimum_query_length(query):
        users = _search_users(query, limit=4)
        problems = _search_problems(query, limit=4)
        topics = _search_topics(query, limit=4)

        results = [
            {
                "kind": "user",
                "label": user.username,
                "secondary": (f"{user.first_name} {user.last_name}").strip(),
                "url": reverse("accounts:public_profile", args=[user.username]),
            }
            for user in users
        ] + [
            {
                "kind": "problem",
                "label": problem.title,
                "secondary": problem.get_category_display(),
                "url": reverse("problems:problem_detail", args=[problem.pk]),
            }
            for problem in problems
        ] + [
            {
                "kind": "forum",
                "label": topic.title,
                "secondary": f"Forum · {topic.author.username}",
                "url": reverse("forum:topic_detail", args=[topic.pk]),
            }
            for topic in topics
        ]

    return JsonResponse({"results": results})


@login_required
def delete_account(request):
    if request.method == "POST":
        form = AccountDeletionForm(request.POST)
        if form.is_valid():
            user = request.user
            user.delete()
            return redirect("accounts:login")
    else:
        form = AccountDeletionForm()
    return render(request, "accounts/delete_account.html", {"form": form})
