from django.conf import settings

from .models import CompanyInfo


def company(request):
    return {
        "company": CompanyInfo.objects.first() or CompanyInfo(),
        "SITE_URL": getattr(settings, "SITE_URL", ""),
        "SITE_NAME": getattr(settings, "SITE_NAME", "Консенсус ТМ"),
    }
