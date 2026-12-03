from __future__ import annotations

import logging
import json
from pathlib import Path
import re
import math
from difflib import SequenceMatcher
from typing import Any, Optional

from .speaking_nexara import (
    extract_recognized_text,
    extract_word_timestamps,
    normalize_ru,
    tokenize_ru,
    transcribe_audio,
)
from .excursion import REFERENCE_TEXT as EXCURSION_REFERENCE_TEXT
from .profession import REFERENCE_TEXT as PROFESSION_REFERENCE_TEXT
from .arbat import REFERENCE_TEXT as ARBAT_REFERENCE_TEXT
from .biography import REFERENCE_TEXT as BIOGRAPHY_REFERENCE_TEXT
from .kremlin import READING_REFERENCE_TEXT as KREMLIN_REFERENCE_TEXT
from .shop import REFERENCE_TEXT as SHOP_REFERENCE_TEXT
from .motion_verbs import REFERENCE_TEXT as MOTION_VERBS_REFERENCE_TEXT
from .university_excursion import SPOKEN_FORMS as UNIVERSITY_EXCURSION_SPOKEN_FORMS
from .university_excursion import SPOKEN_REFERENCE_TEXT as UNIVERSITY_EXCURSION_REFERENCE_TEXT
from .street_meeting import REFERENCE_TEXT as STREET_MEETING_REFERENCE_TEXT
from .seasons import REFERENCE_TEXT as SEASONS_REFERENCE_TEXT
from .homework import REFERENCE_TEXT as HOMEWORK_REFERENCE_TEXT
from .important_errand import REFERENCE_TEXT as IMPORTANT_ERRAND_REFERENCE_TEXT
from .audio_duration import measure_audio_duration
from .hobby import REFERENCE_TEXT as HOBBY_REFERENCE_TEXT
from .twelve_seconds import REFERENCE_TEXT as TWELVE_SECONDS_REFERENCE_TEXT

logger = logging.getLogger('api')

TASK_ID_UNIVERSITY = 'university'
MAX_DURATION_SEC = 180.0
MIN_PAUSE_SEC = 0.30
COVERAGE_TOKEN_RATIO = 0.60
READING_PASS_SCORE = 60
READING_PAUSE_POINTS = 10
TASK_ID_PHOTO_ALBUM = 'photo_album'
MIN_COMMA_PAUSE_SEC = 0.15
MAX_COMMA_PAUSE_SEC = 0.60

PHOTO_ALBUM_REFERENCE_TEXT = (
    'Это я. Это моя семья. Это мой отец. Его зовут Владимир Петрович. Он инженер. '
    'А это моя мать. Её зовут Тамара Ивановна. Она врач. '
    'Это мой брат, его зовут Саша. Он студент. '
    'А это моя сестра, её зовут Наташа. Она тоже студентка.'
)

UNIVERSITY_REFERENCE_TEXT = (
    'Вот наш университет. Это большое здание. Вот вход. Это первый этаж. '
    'Здесь красивый зал. Тут сейчас интересная лекция. '
    'Справа новая библиотека, а слева – наша столовая.\n'
    'А это третий этаж. Это механический факультет. Здесь большие и маленькие аудитории. '
    'Там новые столы и стулья. Вот иностранные студенты, а там – наш деканат.\n'
    'Недалеко спортивный комплекс. Здесь наши спортсмены и спортсменки. '
    'Там спортивные залы, новый бассейн и теннисные корты.\n'
    'Рядом студенческий городок. Здесь студенческое общежитие, интернациональный клуб, '
    'большая столовая и маленькое кафе.'
)

MOSCOW_REFERENCE_TEXT = (
    'Москва – большой и красивый город. Здесь есть широкие улицы новые проспекты, '
    'современные высокие здания, красивые площади, старые тихие улицы. Вот Красная площадь.\n'
    'А вот Московский Кремль. Это центр города. Здесь Большой театр. Я люблю русский балет. '
    'А это Московский университет. Здесь русские и иностранные студенты.\n'
    'Москва – зелёный город, здесь большие парки и красивые сады. А это московское метро. '
    'Оно самое удобное, красивое и быстрое.'
)

LESSON4_UNIVERSITY_REFERENCE_PARTS = ('Это мой университет. Здесь мои друзья. Это Антон, Виктор и Андрей.\nЯ студент и мои друзья тоже студенты. Вот наша аудитория, здесь утром мы работаем.\nСправа наш преподаватель, он понятно объясняет урок, а мы внимательно слушаем, как говорит преподаватель.\nПотом преподаватель спрашивает: «Вы всё понимаете?»\nАнна спрашивает: «Что значит слово „глагол“?» Преподаватель отвечает: «Глаголы — это слова, они отвечают на вопрос: что делать? Например: что делать? — писать». «Спасибо, — отвечает Анна, — сейчас я всё понимаю».\nВот справа наш спортзал. Здесь после урока наши студенты и студентки играют в баскетбол. Мой друг Виктор — футболист, он и его друзья часто вечером играют в футбол тут.', 'Слева находится наша библиотека. Здесь все студенты занимаются после урока. Вот столы, лампы, книги, учебники, тетради, словари и журналы.\nЗдесь Виктор и Антон делают уроки, они читают тексты, пишут упражнения, учат слова. Они — друзья, и они помогают друг другу.\nА это наша столовая. Тут утром мы завтракаем, днём обедаем, а вечером ужинаем. Вот наш стол. Сейчас обед, здесь суп, борщ, салат, мясо, рыба, хлеб, сок.\nТам наше общежитие. Здесь все мои друзья отдыхают после урока. Это наша комната № 5.\nСправа наш шкаф, тут мой пиджак, брюки, куртка и пальто. Там наш стол, здесь наши книги и тетради. Слева окно, тут моя кровать, это моя подушка и моё одеяло. Мы любим наш университет.')
LESSON4_UNIVERSITY_REFERENCE_TEXT = "\n\n".join(LESSON4_UNIVERSITY_REFERENCE_PARTS)

NEIGHBORHOOD_REFERENCE_TEXT = 'Это наш район, здесь наш дом. Район красивый, зелёный, недалеко находится лес, мы часто гуляем вместе там. Наш район новый, но здесь уже есть метро, это очень удобно.\nА это наша улица. Дома здесь новые, высокие. Вот больница номер двадцать три. Здесь работает Нина Петровна. Слева двадцатая школа, где учится Таня. Она любит изучать иностранный язык, Таня уже хорошо говорит по-английски и переводит английские тексты.\nСправа находятся магазины и кинотеатр. Вот одиннадцатый дом, где мы живём, а там дом номер двенадцать, где живут мои друзья. Я иногда бываю там.'

DIALOGUE_REFERENCES = ('Вы говорите по-русски?\nДа, говорю. Где группа номер четыре?\nЯ не понимаю, когда вы говорите быстро.', 'Ребята! Когда вы обедаете?\nОбычно мы обедаем после урока.\nЧто вы делаете потом?\nГуляем. Почему ты спрашиваешь?\nПотому что сегодня днём футбол.', 'Что это? Аудитория?\nНет, это деканат.\nГде аудитория номер три?\nСправа.', 'Лилия, ты ещё учишь слова?\nНет, я уже делаю упражнение.\nА я перевожу текст. Не знаю, что значит это слово. Ты не знаешь?\nТоже не знаю.')

LESSON4_INTRODUCTION_DIALOGUE = 'Здравствуйте, Сергей Иванович!\nЗдравствуйте!\nСергей Иванович, познакомьтесь, пожалуйста. Это мой друг Джон. Джон, это мой русский преподаватель, Сергей Иванович.\nОчень приятно!\nОчень приятно!\nДжон, вы студент?\nНет, я уже работаю. Я инженер.\nДрузья, вы любите кофе?\nДа, конечно.\nВот, пожалуйста.\nБольшое спасибо.'

LESSON4_FREE_TIME_DIALOGUE = 'Что вы делаете в свободное время?\nЧитаем. Слушаем музыку.\nСмотрим фильм.\nА вы смотрите русские фильмы?\nИногда.\nЯ думаю, что вы часто смотрите спорт.\nКонечно. Особенно футбол.\nДжон, вы неплохо говорите по-русски. Вы давно изучаете русский язык?\nНет, нет. Что вы! Я плохо говорю, но я работаю. Читаю по-русски, слушаю, смотрю фильмы.\nИ всё понимаете?\nКонечно, нет.'

FACULTY_SOURCE = json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson7/faculty_text.json').read_text(encoding='utf-8'))
FACULTY_REFERENCE_TEXT = '\n\n'.join(FACULTY_SOURCE['paragraphs'])

LESSON7_NEW_SOURCES = {name: json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson7' / (name + '_source.json')).read_text(encoding='utf-8')) for name in ('vdnh', 'fairytale', 'gagarin')}

WINTER_HOLIDAYS_TASK_ID = 'lesson8_winter_holidays_reading'
WINTER_HOLIDAYS_WITH_NARRATION_TASK_ID = 'lesson8_winter_holidays_narrated_reading'
MOTION_VERBS_READING_TASK_ID = 'lesson8_motion_verbs_reading'
UNIVERSITY_EXCURSION_READING_TASK_ID = 'lesson8_university_excursion_reading'
STREET_MEETING_READING_TASK_ID = 'lesson8_street_meeting_reading'
DIRECT_READING_CODES = {
    'lesson10_museum_reading': 'AI_10_22',
    'lesson10_car_reading': 'AI_10_20',
    'lesson10_airplane_reading': 'AI_10_18',
    'lesson10_railway_reading': 'AI_10_16',
    'lesson10_on_the_bus_reading': 'AI_10_14',
    'lesson10_on_the_street_reading': 'AI_10_12',
    'lesson10_twelve_seconds_reading': 'AI_10_9',
    'lesson10_classmates_reading': 'AI_10_7',
    'lesson10_hobby_reading': 'AI_10_6',
    'lesson10_choose_profession_reading': 'AI_10_4',
    'lesson10_bon_appetit_reading': 'AI_10_1',
    'lesson9_seasons_reading': 'AI_9_1',
    'lesson9_homework_reading': 'AI_9_6',
    'lesson9_important_errand_reading': 'AI_9_10',
    WINTER_HOLIDAYS_TASK_ID: 'AI_8_2',
    WINTER_HOLIDAYS_WITH_NARRATION_TASK_ID: 'AI_8_12',
    MOTION_VERBS_READING_TASK_ID: 'AI_8_4',
    UNIVERSITY_EXCURSION_READING_TASK_ID: 'AI_8_8',
    STREET_MEETING_READING_TASK_ID: 'AI_8_10',
}
WINTER_HOLIDAYS_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson8/winter_holidays/source.json')
    .read_text(encoding='utf-8')
)
WINTER_HOLIDAYS_REFERENCE_TEXT = '\n\n'.join(WINTER_HOLIDAYS_SOURCE['paragraphs'])

BON_APPETIT_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/bon_appetit/source.json')
    .read_text(encoding='utf-8')
)

CHOOSE_PROFESSION_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/choose_profession/source.json')
    .read_text(encoding='utf-8')
)

CLASSMATES_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/classmates/source.json')
    .read_text(encoding='utf-8')
)

ON_THE_STREET_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/on_the_street/source.json')
    .read_text(encoding='utf-8')
)

ON_THE_BUS_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/on_the_bus/source.json')
    .read_text(encoding='utf-8')
)

RAILWAY_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/railway/source.json')
    .read_text(encoding='utf-8')
)

AIRPLANE_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/airplane/source.json')
    .read_text(encoding='utf-8')
)

CAR_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/car/source.json')
    .read_text(encoding='utf-8')
)

MUSEUM_SOURCE = json.loads(
    (Path(__file__).resolve().parent.parent / 'tasks/lesson10/museum/source.json')
    .read_text(encoding='utf-8')
)

READING_TASKS: dict[str, dict[str, Any]] = {
    'lesson10_museum_reading': {
        'title': MUSEUM_SOURCE['title'],
        'reference_text': '\n\n'.join(MUSEUM_SOURCE['paragraphs']),
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_car_reading': {
        'title': CAR_SOURCE['title'],
        'reference_text': '\n\n'.join(CAR_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_airplane_reading': {
        'title': AIRPLANE_SOURCE['title'],
        'reference_text': '\n\n'.join(AIRPLANE_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_railway_reading': {
        'title': RAILWAY_SOURCE['title'],
        'reference_text': '\n\n'.join(RAILWAY_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_on_the_bus_reading': {
        'title': ON_THE_BUS_SOURCE['title'],
        'reference_text': '\n\n'.join(ON_THE_BUS_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_on_the_street_reading': {
        'title': ON_THE_STREET_SOURCE['title'],
        'reference_text': '\n\n'.join(ON_THE_STREET_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_twelve_seconds_reading': {
        'title': '12 секунд', 'reference_text': TWELVE_SECONDS_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_classmates_reading': {
        'title': CLASSMATES_SOURCE['title'],
        'reference_text': '\n\n'.join(CLASSMATES_SOURCE['paragraphs']),
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_hobby_reading': {
        'title': 'Хобби', 'reference_text': HOBBY_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_choose_profession_reading': {
        'title': 'Кем быть?',
        'reference_text': '\n\n'.join(CHOOSE_PROFESSION_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson10_bon_appetit_reading': {
        'title': BON_APPETIT_SOURCE['title'],
        'reference_text': '\n\n'.join(BON_APPETIT_SOURCE['paragraphs']),
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson9_important_errand_reading': {
        'title': 'Важное дело', 'reference_text': IMPORTANT_ERRAND_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson9_homework_reading': {
        'title': 'Трудное домашнее задание', 'reference_text': HOMEWORK_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson9_seasons_reading': {
        'title': 'Времена года в России', 'reference_text': SEASONS_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    WINTER_HOLIDAYS_TASK_ID: {
        'title': 'Зимние каникулы',
        'reference_text': WINTER_HOLIDAYS_REFERENCE_TEXT,
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 40 * 1024 * 1024,
    },
    WINTER_HOLIDAYS_WITH_NARRATION_TASK_ID: {
        'title': 'Зимние каникулы',
        'reference_text': WINTER_HOLIDAYS_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    MOTION_VERBS_READING_TASK_ID: {
        'title': 'Марта и Филипп',
        'reference_text': MOTION_VERBS_REFERENCE_TEXT,
        'max_duration_sec': 60.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    UNIVERSITY_EXCURSION_READING_TASK_ID: {
        'title': 'Экскурсия в Московский университет',
        'reference_text': UNIVERSITY_EXCURSION_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    STREET_MEETING_READING_TASK_ID: {
        'title': 'Встреча на улице',
        'reference_text': STREET_MEETING_REFERENCE_TEXT,
        'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson5_classroom_reading': {'title': 'В классе', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/classroom_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson5_juan_carlos_reading': {'title': 'Хуан и Карлос', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/juan_carlos_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson5_family_reading': {'title': 'Наша семья', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/family_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson5_parrot_reading': {'title': 'Попугай', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/parrot_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson5_thomas_edward_reading': {'title': 'Томас и Эдвард — студенты', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/thomas_edward_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson5_moscow_excursion_reading': {'title': 'Экскурсия по Москве', 'reference_text': ' '.join(json.loads((Path(__file__).resolve().parent.parent / 'tasks/lesson5/moscow_excursion_reading/source.json').read_text(encoding='utf-8'))['paragraphs']), 'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson6_profession_reading': {
        'title': 'Моя профессия', 'reference_text': PROFESSION_REFERENCE_TEXT,
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson6_arbat_reading': {
        'title': 'Арбат', 'reference_text': ARBAT_REFERENCE_TEXT.replace('№ 53', 'номер пятьдесят три'),
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson6_biography_reading': {
        'title': 'Моя биография', 'reference_text': BIOGRAPHY_REFERENCE_TEXT,
        'max_duration_sec': 60.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson6_kremlin_reading': {
        'title': 'Московский Кремль', 'reference_text': KREMLIN_REFERENCE_TEXT,
        'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson6_shop_reading': {
        'title': 'В магазине', 'reference_text': SHOP_REFERENCE_TEXT,
        'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    **{f'lesson7_{name}_reading': {'title': title, 'reference_text': '\n'.join(LESSON7_NEW_SOURCES[name]['paragraphs']), 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024} for name, title in (('vdnh', 'ВДНХ'), ('fairytale', 'Богач и бедняк'), ('gagarin', 'Юрий Гагарин'))},
    'faculty_evening': {'title': 'Вечер на факультете', 'reference_text': FACULTY_REFERENCE_TEXT, 'max_duration_sec': 240.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 40 * 1024 * 1024},
    'excursion_moscow': {
        'title': 'Экскурсия по Москве', 'reference_text': EXCURSION_REFERENCE_TEXT,
        'max_duration_sec': 300.0, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 40 * 1024 * 1024,
    },
    'lesson4_free_time_dialogue': {'title': 'Свободное время', 'reference_text': LESSON4_FREE_TIME_DIALOGUE, 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson4_introduction_dialogue': {'title': 'Знакомство', 'reference_text': LESSON4_INTRODUCTION_DIALOGUE, 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson4_dialogue_1': {'title': 'Диалог 1', 'reference_text': DIALOGUE_REFERENCES[0], 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson4_dialogue_2': {'title': 'Диалог 2', 'reference_text': DIALOGUE_REFERENCES[1], 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson4_dialogue_3': {'title': 'Диалог 3', 'reference_text': DIALOGUE_REFERENCES[2], 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'lesson4_dialogue_4': {'title': 'Диалог 4', 'reference_text': DIALOGUE_REFERENCES[3], 'max_duration_sec': 120.0, 'coverage_ratio_min': 0.60, 'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024},
    'neighborhood_reading': {
        'title': 'Наш район и наша улица', 'reference_text': NEIGHBORHOOD_REFERENCE_TEXT,
        'max_duration_sec': None, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson4_university': {
        'title': 'Мой университет — часть 1', 'reference_text': LESSON4_UNIVERSITY_REFERENCE_PARTS[0],
        'max_duration_sec': None, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'lesson4_university_part2': {
        'title': 'Мой университет — часть 2', 'reference_text': LESSON4_UNIVERSITY_REFERENCE_PARTS[1],
        'max_duration_sec': None, 'coverage_ratio_min': 0.60,
        'sentence_endings': '.?!', 'max_audio_bytes': 20 * 1024 * 1024,
    },
    'moscow': {
        'title': 'Москва — столица', 'reference_text': MOSCOW_REFERENCE_TEXT,
        'max_duration_sec': 180.0, 'coverage_ratio_min': 0.60,
    },
    TASK_ID_PHOTO_ALBUM: {
        'title': 'Мой фотоальбом',
        'reference_text': PHOTO_ALBUM_REFERENCE_TEXT,
        'max_duration_sec': 60.0,
        'coverage_ratio_min': 0.60,
        'min_comma_pause_sec': MIN_COMMA_PAUSE_SEC,
        'max_comma_pause_sec': MAX_COMMA_PAUSE_SEC,
    },
    TASK_ID_UNIVERSITY: {
        'title': 'Наш университет',
        'reference_text': UNIVERSITY_REFERENCE_TEXT,
    },
}


def split_sentences(text: str) -> list[str]:
    """Split on sentence-ending periods; keep non-empty trimmed sentences."""
    parts = re.split(r'(?<=\.)\s+', (text or '').strip())
    return [p.strip() for p in parts if p.strip()]


def period_boundary_token_indices(reference_text: str) -> list[dict[str, Any]]:
    """
    For each sentence that ends with '.' and has a following sentence,
    return the reference token index of the last token of the current sentence.
    """
    sentences = split_sentences(reference_text)
    boundaries: list[dict[str, Any]] = []
    token_offset = 0
    for i, sentence in enumerate(sentences):
        tokens = tokenize_ru(sentence)
        if not tokens:
            continue
        last_idx = token_offset + len(tokens) - 1
        ends_with_period = sentence.rstrip().endswith('.')
        has_next = i + 1 < len(sentences) and bool(tokenize_ru(sentences[i + 1]))
        if ends_with_period and has_next:
            boundaries.append({
                'after_sentence_index': i,
                'after_token_index': last_idx,
                'sentence_preview': sentence[:80],
            })
        token_offset += len(tokens)
    return boundaries


def coverage_ratio(recognized: str, reference_text: str) -> float:
    ref_tokens = tokenize_ru(reference_text)
    if not ref_tokens:
        return 0.0
    rec_tokens = tokenize_ru(recognized)
    matched = sum(block.size for block in SequenceMatcher(
        None, ref_tokens, rec_tokens, autojunk=False,
    ).get_matching_blocks())
    return matched / len(ref_tokens)


def align_reference_to_words(
    reference_text: str,
    words: list[dict[str, Any]],
) -> list[Optional[dict[str, Any]]]:
    """
    Greedy sequential alignment: for each reference token, find the next ASR word
    whose normalized form equals (or contains) the token.
    """
    ref_tokens = tokenize_ru(reference_text)
    aligned: list[Optional[dict[str, Any]]] = []
    cursor = 0
    norm_asr = [(normalize_ru(w['word']), w) for w in words]

    for token in ref_tokens:
        matched: Optional[dict[str, Any]] = None
        while cursor < len(norm_asr):
            nw, wobj = norm_asr[cursor]
            cursor += 1
            if nw == token or token in nw or nw in token:
                matched = wobj
                break
        aligned.append(matched)
    return aligned


def sentence_boundary_token_indices(reference_text: str, endings: str) -> list[dict[str, Any]]:
    tokens = list(re.finditer(r'\w+|[.?!]', reference_text, re.UNICODE))
    boundaries = []
    word_count = 0
    sentence_index = 0
    total_words = len(tokenize_ru(reference_text))
    for token in tokens:
        value = token.group()
        if value in endings:
            if word_count and word_count < total_words:
                boundaries.append({'after_sentence_index': sentence_index,
                                   'after_token_index': word_count - 1,
                                   'sentence_preview': reference_text[max(0, token.start()-70):token.end()],
                                   'punctuation': value})
            sentence_index += 1
        elif re.match(r'\w', value):
            word_count += 1
    return boundaries


def align_reference_with_gaps(reference_text, words):
    # A missed word must not consume the remainder of the ASR transcript.
    ref = tokenize_ru(reference_text)
    actual = [normalize_ru(word['word']) for word in words]
    aligned = [None] * len(ref)
    for match in SequenceMatcher(None, ref, actual, autojunk=False).get_matching_blocks():
        for offset in range(match.size):
            aligned[match.a + offset] = words[match.b + offset]
    return aligned


def score_period_pauses(
    reference_text: str,
    words: list[dict[str, Any]],
    min_pause_sec: float = MIN_PAUSE_SEC,
    min_comma_pause_sec: Optional[float] = None,
    max_comma_pause_sec: Optional[float] = None,
    sentence_endings: str = '.',
) -> dict[str, Any]:
    boundaries = period_boundary_token_indices(reference_text) if sentence_endings == '.' else sentence_boundary_token_indices(reference_text, sentence_endings)
    for boundary in boundaries:
        boundary.setdefault('punctuation', '.')
    if min_comma_pause_sec is not None:
        sentence_index = 0
        token_count = 0
        for match in re.finditer(r'\w+|[.,]', reference_text, flags=re.UNICODE):
            item = match.group()
            if item == ',':
                boundaries.append({
                    'after_sentence_index': sentence_index,
                    'after_token_index': token_count - 1,
                    'sentence_preview': reference_text[max(0, match.start() - 35):match.end()],
                    'punctuation': ',',
                })
            elif item == '.':
                sentence_index += 1
            else:
                token_count += 1
        boundaries.sort(key=lambda b: b['after_token_index'])
    aligned = align_reference_with_gaps(reference_text, words)
    details: list[dict[str, Any]] = []
    all_ok = True

    if not boundaries:
        return {
            'ok': False,
            'details': [],
            'count': 0,
            'error': 'no_period_boundaries',
        }

    for b in boundaries:
        idx = b['after_token_index']
        prev = aligned[idx] if idx < len(aligned) else None
        nxt = None
        for j in range(idx + 1, len(aligned)):
            if aligned[j] is not None:
                nxt = aligned[j]
                break

        if prev is None or nxt is None:
            all_ok = False
            details.append({
                'punctuation': b['punctuation'],
                'after_sentence_index': b['after_sentence_index'],
                'sentence_preview': b['sentence_preview'],
                'gap_sec': None,
                'ok': False,
                'reason': 'alignment_failed',
            })
            continue

        gap = float(nxt['start']) - float(prev['end'])
        is_comma = b['punctuation'] == ','
        minimum = min_comma_pause_sec if is_comma else min_pause_sec
        maximum = max_comma_pause_sec if is_comma else None
        pause_ok = gap >= minimum and (maximum is None or gap <= maximum)
        if not pause_ok:
            all_ok = False
        details.append({
            'punctuation': b['punctuation'],
            'after_sentence_index': b['after_sentence_index'],
            'sentence_preview': b['sentence_preview'],
            'gap_sec': round(gap, 3),
            'ok': pause_ok,
            'min_pause_sec': minimum,
            'max_pause_sec': maximum,
        })

    return {'ok': all_ok, 'details': details, 'count': len(details)}


def score_reading_from_payload(
    payload: dict[str, Any],
    reference_text: str,
    max_duration_sec: Optional[float] = MAX_DURATION_SEC,
    min_pause_sec: float = MIN_PAUSE_SEC,
    coverage_ratio_min: float = COVERAGE_TOKEN_RATIO,
    min_comma_pause_sec: Optional[float] = None,
    max_comma_pause_sec: Optional[float] = None,
    sentence_endings: str = '.',
    pause_points: float = READING_PAUSE_POINTS,
    allow_missing_duration: bool = False,
) -> dict[str, Any]:
    recognized_raw = extract_recognized_text(payload)
    words = extract_word_timestamps(payload)
    # Score the actual ASR words. The optional LLM transcript is useful for display,
    # but can silently replace a mispronounced word with the reference word.
    score_text = ' '.join(word['word'] for word in words) if words else recognized_raw
    ratio = coverage_ratio(score_text, reference_text)
    coverage_ok = ratio >= coverage_ratio_min

    duration = payload.get('duration')
    duration_ok = False
    duration_reason: Optional[str] = None
    duration_value: Optional[float] = None
    if max_duration_sec is None:
        duration_ok = True
        try:
            candidate = float(duration)
            duration_value = candidate if math.isfinite(candidate) and candidate > 0 else None
        except (TypeError, ValueError):
            pass
    elif duration is None:
        duration_ok = allow_missing_duration
        duration_reason = 'duration_missing'
    else:
        try:
            duration_value = float(duration)
            duration_ok = math.isfinite(duration_value) and 0 < duration_value <= max_duration_sec
            if not duration_ok:
                duration_reason = 'duration_exceeded'
        except (TypeError, ValueError):
            duration_reason = 'duration_invalid'

    if not words:
        pauses: dict[str, Any] = {
            'ok': False,
            'details': [],
            'count': 0,
            'error': 'word_timestamps_missing',
        }
        pauses_ok = False
    else:
        pauses = score_period_pauses(
            reference_text, words, min_pause_sec=min_pause_sec,
            min_comma_pause_sec=min_comma_pause_sec,
            max_comma_pause_sec=max_comma_pause_sec, sentence_endings=sentence_endings,
        )
        pauses_ok = bool(pauses.get('ok'))

    pause_details = pauses.get('details') or []
    pause_ratio = (sum(1 for item in pause_details if item['ok']) / len(pause_details)
                   if pause_details else 0.0)
    word_points = round((100 - pause_points) * ratio, 1)
    earned_pause_points = round(pause_points * pause_ratio, 1)
    score = round(word_points + earned_pause_points, 1)
    ok = score >= READING_PASS_SCORE and duration_ok
    return {
        'ok': ok,
        'score': score,
        'max_score': 100,
        'pass_score': READING_PASS_SCORE,
        'score_breakdown': {'words': word_points, 'pauses': earned_pause_points},
        'recognized': recognized_raw,
        'recognized_for_score': score_text,
        'recognized_scored': score_text,
        'duration': duration_value,
        'coverage': {
            'ok': coverage_ok,
            'ratio': round(ratio, 4),
            'min_ratio': coverage_ratio_min,
        },
        'duration_check': {
            'ok': duration_ok,
            'max_sec': max_duration_sec,
            'required': max_duration_sec is not None,
            'reason': duration_reason,
        },
        'pauses': pauses,
    }


READING_CORRECT_SCHEMA: dict[str, Any] = {
    'type': 'object',
    'properties': {
        'corrected_text': {
            'type': 'string',
            'description': 'Исправленная расшифровка чтения по эталону',
        },
    },
    'required': ['corrected_text'],
}


def build_reading_correct_prompt(reference_text: str) -> str:
    ref = (reference_text or '').strip()
    if len(ref) > 8000:
        ref = ref[:8000]
    return (
        'Ученик читал вслух русский учебный текст. '
        'Исправь ошибки распознавания речи по эталону: замени слова ASR на слова эталона, '
        'если они похожи по звучанию (например «этап»→«этаж», «конкретикет»→«университет», '
        '«ход»→«вход»). Не добавляй предложения, которых нет в эталоне. '
        'В corrected_text верни только исправленный текст чтения.\n\n'
        f'Эталон:\n{ref}'
    )


def extract_corrected_text(payload: dict[str, Any]) -> Optional[str]:
    llm = payload.get('_llm_output')
    if isinstance(llm, dict):
        text = llm.get('corrected_text')
        if isinstance(text, str) and text.strip():
            return text.strip()
    if isinstance(llm, str) and llm.strip():
        return llm.strip()
    return None


def check_reading_audio(
    file_bytes: bytes,
    filename: str,
    task_id: str = TASK_ID_UNIVERSITY,
    content_type: str = 'application/octet-stream',
    language: str = 'ru',
) -> dict[str, Any]:
    task = READING_TASKS.get(task_id)
    if not task:
        raise ValueError(f'Unknown reading task_id: {task_id}')

    reference_text = task['reference_text']
    measured_duration = measure_audio_duration(file_bytes, filename)
    try:
        payload = transcribe_audio(
            file_bytes,
            filename,
            content_type=content_type,
            language=language,
            word_timestamps=True,
            prompt=build_reading_correct_prompt(reference_text),
            json_schema=READING_CORRECT_SCHEMA,
        )
    except RuntimeError as e:
        # LLM-анализ Nexara опционален: без него всё равно считаем по сырому ASR
        logger.warning('Reading ASR with LLM correct failed (%s); fallback plain ASR', e)
        payload = transcribe_audio(
            file_bytes,
            filename,
            content_type=content_type,
            language=language,
            word_timestamps=True,
        )

    if not extract_word_timestamps(payload):
        # Nexara's LLM-corrected response can omit `words` even when requested.
        # Obtain timing separately and preserve the corrected transcript for coverage.
        corrected_output = payload.get('_llm_output')
        timing_payload = transcribe_audio(
            file_bytes,
            filename,
            content_type=content_type,
            language=language,
            word_timestamps=True,
        )
        payload = timing_payload
        if corrected_output is not None:
            payload['_llm_output'] = corrected_output

    if (
        (task_id.startswith('lesson7_') or task_id in DIRECT_READING_CODES)
        and not extract_recognized_text(payload) and not extract_word_timestamps(payload)
    ):
        raise ValueError('Речь не распознана. Запишите чтение ещё раз.')
    spoken_forms = {}
    if task_id in (WINTER_HOLIDAYS_TASK_ID, WINTER_HOLIDAYS_WITH_NARRATION_TASK_ID):
        spoken_forms = {'3': 'три'}
    elif task_id == UNIVERSITY_EXCURSION_READING_TASK_ID:
        spoken_forms = UNIVERSITY_EXCURSION_SPOKEN_FORMS
    elif task_id == 'lesson7_gagarin_reading':
        spoken_forms = {
            '12': 'двенадцатого', '1961': 'тысяча девятьсот шестьдесят первого',
            '9': 'девять', '09': 'девять', '7': 'семь', '07': 'семь',
            '108': 'сто восемь', '27': 'двадцать седьмого',
            '1968': 'тысяча девятьсот шестьдесят восьмого',
        }
    if spoken_forms:
        score_payload = dict(payload)
        score_payload['text'] = re.sub(
            r'\b\w+\b', lambda match: spoken_forms.get(match[0].casefold(), match[0]),
            extract_recognized_text(payload),
        )
        expanded = []
        for item in extract_word_timestamps(payload):
            parts = spoken_forms.get(normalize_ru(item['word']), item['word']).split()
            start, end = float(item['start']), float(item['end'])
            for index, word in enumerate(parts):
                expanded.append({'word': word, 'start': start + (end - start) * index / len(parts),
                                 'end': start + (end - start) * (index + 1) / len(parts)})
        if expanded:
            score_payload['words'] = expanded
        payload = score_payload
    corrected = extract_corrected_text(payload)
    payload['duration'] = measured_duration
    result = score_reading_from_payload(
        payload, task['reference_text'],
        max_duration_sec=task.get('max_duration_sec', MAX_DURATION_SEC),
        coverage_ratio_min=task.get('coverage_ratio_min', COVERAGE_TOKEN_RATIO),
        min_comma_pause_sec=task.get('min_comma_pause_sec'),
        max_comma_pause_sec=task.get('max_comma_pause_sec'),
        sentence_endings=task.get('sentence_endings', '.'),
        pause_points=task.get('pause_points', READING_PAUSE_POINTS),
        allow_missing_duration=False,
    )
    if corrected:
        result['recognized_corrected'] = corrected
    result['task_id'] = task_id
    result['title'] = task['title']
    if task_id in (
        'lesson4_university', 'lesson4_university_part2', 'neighborhood_reading',
        'lesson4_introduction_dialogue', 'lesson4_free_time_dialogue',
    ) or task_id.startswith('lesson4_dialogue_') or task_id in DIRECT_READING_CODES:
        result['assessment_limits'] = {name: 'not_assessed' for name in ('stress', 'intonation', 'word_endings')}
    language_out = payload.get('language')
    if language_out:
        result['language'] = language_out
    return result
