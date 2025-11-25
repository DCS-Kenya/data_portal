"""
URL configuration for data_portal project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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
from django.urls import path, include
from dashboard import views as dashboard_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_views.index, name='index'),
    path('institutions/', dashboard_views.institutions, name='institutions'),
    path('pssb/', dashboard_views.bursary, name='bursary'),
    path('pivot/', dashboard_views.case_pivot, name='case_pivot'),
    path('cp/', dashboard_views.cp_data, name='cpdata'),
    path('api/v1/', include('api.urls')),
    path('api/v2/', include('api.urls')),
    path('data/', include('dashboard.urls')),
    path('archive/', dashboard_views.archive, name='archive'),
    path('missing-children/', dashboard_views.missing_child, name='missing_child'),
    path('map/', dashboard_views.maps, name='map'),
]
