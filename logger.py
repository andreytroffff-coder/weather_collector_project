import logging

# Настройка логирования
def setup_logging():
    logging.basicConfig(level=logging.INFO, 
                        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                        datefmt='%Y-%m-%d %H:%M:%S',
                        filename='weather_collector.log', 
                        filemode='a', 
                        encoding='utf-8')  # 'a' для добавления в существующий файл, 'w' для перезаписи

