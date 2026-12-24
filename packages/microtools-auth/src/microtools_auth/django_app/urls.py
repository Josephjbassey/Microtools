from django.urls import path

from microtools_auth.django_app.views import (
    request_magic_link_view,
    verify_magic_link_view,
)

urlpatterns = [
    path("magic-link/request/", request_magic_link_view, name="microtools-auth-ml-request"),
    path("magic-link/verify/", verify_magic_link_view, name="microtools-auth-ml-verify"),
]
