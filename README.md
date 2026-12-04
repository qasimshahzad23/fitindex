# FitIndex

> A BMI tracker that computes your Body Mass Index, classifies it by WHO standards, and saves your measurement history — built with Python and Kivy, packaged as an installable Android APK.

## Screenshots

| Splash | Input | Result | History |
|--------|-------|--------|---------|
| ![Splash](assets/presentation.png) | *(run app to capture)* | *(run app to capture)* | *(run app to capture)* |

> Replace the placeholder images above with screenshots of each screen on your phone or desktop.

## Features

- BMI computation from weight (kg) and height (cm)
- WHO category classification: underweight / normal / overweight / obese (color-coded)
- Healthy weight range and ideal weight for your height
- Measurement history saved locally (JSON in home directory)
- CSV export of single result or full history to `user_data_dir`
- Smooth screen transitions (slide), fade-in animations, button press feedback
- Splash screen with app icon and loading indicator
- Light theme with soft mint-green gradient background
- Responsive layout — works on 360x640 phones and desktop
- No internet permission required — fully offline

## How It Works

```
User enters weight + height
    ↓
core.parse_input() validates and converts to float
    ↓
core.compute_bmi() calculates BMI = weight / height²
    ↓
core.categorize() maps to WHO category with color
    ↓
core.healthy_range() + core.ideal_weight() show targets
    ↓
User taps Save → core.save_entry() writes to JSON
    ↓
User taps Export → core.export_result() writes CSV to user_data_dir
```

## Install (APK from Releases)

1. Go to [Releases](../../releases)
2. Download `fitindex-1.0.0-debug.apk`
3. On your phone: enable "Install unknown apps" for your file manager
4. Tap the APK and install

Or via ADB:
```bash
adb install fitindex-1.0.0-debug.apk
```

## Run from Source

```bash
git clone https://github.com/YOUR_USERNAME/fitindex.git
cd fitindex
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS/Linux
pip install kivy
python main.py
```

## Run Tests

```bash
python -m unittest tests.test_core -v
# 63 tests, all passing
```

## Project Structure

```
main.py                  app entry point
app/
  __init__.py             package marker
  core.py                 BMI algorithms, categories, history, CSV export
  ui.py                   Kivy screens (Splash, Input, Result, History)
  theme.py                colors, fonts, sizes
assets/
  icon.png                512x512 app icon
  presentation.png        1024x512 presplash image
tests/
  test_core.py            63 unit tests
generate_assets.py        PNG generator (numpy + stdlib)
requirements.txt          kivy
buildozer.spec            Android build config
.github/workflows/
  tests.yml               CI: runs tests on push
```

## Build Android APK

### Prerequisites (Linux / WSL2 / Google Colab)

```bash
sudo apt update && sudo apt install -y \
  git zip unzip openjdk-17-jdk python3-pip \
  autoconf libtool pkg-config \
  zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 \
  cmake libffi-dev libssl-dev
pip install --user buildozer cython
```

### Build debug APK

```bash
buildozer android debug
# → bin/fitindex-1.0.0-debug.apk
```

### Build signed release

```bash
keytool -genkey -v -keystore fitindex.keystore \
  -alias fitindex -keyalg RSA -keysize 2048 -validity 10000
buildozer android release
# → bin/fitindex-1.0.0-release.apk
```

> Never commit the `.keystore` file — it is in `.gitignore`.

### 5 Common Build Errors

| Error | Fix |
|-------|-----|
| `Java JDK not found` | `sudo apt install openjdk-17-jdk` |
| `ndk-build not found` | `rm -rf ~/.buildozer/android/platform/android-ndk-*` |
| `failed to compile kivy` | `pip install --user "cython<3.0"` |
| `AAPT: resource not found` | `python generate_assets.py` |
| `SDK license not accepted` | `yes \| sdkmanager --licenses` |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| UI Framework | Kivy (cross-platform, SDL2-based) |
| Android Build | Buildozer + python-for-android |
| Data | JSON (history), CSV (export) |
| Testing | unittest (63 tests) |
| CI | GitHub Actions (Python 3.10/3.11/3.12) |
| License | MIT |

## Roadmap

- [ ] Multiple unit systems (lb/ft-in toggle)
- [ ] BMI trend chart (drawn with Kivy canvas)
- [ ] Age and gender factors
- [ ] Material Design 3 theming
- [ ] Play Store listing

## License

MIT — see [LICENSE](LICENSE).
