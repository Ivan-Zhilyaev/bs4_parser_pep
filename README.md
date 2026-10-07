# bs4_parser_pep

bs4_parser_pep — парсер документации Python и PEP.

Проект собирает данные с сайтов:

- [docs.python.org](https://docs.python.org/3/) — документация Python;
- [peps.python.org](https://peps.python.org/) — документы PEP.

Парсер работает в четырёх режимах и управляется аргументами командной строки.

## Стек технологий

- Python 3.12
- requests 2.34.2
- requests-cache 1.3.3
- beautifulsoup4 4.15.0
- lxml 6.1.3
- tqdm 4.70.1
- prettytable

## Режимы работы

| Режим | Что делает |
|---|---|
| whats-new | Собирает список нововведений всех версий Python: ссылку на статью, заголовок и редактора/автора |
| latest-versions | Собирает список последних версий Python: ссылку на документацию, версию и статус |
| download | Скачивает архив с документацией Python в директорию downloads/ |
| pep | Собирает статусы всех документов PEP, считает количество PEP в каждом статусе и сохраняет результат в csv |

## Как развернуть проект локально

1. Клонировать репозиторий

```bash
git clone https://github.com/Ivan-Zhilyaev/bs4_parser_pep.git
cd bs4_parser_pep
```

2. Создать виртуальное окружение

```bash
python3 -m venv venv
source venv/bin/activate
```

Для Windows:

```bash
venv\Scripts\activate
```

3. Установить зависимости

```bash
pip install -r requirements.txt
```

4. Запустить нужный режим

```bash
python src/main.py whats-new
python src/main.py latest-versions
python src/main.py download
python src/main.py pep
```

## Аргументы командной строки

```text
usage: main.py [-h] [-c] [-o {pretty,file}]
               {whats-new,latest-versions,download,pep}

Парсер документации Python

positional arguments:
  {whats-new,latest-versions,download,pep}
                        Режимы работы парсера

optional arguments:
  -h, --help            show this help message and exit
  -c, --clear-cache     Очистка кеша
  -o {pretty,file}, --output {pretty,file}
                        Дополнительные способы вывода данных
```

Флаг -o pretty печатает результат в виде таблицы PrettyTable.

Флаг -o file сохраняет результат в csv-файл в директории src/results/.

Без флага -o результат печатается в терминал построчно.

## Режим pep

Парсер проходит по всем документам PEP, для каждого заходит на страницу документа и забирает его статус. Затем сравнивает статус со страницы со статусом из общей таблицы.

PEP 0 — индексный документ, в подсчёте он не участвует.

Результат сохраняется в табличном виде в csv-файл и состоит из двух колонок: «Статус» и «Количество». Последняя строка таблицы называется Total и содержит общее количество PEP.

Пример результата:

```text
"Статус","Количество"
"Active","37"
"Accepted","11"
"Final","375"
"Provisional","1"
"Draft","56"
"Superseded","25"
"Deferred","36"
"Withdrawn","71"
"Rejected","131"
"April Fool!","1"
"Total","744"
```

Если статус документа на его странице не совпадает со статусом из общей таблицы, информация об этом выводится в лог.

## Логирование и обработка ошибок

Логи записываются в logs/parser.log. Используется RotatingFileHandler: максимальный размер одного файла — 1 000 000 байт, хранится 5 файлов.

Проект обрабатывает два типа ошибок:

- RequestException — ошибка загрузки страницы. Логируется, функция get_response возвращает None, парсер переходит к следующей странице.
- ParserFindTagException — не найден нужный тег. Логируется, работа программы прерывается.

## Структура проекта

```text
bs4_parser_pep
 ├── src/
 │   ├── __init__.py
 │   ├── configs.py
 │   ├── constants.py
 │   ├── exceptions.py
 │   ├── main.py
 │   ├── outputs.py
 │   └── utils.py
 ├── tests/
 ├── src/results/
 ├── .flake8
 ├── .gitignore
 ├── README.md
 ├── pytest.ini
 └── requirements.txt
```

## Автор

Иван Жиляев

GitHub: @Ivan-Zhilyaev

## Лицензия

MIT License