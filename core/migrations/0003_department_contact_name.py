from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0002_alter_companyinfo_options_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="department",
            name="contact_name",
            field=models.CharField(blank=True, max_length=150, verbose_name="Контактна особа (ПІБ)"),
        ),
    ]
