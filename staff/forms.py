from django import forms
from django.conf import settings
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from .models import ContentReport, ProblemSuggestion, UserModerationAction
from django.contrib.auth.password_validation import validate_password
from accounts.models import Profile
from forum.models import Post, Tag, Topic
from groups.models import Group, GroupInvitation, GroupMembership
from notifications.models import Notification
from problems.models import Problem, Submission


class ProblemSuggestionForm(forms.ModelForm):
    author_type = forms.ChoiceField(
        choices=(),
        label="Type d'auteur",
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_author_type"}),
    )
    author_year = forms.ChoiceField(
        choices=(),
        label="Année",
        required=False,
        widget=forms.Select(attrs={"class": "form-select", "id": "id_author_year"}),
    )
    author = forms.ModelChoiceField(
        queryset=User.objects.none(),
        required=False,
        widget=forms.HiddenInput(),
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        allowed_usernames = set(settings.PROBLEM_SUGGESTION_AUTHOR_USERNAMES)
        allowed_usernames.add(user.username)
        self.fields["author"].queryset = User.objects.filter(
            username__in=allowed_usernames,
        )
        current_user_value = "__current_user__"
        self.fields["author_type"].choices = [
            (current_user_value, f"Moi ({user.username})"),
            *[(name, name) for name in settings.PROBLEM_SUGGESTION_AUTHOR_NAMES],
        ]
        self.fields["author_year"].choices = [
            (str(year), str(year)) for year in settings.PROBLEM_SUGGESTION_AUTHOR_YEARS
        ]
        self.fields["author_type"].initial = current_user_value

    def clean(self):
        cleaned_data = super().clean()
        author_type = cleaned_data.get("author_type")
        author_year = cleaned_data.get("author_year")

        if not author_type:
            cleaned_data["author"] = cleaned_data.get("author") or self.user
            return cleaned_data
        if author_type == "__current_user__":
            cleaned_data["author"] = self.user
            return cleaned_data

        allowed_names = settings.PROBLEM_SUGGESTION_AUTHOR_NAMES
        allowed_years = {str(year) for year in settings.PROBLEM_SUGGESTION_AUTHOR_YEARS}
        if author_type not in allowed_names:
            self.add_error("author_type", "Ce type d'auteur n'est pas disponible.")
        if author_year not in allowed_years:
            self.add_error("author_year", "Veuillez choisir une année.")
        if self.errors:
            return cleaned_data

        username = f"{author_type} - {author_year}"
        author, created = User.objects.get_or_create(username=username)
        if created:
            author.is_active = False
            author.set_unusable_password()
            author.save(update_fields=["is_active", "password"])
        cleaned_data["author"] = author
        return cleaned_data

    class Meta:
        model = ProblemSuggestion
        fields = [
            "title",
            "short_description",
            "statement",
            "solution",
            "category",
            "difficulty",
            "author_type",
            "author_year",
            "author",
        ]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Titre du problème"}
            ),
            "short_description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Résumé affiché dans la liste des problèmes",
                }
            ),
            "statement": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 8,
                    "data-live-math-preview": "statement-preview",
                    "data-image-upload-url": reverse_lazy(
                        "staff:upload_statement_image"
                    ),
                }
            ),
            "solution": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 8,
                    "data-live-math-preview": "solution-preview",
                }
            ),
            "category": forms.Select(attrs={"class": "form-select"}),
            "difficulty": forms.Select(attrs={"class": "form-select"}),
        }


class StaffProblemForm(forms.ModelForm):
    class Meta:
        model = Problem
        fields = (
            "title", "short_description", "statement", "solution", "author",
            "category", "difficulty", "total_submissions", "correct_submissions",
            "prerequisites", "is_archived",
        )
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "short_description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "statement": forms.Textarea(attrs={
                "class": "form-control", "rows": 10,
                "data-live-math-preview": "statement-preview",
                "data-image-upload-url": reverse_lazy("staff:upload_statement_image"),
                "data-admin-statement-preview": "true",
                "data-media-prefix": settings.MEDIA_URL,
            }),
            "solution": forms.Textarea(attrs={"class": "form-control", "rows": 10, "data-live-math-preview": "solution-preview"}),
            "author": forms.Select(attrs={"class": "form-select"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "difficulty": forms.Select(attrs={"class": "form-select"}),
            "total_submissions": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "correct_submissions": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "prerequisites": forms.SelectMultiple(attrs={"class": "form-select", "size": 6}),
            "is_archived": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class StaffSubmissionForm(forms.ModelForm):
    decision = forms.ChoiceField(
        label="État de correction",
        choices=(
            ("pending", "En attente"),
            ("clarification", "Précisions demandées"),
            ("accepted", "Acceptée"),
            ("rejected", "Refusée"),
        ),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Submission
        fields = ("answer", "reviewed_by")
        widgets = {
            "answer": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "reviewed_by": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["decision"].initial = self.instance.status

    def save(self, commit=True):
        submission = super().save(commit=False)
        decision = self.cleaned_data["decision"]
        submission.status = decision
        submission.is_correct = (
            True if decision == "accepted" else False if decision == "rejected" else None
        )
        if commit:
            submission.save()
            self.save_m2m()
        return submission


class StaffTopicForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = ("title", "description", "author", "tags", "problems")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
            "author": forms.Select(attrs={"class": "form-select"}),
            "tags": forms.CheckboxSelectMultiple(),
            "problems": forms.SelectMultiple(attrs={"class": "form-select", "size": 8}),
        }


class StaffPostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("topic", "author", "content")
        widgets = {
            "topic": forms.Select(attrs={"class": "form-select"}),
            "author": forms.Select(attrs={"class": "form-select"}),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 8}),
        }


class StaffTagForm(forms.ModelForm):
    slug = forms.SlugField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = Tag
        fields = ("name", "slug")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "slug": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean_slug(self):
        from django.utils.text import slugify
        from django.core.exceptions import ValidationError

        slug = self.cleaned_data.get("slug") or slugify(self.cleaned_data["name"])
        if not slug:
            raise ValidationError("Saisissez un nom qui permet de créer une URL.")
        return slug


class StaffGroupForm(forms.ModelForm):
    class Meta:
        model = Group
        fields = ("name", "description", "created_by")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "created_by": forms.Select(attrs={"class": "form-select"}),
        }


class StaffMembershipForm(forms.ModelForm):
    class Meta:
        model = GroupMembership
        fields = ("group", "user", "role")
        widgets = {field: forms.Select(attrs={"class": "form-select"}) for field in ("group", "user", "role")}


class StaffInvitationForm(forms.ModelForm):
    class Meta:
        model = GroupInvitation
        fields = ("group", "invited_user", "invited_by", "accepted")
        widgets = {
            "group": forms.Select(attrs={"class": "form-select"}),
            "invited_user": forms.Select(attrs={"class": "form-select"}),
            "invited_by": forms.Select(attrs={"class": "form-select"}),
            "accepted": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class StaffUserForm(forms.ModelForm):
    new_password = forms.CharField(
        label="Mot de passe", required=False,
        widget=forms.PasswordInput(attrs={"class": "form-control", "autocomplete": "new-password"}),
        help_text="Obligatoire à la création. Laissez vide pour conserver le mot de passe actuel.",
    )

    class Meta:
        model = User
        fields = (
            "username", "email", "first_name", "last_name", "is_active",
            "is_staff", "is_superuser", "groups", "user_permissions",
        )
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
            "groups": forms.SelectMultiple(attrs={"class": "form-select", "size": 8}),
            "user_permissions": forms.SelectMultiple(attrs={"class": "form-select", "size": 10}),
        }

    def __init__(self, *args, can_manage_staff=False, **kwargs):
        self.is_new = kwargs.get("instance") is None
        super().__init__(*args, **kwargs)
        for field in ("is_active", "is_staff", "is_superuser"):
            self.fields[field].widget = forms.CheckboxInput(attrs={"class": "form-check-input"})
        if not can_manage_staff:
            for field in ("is_staff", "is_superuser", "groups", "user_permissions"):
                self.fields.pop(field, None)
        if self.is_new:
            self.fields["new_password"].required = True

    def clean_new_password(self):
        password = self.cleaned_data.get("new_password")
        if password:
            validate_password(password, self.instance if self.instance.pk else None)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("new_password")
        if password:
            user.set_password(password)
        elif self.is_new:
            user.set_unusable_password()
        if commit:
            user.save()
            self.save_m2m()
        return user


class StaffProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = (
            "avatar", "previous_scores", "accepted_terms", "age_confirmation",
            "allow_leaderboard_display",
        )
        widgets = {
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "previous_scores": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "accepted_terms": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "age_confirmation": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "allow_leaderboard_display": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class StaffNotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ("user", "message", "redirect_url", "read")
        widgets = {
            "user": forms.Select(attrs={"class": "form-select"}),
            "message": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "redirect_url": forms.TextInput(attrs={"class": "form-control"}),
            "read": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def clean_redirect_url(self):
        url = self.cleaned_data["redirect_url"].strip()
        if url and (not url.startswith("/") or url.startswith("//") or "\\" in url):
            raise forms.ValidationError("Utilisez un chemin local commençant par /.")
        return url


class ContentReportForm(forms.ModelForm):
    class Meta:
        model = ContentReport
        fields = ("reason", "details")
        labels = {
            "reason": "Motif du signalement",
            "details": "Détails complémentaires",
        }
        widgets = {
            "reason": forms.Select(attrs={"class": "form-select"}),
            "details": forms.Textarea(attrs={
                "class": "form-control", "rows": 5,
                "placeholder": "Décrivez le problème et indiquez où il se trouve…",
            }),
        }


class ReportReviewForm(forms.ModelForm):
    class Meta:
        model = ContentReport
        fields = ("status", "staff_notes")
        labels = {"status": "État", "staff_notes": "Notes internes"}
        widgets = {
            "status": forms.Select(attrs={"class": "form-select"}),
            "staff_notes": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
        }


class UserModerationActionForm(forms.ModelForm):
    duration_days = forms.ChoiceField(
        label="Durée",
        required=False,
        choices=[
            (1, "1 jour"), (3, "3 jours"), (7, "7 jours"),
            (14, "14 jours"), (30, "30 jours"), (90, "90 jours"),
            (180, "180 jours"), (365, "1 an"),
        ],
        initial=7,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = UserModerationAction
        fields = ("kind", "reason")
        labels = {"kind": "Mesure", "reason": "Motif communiqué au membre"}
        widgets = {
            "kind": forms.Select(attrs={"class": "form-select"}),
            "reason": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("kind") == "warning":
            cleaned["duration_days"] = None
        elif not cleaned.get("duration_days"):
            self.add_error("duration_days", "Choisissez la durée de la restriction.")
        return cleaned
