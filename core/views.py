from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_POST

from .forms import LeadForm
from .models import (Category, Department, Partner, Product, ProductionCapability, Project, QualityStep, Service)


# порядок об'єктів на сайті: спочатку DIM, потім GEOS, потім усі інші
DEVELOPER_PRIORITY = {"dim": 0, "geos": 1}


def interleave_by_developer(items):
    """Чергує об'єкти по забудовниках (DIM, GEOS, DIM, GEOS, ...), а не підряд одним забудовником."""
    from itertools import zip_longest
    groups = {}
    for p in items:
        key = p.developer.slug if p.developer else "_other"
        groups.setdefault(key, []).append(p)
    result = []
    for row in zip_longest(*groups.values()):
        result.extend(p for p in row if p is not None)
    return result


def ordered_projects(exclude_pk=None):
    qs = Project.objects.filter(is_published=True).select_related("developer")
    if exclude_pk:
        qs = qs.exclude(pk=exclude_pk)
    return sorted(qs, key=lambda p: (
        DEVELOPER_PRIORITY.get(p.developer.slug if p.developer else "", 2), p.order, p.pk))


def home(request):
    projects = ordered_projects()
    hero_project = next((p for p in projects if p.slug == "a136-highlight-house" and p.cover), None)
    # у слайдшоу — лише об'єкти зі справжніми фото (вони мають посилання на сайт забудовника); A136 — першим
    hero_candidates = [p for p in projects if p.cover and p.site_url]
    pinned = [p for p in hero_candidates if p.slug == "a136-highlight-house"]
    rest = [p for p in hero_candidates if p.slug != "a136-highlight-house"]
    hero_slides = pinned + interleave_by_developer(rest)
    partners = Partner.objects.all()
    return render(request, "home.html", {
        "services": Service.objects.all(),
        "partners": partners,
        "projects": projects,
        "hero_project": hero_project,
        "hero_slides": hero_slides,
        "departments": Department.objects.exclude(slug="zagalnobudivelnyi"),
        "capabilities": ProductionCapability.objects.all()[:3],
        "catalog_preview": Product.objects.filter(is_published=True).select_related("category")[:4],
        "meta_title": "Консенсус ТМ — проєктування та монтаж електромереж, Київ",
        "meta_description": "Проєктування та монтаж електромереж, інженерних систем і КТП під ключ по всій Україні. Власне виробництво щитового обладнання. Консенсус ТМ, Київ.",
    })


def project_detail(request, slug):
    project = get_object_or_404(Project.objects.select_related("developer"), slug=slug, is_published=True)
    others = ordered_projects(exclude_pk=project.pk)[:4]
    dev_part = " (%s)" % project.developer.name if project.developer else ""
    return render(request, "project_detail.html", {
        "project": project,
        "photos": project.photos.all(),
        "others": others,
        "meta_title": "%s — Консенсус ТМ" % project.title,
        "meta_description": (
            "Електромонтажні роботи на об'єкті %s%s — проєктування та монтаж інженерних систем від Консенсус ТМ."
            % (project.title, dev_part)
        )[:155],
        "og_image": project.cover.url if project.cover else "",
    })


def production(request):
    return render(request, "production.html", {
        "capabilities": ProductionCapability.objects.all(),
        "steps": QualityStep.objects.all(),
        "meta_title": "Власне виробництво — Консенсус ТМ",
        "meta_description": "Власне виробництво щитового обладнання та КТП: виготовлення, монтаж і пусконалагодження під контролем власних інженерів. Консенсус ТМ.",
    })


def catalog(request):
    return render(request, "catalog.html", {
        "categories": Category.objects.all(),
        "products": Product.objects.filter(is_published=True).select_related("category"),
        "meta_title": "Власний каталог — Консенсус ТМ",
        "meta_description": "Каталог готових рішень: розподільні щити, КТП, вузли обліку власного виробництва. Замовлення під ключ по всій Україні — Консенсус ТМ.",
    })


def contacts(request):
    return render(request, "contacts.html", {
        "meta_title": "Контакти та реквізити — Консенсус ТМ",
        "meta_description": "Контакти, реквізити та адреса офісу компанії Консенсус ТМ — проєктування, монтаж електромереж та інженерних систем у Києві.",
    })


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Sitemap: %s/sitemap.xml" % settings.SITE_URL,
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain; charset=utf-8")


def sitemap_xml(request):
    pages = [
        {"loc": "/", "priority": "1.0"},
        {"loc": "/production/", "priority": "0.8"},
        {"loc": "/catalog/", "priority": "0.8"},
        {"loc": "/contacts/", "priority": "0.5"},
    ]
    for p in ordered_projects():
        pages.append({"loc": "/projects/%s/" % p.slug, "priority": "0.7"})
    xml = render_to_string("sitemap.xml", {"pages": pages, "SITE_URL": settings.SITE_URL})
    return HttpResponse(xml, content_type="application/xml; charset=utf-8")


@require_POST
def lead_create(request):
    form = LeadForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": {k: v[0] for k, v in form.errors.items()}}, status=400)

