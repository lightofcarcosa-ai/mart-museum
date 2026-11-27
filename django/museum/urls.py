from django.contrib import admin
from django.urls import path, re_path
from events import views


admin.site.site_header = "М’АРТ — управление сайтом"
admin.site.site_title = "М’АРТ"
admin.site.index_title = "Администрирование"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/events/", views.events_api, name="events_api"),
    path("api/banners/", views.banners_api, name="banners_api"),
    path("photos/<path:path>", views.carousel_photo, name="carousel_photo"),
    path("media/<path:path>", views.media_file, name="media_file"),
    path("", views.home, name="home"),
    re_path(r"^(?P<path>.+)$", views.site_file, name="site_file"),
]
