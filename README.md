# Аналитика Резюме

Telegram-бот для поиска **открытых резюме** по **закрытым** резюме с использованием ИИ.

[![Python](https://img.shields.io/badge/Python-3.13.5-blue)](https://www.python.org/)
[![Aiogram](https://img.shields.io/badge/Aiogram-3.28.2-green)](https://docs.aiogram.dev/)
[![Yandex AI](https://img.shields.io/badge/Yandex-AI%20Studio-red)](https://aistudio.yandex.ru)

## 📋 О проекте

Бот помогает рекрутерам и HR-специалистам находить подходящих кандидатов. Загрузите закрытое резюме — и бот
проанализирует его с помощью ИИ, чтобы найти похожие открытые резюме в базе.

### Возможности

- Поиск открытых резюме по закрытым
- Анализ текста резюме с помощью Yandex AI
- Сравнение навыков, опыта и требований
- Хранение резюме в базе данных
- Быстрые ответы в Telegram

## Установка и запуск

### Требования

- Python 3.13.5
- MySQL / MariaDB (или другая СУБД, поддерживаемая схемой)
- API-ключ Yandex AI Studio

### Шаги установки

1. **Клонируйте репозиторий:**

```bash
git clone https://github.com/thespace83/resume-analysis.git
cd resume-analysis
```

2. **Создайте базу данных:**

Используйте схему из [schema.sql](https://github.com/thespace83/resume-analysis/blob/master/schema.sql):

```bash
psql -U your_user -d your_db -f schema.sql
```

3. **Установите зависимости:**

```bash
pip install -r requirements.txt
```

4. **Настройте переменные окружения:**

Создайте файл `.env` в корне проекта:

```env
TELEGRAM_BOT_TOKEN=your_telegram_token
YANDEX_API_KEY=your_yandex_api_key
DATABASE_URL=postgresql://user:password@localhost:5432/resume_db
```

5. **Запустите бота:**

```bash
python3 app.py
```

## Contributing

Pull requests приветствуются! Для крупных изменений сначала откройте issue для обсуждения.

## Лицензия

Проект распространяется под лицензией MIT.

Автор: [@thespace83](https://github.com/thespace83)
