"""Імпорт фото в об'єкт: перша стає головною, решта — галереєю.

    python manage.py import_photos a136-highlight-house media\\import\\a136-highlight-house

Приймає .webp / .jpg / .png. Конвертує в JPEG (до 1600 px ширини).
Старі згенеровані заглушки цього об'єкта замінюються.
"""
import io
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from PIL import Image

from core.models import Project, ProjectPhoto

EXT = {".webp", ".jpg", ".jpeg", ".png"}


def to_jpeg(path, max_w=1600):
    img = Image.open(path).convert("RGB")
    if img.width > max_w:
        img = img.resize((max_w, round(img.height * max_w / img.width)), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=86, optimize=True)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Імпортує фото з папки в об'єкт (cover + галерея)."

    def add_arguments(self, parser):
        parser.add_argument("slug")
        parser.add_argument("folder")

    def handle(self, *args, **o):
        try:
            p = Project.objects.get(slug=o["slug"])
        except Project.DoesNotExist:
            raise CommandError("Немає об'єкта зі slug «%s»" % o["slug"])
        files = sorted(f for f in Path(o["folder"]).iterdir() if f.suffix.lower() in EXT)
        if not files:
            raise CommandError("У папці немає зображень (.webp/.jpg/.png).")
        p.photos.all().delete()
        p.cover.save("%s.jpg" % p.slug, to_jpeg(files[0]), save=True)
        for i, f in enumerate(files[1:], 1):
            ph = ProjectPhoto(project=p, caption="Фото %d" % i, order=i)
            ph.image.save("%s-%d.jpg" % (p.slug, i), to_jpeg(f), save=True)
        self.stdout.write(self.style.SUCCESS("%s: імпортовано %d фото." % (p.title, len(files))))
