"""Reproduce the dataset statistics and the first exploration figure.

Usage:
    python -m src.download_data --competition 43 --season 106
    python -m src.explore --competition 43 --season 106
"""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt

from src.abstraction import knowledge_zone
from src.possessions import build_possessions, load_events, summary

ROOT = Path(__file__).resolve().parents[1]


def main(competition_id: int, season_id: int) -> None:
    events = load_events(ROOT / "data" / f"events_{competition_id}_{season_id}.parquet")
    poss = build_possessions(events)
    print(summary(poss))

    # Shot rate by the zone where the possession STARTS
    poss["start_zone"] = poss["events"].apply(lambda ev: knowledge_zone(ev[0]["location"]) if ev else "na")
    rate = poss[poss.start_zone != "na"].groupby("start_zone")["label"].agg(["mean", "size"])
    order = [f"{t}_{c}" for t in ("def", "mid", "final") for c in ("left", "centre", "right")]
    rate = rate.reindex(order)

    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(range(len(rate)), rate["mean"] * 100, color="#2f6f9f")
    ax.set_xticks(range(len(rate)))
    ax.set_xticklabels([z.replace("_", "\n") for z in rate.index], fontsize=8)
    ax.set_ylabel("Possessions ending in a shot (%)")
    ax.set_title("Where a possession starts matters: shot rate by starting zone (World Cup 2022)", fontsize=10)
    for i, (m, n) in enumerate(zip(rate["mean"], rate["size"])):
        ax.text(i, m * 100 + 0.4, f"{m*100:.0f}%", ha="center", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    out = ROOT / "results" / "figures" / "shot_rate_by_start_zone.png"
    fig.savefig(out, dpi=160)
    print(f"Saved {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--competition", type=int, default=43)
    parser.add_argument("--season", type=int, default=106)
    args = parser.parse_args()
    main(args.competition, args.season)
