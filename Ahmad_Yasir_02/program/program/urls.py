from cms.sitemaps import CMSSitemap
from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from web.views import home_view, kontak_view

admin.autodiscover()

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home_view, name="home"),
    path("kontak/", kontak_view, name="kontak"),
]

urlpatterns += i18n_patterns(
    path("", include("cms.urls")),
)

# This is only needed when using runserver.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
