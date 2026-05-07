import sqlite3
import logging
from contextlib import contextmanager
from typing import Optional, Dict, Any
from pathlib import Path


logger = logging.getLogger(__name__)

# Константы для параметров подключения
DEFAULT_DB_NAME = 'weather_data.db'
DEFAULT_TIMEOUT = 30.0  # таймаут подключения в секундах


@contextmanager
def get_db_connection(db_name: str = DEFAULT_DB_NAME, timeout: float = DEFAULT_TIMEOUT):
    """
    Контекстный менеджер для безопасного подключения к базе данных SQLite.
    
    Args:
        db_name: Имя файла базы данных
        timeout: Таймаут подключения в секундах
    
    Yields:
        sqlite3.Connection: Объект подключения к базе данных
    
    Raises:
        sqlite3.Error: При ошибке подключения к базе данных
    """
    conn: Optional[sqlite3.Connection] = None
    try:
        # Проверяем, что директория для БД существует
        db_path = Path(db_name)
        if db_path.parent != Path('.'):
            db_path.parent.mkdir(parents=True, exist_ok=True)
        
        conn = sqlite3.connect(db_name, timeout=timeout)
        # Включаем поддержку внешних ключей
        conn.execute('PRAGMA foreign_keys = ON')
        logger.info(f"Подключение к базе данных {db_name} успешно установлено")
        yield conn
    except sqlite3.Error as e:
        logger.error(f"Ошибка подключения к базе данных: {e}")
        raise
    finally:
        if conn is not None:
            conn.close()
            logger.info(f"Подключение к базе данных {db_name} закрыто")


def init_database(conn: sqlite3.Connection) -> None:
    """
    Инициализирует таблицу weather в базе данных.
    
    Args:
        conn: Подключение к базе данных
    """
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS weather (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            city TEXT NOT NULL,
            temperature REAL,
            humidity INTEGER,
            pressure INTEGER,
            description TEXT,
            UNIQUE(city, date)
        )
    ''')
    # Создаем индекс для ускорения поиска по дате и городу
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_weather_date_city 
        ON weather(date, city)
    ''')
    conn.commit()
    logger.info("Таблица weather успешно инициализирована")


def save_to_sqlite(data: Dict[str, Any], db_name: str = DEFAULT_DB_NAME) -> bool:
    """
    Сохраняет данные о погоде в базу данных SQLite.
    
    Args:
        data: Словарь с данными о погоде (date, city, temperature, humidity, pressure, description)
        db_name: Имя файла базы данных
    
    Returns:
        bool: True если данные успешно сохранены, False в случае ошибки
    """
    if not data:
        logger.warning("Нет данных для сохранения")
        return False
    
    # Проверка обязательных полей
    required_fields = ['date', 'city']
    missing_fields = [field for field in required_fields if field not in data or data[field] is None]
    if missing_fields:
        logger.error(f"Отсутствуют обязательные поля: {missing_fields}")
        return False
    
    try:
        with get_db_connection(db_name) as conn:
            # Инициализируем таблицу при первом запуске
            init_database(conn)
            
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO weather (date, city, temperature, humidity, pressure, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                data['date'],
                data['city'],
                data.get('temperature'),
                data.get('humidity'),
                data.get('pressure'),
                data.get('description')
            ))
            conn.commit()
            logger.info(f"Данные о погоде для города {data['city']} успешно сохранены")
            return True
            
    except sqlite3.IntegrityError as e:
        logger.error(f"Ошибка целостности данных: {e}")
        return False
    except sqlite3.Error as e:
        logger.error(f"Ошибка сохранения данных в базу: {e}")
        return False

