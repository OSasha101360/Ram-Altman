[app]

# (str) Название приложения
title = RAM Altman

# (str) Имя пакета (латиница, цифры, подчёркивания)
package.name = ramaltman

# (str) Домен пакета
package.domain = org.example

# (str) Папка, где лежит main.py (в вашей структуре — src)
source.dir = scr

# (list) Включаемые расширения файлов
source.include_exts = py,png,jpg,kv,atlas,wav,ogg,mp3

# (list) Дополнительные папки из корня проекта, которые нужно упаковать в APK/AAB
source.include_patterns = images/*,audio/*

# (list) Исключаемые директории
source.exclude_dirs = tests,bin,venv,.git,.buildozer,.cache,__pycache__

# (str) Версия приложения
version = 0.1.0

# (list) Зависимости Python (старый стек под Python 2.7 / API 19)
requirements = python2,kivy

# (str) Ориентация экрана — портрет
orientation = portrait

# (bool) Полноэкранный режим
fullscreen = 1

# (list) Разрешения Android
android.permissions = VIBRATE

# (int) Целевой Android API (для старого p4a держим согласованным с SDK)
android.api = 28

# (int) Минимальный поддерживаемый Android API (Android 4.4 KitKat)
android.minapi = 19

# (int) Минимальный API для NDK (Android 4.4 KitKat)
android.ndk_api = 19

# (str) Версия Android NDK (совместимая с веткой 2019.08.09)
android.ndk = 17c

# (bool) Принимать лицензии SDK автоматически
android.accept_sdk_license = True

# (list) Архитектуры сборки (x86 для KitKat/Atom + ARM)
android.archs = x86,armeabi-v7a,arm64-v8a

# (bool) Копировать нативные библиотеки в lib/<arch>
android.copy_libs = 1

# (bool) Для API 19 / старого p4a AndroidX отключаем
android.enable_androidx = False

# (str) Ветка python-for-android с поддержкой python2 и API 19
p4a.branch = 2019.08.09

# (str) Папка для готовых APK/AAB
bin_dir = ./bin

[buildozer]

# (int) Уровень логов (0 = тихо, 1 = инфо, 2 = отладка)
log_level = 2

# (int) Показывать предупреждение при запуске от root
warn_on_root = 1
