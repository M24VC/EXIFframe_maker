[app]

title = EXIF Frame Maker
package.name = exifframemaker
package.domain = com.m24vc

source.dir = .
source.include_exts = py,png,jpg,jpeg,ttf,txt,md
source.include_patterns = assets/*,assets/**/*
source.exclude_patterns = bin/*,.buildozer/*,__pycache__/*,*.pyc,tests/*,tools/*

version = 1.0.0

requirements = python3,kivy==2.3.1,kivymd==1.1.1,pillow==11.3.0,plyer==2.1.0,pygments

orientation = portrait
fullscreen = 0

icon.filename = %(source.dir)s/assets/icon.png
presplash.filename = %(source.dir)s/assets/presplash.png
android.presplash_color = #F8F5ED

permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES

android.api = 34
android.minapi = 24
android.ndk_api = 24
android.archs = arm64-v8a
android.accept_sdk_license = True
android.skip_update = True
android.ant_path = /usr
android.allow_backup = True
android.debug_artifact = exifframemaker-debug.apk
android.release_artifact = exifframemaker-release.apk
android.logcat_filters = *:S python:D
p4a.branch = master
p4a.commit = 58d21141f17c889bf8585f5665921d72028f8831

[buildozer]

log_level = 2
warn_on_root = 1
