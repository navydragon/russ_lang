import json
from unittest.mock import patch

from django.test import TestCase

from .seasons import DATIVE_INDEXES, WORDS
from .word_selection import score_selected_words
from .reading_check import DIRECT_READING_CODES, READING_TASKS


class SeasonsTests(TestCase):
    def test_key_has_all_eight_occurrences_and_penalizes_extras(self):
        self.assertEqual([WORDS[i].casefold() for i in sorted(DATIVE_INDEXES)],
                         ['мне', 'нам', 'им', 'вам', 'тебе', 'мне', 'мне', 'ему'])
        self.assertEqual(score_selected_words(list(DATIVE_INDEXES), WORDS, DATIVE_INDEXES)['score'], 100)
        self.assertEqual(score_selected_words(list(DATIVE_INDEXES) + [0], WORDS, DATIVE_INDEXES)['score'], 88)
        self.assertEqual(score_selected_words(list(range(len(WORDS))), WORDS, DATIVE_INDEXES)['score'], 0)

    @patch('api.views._persist_story_attempt', return_value=(True, None))
    def test_endpoint_uses_own_code_and_returns_word_feedback(self, persist):
        response = self.client.post('/api/seasons/dative/check', json.dumps({
            'task_code': 'AI_9_2', 'student_code': 'TEST', 'selected': sorted(DATIVE_INDEXES),
        }), content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['score'], 100)
        self.assertEqual(response.json()['word_feedback']['correct'], sorted(DATIVE_INDEXES))
        self.assertEqual(persist.call_args.args[1], 'AI_9_2')

    def test_endpoint_rejects_other_task_and_invalid_indexes(self):
        for code, selected in [('AI_9_1', []), ('AI_9_2', [-1]), ('AI_9_2', [True])]:
            response = self.client.post('/api/seasons/dative/check', json.dumps({
                'task_code': code, 'selected': selected,
            }), content_type='application/json')
            self.assertEqual(response.status_code, 400)

    def test_reading_uses_same_source_with_independent_save_code(self):
        from .seasons import REFERENCE_TEXT
        task = READING_TASKS['lesson9_seasons_reading']
        self.assertEqual(task['reference_text'], REFERENCE_TEXT)
        self.assertEqual(task['max_duration_sec'], 180)
        self.assertEqual(DIRECT_READING_CODES['lesson9_seasons_reading'], 'AI_9_1')
