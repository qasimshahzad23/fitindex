[app]

# --- Application metadata ---
title = FitIndex
package.name = fitindex
package.domain = org.fitindex
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,csv
source.exclude_dirs = tests,.venv,__pycache__
version = 1.0.0

# --- Requirements (Android-buildable only) ---
requirements = python3,kivy

# --- Orientation ---
orientation = portrait

# --- Fullscreen ---
fullscreen = 0

# --- Android permissions (none needed — no network, no sensors) ---
android.permissions =

# --- Android API levels ---
android.api = 34
android.minapi = 24
android.sdk = 24
android.ndk = 25b

# --- Presplash / icon ---
presplash.filename = %(source.dir)s/assets/presentation.png
icon.filename = %(source.dir)s/assets/icon.png

# --- Architecture ---
android.archs = arm64-v8a, armeabi-v7a

# --- Build settings ---
p4a.branch = master
android.allow_backup = 1
android.logcat_filters = *:S python:V

# --- Release signing (uncomment and fill for signed release) ---
# android.release_artifact = apk
# android.add_compile_resources = True

[buildozer]
log_level = 2
warn_on_root = 1
