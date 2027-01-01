import sys

HEATING_RATE = 0.5
COOLING_RATE = 0.5
NATURAL_RATE = 0.25

def main():
    if len(sys.argv) != 3:
        print("Usage: python expert_system.py <min_temp> <max_temp>",
              file=sys.stderr)
        sys.exit(1)

    try:
        min_temp = float(sys.argv[1])
        max_temp = float(sys.argv[2])
    except ValueError:
        print("Error: thresholds must be numbers.", file=sys.stderr)
        sys.exit(1)

    if min_temp >= max_temp:
        print("Error: minimum temperature must be lower than maximum.",
              file=sys.stderr)
        sys.exit(1)

    indoor_temp = None

    try:
        for line in sys.stdin:
            try:
                outside_temp = float(line.strip())
            except ValueError:
                continue

            if indoor_temp is None:
                indoor_temp = outside_temp

            if indoor_temp < min_temp:
                action = "heating"
                indoor_temp += HEATING_RATE

            elif indoor_temp > max_temp:
                action = "cooling"
                indoor_temp -= COOLING_RATE

            else:
                action = "nothing"

                if indoor_temp < outside_temp:
                    indoor_temp = min(
                        indoor_temp + NATURAL_RATE, outside_temp
                    )
                elif indoor_temp > outside_temp:
                    indoor_temp = max(
                        indoor_temp - NATURAL_RATE, outside_temp
                    )

            print(
                f"{outside_temp:.2f} - {action} - {indoor_temp:.2f}",
                flush=True
            )

    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
