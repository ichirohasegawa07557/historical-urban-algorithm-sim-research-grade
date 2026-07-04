# Build Verification

The project was verified with the following command:

```bash
./run.sh
```

Verified steps:

```text
python -m pytest -q
python scripts/run_fast_demo.py
python scripts/run_one_animation.py --era ancient_greek_polis --years 4 --population 120 --out results_one_animation
```

Verified outputs include:

```text
results_fast/historical_city_report.html
results_one_animation/ancient_greek_polis/metrics.csv
results_one_animation/ancient_greek_polis/events.csv
results_one_animation/ancient_greek_polis/summary.json
results_one_animation/ancient_greek_polis/population_timeline.svg
results_one_animation/ancient_greek_polis/historical_city_animation.gif
```

The animation module uses the same visual structure as the earlier urban human-life algorithm animation: a map panel, state panel, timeline panel, moving resident dots, district markers, and a heatmap overlay.
