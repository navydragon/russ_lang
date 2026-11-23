"""Проверка глаголов движения в тексте «Зимние каникулы»."""

TASK_CODE = 'AI_8_1'
PASS_SCORE = 60
MAX_ANSWER_LENGTH = 40

ANSWER_KEY = (
    ('ездили', '«Вы», прошедшее время, множественное число.'),
    ('ездили', '«Мы», прошедшее время, множественное число.'),
    ('ездил', 'Говорит Фей. Прошедшее время, мужской род.'),
    ('ездил', 'Говорит Ахмед. Прошедшее время, мужской род.'),
    ('ездил', 'Ахмед продолжает свой ответ. Прошедшее время, мужской род.'),
    ('ездила', 'Говорит Тосика. Прошедшее время, женский род.'),
    ('поехать', 'После «хочу» нужен инфинитив.'),
    ('ездила', 'Говорит Кристина. Прошедшее время, женский род.'),
    ('каталась', 'Второе действие Кристины. Прошедшее время, женский род.'),
    ('ездили', '«Я и моя подруга Ольга», прошедшее время, множественное число.'),
    ('кататься', 'Инфинитив обозначает цель поездки.'),
    ('кататься', 'После «умеет» нужен инфинитив.'),
    ('ездил', 'Говорит Ки Чжун. Прошедшее время, мужской род.'),
    ('ездили', '«Мы», прошедшее время, множественное число.'),
    ('ездила', 'Говорит Марсела. Прошедшее время, женский род. Частица «не» уже дана.'),
    ('ходила', 'Говорит Марсела. Прошедшее время, женский род.'),
)


def grade_answers(answers):
    total = len(ANSWER_KEY)
    if not isinstance(answers, list) or len(answers) != total:
        raise ValueError(f'Передайте {total} полей ответа.')
    if any(not isinstance(answer, str) or len(answer) > MAX_ANSWER_LENGTH for answer in answers):
        raise ValueError(f'В каждом поле допустимо до {MAX_ANSWER_LENGTH} символов.')

    fields = []
    for number, (answer, (expected, explanation)) in enumerate(zip(answers, ANSWER_KEY), start=1):
        normalized = answer.strip().casefold()
        if normalized == expected:
            status = 'correct'
        elif normalized:
            status = 'incorrect'
        else:
            status = 'missing'
        fields.append({
            'number': number,
            'status': status,
            'expected': expected,
            'explanation': explanation,
        })

    correct = sum(field['status'] == 'correct' for field in fields)
    score = round(100 * correct / total)
    return {
        'correct': correct,
        'total': total,
        'score': score,
        'ok': score >= PASS_SCORE,
        'fields': fields,
    }
