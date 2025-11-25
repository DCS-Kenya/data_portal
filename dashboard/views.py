import datetime
from django.shortcuts import render

from api.functions import get_params, get_case_loads
from .functions import handle_visits, get_visits
from .parameters import PARAMS
from .forms import CaseLoad


def index(request):
    data = {'title': 'National', 'level': 'National'}
    handle_visits(request)
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    form = CaseLoad()
    return render(request, 'dashboard/home.html',
                  {'data': data, 'visits': visits, 'today': today,
                   'mwaka': mwaka, 'form': form})


def archive(request):
    data = {'title': 'National', 'level': 'National'}
    handle_visits(request)
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    form = CaseLoad()
    return render(request, 'dashboard/archive.html',
                  {'data': data, 'visits': visits, 'today': today,
                   'mwaka': mwaka, 'form': form})


def institutions(request):
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    todate = today - datetime.timedelta(days=today.weekday(), weeks=0)
    data = {'title': 'Institutions Population', 'level': 'National'}
    form = CaseLoad()
    return render(request, 'dashboard/si.html',
                  {'data': data, 'visits': visits, 'todate': todate,
                   'today': today, 'mwaka': mwaka, 'form': form})


def bursary(request):
    visits = get_visits()
    data = {'title': 'Presidential Bursary', 'level': 'National'}
    form = CaseLoad()
    return render(request, 'dashboard/other_data.html',
                  {'data': data, 'visits': visits, 'form': form})


def case_pivot(request):
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    data = {'title': 'Interactive', 'level': 'National'}
    form = CaseLoad()
    return render(request, 'dashboard/pivot.html',
                  {'data': data, 'visits': visits, 'today': today,
                   'mwaka': mwaka, 'form': form})


def cp_data(request):
    datas, dts = {}, []
    data = {'title': 'CP Data', 'level': 'National'}
    mon = ''
    year = 2019
    area_id = 0
    cat_ids = []
    params = get_params(year, mon)
    cases = get_case_loads(request, area_id, cat_ids, params)
    visits = get_visits()
    form = CaseLoad()
    for case in cases:
        area = case['county'] if area_id == 0 else case['sub_county']
        sex = case['sex']
        cnt = case['unit_count']
        if area not in datas:
            datas[area] = {sex: cnt}
        else:
            datas[area][sex] = cnt
    for name in datas:
        cdt = datas[name]
        fd = cdt['Female'] if 'Female' in cdt else 0
        md = cdt['Male'] if 'Male' in cdt else 0
        tt = fd + md
        cds = {'name': name, 'f': fd, 'm': md, 't': tt}
        dts.append(cds)
    return render(
        request, 'dashboard/case_data.html',
        {'data': data, 'cases': dts, 'visits': visits, 'form': form})


def county_data(request, county_id):
    visits = get_visits()
    title = PARAMS[str(county_id)] if county_id in PARAMS else 'National'
    data = {'title': title, 'level': 'County'}
    form = CaseLoad()
    return render(request, 'dashboard/home.html',
                  {'data': data, 'visits': visits, 'form': form})


def maps(request):
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    data = {'title': 'Cases on the Map', 'level': 'National'}
    form = CaseLoad()
    return render(request, 'dashboard/map.html',
                  {'data': data, 'visits': visits, 'today': today,
                   'mwaka': mwaka, 'form': form})


def missing_child(request):
    visits = get_visits()
    today = datetime.date.today()
    year = today.strftime('%Y')
    mwezi = today.strftime('%m')
    mwaka = (int(year) - 1) if int(mwezi) < 7 else int(year)
    data = {'title': 'Missing Children database', 'level': 'National'}
    form = CaseLoad()
    kids = ['A', 'B', 'C', 'D', 'E']
    return render(request, 'dashboard/missing_child.html',
                  {'data': data, 'visits': visits, 'today': today,
                   'mwaka': mwaka, 'form': form, 'kids': kids})