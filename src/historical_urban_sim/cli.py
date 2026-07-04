from __future__ import annotations

import argparse
import json
from pathlib import Path

from .eras import list_presets
from .simulator import HistoricalUrbanSimulator
from .animation import save_historical_city_animation


def build_parser():
    parser = argparse.ArgumentParser(description="Historical urban algorithm simulator")
    parser.add_argument("--era", choices=list_presets() + ["all"], default="all")
    parser.add_argument("--years", type=int, default=80)
    parser.add_argument("--population", type=int, default=None)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=str, default="results")
    parser.add_argument("--animate", action="store_true", help="generate an urban-life-style GIF animation for each simulated era")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    out_root = Path(args.out)
    eras = list_presets() if args.era == "all" else [args.era]
    summaries = []
    for era in eras:
        output_dir = out_root / era
        sim = HistoricalUrbanSimulator(era, years=args.years, population=args.population, seed=args.seed, output_dir=output_dir)
        summary = sim.run()
        if args.animate:
            save_historical_city_animation(era, output_dir / "metrics.csv", output_dir / "historical_city_animation.gif", max_frames=30, max_agents=160, seed=args.seed)
        summaries.append(summary)
        print(f"{era}: final_population={summary['final_population']} events={summary['event_count']} output={output_dir}")
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "all_summaries.json").write_text(json.dumps(summaries, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
