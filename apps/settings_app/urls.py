from django.urls import path
from django.views.generic import TemplateView
app_name = "settings_app"
urlpatterns = [path("", TemplateView.as_view(template_name="pages/module.html", extra_context={"page_title": "Settings"}), name="overview")]
