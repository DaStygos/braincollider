from django import forms


class ExerciseAnswerForm(forms.Form):
    answer = forms.CharField(
        max_length=1000,
        strip=True,
        widget=forms.TextInput(attrs={"class": "form-control", "autocomplete": "off"}),
    )


class ContestSubmissionForm(forms.Form):
    answer = forms.CharField(
        min_length=20,
        max_length=20000,
        widget=forms.Textarea(attrs={"rows": 8, "class": "form-control", "maxlength": 20000}),
    )


class ContestReviewForm(forms.Form):
    score = forms.IntegerField(min_value=0, max_value=7)
    correction = forms.CharField(required=False, max_length=10000, widget=forms.Textarea(attrs={"rows": 6}))
