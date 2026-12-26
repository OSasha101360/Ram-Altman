[app]

# (str) Application name
title = RAM Altman

# (str) Package name (ASCII letters, digits, and underscores)
package.name = ramaltman

# (str) Package domain
package.domain = org.example

# (str) Directory containing main.py
source.dir = ../scr

# (list) File extensions included in the application package
source.include_exts = py,png,jpg,kv,atlas,wav,ogg,mp3

# (list) Additional project directories to package
source.include_patterns = images/*,audio/*

# (list) Directories excluded from the application package
source.exclude_dirs = tests,bin,venv,.git,.buildozer,.cache,__pycache__

# (str) Application version
version = 0.1.0

# (list) Python dependencies
requirements = python3,kivy

# (str) Screen orientation
orientation = portrait

# (bool) Fullscreen mode
fullscreen = 1

# (list) Android permissions
android.permissions = VIBRATE

# (int) Target Android API
android.api = 35

# (int) Minimum supported Android API
android.minapi = 19

# (int) Minimum API for NDK
android.ndk_api = 21

# (str) Android NDK version
android.ndk = 25b

# (int) Android SDK version
android.sdk = 35

# (str) Android build tools version
android.build_tools_version = 35.0.0

# (bool) Accept SDK licenses automatically
android.accept_sdk_license = True

# (list) ARM architectures
android.archs = arm64-v8a,armeabi-v7a

# (bool) Copy native libraries into lib/<arch>
android.copy_libs = 1

# (bool) Enable AndroidX
android.enable_androidx = True

# Pin python-for-android to a release using Python 3.11 instead of its newer,
# currently incompatible Python 3.14 build environment.
p4a.branch = v2024.01.21
p4a.commit = 957a3e5f8c270f7aa648ba185e5a68c1077a798d
p4a.extra_args = --allow-minsdk-ndkapi-mismatch

# (str) Directory for generated APK/AAB files
bin_dir = ./bin

[buildozer]

# (int) Log level (0 = quiet, 1 = info, 2 = debug)
log_level = 2

# (int) Warn when running as root
warn_on_root = 1
