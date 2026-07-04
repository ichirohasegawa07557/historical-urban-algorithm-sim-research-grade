import argparse
from historical_urban_sim.cli import main
from historical_urban_sim.animation import save_historical_city_animation

parser = argparse.ArgumentParser(description="Run one historical city model and generate a GIF animation.")
parser.add_argument("--era", default="ancient_greek_polis")
parser.add_argument("--years", type=int, default=20)
parser.add_argument("--population", type=int, default=260)
parser.add_argument("--out", default="results_one_animation")
args = parser.parse_args()

main(["--era", args.era, "--years", str(args.years), "--population", str(args.population), "--out", args.out])
output = save_historical_city_animation(args.era, f"{args.out}/{args.era}/metrics.csv", f"{args.out}/{args.era}/historical_city_animation.gif")
print(f"animation={output}")
