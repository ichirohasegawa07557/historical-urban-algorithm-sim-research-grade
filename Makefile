PYTHON ?= python3

.PHONY: setup test fast run animated one-animation clean

setup:
	$(PYTHON) -m pip install -e . pytest

test:
	$(PYTHON) -m pytest -q

fast:
	$(PYTHON) scripts/run_fast_demo.py

run:
	$(PYTHON) scripts/run_all_eras.py

animated:
	$(PYTHON) scripts/run_animated_demo.py

one-animation:
	$(PYTHON) scripts/run_one_animation.py --era ancient_greek_polis

clean:
	rm -rf results results_fast results_animated results_one_animation tmp_test tmp_animation_check .pytest_cache
	find . -name "__pycache__" -type d -prune -exec rm -rf {} +
