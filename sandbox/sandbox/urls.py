"""
URL configuration for sandbox project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path("audit/", include("microtools_audit.django_app.urls")),
    path("notify/", include("microtools_notify.django_app.urls")),
    path("settings/", include("microtools_settings.django_app.urls")),
    path("auth/", include("microtools_auth.django_app.urls")),
    path("rbac/", include("microtools_rbac.django_app.urls")),
    path("files/", include("microtools_files.django_app.urls")),
]
