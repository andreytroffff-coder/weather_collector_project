import sqlite3
import logging
from typing import Optional, Dict, Any, List
from .saving_sqlite import get_db_connection, DEFAULT_DB_NAME

logger = logging.getLogger(__name__)

def get_weather_by_city(
    city: str, 
    db_name: str = DEFAULT_DB_NAME,
    limit: int = 10
) -> Optional[List[Dict[str, Any]]]:
    """
    Извлекает уникальные записи о погоде для указанного города из базы данных.
    
    Args:
        city: Название города
        db_name: Имя файла базы данных
        limit: Максимальное количество записей для возврата (по умолчанию 10)
    
    Returns:
        Список словарей с уникальными данными о погоде или None в случае ошибки
    """
    if not city or not city.strip():
        logger.error("Название города не может быть пустым")
        return None
    
    try:
        with get_db_connection(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT DISTINCT date, city, temperature, humidity, pressure, description
                FROM weather
                WHERE city = ?
                ORDER BY date DESC
                LIMIT ?
            ''', (city.strip(), limit))
            
            rows = cursor.fetchall()
            
            if not rows:
                logger.warning(f"Данные о погоде для города '{city}' не найдены")
                return []
            
            # Преобразуем результаты в список словарей
            columns = ['date', 'city', 'temperature', 'humidity', 'pressure', 'description']
            results = [dict(zip(columns, row)) for row in rows]
            
            logger.info(f"Найдено {len(results)} уникальных записей о погоде для города '{city}'")
            return results
            
    except sqlite3.Error as e:
        logger.error(f"Ошибка при извлечении данных из базы: {e}")
        return None

def get_latest_weather_by_city(
    city: str, 
    db_name: str = DEFAULT_DB_NAME
) -> Optional[Dict[str, Any]]:
    """
    Извлекает последние (самые свежие) данные о погоде для указанного города.
    
    Args:
        city: Название города
        db_name: Имя файла базы данных
    
    Returns:
        Словарь с данными о погоде или None в случае ошибки/если данные не найдены
    """
    results = get_weather_by_city(city, db_name, limit=1)
    
    if results and len(results) > 0:
        return results[0]
    return None

def get_weather_by_city_and_date(
    city: str,
    date: str,
    db_name: str = DEFAULT_DB_NAME
) -> Optional[Dict[str, Any]]:
    """
    Извлекает данные о погоде для указанного города на конкретную дату.
    
    Args:
        city: Название города
        date: Дата в формате ISO (YYYY-MM-DD)
        db_name: Имя файла базы данных
    
    Returns:
        Словарь с данными о погоде или None в случае ошибки/если данные не найдены
    """
    if not city or not city.strip():
        logger.error("Название города не может быть пустым")
        return None
    
    if not date or not date.strip():
        logger.error("Дата не может быть пустой")
        return None
    
    try:
        with get_db_connection(db_name) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, date, city, temperature, humidity, pressure, description
                FROM weather
                WHERE city = ? AND date = ?
                
                LIMIT 1
            ''', (city.strip(), date.strip()))
            
            row = cursor.fetchone()
            
            if row is None:
                logger.warning(f"Данные о погоде для города '{city}' на дату '{date}' не найдены")
                return None
            
            columns = ['id', 'date', 'city', 'temperature', 'humidity', 'pressure', 'description']
            result = dict(zip(columns, row))
            
            logger.info(f"Найдены данные о погоде для города '{city}' на дату '{date}'")
            return result
            
    except sqlite3.Error as e:
        logger.error(f"Ошибка при извлечении данных из базы: {e}")
        return None
    
def get_all():
    """
    Извлекает все данные о погоде из базы данных.
    
    Returns:
        Список словарей с данными о погоде или None в случае ошибки
    """
    try:
        with get_db_connection(DEFAULT_DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, date, city, temperature, humidity, pressure, description
                FROM weather
                ORDER BY date DESC
            ''')
            
            rows = cursor.fetchall()
            
            if not rows:
                logger.warning("Данные о погоде не найдены")
                return []
            
            columns = ['id', 'date', 'city', 'temperature', 'humidity', 'pressure', 'description']
            results = [dict(zip(columns, row)) for row in rows]
            
            logger.info(f"Найдено {len(results)} записей о погоде в базе данных")
            return results
            
    except sqlite3.Error as e:
        logger.error(f"Ошибка при извлечении данных из базы: {e}")
        return None

    

