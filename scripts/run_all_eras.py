from historical_urban_sim.cli import main
from historical_urban_sim.report import generate_html_report

if __name__ == "__main__":
    main(["--era", "all", "--years", "80", "--out", "results"])
    report = generate_html_report("results", "results/historical_city_report.html")
    print(f"report={report}")
