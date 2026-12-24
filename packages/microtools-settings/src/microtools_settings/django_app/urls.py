from django.urls import path

from microtools_settings.django_app.views import get_setting_view

urlpatterns = [
    path("<str:key>/", get_setting_view, name="microtools-settings-get"),
]