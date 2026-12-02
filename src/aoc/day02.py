import sys

from aoc.utils import read_input

# Position of each color in the repeating r-o-y-g-b-v cycle.
WAYPOINTS: dict[str, int] = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}


def next_waypoint_distance(
    current_wp: str,
    next_wp: str,
) -> int:
    """Distance to reach the next waypoint color in the program

    Args:
        current_wp (str): Current waypoint color
        next_wp (str): Next waypoint color in the program

    Returns:
        int: Steps forward to the next waypoint of that color, from 1 to 6.
    """
    next_wp_idx = WAYPOINTS[next_wp]
    current_wp_idx = WAYPOINTS[current_wp]
    # Target is later in the current cycle: just the gap.
    if next_wp_idx > current_wp_idx:
        return next_wp_idx - current_wp_idx
    # Target is earlier or the same color: wrap into the next cycle
    # (same color gives a full cycle of 6, never 0).
    else:
        return len(WAYPOINTS) - current_wp_idx + next_wp_idx


def part1(data: str) -> int:
    """Total distance traveled by following every color in the program."""
    current_waypoint = "r"  # The robot always starts on a red waypoint.
    total_distance = 0
    for next_waypoint in data.strip():
        total_distance += next_waypoint_distance(current_waypoint, next_waypoint)
        current_waypoint = next_waypoint

    return total_distance


def part2(data: str) -> int:
    """Total distance after rearranging the program so every move is the longest.

    The greedy choice is always "same color again" (6), then the color just
    behind the current one. Sorting by distance from red, descending, gives
    exactly that order: r, v, b, g, y, o.
    """
    current_waypoint = "r"
    distances = {
        w: next_waypoint_distance(current_waypoint, w) for w, _ in WAYPOINTS.items()
    }
    program_sorted = sorted(data.strip(), key=distances.get, reverse=True)
    total_distance = 0
    for next_waypoint in program_sorted:
        total_distance += next_waypoint_distance(current_waypoint, next_waypoint)
        current_waypoint = next_waypoint

    return total_distance


if __name__ == "__main__":
    data = read_input(2)
    if sys.argv[1:] == ["1"]:
        print(part1(data))
    elif sys.argv[1:] == ["2"]:
        print(part2(data))
    else:
        print("Part 1:", part1(data))
        print("Part 2:", part2(data))
