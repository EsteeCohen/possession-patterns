"""Turn raw StatsBomb events into labelled possessions.

One possession = one instance. Label = 1 if the possession ends in a shot.
Following Decroos et al. (KDD 2018), possessions with fewer than three events are dropped.
The shot event (and anything after it) is removed from the input to avoid label leakage.
"""
import ast
from pathlib import Path

import pandas as pd

# Event types that are not part of open play
NON_PLAY = {
    "Starting XI", "Half Start", "Half End", "Tactical Shift",
    "Substitution", "Referee Ball-Drop",
}
MIN_EVENTS = 3


def load_events(path: Path) -> pd.DataFrame:
    """Load cached events and parse the location column back into [x, y] lists."""
    events = pd.read_parquet(path)
    events["location"] = events["location"].apply(
        lambda v: ast.literal_eval(v) if isinstance(v, str) else v
    )
    events["t"] = pd.to_timedelta(events["timestamp"]).dt.total_seconds()
    return events


def build_possessions(events: pd.DataFrame) -> pd.DataFrame:
    """Return one row per possession with its event sequence and shot label."""
    events = events[~events["type"].isin(NON_PLAY)]
    rows = []
    for (match_id, period, poss), group in events.groupby(["match_id", "period", "possession"], sort=False):
        group = group.sort_values("index")
        if len(group) < MIN_EVENTS:
            continue
        is_shot = group["type"].eq("Shot")
        label = int(is_shot.any())
        n_raw = len(group)
        dur_raw = group["t"].max() - group["t"].min()
        # Keep only what happened BEFORE the first shot (no leakage)
        if label:
            group = group.loc[: is_shot.idxmax()].iloc[:-1]
        rows.append({
            "match_id": match_id,
            "period": period,
            "possession": poss,
            "team": group["possession_team"].iloc[0] if len(group) else None,
            "n_events_raw": n_raw,             # full possession (as in the proposal)
            "duration_raw_s": dur_raw,
            "n_events": len(group),            # model input: before the shot
            "duration_s": group["t"].max() - group["t"].min() if len(group) else 0.0,
            "events": group[["type", "t", "duration", "location", "under_pressure"]].to_dict("records"),
            "label": label,
        })
    return pd.DataFrame(rows)


def summary(possessions: pd.DataFrame) -> dict:
    """Basic dataset statistics (as reported in the proposal)."""
    return {
        "matches": possessions["match_id"].nunique(),
        "possessions": len(possessions),
        "shot_rate": round(possessions["label"].mean(), 3),
        "median_events": possessions["n_events_raw"].median(),
        "median_duration_s": round(possessions["duration_raw_s"].median(), 1),
    }
