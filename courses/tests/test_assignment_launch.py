import re
from datetime import timedelta

from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from courses.assignment_access import LAUNCHABLE_TASKS
from courses.models import AssignmentLaunch, Course, Lesson, Task, TaskAttempt
from students.models import Group, Student


@override_settings(WEBSOFT_ASSIGNMENT_TOKEN='test-secret', WEBSOFT_ASSIGNMENT_ORIGIN='https://testserver')
class AssignmentLaunchTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        course = Course.objects.create(name='Курс')
        lesson = Lesson.objects.create(name='Урок', position=1, course=course)
        cls.task = Task.objects.create(name='Говорение', position=1, lesson=lesson, code='AI_1_3')
        cls.other_task = Task.objects.create(name='Диктант', position=2, lesson=lesson, code='AI_3_8')
        group = Group.objects.create(name='Группа', code='group')
        group.courses.add(course)
        cls.student = Student.objects.create(first_name='Тест', last_name='Иванов', code='ivanov', group=group)
        cls.other = Student.objects.create(first_name='Тест', last_name='Петров', code='petrov', group=group)
        cls.outsider = Student.objects.create(first_name='Тест', last_name='Сидоров', code='sidorov')

    def issue(self, student, task=None, auth='Bearer test-secret'):
        task = task or self.task
        return self.client.post(
            reverse('assignment-launch'),
            {'student_code': student.code, 'task_id': str(task.pk)},
            content_type='application/json', HTTP_AUTHORIZATION=auth,
        )

    def sign_in(self, student, task=None, client=None):
        client = client or self.client
        task = task or self.task
        issue = self.issue(student, task)
        self.assertEqual(issue.status_code, 201)
        response = client.get(issue.json()['redeem_path'])
        self.assertRedirects(response, reverse('student-assignment', args=[task.pk]),
                             fetch_redirect_response=False)
        script = client.get(reverse('assignment-exercise', args=[task.pk, 'api-config.js']))
        proof = re.search(r'window.assignmentExerciseProof = "([^"]+)"', script.content.decode())[1]
        return issue.json()['redeem_path'], {
            'HTTP_X_ASSIGNMENT_EXERCISE': proof,
            'HTTP_ORIGIN': 'https://testserver',
        }

    def test_issue_requires_websoft_and_enrolment(self):
        self.assertEqual(self.issue(self.student, auth='').status_code, 401)
        self.assertEqual(self.issue(self.outsider).status_code, 404)
        self.assertEqual(AssignmentLaunch.objects.count(), 0)

    def test_token_expires_and_is_single_use(self):
        path, _ = self.sign_in(self.student)
        self.assertEqual(Client().get(path).status_code, 410)
        path = self.issue(self.student).json()['redeem_path']
        AssignmentLaunch.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.get(path).status_code, 410)

    def test_launch_page_and_history_show_only_current_student_and_task(self):
        for student, task, feedback in (
            (self.student, self.task, '<script>мой результат</script>'),
            (self.other, self.task, 'чужой результат'),
            (self.student, self.other_task, 'другое задание'),
        ):
            TaskAttempt.objects.create(student=student, task=task, datetime=timezone.now(), results=feedback)
        page = reverse('student-assignment', args=[self.task.pk])
        history = reverse('assignment-attempts', args=[self.task.pk])
        self.assertEqual(self.client.get(history).status_code, 401)
        _, proof = self.sign_in(self.student)
        response = self.client.get(page)
        self.assertContains(response, 'Иванов Тест')
        self.assertContains(response, 'Прошлые попытки')
        self.assertNotIn('X-Frame-Options', response.headers)
        self.assertEqual(
            response.headers['Content-Security-Policy'],
            "frame-ancestors 'self' https://course.emiit.ru",
        )
        response = self.client.get(history, **proof)
        self.assertContains(response, '&lt;script&gt;мой результат&lt;/script&gt;')
        self.assertNotContains(response, 'чужой результат')
        self.assertNotContains(response, 'другое задание')
        self.assertIn('no-store', response.headers['Cache-Control'])
        self.assertEqual(response.headers['X-Frame-Options'], 'DENY')
        exercise = reverse('assignment-exercise', args=[self.task.pk, LAUNCHABLE_TASKS[self.task.code].html_path])
        response = self.client.get(exercise)
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('X-Frame-Options', response.headers)
        self.assertEqual(
            response.headers['Content-Security-Policy'],
            "frame-ancestors 'self' https://course.emiit.ru",
        )
        self.student.group.courses.clear()
        self.assertEqual(self.client.get(page).status_code, 404)

    def test_framing_headers_for_launch_assignment_and_exercise(self):
        expected_csp = "frame-ancestors 'self' https://course.emiit.ru"
        page = reverse('student-assignment', args=[self.task.pk])
        exercise_html = reverse(
            'assignment-exercise', args=[self.task.pk, LAUNCHABLE_TASKS[self.task.code].html_path],
        )
        exercise_cfg = reverse('assignment-exercise', args=[self.task.pk, 'api-config.js'])

        unauth_page = self.client.get(page)
        self.assertEqual(unauth_page.status_code, 401)
        self.assertNotIn('X-Frame-Options', unauth_page.headers)
        self.assertEqual(unauth_page.headers['Content-Security-Policy'], expected_csp)

        issue = self.issue(self.student)
        self.assertEqual(issue.status_code, 201)
        redeem_path = issue.json()['redeem_path']
        redeem_ok = self.client.get(redeem_path)
        self.assertEqual(redeem_ok.status_code, 302)
        self.assertNotIn('X-Frame-Options', redeem_ok.headers)
        self.assertEqual(redeem_ok.headers['Content-Security-Policy'], expected_csp)

        redeem_used = Client().get(redeem_path)
        self.assertEqual(redeem_used.status_code, 410)
        self.assertNotIn('X-Frame-Options', redeem_used.headers)
        self.assertEqual(redeem_used.headers['Content-Security-Policy'], expected_csp)

        for url in (page, exercise_html, exercise_cfg):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200)
            self.assertNotIn('X-Frame-Options', response.headers)
            self.assertEqual(response.headers['Content-Security-Policy'], expected_csp)

        with override_settings(WEBSOFT_ASSIGNMENT_FRAME_ANCESTORS=[]):
            response = self.client.get(page)
            self.assertNotIn('X-Frame-Options', response.headers)
            self.assertEqual(response.headers['Content-Security-Policy'], "frame-ancestors 'self'")

        with override_settings(WEBSOFT_ASSIGNMENT_FRAME_ANCESTORS=['https://portal.emiit.ru/', '*']):
            response = self.client.get(page)
            self.assertNotIn('X-Frame-Options', response.headers)
            self.assertEqual(
                response.headers['Content-Security-Policy'],
                "frame-ancestors 'self' https://portal.emiit.ru",
            )

    def test_result_uses_session_and_open_exercise(self):
        url = reverse('speaking_complete')
        body = {'student_code': self.other.code, 'task_code': self.task.code, 'steps': [{}, {}, {}]}
        self.assertEqual(self.client.post(url, body, content_type='application/json').status_code, 401)
        _, proof = self.sign_in(self.student)
        response = self.client.post(url, body, content_type='application/json', **proof)
        self.assertTrue(response.json()['saved'])
        self.assertEqual(TaskAttempt.objects.get().student, self.student)
        body['task_code'] = self.other_task.code
        response = self.client.post(url, body, content_type='application/json', **proof)
        self.assertFalse(response.json()['saved'])
        self.sign_in(self.other)
        self.assertEqual(self.client.post(url, body, content_type='application/json', **proof).status_code, 403)
        self.assertEqual(TaskAttempt.objects.count(), 1)

    def test_different_student_cannot_read_active_run(self):
        _, proof = self.sign_in(self.student, self.other_task)
        response = self.client.post(
            reverse('dictation_start'),
            {'task_code': self.other_task.code, 'student_code': self.other.code},
            content_type='application/json', **proof,
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['authenticated'])
        state = reverse('dictation_state') + '?run_id=' + response.json()['run_id']
        self.assertEqual(self.client.get(state, **proof).status_code, 200)
        client = Client()
        _, other_proof = self.sign_in(self.other, self.other_task, client)
        self.assertEqual(client.get(state, **other_proof).status_code, 404)
