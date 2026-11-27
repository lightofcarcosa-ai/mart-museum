from django.db.models.signals import post_delete
from django.db import transaction
from django.dispatch import receiver
from .models import Banner, Event


@receiver(post_delete, sender=Event)
def delete_event_image(sender, instance, using, **kwargs):
    delete_after_commit(instance.image, using)


@receiver(post_delete, sender=Banner)
def delete_banner_images(sender, instance, using, **kwargs):
    delete_after_commit(instance.desktop_image, using)
    delete_after_commit(instance.mobile_image, using)


def delete_after_commit(image, using):
    if not image:
        return
    name, storage = image.name, image.storage

    def remove():
        from django.db.models import Q
        if Event.objects.using(using).filter(image=name).exists():
            return
        if Banner.objects.using(using).filter(Q(desktop_image=name) | Q(mobile_image=name)).exists():
            return
        storage.delete(name)

    transaction.on_commit(remove, using=using, robust=True)
