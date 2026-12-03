"""Общий текст и ключ дательного падежа для AI_9_1 и AI_9_2."""
import json
import re
from pathlib import Path

SOURCE = json.loads((Path(__file__).resolve().parents[1] / 'tasks/lesson9/seasons/source.json').read_text(encoding='utf-8'))
REFERENCE_TEXT = '\n\n'.join(SOURCE['paragraphs'])
WORDS = re.findall(r'[А-Яа-яЁё]+', REFERENCE_TEXT)
# Все восемь вхождений местоимений; повторы оцениваются независимо.
DATIVE_INDEXES = frozenset(i for i, word in enumerate(WORDS) if word.casefold() in {'мне', 'нам', 'им', 'вам', 'тебе', 'ему'})
