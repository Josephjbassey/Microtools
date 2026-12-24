from django.urls import path

from microtools_notify.django_app.views import list_for_recipient_view

urlpatterns = [
    path("recipient/", list_for_recipient_view, name="microtools-notify-recipient"),
]
