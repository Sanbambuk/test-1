import re

from django.db import models
from django.urls import reverse


def _lines(text):
    return [ln.strip() for ln in (text or "").splitlines() if ln.strip()]


class CompanyInfo(models.Model):
    """Налаштування сайту (одиничний запис): логотип, реквізити, офіс, контакти."""

    logo = models.ImageField("Логотип (SVG/PNG)", upload_to="brand/", blank=True,
                             help_text="Поки не завантажено — показується SVG-плейсхолдер.")
    name = models.CharField("Назва", max_length=200, default="ТОВ «КОНСЕНСУС ТМ»")
    edrpou = models.CharField("Код ЄДРПОУ", max_length=20, default="36448971")
    address = models.CharField("Адреса офісу", max_length=250, default="03067, м. Київ, вул. Олекси Тихого, буд. 99")
    director = models.CharField("Керівник", max_length=150, default="Директор Дикун Олег Юрійович", blank=True)
    vat_cert = models.CharField("Свідоцтво платника ПДВ №", max_length=40, default="200100676", blank=True)
    ipn = models.CharField("ІПН", max_length=20, default="364489710135", blank=True)
    iban1 = models.CharField("Рахунок 1 (IBAN)", max_length=80, default="UA 48 300528 0000026005000027121", blank=True)
    bank1 = models.CharField("Банк 1", max_length=120, default="АТ «ОТП БАНК»", blank=True)
    iban2 = models.CharField("Рахунок 2 (IBAN)", max_length=80, default="UA603348510000000026002316655", blank=True)
    bank2 = models.CharField("Банк 2", max_length=120, default="ПУМБ", blank=True)
    work_hours = models.CharField("Графік роботи", max_length=200, default="Пн–Пт: 09:00–17:00")
    work_hours_note = models.CharField("Вихідні", max_length=200, blank=True, default="Сб–Нд: вихідні")
    phone = models.CharField("Телефон / факс", max_length=30, default="067-457-31-08")
    email = models.EmailField("E-mail", blank=True, default="konsensustm@ukr.net")
    telegram = models.CharField("Telegram (нік без @)", max_length=64, blank=True)
    viber = models.CharField("Viber (номер; порожньо = телефон)", max_length=30, blank=True)
    footer_text = models.CharField(
        "Короткий опис у підвалі", max_length=250,
        default="Інженерно-будівельна компанія повного циклу. Власне виробництво та каталог обладнання.",
        blank=True,
    )

    class Meta:
        verbose_name = "Налаштування сайту (SiteSettings)"
        verbose_name_plural = "Налаштування сайту (SiteSettings)"

    def __str__(self):
        return self.name

    @staticmethod
    def _digits(value):
        d = re.sub(r"\D", "", value or "")
        if d.startswith("0"):
            d = "38" + d
        return d

    @property
    def tel_href(self):
        return "tel:+" + self._digits(self.phone)

    @property
    def viber_href(self):
        return "viber://chat?number=%2B" + self._digits(self.viber or self.phone)

    @property
    def telegram_href(self):
        if self.telegram:
            return "https://t.me/" + self.telegram.lstrip("@")
        return "https://t.me/+" + self._digits(self.phone)

    @property
    def whatsapp_href(self):
        return "https://wa.me/" + self._digits(self.phone)

    @property
    def route_href(self):
        from urllib.parse import quote
        return "https://www.google.com/maps/dir/?api=1&destination=" + quote(self.address)

    @property
    def map_embed_src(self):
        from urllib.parse import quote
        return "https://maps.google.com/maps?q=%s&z=16&output=embed&hl=uk" % quote(self.address)

    @property
    def requisites_text(self):
        rows = [
            ("Повна назва", self.name), ("Адреса", self.address), ("Код ЄДРПОУ", self.edrpou),
            ("р/р", ("%s в %s" % (self.iban1, self.bank1)) if self.iban1 else ""),
            ("Свідоцтво платника ПДВ №", self.vat_cert), ("ІПН", self.ipn),
            ("Керівник", self.director.replace("Директор ", "", 1) if self.director else self.director),
        ]
        return "\n".join("%s: %s" % (k, v) for k, v in rows if v)


class Service(models.Model):
    title = models.CharField("Назва", max_length=150)
    description = models.TextField("Опис")
    icon = models.CharField("Іконка (емодзі/символ)", max_length=8, blank=True, default="◆")
    order = models.PositiveIntegerField("Порядок", default=0)
    details_intro = models.TextField("Детальніше: вступний абзац", blank=True, default="")
    details_items = models.TextField("Детальніше: пункти списку (кожен з нового рядка)", blank=True, default="")

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Послуга"
        verbose_name_plural = "Послуги"

    def __str__(self):
        return self.title

    @property
    def details_item_list(self):
        return [line.strip() for line in self.details_items.splitlines() if line.strip()]


class Partner(models.Model):
    name = models.CharField("Назва", max_length=120)
    slug = models.SlugField("Slug", unique=True)
    role = models.CharField("Хто це", max_length=120, blank=True, help_text="Напр.: забудовник, замовник")
    logo = models.ImageField("Логотип", upload_to="partners/", blank=True)
    website = models.URLField("Сайт", blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Замовник / партнер"
        verbose_name_plural = "Замовники та партнери"

    def __str__(self):
        return self.name


class Project(models.Model):
    title = models.CharField("Назва ЖК", max_length=150)
    slug = models.SlugField("Slug (адреса сторінки)", unique=True)
    developer = models.ForeignKey(Partner, verbose_name="Забудовник-партнер", null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="projects")
    address = models.CharField("Адреса", max_length=250)
    badge = models.CharField("Бейдж (якщо немає партнера-забудовника)", max_length=60, blank=True)
    site_url = models.URLField("Сайт комплексу / забудовника", blank=True,
                               help_text="Якщо порожньо — береться сайт забудовника-партнера.")
    description = models.TextField("Опис", blank=True)
    works = models.TextField("Виконані роботи (кожна з нового рядка)", blank=True)
    area = models.CharField("Площа", max_length=80, blank=True)
    term = models.CharField("Терміни", max_length=80, blank=True)
    cover = models.ImageField("Головне фото", upload_to="projects/", blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)
    is_published = models.BooleanField("Показувати на сайті", default=True)

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Об'єкт (ЖК)"
        verbose_name_plural = "Об'єкти (ЖК)"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("project_detail", args=[self.slug])

    @property
    def works_list(self):
        return _lines(self.works)

    @property
    def badge_text(self):
        return self.developer.name if self.developer_id else self.badge

    @property
    def site_link(self):
        return self.site_url or (self.developer.website if self.developer_id else "")


class ProjectPhoto(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField("Фото", upload_to="projects/gallery/")
    caption = models.CharField("Підпис", max_length=150, blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Фото об'єкта"
        verbose_name_plural = "Фотогалерея об'єкта"

    def __str__(self):
        return self.caption or "Фото #%s" % self.pk


class Department(models.Model):
    name = models.CharField("Назва відділу", max_length=150)
    slug = models.SlugField("Slug", unique=True)
    description = models.TextField("Опис")
    contact_name = models.CharField("Контактна особа (ПІБ)", max_length=150, blank=True)
    phone = models.CharField("Телефон", max_length=30, blank=True)
    email = models.EmailField("E-mail", blank=True)
    telegram = models.CharField("Telegram (нік без @)", max_length=64, blank=True)
    icon = models.CharField("Іконка", max_length=8, blank=True, default="◆")
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Відділ компанії"
        verbose_name_plural = "Відділи компанії"

    def __str__(self):
        return self.name

    @property
    def tel_href(self):
        return "tel:+" + CompanyInfo._digits(self.phone) if self.phone else ""

    @property
    def telegram_href(self):
        return "https://t.me/" + self.telegram.lstrip("@") if self.telegram else ""


class ProductionCapability(models.Model):
    title = models.CharField("Напрям", max_length=150)
    description = models.TextField("Опис")
    features = models.TextField("Можливості (кожна з нового рядка)", blank=True)
    image = models.ImageField("Фото", upload_to="production/", blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Виробнича потужність"
        verbose_name_plural = "Виробничі потужності"

    def __str__(self):
        return self.title

    @property
    def features_list(self):
        return _lines(self.features)


class QualityStep(models.Model):
    title = models.CharField("Етап контролю", max_length=150)
    description = models.TextField("Опис")
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Етап контролю якості"
        verbose_name_plural = "Етапи контролю якості"

    def __str__(self):
        return self.title


class Category(models.Model):
    name = models.CharField("Назва категорії", max_length=120)
    slug = models.SlugField("Slug", unique=True)
    order = models.PositiveIntegerField("Порядок", default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Категорія каталогу"
        verbose_name_plural = "Категорії каталогу"

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="products", verbose_name="Категорія")
    title = models.CharField("Назва", max_length=180)
    slug = models.SlugField("Slug", unique=True)
    description = models.TextField("Короткий опис", blank=True)
    specs = models.TextField("Характеристики (рядки у форматі «Назва: значення»)", blank=True)
    image = models.ImageField("Фото", upload_to="catalog/", blank=True)
    order = models.PositiveIntegerField("Порядок", default=0)
    is_published = models.BooleanField("Показувати", default=True)

    class Meta:
        ordering = ["category__order", "order", "title"]
        verbose_name = "Виріб / обладнання"
        verbose_name_plural = "Власний каталог"

    def __str__(self):
        return self.title

    @property
    def spec_list(self):
        out = []
        for ln in _lines(self.specs):
            k, _, v = ln.partition(":")
            out.append((k.strip(), v.strip()) if v else ("", k.strip()))
        return out


class Lead(models.Model):
    subject = models.CharField("Тема звернення", max_length=250)
    name = models.CharField("Ім'я", max_length=120)
    phone = models.CharField("Телефон", max_length=40)
    message = models.TextField("Повідомлення", blank=True)
    source_url = models.CharField("Сторінка", max_length=300, blank=True)
    created = models.DateTimeField("Створено", auto_now_add=True)
    processed = models.BooleanField("Оброблено", default=False)

    class Meta:
        ordering = ["-created"]
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"

    def __str__(self):
        return "%s — %s" % (self.name, self.subject)
