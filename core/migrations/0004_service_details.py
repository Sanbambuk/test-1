from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0003_department_contact_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="service",
            name="details_intro",
            field=models.TextField(blank=True, default="", verbose_name="Детальніше: вступний абзац"),
        ),
        migrations.AddField(
            model_name="service",
            name="details_items",
            field=models.TextField(blank=True, default="", verbose_name="Детальніше: пункти списку (кожен з нового рядка)"),
        ),
    ]
