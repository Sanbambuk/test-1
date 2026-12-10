from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("production/", views.production, name="production"),
    path("catalog/", views.catalog, name="catalog"),
    path("contacts/", views.contacts, name="contacts"),
    path("api/lead/", views.lead_create, name="lead_create"),
    path("robots.txt", views.robots_txt, name="robots_txt"),
    path("sitemap.xml", views.sitemap_xml, name="sitemap_xml"),
]
