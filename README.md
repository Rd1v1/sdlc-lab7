# ЛР 7. Разбор предупреждения Svace в MariaDB

**[Открыть итоговый отчёт для сдачи](output/pdf/БСБО-01-23_Ермилов_sql_alter.cc.pdf)**

Ермилов Филипп, БСБО-01-23. Вариант `BAD_COPY_PASTE`, [страница 3 исходного отчёта](lab7/BAD_COPY_PASTE.pdf#page=3), `/server/sql/sql_alter.cc:442`.

**Ложное срабатывание.** Если новое имя таблицы не задано, конструктор сохраняет прежнее имя. Подстановка псевдонима могла бы ошибочно обозначить переименование. [Разбор кода и матрица требований](REPORT.md) · [Вопросы для защиты](ANSWERS.md) · [Методичка](https://sdlc.yonote.ru/share/SDLC_Lab_7)

## Как собрать и проверить отчёт

Готовый PDF можно открыть без установки программ. Для повторной сборки нужен Python 3.13 или 3.14. Проверено на Windows x64 с Python 3.14.5. Первый запуск установщика требует доступ к PyPI или уже заполненный кеш pip. Выполняйте команды из корня репозитория.

**Windows PowerShell**

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
.\.venv\Scripts\python.exe lab7/create_report.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

[Скрипт установки](scripts/setup.ps1) создаёт локальное окружение `.venv`, ставит [закреплённые версии пакетов](requirements.txt), запускает `pip check` и проверяет импорты. Активация окружения не требуется.

**Linux и macOS** могут использовать [скрипт для sh](scripts/setup.sh). Проверку на этом ПК проводили в Windows.

```sh
sh scripts/setup.sh
.venv/bin/python lab7/create_report.py
.venv/bin/python -m unittest discover -s tests -v
```

[Генератор](lab7/create_report.py) проверяет SHA-256 исходного PDF и извлекает карточку с третьей страницы. Шрифты [DejaVu Sans 2.37](https://github.com/dejavu-fonts/dejavu-fonts/releases/tag/version_2_37) включены в проект с [лицензией](lab7/fonts/LICENSE). Для сборки после установки пакетов достаточно файлов репозитория.

[Семь проверок](tests/test_report.py) охватывают исходное предупреждение, имя и формат отчёта, точность изображения, расположение подписи, вердикт, ссылки, рендер и повторную сборку. Ожидаемый результат `Ran 7 tests` и `OK`. [Журнал проверки](evidence/verification.txt).

## Регистрация варианта

В методичке предусмотрена запись в учебном чате. Пользователь подтвердил, что этот вариант зарегистрирован. Сообщение в чате при текущей проверке не просматривалось.

```text
Ермилов, BAD_COPY_PASTE.pdf, location: /server/sql/sql_alter.cc:442
```
