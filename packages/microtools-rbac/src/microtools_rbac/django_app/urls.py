from django.urls import path

from microtools_rbac.django_app.views import check_permission_view

urlpatterns = [
    path("check/", check_permission_view, name="microtools-rbac-check"),
]
