from historical_urban_sim.cli import main
from historical_urban_sim.report import generate_html_report

if __name__ == "__main__":
    main(["--era", "all", "--years", "10", "--population", "250", "--out", "results_fast"])
    report = generate_html_report("results_fast", "results_fast/historical_city_report.html")
    print(f"report={report}")
