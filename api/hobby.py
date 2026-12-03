import json
import re
from pathlib import Path


SOURCE = json.loads(
    (Path(__file__).resolve().parents[1] / 'tasks/lesson10/hobby/source.json').read_text(encoding='utf-8')
)
REFERENCE_TEXT = '\n\n'.join(SOURCE['paragraphs'])
SENTENCES = re.split(r'(?<=[.!?])\s+', REFERENCE_TEXT)

# «Музыкой» в первом предложении с «увлекаюсь» служит примером на странице.
QUESTION_BANK = (
    ('музыкальной', 'В какой школе рассказчик занимался музыкой?'),
    ('рисованием', 'Чем Даня увлекалась в школе?'),
    ('балетом', 'Чем увлекается Лариса?'),
    ('балериной', 'Кем Лариса хотела стать?'),
    ('рок-музыкой', 'Чем интересуется Ки Чжун?'),
    ('рок-музыкантами', 'Кем интересуется Ки Чжун?'),
    ('спортом', 'Чем любит заниматься Фей?'),
    ('волейболом', 'Каким видом спорта, кроме баскетбола и футбола, любит заниматься Фей?'),
    ('баскетболом', 'Каким видом спорта, кроме волейбола и футбола, любит заниматься Фей?'),
    ('футболом', 'Каким видом спорта, кроме волейбола и баскетбола, любит заниматься Фей?'),
    ('театром', 'Чем увлекается Тосика?'),
)
QUESTION_CONTEXTS = tuple(
    next(sentence for sentence in SENTENCES if target in sentence).partition(target)
    for target, _ in QUESTION_BANK
)
