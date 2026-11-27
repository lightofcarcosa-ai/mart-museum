import time

from django.core.management.base import BaseCommand
from django.db import OperationalError, close_old_connections
from django.utils import timezone
from events.models import Banner, Event


class Command(BaseCommand):
    help = "Удаляет события, у которых истёк срок публикации"

    def add_arguments(self, parser):
        parser.add_argument("--watch", action="store_true")

    def handle(self, *args, **options):
        while True:
            try:
                close_old_connections()
                now = timezone.now()
                for model in (Event, Banner):
                    _, counts = model.objects.filter(expires_at__lte=now).delete()
                    count = counts.get(model._meta.label, 0)
                    if count:
                        self.stdout.write(f"{model._meta.verbose_name_plural}: удалено {count}")
            except OperationalError as error:
                if not options["watch"]:
                    raise
                self.stderr.write(str(error))
            if not options["watch"]:
                return
            time.sleep(60)
