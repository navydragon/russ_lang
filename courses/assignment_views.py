import hashlib
import json
import re
import secrets
from datetime import timedelta
from functools import wraps

from django.conf import settings
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import constant_time_compare
from django.views.decorators.cache import never_cache
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from config.task_pages import TASKS_DIR, serve_task_file
from courses.assignment_access import (
    ASSIGNMENT_SESSION_KEY, LAUNCHABLE_TASKS, allowed_assignments, assignment_student,
    exercise_proof, require_assignment_session,
)
from courses.models import AssignmentLaunch, TaskAttempt
from students.models import Student


def _digest(token):
    return hashlib.sha256(token.encode('ascii')).hexdigest()


def _frame_ancestors_header():
    origins = []
    for raw in getattr(settings, 'WEBSOFT_ASSIGNMENT_FRAME_ANCESTORS', ()):
        origin = str(raw).strip().rstrip('/')
        if origin and re.fullmatch(r'https?://[^\s;,\'"]+', origin):
            origins.append(origin)
    return "frame-ancestors 'self'" + (f" {' '.join(origins)}" if origins else '')


def _allow_websoft_framing(view):
    exempt_view = xframe_options_exempt(view)

    @wraps(view)
    def wrapped(request, *args, **kwargs):
        response = exempt_view(request, *args, **kwargs)
        response['Content-Security-Policy'] = _frame_ancestors_header()
        return response

    return wrapped


def _student_task(request, task_id):
    if not settings.WEBSOFT_ASSIGNMENT_TOKEN:
        raise Http404
    student = assignment_student(request)
    if student is None:
        return None, None
    return student, get_object_or_404(allowed_assignments(student), pk=task_id)


@csrf_exempt
@require_POST
@never_cache
def issue_launch(request):
    secret = settings.WEBSOFT_ASSIGNMENT_TOKEN
    if not secret:
        raise Http404
    if not constant_time_compare(request.headers.get('Authorization', ''), f'Bearer {secret}'):
        return JsonResponse({'error': 'Требуется авторизация WebSoft.'}, status=401)
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        data = None
    if isinstance(data, dict):
        student_code = data.get('student_code')
        task_id = data.get('task_id')
        if isinstance(task_id, str) and re.fullmatch(r'[0-9]{1,19}', task_id):
            task_id = int(task_id)
        if (isinstance(student_code, str) and 0 < len(student_code) <= 50
                and type(task_id) is int and 0 < task_id < 2**63):
            student = Student.objects.filter(code=student_code).first()
            task = allowed_assignments(student).filter(pk=task_id).first() if student else None
            if task is None:
                return JsonResponse({'error': 'Студенту недоступно это задание.'}, status=404)
            now = timezone.now()
            token = secrets.token_urlsafe(32)
            AssignmentLaunch.objects.filter(expires_at__lte=now).delete()
            AssignmentLaunch.objects.create(
                token_digest=_digest(token), student=student, task=task,
                expires_at=now + timedelta(seconds=90),
            )
            path = reverse('assignment-redeem', args=[token])
            return JsonResponse({'redeem_path': path, 'expires_in': 90}, status=201)
    return JsonResponse({'error': 'Ожидаются student_code и task_id.'}, status=400)


@require_GET
@never_cache
@_allow_websoft_framing
def redeem_launch(request, token):
    if not settings.WEBSOFT_ASSIGNMENT_TOKEN or not re.fullmatch(r'[A-Za-z0-9_-]{43}', token):
        raise Http404
    # Speculative loads must not consume the student's one-time link.
    if any('prefetch' in request.headers.get(header, '').lower() for header in ('Purpose', 'Sec-Purpose')):
        return JsonResponse({'error': 'Откройте ссылку из WebSoft.'}, status=403)
    pending = AssignmentLaunch.objects.filter(pk=_digest(token), expires_at__gt=timezone.now())
    launch = pending.select_related('student').first()
    if launch is None or not pending.delete()[0]:
        return render(request, 'courses/assignment_unavailable.html', status=410)
    if not allowed_assignments(launch.student).filter(pk=launch.task_id).exists():
        raise Http404
    current = request.session.get(ASSIGNMENT_SESSION_KEY, {})
    if current.get('student_id') != launch.student_id:
        request.session.cycle_key()
    request.session[ASSIGNMENT_SESSION_KEY] = {
        'student_id': launch.student_id,
        'expires_at': (timezone.now() + timedelta(hours=1)).timestamp(),
    }
    response = redirect('student-assignment', task_id=launch.task_id)
    response['Referrer-Policy'] = 'no-referrer'
    return response


@require_GET
@never_cache
@_allow_websoft_framing
def assignment(request, task_id):
    student, task = _student_task(request, task_id)
    if student is None:
        return render(request, 'courses/assignment_unavailable.html', status=401)
    return render(request, 'courses/student_assignment.html', {
        'student': student,
        'task': task,
        'exercise': LAUNCHABLE_TASKS[task.code].html_path,
        'exercise_proof': exercise_proof(request, task.pk),
    })


@require_GET
@never_cache
@_allow_websoft_framing
def exercise_file(request, task_id, path):
    student, task = _student_task(request, task_id)
    if student is None:
        return render(request, 'courses/assignment_unavailable.html', status=401)
    if path.lower().endswith('.html') and path != LAUNCHABLE_TASKS[task.code].html_path:
        raise Http404
    if path == 'api-config.js':
        config = (TASKS_DIR / path).read_text(encoding='utf-8')
        proof = json.dumps(exercise_proof(request, task.pk))
        response = HttpResponse(
            f'window.assignmentExerciseProof = {proof};\n{config}',
            content_type='text/javascript; charset=utf-8',
        )
        response['Cross-Origin-Resource-Policy'] = 'same-origin'
        return response
    return serve_task_file(request, path)


def _feedback(attempt):
    try:
        data = json.loads(attempt.results)
    except ValueError:
        return [attempt.results] if attempt.results else []
    if not isinstance(data, dict):
        return []
    text = [data.get(key) for key in ('feedback', 'quality_notes')]
    recognized = data.get('recognized')
    if isinstance(recognized, str) and recognized.strip():
        text.append(f'Распознанный текст: {recognized}')
    recommendations = data.get('recommendations')
    if isinstance(recommendations, list):
        text.extend(recommendations)
    return [item for item in text if isinstance(item, str) and item.strip()]


@require_GET
@never_cache
@require_assignment_session
def assignment_attempts(request, task_id):
    if not settings.WEBSOFT_ASSIGNMENT_TOKEN or request.assignment_task.pk != task_id:
        raise Http404
    student, task = request.assignment_student, request.assignment_task
    history = TaskAttempt.objects.filter(student=student, task=task).order_by('-datetime', '-pk')
    page = Paginator(history, 20).get_page(request.GET.get('page'))
    return render(request, 'courses/assignment_attempts.html', {
        'task': task, 'page': page,
        'attempts': [(attempt, _feedback(attempt)) for attempt in page],
    })
