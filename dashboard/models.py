# -*- coding: utf-8 -*-
import uuid

from django.db import models
from django.utils import timezone

# Create your models here.


class CaseData(models.Model):
    """Model for Persons details."""
    case_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False)
    case_serial = models.CharField(max_length=50, null=True, blank=True)
    case_year = models.IntegerField()
    case_month = models.IntegerField()
    case_quota = models.IntegerField()
    case_count = models.IntegerField(default=1)
    county_id = models.CharField(max_length=3)
    county = models.CharField(max_length=50)
    sub_county_id = models.CharField(max_length=3, null=True, blank=True)
    sub_county = models.CharField(max_length=100, null=True, blank=True)
    case_date = models.DateField()
    case_category_id = models.CharField(max_length=5)
    case_category = models.CharField(max_length=100, null=True, blank=True)
    sex_id = models.CharField(max_length=4, null=True, blank=True,
                              choices=[('SMAL', 'Male'), ('SFEM', 'Female')])
    sex = models.CharField(max_length=10, null=True, blank=True)
    age_range = models.CharField(max_length=20, null=True, blank=True)
    intervention_id = models.CharField(max_length=5, null=True, blank=True)
    intervention = models.CharField(max_length=150, null=True, blank=True)
    dob = models.DateField(null=True, blank=True)
    age = models.IntegerField(default=0)
    created_at = models.DateTimeField(
        default=timezone.now, null=True, blank=True)

    class Meta:
        db_table = 'case_data'


class PopulationData(models.Model):
    """Model for Persons details."""
    pop_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False)
    county_id = models.CharField(max_length=3)
    county = models.CharField(max_length=50)
    households = models.IntegerField()
    area_sq = models.IntegerField()
    pop_density = models.DecimalField(decimal_places=1, max_digits=5)
    male = models.IntegerField()
    female = models.IntegerField()
    totals = models.IntegerField()
    created_at = models.DateTimeField(
        default=timezone.now, null=True, blank=True)

    class Meta:
        db_table = 'population_data'


class InstitutionsData(models.Model):
    """Model for Persons details."""
    inst_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False)
    type_id = models.CharField(max_length=4)
    name = models.CharField(max_length=100)
    latitude = models.DecimalField(decimal_places=6, max_digits=9)
    longitude = models.DecimalField(decimal_places=6, max_digits=9)
    male = models.IntegerField()
    female = models.IntegerField()
    created_at = models.DateTimeField(
        default=timezone.now, null=True, blank=True)
    updated_at = models.DateTimeField(
        default=timezone.now, null=True, blank=True)

    class Meta:
        db_table = 'institution_data'


class CaseIntervention(models.Model):
    """Model for Persons details."""
    case_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False)
    case_year = models.IntegerField()
    case_month = models.IntegerField()
    case_quota = models.IntegerField()
    case_count = models.IntegerField(default=1)
    county_id = models.CharField(max_length=3)
    county = models.CharField(max_length=50)
    sub_county_id = models.CharField(max_length=3, null=True, blank=True)
    sub_county = models.CharField(max_length=100, null=True, blank=True)
    case_date = models.DateField()
    sex_id = models.CharField(max_length=4, null=True, blank=True,
                              choices=[('SMAL', 'Male'), ('SFEM', 'Female')])
    sex = models.CharField(max_length=10, null=True, blank=True)
    age_range = models.CharField(max_length=20, null=True, blank=True)
    intervention_id = models.CharField(max_length=5, null=True, blank=True)
    intervention = models.CharField(max_length=150, null=True, blank=True)
    created_at = models.DateTimeField(
        default=timezone.now, null=True, blank=True)

    class Meta:
        db_table = 'case_intervention'


class RPTCaseLoad(models.Model):
    """Model for Organisational Units details."""

    case_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False)
    case_serial = models.CharField(max_length=50, null=False)
    case_reporter_id = models.CharField(max_length=4)
    case_reporter = models.CharField(max_length=250)
    case_perpetrator_id = models.CharField(max_length=4, null=True)
    case_perpetrator = models.CharField(max_length=250, null=True)
    case_category_id = models.CharField(max_length=4)
    case_category = models.CharField(max_length=250)
    date_of_event = models.DateField(default=timezone.now)
    place_of_event_id = models.CharField(max_length=4)
    place_of_event = models.CharField(max_length=250)
    sex_id = models.CharField(max_length=4)
    sex = models.CharField(max_length=10)
    dob = models.DateField(default=timezone.now, null=True)
    county_id = models.IntegerField(default=0, null=True)
    county = models.CharField(max_length=250, null=True)
    sub_county_id = models.IntegerField(default=0, null=True)
    sub_county = models.CharField(max_length=250, null=True)
    org_unit_id = models.IntegerField(default=0, null=True)
    org_unit_name = models.CharField(max_length=250, null=True)
    case_status = models.IntegerField(null=False)
    intervention_id = models.CharField(max_length=4, null=True)
    intervention = models.CharField(max_length=250, null=True)
    case_year = models.IntegerField(default=0)
    case_month = models.IntegerField(default=0)
    case_quota = models.IntegerField(default=0)
    case_count = models.IntegerField(default=1)
    age_range = models.CharField(max_length=20, null=True, blank=True)
    knbs_age_range = models.CharField(max_length=20, null=True, blank=True)
    age = models.IntegerField(default=0, null=True)
    case_date = models.DateField(null=True, default=timezone.now)
    system_date = models.DateField(null=True, default=timezone.now)
    is_void = models.BooleanField(default=False)

    class Meta:
        """Override table details."""

        db_table = 'rpt_case_load'
        verbose_name = 'Protection Case data'
        verbose_name_plural = 'Protection Cases data'

    def __unicode__(self):
        """To be returned by admin actions."""
        return self.case_serial


class Visitors(models.Model):
    """Model to handle visitors."""
    visitor = models.UUIDField(max_length=100, primary_key=True, db_index=True)
    ip_address = models.GenericIPAddressField(
        protocol='both', db_index=True)
    browser = models.CharField(max_length=255)
    visit_count = models.PositiveIntegerField(verbose_name='Visit Count')
    first_timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    visit_timestamp = models.DateTimeField(auto_now_add=True, db_index=True)

    @property
    def visits(self):
        """To return visit values."""
        return self.visit_count

    class Meta:
        """Override table details."""

        db_table = 'rpt_case_load_visit'
        verbose_name = 'Protection Case Visit'
        verbose_name_plural = 'Protection Cases Visits'

    def __unicode__(self):
        """To be returned by admin actions."""
        return self.visitor


class RPTIPopulation(models.Model):
    """Model for Institution Population."""

    case_id = models.UUIDField(default=uuid.uuid4)
    case_serial = models.CharField(max_length=40, null=False)
    person_id = models.IntegerField()
    admission_number = models.CharField(max_length=40, null=False)
    org_unit_id = models.IntegerField()
    org_unit_name = models.CharField(max_length=250, null=True)
    org_unit_type_id = models.CharField(max_length=4, null=True)
    org_unit_type = models.CharField(max_length=250, null=True)
    sex_id = models.CharField(max_length=4)
    sex = models.CharField(max_length=10)
    dob = models.DateField(default=timezone.now, null=True)
    age = models.IntegerField(default=0, null=True)
    age_now = models.IntegerField(default=0, null=True)
    age_range = models.CharField(max_length=20, null=True, blank=True)
    knbs_age_range = models.CharField(max_length=20, null=True, blank=True)
    admission_date = models.DateField(default=timezone.now)
    admission_type_id = models.CharField(max_length=4)
    admission_type = models.CharField(max_length=250)
    admission_reason_id = models.CharField(max_length=4)
    admission_reason = models.CharField(max_length=250)
    case_status_id = models.IntegerField(null=False, default=1)
    case_status = models.CharField(max_length=20, null=False)
    case_category_id = models.CharField(max_length=4)
    case_category = models.CharField(max_length=250)
    sub_category_id = models.CharField(max_length=4)
    sub_category = models.CharField(max_length=250)
    discharge_date = models.DateField(null=True, default=timezone.now)
    discharge_type_id = models.CharField(max_length=4, null=True)
    discharge_type = models.CharField(max_length=250, null=True)
    county_id = models.IntegerField(default=0)
    county = models.CharField(max_length=250, null=True)
    sub_county_id = models.IntegerField(default=0)
    sub_county = models.CharField(max_length=250, null=True)
    system_date = models.DateField(null=True, default=timezone.now)
    system_timestamp = models.DateTimeField(null=True, default=timezone.now)
    is_void = models.BooleanField(default=False)

    class Meta:
        """Override table details."""

        db_table = 'rpt_inst_population'
        verbose_name = 'Population Report'
        verbose_name_plural = 'Population Reports'

    def __unicode__(self):
        """To be returned by admin actions."""
        return self.case_serial
