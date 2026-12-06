"""Download StatsBomb Open Data events for a competition and cache them locally.

Usage:
    python -m src.download_data --competition 43 --season 106   # FIFA World Cup 2022
    python -m src.download_data --competition 55 --season 282   # UEFA Euro 2024

Data source: StatsBomb Open Data (https://github.com/statsbomb/open-data).
"""
import argparse
import warnings
from pathlib import Path

import pandas as pd
from statsbombpy import sb

warnings.filterwarnings("ignore", module="statsbombpy")

DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def download(competition_id: int, season_id: int, out_dir: Path = DATA_DIR) -> Path:
    """Fetch all events of one competition-season and save them as a single parquet file."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"events_{competition_id}_{season_id}.parquet"
    if out_file.exists():
        print(f"Already cached: {out_file}")
        return out_file

    matches = sb.matches(competition_id=competition_id, season_id=season_id)
    frames = []
    for i, match_id in enumerate(matches.match_id, 1):
        events = sb.events(match_id=match_id)
        events["match_id"] = match_id
        frames.append(events)
        print(f"[{i}/{len(matches)}] match {match_id}: {len(events)} events")

    all_events = pd.concat(frames, ignore_index=True)
    # Nested columns (lists/dicts) are stored as strings so parquet can save them;
    # location columns are kept as lists via object -> str and parsed back on load.
    for col in all_events.columns:
        if all_events[col].dtype == object:
            all_events[col] = all_events[col].apply(lambda v: repr(v) if isinstance(v, (list, dict)) else v)
    all_events.to_parquet(out_file, index=False)
    print(f"Saved {len(all_events):,} events from {len(matches)} matches to {out_file}")
    return out_file


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--competition", type=int, default=43)
    parser.add_argument("--season", type=int, default=106)
    args = parser.parse_args()
    download(args.competition, args.season)
