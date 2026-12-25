from django.urls import path

from microtools_files.django_app.views import file_url_view

urlpatterns = [
    path("<str:file_id>/url/", file_url_view, name="microtools-files-url"),
]
