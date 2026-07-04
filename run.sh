#!/usr/bin/env bash
set -e
python3 -m pip install -e . pytest
python3 -m pytest -q
python3 scripts/run_fast_demo.py
python3 scripts/run_one_animation.py --era ancient_greek_polis --years 4 --population 120 --out results_one_animation
echo "Open results_fast/historical_city_report.html to view the report."
echo "Open results_one_animation/ancient_greek_polis/historical_city_animation.gif to view the animation."
