from django.urls import path

from courses.assignment_access import require_assignment_session
from . import views
from . import dictation_views, university_question_views

def exercise_path(route, view, kwargs=None, name=None):
    return path(route, require_assignment_session(view), kwargs=kwargs, name=name)


urlpatterns = [
    path('quiz_result', views.quiz_result, name='quiz_result'),
    exercise_path('seasons/dative/check', views.word_selection_check, {'task_code': 'AI_9_2', 'show_feedback': True}),
    exercise_path('homework/dative/check', views.word_selection_check, {'task_code': 'AI_9_7', 'show_feedback': True}),
    exercise_path('important-errand/motion/check', views.word_selection_check, {'task_code': 'AI_9_11', 'show_feedback': True}),
    exercise_path('twelve-seconds/motion/check', views.word_selection_check, {'task_code': 'AI_10_33', 'show_feedback': True}),
    exercise_path('university-questions/start', university_question_views.start),
    exercise_path('university-questions/state', university_question_views.state),
    exercise_path('university-questions/answer', university_question_views.answer),
    exercise_path('dictation/start', dictation_views.start, name='dictation_start'),
    exercise_path('dictation/state', dictation_views.state, name='dictation_state'),
    exercise_path('dictation/answer', dictation_views.answer, name='dictation_answer'),
    exercise_path('neighborhood-verbs/check', views.neighborhood_verbs_check),
    exercise_path('profession/accusative/check', views.word_selection_check, {'task_code': 'AI_6_2'}),
    exercise_path('arbat/genitive/check', views.word_selection_check, {'task_code': 'AI_6_15'}),
    exercise_path('biography/genitive/check', views.word_selection_check, {'task_code': 'AI_6_8'}),
    exercise_path('kremlin/genitive/check', views.word_selection_check, {'task_code': 'AI_6_10'}),
    exercise_path('shop/accusative/check', views.word_selection_check, {'task_code': 'AI_6_16'}),
    exercise_path('motion-verbs/check', views.word_selection_check, {'task_code': 'AI_8_3', 'show_feedback': True}),
    exercise_path('university-excursion/verbs/check', views.word_selection_check, {'task_code': 'AI_8_7', 'show_feedback': True}),
    exercise_path('excursion/highlight/check', views.excursion_highlight_check),
    exercise_path('winter-holidays/check', views.winter_holidays_check),
    exercise_path('story/check', views.story_check, name='story_check'),
    exercise_path('retelling/check', views.retelling_check, name='retelling_check'),
    exercise_path('picture-question/check', views.picture_question_check, name='picture_question_check'),
    exercise_path('speaking/check', views.speaking_check, name='speaking_check'),
    exercise_path('speaking/complete', views.speaking_complete, name='speaking_complete'),
    exercise_path('reading/check', views.reading_check, name='reading_check'),
    exercise_path('reading/complete', views.reading_complete, name='reading_complete'),
]
