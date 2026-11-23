"""Текст о Марте и Филиппе и ключ к упражнению на глаголы движения."""

import json
from pathlib import Path
import re


SOURCE = json.loads(
    (Path(__file__).resolve().parents[1] / 'tasks/lesson8/motion_verbs/source.json')
    .read_text(encoding='utf-8')
)
REFERENCE_TEXT = '\n'.join(SOURCE['paragraphs'])
WORDS = re.findall(r'[А-Яа-яЁё]+', REFERENCE_TEXT)
MOTION_VERB_INDEXES = frozenset({
    3,   # идут пешком
    19,  # едут на Красную площадь
    32,  # ходят в Исторический музей
    47,  # шли по Красной площади
    57,  # шли на экскурсию
    62,  # едут на метро
})
