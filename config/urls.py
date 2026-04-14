from django.conf import settings
from django.contrib import admin
from django.urls import path

from src.api.router import api

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
]

if settings.DEBUG:
    try:
        import debug_toolbar

        urlpatterns = [path("__debug__/", debug_toolbar.urls)] + urlpatterns
    except ImportError:
        pass
