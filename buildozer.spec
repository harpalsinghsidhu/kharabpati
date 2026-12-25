[app]
title = Kharabpati
package.name = kharabpati
package.domain = org.harpal
source.dir = .
source.include_exts = py,png
version = 1.1
requirements = python3,kivy
orientation = portrait
fullscreen = 0

icon.filename = %(source.dir)s/img/icon.png
icon.adaptive_foreground.filename = %(source.dir)s/img/icon_fg.png
icon.adaptive_background.filename = %(source.dir)s/img/icon_bg.png
presplash.filename = %(source.dir)s/img/presplash.png
android.presplash_color = #14213d

android.api = 33
android.minapi = 22
android.ndk = 25b
p4a.branch = v2024.01.21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
android.release_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 0
