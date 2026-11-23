"""Источник и ключ для заданий об экскурсии в Московский университет."""

import json
from pathlib import Path
import re


SOURCE = json.loads(
    (Path(__file__).resolve().parents[1] / 'tasks/lesson8/university_excursion/source.json')
    .read_text(encoding='utf-8')
)
REFERENCE_TEXT = '\n'.join(SOURCE['paragraphs'])
WORDS = re.findall(r'[А-Яа-яЁё]+', REFERENCE_TEXT)
MOTION_VERB_INDEXES = frozenset({
    3,    # ездили на экскурсию
    13,   # ездил туда
    34,   # ехали в университет
    50,   # ехали недолго
    94,   # шли по библиотеке
    128,  # пойдём в спортивный комплекс
    136,  # ходили по спортивным залам
})

SPOKEN_FORMS = {
    '25': 'двадцать пять',
    '26': 'двадцать шесть',
    'мгу': 'эм гэ у',
    'эм гэ у': 'эм гэ у',
    '5': 'пять',
    '40': 'сорок',
    '5040000': 'пять миллионов сорок тысяч',
}
SPOKEN_REFERENCE_TEXT = re.sub(
    r'\b\w+\b', lambda match: SPOKEN_FORMS.get(match[0].casefold(), match[0]), REFERENCE_TEXT,
)
