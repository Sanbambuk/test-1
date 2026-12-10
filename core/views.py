from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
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
    })


def project_detail(request, slug):
    project = get_object_or_404(Project.objects.select_related("developer"), slug=slug, is_published=True)
    others = ordered_projects(exclude_pk=project.pk)[:4]
    return render(request, "project_detail.html", {"project": project, "photos": project.photos.all(), "others": others})


def production(request):
    return render(request, "production.html", {
        "capabilities": ProductionCapability.objects.all(),
        "steps": QualityStep.objects.all(),
    })


def catalog(request):
    return render(request, "catalog.html", {
        "categories": Category.objects.all(),
        "products": Product.objects.filter(is_published=True).select_related("category"),
    })


def contacts(request):
    return render(request, "contacts.html")


@require_POST
def lead_create(request):
    form = LeadForm(request.POST)
    if form.is_valid():
        form.save()
        return JsonResponse({"ok": True})
    return JsonResponse({"ok": False, "errors": {k: v[0] for k, v in form.errors.items()}}, status=400)

