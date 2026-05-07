"""
Главный модуль приложения для сбора и просмотра данных о погоде.
"""
import asyncio
import os, dotenv
from typing import Optional, List, Dict, Any

from .get_weather import get_weather, get_weather_by_city_async
from .saving_sqlite import save_to_sqlite, init_database, get_db_connection
from .retreat_weather import get_all, get_weather_by_city, get_latest_weather_by_city
from .logger import setup_logging


def get_api_key() -> Optional[str]:
    """
    Получает API ключ из переменных окружения.
    
    Returns:
        API ключ или None, если не найден
    """
    dotenv.load_dotenv()
    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        print("Ошибка: API ключ не найден. Установите переменную OPENWEATHER_API_KEY")
    return api_key


def fetch_and_save_weather(api_key: str, city: str) -> bool:
    """
    Получает данные о погоде и сохраняет их в базу данных.
    
    Args:
        api_key: API ключ для доступа к сервису погоды
        city: Название города
    
    Returns:
        True если данные успешно получены и сохранены, иначе False
    """
    weather_data = asyncio.run(get_weather_by_city_async(city, api_key))
    

    if not weather_data:
        print(f"Не удалось получить данные о погоде для города {city}")
        return False
    
    if save_to_sqlite(weather_data):
        print(f"Данные о погоде для {city} успешно сохранены в базу данных")
        return True
    else:
        print(f"Ошибка при сохранении данных для {city}")
        return False


def display_weather_records(records: List[Dict[str, Any]], title: str = "Записи о погоде") -> None:
    """
    Отображает записи о погоде в удобном формате.
    
    Args:
        records: Список записей о погоде
        title: Заголовок для вывода
    """
    if not records:
        print("Записи не найдены")
        return
    
    print(f"\n{title}:")
    print("-" * 50)
    for record in records:
        print(f"Дата: {record.get('date', 'N/A')}")
        print(f"Город: {record.get('city', 'N/A')}")
        print(f"Температура: {record.get('temperature', 'N/A')}°C")
        print(f"Влажность: {record.get('humidity', 'N/A')}%")
        print(f"Давление: {record.get('pressure', 'N/A')} hPa")
        print(f"Описание: {record.get('description', 'N/A')}")
        print("-" * 50)


def get_user_confirmation(prompt: str) -> bool:
    """
    Запрашивает подтверждение от пользователя.
    
    Args:
        prompt: Текст запроса
    
    Returns:
        True если пользователь ответил 'yes', иначе False
    """
    answer = input(prompt).strip().lower()
    return answer == 'yes'


def main():
    """Основная функция приложения."""
    setup_logging()
    
    # Получаем API ключ
    api_key = get_api_key()
    if not api_key:
        return
    
    # Запрашиваем город
    city = input("Введите название города: ").strip()
    if not city:
        print("Название города не может быть пустым")
        return
    
    # Получаем и сохраняем данные о погоде
    fetch_and_save_weather(api_key, city)
    
    # Предлагаем просмотреть данные для этого города
    if get_user_confirmation(f"Показать данные о погоде для {city}? (yes/no): "):
        weather_records = get_weather_by_city(city)
        if weather_records is not None:
            display_weather_records(weather_records, f"Погода в городе {city}")
        else:
            print("Ошибка при получении данных из базы")
    
    # Предлагаем просмотреть все данные
    if get_user_confirmation("Показать все данные из базы? (yes/no): "):
        all_records = get_all()
        if all_records is not None:
            display_weather_records(all_records, "Все записи о погоде")
        else:
            print("Ошибка при получении данных из базы")


if __name__ == "__main__":
    main()
