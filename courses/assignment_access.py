from functools import wraps
import re

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from courses.models import Task
from courses.task_catalog import TASK_CATALOG, RETIRED_AI_CODES
from students.models import Student


ASSIGNMENT_SESSION_KEY = 'websoft_assignment_student'
LAUNCHABLE_TASKS = {item.code: item for item in TASK_CATALOG if item.html_path}
AI_RESULT_CODES = RETIRED_AI_CODES | {
    code for item in TASK_CATALOG for code in (item.code, item.legacy_code) if code
}


def assignment_student(request):
    identity = request.session.get(ASSIGNMENT_SESSION_KEY)
    if not identity or identity['expires_at'] <= timezone.now().timestamp():
        return None
    return Student.objects.filter(pk=identity['student_id']).first()


def allowed_assignments(student):
    if student.group_id is None:
        return Task.objects.none()
    return Task.objects.filter(
        lesson__course__groups=student.group_id,
        code__in=LAUNCHABLE_TASKS,
    )


def exercise_proof(request, task_id):
    digest = salted_hmac(
        'websoft-assignment-exercise',
        f'{request.session.session_key}:{task_id}',
        algorithm='sha256',
    ).hexdigest()
    return f'{task_id}.{digest}'


def set_exercise_run_owner(request, run):
    student = getattr(request, 'assignment_student', None)
    if student is None:
        return True
    if request.assignment_task.code != run['task_code']:
        return False
    run['student_code'] = ''
    run['assignment_student_id'] = student.pk
    return True


def owns_exercise_run(request, run):
    student = getattr(request, 'assignment_student', None)
    owner_id = run.get('assignment_student_id')
    if student is None:
        return owner_id is None
    return owner_id == student.pk and run['task_code'] == request.assignment_task.code


def require_assignment_session(view):
    """Protect exercise API calls after the portal integration is enabled."""
    @wraps(view)
    def secured(request, *args, **kwargs):
        if not settings.WEBSOFT_ASSIGNMENT_TOKEN:
            return view(request, *args, **kwargs)
        student = assignment_student(request)
        if student is None:
            return JsonResponse({'error': 'Откройте задание из WebSoft.'}, status=401)
        proof = request.headers.get('X-Assignment-Exercise', '')
        if not re.fullmatch(r'[0-9]{1,19}\.[a-f0-9]{64}', proof):
            return JsonResponse({'error': 'Откройте задание из WebSoft.'}, status=403)
        task_id = int(proof.split('.', 1)[0])
        if task_id >= 2**63 or not constant_time_compare(proof, exercise_proof(request, task_id)):
            return JsonResponse({'error': 'Сессия задания изменилась. Откройте его снова.'}, status=403)
        task = allowed_assignments(student).filter(pk=task_id).first()
        if task is None:
            return JsonResponse({'error': 'Задание недоступно.'}, status=403)
        if request.method == 'POST':
            # The exercise sends same-origin fetch requests, including for audio uploads.
            origin = request.headers.get('Origin')
            expected = settings.WEBSOFT_ASSIGNMENT_ORIGIN or f'{request.scheme}://{request.get_host()}'
            if origin != expected:
                return JsonResponse({'error': 'Запрос должен исходить со страницы задания.'}, status=403)
        request.assignment_student = student
        request.assignment_task = task
        return view(request, *args, **kwargs)
    return secured
