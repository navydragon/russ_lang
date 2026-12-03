from django.urls import path

from . import views
from . import dictation_views, university_question_views

urlpatterns = [
    path('seasons/dative/check', views.word_selection_check, {'task_code': 'AI_9_2', 'show_feedback': True}),
    path('homework/dative/check', views.word_selection_check, {'task_code': 'AI_9_7', 'show_feedback': True}),
    path('important-errand/motion/check', views.word_selection_check, {'task_code': 'AI_9_11', 'show_feedback': True}),
    path('twelve-seconds/motion/check', views.word_selection_check, {'task_code': 'AI_10_33', 'show_feedback': True}),
    path('university-questions/start', university_question_views.start),
    path('university-questions/state', university_question_views.state),
    path('university-questions/answer', university_question_views.answer),
    path('dictation/start', dictation_views.start, name='dictation_start'),
    path('dictation/state', dictation_views.state, name='dictation_state'),
    path('dictation/answer', dictation_views.answer, name='dictation_answer'),
    path('quiz_result', views.quiz_result, name='quiz_result'),
    path('neighborhood-verbs/check', views.neighborhood_verbs_check),
    path('profession/accusative/check', views.word_selection_check, {'task_code': 'AI_6_2'}),
    path('arbat/genitive/check', views.word_selection_check, {'task_code': 'AI_6_15'}),
    path('biography/genitive/check', views.word_selection_check, {'task_code': 'AI_6_8'}),
    path('kremlin/genitive/check', views.word_selection_check, {'task_code': 'AI_6_10'}),
    path('shop/accusative/check', views.word_selection_check, {'task_code': 'AI_6_16'}),
    path('motion-verbs/check', views.word_selection_check, {'task_code': 'AI_8_3', 'show_feedback': True}),
    path('university-excursion/verbs/check', views.word_selection_check, {'task_code': 'AI_8_7', 'show_feedback': True}),
    path('excursion/highlight/check', views.excursion_highlight_check),
    path('winter-holidays/check', views.winter_holidays_check),
    path('story/check', views.story_check, name='story_check'),
    path('retelling/check', views.retelling_check, name='retelling_check'),
    path('picture-question/check', views.picture_question_check, name='picture_question_check'),
    path('speaking/check', views.speaking_check, name='speaking_check'),
    path('speaking/complete', views.speaking_complete, name='speaking_complete'),
    path('reading/check', views.reading_check, name='reading_check'),
    path('reading/complete', views.reading_complete, name='reading_complete'),
]
