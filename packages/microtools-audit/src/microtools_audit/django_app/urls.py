from django.urls import path

from microtools_audit.django_app.views import recent_audits

app_name = "microtools_audit"

urlpatterns = [
    path("recent/", recent_audits, name="recent"),
]