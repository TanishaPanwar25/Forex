from django.urls import path
from django.views.generic import TemplateView
app_name = "orders"
urlpatterns = [path("", TemplateView.as_view(template_name="pages/module.html", extra_context={"page_title": "Orders"}), name="list")]
