# Перевод конфигурации в XML

**Конфигурационное управление · Вариант 31**

Программа читает файл на учебном языке, проверяет синтаксис, подставляет константы и сохраняет результат в XML. Для разбора используется библиотека **Lark**. Ошибки языка выводятся с номером строки и столбца.

[Быстрый запуск](#быстрый-запуск) · [Команды](#команды) · [Язык](#язык-конфигурации) · [Проверка](#проверка) · [Документация](#документация)

## Быстрый запуск

Нужен **Python 3.10 или новее**. Интернет требуется только для установки Lark 1.3.1. Linux и Graphviz не нужны.

Скачайте проект или клонируйте репозиторий:

```powershell
git clone https://github.com/AlexinSecond/config-to-xml-variant31.git
cd config-to-xml-variant31
```

Если проект уже скачан, откройте PowerShell в его папке. Выполните по очереди:

```powershell
.\setup.bat
.\test.bat
.\run.bat --input examples/server.cfg --output output/server.xml
```

Посмотрите созданный XML:

```powershell
Get-Content .\output\server.xml -Encoding UTF8
```

После подготовки run.bat и test.bat автоматически используют окружение .venv. При переносе проекта на другой компьютер выполните setup.bat заново.

<details>
<summary>Если Windows не находит Python</summary>

Укажите полный путь к своему python.exe. Например, для установленного Python 3.14:

```powershell
$env:PYTHON_EXE = "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"
.\setup.bat
```

Если Python установлен в другом месте, замените путь.

</details>

## Команды

### Справка

```powershell
.\run.bat --help
```

### Примеры конфигураций

Настройки сервера:

```powershell
.\run.bat --input examples/server.cfg --output output/server.xml
```

Описание учебного курса:

```powershell
.\run.bat -i examples/course.cfg -o output/course.xml
```

Простой пример всех типов и пример констант:

```powershell
.\run.bat -i examples/minimal.cfg -o output/minimal.xml
.\run.bat -i examples/constants.cfg -o output/constants.xml
```

Оба предметных примера одним скриптом:

```powershell
.\scripts\demo.bat
```

Открыть результат в программе, назначенной в Windows:

```powershell
Invoke-Item .\output\server.xml
```

### Параметры запуска

| Параметр | Назначение | Обязательный |
| --- | --- | --- |
| --input, -i | Входной файл в UTF-8 | Да |
| --output, -o | Выходной XML-файл | Да |
| --help, -h | Справка | Нет |

Пути с пробелами заключайте в кавычки. Вход и выход должны быть разными файлами. При запуске через run.bat относительные пути отсчитываются от папки проекта.

## Язык конфигурации

Пример входного файла:

```text
|| Настройки сервера
PORT: 8080
{
    NAME = [[Мой сервер]];
    PORT = $PORT$;
    HOSTS = ([[localhost]], [[example.org]]);
}
```

| Конструкция | Пример |
| --- | --- |
| Число | 42, -3.5, .75, 2., 1e3 |
| Строка | [[Это строка]] |
| Массив | (1, 2, [[три]]) |
| Словарь | { PORT = 8080; NAME = [[Сервер]]; } |
| Объявление константы | PORT: 8080 |
| Использование константы | $PORT$ |

Комментарии начинаются с двух вертикальных черт и идут до конца строки. Имена состоят только из больших латинских букв. Массивы и словари могут содержать вложенные массивы и словари.

### Правила обработки

- Сначала идут объявления констант, затем одно итоговое значение.
- Константу нужно объявить до использования.
- Повторные объявления и повторные ключи в одном словаре запрещены.
- После последнего элемента массива запятая не ставится.

Эти случаи не детализированы в задании. Принятые решения описаны в [описании языка](docs/language.md).

### Как устроен результат

Корневой элемент XML называется config. Типы и порядок значений сохраняются, константы заменяются своими значениями, комментарии не переносятся.

| Значение | Представление в XML |
| --- | --- |
| Число | number |
| Строка | string |
| Массив | array с элементами item |
| Словарь | dictionary с элементами entry; имя поля — в атрибуте name |

## Проверка

### Автоматические тесты

```powershell
.\test.bat
```

Ожидаемый результат: **59 тестов, OK**. Проверяются синтаксис, вложенность, константы, ошибки, XML и работа с файлами.

### Обработка ошибок

```powershell
.\scripts\demo_errors.bat
```

Сообщения об ошибках здесь ожидаются. В конце должна появиться строка:

```text
All expected errors were handled.
```

<details>
<summary>Команды для проверки каждой ошибки отдельно</summary>

Пропущена точка с запятой:

```powershell
.\run.bat -i examples/errors/missing_semicolon.cfg -o output/error.xml
```

Неизвестная константа:

```powershell
.\run.bat -i examples/errors/unknown_constant.cfg -o output/error.xml
```

Неправильное имя:

```powershell
.\run.bat -i examples/errors/invalid_name.cfg -o output/error.xml
```

Повторное объявление константы:

```powershell
.\run.bat -i examples/errors/duplicate_constant.cfg -o output/error.xml
```

</details>

Код завершения можно посмотреть сразу после команды:

```powershell
$LASTEXITCODE
```

| Код | Результат |
| --- | --- |
| 0 | Успех |
| 1 | Ошибка языка или файла |
| 2 | Неправильные параметры запуска |

Ошибка не изменяет исходный файл и не затирает предыдущий результат. Успешный запуск заменяет выходной файл новым XML.

## Файлы проекта

| Файл | За что отвечает |
| --- | --- |
| [src/__main__.py](src/__main__.py) | main — запуск и обработка ошибок |
| [src/cli.py](src/cli.py) | parse_args — параметры запуска |
| [src/grammar.lark](src/grammar.lark) | Грамматика языка для Lark |
| [src/parser.py](src/parser.py) | parse, BuildTree — разбор и дерево значений |
| [src/model.py](src/model.py) | Value, Binding, Document — структуры данных |
| [src/constants.py](src/constants.py) | resolve, resolve_value — подстановка констант |
| [src/xml_writer.py](src/xml_writer.py) | to_element, to_xml — формирование XML |
| [src/application.py](src/application.py) | convert_file, save_xml — чтение и запись |
| [src/errors.py](src/errors.py) | ConfigError — ошибка со строкой и столбцом |

Примеры находятся в папке **examples**, сценарии демонстрации — в **scripts**, тесты — в **tests**. Результаты сохраняются в **output** и исключены из Git.

## Документация

- [Проверка по шагам](docs/verification.md) — команды и ожидаемые результаты.
- [Памятка для защиты](docs/defense.md) — объяснение работы и ответы на вопросы.
- [Описание языка](docs/language.md) — синтаксис, принятые правила и формат XML.
- [Результаты проверок](docs/check-results.md) — среда и выполненные проверки.

## Этапы разработки

| Метка | Что добавлено |
| --- | --- |
| [stage1](https://github.com/AlexinSecond/config-to-xml-variant31/tree/stage1) | Грамматика и синтаксический анализ |
| [stage2](https://github.com/AlexinSecond/config-to-xml-variant31/tree/stage2) | Константы и семантические ошибки |
| [stage3](https://github.com/AlexinSecond/config-to-xml-variant31/tree/stage3) | XML и файловый ввод-вывод |
| [stage4](https://github.com/AlexinSecond/config-to-xml-variant31/tree/stage4) | Предметные примеры, демонстрации и документация |

Это выбранное разбиение разработки: задание не задаёт число этапов. Актуальная версия находится в ветке main. В исходном архиве дополнительно есть самостоятельные копии stages/stage1–stage4; в репозитории версии доступны по меткам выше.

Посмотреть историю:

```powershell
git log --oneline --decorate
```

Работа выполнена по варианту 31, страницы 64–65 сборника домашних заданий. Для сдачи используется ссылка на [публичный репозиторий](https://github.com/AlexinSecond/config-to-xml-variant31).

## Linux и macOS

```sh
sh setup.sh
sh run.sh -i examples/server.cfg -o output/server.xml
.venv/bin/python -m unittest discover -s tests -v
sh scripts/demo.sh
.venv/bin/python scripts/demo_errors.py
```

Основные проверки выполнены в Windows. Для сценариев Linux/macOS проверен синтаксис оболочки; запуск на этих системах не выполнялся.
