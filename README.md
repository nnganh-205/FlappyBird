# Hand-Gesture-Controlled Flappy Bird

A Python Flappy Bird game controlled with a webcam. OpenCV captures camera frames, MediaPipe tracks hand landmarks, and Pygame handles gameplay, graphics, and sound.

**Project period:** March 2024.

## Features

- Pinch and release your thumb and index finger to start, flap, or restart.
- Separate pinch and release thresholds prevent repeated inputs from a held gesture.
- Animated bird, randomized pipes, gravity, and collision detection.
- Survival-time score, session high score, and sound effects.
- Keyboard controls when a camera is unavailable.

## Requirements

- Python **3.10, 3.11, or 3.12**. Python 3.13+ is not supported by the pinned MediaPipe version.
- OpenCV, MediaPipe, and Pygame, installed using `requirements.txt`.
- A webcam for gesture controls. The game can also run without one.

## Installation

```bash
git clone https://github.com/nnganh-205/FlappyBird.git
cd FlappyBird
```

Create a virtual environment with a supported Python version. For example:

```bash
# macOS / Linux
python3.11 -m venv .venv
source .venv/bin/activate

# Windows PowerShell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

The pinned MediaPipe version includes the Solutions API used by this project. OpenCV is provided by `opencv-contrib-python`; a separate `opencv-python` installation is unnecessary.

On Apple Silicon, `pip check` may report a platform mismatch for MediaPipe 0.10.21 because its macOS wheel contains incorrect internal architecture tags. The installed binary includes ARM64 support, and frame processing has been verified on Python 3.11. This warning is separate from a failure to import or run MediaPipe.

## Run

```bash
python main.py
```

Optional modes:

```bash
python main.py --camera 1      # Select a different webcam
python main.py --no-camera     # Play using the keyboard
python main.py --no-sound      # Disable sound effects
python main.py --help          # Show available options
```

Assets are located relative to the project files, so the game also works when `main.py` is launched from another working directory or an IDE.

## Controls

| Input | Action |
| --- | --- |
| Pinch thumb and index finger, then release | Start, flap, or restart after game over |
| Space | Start, flap, or restart after game over |
| Esc / Q / close window | Quit |

The game waits for your first input before starting. For hand controls, keep one hand visible to the webcam. A pinch below 40 pixels arms the gesture; opening beyond 80 pixels triggers one flap. Losing sight of the hand resets the pending gesture.

The status bar shows whether a hand is detected. If the webcam cannot open or stops supplying frames, keyboard controls remain available. On macOS or Windows, allow camera access for your terminal or IDE in system settings.

## Project structure

```text
FlappyBird/
├── main.py                 # Entry point and launch options
├── game.py                 # Gameplay, rendering, and audio
├── hand_tracking.py        # Hand tracking and pinch/release detection
├── requirements.txt
├── README.md
└── assets/
    ├── fonts/game_font.ttf
    ├── images/             # Background, bird frames, pipes, and screens
    └── sounds/             # Flap, collision, and score sounds
```

The high score lasts for the current game session. The score measures survival time rather than the number of pipes passed.
