# AGENTS.md

Scope: the C++ project in `agent/` (a personal library manager CLI named `bibliotheque`) and the CustomTkinter GUI app in `agent/gui/` that drives the `bibliotheque_py` module.
The other top-level dirs (`apprentissage/`, `analyse_image/`) are separate notebooks; ignore them for this work.

## Build
Build from inside `agent/` — `CMakeLists.txt` defines an explicit core source list (`book.cpp`, `user.cpp`, `library.cpp`, `filemanager.cpp`) shared by the CLI and the pybind11 module:
```
cd agent && mkdir -p build && cd build
cmake .. -DPython_EXECUTABLE=../gui/.venv/bin/python
make
```
- Binary: `agent/build/bibliotheque`
- Python module: `agent/build/bibliotheque_py.cpython-313-x86_64-linux-gnu.so`
- Run with fixture data: `./bibliotheque -d ../data` (also accepts `--data-dir <dir>`)
- Must stay warning-clean: C++17, `-Wall -Wextra -Wpedantic`.
- Requires `pybind11` installed in `gui/.venv` (`gui/.venv/bin/pip install pybind11`).
- No tests, lint, or formatter are configured; the build is the verification step.

### Python bindings (pybind11)
- `bindings.cpp` exposes `Book`, `User`, `Library`, `FileManager` as the `bibliotheque_py` module.
- `Library::display*` methods are intentionally not exposed.
- Returned raw pointers (`findBookByISBN`, `getAllBooks`, `getAllUsers`, etc.) use `reference_internal`, so their lifetime is tied to the owning `Library`.
- Headless smoke test:
  ```
  cd agent && ./gui/.venv/bin/python - <<'PY'
  import sys; sys.path.insert(0, "build")
  import bibliotheque_py as b
  lib = b.Library(); lib.addBook(b.Book("T", "A", "1")); lib.addUser(b.User("Alice", "u1"))
  assert lib.checkOutBook("1", "u1"); assert lib.returnBook("1")
  print("OK")
  PY
  ```

## Data formats (`agent/data/`)
- `books.txt`: `title|author|isbn|available(0/1)|borrowerId`
- `users.txt`: `name|userId|isbn1,isbn2`

## Layout / conventions
- `main.cpp` — CLI menu and arg parsing; `library.*` — in-memory `Book`/`User` management; `filemanager.*` — load/save; `book.*`, `user.*` — entities.
- `bindings.cpp` — pybind11 bindings for the `bibliotheque_py` module.
- `gui/app.py` — CustomTkinter GUI wired to the `bibliotheque_py` module (books, users, borrow/return, save/reload). The module is still built against `gui/.venv`'s Python.
- Devcontainer lives in `agent/.devcontainer` (not repo root).
- `agent/build/` is generated and gitignored.

## Python GUI (`gui/`)
CustomTkinter app (`app.py`) that uses `bibliotheque_py` for all logic. Use its own Linux venv; never the repo-root `.venv/` (Windows, unusable here).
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

### GUI ↔ `bibliotheque_py` wiring
- `app.py` prepends `agent/build/` to `sys.path` (resolved from `Path(__file__)`) before `import bibliotheque_py as bp`; a failed import is caught and surfaced in the status bar instead of crashing.
- Data files are `agent/data/books.txt` / `users.txt`, loaded at startup through `FileManager(...).loadLibraryData(library)` when both exist; `Sauvegarder` calls `saveLibraryData`. `Recharger` rebuilds a fresh `Library` before loading to avoid duplicates.
- Keep exactly one `Library` alive for the app lifetime and copy wrapper fields (`getTitle()`, `getISBN()`, …) into plain Python values when rendering — returned `Book`/`User` pointers are `reference_internal` and dangle if the owning `Library` is dropped.
- Borrow uses the `ID utilisateur` entry, then `library.checkOutBook(isbn, userId)`; return uses `library.returnBook(isbn)`. Both return `False` on failure, which the status bar reports.
- UI: `CTkTabview` with `Livres` / `Utilisateurs` tabs, each backed by a `CTkScrollableFrame`; `refresh_books()` / `refresh_users()` clear and rebuild rows, `refresh_all()` also updates the stats label.
- Display smoke test (after `bash gui/display.sh`): `DISPLAY=:99 .venv/bin/python app.py`; a headless functional check can instantiate `LibraryApp`, call `update_idletasks()`, assert the stats label, then `destroy()`.

## Gotcha
Working-tree files are CRLF while HEAD is LF, so `git diff` currently shows every tracked file as modified. Do not stage this line-ending churn.
