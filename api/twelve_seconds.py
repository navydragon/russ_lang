import json
import re
from pathlib import Path


SOURCE = json.loads(
    (Path(__file__).resolve().parents[1] / 'tasks/lesson10/twelve_seconds/source.json')
    .read_text(encoding='utf-8')
)
REFERENCE_TEXT = '\n\n'.join(SOURCE['paragraphs'])
WORDS = re.findall(r'[А-Яа-яЁё]+', REFERENCE_TEXT)
# Приставочные формы учебной группы глаголов движения «идти» и «лететь».
PREFIXED_MOTION_INDEXES = frozenset(
    index for index, word in enumerate(WORDS)
    if word.lower() in {'вошёл', 'полетел', 'пойду', 'полететь', 'ушёл'}
)
