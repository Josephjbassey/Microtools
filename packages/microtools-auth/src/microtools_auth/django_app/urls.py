from django.urls import path

from microtools_auth.django_app.views import (
    forgot_password_view,
    request_magic_link_view,
    reset_password_view,
    signin_view,
    signup_view,
    verify_magic_link_view,
)

urlpatterns = [
    path("signup/", signup_view, name="microtools-auth-signup"),
    path("signin/", signin_view, name="microtools-auth-signin"),
    path("password/forgot/", forgot_password_view, name="microtools-auth-forgot"),
    path("password/reset/", reset_password_view, name="microtools-auth-reset"),
    path("magic-link/request/", request_magic_link_view, name="microtools-auth-ml-request"),
    path("magic-link/verify/", verify_magic_link_view, name="microtools-auth-ml-verify"),
]
