from django.contrib import admin

from .models import (
    Chapter,
    Contest,
    ContestSubmission,
    Exercise,
    ExerciseAttempt,
    ExerciseCompletion,
    VirtualTest,
    VirtualTestAnswer,
    VirtualTestAttempt,
)


class ExerciseInline(admin.TabularInline):
    model = Exercise
    extra = 0
    fields = ("title", "position", "points", "is_published")


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "position", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("prerequisites",)
    inlines = (ExerciseInline,)


@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    list_display = ("title", "chapter", "position", "points", "is_published")
    list_filter = ("chapter", "is_published")
    search_fields = ("title", "statement")


@admin.register(Contest)
class ContestAdmin(admin.ModelAdmin):
    list_display = ("title", "starts_at", "ends_at", "minimum_score", "results_published")
    list_filter = ("results_published",)
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("problems",)


@admin.register(ContestSubmission)
class ContestSubmissionAdmin(admin.ModelAdmin):
    list_display = ("contest", "problem", "user", "score", "status", "submitted_at")
    list_filter = ("contest", "status")
    search_fields = ("user__username", "problem__title")
    readonly_fields = ("contest", "problem", "user", "answer", "submitted_at")


@admin.register(VirtualTest)
class VirtualTestAdmin(admin.ModelAdmin):
    list_display = ("title", "duration_minutes", "is_published")
    list_filter = ("is_published",)
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("exercises", "prerequisites")


admin.site.register((ExerciseAttempt, ExerciseCompletion, VirtualTestAttempt, VirtualTestAnswer))
