from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Создаёт роль редактора событий"

    def handle(self, *args, **options):
        group, _ = Group.objects.get_or_create(name="Редакторы событий")
        permissions = Permission.objects.filter(
            content_type__app_label="events",
            codename__in=("add_event", "change_event", "delete_event", "view_event", "publish_event", "add_banner", "change_banner", "delete_banner", "view_banner"),
        )
        group.permissions.set(permissions)
        self.stdout.write(self.style.SUCCESS("Роль «Редакторы событий» настроена"))
