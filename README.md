# Floor Zero

Floor Zero is a top-down horror game built with Python and Pygame. Explore a procedurally arranged hotel floor, find the brass key, restore power at the breaker, and reach the elevator while avoiding the enemies.

## Requirements

- Python 3.12 or newer
- Internet access for the first Pygbag browser build, which downloads its WebAssembly runtime

Install the project dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Run on Desktop

```powershell
py main.py
```

## Run in a Browser

Start Pygbag's local build server from the project directory:

```powershell
py -m pygbag --port 8000 .
```

Then open `http://localhost:8000` in a browser. To build the browser package without starting the server:

```powershell
py -m pygbag --build --title "FLOOR ZERO" .
```

The generated browser files are written to `build/web/`. That directory is generated and is not committed.

## Controls

- `W`, `A`, `S`, `D`: move
- `Shift`: sprint
- `F`: toggle the flashlight
- `E`: interact
- `Esc`: pause or resume
- While the breaker puzzle is active, enter its displayed sequence with `W`, `A`, `S`, and `D`.

The flashlight is important: with it off, visibility is limited to the area close to the player. Its battery recharges while switched off.

## Project Files

| File or folder | Purpose |
| --- | --- |
| `README.md` | Project overview, setup instructions, controls, and descriptions of the repository files. |
| `.gitignore` | Excludes Python caches, virtual environments, package metadata, and generated Pygbag builds from Git. |
| `main.py` | Application entry point. Starts the asynchronous game loop required by Pygbag. |
| `game.py` | Main game controller: initializes Pygame, handles input and game states, updates gameplay, and draws menus, the HUD, and overlays. |
| `map.py` | Generates hotel floors, rooms, doors, obstacles, keys, breaker and elevator; handles the breaker sequence and draws the map. |
| `player.py` | Implements player movement, sprint stamina, health, key interactions, flashlight battery, and flashlight lighting. |
| `enemy.py` | Implements enemy patrol, pursuit, search, attacks, and floor enemy placement. |
| `settings.py` | Shared screen dimensions, tile and grid sizes, player speeds, and color constants. |
| `requirements.txt` | Lists Pygame Community Edition and the pinned Pygbag browser-build dependency. |
| `assets/.gitkeep` | Keeps the currently empty `assets/` directory in Git for future game assets. |
| `sounds/.gitkeep` | Keeps the currently empty `sounds/` directory in Git for future audio files. |

`__pycache__/`, `.pyc` files, virtual environments, and `build/` are local/generated files and are intentionally excluded from the repository.
