# ⏻ Shutdown Timer

A lightweight Windows 11 shutdown scheduler with a clean dark GUI. Set hours and minutes, hit Start — your PC will shut down automatically when the timer runs out.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows%2011-0078D4?logo=windows&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- **Hours + Minutes input** — combined automatically
- **Live countdown** — HH:MM:SS display with colour warnings at 60s and 10s
- **Progress bar** — visual fill as time elapses
- **Cancel anytime** — aborts the scheduled OS shutdown instantly
- **No dependencies** — pure Python stdlib (`tkinter`, `subprocess`, `threading`)
- **Single `.exe`** — build once, run anywhere on Windows, no Python needed

## Screenshot

![App screenshot](app_screenshot.png)

---

## Quick Start

### Option A — Run from source (Python required)

```bat
python shutdown_timer.py
```

### Option B — Build a standalone `.exe`

1. Download or clone this repo
2. Put `shutdown_timer.py` and `build.bat` in the same folder
3. Double-click **`build.bat`**

The script will:
- Check if Python is installed
- Offer to install it automatically (via `winget` or direct download) if not
- Install PyInstaller
- Build `dist\ShutdownTimer.exe`

The resulting `.exe` is fully self-contained — no Python needed to run it.

---

## Requirements

| To build | To run the `.exe` |
|---|---|
| Windows 10 / 11 | Windows 10 / 11 |
| Python 3.8+ | Nothing extra |
| Internet (first build only) | — |

---

## How It Works

The GUI collects hours and minutes, converts them to total seconds, and calls:

```
shutdown /s /t <seconds>
```

The OS handles the actual shutdown countdown. The app runs its own parallel countdown for the display. Cancelling calls `shutdown /a` to abort.

---

## Project Structure

```
shutdown-timer/
├── shutdown_timer.py   # Main application
├── build.bat           # One-click build script (auto-installs Python if needed)
├── .gitignore          # Ignores build artifacts
├── LICENSE             # MIT License
└── README.md           # This file
```

---

## Contributing

Pull requests are welcome. Some ideas for contributions:

- [ ] System tray icon / minimize to tray
- [ ] Restart / sleep / hibernate modes
- [ ] Preset quick-timers (15 min, 30 min, 1 hr)
- [ ] Sound alert before shutdown
- [ ] Windows startup option

Please open an issue first to discuss major changes.

---

## License

MIT — see [LICENSE](LICENSE) for details.
