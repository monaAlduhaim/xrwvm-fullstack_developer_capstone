from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from django.views.decorators.csrf import ensure_csrf_cookie

urlpatterns = [
    path("admin/", admin.site.urls),
    path("djangoapp/", include("djangoapp.urls")),
    path("about/", TemplateView.as_view(template_name="About.html")),
    path("contact/", TemplateView.as_view(template_name="Contact.html")),
    path("dealers", TemplateView.as_view(template_name="Dealers.html"), name="dealers"),
    path("login", TemplateView.as_view(template_name="index.html")),
    path(
        "postreview/<int:id>",
        ensure_csrf_cookie(TemplateView.as_view(template_name="index.html")),
    ),
    path("", TemplateView.as_view(template_name="Home.html")),
    path("dealer/<int:dealer_id>", TemplateView.as_view(template_name="DealerDetails.html")),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)