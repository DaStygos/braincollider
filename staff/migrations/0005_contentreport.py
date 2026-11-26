from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("contenttypes", "0002_remove_content_type_name"),
        ("staff", "0004_alter_problemsuggestion_difficulty"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ContentReport",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("object_id", models.PositiveIntegerField()),
                ("contact_email", models.EmailField(blank=True, max_length=254)),
                ("reason", models.CharField(choices=[("inaccurate", "Contenu inexact"), ("inappropriate", "Contenu inapproprié"), ("spam", "Spam ou publicité"), ("abuse", "Harcèlement ou abus"), ("other", "Autre problème")], max_length=20)),
                ("details", models.TextField(blank=True, max_length=2000)),
                ("status", models.CharField(choices=[("pending", "À examiner"), ("reviewing", "En cours d’examen"), ("resolved", "Traité"), ("dismissed", "Classé sans suite")], default="pending", max_length=12)),
                ("staff_notes", models.TextField(blank=True, max_length=4000)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("content_type", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to="contenttypes.contenttype")),
                ("reporter", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="content_reports", to=settings.AUTH_USER_MODEL)),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="reviewed_content_reports", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(
            model_name="contentreport",
            index=models.Index(fields=["content_type", "object_id"], name="staff_rpt_ct_obj_idx"),
        ),
    ]
