"""Вспомогательные функции для парсеров."""

from requests import RequestException

from constants import DEFAULT_ENCODING
from exceptions import ParserConnectionException, ParserFindTagException


def get_response(session, url, encoding=DEFAULT_ENCODING):
    """Загружает страницу и возвращает ответ.

    Бросает ParserConnectionException, если загрузка не удалась.
    """
    try:
        response = session.get(url)
        response.encoding = encoding
        return response
    except RequestException as error:
        raise ParserConnectionException(
            f'Возникла ошибка при загрузке страницы {url}'
        ) from error


def find_tag(soup, tag, attrs=None):
    """Ищет тег в супе.

    Бросает ParserFindTagException, если тег не найден.
    """
    searched_tag = soup.find(tag, attrs=(attrs or {}))
    if searched_tag is None:
        raise ParserFindTagException(
            f'Не найден тег {tag} {attrs}'
        )
    return searched_tag
