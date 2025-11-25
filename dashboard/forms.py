import datetime
from django import forms


inst_vars = (('AAAA', 'All Insititutions'),
             ('TNRH', 'Remand Homes'),
             ('TNRS', 'Rehabilitation Schools'),
             ('TNRR', 'Rescue Homes'),
             ('TNAP', 'Placement &amp; Assessment'),
             ('TNRC', 'Charitable Children Institution'))


county_vars = (('', 'National'),
               ('030', 'Baringo'),
               ('036', 'Bomet'),
               ('039', 'Bungoma'),
               ('040', 'Busia'),
               ('028', 'Elgeyo Marakwet'),
               ('014', 'Embu'),
               ('007', 'Garissa'),
               ('043', 'Homa Bay'),
               ('011', 'Isiolo'),
               ('034', 'Kajiado'),
               ('037', 'Kakamega'),
               ('035', 'Kericho'),
               ('022', 'Kiambu'),
               ('003', 'Kilifi'),
               ('020', 'Kirinyaga'),
               ('045', 'Kisii'),
               ('042', 'Kisumu'),
               ('015', 'Kitui'),
               ('002', 'Kwale'),
               ('031', 'Laikipia'),
               ('005', 'Lamu'),
               ('016', 'Machakos'),
               ('017', 'Makueni'),
               ('009', 'Mandera'),
               ('010', 'Marsabit'),
               ('012', 'Meru'),
               ('044', 'Migori'),
               ('001', 'Mombasa'),
               ('021', "Murang'a"),
               ('047', 'Nairobi'),
               ('032', 'Nakuru'),
               ('029', 'Nandi'),
               ('033', 'Narok'),
               ('046', 'Nyamira'),
               ('018', 'Nyandarua'),
               ('019', 'Nyeri'),
               ('025', 'Samburu'),
               ('041', 'Siaya'),
               ('006', 'Taita Taveta'),
               ('004', 'Tana River'),
               ('013', 'Thara Nithi'),
               ('026', 'Trans Nzoia'),
               ('023', 'Turkana'),
               ('027', 'Uasin Gishu'),
               ('038', 'Vihiga'),
               ('008', 'Wajir'),
               ('024', 'West Pokot'))

category_vars = (('', 'All Categories'),
                 ('CDIS', 'Abandoned'),
                 ('CDSA', 'Abduction'),
                 ('CLAB', 'Child Affected by HIV/AIDS'),
                 ('CORP', 'Child Delinquency'),
                 ('COSR', 'Child headed household'),
                 ('CTRF', 'Child Labour'),
                 ('CCCM', 'Child Marriage'),
                 ('CLCM', 'Child Mother'),
                 ('CSAB', 'Child offender'),
                 ('SCCI', 'Child of imprisoned parent (s)'),
                 ('CSAD', 'Child out of school'),
                 ('CSHV', 'Child pregnancy'),
                 ('CSDQ', 'Child radicalization'),
                 ('CCIP', 'Children on the streets'),
                 ('CCCT', 'Child truancy'),
                 ('CSCL', 'Child with disability'),
                 ('CCCP', 'Custody'),
                 ('CCDF', 'Defilement'),
                 ('CCDT', 'Destitution'),
                 ('CSCT', 'Disputed paternity'),
                 ('CSDS', 'Drug and Substance Abuse'),
                 ('CCEA', 'Emotional Abuse'),
                 ('CSCS', 'Female Genital Mutilation (FGM)'),
                 ('CSCU', 'Harmful cultural practice'),
                 ('CSDF', 'Incest'),
                 ('CSDP', 'Inheritance/Succession'),
                 ('CFGM', 'Internally displaced child'),
                 ('CHCP', 'Missing Child (Lost & Found)'),
                 ('CCMO', 'Mother Offer'),
                 ('CSIC', 'Neglect'),
                 ('CCOA', 'Online Abuse'),
                 ('CIDC', 'Orphaned Child'),
                 ('CLFC', 'Parental child abduction'),
                 ('CSNG', 'Physical abuse/violence'),
                 ('CPCA', 'Refugee Children'),
                 ('CPAV', 'Registration'),
                 ('CSRC', 'Sexual assault'),
                 ('CSRG', 'Sexual Exploitation and abuse'),
                 ('CSSA', 'Sick Child (Chronic Illness)'),
                 ('CSSO', 'Sodomy'),
                 ('CSTC', 'Trafficked child'),
                 ('CSUC', 'Unlawful confinement'))


class CaseLoad(forms.Form):
    """Class for case load reports forms."""

    def __init__(self, *args, **kwargs):
        """Constructor for override especially on fly data."""
        super(CaseLoad, self).__init__(*args, **kwargs)

        today = datetime.date.today()
        year = today.strftime('%Y')
        mwezi = today.strftime('%m')
        mwaka = (int(year) + 1) if int(mwezi) > 6 else int(year)
        years = [(yr, '%s/%s' % (yr, yr + 1)) for yr in range(2016, mwaka)]
        year_tuple = tuple(years)

        sel_year = forms.ChoiceField(
            choices=year_tuple,
            initial=year,
            widget=forms.Select(
                attrs={'class': 'form-control selectpicker',
                       'id': 'sel-year', 'data-size': '3',
                       'data-live-search': 'true',
                       'data-style': 'btn-white',
                       'autofocus': 'true'}))
        self.fields['sel_year'] = sel_year

    sel_institution = forms.ChoiceField(
        choices=inst_vars,
        widget=forms.Select(
            attrs={'class': 'form-control selectpicker',
                   'id': 'sel-institution', 'data-size': '3',
                   'data-live-search': 'true',
                   'data-style': 'btn-white',
                   'autofocus': 'true'}))

    sel_county = forms.ChoiceField(
        choices=county_vars,
        initial='',
        widget=forms.Select(
                attrs={'class': 'form-control selectpicker',
                       'id': 'sel-county', 'data-size': '10',
                       'data-live-search': 'true',
                       'data-style': 'btn-white',
                       'autofocus': 'true'}))

    sel_category = forms.ChoiceField(
        choices=category_vars,
        initial='',
        widget=forms.Select(
                attrs={'class': 'form-control selectpicker',
                       'id': 'sel-category', 'data-size': '5',
                       'data-live-search': 'true',
                       'data-style': 'btn-white',
                       'autofocus': 'true'}))
