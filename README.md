# Английский с нуля: бесплатный курс для поездок, учёбы и работы

**Сайт курса: https://annsggh.github.io/english/**

**English version (explanations in simple English, for learners from any country): https://annsggh.github.io/english/en/**

**Español: https://annsggh.github.io/english/es/ · Français: https://annsggh.github.io/english/fr/ · Deutsch: https://annsggh.github.io/english/de/ · Italiano: https://annsggh.github.io/english/it/ · 中文: https://annsggh.github.io/english/zh/**

Бесплатный онлайн-курс английского для тех, кто говорит по-русски и начинает с нуля. Цель курса: уровень B2, чтобы спокойно путешествовать, учиться в университете и работать на английском. Новый урок добавляется каждый день.

## Что внутри каждого урока

- **Звуки и главные слова** с объяснением по-русски.
- **Фразы с озвучкой**: нажимаешь кнопку и слышишь произношение (американский вариант). У каждой фразы есть транскрипция русскими буквами и перевод.
- **Грамматика** простыми словами и в одной таблице.
- **Диалог** из жизни: аэропорт, отель, кафе, лекция, письмо преподавателю, встреча.
- **Тест** с мгновенной проверкой и **задание** до следующего урока.

Один урок занимает около 25 минут. Регистрация не нужна, всё работает в браузере на телефоне и компьютере.

## Темы

Модуль 1 (база): приветствия, цифры и время, рассказ о себе, аэропорт, в аудитории, жильё и отель, small talk, деловые письма, кафе и магазин, помощь и здоровье.

Дальше по плану: привычки и Present Simple, звонки и видеосвязь, планы и встречи, транспорт, понимание лекций, рассказ о поездке, сравнения, работа в группе, Present Perfect и другие темы до B2. Полный план: [source/PLAN.md](source/PLAN.md).

## English version

The same free course with explanations in simple English and IPA pronunciation, for learners from any country: https://annsggh.github.io/english/en/. Every page has a switch between the Russian and English versions.

## Как устроен репозиторий

Страницы сайта генерируются скриптом `python3 source/gen.py` из данных уроков в `source/`. Подробности для разработки: [CLAUDE.md](CLAUDE.md).

## Лицензия

Материалы курса распространяются по лицензии [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE): их можно свободно использовать, копировать, переводить и адаптировать, в том числе в своих уроках, если указать источник со ссылкой на https://annsggh.github.io/english/.

### Озвучка уроков / Lesson audio

Готовые MP3 находятся в `audio/` и воспроизводятся без браузерного синтеза и платного API.
Чтобы добавить урок или изменить английские реплики, обновите озвучку и страницы:

```sh
python -m pip install piper-tts
python source/render_audio.py /path/to/en_US-ljspeech-medium.onnx
python source/gen.py
```

Нужен FFmpeg. Модель и её одноимённый JSON-конфиг:
[Piper en_US-ljspeech-medium](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/ljspeech/medium).
Голос обучен на [общественно-доступном датасете LJ Speech](https://keithito.com/LJ-Speech-Dataset/).
Аудиомодель не входит в сайт. Новые языковые версии используют те же английские записи.
