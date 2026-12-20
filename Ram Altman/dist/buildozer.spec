[app]

# (str) Название приложения
title = RAM Altman

# (str) Имя пакета (латиница, цифры, подчёркивания)
package.name = ramaltman

# (str) Домен пакета
package.domain = org.example

# (str) Папка, где лежит main.py (в вашей структуре — src)
source.dir = scr

# (list) Включаемые расширения файлов (добавлены wav/ogg/mp3 для audio и png для спрайтов)
source.include_exts = py,png,jpg,kv,atlas,wav,ogg,mp3

# (list) Дополнительные папки из корня проекта, которые нужно упаковать в APK/AAB
source.include_patterns = images/*,audio/*

# (list) Исключаемые директории
source.exclude_dirs = tests,bin,venv,.git,.buildozer,.cache,__pycache__

# (str) Версия приложения
version = 0.1.0

# (list) Зависимости Python (pillow нужен для prepare_sprite_path в ui.py)
requirements = python3,kivy

# (str) Иконка приложения (по желанию, раскомментируйте при наличии файла)
# icon.filename = %(source.dir)s/../images/runner.png

# (str) Экран загрузки (по желанию)
# presplash.filename = %(source.dir)s/../images/ram_stick.png

# (list) Ориентация экрана — портрет (игра изначально 9:16)
orientation = portrait

# (bool) Полноэкранный режим
fullscreen = 1

# (list) Разрешения Android (для локальной игры достаточно вибрации/сети при необходимости)
android.permissions = VIBRATE

# (int) Целевой Android API
android.api = 35

# (int) Минимальный поддерживаемый Android API (Android 4.4 KitKat)
android.minapi = 19

# (int) Минимальный API для NDK (под Android 4.4 KitKat)
android.ndk_api = 19

# (str) Версия Android NDK (25b — стабильнее для сборки старого api 19 с p4a)
android.ndk = 25b

# (str) Фиксируем build-tools, чтобы не тянулись rc/preview-пакеты
android.build_tools_version = 34.0.0

# (bool) Принимать лицензии SDK автоматически
android.accept_sdk_license = True

# (list) Архитектуры сборки (x86 для KitKat/Atom + ARM 32/64 для обычных телефонов)
android.archs = x86,armeabi-v7a,arm64-v8a

# (bool) Копировать нативные библиотеки в lib/<arch>
android.copy_libs = 1

# (bool) Использовать AndroidX
android.enable_androidx = True

# (str) Ветка python-for-android
p4a.branch = release-2024.01.21

# (bool) Разрешить резервное копирование
android.allow_backup = True

# (str) Папка для готовых APK/AAB
bin_dir = ./bin

[buildozer]

# (int) Уровень логов (0 = тихо, 1 = инфо, 2 = отладка)
log_level = 2

# (int) Показывать предупреждение при запуске от root
warn_on_root = 1
