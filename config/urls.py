from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Консенсус ТМ — адміністрування"
admin.site.site_title = "Консенсус ТМ"
admin.site.index_title = "Керування сайтом"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
