"""Кастомные исключения проекта."""


class ParserFindTagException(Exception):
    """Вызывается, когда парсер не может найти тег."""


class ParserFindStatusException(Exception):
    """Вызывается, когда не найден статус на странице PEP."""


class ParserFindRowException(Exception):
    """Вызывается, когда строка таблицы PEP разобрана некорректно."""


class ParserSkipRowException(Exception):
    """Вызывается, когда строку таблицы нужно пропустить."""


class ParserConnectionException(Exception):
    """Вызывается, когда не удалось загрузить страницу."""
