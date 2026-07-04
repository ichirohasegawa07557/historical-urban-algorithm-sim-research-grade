from historical_urban_sim.cli import main
from historical_urban_sim.report import generate_html_report
from historical_urban_sim.animation import generate_animations_for_results

if __name__ == "__main__":
    main(["--era", "all", "--years", "8", "--population", "220", "--out", "results_animated"])
    outputs = generate_animations_for_results("results_animated", max_frames=24, max_agents=140, fps=4)
    report = generate_html_report("results_animated", "results_animated/historical_city_report.html")
    print(f"animations={len(outputs)}")
    print(f"report={report}")
