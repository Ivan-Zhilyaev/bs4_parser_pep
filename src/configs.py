"""Настройка аргументов командной строки и логирования."""

import argparse
import logging
from logging.handlers import RotatingFileHandler

from constants import (
    CLI_CLEAR_CACHE_HELP,
    CLI_DESCRIPTION,
    CLI_MODE_HELP,
    CLI_OUTPUT_HELP,
    DT_FORMAT,
    LOG_DIR,
    LOG_FILE,
    LOG_FORMAT,
    OUTPUT_CHOICES,
)


def configure_argument_parser(available_modes):
    """Создаёт и настраивает парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description=CLI_DESCRIPTION
    )
    parser.add_argument(
        'mode',
        choices=available_modes,
        help=CLI_MODE_HELP,
    )
    parser.add_argument(
        '-c',
        '--clear-cache',
        action='store_true',
        help=CLI_CLEAR_CACHE_HELP,
    )
    parser.add_argument(
        '-o',
        '--output',
        choices=(OUTPUT_CHOICES),
        help=CLI_OUTPUT_HELP,
    )
    return parser


def configure_logging():
    """Настраивает логирование в файл и в терминал."""
    LOG_DIR.mkdir(exist_ok=True)

    rotating_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=10 ** 6, backupCount=5
    )

    logging.basicConfig(
        datefmt=DT_FORMAT,
        format=LOG_FORMAT,
        level=logging.INFO,
        handlers=(rotating_handler, logging.StreamHandler()),
    )
