from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.dashboard.urls")),
    path("auth/", include("apps.accounts.urls")),
    path("authentication/", include(("apps.users.urls", "users"), namespace="authentication")),
    path("users/", include("apps.users.urls")),
    path("wallet/", include("apps.wallet.urls")),
    path("payments/", include("apps.payments.urls")),
    path("orders/", include("apps.orders.urls")),
    path("currencies/", include("apps.currencies.urls")),
    path("reports/", include("apps.reports.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("settings/", include("apps.settings_app.urls")),
    path("errors/404/", TemplateView.as_view(template_name="errors/404.html"), name="error_404"),
    path("maintenance/", TemplateView.as_view(template_name="errors/maintenance.html"), name="maintenance"),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
