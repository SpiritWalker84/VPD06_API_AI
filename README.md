# CLI приложение для работы с AI моделями

Модульное CLI приложение для взаимодействия с Anthropic и OpenAI API через прокси с управлением контекстом разговора и поддержкой расширенного мышления.

## Архитектура

Приложение построено на объектно-ориентированном подходе с модульной структурой:

- **Settings** (`config/settings.py`) - Управление конфигурацией из переменных окружения
- **APIClient** (`src/api/client.py`) - Универсальный клиент для Anthropic и OpenAI API с поддержкой thinking блоков
- **ContextManager** (`src/context/manager.py`) - Управление историей разговора (загрузка/сохранение)
- **CLIInterface** (`src/cli/interface.py`) - Интерактивный CLI интерфейс с выводом thinking блоков

## Структура проекта

```
VPD06/
├── config/              # Модуль конфигурации
│   ├── __init__.py
│   └── settings.py      # Класс Settings для работы с .env
├── src/                 # Основной код приложения
│   ├── api/             # Модуль работы с API
│   │   ├── __init__.py
│   │   └── client.py    # Класс APIClient
│   ├── context/         # Модуль управления контекстом
│   │   ├── __init__.py
│   │   └── manager.py   # Класс ContextManager
│   └── cli/             # Модуль CLI интерфейса
│       ├── __init__.py
│       └── interface.py # Класс CLIInterface
├── main.py              # Точка входа
├── .env.example         # Пример файла с переменными окружения
├── requirements.txt     # Зависимости проекта
└── README.md           # Документация
```

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Создайте файл `.env` на основе `.env.example`:
```bash
copy .env.example .env
```

3. Настройте `.env`:
```env
API_KEY=ваш_api_ключ
BASE_URL=https://api.proxyapi.ru/anthropic
MODEL=claude-sonnet-4-5-20250929
CONTEXT_FILE=context.json
```

## Использование

Запустите приложение:
```bash
python main.py
```

### Команды

- Введите сообщение для отправки AI модели
- `help` - Показать справку
- `model` - Выбрать модель
- `clear` - Очистить контекст разговора
- `exit` - Выйти из приложения

## Переменные окружения

- `API_KEY` (обязательно) - API ключ для прокси-сервиса
- `BASE_URL` (по умолчанию: `https://api.proxyapi.ru/anthropic`) - Базовый URL API
- `MODEL` (по умолчанию: `claude-sonnet-4-5-20250929`) - Имя модели
- `CONTEXT_FILE` (по умолчанию: `context.json`) - Файл для хранения контекста

## Поддерживаемые модели

- `claude-sonnet-4-5-20250929` (Anthropic, расширенное мышление)
- `gpt-5.2-chat-latest` (OpenAI)

## Особенности

- Модульная архитектура
- Объектно-ориентированный дизайн
- Автоматическое сохранение контекста
- Поддержка thinking блоков для Claude Sonnet 4.5
- Поддержка нескольких провайдеров (Anthropic/OpenAI)
- Меню выбора модели

## Лицензия

MIT
