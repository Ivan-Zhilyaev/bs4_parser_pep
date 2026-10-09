"""Константы проекта."""

from pathlib import Path

# Базовые пути
BASE_DIR = Path(__file__).parent
LOG_DIR = BASE_DIR / 'logs'
LOG_FILE = LOG_DIR / 'parser.log'

# Имена директорий для загрузок и результатов
DOWNLOADS_DIR_NAME = 'downloads'
RESULTS_DIR_NAME = 'results'

# URL-адреса документации
MAIN_DOC_URL = 'https://docs.python.org/3/'
MAIN_PEP_URL = 'https://peps.python.org/'

# Идентификатор PEP 0 (индекс PEP, в подсчёте не участвует)
PEP_ZERO = 'pep-0000'

# Форматы даты и времени
DATETIME_FORMAT = '%Y-%m-%d_%H-%M-%S'
DT_FORMAT = '%d.%m.%Y %H:%M:%S'

# Кодировка по умолчанию
DEFAULT_ENCODING = 'utf-8'

# Настройки логирования
LOG_FORMAT = '"%(asctime)s - [%(levelname)s] - %(message)s"'

# Тексты для аргументов командной строки
CLI_DESCRIPTION = 'Парсер документации Python'
CLI_MODE_HELP = 'Режимы работы парсера'
CLI_CLEAR_CACHE_HELP = 'Очистка кеша'
CLI_OUTPUT_HELP = 'Дополнительные способы вывода данных'

# Режимы вывода результатов
OUTPUT_PRETTY = 'pretty'
OUTPUT_FILE = 'file'
OUTPUT_CHOICES = (OUTPUT_PRETTY, OUTPUT_FILE)

# Ожидаемые статусы PEP по их сокращениям из общей таблицы
EXPECTED_STATUS = {
    'A': ('Active', 'Accepted'),
    'D': ('Deferred',),
    'F': ('Final',),
    'P': ('Provisional',),
    'R': ('Rejected',),
    'S': ('Superseded',),
    'W': ('Withdrawn',),
    '': ('Draft', 'Active'),
}
