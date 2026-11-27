import mimetypes
import re
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageOps
from django.conf import settings
from django.db.models import Q
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET
from .models import Banner, Event


SITE_DIR = settings.BASE_DIR / "site"
BUNDLED_BANNERS = {
    "bogusonova-desktop.CzKlAGU4_Z1a1Qy5.webp",
    "bogusonova-mobile.CwOhGc_B_1z9hMH.webp",
    "gazprom-desktop.D6judKOU_1nQgtc.webp",
    "gazprom-mobile.BtV_CLxV_Z2o26dD.webp",
}


def media_location(name):
    prefix, _, filename = name.partition("/")
    if prefix == "bundled" and filename in BUNDLED_BANNERS:
        return SITE_DIR, filename
    return settings.MEDIA_ROOT, name


def image_exists(image):
    if not image:
        return False
    root, name = media_location(image.name)
    return (Path(root) / name).is_file()


def _safe_file(root: Path, relative_path: str) -> Path:
    root = Path(root)
    target = (root / relative_path).resolve()
    if root.resolve() not in target.parents and target != root.resolve():
        raise Http404
    if not target.is_file():
        raise Http404
    return target


def _file_response(path: Path):
    content_type, _ = mimetypes.guess_type(path.name)
    return FileResponse(path.open("rb"), content_type=content_type or "application/octet-stream")


@lru_cache(maxsize=24)
def banner_preview(path, modified_ns, width):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image)
        image.thumbnail((width, width), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.convert("RGBA" if image.has_transparency_data else "RGB").save(
            buffer, "WEBP", quality=85, method=3
        )
        return buffer.getvalue()


@require_GET
def home(request):
    html = _safe_file(SITE_DIR, "index.html").read_text(encoding="utf-8")
    events = list(Event.objects.visible())
    for event in events:
        if event.image and not event.image.storage.exists(event.image.name):
            event.image = None
    cards = render_to_string("event_cards.html", {"events": events})
    html = re.sub(r'(<ul class="news__list[^>]*>).*?(</ul>)',
                  lambda m: m[1] + cards + m[2], html, count=1, flags=re.S)
    banners = [banner for banner in Banner.objects.visible() if image_exists(banner.desktop_image)]
    for banner in banners:
        if not image_exists(banner.mobile_image):
            banner.mobile_image = None
    slides = render_to_string("banner_slides.html", {"banners": banners})
    dots = render_to_string("banner_dots.html", {"positions": range(len(banners))})
    html = re.sub(r'(<ul class="bn__track"[^>]*>).*?(</ul>)',
                  lambda m: m[1] + slides + m[2], html, count=1, flags=re.S)
    html = re.sub(r'(<div class="bn__dots"[^>]*>).*?(</div>)',
                  lambda m: m[1] + dots + m[2], html, count=1, flags=re.S)
    if len(banners) < 2:
        html = html.replace('<div class="bn__nav"', '<div hidden class="bn__nav"', 1)
    if not banners:
        html = html.replace('<section class="bnr"', '<section hidden class="bnr"', 1)
    html = html.replace("</head>", '<link rel="stylesheet" href="/site-events.css"></head>')
    response = HttpResponse(html)
    response["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


@require_GET
def site_file(request, path):
    if path == "index.html":
        return redirect("home")
    if "/" in path or "\\" in path or path.startswith(".") or Path(path).suffix.lower() not in {
        ".html", ".css", ".js", ".jpg", ".jpeg", ".png", ".webp", ".svg",
        ".woff2", ".mp4", ".pdf", ".txt", ".xml", ".ico",
    }:
        raise Http404
    response = _file_response(_safe_file(SITE_DIR, path))
    if path in {"site-events.js", "site-events.css", "site-banners.js"}:
        response["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return response


@require_GET
def media_file(request, path):
    if Path(path).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".bmp", ".ico", ".tif", ".tiff"}:
        raise Http404
    event_match = Q(image=path)
    banner_match = Q(desktop_image=path) | Q(mobile_image=path)
    allowed = Event.objects.visible().filter(event_match).exists() or Banner.objects.visible().filter(banner_match).exists()
    user = request.user
    if not allowed and user.is_staff and user.is_active:
        for model, match in ((Event, event_match), (Banner, banner_match)):
            if user.has_perm(f"events.view_{model._meta.model_name}"):
                owned = model.objects.all() if user.is_superuser else model.objects.filter(author=user)
                if owned.filter(match).exists():
                    allowed = True
                    break
    if not allowed:
        raise Http404
    file_path = _safe_file(*media_location(path))
    preview_width = {"desktop": 1920, "mobile": 960}.get(request.GET.get("size") or request.GET.get("banner"))
    if preview_width and path.startswith("banners/"):
        try:
            preview = banner_preview(file_path, file_path.stat().st_mtime_ns, preview_width)
            response = HttpResponse(preview, content_type="image/webp")
        except (OSError, ValueError, Image.DecompressionBombError):
            response = _file_response(file_path)
    else:
        response = _file_response(file_path)
    response["Cache-Control"] = "private, no-store"
    return response


@require_GET
def carousel_photo(request, path):
    prefix, _, filename = path.partition("/")
    if prefix not in {"uploads", "bundled"} or not filename:
        raise Http404
    original = "banners" if prefix == "uploads" else "bundled"
    return media_file(request, f"{original}/{filename}")


@require_GET
def events_api(request):
    items = []
    for event in Event.objects.visible():
        items.append({
            "id": event.pk,
            "title": event.title,
            "summary": event.summary,
            "details": event.details,
            "category": event.category,
            "date": event.event_date_text,
            "image": event.image.url if event.image else "",
            "url": event.public_url,
            "link_text": event.link_text,
        })
    response = JsonResponse({"events": items})
    response["Cache-Control"] = "no-store"
    return response


@require_GET
def banners_api(request):
    items = []
    for banner in Banner.objects.visible().exclude(desktop_image=""):
        items.append({
            "id": banner.pk,
            "title": banner.title,
            "desktop_image": banner.desktop_image.url,
            "mobile_image": banner.mobile_image.url if banner.mobile_image else banner.desktop_image.url,
            "url": banner.public_url,
            "alt": banner.alt_text or banner.title,
        })
    response = JsonResponse({"banners": items})
    response["Cache-Control"] = "no-store"
    return response
