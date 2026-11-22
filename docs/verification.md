Как проверить программу

Подготовка

Откройте PowerShell в папке config-to-xml-variant31, где лежит run.bat.
Нужен Python 3.10 или новее. Программа работает в Windows, Linux и macOS.
Для первой установки Lark нужен интернет. После установки демонстрации
и тесты работают без интернета. Linux и Graphviz здесь не требуются.

    .\setup.bat

Скрипт создаёт отдельную папку .venv и устанавливает Lark из requirements.txt.
Не нужно вручную активировать окружение: run.bat и test.bat найдут его сами.

Если команда py не найдена, укажите свой установленный Python и повторите:

    $env:PYTHON_EXE = "C:\Users\etadl\AppData\Local\Programs\Python\Python314\python.exe"
    .\setup.bat

Если папка проекта переносится на другой компьютер, создайте окружение
командой setup.bat на новом месте. Готовую .venv переносить не нужно.

Проверка всех тестов

    .\test.bat

Должно появиться OK без FAILED и ERROR.
Тесты охватывают все конструкции языка, вложенность, константы,
ошибки, корректность XML и работу с файлами.

Простой пример

    .\run.bat --input examples/minimal.cfg --output output/minimal.xml
    Get-Content .\output\minimal.xml -Encoding UTF8

В XML должны присутствовать PORT со значением 8080, TITLE со строкой
Example, массив VALUES и вложенный словарь OPTIONS.

Пример настройки сервера

    .\run.bat --input examples/server.cfg --output output/server.xml
    Get-Content .\output\server.xml -Encoding UTF8

Покажите, что PORT стал 8080, MAXCLIENTS стал 100, а массив ROUTES
содержит два словаря. Значения подставлены из констант.
Строка time || message & status сохраняется как строка:
|| внутри неё не считается комментарием, а & записывается как &amp;.

Пример учебного курса

    .\run.bat -i examples/course.cfg -o output/course.xml
    Get-Content .\output\course.xml -Encoding UTF8

Покажите название курса, группу ИКБО-66-25, вложенный SCALE,
массив TASKS и веса .4 и .6. NOTES содержит многострочную строку.

Обе демонстрации одной командой

    .\scripts\demo.bat

Проверка констант разных типов

    .\run.bat -i examples/constants.cfg -o output/constants.xml

Здесь константы содержат число, строку, массив и словарь.
Один словарь используется в SERVER и BACKUP.

Проверка ошибок

    .\run.bat -i examples/errors/missing_semicolon.cfg -o output/error.xml
    .\run.bat -i examples/errors/unknown_constant.cfg -o output/error.xml
    .\run.bat -i examples/errors/invalid_name.cfg -o output/error.xml
    .\run.bat -i examples/errors/duplicate_constant.cfg -o output/error.xml

Это специально ошибочные файлы. Ожидаются короткие сообщения
с номером строки и столбца, а не Python Traceback.
Первый пример пропускает точку с запятой. Второй использует неизвестную
константу. Третий содержит имя маленькими буквами. Четвёртый повторно
объявляет константу. Ошибочный запуск не должен создавать новый XML.

Все ошибки и неправильные параметры одной командой:

    .\scripts\demo_errors.bat

Ожидаемое окончание: All expected errors were handled.

Справка и коды завершения

    .\run.bat --help

Поддерживаются --input/-i, --output/-o, --help/-h.
Оба пути обязательны. Пути с пробелами заключайте в кавычки.

Сразу после запуска можно посмотреть код завершения:

    $LASTEXITCODE

0 — успех. 1 — ошибка языка, файла, кодировки или библиотеки.
2 — отсутствующий или неизвестный параметр командной строки.

Защита файлов

Программа не изменяет вход. Нельзя указать один и тот же файл
в качестве входа и выхода. Сначала проверяется весь исходный текст,
затем создаётся XML. Если обнаружена ошибка, предыдущий результат
по указанному пути сохраняется. Успешный запуск заменяет прежний XML.

Linux и macOS

    sh setup.sh
    sh run.sh -i examples/server.cfg -o output/server.xml
    .venv/bin/python -m unittest discover -s tests -v
    sh scripts/demo.sh
    .venv/bin/python scripts/demo_errors.py

Сборка не требуется. В Windows можно запускать Python напрямую:

    .\.venv\Scripts\python.exe -m src -i examples/server.cfg -o output/server.xml

История разработки

В комплекте есть четыре последовательные версии. Это выбранные шаги
разработки: задание не задаёт фиксированного количества этапов.

stage1 проверяет синтаксис через Lark, XML ещё не записывает.
stage2 дополнительно проверяет и подставляет константы.
stage3 создаёт XML и проверяет работу с файлами.
stage4 содержит два предметных примера, демонстрации и полную документацию.

Готовая программа находится в config-to-xml-variant31 и в stages/stage4.
Для обычной проверки используйте готовую программу. Старые версии нужны
только для демонстрации хода разработки, у каждой свой README.
