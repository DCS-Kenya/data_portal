# -*- coding: utf-8 -*-
from __future__ import unicode_literals
import calendar
from random import randint
from datetime import datetime

# from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from .functions import (
    cat_data, gen_data, cou_data, catf_data, get_summary, timeline_data,
    get_timeline_data, mapping_data, top_county_data, get_population,
    get_current_pop, intervention_data, adoption_data, get_raw_data,
    trafficking_data, map_si, get_params,
    get_sc_case_loads, get_pivot_cases, get_instpop,
    get_pop_sum, get_pop_table)

from dashboard.parameters import PARAMS, CATEGORY, INTV, CTD, CCTD

# Create your views here.
CALS = {1: 7, 2: 8, 3: 9, 4: 10, 5: 11, 6: 12,
        7: 1, 8: 2, 9: 3, 10: 4, 11: 5, 12: 6}

MONS = {'JAN': 1, 'FEB': 2, 'MAR': 3, 'APR': 4, 'MAY': 5, 'JUN': 6,
        'JUL': 7, 'AUG': 8, 'SEP': 9, 'OCT': 10, 'NOV': 11, 'DEC': 12}


def home(request):
    """For home page."""
    try:
        result = []
        return JsonResponse(result, content_type='application/json',
                            safe=False)
    except Exception as e:
        raise e
    else:
        pass


def case_loads(request, cat):
    """General method for case loads."""
    try:
        result = []
        year = 2018
        for i in range(1, 13):
            mon = CALS[i]
            mn = str(mon).zfill(2)
            yr = year if i > 6 else year - 1
            ldt = calendar.monthrange(yr, mon)[1]
            for f in range(1, ldt + 1):
                data = randint(0, 1000)
                fd = str(f).zfill(2)
                date = '%s-%s-%s' % (yr, mn, fd)
                edt = datetime.strptime(date, '%Y-%m-%d')
                fdt = int(edt.strftime('%s')) * 1000
                vl = [fdt, data]
                result.append(vl)

        # result.append([1471354200000, 33794400])

        return JsonResponse(result, content_type='application/json',
                            safe=False)
    except Exception as e:
        raise e
    else:
        pass


def case_load(request, area_id, cat_id, year, mon):
    try:
        params = get_params(year, mon)
        # print 'CL', params
        start_date = params['start_date']
        end_date = params['start_date']
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        start_edt = int(start_dt.strftime('%s')) * 1000
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')
        end_edt = int(end_dt.strftime('%s')) * 1000
        result = [[start_edt, 0]]
        cases = get_timeline_data(request, area_id, cat_id, params)
        for case in cases:
            result.append(case)
        result.append([end_edt, 0])
        return JsonResponse(result, content_type='application/json',
                            safe=False)
    except Exception as e:
        raise e
    else:
        pass


def case_dataset(request):
    try:
        data = []
        area_id = request.GET.get('area_id', '000')
        cat_id = request.GET.get('cat_id', 'AAAA')
        year = request.GET.get('year', '2016')
        mon = request.GET.get('mon', 'ALL')
        params = get_params(year, mon)
        if not cat_id:
            cat_id = 'AAAA'
        if not area_id:
            area_id = '000'
        cases, intvs = get_raw_data(request, area_id, cat_id, params)
        cnt = 0
        for dt in cases:
            cnt += 1
            itm_id = str(cnt)
            sex = dt.sex
            cat_id = str(dt.case_category_id)
            intvid = str(dt.intervention_id)
            case_category = CATEGORY[cat_id] if cat_id in CATEGORY else cat_id
            case_intv = INTV[intvid] if intvid and intvid in INTV else intvid
            agerange = dt.age_range.encode('utf-8')
            age_range = agerange.decode('utf-8')
            vals = {"id": itm_id, "sex": sex, "age_range": age_range,
                    "case_category": case_category, "case_date": dt.case_date,
                    "county": dt.county, "sub_county": dt.sub_county,
                    "intervention": case_intv,
                    'case_count': dt.case_count}
            data.append(vals)
        # Append interventions
        for it in intvs:
            cnt += 1
            itm_id = str(cnt)
            sex = it.sex
            intvid = str(it.intervention_id)
            case_category = None
            case_intv = INTV[intvid] if intvid and intvid in INTV else intvid
            agerange = it.age_range.encode('utf-8')
            age_range = agerange.decode('utf-8')
            vals = {"id": itm_id, "sex": sex, "age_range": age_range,
                    "case_category": case_category, "case_date": it.case_date,
                    "county": it.county, "sub_county": it.sub_county,
                    "intervention": case_intv,
                    'case_count': it.case_count}
            data.append(vals)
        result = {"data": data}
        return JsonResponse(result, content_type='application/json',
                            safe=False)
    except Exception as e:
        raise e
    else:
        pass


def case_summary(request):
    try:
        if request.method == 'POST':
            county = request.POST.get('county_id')
            category = request.POST.get('cat_id')
            cur_year = request.POST.get('year')
            cur_month = request.POST.get('month')
            sdate = request.POST.get('start_date')
            edate = request.POST.get('end_date')
            # The current year
            year = int(cur_year) if cur_year else 2016
            end_year = year + 1
            mon = str(cur_month) if cur_month else 'ALL'
            month = MONS[mon] if mon in MONS else 0
            mon_name = 'All Months'
            start_date = '%s-07-01' % (year)
            end_date = '%s-06-30' % (end_year)
            print('here 1')
            if month > 0:
                if month > 7:
                    end_year = year
                mon_name = calendar.month_name[month]
                mon_num = str(month).zfill(2)
                wkdt, edt = calendar.monthrange(year, month)
                start_date = '%s-%s-01' % (year, mon_num)
                end_date = '%s-%s-%s' % (end_year,
                                         str(month).zfill(2),
                                         str(edt).zfill(2))
                print(start_date, end_date)
            period = mon_name if month else 'All Months'
            if sdate and edate:
                mon_name = '%s to %s' % (sdate, edate)
                period = mon_name
            # print 'PERIOD', start_date, end_date
            # Get the dates
            print('here 2')
            params = get_params(cur_year, cur_month)
            acats = "All Categories"
            years = '%s/%s' % (year, end_year)
            county_id = county if str(county) else 48
            cat_id = str(category) if str(category) else 'AAAA'
            cval_id = str(county_id).zfill(3)
            cname = PARAMS[cval_id] if cval_id in PARAMS else cval_id
            category = CATEGORY[cat_id] if cat_id in CATEGORY else acats
            summary = get_summary(request, int(county_id), cat_id, params)
            print('here 3')
            populations = get_population(int(county_id))
            pop_men = get_current_pop(populations['male'], year, True)
            pop_women = get_current_pop(populations['female'], year, True)
            girls = '{:20,.0f}'.format(summary['girls'])
            boys = '{:20,.0f}'.format(summary['boys'])
            men = '{:20,.0f}'.format(pop_men)
            women = '{:20,.0f}'.format(pop_women)
            perc_girls = summary['girls'] / pop_women
            perc_boys = summary['boys'] / pop_men
            p_girls = '{:20,.1f}'.format(
                perc_girls) if perc_girls > 1 else '<1'
            p_boys = '{:20,.1f}'.format(perc_boys) if perc_boys > 1 else '<1'
            population = "%s/%s (%s%%,%s%%)" % (men, women, p_boys, p_girls)
            level = 'National' if int(county_id) == 48 else 'County'
            header = 'National' if int(
                county_id) == 48 else '%s %s County' % (cval_id, cname)
            result = {'status': 0, 'page_title': 'National', 'level': level,
                      'header': header, 'summ': summary['summary'],
                      'population': population, "boys": boys, "girls": girls,
                      'category': category, 'years': years, 'period': period,
                      'mon_summary': summary['dt']}
            return JsonResponse(result, content_type='application/json',
                                safe=False)
    except Exception as e:
        print('Error getting summary - %s' % (str(e)))
        result = {'status': 0, 'page_title': 'National', 'level': 'National',
                  'header': 'National', 'category': 'All Categories'}
        return JsonResponse(result, content_type='application/json',
                            safe=False)
    else:
        result = {'status': 0, 'page_title': 'National', 'level': 'National',
                  'header': 'National', 'category': 'All Categories'}
        return JsonResponse(result, content_type='application/json',
                            safe=False)


def case_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = cat_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def gender_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = gen_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def county_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = cou_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def casef_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = catf_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def cl_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = timeline_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        print('error with cl data - %s' % (str(e)))
        raise e
    else:
        pass


def map_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = mapping_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        print('map error - %s' % (str(e)))
        raise e
    else:
        pass


def tcounty_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = top_county_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def intv_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = intervention_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def adopt_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = adoption_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def traffic_data(request, area_id, cat_id, year, mon):
    try:
        data = get_params(year, mon)
        html = trafficking_data(request, area_id, cat_id, data)
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def si_data(request, area_id, cat_id):
    try:
        html = map_si(request, int(area_id), str(cat_id))
        return HttpResponse(html)
    except Exception as e:
        raise e
    else:
        pass


def si_pop(request, area_id, cat_id):
    try:
        # res = get_sipop(str(cat_id))
        # New CPIMS population
        ipop = get_instpop(area_id, str(cat_id))
        # print(ipop)
        insts, icts = {}, []
        data = ''
        aboys, agirls = 0, 0
        ad_ts, ad_rs, cct, ccs = {}, {}, {}, {}
        ccis = {'name': 'Charitable Children Institution (CCI)',
                'boys': 0, 'girls': 0}
        # print('Type', cat_id)
        for pp in ipop:
            # print(pp)
            ou_id = pp['org_unit_id']
            if ou_id not in icts:
                icts.append(ou_id)
            ou_name = pp['org_unit_name']
            ou_type = pp['org_unit_type']
            if ou_type == 'Adoption Society':
                ou_type = 'Charitable Children Institution'
            sex = pp['sex']
            dcount = pp['dcount']
            sub_cat = pp['sub_category']
            if cat_id != 'AAAA':
                ou_data = {'name': ou_name, 'boys': 0, 'girls': 0}
                if ou_id not in insts:
                    insts[ou_id] = ou_data
                if sex == 'Female':
                    insts[ou_id]['girls'] += dcount
                else:
                    insts[ou_id]['boys'] += dcount
                ad_ts = get_pop_sum(ad_ts, pp['admission_type'], sex, dcount)
                ad_rs = get_pop_sum(ad_rs, pp['admission_reason'], sex, dcount)
                cct = get_pop_sum(cct, pp['case_category'], sex, dcount)
                if sub_cat != pp['case_category']:
                    sub_cat = '%s - %s' % (pp['case_category'], sub_cat)
                ccs = get_pop_sum(ccs, sub_cat, sex, dcount)
            else:
                ou_data = {'name': ou_type, 'boys': 0, 'girls': 0}
                if ou_type == 'Charitable Children Institution':
                    if sex == 'Female':
                        ccis['girls'] += dcount
                    else:
                        ccis['boys'] += dcount
                else:
                    if ou_type not in insts:
                        insts[ou_type] = ou_data
                    if sex == 'Female':
                        insts[ou_type]['girls'] += dcount
                    else:
                        insts[ou_type]['boys'] += dcount
                ad_ts = get_pop_sum(ad_ts, pp['admission_type'], sex, dcount)
                ad_rs = get_pop_sum(ad_rs, pp['admission_reason'], sex, dcount)
                cct = get_pop_sum(cct, pp['case_category'], sex, dcount)
                ccs = get_pop_sum(ccs, pp['sub_category'], sex, dcount)
        itd = 0
        for dt in insts:
            itd += 1
            dts = insts[dt]
            name = dts['name']
            girls = dts['girls']
            boys = dts['boys']
            aboys += boys
            agirls += girls
            data += '<tr><td>%s</td><td>%s</td>' % (itd, name)
            data += '<td>%s</td><td>' % (girls)
            data += '%s</td><td>%s</td></tr>' % (boys, boys + girls)
        # Sort the values
        sccs = {}
        for cc in ccs:
            girls = ccs[cc]['girls']
            boys = ccs[cc]['boys']
            sccs[cc] = boys + girls
        sfts = dict(sorted(sccs.items(), key=lambda item: item[1],
                           reverse=True))
        adata = get_pop_table(ad_ts, ad_ts)
        bdata = get_pop_table(ad_rs, ad_rs)
        ddata = get_pop_table(ccs, sfts)
        # print(insts)
        totals = '<tr><th></th><th>Totals</th><th>%s</th><th>' % (agirls)
        totals += '%s</th><th>%s</th></tr>' % (aboys, aboys + agirls)
        phtml = '<table class="table" width="100%"><thead><tr>'
        phtml += '<th width="10%"></th><th width="50%">Name</th>'
        phtml += '<th>Girls</th><th>Boys</th><th>Total</th></tr></thead>'
        phtml += '<tbody>%s</tbody>' % (data)
        phtml += '<tfoot>%s' % (totals)
        if cat_id == 'AAAA':
            phtml += '<tr><td></td><td><b>CCI Totals</b>'
            phtml += '</td><td><b>%s</b></td>' % (ccis['girls'])
            phtml += '<td><b>%s</b></td><td>' % (ccis['boys'])
            phtml += '<b>%s</b></td></tr>' % (ccis['boys'] + ccis['girls'])
        phtml += '</tfoot></table>'
        # vals = calc_pop(cat_id, res)
        # phtml = vals['phtml']
        # phtml = phtml
        girls = agirls
        boys = aboys
        pops = len(icts)
        # Get Other summaries
        # print(ad_ts)
        shtml = '<table class="table" width="100%">'
        shtml += '<thead><tr><th width="10%">'
        shtml += '<th width="50%">Admission Type</th>'
        shtml += '<th>Girls</th><th>Boys</th><th>Total</th></tr></thead>'
        shtml += '<tbody>%s</tbody></table>' % (adata)
        shtml += '<table class="table" width="100%">'
        shtml += '<thead><tr><th width="10%"></th>'
        shtml += '<th width="50%">Admission Reason</th>'
        shtml += '<th></th><th></th><th></th></tr></thead>'
        shtml += '<tbody>%s</tbody></table>' % (bdata)
        '''
        shtml += '<table class="table" width="100%">'
        shtml += '<thead><tr><th width="60%">Case Category</th>'
        shtml += '<th>Girls</th><th>Boys</th><th>Total</th></tr></thead>'
        shtml += '<tbody>%s</tbody></table>' % (cdata)
        '''
        shtml += '<table class="table" width="100%">'
        shtml += '<thead><tr><th width="10%"></th><th width="50%">'
        shtml += 'Specific Case Category Details</th>'
        shtml += '<th></th><th></th><th></th></tr></thead>'
        shtml += '<tbody>%s</tbody></table>' % (ddata)
        # Get the area
        cval_id = str(area_id).zfill(3)
        cname = PARAMS[cval_id] if cval_id in PARAMS else cval_id
        header = 'National' if int(
            area_id) == 0 else '%s %s County' % (cval_id, cname)
        if request.method == 'POST':
            result = {'si_pop': phtml, 'girls': girls,
                      'boys': boys, 'population': pops,
                      'si_sum': shtml, 'header': header}
            return JsonResponse(result, content_type='application/json',
                                safe=False)
        return HttpResponse(phtml)
    except Exception as e:
        raise e
    else:
        pass


def mapdata(request):
    """Method to return map data."""
    try:
        points, datas = [], {}
        year, mon = 2019, ''
        area_id = 0
        cat_ids = []
        # Check the GET data
        county_id = request.GET.get('county')
        category = request.GET.get('cat_id')
        gyear = request.GET.get('year', 2019)
        year = int(gyear) if year else 2019
        mon = request.GET.get('mon')
        print(category, cat_ids)
        if category != 'AAAA':
            cat_ids.append(category)
        params = get_params(year, mon)
        area_id = int(county_id) if county_id != '000' else 0
        print('PARAMS', area_id, cat_ids, params)
        cases = get_sc_case_loads(request, area_id, cat_ids, params)
        d_lat = -1.293413470282580
        d_lon = 36.868189268221200
        cou_ids = CCTD
        for case in cases:
            datas[case['sub_county_id']] = case['unit_count']
        for pt in CTD:
            ptd = int(pt)
            mag = datas[ptd] if ptd in datas else 0
            name = CTD[pt]['name']
            cid = str(CTD[pt]['c_code'])
            c_code = cid.zfill(3)
            lat = cou_ids[c_code]['lon'] if c_code in cou_ids else d_lat
            lon = cou_ids[c_code]['lat'] if c_code in cou_ids else d_lon
            # zoom_var = cou_ids[c_code]['area'] if c_code in cou_ids else 1
            # zoom = zoom_var * 600
            point = {"type": "Feature",
                     "properties": {"mag": mag,
                                    "place": name,
                                    "code": c_code,
                                    "time": 1395196367200,
                                    "updated": 1395197427537,
                                    "lat": lat,
                                    "lon": lon,
                                    "zoom": 7,
                                    "title": "Cases Reported"},
                     "geometry": {"type": "Point",
                                  "coordinates": [37.683641, 0.588314]},
                     "id": "ke"}
            lon = CTD[pt]['lon']
            lan = CTD[pt]['lan']
            coords = [lan, lon]
            point["geometry"]["coordinates"] = coords
            point["id"] = 'ke%s' % (pt)
            points.append(point)
        data = {"type": "FeatureCollection",
                "metadata": {"generated": 1395197681000,
                             "title": "Cases by Area",
                             "status": 200,
                             "api": "1.0.13",
                             "count": 1021},
                "features": points,
                "extras": "<tr><td></td><td></td><td></td></tr>"}
    except Exception as e:
        raise e
    else:
        return JsonResponse(data, content_type='application/json',
                            safe=False)


def pivot(request):
    """Method to get api data."""
    try:
        data = []
        year, mon = 2019, ''
        area_id = 0
        cat_ids = []
        params = get_params(year, mon)
        cases = get_pivot_cases(request, area_id, cat_ids, params)
        for case in cases:
            cs = {'ovccount': 1}
            for cd in case:
                ncd = cd.replace('_', ' ').capitalize()
                cs[ncd] = case[cd]
            data.append(cs)
    except Exception as e:
        raise e
    else:
        return JsonResponse(data, content_type='application/json',
                            safe=False)


def county_map(request, cou_id):
    """Method to save county data."""
    try:
        data = {'id': cou_id}
    except Exception as e:
        raise e
    else:
        return JsonResponse(data, content_type='application/json',
                            safe=False)
