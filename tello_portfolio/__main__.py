"""Offline-only command-line entry point."""
import argparse
from pathlib import Path
from .replay import write_report


def main():
    parser = argparse.ArgumentParser(description="Tello experiment offline replay (no drone connection).")
    parser.add_argument("demo",choices=("replay","vision"),help="Telemetry replay or optional image replay.")
    parser.add_argument("--output",type=Path,default=Path("outputs"),help="Output directory")
    args = parser.parse_args()
    if args.demo == "replay":
        write_report(args.output)
    else:
        try:
            from .vision_replay import demo
        except ModuleNotFoundError as e:
            if e.name == "cv2":
                parser.error("OpenCV is required for vision: pip install -r requirements-vision.txt")
            raise
        demo(args.output)


if __name__ == "__main__":
    main()
