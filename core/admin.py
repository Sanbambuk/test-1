from django.contrib import admin

from .models import (Category, CompanyInfo, Department, Lead, Partner, Product, ProductionCapability, Project,
                     ProjectPhoto, QualityStep, Service)


@admin.register(CompanyInfo)
class CompanyInfoAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Логотип", {"fields": ("logo",)}),
        ("Реквізити", {"fields": ("name", "edrpou", "vat_cert", "ipn", "director", "iban1", "bank1", "iban2", "bank2", "footer_text")}),
        ("Офіс", {"fields": ("address", "work_hours", "work_hours_note")}),
        ("Зв'язок", {"fields": ("phone", "email", "telegram", "viber")}),
    )

    def has_add_permission(self, request):
        return not CompanyInfo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}


class ProjectPhotoInline(admin.TabularInline):
    model = ProjectPhoto
    extra = 1


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "developer", "badge", "address", "order", "is_published")
    list_editable = ("order", "is_published")
    list_filter = ("developer", "is_published")
    search_fields = ("title", "address")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProjectPhotoInline]


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "contact_name", "phone", "email", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(ProductionCapability)
class ProductionCapabilityAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)


@admin.register(QualityStep)
class QualityStepAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "order", "is_published")
    list_editable = ("order", "is_published")
    list_filter = ("category", "is_published")
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ("created", "name", "phone", "subject", "processed")
    list_editable = ("processed",)
    list_filter = ("processed", "created")
    search_fields = ("name", "phone", "subject", "message")
    readonly_fields = ("subject", "name", "phone", "message", "source_url", "created")
