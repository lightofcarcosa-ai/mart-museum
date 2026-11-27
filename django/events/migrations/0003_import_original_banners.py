from django.db import migrations


def import_banners(apps, schema_editor):
    Banner = apps.get_model("events", "Banner")
    banners = Banner.objects.using(schema_editor.connection.alias)
    banners.filter(sort_order__lt=2).update(sort_order=2)
    banners.bulk_create([
        Banner(
            title="Красота земная и небесная",
            alt_text="Красота земная и небесная. Дина Богусонова. 13.11.2026 — 10.01.2027. 12+.",
            desktop_image="bundled/bogusonova-desktop.CzKlAGU4_Z1a1Qy5.webp",
            mobile_image="bundled/bogusonova-mobile.CwOhGc_B_1z9hMH.webp",
            link_url="https://orenburg.kassir.ru/muzey/krasota-zemnaya-i-nebesnaya-vyistavka-dinyi-bogusonovoy#6823369",
            sort_order=0,
        ),
        Banner(
            title="От недр Земли — к энергии жизни",
            alt_text="От недр Земли — к энергии жизни. Выставка к 60-летию Оренбургского нефтегазоконденсатного месторождения. 12–28 ноября.",
            desktop_image="bundled/gazprom-desktop.D6judKOU_1nQgtc.webp",
            mobile_image="bundled/gazprom-mobile.BtV_CLxV_Z2o26dD.webp",
            link_url="https://orenburg.kassir.ru/muzey/vremennaya-ekspozitsiya-muzeya-sovremennogo-iskusstva-mart",
            sort_order=1,
        ),
    ])


class Migration(migrations.Migration):
    dependencies = [("events", "0002_alter_event_expires_at_banner")]
    operations = [migrations.RunPython(import_banners)]
