from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.utils import timezone
from urllib.parse import urlsplit


def public_http_url(value):
    try:
        url = urlsplit(value)
    except ValueError:
        return ""
    return value if url.scheme in {"http", "https"} and url.hostname else ""


class EventQuerySet(models.QuerySet):
    def visible(self):
        now = timezone.now()
        return self.filter(is_published=True, publish_at__lte=now).filter(
            models.Q(expires_at__isnull=True) | models.Q(expires_at__gt=now)
        )


class Event(models.Model):
    crop_zoom = models.PositiveSmallIntegerField("Масштаб кадра (%)", default=100, validators=[MinValueValidator(100), MaxValueValidator(250)])

    crop_x = models.PositiveSmallIntegerField("Кадр по горизонтали (%)", default=50, validators=[MaxValueValidator(100)])
    crop_y = models.PositiveSmallIntegerField("Кадр по вертикали (%)", default=50, validators=[MaxValueValidator(100)])

    @property
    def public_url(self):
        return public_http_url(self.ticket_url)

    title = models.CharField("Заголовок", max_length=200)
    summary = models.TextField("Краткое описание")
    details = models.TextField("Полный текст", blank=True)
    category = models.CharField("Категория", max_length=80, blank=True)
    event_date_text = models.CharField("Дата для посетителей", max_length=120, blank=True, help_text="Например: 12–28 ноября")
    image = models.ImageField("Изображение", upload_to="events/%Y/%m/")
    ticket_url = models.URLField("Ссылка на билет или подробности", blank=True)
    link_text = models.CharField("Текст кнопки", max_length=80, default="Подробнее")
    publish_at = models.DateTimeField("Опубликовать", default=timezone.now)
    expires_at = models.DateTimeField(
        "Снять с публикации и удалить",
        null=True,
        blank=True,
        help_text="Оставьте пустым, если событие не нужно удалять автоматически.",
    )
    is_published = models.BooleanField("Опубликовано", default=True)
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Автор", null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ("sort_order", "-publish_at")
        verbose_name = "событие"
        verbose_name_plural = "события"
        permissions = [("publish_event", "Может публиковать события")]

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.expires_at and self.publish_at and self.expires_at <= self.publish_at:
            raise ValidationError({
                "expires_at": "Дата удаления должна быть позже даты публикации. Оставьте поле пустым, если таймер не нужен."
            })

    @property
    def status(self):
        now = timezone.now()
        if not self.is_published:
            return "Черновик"
        if self.publish_at > now:
            return "Запланировано"
        if self.expires_at and self.expires_at <= now:
            return "Просрочено"
        return "Опубликовано"


class Banner(models.Model):
    @property
    def desktop_photo_url(self):
        return self._photo_url(self.desktop_image)

    @property
    def mobile_photo_url(self):
        return self._photo_url(self.mobile_image or self.desktop_image)

    @staticmethod
    def _photo_url(image):
        from django.urls import reverse
        path = image.name.removeprefix("banners/")
        if path != image.name:
            return reverse("carousel_photo", args=[f"uploads/{path}"])
        if path.startswith("bundled/"):
            return reverse("carousel_photo", args=[path])
        return image.url

    text_layout = models.BooleanField("Афиша с текстом", default=False)
    eyebrow = models.CharField("Тип события и возраст", max_length=80, blank=True)
    subtitle = models.CharField("Подзаголовок", max_length=200, blank=True)
    date_text = models.CharField("Даты события для посетителей", max_length=100, blank=True)
    ticket_label = models.CharField("Текст кнопки", max_length=40, blank=True, default="Купить билет")
    crop_x = models.PositiveSmallIntegerField("Кадр по горизонтали", default=50, validators=[MaxValueValidator(100)])
    crop_y = models.PositiveSmallIntegerField("Кадр по вертикали", default=50, validators=[MaxValueValidator(100)])
    crop_zoom = models.PositiveSmallIntegerField("Масштаб кадра (%)", default=100, validators=[MinValueValidator(100), MaxValueValidator(250)])

    @property
    def public_url(self):
        return public_http_url(self.link_url)

    title = models.CharField("Название", max_length=200)
    desktop_image = models.ImageField("Изображение для компьютера", upload_to="banners/%Y/%m/")
    mobile_image = models.ImageField("Изображение для телефона", upload_to="banners/%Y/%m/", blank=True, help_text="Необязательно. Если не задано, используется изображение для компьютера.")
    link_url = models.URLField("Ссылка", blank=True)
    alt_text = models.CharField("Описание изображения", max_length=300, blank=True)
    publish_at = models.DateTimeField("Опубликовать", default=timezone.now)
    expires_at = models.DateTimeField("Снять с публикации и удалить", null=True, blank=True, help_text="Оставьте пустым, если баннер не нужно удалять автоматически.")
    is_published = models.BooleanField("Опубликовано", default=True)
    sort_order = models.PositiveIntegerField("Порядок", default=0)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="Автор", null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ("sort_order", "-publish_at")
        verbose_name = "баннер верхнего слайдера"
        verbose_name_plural = "верхний слайдер"

    def __str__(self):
        return self.title

    def clean(self):
        super().clean()
        if self.expires_at and self.publish_at and self.expires_at <= self.publish_at:
            raise ValidationError({"expires_at": "Дата удаления должна быть позже даты публикации."})
