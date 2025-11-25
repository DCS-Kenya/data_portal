# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.contrib import admin

# Register your models here.

from .models import (
    CaseData, PopulationData, InstitutionsData, Visitors)


class CaseDataAdmin(admin.ModelAdmin):
    """Register persons admin."""

    search_fields = ['case_id']
    list_display = ['case_id', 'county', 'sub_county', 'case_date',
                    'sex', 'age_range', 'case_category']
    readonly_fields = ['case_id']
    list_filter = ['case_date', 'sex', 'age_range', 'county', 'sub_county']


admin.site.register(CaseData, CaseDataAdmin)


class PopDataAdmin(admin.ModelAdmin):
    """Register persons admin."""

    search_fields = ['county']
    list_display = ['pop_id', 'county_id', 'county', 'households', 'female',
                    'male', 'totals', ]
    readonly_fields = ['pop_id']
    list_filter = ['created_at']


admin.site.register(PopulationData, PopDataAdmin)


class InstitutionsDataAdmin(admin.ModelAdmin):
    """Register persons admin."""

    search_fields = ['name']
    list_display = ['inst_id', 'type_id', 'name', 'latitude',
                    'longitude', 'female', 'male']
    readonly_fields = ['inst_id']
    list_filter = ['created_at', 'type_id']


admin.site.register(InstitutionsData, InstitutionsDataAdmin)


class VisitorsAdmin(admin.ModelAdmin):
    """Register persons admin."""

    search_fields = ['ip_address']
    list_display = ['visitor', 'visit_count']
    list_filter = ['first_timestamp']


admin.site.register(Visitors, VisitorsAdmin)
