"""Start Flappy Bird with optional webcam and sound settings."""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Play Flappy Bird with hand gestures.")
    parser.add_argument(
        "--camera", type=int, default=0, help="webcam index (default: 0)"
    )
    parser.add_argument(
        "--no-camera", action="store_true", help="play with the keyboard only"
    )
    parser.add_argument("--no-sound", action="store_true", help="disable sound effects")
    args = parser.parse_args()
    if args.camera < 0:
        parser.error("--camera must be zero or greater")
    if not (3, 10) <= sys.version_info[:2] < (3, 13):
        print(
            "Please run this project with Python 3.10, 3.11, or 3.12.", file=sys.stderr
        )
        return 1

    try:
        import pygame

        from game import FlappyBirdGame

        game = FlappyBirdGame(
            camera_index=args.camera,
            use_camera=not args.no_camera,
            use_sound=not args.no_sound,
        )
        game.run()
    except ImportError as error:
        print(
            f"Missing dependency: {error}.\n"
            "Install the project dependencies with: python -m pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1
    except KeyboardInterrupt:
        return 0
    except (OSError, RuntimeError, ValueError, pygame.error) as error:
        print(f"Unable to start Flappy Bird: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
