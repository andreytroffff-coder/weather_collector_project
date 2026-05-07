# Weather Collector

Небольшой Python-проект для получения текущей погоды через OpenWeatherMap API, сохранения данных в SQLite и просмотра сохраненных записей через консольный интерфейс.

## Что умеет проект

- получает текущую погоду по названию города;
- сохраняет результат в SQLite;
- показывает сохраненные записи по выбранному городу;
- показывает все записи из базы данных;
- использует логирование и переменные окружения;
- содержит синхронный и асинхронный вариант запроса к API.

## Стек

- Python 3.11+
- `requests`
- `aiohttp`
- `python-dotenv`
- `sqlite3`

## Структура проекта

- `main.py` - точка входа и консольное взаимодействие
- `get_weather.py` - получение данных о погоде из API
- `saving_sqlite.py` - подключение к SQLite и сохранение данных
- `retreat_weather.py` - чтение данных из базы
- `logger.py` - настройка логирования

## Подготовка к запуску

1. Создай и активируй виртуальное окружение:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

2. Установи зависимости:

```powershell
pip install -r requirements.txt
```

3. Создай файл `.env` в папке `weather_collector` и добавь API-ключ:

```env
OPENWEATHER_API_KEY=your_api_key_here
```

## Запуск

Из корня проекта:

```powershell
python -m weather_collector.main
```

