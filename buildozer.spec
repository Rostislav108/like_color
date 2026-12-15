[app]

# Название приложения
title = Like Color

# Имя пакета (латиницей)
package.name = likecolor
package.domain = org.likecolor

# Исходники
source.dir = .
source.include_exts = py,png,jpg,kv,json,atlas

version = 1.0

# Зависимости
requirements = python3,kivy,charset-normalizer==3.3.2

orientation = portrait
fullscreen = 0

# Разрешения не запрашиваем — приложение работает офлайн
android.permissions =

# Андроид
android.api = 33
android.minapi = 24
android.ndk_api = 24
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

# Иконка и заставка
icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
android.presplash_color = #1a1020

# Используемый bootstrap
p4a.bootstrap = sdl2

[buildozer]
log_level = 2
warn_on_root = 1
