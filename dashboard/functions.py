import uuid
from django.utils import timezone
from django.db.models import Sum
from .models import Visitors


def handle_visits(request):
    """Method to save visits."""
    try:
        ip = request.META.get('REMOTE_ADDR', '127.0.0.1')
        ua = request.META.get('HTTP_USER_AGENT', '<unknown>')[:255]
        if request.session.get('visitor_id'):
            vid = request.session.get('visitor_id')
            print('Old Visitor', vid)
            save_visit(request, vid, ip, ua)
        else:
            vid = str(uuid.uuid4())
            request.session['visitor_id'] = vid
            print('New Visitor', vid)
            save_visit(request, vid, ip, ua)
    except Exception as e:
        raise e
    else:
        pass


def save_visit(request, vid, ip, ua):
    """Method to save visit."""
    try:
        dfts = {"ip_address": ip, "browser": ua, "visit_count": 1}
        visit, created = Visitors.objects.get_or_create(
            visitor=vid, defaults=dfts)
        if created:
            print('New Visitor')
        else:
            time_now = timezone.now()
            visit.visit_count = visit.visit_count + 1
            visit.visit_timestamp = time_now
            visit.save()
            print('Update')
    except Exception as e:
        raise e
    else:
        pass


def get_visits():
    """Method to get all visits."""
    try:
        visits = Visitors.objects.filter(
            visit_count__isnull=False).aggregate(Sum('visit_count'))
    except Exception as e:
        raise e
    else:
        return str(visits['visit_count__sum']).zfill(10)
