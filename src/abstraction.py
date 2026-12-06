"""Temporal abstraction: event locations -> pitch zones -> symbols and symbolic time intervals.

Pitch coordinates follow StatsBomb: x in [0, 120] (towards the opponent's goal), y in [0, 80].
Three abstraction methods are compared in the project:
  * knowledge-based grid (thirds x channels)  - implemented here
  * equal-width discretization (EWD)          - implemented here
  * Persist (Moerchen & Ultsch, KDD 2005)     - TODO
"""
import numpy as np

PITCH_X, PITCH_Y = 120.0, 80.0


def knowledge_zone(location) -> str:
    """Defensive / middle / final third x left / centre / right channel."""
    if location is None or (isinstance(location, float) and np.isnan(location)):
        return "na"
    x, y = location[0], location[1]
    third = "def" if x < 40 else ("mid" if x < 80 else "final")
    channel = "left" if y < 80 / 3 else ("centre" if y < 2 * 80 / 3 else "right")
    return f"{third}_{channel}"


def ewd_zone(location, n_x: int = 4, n_y: int = 3) -> str:
    """Equal-width grid with n_x columns along the pitch and n_y rows across it."""
    if location is None or (isinstance(location, float) and np.isnan(location)):
        return "na"
    x, y = location[0], location[1]
    col = min(int(x / (PITCH_X / n_x)), n_x - 1)
    row = min(int(y / (PITCH_Y / n_y)), n_y - 1)
    return f"x{col}y{row}"


def clean(event_type: str) -> str:
    """'Ball Receipt*' -> 'BallReceipt'."""
    return event_type.replace(" ", "").replace("*", "")


def to_symbols(events, zone_fn=knowledge_zone) -> list:
    """Each event becomes a 'Type_zone' symbol, e.g. 'Carry_final_left'."""
    return [f"{clean(e['type'])}_{zone_fn(e['location'])}" for e in events]


def to_intervals(events, zone_fn=knowledge_zone, duration_types=("Carry", "Pressure", "Dribble")) -> list:
    """Symbolic time intervals (symbol, start, end):
    - events with a duration (carries, pressures, dribbles)
    - maximal runs of consecutive events in the same zone ('in_<zone>')
    """
    intervals = []
    for e in events:
        if e["type"] in duration_types and e.get("duration") and not np.isnan(e["duration"]):
            intervals.append((f"{clean(e['type'])}_{zone_fn(e['location'])}", e["t"], e["t"] + e["duration"]))

    run_zone, run_start, prev_t = None, None, None
    for e in events:
        zone = zone_fn(e["location"])
        if zone != run_zone:
            if run_zone is not None:
                intervals.append((f"in_{run_zone}", run_start, prev_t))
            run_zone, run_start = zone, e["t"]
        prev_t = e["t"]
    if run_zone is not None:
        intervals.append((f"in_{run_zone}", run_start, prev_t))

    return sorted(intervals, key=lambda iv: (iv[1], iv[2], iv[0]))
