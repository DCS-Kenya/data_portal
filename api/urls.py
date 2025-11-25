from django.urls import path
import api.views as views

pms = "(?P<area_id>[0-9]{3})/(?P<cat_id>[a-zA-Z]{4})/"
pms += "(?P<year>[0-9]{4})/(?P<mon>[0-9A-Za-z]{3})/$"
sis = "(?P<area_id>[0-9]{3})/(?P<cat_id>[a-zA-Z]{4})$"

urlpatterns = [
    path('$', views.home, name='api_home'),
    # path('cl/(?P<cat>[A-Z{4}\Z]+)/$', views.case_load, name='case_load'),
    path('cl/%s' % pms, views.case_load, name='case_load'),
    path('cd/%s' % pms, views.case_data, name='cat_data'),
    path('gd/%s' % pms, views.gender_data, name='gen_data'),
    path('co/%s' % pms, views.county_data, name='cou_data'),
    path('cf/%s' % pms, views.casef_data, name='catf_data'),
    path('ct/%s' % pms, views.cl_data, name='cl_data'),
    path('mp/%s' % pms, views.map_data, name='map_data'),
    path('tc/%s' % pms, views.tcounty_data, name='tcounty_data'),
    path('it/%s' % pms, views.intv_data, name='intv_data'),
    path('ad/%s' % pms, views.adopt_data, name='adopt_data'),
    path('tf/%s' % pms, views.traffic_data, name='traffic_data'),
    path('sid/%s' % sis, views.si_data, name='si_data'),
    path('sip/%s' % sis, views.si_pop, name='si_pop'),

    # path('ct/(?P<area_id>[0-9{3}\Z]+)/$', views.cat_data, name='cat_data'),
    path('cs/$', views.case_summary, name='case_summary'),
    path('cld/$', views.case_dataset, name='case_dataset'),
    path('map/$', views.mapdata, name='mapdata'),
    path('pivot/$', views.pivot, name='pivot'),
    path('county/(?P<cou_id>[0-9]{3})/', views.county_map, name='county_map'),
]
