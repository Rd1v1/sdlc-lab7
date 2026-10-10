# LAB 7 — запуск

Команды выполняются в PowerShell из корня репозитория. Требуется Python 3.13+.
Для контейнеров нужен запущенный Docker Desktop с Linux engine.
Для повторного создания PDF нужна Windows со шрифтами Arial.

```powershell
powershell -ExecutionPolicy Bypass -File scripts/setup.ps1
.venv/Scripts/python.exe lab7/create_report.py
docker build -t sdlc-lab7-model:local -f Dockerfile .
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges sdlc-lab7-model:local
```

Готовый PDF: [БСБО-01-23_Ермилов_BAD_COPY_PASTE.pdf](output/pdf/БСБО-01-23_Ермилов_BAD_COPY_PASTE.pdf). Проверка модели выводит результаты в консоль.
