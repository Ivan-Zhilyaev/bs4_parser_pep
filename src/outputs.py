"""Модуль с функциями вывода результатов парсинга."""

import csv
import datetime as dt
import logging

from prettytable import PrettyTable

from constants import (
    BASE_DIR,
    DATETIME_FORMAT,
    OUTPUT_FILE,
    OUTPUT_PRETTY,
    RESULTS_DIR_NAME,
)


def control_output(results, cli_args):
    """Выбирает способ вывода результатов на основе аргументов CLI."""
    outputs = {
        OUTPUT_PRETTY: pretty_output,
        OUTPUT_FILE: file_output,
    }
    output_fn = outputs.get(cli_args.output, default_output)
    output_fn(results, cli_args)


def default_output(results, cli_args):
    """Печатает результаты построчно в терминал."""
    for row in results:
        print(*row)


def pretty_output(results, cli_args):
    """Печатает результаты в виде PrettyTable."""
    table = PrettyTable()
    table.field_names = results[0]
    table.align = 'l'
    table.add_rows(results[1:])
    print(table)


def file_output(results, cli_args):
    """Сохраняет результаты в csv-файл в директории results."""
    results_dir = BASE_DIR / RESULTS_DIR_NAME
    results_dir.mkdir(exist_ok=True)
    parser_mode = cli_args.mode
    now = dt.datetime.now()
    now_formatted = now.strftime(DATETIME_FORMAT)
    file_name = f'{parser_mode}_{now_formatted}.csv'
    file_path = results_dir / file_name

    with open(file_path, 'w', encoding='utf-8') as f:
        writer = csv.writer(f, dialect='unix')
        writer.writerows(results)

    logging.info(f'Файл с результатами был сохранён: {file_path}')
