"""Каталог ИИ-заданий для локальных тестовых данных и страницы запуска."""
from dataclasses import dataclass


TEST_COURSE_NAME = 'Русский язык — тестовый курс ИИ'
TEST_GROUP_CODE = 'AI_TEST_GROUP'
TEST_STUDENT_CODE = 'AI_TEST_STUDENT'
# Удалённый дубль не получает нового значения и не используется повторно.
RETIRED_AI_CODES = frozenset({'AI_3_3'})


@dataclass(frozen=True)
class TaskDefinition:
    number: int
    lesson: int
    position: int
    legacy_code: str
    name: str
    source_number: str = ''
    html_path: str = ''

    @property
    def code(self):
        return f'AI_{self.lesson}_{self.position}'


TASK_CATALOG = (
    TaskDefinition(1, 1, 1, 'family_story', 'Рассказ «Семья»', html_path='lesson1/family_story/family_story.html'),
    TaskDefinition(2, 1, 2, 'room_story', 'Рассказ «Комната»', html_path='lesson1/room_story/room_story.html'),
    TaskDefinition(3, 1, 3, 'city_speaking', 'Говорение «Город»', html_path='lesson1/city_speaking/city_speaking.html'),
    TaskDefinition(4, 1, 4, 'class_speaking', 'Говорение «Аудитория»', html_path='lesson1/class_speaking/class_speaking.html'),
    TaskDefinition(5, 1, 5, 'flat_speaking', 'Говорение «Квартира»', html_path='lesson1/flat_speaking/flat_speaking.html'),
    TaskDefinition(6, 2, 1, 'photo_album_reading', 'Чтение «Мой фотоальбом»', '2.2', 'lesson2/photo_album_reading/photo_album_reading.html'),
    TaskDefinition(7, 2, 2, 'family_retelling', 'Рассказ о своей семье по фотографии', '2.4', 'lesson2/family_retelling/family_retelling.html'),
    TaskDefinition(8, 3, 1, 'university_reading', 'Чтение «Наш университет»', '2.1', 'lesson3/university_reading/university_reading.html'),
    TaskDefinition(9, 3, 2, 'university_retelling', 'Пересказ «Наш университет» по опорам', '2.2.1', 'lesson3/university_retelling/university_retelling.html'),
    TaskDefinition(10, 3, 4, 'my_university_story', 'Рассказ «Мой университет»', '2.4.1', 'lesson3/my_university_story/my_university_story.html'),
    TaskDefinition(11, 3, 5, 'moscow_reading', 'Чтение «Москва — столица»', '2.16', 'lesson3/moscow_reading/moscow_reading.html'),
    TaskDefinition(12, 3, 6, 'moscow_retelling', 'Пересказ «Москва — столица»', '2.18.1', 'lesson3/moscow_retelling/moscow_retelling.html'),
    TaskDefinition(13, 3, 7, 'lesson3_dictation_1', 'Диктант № 1', '3.2.1', 'lesson3/dictation_1/dictation_1.html'),
    TaskDefinition(14, 3, 8, 'lesson3_dictation_2', 'Диктант № 2', '3.2.1', 'lesson3/dictation_2/dictation_2.html'),
    TaskDefinition(15, 3, 9, 'lesson3_dictation_words', 'Диктант № 3 со списком слов', html_path='lesson3/dictation_3/dictation_3.html'),
    TaskDefinition(16, 3, 10, 'novgorod_dictation', 'Диктант с текстом о Новгороде', '3.4', 'lesson3/novgorod_dictation/novgorod_dictation.html'),
    TaskDefinition(17, 3, 11, 'novgorod_retelling', 'Пересказ «Новгород»', '3.4.1', 'lesson3/novgorod_retelling/novgorod_retelling.html'),
    TaskDefinition(18, 4, 1, 'lesson4_university_reading', 'Чтение «Мой университет» — часть 1', '3.1', 'lesson4/university_reading/university_reading.html'),
    TaskDefinition(19, 4, 2, 'lesson4_university_writing', 'Письменный пересказ «Мой университет» — друзья и спортзал', '3.4.1', 'lesson4/university_writing/university_writing.html'),
    TaskDefinition(20, 4, 3, 'lesson4_university_questions', 'Ответы по тексту «Мой университет»', 'Задание № 22', 'lesson4/university_questions/university_questions.html'),
    TaskDefinition(21, 4, 4, 'lesson4_university_retelling', 'Письменный пересказ «Мой университет» — библиотека и общежитие', '3.8.1', 'lesson4/university_retelling/university_retelling.html'),
    TaskDefinition(22, 4, 5, 'neighborhood_reading', 'Чтение «Наш район и наша улица»', '3.15.1', 'lesson4/neighborhood_reading/neighborhood_reading.html'),
    TaskDefinition(23, 4, 6, 'lesson4_family_story', 'Сочинение «Моя семья»', '3.19.1', 'lesson4/family_story/family_story.html'),
    TaskDefinition(24, 4, 7, 'lesson4_dialogue_1', 'Чтение диалога', '4.1', 'lesson4/dialogue_reading/dialogue_reading.html'),
    TaskDefinition(25, 4, 8, 'lesson4_text_answer', 'Рассказ о себе по плану', '4.2.1', 'lesson4/about_me_story/about_me_story.html'),
    TaskDefinition(26, 4, 9, 'lesson4_dialogue_3', 'Чтение диалога «Знакомство»', '4.3', 'lesson4/introduction_dialogue/introduction_dialogue.html'),
    TaskDefinition(27, 4, 10, 'lesson4_dialogue_4', 'Чтение диалога «Свободное время»', '4.4', 'lesson4/free_time_dialogue/free_time_dialogue.html'),
    TaskDefinition(28, 4, 11, 'lesson4_written_answer', 'Рассказ об университете по плану', '4.5.1', 'lesson4/university_plan_story/university_plan_story.html'),
    TaskDefinition(29, 4, 12, 'library_retelling', 'Изложение «Наша библиотека»', '5.5', 'lesson4/library_retelling/library_retelling.html'),
    TaskDefinition(30, 4, 13, 'ivan_retelling', 'Изложение «Мой друг Иван»', '5.7.1', 'lesson4/ivan_retelling/ivan_retelling.html'),
    TaskDefinition(31, 4, 14, 'lesson4_final_check', 'Итоговый контроль ИИ'),
    TaskDefinition(32, 4, 15, 'lesson4_university_reading_part2', 'Чтение «Мой университет» — часть 2', '3.2', 'lesson4/university_reading_part2/university_reading_part2.html'),
    TaskDefinition(33, 4, 16, 'lesson4_library_questions', 'Вопросы: библиотека, столовая и общежитие', html_path='lesson4/library_questions/library_questions.html'),
    TaskDefinition(34, 4, 17, 'lesson4_conjugation', 'Глаголы второго спряжения', html_path='lesson4/neighborhood_verbs/neighborhood_verbs.html'),
    TaskDefinition(35, 7, 1, 'vdnh_retelling', 'Пересказ истории о ВДНХ по таблице глаголов', '14.3', 'lesson7/vdnh_retelling/vdnh_retelling.html'),
    TaskDefinition(36, 7, 2, 'excursion_highlight', 'Родительный множественного и выражения времени', 'Задание № 26', 'lesson7/excursion_highlight/excursion_highlight.html'),
    TaskDefinition(37, 7, 3, 'excursion_moscow', 'Чтение «Экскурсия по Москве»', '29.1', 'lesson7/excursion_reading/excursion_reading.html'),
    TaskDefinition(38, 7, 4, 'excursion_questions', 'Письменные ответы по тексту «Экскурсия по Москве»', '29.1', 'lesson7/excursion_questions/excursion_questions.html'),
    TaskDefinition(39, 7, 5, 'faculty_evening', 'Чтение «Вечер на факультете»', '29.12', 'lesson7/faculty_reading/faculty_reading.html'),
    TaskDefinition(40, 7, 6, 'faculty_questions', 'Вопросы по тексту «Вечер на факультете»', '30.1', 'lesson7/faculty_questions/faculty_questions.html'),
    TaskDefinition(41, 7, 7, 'lesson7_vdnh_reading', 'Чтение «ВДНХ»', '14.1', 'lesson7/vdnh_reading/vdnh_reading.html'),
    TaskDefinition(42, 7, 8, 'lesson7_fairytale_reading', 'Чтение «Богач и бедняк»', '15.3', 'lesson7/fairytale_reading/fairytale_reading.html'),
    TaskDefinition(43, 7, 9, 'lesson7_gagarin_reading', 'Чтение «Юрий Гагарин»', '27.3', 'lesson7/gagarin_reading/gagarin_reading.html'),
    TaskDefinition(44, 7, 10, 'lesson7_fairytale_verbs', 'Видовые пары глаголов сказки', '15.1–15.2', 'lesson7/fairytale_verbs/fairytale_verbs.html'),
    TaskDefinition(45, 7, 11, 'lesson7_fairytale_retelling', 'Устный пересказ «Богач и бедняк»', '15.3', 'lesson7/fairytale_retelling/fairytale_retelling.html'),
    TaskDefinition(46, 7, 12, 'lesson7_faculty_writing', 'Изложение «Вечер на факультете»', '35.1', 'lesson7/faculty_writing/faculty_writing.html'),
    TaskDefinition(47, 5, 1, 'lesson5_classroom_reading', 'Чтение «В классе»', '5.1', 'lesson5/classroom_reading/classroom_reading.html'),
    TaskDefinition(48, 5, 2, 'lesson5_juan_carlos_reading', 'Чтение «Хуан и Карлос»', '12.1', 'lesson5/juan_carlos_reading/juan_carlos_reading.html'),
    TaskDefinition(49, 5, 3, 'lesson5_family_reading', 'Чтение «Наша семья»', '14.1', 'lesson5/family_reading/family_reading.html'),
    TaskDefinition(50, 5, 4, 'lesson5_parrot_reading', 'Чтение «Попугай»', '23.1', 'lesson5/parrot_reading/parrot_reading.html'),
    TaskDefinition(51, 5, 5, 'lesson5_thomas_edward_reading', 'Чтение «Томас и Эдвард — студенты»', '24.4', 'lesson5/thomas_edward_reading/thomas_edward_reading.html'),
    TaskDefinition(52, 5, 6, 'lesson5_classroom_questions', 'Вопросы и ответы по картинкам «В классе»', '6.1.1', 'lesson5/classroom_questions/classroom_questions.html'),
    TaskDefinition(53, 5, 7, 'lesson5_juan_carlos_questions', 'Ответы на вопросы по тексту «Хуан и Карлос»', '13.1.1', 'lesson5/juan_carlos_questions/juan_carlos_questions.html'),
    TaskDefinition(54, 5, 8, 'lesson5_family_questions', 'Ответы на вопросы по тексту «Наша семья»', '15.1.1', 'lesson5/family_questions/family_questions.html'),
    TaskDefinition(55, 5, 9, 'lesson5_parrot_retelling', 'Изложение «Попугай»', '24.3', 'lesson5/parrot_retelling/parrot_retelling.html'),
    TaskDefinition(56, 5, 14, 'lesson5_room_description', 'Описание «Моя комната»', '32.1', 'lesson5/room_description/room_description.html'),
    TaskDefinition(57, 5, 15, 'lesson5_lecture_room_description', 'Описание «Моя аудитория»', '32.2', 'lesson5/lecture_room_description/lecture_room_description.html'),
    TaskDefinition(58, 5, 16, 'lesson5_street_description', 'Описание «Моя улица»', '32.3', 'lesson5/street_description/street_description.html'),
    TaskDefinition(59, 5, 13, 'lesson5_friend_letter_retelling', 'Изложение «Письмо от моего друга»', '31.19', 'lesson5/friend_letter_retelling/friend_letter_retelling.html'),
    TaskDefinition(60, 5, 10, 'lesson5_student_story', 'Сочинение «Я студент»', '25.11', 'lesson5/student_story/student_story.html'),
    TaskDefinition(61, 5, 11, 'lesson5_moscow_excursion_reading', 'Чтение «Экскурсия по Москве»', '25.1–25.2', 'lesson5/moscow_excursion_reading/moscow_excursion_reading.html'),
    TaskDefinition(62, 5, 12, 'lesson5_favorite_city_story', 'Рассказ «Мой любимый город»', '27.3', 'lesson5/favorite_city_story/favorite_city_story.html'),
    TaskDefinition(63, 6, 1, 'lesson6_profession_reading', 'Чтение «Моя профессия»', '6.1–6.2', 'lesson6/profession/reading.html'),
    TaskDefinition(64, 6, 2, 'lesson6_profession_accusative', 'Винительный падеж в тексте «Моя профессия»', '6.1–6.2', 'lesson6/profession/accusative.html'),
    TaskDefinition(65, 6, 3, 'lesson6_profession_questions', 'Ответы на вопросы по тексту «Моя профессия»', '6.3', 'lesson6/profession/questions.html'),
    TaskDefinition(66, 6, 4, 'lesson6_arbat_reading', 'Чтение «Арбат»', '16.1–16.2', 'lesson6/arbat/reading.html'),
    TaskDefinition(67, 6, 15, 'lesson6_arbat_genitive', 'Родительный падеж в тексте «Арбат»', '16.1–16.2', 'lesson6/arbat/genitive.html'),
    TaskDefinition(68, 6, 5, 'lesson6_arbat_questions', 'Вопросы по тексту «Арбат»', '16.3', 'lesson6/arbat/questions.html'),
    TaskDefinition(69, 6, 6, 'lesson6_university_story', 'Рассказ о своём университете', '23.6', 'lesson6/university_story/university_story.html'),
    TaskDefinition(70, 6, 7, 'lesson6_biography_reading', 'Чтение «Моя биография»', '25.1', 'lesson6/biography/reading.html'),
    TaskDefinition(71, 6, 8, 'lesson6_biography_genitive', 'Родительный падеж в тексте «Моя биография»', '25.1', 'lesson6/biography/genitive.html'),
    TaskDefinition(72, 6, 9, 'lesson6_kremlin_reading', 'Чтение «Московский Кремль»', '32.1–32.1а', 'lesson6/kremlin/reading.html'),
    TaskDefinition(73, 6, 10, 'lesson6_kremlin_genitive', 'Родительный падеж в тексте «Московский Кремль»', '32.1', 'lesson6/kremlin/genitive.html'),
    TaskDefinition(74, 6, 11, 'lesson6_hometown_story', 'Рассказ «Мой родной город»', '32.3', 'lesson6/hometown_story/hometown_story.html'),
    TaskDefinition(75, 6, 12, 'lesson6_shop_reading', 'Чтение «В магазине»', '33.1', 'lesson6/shop/reading.html'),
    TaskDefinition(76, 6, 16, 'lesson6_shop_accusative', 'Винительный падеж в тексте «В магазине»', '33.1–33.2', 'lesson6/shop/accusative.html'),
    TaskDefinition(77, 6, 13, 'lesson6_shop_dialogue', 'Диалог «В магазине»', '33.4', 'lesson6/shop/dialogue.html'),
    TaskDefinition(78, 6, 14, 'lesson6_socrates_retelling', 'Изложение «История о Сократе»', '38.12', 'lesson6/socrates_retelling/socrates_retelling.html'),
    TaskDefinition(79, 8, 1, 'winter_holidays_verbs', 'Глаголы движения в тексте «Зимние каникулы»', '17.1–17.5', 'lesson8/winter_holidays/winter_holidays.html'),
    TaskDefinition(80, 8, 2, 'winter_holidays_reading', 'Чтение «Зимние каникулы» без диктора', '17.1–17.5', 'lesson8/winter_holidays/reading.html'),
    TaskDefinition(81, 8, 3, 'motion_verbs', 'Выделение глаголов движения', '26.1', 'lesson8/motion_verbs/motion_verbs.html'),
    TaskDefinition(82, 8, 4, 'motion_verbs_reading', 'Чтение текста о Марте и Филиппе', '26.1', 'lesson8/motion_verbs/reading.html'),
    TaskDefinition(83, 8, 5, 'motion_verbs_retelling', 'Изложение «Марта и Филипп»', '26.3', 'lesson8/motion_verbs/retelling.html'),
    TaskDefinition(84, 8, 6, 'street_description_adverbs', 'Описание картинки «На улице»', '28.1', 'lesson8/street_description/street_description.html'),
    TaskDefinition(85, 8, 7, 'university_excursion_verbs', 'Глаголы движения в тексте об экскурсии в Московский университет', '34.1', 'lesson8/university_excursion/motion_verbs.html'),
    TaskDefinition(86, 8, 8, 'university_excursion_reading', 'Чтение «Экскурсия в Московский университет»', '34.1', 'lesson8/university_excursion/reading.html'),
    TaskDefinition(87, 8, 9, 'street_meeting_questions', 'Вопросы к диалогу «Встреча на улице»', '36.1', 'lesson8/street_meeting/questions.html'),
    TaskDefinition(88, 8, 10, 'street_meeting_reading', 'Чтение диалога «Встреча на улице»', '36.1', 'lesson8/street_meeting/reading.html'),
    TaskDefinition(89, 8, 11, 'free_time_story', 'Сочинение «Моё свободное время»', '36.2', 'lesson8/free_time_story/free_time_story.html'),
    TaskDefinition(90, 8, 12, 'winter_holidays_narrated_reading', 'Чтение «Зимние каникулы» с диктором', '37–38', 'lesson8/winter_holidays/narrated_reading.html'),
    TaskDefinition(91, 8, 13, 'winter_holidays_questions', 'Десять вопросов по аудиотексту «Зимние каникулы»', '39-1', 'lesson8/winter_holidays/questions.html'),
    TaskDefinition(92, 8, 14, 'red_square_dictation', 'Диктант «Экскурсия на Красную площадь»', '44.1', 'lesson8/red_square_dictation/dictation.html'),
)
