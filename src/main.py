import logging
import re
from collections import Counter
from urllib.parse import urljoin

import requests_cache
from bs4 import BeautifulSoup
from tqdm import tqdm

from configs import configure_argument_parser, configure_logging
from constants import BASE_DIR, EXPECTED_STATUS, MAIN_DOC_URL, MAIN_PEP_URL
from outputs import control_output
from utils import find_tag, get_response


def whats_new(session):
    """Парсит страницы с нововведениями версий Python."""
    whats_new_url = urljoin(MAIN_DOC_URL, 'whatsnew/')
    response = get_response(session, whats_new_url)
    if response is None:
        return

    soup = BeautifulSoup(response.text, features='lxml')

    main_div = find_tag(
        soup, 'section', attrs={'id': 'what-s-new-in-python'}
    )
    div_with_ul = find_tag(
        main_div, 'div', attrs={'class': 'toctree-wrapper'}
    )
    sections_by_python = div_with_ul.find_all(
        'li', attrs={'class': 'toctree-l1'}
    )

    results = [('Ссылка на статью', 'Заголовок', 'Редактор, автор')]

    for section in tqdm(sections_by_python):
        version_a_tag = find_tag(section, 'a')
        href = version_a_tag['href']
        version_link = urljoin(whats_new_url, href)

        response = get_response(session, version_link)
        if response is None:
            continue

        soup = BeautifulSoup(response.text, features='lxml')
        h1 = find_tag(soup, 'h1')
        dl = find_tag(soup, 'dl')
        dl_text = dl.text.replace('\n', ' ')

        results.append(
            (version_link, h1.text, dl_text)
        )

    return results


def latest_versions(session):
    """Парсит список последних версий Python и их статусов."""
    response = get_response(session, MAIN_DOC_URL)
    if response is None:
        return

    soup = BeautifulSoup(response.text, features='lxml')

    sidebar = find_tag(
        soup, 'div', attrs={'class': 'sphinxsidebarwrapper'}
    )
    ul_tags = sidebar.find_all('ul')

    for ul in ul_tags:
        if 'All versions' in ul.text:
            a_tags = ul.find_all('a')
            break
    else:
        raise Exception('Ничего не нашлось')

    results = [('Ссылка на документацию', 'Версия', 'Статус')]
    pattern = r'Python (?P<version>\d\.\d+) \((?P<status>.*)\)'

    for a_tag in a_tags:
        link = a_tag['href']
        text_match = re.search(pattern, a_tag.text)
        if text_match is not None:
            version, status = text_match.groups()
        else:
            version, status = a_tag.text, ''
        results.append((link, version, status))

    return results


def download(session):
    """Скачивает архив с документацией Python в директорию downloads."""
    downloads_url = urljoin(MAIN_DOC_URL, 'download.html')
    response = get_response(session, downloads_url)
    if response is None:
        return

    soup = BeautifulSoup(response.text, features='lxml')
    main_tag = find_tag(soup, 'div', {'role': 'main'})
    table_tag = find_tag(main_tag, 'table', {'class': 'docutils'})
    pdf_a4_tag = find_tag(
        table_tag,
        'a',
        {'href': re.compile(r'.+docs-text\.zip$')},
    )
    pdf_a4_link = pdf_a4_tag['href']
    archive_url = urljoin(downloads_url, pdf_a4_link)

    filename = archive_url.split('/')[-1]
    downloads_dir = BASE_DIR / 'downloads'
    downloads_dir.mkdir(exist_ok=True)
    archive_path = downloads_dir / filename

    response = session.get(archive_url)
    with open(archive_path, 'wb') as file:
        file.write(response.content)

    logging.info(f'Архив был загружен и сохранён: {archive_path}')


def get_pep_status(session, pep_link):
    """Возвращает статус PEP со страницы документа или None."""
    response = get_response(session, pep_link)
    if response is None:
        return None

    pep_soup = BeautifulSoup(response.text, features='lxml')
    dl_tag = find_tag(
        pep_soup, 'dl', attrs={'class': 'rfc2822'}
    )

    status_pattern = re.compile(r'Status')
    status_dt = None
    for dt in dl_tag.find_all('dt'):
        if status_pattern.search(dt.text):
            status_dt = dt
            break
    if status_dt is None:
        return None

    status_dd = status_dt.find_next_sibling('dd')
    return status_dd.text.strip()


def parse_pep_row(session, tr):
    """Разбирает одну строку таблицы PEP.

    Возвращает кортеж (ссылка, статус из карточки, статус со страницы)
    или None, если строку нужно пропустить.
    """
    td_tags = tr.find_all('td')
    if not td_tags:
        return None

    link_tag = td_tags[1].find('a')
    if link_tag is None:
        return None

    href = link_tag['href']
    if 'pep-0000' in href:
        return None

    pep_link = urljoin(MAIN_PEP_URL, href)
    status = get_pep_status(session, pep_link)
    if status is None:
        return None

    preview_status = td_tags[0].text.strip()[1:]
    return pep_link, preview_status, status


def pep(session):
    """Парсит документы PEP и считает количество по статусам."""
    response = get_response(session, MAIN_PEP_URL)
    if response is None:
        return

    soup = BeautifulSoup(response.text, features='lxml')
    main_tag = find_tag(
        soup, 'section', attrs={'id': 'index-by-category'}
    )
    table_tags = main_tag.find_all(
        'table', attrs={'class': 'pep-zero-table'}
    )

    statuses_counter = Counter()
    mismatched = []

    for table_tag in table_tags:
        tbody_tag = find_tag(table_tag, 'tbody')
        for tr in tqdm(tbody_tag.find_all('tr')):
            parsed = parse_pep_row(session, tr)
            if parsed is None:
                continue

            pep_link, preview_status, status = parsed
            statuses_counter[status] += 1

            expected = EXPECTED_STATUS.get(preview_status, ())
            if preview_status and status not in expected:
                mismatched.append(
                    (pep_link, status, list(expected))
                )

    if mismatched:
        logging.info('Несовпадающие статусы:')
        for link, status, expected in mismatched:
            logging.info(
                f'{link}\n'
                f'Статус в карточке: {status}\n'
                f'Ожидаемые статусы: {expected}'
            )

    results = [('Статус', 'Количество')]
    results.extend(statuses_counter.items())
    results.append(('Total', sum(statuses_counter.values())))

    return results


MODE_TO_FUNCTION = {
    'whats-new': whats_new,
    'latest-versions': latest_versions,
    'download': download,
    'pep': pep,
}


def main():
    """Точка входа: настраивает логирование и запускает нужный режим."""
    configure_logging()
    logging.info('Парсер запущен!')

    arg_parser = configure_argument_parser(MODE_TO_FUNCTION.keys())
    args = arg_parser.parse_args()
    logging.info(f'Аргументы командной строки: {args}')

    session = requests_cache.CachedSession()
    if args.clear_cache:
        session.cache.clear()

    parser_mode = args.mode
    results = MODE_TO_FUNCTION[parser_mode](session)

    if results is not None:
        control_output(results, args)

    logging.info('Парсер завершил работу.')


if __name__ == '__main__':
    main()
