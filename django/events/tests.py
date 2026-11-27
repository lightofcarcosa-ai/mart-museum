from datetime import timedelta
from tempfile import TemporaryDirectory
from io import BytesIO

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .models import Banner, Event


class SiteTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        media_settings = override_settings(MEDIA_ROOT=folder.name)
        media_settings.enable()
        self.addCleanup(media_settings.disable)
        self.image = default_storage.save("events/check.png", ContentFile(b"test file"))

    def test_publication_and_media(self):
        event = Event.objects.create(title="Example & Museum", image=self.image, is_published=False)
        path = event.image.url
        self.assertEqual(self.client.get(path).status_code, 404)
        event.is_published = True
        event.save()
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        response.close()
        self.assertContains(self.client.get("/"), "Example &amp; Museum")
        self.assertRedirects(self.client.get("/index.html"), "/")
        event.expires_at = timezone.now() - timedelta(seconds=1)
        event.save()
        self.assertNotContains(self.client.get("/"), "Example &amp; Museum")
        self.assertEqual(self.client.get(path).status_code, 404)
        with self.captureOnCommitCallbacks(execute=True):
            call_command("purge_expired_events")
        self.assertFalse(Event.objects.filter(pk=event.pk).exists())
        self.assertFalse(default_storage.exists(self.image))

    def test_banner_fallback_single_and_multiple(self):
        self.assertContains(self.client.get("/"), 'data-bn-dot="1"')
        Banner.objects.create(title="New banner", desktop_image=self.image)
        response = self.client.get("/")
        self.assertContains(response, 'alt="New banner"')
        self.assertContains(response, 'class="bn__slide" data-astro-cid-ahypzo3d')
        self.assertContains(response, 'class="bn__link" data-astro-cid-ahypzo3d')
        self.assertContains(response, 'data-bn-dot="2"')
        self.assertContains(response, 'class="bn__slide"', count=3)
        Banner.objects.create(title="Second banner", desktop_image=self.image, mobile_image=self.image)
        response = self.client.get("/")
        self.assertContains(response, 'data-bn-dot="3"')
        self.assertContains(response, 'media="(max-width: 767px)" srcset=')
        self.assertNotContains(response, 'hidden class="bn__nav"')

    def test_editor_permissions_and_csrf(self):
        call_command("setup_roles")
        users = get_user_model()
        editor = users.objects.create_user("editor", is_staff=True)
        editor.groups.add(Group.objects.get(name="Редакторы событий"))
        owner = users.objects.create_superuser("owner")
        event = Event.objects.create(title="Owner entry", author=owner, image=self.image, is_published=False)
        url = f"/admin/events/event/{event.pk}/change/"
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(editor)
        self.assertNotContains(self.client.get("/admin/events/event/"), "Owner entry")
        self.assertEqual(self.client.get(event.image.url).status_code, 404)
        self.assertEqual(self.client.get("/admin/auth/user/").status_code, 403)
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(owner)
        self.assertEqual(csrf_client.post(url, {}).status_code, 403)

    def test_admin_upload_edit_unpublish_and_delete(self):
        self.client.force_login(get_user_model().objects.create_superuser("admin"))
        now = timezone.localtime()
        common = {
            "title": "Admin workflow", "sort_order": 0, "is_published": "on",
            "publish_at_0": now.date().isoformat(),
            "publish_at_1": now.strftime("%H:%M:%S"),
        }
        for model, field, extra in (
            (Event, "image", {"summary": "Description", "link_text": "Details", "crop_x": 25, "crop_y": 75, "crop_zoom": 150}),
            (Banner, "desktop_image", {
                "text_layout": "on", "crop_x": 35, "crop_y": 70, "crop_zoom": 145,
                "date_text": "1–5 декабря", "link_url": "https://example.com/tickets",
            }),
        ):
            with self.subTest(model=model):
                existing = model.objects.count()
                root = f"/admin/events/{model._meta.model_name}/"
                buffer = BytesIO()
                Image.new("RGB", (16, 16)).save(buffer, format="PNG")
                image = SimpleUploadedFile("admin.png", buffer.getvalue(), content_type="image/png")
                response = self.client.post(root + "add/", {**common, **extra, field: image})
                self.assertEqual(response.status_code, 302, getattr(response, "context_data", {}) and response.context["adminform"].form.errors)
                entry = model.objects.get(title="Admin workflow")
                self.assertTrue(model.objects.visible().filter(pk=entry.pk).exists())
                if model is Event:
                    self.assertContains(self.client.get("/"), "--event-crop-x:25%;--event-crop-y:75%;--event-crop-zoom:150%;")
                if model is Banner:
                    home = self.client.get("/")
                    self.assertContains(home, 'class="banner-story"')
                    self.assertContains(home, "--crop-x:35%;--crop-y:70%;--crop-zoom:145%;")
                    self.assertContains(home, "1–5 декабря")
                    self.assertContains(home, "https://example.com/tickets")
                changed = {**common, **extra, "title": "Edited draft"}
                changed.pop("is_published")
                self.assertEqual(self.client.post(f"{root}{entry.pk}/change/", changed).status_code, 302)
                entry.refresh_from_db()
                self.assertEqual(entry.title, "Edited draft")
                self.assertFalse(entry.is_published)
                with self.captureOnCommitCallbacks(execute=True):
                    response = self.client.post(f"{root}{entry.pk}/delete/", {"post": "yes"})
                self.assertEqual(response.status_code, 302)
                self.assertEqual(model.objects.count(), existing)
