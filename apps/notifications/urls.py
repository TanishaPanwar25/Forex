from django.urls import path
from django.views.generic import TemplateView
app_name = "notifications"
urlpatterns = [path("", TemplateView.as_view(template_name="pages/module.html", extra_context={"page_title": "Notifications"}), name="overview")]
