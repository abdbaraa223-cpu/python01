import sys
import math
import random
import time

SEASONS = {
    "winter": (-2.0, 7.0),
    "spring": (7.5, 16.0),
    "summer": (22.0, 34.0),
    "autumn": (8.0, 19.0)
}

def main():
    if len(sys.argv) != 2:
        print("Usage: python environment.py <season>", file=sys.stderr)
        sys.exit(1)

    season = sys.argv[1].lower()

    if season not in SEASONS:
        print("Error: choose winter, spring, summer, or autumn.",
              file=sys.stderr)
        sys.exit(1)

    minimum, maximum = SEASONS[season]

    for i in range(48):
        progress = (1 - math.cos(2 * math.pi * i / 48)) / 2
        temperature = minimum + (maximum - minimum) * progress
        temperature += random.uniform(-0.3, 0.3)

        print(f"{temperature:.2f}", flush=True)
        time.sleep(1)

if __name__ == "__main__":
    main()
