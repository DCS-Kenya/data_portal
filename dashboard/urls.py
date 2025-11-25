from django.urls import path
from dashboard import views

urlpatterns = [
    path('c/(?P<county_id>[0-9]{3})/',
        views.county_data, name='county_data'),
    # url(r'^si/(?P<county_id>[0-9{3}\Z]+)/$',
    # views.institutions, name='institutions'), (?P<year>[0-9]{4})
]
