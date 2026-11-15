# Hand-Gesture-Controlled Flappy Bird

A Python Flappy Bird game controlled with hand gestures captured by a webcam. OpenCV captures camera frames, MediaPipe tracks hand landmarks, and Pygame renders the game and plays sound effects.

**Project period:** March 2024.

## Features

- Control the bird by pinching and releasing your thumb and index finger.
- Separate pinch and release thresholds trigger one flap per completed gesture.
- Gravity-based movement, randomized pipes, and collision detection.
- Survival-time scoring, a high score for the current session, and sound effects.
- Keyboard controls for flapping and restarting after game over.

## Stack

- **Language:** Python
- **Libraries:** OpenCV, MediaPipe, Pygame, NumPy (used by the additional hand-tracking demo)

## Setup

Use Python 3.10, 3.11, or 3.12 and a working webcam. The dependency versions retain the MediaPipe Solutions API used by this project.

```bash
git clone https://github.com/nnganh-205/FlappyBird.git
cd FlappyBird
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install dependencies and start the game from the repository folder so its relative asset paths resolve correctly:

```bash
python -m pip install -r requirements.txt
python game.py
```

On systems where Python is named `python3`, use `python3 -m venv .venv` to create the environment.

## Controls

| Input | Action |
| --- | --- |
| Pinch thumb and index finger, then spread them apart | Flap |
| Space | Flap; restart after game over |
| Close the game window | Quit |

The game arms a flap when the fingertip distance drops below 40 pixels and triggers it when the distance exceeds 80 pixels. Keep one hand visible to the webcam. These pixel-based thresholds can require adjustment for a different camera or hand distance.

The game uses camera index `0`. If another camera is needed, update `cv2.VideoCapture(0)` in `game.py`. Allow camera access in your operating system settings before running.

## Project files

- `game.py`: Flappy Bird gameplay and gesture-based controls.
- `HandTrackingModule.py`: MediaPipe hand detection, landmark extraction, finger states, and fingertip distances.
- `main.py`: Standalone mirrored webcam preview using camera index `1`.
- `VolumeHandControl.py`: Standalone hand-tracking and finger-state demo.
- `VolumeHandControlAdvance.py`: Experimental gesture-controlled volume visualizer; it displays a simulated level and does not change system volume.
- `backgroud/`: Game sprites and backgrounds.
- `sound/`: Game sound effects.
- `04B_19.TTF`: Game font.
