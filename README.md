# Snake

A classic **Snake** game for the desktop: move around a grid, eat food to grow and score points, avoid walls and your own tail. You get **three lives** per run; when they are gone, your final score is saved to a local leaderboard.

## Tech stack

- **Python 3** (3.10+ recommended)
- **Pygame** — window, rendering, input, game loop
- **`venv`** — isolated dependencies
- **JSON** (`highscores.json`) — top 10 scores with timestamps (UTC ISO-8601)

## Game mechanics

- **Grid**: discrete playfield (30×20 cells); the snake moves on a fixed time step (ticks), not per keypress.
- **Controls**: **Arrow keys** or **WASD**. You cannot turn 180° in one tick (queued turn prevents instant self-collision from opposite direction).
- **Food**: spawns on a random empty cell. Eating it grows the snake by one segment and adds **10 points**.
- **Lives**: hitting a **wall** or **yourself** costs **one life**. The snake and food **reset**; your **score is kept** until all lives are lost.
- **Game over**: at **0 lives**, the run ends. The score is written to `highscores.json` (merged with previous runs, best 10 kept). **Enter** starts a new game; **Esc** quits.

## Setup and run

From the project directory:

### 1. Create the virtual environment and install dependencies

**Option A — helper script (Linux / macOS):**

```bash
./setup-venv.sh
```

**Option B — manual:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On some Debian/Ubuntu systems, if `python3 -m venv` fails with *ensurepip is not available*, install the venv package first, for example:

```bash
sudo apt install python3-venv
```

### 2. Activate the virtual environment

```bash
source .venv/bin/activate
```

Your shell prompt will usually show `(.venv)`.

### 3. Run the game

```bash
python main.py
```

### 4. Deactivate the virtual environment

When you are done working in the project:

```bash
deactivate
```

---

`highscores.json` is created automatically after your first game over and is listed in `.gitignore` so it is not committed by default.
