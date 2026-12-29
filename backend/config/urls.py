from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("admin/", admin.site.urls),

    path(
        "api/v1/",
        include("apps.queries.urls")
    ),
]
