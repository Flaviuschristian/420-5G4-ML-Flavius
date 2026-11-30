# AGENTS.md

Scope: the C++ project in `agent/` (a personal library manager CLI named `bibliotheque`) and the Python GUI test app in `agent/gui/`.
The other top-level dirs (`apprentissage/`, `analyse_image/`) are separate notebooks; ignore them for this work.

## Build
Build from inside `agent/` — `CMakeLists.txt` globs `*.cpp` in that directory:
```
cd agent && mkdir -p build && cd build && cmake .. && make
```
- Binary: `agent/build/bibliotheque`
- Run with fixture data: `./bibliotheque -d ../data` (also accepts `--data-dir <dir>`)
- Must stay warning-clean: C++17, `-Wall -Wextra -Wpedantic`.
- No tests, lint, or formatter are configured; the build is the verification step.

## Data formats (`agent/data/`)
- `books.txt`: `title|author|isbn|available(0/1)|borrowerId`
- `users.txt`: `name|userId|isbn1,isbn2`

## Layout / conventions
- `main.cpp` — CLI menu and arg parsing; `library.*` — in-memory `Book`/`User` management; `filemanager.*` — load/save; `book.*`, `user.*` — entities.
- `gui/` — minimal CustomTkinter test app, independent from the C++ build.
- Devcontainer lives in `agent/.devcontainer` (not repo root).
- `agent/build/` is generated and gitignored.

## Python GUI (`gui/`)
Minimal CustomTkinter app. Use its own Linux venv; never the repo-root `.venv/` (Windows, unusable here).
```
cd agent/gui
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```
- `requirements.txt` is the source of truth; `gui/.venv/` is gitignored.
- No display is available in a plain headless shell. Start the virtual display (Xvfb `:99` + noVNC) first:
  ```
  bash agent/gui/display.sh
  ```
  Then run the app with `DISPLAY=:99 .venv/bin/python app.py` and open `http://localhost:6080/vnc.html` (VS Code forwards port 6080).
- Display packages (`xvfb`, `x11vnc`, `novnc`, `websockify`, `openbox`, `x11-utils`, `scrot`) are in `agent/.devcontainer/Dockerfile`.
- Headless checks without a display: `.venv/bin/python -m py_compile app.py` and `.venv/bin/python -c "import customtkinter"`.

## Gotcha
Working-tree files are CRLF while HEAD is LF, so `git diff` currently shows every tracked file as modified. Do not stage this line-ending churn.
