# AGENTS.md

Scope: the C++ project in `agent/` (a personal library manager CLI named `bibliotheque`).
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
- Devcontainer lives in `agent/.devcontainer` (not repo root).
- `agent/build/` is generated and gitignored.

## Gotcha
Working-tree files are CRLF while HEAD is LF, so `git diff` currently shows every tracked file as modified. Do not stage this line-ending churn.
