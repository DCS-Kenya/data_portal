import math
import calendar
import operator
import datetime
from django.db.models import Count, Sum
from dashboard.models import (
    CaseData, PopulationData, InstitutionsData, CaseIntervention,
    RPTCaseLoad, RPTIPopulation)
from dashboard.parameters import CATEGORY, PARAMS, SC, INTV, INST, MON


from django.db import models
from django.db.models import Func


class Month(Func):
    function = 'EXTRACT'
    template = '%(function)s(MONTH from %(expressions)s)'
    output_field = models.IntegerField()


def get_params(year, mon):
    """Get params."""
    try:
        year = int(year)
        start_date = '%s-07-01' % (year)
        end_date = '%s-06-30' % (year + 1)
        # Query details
        params = {'start_date': start_date, 'end_date': end_date}
        params['qyear'] = year
        mon_val = str(mon)
        params['mon'] = mon_val
        if mon_val != 'ALL' and '/' not in mon_val and year > 2016:
            if mon_val in MON:
                mon_num = MON[mon_val]
                if mon_num < 7:
                    year = year + 1
                mon_end = calendar.monthrange(year, mon_num)[1]
                mon_pad = str(mon_num).zfill(2)
                params['start_date'] = '%s-%s-01' % (year, mon_pad)
                params['end_date'] = '%s-%s-%s' % (year, mon_pad, mon_end)
        elif '/' in mon_val:
            start_date, end_date = mon_val.split('/')
            fmt = '%Y-%b-%d'
            nsdate = datetime.datetime.strptime(start_date, fmt)
            nedate = datetime.datetime.strptime(end_date, fmt)
            diff_days = (nedate - nsdate).days
            params['diff_days'] = diff_days
            if diff_days >= 0:
                params['start_date'] = str(nsdate.date())
                params['end_date'] = str(nedate.date())
            # print ('Date Filters', start_date, end_date)
        params['year'] = year
    except Exception as e:
        print('error - %s' % (str(e)))
        return {}
    else:
        return params


def get_cases(request, params):
    """Get details."""
    try:
        start_date = params['start_date']
        end_date = params['end_date']
        mypath = request.path
        print('path', mypath)
        if '/api/v1/' in mypath:
            if start_date and end_date:
                results = CaseData.objects.filter(
                    case_date__range=(start_date, end_date))
            else:
                results = CaseData.objects.filter(
                    case_date__range=('2016-07-01', '2017-06-30'))
        else:
            results = get_data(request, params)
        # print('Records', results.count())
    except Exception as e:
        print('error - %s' % (str(e)))
        raise e
    else:
        # print('results', request.get_full_path(), params)
        return results


def get_data(request, params):
    """Method to get data from CPIMS."""
    try:
        start_date = params['start_date']
        end_date = params['end_date']
        results = RPTCaseLoad.objects.using('primary').filter(
            case_date__range=(start_date, end_date))
    except Exception as e:
        print('error - %s' % (str(e)))
        raise e
    else:
        return results


def get_sipop(area_id, type_id):
    """Method to get SI pop."""
    try:
        res = InstitutionsData.objects.all()
        if type_id != 'AAAA':
            res = res.filter(type_id=type_id)
    except Exception as e:
        raise e
    else:
        return res


def get_instpop(area_id, type_id, pop_date=None):
    """Method to get SI pop."""
    try:
        if not pop_date:
            today = datetime.date.today()
            todate = today - datetime.timedelta(days=today.weekday(), weeks=0)
            pop_date = str(todate)
        area_id = int(area_id) if area_id else 0
        if area_id:
            sq = RPTIPopulation.objects.using('primary').filter(
                admission_date__lte=pop_date, county_id=area_id,
                case_status_id=1).values_list(
                'id', flat=True).distinct('person_id')
        else:
            sq = RPTIPopulation.objects.using('primary').filter(
                admission_date__lte=pop_date,
                case_status_id=1).values_list(
                'id', flat=True).distinct('person_id')

        if type_id != 'AAAA':
            res = RPTIPopulation.objects.using('primary').filter(
                admission_date__lte=pop_date, case_status_id=1,
                org_unit_type_id=type_id,
                id__in=sq).values(
                'sex', 'org_unit_name', 'org_unit_id',
                'org_unit_type', 'admission_type', 'admission_reason',
                'case_category', 'sub_category').annotate(
                dcount=Count('case_id', distinct=True))
        else:
            res = RPTIPopulation.objects.using('primary').filter(
                admission_date__lte=pop_date, case_status_id=1,
                id__in=sq).values(
                'sex', 'org_unit_name', 'org_unit_id',
                'org_unit_type', 'admission_type', 'admission_reason',
                'case_category', 'sub_category', 'case_id').annotate(
                dcount=Count('person_id', distinct=True))
    except Exception as e:
        raise e
    else:
        return res


def get_pop_sum(insts, name, sex, dcount):
    """Method to do the summaries."""
    try:
        ou_data = {'name': name, 'boys': 0, 'girls': 0}
        if name not in insts:
            insts[name] = ou_data
        if sex == 'Female':
            insts[name]['girls'] += dcount
        else:
            insts[name]['boys'] += dcount
    except Exception:
        return insts
    else:
        return insts


def get_pop_table(insts, sinsts):
    """Method to do html table."""
    try:
        data, aboys, agirls = '', 0, 0
        ocnt, ogirls, oboys = 0, 0, 0
        itd = 0
        for dt in sinsts:
            ocnt += 1
            dts = insts[dt]
            name = dts['name']
            girls = dts['girls']
            boys = dts['boys']
            aboys += boys
            agirls += girls
            pops = girls + boys
            # print(ocnt)
            if pops > 3 or ocnt < 31:
                itd += 1
                # print('Pass cnt and pops', ocnt, pops)
                data += '<tr><td>%s</td>' % (itd)
                data += '<td>%s</td><td>' % (name)
                data += '%s</td><td>%s' % (girls, boys)
                data += '</td><td>%s</td></tr>' % (boys + girls)
            else:
                # print('Check cnt and pops', ocnt, pops)
                oboys += boys
                ogirls += girls
        if oboys > 0 or ogirls > 0:
            data += '<tr><td></td><td>Others</td><td>%s</td><td>' % (ogirls)
            data += '%s</td><td>%s</td></tr>' % (oboys, oboys + ogirls)
    except Exception:
        return ''
    else:
        return data


def get_population(area_id):
    """Method to get population."""
    try:
        aid = str(area_id)
        pop_data = {}
        pops = PopulationData.objects.filter(county_id=aid)
        for pop in pops:
            pop_data['male'] = pop.male
            pop_data['female'] = pop.female
    except Exception as e:
        print('error getting population - %s' % (str(e)))
        return {'male': 0, 'female': 0}
    else:
        return pop_data


def get_current_pop(population, year, child=False):
    """Method to get current population."""
    try:
        growth = 0.022
        child_pop = 0.53
        census_year = 2009
        years = year - census_year
        # cur_pop = math.pow(population * (1 + growth) , years)
        cur_pop = population * math.pow((1 + growth), years)
        if child:
            cur_pop = cur_pop * child_pop
    except Exception as e:
        raise e
    else:
        return int(cur_pop)


def get_summary(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        boys, girls, mons = 0, 0, {}
        case_categories = get_cases(request, params)
        if area_id > 0 and area_id < 48:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        cases = case_categories.values(
            'sex_id').annotate(unit_count=Sum(
                'case_count')).order_by('-unit_count')
        # Months summary
        summary = (case_categories
                   .annotate(m=Month('case_date'))
                   .values('m')
                   .annotate(total=Sum('case_count'))
                   .order_by())
        # mon_min, mon_max = 0, 0
        min_cnt = 0
        for sm in summary:
            min_cnt += 1
            mons[sm['m']] = sm['total']
        sorted_mon = sorted(mons.items(), key=operator.itemgetter(1))
        print('sts', sorted_mon)
        min_mon, min_val = sorted_mon[0]
        max_mon, max_val = sorted_mon[min_cnt - 1]
        avrg = (max_val - min_val) / 3
        lower_q = min_val + avrg
        upper_q = lower_q + avrg
        print('cts', min_mon, min_val, max_mon, max_val, lower_q, upper_q)
        dt = '<table width="100%"><tr>'
        for val in [7, 8, 9, 10, 11, 12, 1, 2, 3, 4, 5, 6]:
            css = 'nodata'
            if val in mons:
                mon_data = mons[val]
                if mon_data >= min_val and mon_data < lower_q:
                    css = 'lodata'
                elif mon_data >= lower_q and mon_data < upper_q:
                    css = 'midata'
                elif mon_data >= upper_q:
                    css = 'hidata'
                # print('CSS', val, mon_data, css)
            dt += '<td class="%s">%s</td>' % (css, calendar.month_abbr[val])
        dt += '</tr></table>'
        for case in cases:
            sex_id = case['sex_id']
            unit_cnt = case['unit_count']
            if str(sex_id) == 'SFEM':
                girls = unit_cnt
            if str(sex_id) == 'SMAL':
                boys = unit_cnt
    except Exception as e:
        print('error e', e)
        raise e
    else:
        sums = "%s / %s" % (girls, boys)
        return {'totals': 100, 'summary': sums,
                'boys': boys, 'girls': girls, 'dt': dt}


def get_case_categories(request, area_id, params, sex=False):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if sex:
            cases = case_categories.values(
                'case_category_id', 'sex_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
        else:
            cases = case_categories.values(
                'case_category_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_raw_data(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        area_id = int(area_id)
        cat_id = str(cat_id)
        cases = get_cases(request, params)
        intvs = {}
        if area_id > 0:
            cases = cases.filter(county_id=area_id)
        if cat_id != 'AAAA':
            cases = cases.filter(case_category_id=cat_id)
        # Get interventions
        start_date = params['start_date']
        end_date = params['end_date']
        intvs = CaseIntervention.objects.filter(
            case_date__range=(start_date, end_date))
    except Exception as e:
        raise e
    else:
        return cases, intvs


def get_case_gender(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        # print area_id, cat_id
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        cases = case_categories.values(
            'age', 'sex_id').annotate(unit_count=Sum(
                'case_count')).order_by('-unit_count')
    except Exception as e:
        print('error - %s' % (str(e)))
        raise e
    else:
        # print 'GENC', cases
        return cases


def get_case_intervention(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        year = params['year'] if 'year' in params else 2016
        if year == 2016:
            case_categories = CaseIntervention.objects.filter(
                case_date__range=('2016-07-01', '2017-06-30'))
        else:
            case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA' and year > 2016:
            case_categories = case_categories.filter(case_category_id=cat_id)
        cases = case_categories.values(
            'intervention_id', 'sex_id').annotate(unit_count=Sum(
                'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_county_agerange(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        if area_id == 0:
            cases = case_categories.values(
                'age_range', 'county_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
        else:
            cases = case_categories.values(
                'age_range', 'sub_county_id').annotate(unit_count=Count(
                    'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_county_gender(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        if area_id == 0:
            cases = case_categories.values(
                'sex_id', 'county_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
        else:
            cases = case_categories.values(
                'sex_id', 'sub_county_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
    except Exception as e:
        print('error - %s' % (str(e)))
        raise e
    else:
        return cases


def get_case_county(request, area_id, cat_id, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        if area_id == 0:
            cases = case_categories.values(
                'county_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
        else:
            cases = case_categories.values(
                'sub_county_id').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_timeline_data(request, area_id, cat_id, params):
    """Method to get timeline data."""
    try:
        results = []
        area_id = int(area_id)
        cat_id = str(cat_id)
        case_categories = get_cases(request, params)
        if cat_id != 'AAAA':
            case_categories = case_categories.filter(case_category_id=cat_id)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        cases = case_categories.values(
            'case_date').annotate(unit_count=Sum(
                'case_count')).order_by('case_date')
        for case in cases:
            unit_count = case['unit_count']
            case_date = case['case_date']
            start_edt = int(case_date.strftime('%s')) * 1000
            results.append([start_edt, unit_count])
    except Exception as e:
        print('error - %s' % (str(e)))
        return []
    else:
        return results


def calc_pop(cat_id, res):
    """Method to render population."""
    try:
        vals = {}
        data, dts = '', 0
        datas = {}
        boys, girls, pops = 0, 0, 0
        if cat_id == 'AAAA':
            dts += 1
            for rs in res:
                pops += 1
                type_id = str(rs.type_id)
                boy = rs.male
                girl = rs.female
                boys += boy
                girls += girl
                if type_id not in datas:
                    datas[type_id] = {'m': 0, 'f': 0}
                    datas[type_id]['m'] = boy
                    datas[type_id]['f'] = girl
                else:
                    datas[type_id]['m'] = datas[type_id]['m'] + boy
                    datas[type_id]['f'] = datas[type_id]['f'] + girl
        else:
            for rs in res:
                pops += 1
                name = rs.name
                boy = rs.male
                girl = rs.female
                boys += boy
                girls += girl
                data += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                    name, girl, boy)
        for dts in datas:
            name = INST[dts] if dts in INST else dts
            data += '<tr><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                name, datas[dts]['f'], datas[dts]['m'])
        totals = '<tr><th>Totals</th><th>%s</th><th>%s</th></tr>' % (
            girls, boys)
        phtml = '<table class="table" width="100%"><thead><tr><th>Name</th>'
        phtml += '<th>Girls</th><th>Boys</th></tr></thead>'
        phtml += '<tbody>%s</tbody>' % (data)
        phtml += '<tfoot>%s</tfoot></table>' % (totals)
        vals['phtml'] = phtml
        vals['boys'] = boys
        vals['girls'] = girls
        vals['pops'] = pops
    except Exception as e:
        print('error - %s' % (str(e)))
        return {'phtml': '', 'girls': 0, 'boys': 0, 'pops': 0}
    else:
        return vals


def cat_data(request, area_id, cat_id, data):
    try:
        cs = get_case_categories(request, int(area_id), data)
        cnt, lts = 0, 0
        itms = []
        for case in cs:
            cnt += 1
            cat_id = case['case_category_id']
            cat_name = CATEGORY[cat_id] if cat_id in CATEGORY else cat_id
            cat_cnt = case['unit_count']
            if cnt == 1:
                txt = "sliced: true, selected: true"
                itm = "{name: '%s', y: %s, %s}" % (cat_name, cat_cnt, txt)
                itms.append(itm)
            elif cnt < 9:
                itm = "{name: '%s', y: %s}" % (cat_name, cat_cnt)
                itms.append(itm)
            else:
                lts += cat_cnt
        if lts > 0:
            itm = "{name: 'Others', y: %s}" % (lts)
            itms.append(itm)

        dt = ','.join(itms)
        html = '''
                <div id="cat" style="min-width: 310px; height: 320px;
                max-width: 600px; margin: 0 auto;"></div>
                <script>
                $(document).ready(function() {
                    var example = 'pie-basic',
                    theme = 'default';
                    Highcharts.chart('cat', {
                    chart: {
                        plotBackgroundColor: null,
                        plotBorderWidth: null,
                        plotShadow: false,
                        type: 'pie'
                    },
                    title: {
                        text: 'Top 10 Case Categories'
                    },
                    tooltip: {
                        pointFormat: '{series.name}: <b>{point.y:.0f}</b>'
                    },
                    plotOptions: {
                        pie: {
                            allowPointSelect: true,
                            cursor: 'pointer',
                            dataLabels: {
                                enabled: true,
                                format: '<b>{point.name}</b>: {point.percentage:.1f} %',
                                style: {
                                    color: (Highcharts.theme && Highcharts.theme.contrastTextColor) || 'black'
                                }
                            }
                        }
                    },
                    credits: {
                                enabled: false
                            },
                    series: [{
                        name: 'Case Load',
                        colorByPoint: true,
                        data: [{data}]
                    }],
                    exporting: {
                        filename: 'Kenya-Top-10-Case-Categories'
                    }
                });

                });
            </script>'''
        result = str(html).replace('{data}', dt)

        return result
    except Exception as e:
        print('error - %s' % (str(e)))
        raise e
    else:
        pass


def gen_data(request, area_id, cat_id, data):
    """Method to gender data."""
    try:
        res = get_case_gender(request, int(area_id), str(cat_id), data)
        # ages = {'a': 2.5, 'b': 8, 'c': 13, 'd': 17, 'e': 18}
        fitms, mitms = [], []
        for case in res:
            # cat_id = case['age_range'].encode('utf8')
            age = str(case['age']) if case['age'] else '0'
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            itm = "[%s, %s]" % (age, cat_cnt)
            if sex_id == 'SFEM':
                fitms.append(itm)
            if sex_id == 'SMAL':
                mitms.append(itm)
            '''
            if cat_id:
                age_id = str(cat_id)[:1]
                age = ages[age_id]
            '''
        fdata = ','.join(fitms)
        mdata = ','.join(mitms)
        html = '''
                <div id="gen" style="min-width: 340px; height: 320px;
                max-width: 780px; margin: 0 auto;"></div>
                <script>
                $(document).ready(function() {
                var example = 'scatter',
                theme = 'default';
                Highcharts.chart('gen', {
                    chart: {
                        type: 'scatter',
                        zoomType: 'xy'
                    },
                    title: {
                        text: 'Age Versus Case Load of Children by Gender'
                    },
                    xAxis: {
                        title: {
                            enabled: true,
                            text: 'Age (years)'
                        },
                        startOnTick: true,
                        endOnTick: true,
                        showLastLabel: true
                    },
                    yAxis: {
                        title: {
                            text: 'Case Load'
                        }
                    },
                    legend: {
                        layout: 'vertical',
                        align: 'left',
                        verticalAlign: 'top',
                        x: 100,
                        y: 70,
                        floating: true,
                        backgroundColor: (Highcharts.theme && Highcharts.theme.legendBackgroundColor) || '#FFFFFF',
                        borderWidth: 1
                    },
                    plotOptions: {
                        scatter: {
                            marker: {
                                radius: 5,
                                states: {
                                    hover: {
                                        enabled: true,
                                        lineColor: 'rgb(100,100,100)'
                                    }
                                }
                            },
                            states: {
                                hover: {
                                    marker: {
                                        enabled: false
                                    }
                                }
                            },
                            tooltip: {
                                headerFormat: '<b>{series.name}</b><br>',
                                pointFormat: '{point.x} yrs, {point.y} cases'
                            }
                        }
                    },
                    credits: {
                        enabled: false
                    },
                    series: [{
                        name: 'Female',
                        color: 'rgba(223, 83, 83, .5)',
                        data: [{fdata}]

                    }, {
                        name: 'Male',
                        color: 'rgba(119, 152, 191, .5)',
                        data: [{mdata}]
                    }],
                    exporting: {
                        filename: 'Kenya-Age-Versus-Case-Load-of-Children-by-Gender'
                    }
                });

            });
            </script>'''
        result = str(html).replace('{fdata}', fdata)
        result = result.replace('{mdata}', mdata)
    except Exception as e:
        raise e
    else:
        return result


def couall_data(request, area_id, cat_id, data):
    """Method to pull data for county."""
    try:
        area_id = int(area_id)
        title = 'County' if area_id == 0 else 'Sub county'
        res = get_case_county(request, area_id, str(cat_id), data)
        itms, cnt = [], 0
        for case in res:
            cnt += 1
            if cnt < 6:
                if area_id == 0:
                    cval_id = str(case['county_id']).zfill(3)
                    area_name = PARAMS[cval_id]
                else:
                    cval_id = str(case['sub_county_id']).zfill(3)
                    area_name = SC[cval_id] if cval_id in SC else 'County'
                cat_cnt = case['unit_count']
                itm = "['%s SCCO', %s]" % (area_name, cat_cnt)
                itms.append(itm)
        rotation = '-45' if cnt > 6 else '0'
        data = ','.join(itms)
        html = '''
                <div id="cou" class="height-sm container" style="min-width: 340px;
                height: 480px; max-width: 780px; margin: 0 auto;"></div>
                <script>
                $(document).ready(function() {
                    var example = 'column-rotated-labels',
                    theme = 'default';
                    Highcharts.chart('cou', {
                        chart: {
                            type: 'column'
                        },
                        title: {
                            text: '{title} case load'
                        },
                        xAxis: {
                            type: 'category',
                            labels: {
                                rotation: {rotation},
                                style: {
                                    fontSize: '13px',
                                    fontFamily: 'Verdana, sans-serif'
                                }
                            }
                        },
                        yAxis: {
                            min: 0,
                            title: {
                                text: 'Case Load'
                            }
                        },
                        legend: {
                            enabled: false
                        },
                        tooltip: {
                            pointFormat: 'Case Load: <b>{point.y:.0f} cases</b>'
                        },
                        credits: {
                            enabled: false
                        },
                        series: [{
                            name: 'Case load',
                            data: [{data}],
                            dataLabels: {
                                enabled: true,
                                rotation: -90,
                                color: '#FFFFFF',
                                align: 'right',
                                format: '{point.y:.1f}', // one decimal
                                y: 10, // 10 pixels down from the top
                                style: {
                                    fontSize: '13px',
                                    fontFamily: 'Verdana, sans-serif'
                                }
                            }
                        }],
                        exporting: {
                            filename: 'Kenya-Case-Load'
                        }
                    });
                });
                </script>'''
        result = str(html).replace('{title}', title)
        result = result.replace('{data}', data)
        result = result.replace('{rotation}', rotation)
    except Exception as e:
        raise e
    else:
        return result


def cou_data(request, area_id, cat_id, data):
    """Method to pull data for county."""
    try:
        aid = int(area_id)
        title = 'County' if aid == 0 else 'Sub county'
        res = get_county_gender(request, aid, str(cat_id), data)
        cnt = 0
        fitms, mitms, citms = {}, {}, {}
        its, fts, mts = [], [], []
        for case in res:
            cnt += 1
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            if aid == 0:
                cval_id = str(case['county_id']).zfill(3)
            else:
                cval_id = str(case['sub_county_id']).zfill(3)
            if cval_id not in citms:
                citms[cval_id] = cat_cnt
            else:
                citms[cval_id] = cat_cnt + citms[cval_id]
            if sex_id == 'SFEM':
                fitms[cval_id] = cat_cnt
            if sex_id == 'SMAL':
                mitms[cval_id] = cat_cnt
        sorted_citms = sorted(citms.items(),
                              key=lambda kv: kv[1], reverse=True)
        fnt = 0
        for cts in sorted_citms:
            fnt += 1
            if fnt <= 30:
                ct = cts[0]
                sc_name = SC[ct] if ct in SC else 'County'
                area_name = PARAMS[ct] if aid == 0 else sc_name
                cn_name = "'%s'" % (area_name)
                cname = cn_name if aid == 0 else "'%s SCCO'" % (area_name)
                dfts = fitms[ct] if ct in fitms else 0
                mfts = mitms[ct] if ct in mitms else 0
                its.append(cname)
                fts.append(str(dfts))
                mts.append(str(mfts))
        regions = ','.join(its)
        fdata = ','.join(fts)
        mdata = ','.join(mts)
        rotation = '-45' if fnt > 10 else '0'
        html = '''
                <div id="cou" class="height-sm container"
                style="min-width: 340px;
                height: 480px; width: 100%; margin: 0 auto;"></div>
                <script>
                $(document).ready(function() {
                    var example = 'column-rotated-labels',
                    theme = 'default';
                    Highcharts.chart('cou', {
                        chart: {
                            type: 'column'
                        },
                        title: {
                            text: '{title} case load by Sex'
                        },
                        xAxis: {
                            categories: [{regions}],
                            type: 'category',
                            labels: {
                                rotation: {rotation},
                                style: {
                                    fontSize: '11px',
                                    fontFamily: 'Verdana, sans-serif'
                                }
                            }
                        },
                        yAxis: {
                            min: 0,
                            title: {
                                text: 'Case Load'
                            },
                            stackLabels: {
                                enabled: true,
                                style: {
                                    fontWeight: 'bold',
                                    color: (Highcharts.theme && Highcharts.theme.textColor) || 'gray'
                                }
                            }
                        },
                        tooltip: {
                            headerFormat: '<b>{point.x}</b><br/>',
                            pointFormat: '{series.name}: {point.y}<br/>Total: {point.stackTotal}'
                        },
                        plotOptions: {
                            column: {
                                stacking: 'normal',
                                dataLabels: {
                                    enabled: true,
                                    color: (Highcharts.theme && Highcharts.theme.dataLabelsColor) || 'white'
                                }
                            }
                        },
                        credits: {
                            enabled: false
                        },
                        series: [{
                            name: 'Male',
                            data: [{mdata}]
                        }, {
                            name: 'Female',
                            data: [{fdata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Case-Load-Sex'
                        }
                    });
                });
                </script>'''
        result = str(html).replace('{title}', title)
        result = result.replace('{regions}', regions)
        result = result.replace('{fdata}', fdata)
        result = result.replace('{mdata}', mdata)
        result = result.replace('{rotation}', rotation)
    except Exception as e:
        raise e
    else:
        return result


def catf_data(request, area_id, cat_id, data):
    """Method to get filtered case"""
    try:
        res = get_case_categories(request, int(area_id), data, True)
        cnt = 0
        fitms, mitms, citms = {}, {}, {}
        cats, fts, mts = [], [], []
        for case in res:
            cnt += 1
            cat_id = case['case_category_id']
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            if cat_id not in citms:
                citms[cat_id] = cat_cnt
            else:
                citms[cat_id] = cat_cnt + citms[cat_id]
            if sex_id == 'SFEM':
                fitms[cat_id] = cat_cnt
            if sex_id == 'SMAL':
                mitms[cat_id] = cat_cnt
        sorted_citms = sorted(
            citms.items(), key=lambda kv: kv[1], reverse=True)
        fnt = 0
        for cts in sorted_citms:
            fnt += 1
            ct = cts[0]
            cat_name = CATEGORY[ct] if ct in CATEGORY else ct
            cname = "'%s'" % (cat_name)
            dfts = fitms[ct] if ct in fitms else 0
            mfts = mitms[ct] if ct in mitms else 0
            if ct != 'CSIC' and fnt < 17:
                cats.append(cname)
                fts.append(str(dfts))
                mts.append(str(mfts))
        cdata = ','.join(cats)
        fdata = ','.join(fts)
        mdata = ','.join(mts)
        html = '''
                <div id="topcat" style="min-width: 310px; height: 400px;
                max-width: 600px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'bar-stacked',
                    theme = 'default';
                    Highcharts.chart('topcat', {
                        chart: {
                            type: 'bar'
                        },
                        title: {
                            text: 'Top 15 Case categories (Exclude Neglect)'
                        },
                        xAxis: {
                            categories: [{cdata}]
                        },
                        yAxis: {
                            min: 0,
                            title: {
                                text: 'Case Load'
                            },
                            stackLabels: {
                                enabled: true,
                                style: {
                                    fontWeight: 'bold',
                                    color: (Highcharts.theme && Highcharts.theme.textColor) || 'gray'
                                }
                            }
                        },
                        legend: {
                            reversed: true
                        },
                        plotOptions: {
                            series: {
                                stacking: 'normal'
                            }
                        },
                        credits: {
                            enabled: false
                        },
                        series: [{
                            name: 'Male',
                            data: [{mdata}]
                        }, {
                            name: 'Female',
                            data: [{fdata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Top-15-Case-Categories-Without-Neglect'
                        }
                    });
            });
            </script>'''
        result = str(html).replace('{cdata}', cdata)
        result = result.replace('{mdata}', mdata)
        result = result.replace('{fdata}', fdata)
    except Exception as e:
        raise e
    else:
        return result


def intervention_data(request, area_id, cat_id, data):
    """Method to get filtered case"""
    try:
        res = get_case_intervention(request, int(area_id), str(cat_id), data)
        cnt = 0
        fitms, mitms, citms = {}, {}, {}
        cats, fts, mts = [], [], []
        for case in res:
            cnt += 1
            cat_id = case['intervention_id']
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            if cat_id not in citms:
                citms[cat_id] = cat_cnt
            else:
                citms[cat_id] = cat_cnt + citms[cat_id]
            if sex_id == 'SFEM':
                fitms[cat_id] = cat_cnt
            if sex_id == 'SMAL':
                mitms[cat_id] = cat_cnt
        sorted_citms = sorted(
            citms.items(), key=lambda kv: kv[1], reverse=True)
        fnt = 0
        for cts in sorted_citms:
            fnt += 1
            ct = cts[0]
            cat_name = INTV[ct] if ct in INTV else ct
            if not ct:
                cat_name = "No Intervention data"
            cname = "'%s'" % (cat_name)
            dfts = fitms[ct] if ct in fitms else 0
            mfts = mitms[ct] if ct in mitms else 0
            if ct != 'CSIC' and fnt < 17:
                cats.append(cname)
                fts.append(str(dfts))
                mts.append(str(mfts))
        cdata = ','.join(cats)
        fdata = ','.join(fts)
        mdata = ','.join(mts)
        '''
        in plot options
        dataLabels: {
                        enabled: true,
                        color: (Highcharts.theme && Highcharts.
                        theme.dataLabelsColor) || 'white'
                    }
        '''
        html = '''
                <div id="interven" style="min-width: 310px; height: 400px; max-width: 600px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'bar-stacked', 
                    theme = 'default';
                                        
                    Highcharts.chart('interven', {
                        chart: {
                            type: 'bar'
                        },
                        title: {
                            text: 'Top Case Interventions'
                        },
                        xAxis: {
                            categories: [{cdata}]
                        },
                        yAxis: {
                            min: 0,
                            title: {
                                text: 'Case Load'
                            },
                            stackLabels: {
                                enabled: true,
                                style: {
                                    fontWeight: 'bold',
                                    color: (Highcharts.theme && Highcharts.theme.textColor) || 'gray'
                                }
                            }
                        },
                        legend: {
                            reversed: true
                        },
                        plotOptions: {
                            series: {
                                stacking: 'normal'
                            }
                        },
                        credits: {
                            enabled: false
                        },
                        series: [{
                            name: 'Male',
                            data: [{mdata}]
                        }, {
                            name: 'Female',
                            data: [{fdata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Top-Case-Interventions'
                        }
                    });
            });
            </script>'''
        result = str(html).replace('{cdata}', cdata)
        result = result.replace('{mdata}', mdata)
        result = result.replace('{fdata}', fdata)
    except Exception as e:
        raise e
    else:
        return result


def adoption_data(request, area_id, cat_id, data):
    """Method to get filtered case"""
    try:
        adopt_cats = ['IADP', 'IFRC', 'GRDN']
        res = get_case_intervention(request, int(area_id), str(cat_id), data)
        cnt = 0
        fitms, mitms, citms = {}, {}, {}
        cats, fts, mts = [], [], []
        for case in res:
            cnt += 1
            cat_id = case['intervention_id']
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            if cat_id in adopt_cats and cat_cnt > 0:
                if cat_id not in citms:
                    citms[cat_id] = cat_cnt
                else:
                    citms[cat_id] = cat_cnt + citms[cat_id]
                if sex_id == 'SFEM':
                    fitms[cat_id] = cat_cnt
                if sex_id == 'SMAL':
                    mitms[cat_id] = cat_cnt
        sorted_citms = sorted(
            citms.items(), key=lambda kv: kv[1], reverse=True)
        fnt = 0
        cids = []
        for cts in sorted_citms:
            fnt += 1
            ct = cts[0]
            cat_name = INTV[ct] if ct in INTV else ct
            cname = "'%s'" % (cat_name)
            dfts = fitms[ct] if ct in fitms else 0
            mfts = mitms[ct] if ct in mitms else 0
            cids.append(ct)
            cats.append(cname)
            fts.append(str(dfts))
            mts.append(str(mfts))
        blt = 0
        for cts in adopt_cats:
            if cts not in cids and len(cids) == 0:
                blt += 1
                if blt < 3:
                    cat_name = INTV[cts] if cts in INTV else cts
                    cname = "'%s'" % (cat_name)
                    cats.append(cname)
                    fts.append('0')
                    mts.append('0')

        cdata = ','.join(cats)
        fdata = ','.join(fts)
        mdata = ','.join(mts)
        html = '''
                <div id="adopt" style="min-width: 270px; height: 400px;
                max-width: 300px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'responsive',
                    theme = 'default';
                    var chart = Highcharts.chart('adopt', {

                        chart: {
                            type: 'column'
                        },

                        title: {
                            text: 'Adoption report'
                        },

                        xAxis: {
                            categories: [{cdata}],
                            labels: {
                                x: -10
                            }
                        },

                        yAxis: {
                            allowDecimals: false,
                            title: {
                                text: 'Case Load'
                            }
                        },

                        series: [{
                            name: 'Male',
                            data: [{mdata}]
                        }, {
                            name: 'Female',
                            data: [{fdata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Adoption-Report'
                        },

                        responsive: {
                            rules: [{
                                condition: {
                                    maxWidth: 500
                                },
                                chartOptions: {
                                    legend: {
                                        align: 'center',
                                        verticalAlign: 'bottom',
                                        layout: 'horizontal'
                                    },
                                    yAxis: {
                                        labels: {
                                            align: 'left',
                                            x: 0,
                                            y: -5
                                        },
                                        title: {
                                            text: null
                                        }
                                    },
                                    subtitle: {
                                        text: null
                                    },
                                    credits: {
                                        enabled: false
                                    }
                                }
                            }]
                        }
                    });

                    $('#small').click(function () {
                        chart.setSize(400, 300);
                    });

                    $('#large').click(function () {
                        chart.setSize(600, 300);
                    });
                });
                </script>'''
        result = str(html).replace('{cdata}', cdata)
        result = result.replace('{mdata}', mdata)
        result = result.replace('{fdata}', fdata)
    except Exception as e:
        raise e
    else:
        return result


def trafficking_data(request, area_id, cat_id, data):
    """Method to get filtered case"""
    try:
        adopt_cats = ['CSTC', 'CTRF']
        res = get_case_categories(request, int(area_id), data, True)
        cnt = 0
        fitms, mitms, citms = {}, {}, {}
        cats, fts, mts = [], [], []
        for case in res:
            cnt += 1
            cat_id = case['case_category_id']
            cat_cnt = case['unit_count']
            sex_id = str(case['sex_id'])
            if cat_id in adopt_cats and cat_cnt > 0:
                if cat_id not in citms:
                    citms[cat_id] = cat_cnt
                else:
                    citms[cat_id] = cat_cnt + citms[cat_id]
                if sex_id == 'SFEM':
                    fitms[cat_id] = cat_cnt
                if sex_id == 'SMAL':
                    mitms[cat_id] = cat_cnt
        sorted_citms = sorted(
            citms.items(), key=lambda kv: kv[1], reverse=True)
        fnt = 0
        cids = []
        for cts in sorted_citms:
            fnt += 1
            ct = cts[0]
            cat_name = CATEGORY[ct] if ct in CATEGORY else ct
            cname = "'%s'" % (cat_name)
            dfts = fitms[ct] if ct in fitms else 0
            mfts = mitms[ct] if ct in mitms else 0
            cids.append(ct)
            cats.append(cname)
            fts.append(str(dfts))
            mts.append(str(mfts))
        for cts in adopt_cats:
            if cts not in cids:
                cat_name = CATEGORY[cts] if cts in CATEGORY else cts
                cname = "'%s'" % (cat_name)
                cats.append(cname)
                fts.append('0')
                mts.append('0')

        cdata = ','.join(cats)
        fdata = ','.join(fts)
        mdata = ','.join(mts)
        '''
        in plot options
        dataLabels: {
                        enabled: true,
                        color: (Highcharts.theme && H
                        ighcharts.theme.dataLabelsColor) || 'white'
                    }
        '''
        html = '''
                <div id="traffic" style="min-width: 270px; height: 400px;
                max-width: 300px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'responsive',
                    theme = 'default';
                    var chart = Highcharts.chart('traffic', {

                        chart: {
                            type: 'column'
                        },

                        title: {
                            text: 'Trafficking Cases'
                        },

                        xAxis: {
                            categories: [{cdata}],
                            labels: {
                                x: -10
                            }
                        },

                        yAxis: {
                            allowDecimals: false,
                            title: {
                                text: 'Case Load'
                            }
                        },

                        series: [{
                            name: 'Male',
                            data: [{mdata}]
                        }, {
                            name: 'Female',
                            data: [{fdata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Trafficking-cases'
                        },
                        responsive: {
                            rules: [{
                                condition: {
                                    maxWidth: 500
                                },
                                chartOptions: {
                                    legend: {
                                        align: 'center',
                                        verticalAlign: 'bottom',
                                        layout: 'horizontal'
                                    },
                                    yAxis: {
                                        labels: {
                                            align: 'left',
                                            x: 0,
                                            y: -5
                                        },
                                        title: {
                                            text: null
                                        }
                                    },
                                    subtitle: {
                                        text: null
                                    },
                                    credits: {
                                        enabled: false
                                    }
                                }
                            }]
                        }
                    });

                    $('#small').click(function () {
                        chart.setSize(400, 300);
                    });

                    $('#large').click(function () {
                        chart.setSize(600, 300);
                    });
                });
                </script>'''
        result = str(html).replace('{cdata}', cdata)
        result = result.replace('{mdata}', mdata)
        result = result.replace('{fdata}', fdata)
    except Exception as e:
        raise e
    else:
        return result


def timeline_data(request, area_id, cat_id, data):
    """Method to get timeline."""
    try:
        area = str(area_id).zfill(3)
        category = str(cat_id)
        region = '%s County' % (PARAMS[area]) if area in PARAMS else 'National'
        year = str(data['qyear'])
        mon = str(data['mon'])
        html = '''
                <div id="cl" style="min-width: 310px;
                height: 400px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'dynamic-master-detail', theme = 'default';
                    $.getJSON(
                        '/api/v2/cl/{area}/{category}/{year}/{mon}/',
                        function (data) {
                            var detailChart;

                            // create the detail chart
                            function createDetail(masterChart) {

                                // prepare the detail chart
                                var detailData = [],
                                    detailStart = data[0][0];

                                $.each(masterChart.series[0].data, function () {
                                    if (this.x >= detailStart) {
                                        detailData.push(this.y);
                                    }
                                });

                                // create a detail chart referenced by a global variable
                                detailChart = Highcharts.chart('detail-cl-container', {
                                    chart: {
                                        marginBottom: 120,
                                        reflow: false,
                                        marginLeft: 50,
                                        marginRight: 20,
                                        style: {
                                            position: 'absolute'
                                        }
                                    },
                                    credits: {
                                        enabled: false
                                    },
                                    title: {
                                        text: 'Case load distribution for the period'
                                    },
                                    xAxis: {
                                        type: 'datetime'
                                    },
                                    yAxis: {
                                        title: {
                                            text: "Case load"
                                        },
                                        maxZoom: 0.1
                                    },
                                    tooltip: {
                                        formatter: function () {
                                            var point = this.points[0];
                                            return '<b>' + point.series.name + '</b><br/>' + Highcharts.dateFormat('%A %B %e %Y', this.x) + ':<br/>' +
                                                '{region} : ' + Highcharts.numberFormat(point.y, 0) + ' Cases';
                                        },
                                        shared: true
                                    },
                                    legend: {
                                        enabled: false
                                    },
                                    plotOptions: {
                                        series: {
                                            marker: {
                                                enabled: false,
                                                states: {
                                                    hover: {
                                                        enabled: true,
                                                        radius: 3
                                                    }
                                                }
                                            }
                                        }
                                    },
                                    credits: {
                                        enabled: false
                                    },
                                    series: [{
                                        name: 'Reported Cases',
                                        pointStart: detailStart,
                                        pointInterval: 24 * 3600 * 1000,
                                        data: detailData
                                    }],

                                    exporting: {
                                        enabled: true,
                                        filename: 'Kenya-Case-load-distribution-timeline'
                                    }

                                }); // return chart

                            }

                            // create the master chart
                            function createMaster() {
                                Highcharts.chart('master-cl-container', {
                                    chart: {
                                        reflow: false,
                                        borderWidth: 0,
                                        backgroundColor: null,
                                        marginLeft: 50,
                                        marginRight: 20,
                                        zoomType: 'x',
                                        events: {

                                            // listen to the selection event on the master chart to update the
                                            // extremes of the detail chart
                                            selection: function (event) {
                                                var extremesObject = event.xAxis[0],
                                                    min = extremesObject.min,
                                                    max = extremesObject.max,
                                                    detailData = [],
                                                    xAxis = this.xAxis[0];

                                                // reverse engineer the last part of the data
                                                $.each(this.series[0].data, function () {
                                                    if (this.x > min && this.x < max) {
                                                        detailData.push([this.x, this.y]);
                                                    }
                                                });

                                                // move the plot bands to reflect the new detail span
                                                xAxis.removePlotBand('mask-before');
                                                xAxis.addPlotBand({
                                                    id: 'mask-before',
                                                    from: data[0][0],
                                                    to: min,
                                                    color: 'rgba(0, 0, 0, 0.2)'
                                                });

                                                xAxis.removePlotBand('mask-after');
                                                xAxis.addPlotBand({
                                                    id: 'mask-after',
                                                    from: max,
                                                    to: data[data.length - 1][0],
                                                    color: 'rgba(0, 0, 0, 0.2)'
                                                });


                                                detailChart.series[0].setData(detailData);

                                                return false;
                                            }
                                        }
                                    },
                                    title: {
                                        text: null
                                    },
                                    xAxis: {
                                        type: 'datetime',
                                        showLastTickLabel: true,
                                        maxZoom: 14 * 24 * 3600000, //14 days
                                        plotBands: [{
                                            id: 'mask-before',
                                            from: data[0][0],
                                            to: data[data.length - 1][0],
                                            color: 'rgba(0, 0, 0, 0.2)'
                                        }],
                                        title: {
                                            text: null
                                        }
                                    },
                                    yAxis: {
                                        gridLineWidth: 0,
                                        labels: {
                                            enabled: false
                                        },
                                        title: {
                                            text: null
                                        },
                                        min: 0.6,
                                        showFirstLabel: false
                                    },
                                    tooltip: {
                                        formatter: function () {
                                            return false;
                                        }
                                    },
                                    legend: {
                                        enabled: false
                                    },
                                    credits: {
                                        enabled: false
                                    },
                                    plotOptions: {
                                        series: {
                                            fillColor: {
                                                linearGradient: [0, 0, 0, 70],
                                                stops: [
                                                    [0, Highcharts.getOptions().colors[0]],
                                                    [1, 'rgba(255,255,255,0)']
                                                ]
                                            },
                                            lineWidth: 1,
                                            marker: {
                                                enabled: false
                                            },
                                            shadow: false,
                                            states: {
                                                hover: {
                                                    lineWidth: 1
                                                }
                                            },
                                            enableMouseTracking: false
                                        }
                                    },

                                    series: [{
                                        type: 'area',
                                        name: 'USD to EUR',
                                        pointInterval: 24 * 3600 * 1000,
                                        pointStart: data[0][0],
                                        data: data
                                    }],

                                    exporting: {
                                        enabled: false
                                    }

                                }, function (masterChart) {
                                    createDetail(masterChart);
                                }); // return chart instance
                            }

                            // make the container smaller and add a second container for the master chart
                            var $container = $('#cl')
                                .css('position', 'relative');

                            $('<div id="detail-cl-container">')
                                .appendTo($container);

                            $('<div id="master-cl-container">')
                                .css({
                                    position: 'absolute',
                                    top: 300,
                                    height: 100,
                                    width: '100%'
                                })
                                    .appendTo($container);

                            // create master and in its callback, create the detail chart
                            createMaster();
                        }
                    );
                 });
            </script>'''
        result = str(html).replace('{region}', region)
        result = result.replace('{area}', area)
        result = result.replace('{category}', category)
        result = result.replace('{year}', year)
        result = result.replace('{mon}', mon)
    except Exception as e:
        print('error with timeline - %s' % (str(e)))
        raise e
    else:
        return result


def mapping_data(request, area_id, cat_id, data):
    """For mapping data."""
    try:
        area = str(area_id).zfill(3)
        aid = int(area_id)
        geomap = '000' if area == '000' else area
        region = '%s County' % (PARAMS[area]) if area in PARAMS else 'Kenya'
        mname = region.replace(' ', '-')
        label = "{point.properties.AREA_CODE}" if area == '000' else "{point.properties.AREA_NAME}"
        res = get_case_county(request, aid, str(cat_id), data)
        # print 'resssssssssssss', res
        itms = []
        for case in res:
            if aid == 0:
                cval_id = str(case['county_id']).zfill(3)
                # print 'val', cval_id
                area_name = PARAMS[cval_id]
            else:
                sc_id = str(case['sub_county_id'])
                cval_id = sc_id.zfill(3) if sc_id else '0'
                area_name = SC[cval_id] if cval_id in SC else 'County'
            cat_cnt = case['unit_count']
            itm = "['%s', %s]" % (int(cval_id), cat_cnt)
            itms.append(itm)
        data = ','.join(itms)
        html = '''
                <div id="map" style="min-width: 310px; height: 400px;
                max-width: 600px; margin: 0 auto"></div>
                <script>
                $(document).ready(function() {
                    var example = 'geojson',
                    theme = 'default';
                    // Prepare data
                    var data = [{data}];

                    $.getJSON('/static/maps/{geomap}.geojson', function (geojson) {

                        // Initiate the chart
                        Highcharts.mapChart('map', {
                            chart: {
                                map: geojson
                            },

                            title: {
                                text: '{region} case load Map presentation'
                            },

                            mapNavigation: {
                                enabled: true,
                                buttonOptions: {
                                    verticalAlign: 'bottom'
                                }
                            },

                            colorAxis: {
                                tickPixelInterval: 100
                            },
                            credits: {
                                enabled: false
                            },
                            series: [{
                                data: data,
                                keys: ['AREA_CODE', 'value'],
                                joinBy: 'AREA_CODE',
                                name: 'Reported Cases',
                                states: {
                                    hover: {
                                        color: '#a4edba'
                                    }
                                },
                                dataLabels: {
                                    enabled: true,
                                    format: '{label}'
                                }
                            }],
                            exporting: {
                                filename: '{mname}-case-load-map-presentation'
                            }
                        });
                    });
                });
            </script>'''
        result = str(html).replace('{geomap}', geomap)
        result = result.replace('{region}', region)
        result = result.replace('{data}', data)
        result = result.replace('{label}', label)
        result = result.replace('{mname}', mname)
    except Exception as e:
        raise e
    else:
        return result


def top_county_data(request, area_id, cat_id, data):
    """Do top counties."""
    try:
        aid = int(area_id)
        a, b, c, d, e = {}, {}, {}, {}, {}
        areas, area_ids = [], {}
        adatas, bdatas, cdatas, ddatas, edatas = [], [], [], [], []
        res = get_county_agerange(request, aid, str(cat_id), data)
        title = 'Counties case load by age range'
        if aid > 0:
            cid = str(area_id).zfill(3)
            aname = PARAMS[cid]
            title = "%s County case load by age range" % (str(aname))
        for case in res:
            catid = case['age_range'].encode('utf8')[:1]
            cat_id = catid.decode("utf-8")
            cat_cnt = case['unit_count']
            # print('dddt', cat_id, cat_cnt)
            if aid == 0:
                region_id = str(case['county_id']).zfill(3)
            else:
                region_id = str(case['sub_county_id']).zfill(3)
            if region_id not in area_ids:
                area_ids[region_id] = cat_cnt
            else:
                area_ids[region_id] = area_ids[region_id] + cat_cnt
            if cat_id == 'a':
                a[region_id] = cat_cnt
            if cat_id == 'b':
                b[region_id] = cat_cnt
            if cat_id == 'c':
                c[region_id] = cat_cnt
            if cat_id == 'd':
                d[region_id] = cat_cnt
            if cat_id == 'e':
                e[region_id] = cat_cnt
        sorted_citms = sorted(area_ids.items(),
                              key=lambda kv: kv[1], reverse=True)
        fnt = 0
        for itm_id in sorted_citms:
            fnt += 1
            if fnt <= 30:
                itm = itm_id[0]
                sc_itm = SC[itm] if itm in SC else 'County'
                area = PARAMS[itm] if aid == 0 else sc_itm
                if aid > 0:
                    area = '%s SCCO' % (area)
                areas.append("'%s'" % (area))
                a_data = a[itm] if itm in a else 0
                b_data = b[itm] if itm in b else 0
                c_data = c[itm] if itm in c else 0
                d_data = d[itm] if itm in d else 0
                e_data = e[itm] if itm in e else 0
                adatas.append(str(a_data))
                bdatas.append(str(b_data))
                cdatas.append(str(c_data))
                ddatas.append(str(d_data))
                edatas.append(str(e_data))
        regions = ','.join(areas)
        adata = ','.join(adatas)
        bdata = ','.join(bdatas)
        cdata = ','.join(cdatas)
        ddata = ','.join(ddatas)
        edata = ','.join(edatas)
        html = '''
                <div id="tcounty" class="height-sm container"
                style="min-width: 340px;
                min-height: 480px; width: 100%; margin: 0 auto;"></div>
                <script>
                $(document).ready(function() {
                    var example = 'column-stacked',
                    theme = 'default';
                    Highcharts.chart('tcounty', {
                        chart: {
                            type: 'column'
                        },
                        title: {
                            text: '{title}'
                        },
                        xAxis: {
                            categories: [{regions}]
                        },
                        yAxis: {
                            min: 0,
                            title: {
                                text: 'Case Load'
                            },
                            stackLabels: {
                                enabled: true,
                                style: {
                                    fontWeight: 'bold',
                                    color: (Highcharts.theme && Highcharts.theme.textColor) || 'gray'
                                }
                            }
                        },
                        tooltip: {
                            headerFormat: '<b>{point.x}</b><br/>',
                            pointFormat: '{series.name}: {point.y}<br/>Total: {point.stackTotal}'
                        },
                        plotOptions: {
                            column: {
                                stacking: 'normal',
                                dataLabels: {
                                    enabled: true,
                                    color: (Highcharts.theme && Highcharts.theme.dataLabelsColor) || 'white'
                                }
                            }
                        },
                        credits: {
                            enabled: false
                        },
                        series: [{
                            name: 'a.[0 - 5 yrs]',
                            data: [{adata}]
                        }, {
                            name: 'b.[6 - 9 yrs]',
                            data: [{bdata}]
                        }, {
                            name: 'c.[10 - 15 yrs]',
                            data: [{cdata}]
                        }, {
                            name: 'd.[16 - 18 yrs]',
                            data: [{ddata}]
                        }, {
                            name: 'e.[18+ yrs]',
                            data: [{edata}]
                        }],
                        exporting: {
                            filename: 'Kenya-Top-Case-Load-by-agerange'
                        }
                    });
                });
            </script>'''
        result = str(html).replace('{regions}', regions)
        result = result.replace('{title}', title)
        result = result.replace('{adata}', adata)
        result = result.replace('{bdata}', bdata)
        result = result.replace('{cdata}', cdata)
        result = result.replace('{ddata}', ddata)
        result = result.replace('{edata}', edata)
    except Exception as e:
        raise e
    else:
        return result


def map_si(request, area_id, type_id):
    """Method to map institutions."""
    try:
        adatas, bdatas, cdatas, ddatas = [], [], [], []
        tid = INST[type_id] if type_id in INST else 'Children Institutions'
        title = '%s Locations' % (tid)
        res = get_sipop(area_id, type_id)
        for rs in res:
            ttid = str(rs.type_id)
            name = rs.name.replace("'", "")
            lat = rs.latitude
            plong = rs.longitude
            itm = "{'name': '%s', 'lat': %s, 'lon': %s}" % (name, lat, plong)
            if ttid == 'TNRH':
                adatas.append(itm)
            if ttid == 'TNRS':
                bdatas.append(itm)
            if ttid == 'TNRR':
                cdatas.append(itm)
            if ttid == 'TNAP':
                ddatas.append(itm)
        adata = ','.join(adatas)
        bdata = ','.join(bdatas)
        cdata = ','.join(cdatas)
        ddata = ','.join(ddatas)
        # print(type(type_id), type_id)
        ipop = get_instpop(area_id, type_id)
        ccs, cts = {}, {}
        ppts, gts, bts = [], [], []
        rppts, rgts, rbts = [], [], []
        sccs, scts = {}, {}
        for pp in ipop:
            sex = pp['sex']
            dcount = pp['dcount']
            sub_cat = pp['sub_category']
            ccs = get_pop_sum(ccs, pp['case_category'], sex, dcount)
            if sub_cat != pp['case_category']:
                sub_cat = '%s - %s' % (pp['case_category'], sub_cat)
            cts = get_pop_sum(cts, sub_cat, sex, dcount)
        # Sort the values
        for cc in ccs:
            girls = ccs[cc]['girls']
            boys = ccs[cc]['boys']
            sccs[cc] = boys + girls
        sbts = dict(sorted(sccs.items(), key=lambda item: item[1],
                           reverse=True))
        for cc in sbts:
            girls = ccs[cc]['girls']
            boys = ccs[cc]['boys']
            ppts.append("'%s'" % cc)
            gts.append(str(girls))
            bts.append(str(boys))
        cnt = 0
        # Sort the values
        for cc in cts:
            girls = cts[cc]['girls']
            boys = cts[cc]['boys']
            scts[cc] = boys + girls
        sfts = dict(sorted(scts.items(), key=lambda item: item[1],
                           reverse=True))
        for cc in sfts:
            # Radar chart
            cnt += 1
            if cnt < 16:
                rppts.append("'%s'" % cc)
                rgts.append(str(cts[cc]['girls']))
                rbts.append(str(cts[cc]['boys']))

        apts = ','.join(ppts)
        agts = ','.join(gts)
        abts = ','.join(bts)
        # Radar chart

        # print(apts)
        rapts = ','.join(rppts)
        ragts = ','.join(rgts)
        rabts = ','.join(rbts)

        html = '''
               <div id="map" style="min-width: 310px; height: 580px;
               margin: 0 auto"></div>
               <script>
               $(document).ready(function() {
                   var example = 'mappoint-latlon',
                   theme = 'default';
                    // Initiate the chart
                    Highcharts.mapChart('map', {

                        chart: {
                            map: 'countries/ke/ke-all'
                        },

                        title: {
                            text: '{title}'
                        },

                        mapNavigation: {
                            enabled: true
                        },

                        tooltip: {
                            headerFormat: '',
                            pointFormat: '<b>{point.name}</b><br>Lat: {point.lat}, Lon: {point.lon}'
                        },

                        series: [{
                            // Use the gb-all map with no data as a basemap
                            name: 'Basemap',
                            borderColor: '#A0A0A0',
                            nullColor: 'rgba(200, 200, 200, 0.3)',
                            showInLegend: false
                        }, {
                            name: 'Separators',
                            type: 'mapline',
                            nullColor: '#707070',
                            showInLegend: false,
                            enableMouseTracking: false
                        }, {
                            // Specify points using lat/lon
                            type: 'mappoint',
                            name: 'Remand Homes',
                            color: Highcharts.getOptions().colors[1],
                            data: [{adata}]
                        },{
                            // Use the gb-all map with no data as a basemap
                            name: 'Basemap',
                            borderColor: '#A0A0A0',
                            nullColor: 'rgba(200, 200, 200, 0.3)',
                            showInLegend: false
                        }, {
                            name: 'Separators',
                            type: 'mapline',
                            nullColor: '#707070',
                            showInLegend: false,
                            enableMouseTracking: false
                        }, {
                            // Specify points using lat/lon
                            type: 'mappoint',
                            name: 'Rehabilitation Schools',
                            color: Highcharts.getOptions().colors[2],
                            data: [{bdata}]
                        },{
                            // Use the gb-all map with no data as a basemap
                            name: 'Basemap',
                            borderColor: '#A0A0A0',
                            nullColor: 'rgba(200, 200, 200, 0.3)',
                            showInLegend: false
                        }, {
                            name: 'Separators',
                            type: 'mapline',
                            nullColor: '#707070',
                            showInLegend: false,
                            enableMouseTracking: false
                        }, {
                            // Specify points using lat/lon
                            type: 'mappoint',
                            name: 'Rescue Center',
                            color: Highcharts.getOptions().colors[4],
                            data: [{cdata}]
                        },{
                            // Use the gb-all map with no data as a basemap
                            name: 'Basemap',
                            borderColor: '#A0A0A0',
                            nullColor: 'rgba(200, 200, 200, 0.3)',
                            showInLegend: false
                        }, {
                            name: 'Separators',
                            type: 'mapline',
                            nullColor: '#707070',
                            showInLegend: false,
                            enableMouseTracking: false
                        }, {
                            // Specify points using lat/lon
                            type: 'mappoint',
                            name: 'Placement & Assessment',
                            color: Highcharts.getOptions().colors[5],
                            data: [{ddata}]
                        }],
                        credits: {
                            enabled: false
                        },
                        exporting: {
                            filename: 'Kenya-Statutory-Institutions'
                        }
                    });
                });
            Highcharts.chart('chart_container', {
                chart: {
                    type: 'bar'
                },
                title: {
                    text: 'Case Categories'
                },
                xAxis: {
                    categories: [{pts}]
                },
                yAxis: {
                    min: 0,
                    title: {
                        text: 'Case Load'
                    },
                    stackLabels: {
                        enabled: true,
                        style: {
                            fontWeight: 'bold',
                            color: (Highcharts.theme && Highcharts.theme.textColor) || 'gray'
                        }
                    }
                },
                legend: {
                    reversed: false
                },
                credits: {
                            enabled: false
                        },
                plotOptions: {
                    series: {
                        stacking: 'normal'
                    }
                },
                series: [{
                    name: 'Boys',
                    data: [{bts}]
                }, {
                    name: 'Girls',
                    data: [{gts}]
                }]
            });
            Highcharts.chart('sub_container', {
                colors: ['#386cb0', '#beaed4'],
                chart: {
                    type: 'column',
                    inverted: true,
                    polar: true
                },
                title: {
                    text: 'Specific case category details (Top 15)'
                },
                tooltip: {
                    outside: true
                },
                pane: {
                    size: '85%',
                    innerSize: '20%',
                    endAngle: 270
                },
                xAxis: {
                    tickInterval: 1,
                    labels: {
                        align: 'right',
                        useHTML: true,
                        allowOverlap: true,
                        step: 1,
                        y: 3,
                        style: {
                            fontSize: '13px'
                        }
                    },
                    lineWidth: 0,
                    categories: [{rpts}
                    ]
                },
                yAxis: {
                    crosshair: {
                        enabled: true,
                        color: '#333'
                    },
                    lineWidth: 0,
                    tickInterval: 25,
                    reversedStacks: false,
                    endOnTick: true,
                    showLastLabel: true
                },
                plotOptions: {
                    column: {
                        stacking: 'normal',
                        borderWidth: 0,
                        pointPadding: 0,
                        groupPadding: 0.15
                    }
                },
                credits: {
                            enabled: false
                        },
                series: [{
                    name: 'Boys',
                    data: [{rbts}]
                }, {
                    name: 'Girls',
                    data: [{rgts}]
                }]
            });
            </script>'''
        result = str(html).replace('{adata}', adata)
        result = result.replace('{bdata}', bdata)
        result = result.replace('{cdata}', cdata)
        result = result.replace('{ddata}', ddata)
        result = result.replace('{title}', title)
        # Bar chart
        result = result.replace('{pts}', apts)
        result = result.replace('{gts}', agts)
        result = result.replace('{bts}', abts)
        # Radar chart
        result = result.replace('{rpts}', rapts)
        result = result.replace('{rgts}', ragts)
        result = result.replace('{rbts}', rabts)
    except Exception as e:
        raise e
    else:
        return result


def dash_speed(request):
    """Method for speedometer."""
    try:
        html = '''
               <script>
                jQuery.noConflict();
                var example = 'gauge-solid',
                    theme = 'default';
                (function($){ // encapsulate jQuery

var gaugeOptions = {

    chart: {
        type: 'solidgauge'
    },

    title: null,

    pane: {
        center: ['50%', '85%'],
        size: '140%',
        startAngle: -90,
        endAngle: 90,
        background: {
            backgroundColor: (
            Highcharts.theme && Highcharts.theme.background2) || '#EEE',
            innerRadius: '60%',
            outerRadius: '100%',
            shape: 'arc'
        }
    },

    tooltip: {
        enabled: false
    },

    // the value axis
    yAxis: {
        stops: [
            [0.1, '#55BF3B'], // green
            [0.5, '#DDDF0D'], // yellow
            [0.9, '#DF5353'] // red
        ],
        lineWidth: 0,
        minorTickInterval: null,
        tickAmount: 2,
        title: {
            y: -70
        },
        labels: {
            y: 16
        }
    },

    plotOptions: {
        solidgauge: {
            dataLabels: {
                y: 5,
                borderWidth: 0,
                useHTML: true
            }
        }
    }
};

// The speed gauge
var chartSpeed = Highcharts.chart(
'container-speed', Highcharts.merge(gaugeOptions, {
    yAxis: {
        min: 0,
        max: 200,
        title: {
            text: 'Speed'
        }
    },

    credits: {
        enabled: false
    },

    series: [{
        name: 'Speed',
        data: [80],
        dataLabels: {
            format: '<div style="text-align:center"><span style="font-size:25px;color:' +
                ((Highcharts.theme && Highcharts.theme.contrastTextColor) || 'black') + '">{y}</span><br/>' +
                   '<span style="font-size:12px;color:silver">km/h</span></div>'
        },
        tooltip: {
            valueSuffix: ' km/h'
        }
    }]

}));

// The RPM gauge
var chartRpm = Highcharts.chart(
'container-rpm', Highcharts.merge(gaugeOptions, {
    yAxis: {
        min: 0,
        max: 5,
        title: {
            text: 'RPM'
        }
    },

    series: [{
        name: 'RPM',
        data: [1],
        dataLabels: {
            format: '<div style="text-align:center"><span style="font-size:25px;color:' +
                ((Highcharts.theme && Highcharts.theme.contrastTextColor) || 'black') + '">{y:.1f}</span><br/>' +
                   '<span style="font-size:12px;color:silver">* 1000 / min</span></div>'
        },
        tooltip: {
            valueSuffix: ' revolutions/min'
        }
    }]

}));

// Bring life to the dials
setInterval(function () {
    // Speed
    var point,
        newVal,
        inc;

    if (chartSpeed) {
        point = chartSpeed.series[0].points[0];
        inc = Math.round((Math.random() - 0.5) * 100);
        newVal = point.y + inc;

        if (newVal < 0 || newVal > 200) {
            newVal = point.y - inc;
        }

        point.update(newVal);
    }

    // RPM
    if (chartRpm) {
        point = chartRpm.series[0].points[0];
        inc = Math.random() - 0.5;
        newVal = point.y + inc;

        if (newVal < 0 || newVal > 5) {
            newVal = point.y - inc;
        }

        point.update(newVal);
    }
}, 2000);


                })(jQuery);
            </script>
            '''
    except Exception as e:
        raise e
    else:
        return html


def county_status(request):
    """Method to show county summaries."""
    try:
        html = ''''
        /**
 * Highcharts Linear-Gauge series plugin
 */
(function (H) {
    H.seriesType('lineargauge', 'column', null, {
        setVisible: function () {
            H.seriesTypes.column.prototype.setVisible.apply(this, arguments);
            if (this.markLine) {
                this.markLine[this.visible ? 'show' : 'hide']();
            }
        },
        drawPoints: function () {
            // Draw the Column like always
            H.seriesTypes.column.prototype.drawPoints.apply(this, arguments);

            // Add a Marker
            var series = this,
                chart = this.chart,
                inverted = chart.inverted,
                xAxis = this.xAxis,
                yAxis = this.yAxis,
                point = this.points[0], // we know there is only 1 point
                markLine = this.markLine,
                ani = markLine ? 'animate' : 'attr';

            // Hide column
            point.graphic.hide();

            if (!markLine) {
                var path = inverted ? ['M', 0, 0, 'L', -5, -5, 'L', 5, -5, 'L', 0, 0, 'L', 0, 0 + xAxis.len] : ['M', 0, 0, 'L', -5, -5, 'L', -5, 5, 'L', 0, 0, 'L', xAxis.len, 0];
                markLine = this.markLine = chart.renderer.path(path)
                    .attr({
                        'fill': series.color,
                        'stroke': series.color,
                        'stroke-width': 1
                    }).add();
            }
            markLine[ani]({
                translateX: inverted ? xAxis.left + yAxis.translate(point.y) : xAxis.left,
                translateY: inverted ? xAxis.top : yAxis.top + yAxis.len -  yAxis.translate(point.y)
            });
        }
    });
}(Highcharts));

Highcharts.chart('container', {
    chart: {
        type: 'lineargauge',
        inverted: true,
        height: 100
    },
    title: {
        text: 'A Horizontal Linear Gauge'
    },
    xAxis: {
        lineColor: '#C0C0C0',
        labels: {
            enabled: false
        },
        tickLength: 0
    },
    yAxis: {
        min: 0,
        max: 100,
        tickLength: 5,
        tickWidth: 1,
        tickColor: '#C0C0C0',
        gridLineColor: '#C0C0C0',
        gridLineWidth: 1,
        minorTickInterval: 5,
        minorTickWidth: 1,
        minorTickLength: 5,
        minorGridLineWidth: 0,

        title: null,
        labels: {
            format: '{value}%'
        },
        plotBands: [{
            from: 0,
            to: 40,
            color: 'rgba(255,0,0,0.5)'
        }, {
            from: 40,
            to: 80,
            color: 'rgba(255,255,0,0.5)'
        }, {
            from: 80,
            to: 100,
            color: 'rgba(0,255,0,0.5)'
        }]
    },
    legend: {
        enabled: false
    },

    series: [{
        data: [92],
        color: '#000000',
        dataLabels: {
            enabled: true,
            align: 'center',
            format: '{point.y}%'
        }
    }]

}, // Add some life
function (chart) {
    setInterval(function () {
        Highcharts.each(chart.series, function (serie) {
            var point = serie.points[0],
                newVal,
                inc = (Math.random() - 0.5) * 20;

            newVal = point.y + inc;
            if (newVal < 0 || newVal > 100) {
                newVal = point.y - inc;
            }

            point.update(Math.floor(newVal));
        });
    }, 2000);

});'''
    except Exception as e:
        raise e
    else:
        return html


def get_case_loads(request, area_id, cat_ids, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_ids:
            case_categories = case_categories.filter(
                case_category_id__in=cat_ids)
        if area_id == 0:
            cases = case_categories.values(
                'county', 'sex').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
        else:
            cases = case_categories.values(
                'sub_county', 'sex').annotate(unit_count=Sum(
                    'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_sc_case_loads(request, area_id, cat_ids, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_ids:
            case_categories = case_categories.filter(
                case_category_id__in=cat_ids)
        cases = case_categories.values(
            'sub_county_id').annotate(unit_count=Sum(
                'case_count')).order_by('-unit_count')
    except Exception as e:
        raise e
    else:
        return cases


def get_pivot_cases(request, area_id, cat_ids, params):
    """Method to get case category."""
    try:
        case_categories = get_cases(request, params)
        if area_id > 0:
            case_categories = case_categories.filter(county_id=area_id)
        if cat_ids:
            case_categories = case_categories.filter(
                case_category_id__in=cat_ids)
        cases = case_categories.values(
            'county', 'sex', 'age_range', 'sub_county',
            'case_category', 'case_month', 'case_year',
            'intervention')
    except Exception as e:
        raise e
    else:
        return cases
