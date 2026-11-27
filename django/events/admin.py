from django.contrib import admin
from .models import Banner, Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    class Media:
        js = ("events/event-preview.js",)
        css = {"all": ("events/event-preview.css",)}

    list_display = ("title", "category", "status_label", "publish_at", "expires_at", "author")
    list_filter = ("is_published", "category", "publish_at", "expires_at")
    search_fields = ("title", "summary", "details")
    ordering = ("sort_order", "-publish_at")
    readonly_fields = ("author", "created_at", "updated_at")
    fieldsets = (
        ("Содержание", {"fields": ("title", "summary", "details", "category", "event_date_text", "image", "crop_x", "crop_y", "crop_zoom")}),
        ("Ссылка", {"fields": ("ticket_url", "link_text")}),
        ("Публикация", {"fields": ("is_published", "publish_at", "expires_at", "sort_order")}),
        ("Служебная информация", {"fields": ("author", "created_at", "updated_at"), "classes": ("collapse",)}),
    )

    @admin.display(description="Статус")
    def status_label(self, obj):
        return obj.status

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        if request.user.is_superuser:
            return queryset
        return queryset.filter(author=request.user)

    def has_change_permission(self, request, obj=None):
        allowed = super().has_change_permission(request, obj)
        return allowed and (obj is None or request.user.is_superuser or obj.author_id == request.user.id)

    def has_delete_permission(self, request, obj=None):
        allowed = super().has_delete_permission(request, obj)
        return allowed and (obj is None or request.user.is_superuser or obj.author_id == request.user.id)


@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    class Media:
        js = ("events/banner-crop.js",)
        css = {"all": ("/site-events.css", "events/banner-crop.css")}

    def get_changeform_initial_data(self, request):
        return {**super().get_changeform_initial_data(request), "text_layout": True}

    list_display = ("title", "is_published", "publish_at", "expires_at", "sort_order", "author")
    list_filter = ("is_published", "publish_at", "expires_at")
    search_fields = ("title", "alt_text")
    ordering = ("sort_order", "-publish_at")
    readonly_fields = ("author", "created_at", "updated_at")
    fieldsets = (
        ("Текст афиши", {"fields": ("text_layout", "title", "eyebrow", "subtitle", "date_text", "link_url", "ticket_label")}),
        ("Изображение и кадрирование", {"fields": ("desktop_image", "mobile_image", "alt_text", "crop_x", "crop_y", "crop_zoom")}),
        ("Публикация", {"fields": ("is_published", "publish_at", "expires_at", "sort_order")}),
        ("Служебная информация", {"fields": ("author", "created_at", "updated_at"), "classes": ("collapse",)}),
    )

    def save_model(self, request, obj, form, change):
        if not obj.author_id:
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset if request.user.is_superuser else queryset.filter(author=request.user)

    def has_change_permission(self, request, obj=None):
        allowed = super().has_change_permission(request, obj)
        return allowed and (obj is None or request.user.is_superuser or obj.author_id == request.user.id)

    def has_delete_permission(self, request, obj=None):
        allowed = super().has_delete_permission(request, obj)
        return allowed and (obj is None or request.user.is_superuser or obj.author_id == request.user.id)
