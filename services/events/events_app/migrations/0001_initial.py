from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Event",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("organizer_id", models.UUIDField(db_index=True)),
                ("title", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True, default="")),
                ("min_gift_amount", models.DecimalField(decimal_places=2, max_digits=12)),
                ("max_gift_amount", models.DecimalField(decimal_places=2, max_digits=12)),
                ("start_date", models.DateTimeField()),
                ("end_date", models.DateTimeField()),
                ("registration_deadline", models.DateTimeField()),
                ("status", models.CharField(choices=[("CREATED", "Создано"), ("ACTIVE", "Активно"), ("COMPLETED", "Завершено"), ("ARCHIVED", "Архивировано")], default="CREATED", max_length=20)),
                ("draw_completed", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "db_table": "events",
                "ordering": ["-created_at"],
            },
        ),
        migrations.CreateModel(
            name="EventParticipant",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("user_id", models.UUIDField(db_index=True)),
                ("wishlist_id", models.UUIDField(blank=True, null=True)),
                ("gift_sent", models.BooleanField(default=False)),
                ("joined_at", models.DateTimeField(auto_now_add=True)),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="participants", to="events_app.event")),
            ],
            options={
                "db_table": "event_participants",
                "unique_together": {("event", "user_id")},
            },
        ),
        migrations.CreateModel(
            name="EventAssignment",
            fields=[
                ("id", models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ("santa_user_id", models.UUIDField(db_index=True)),
                ("recipient_user_id", models.UUIDField(db_index=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("event", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assignments", to="events_app.event")),
            ],
            options={
                "db_table": "event_assignments",
                "unique_together": {("event", "santa_user_id"), ("event", "recipient_user_id")},
            },
        ),
    ]
