from historical_urban_sim.eras import list_presets
from historical_urban_sim.simulator import HistoricalUrbanSimulator


def test_all_presets_run_short():
    for era in list_presets():
        sim = HistoricalUrbanSimulator(era, years=2, population=120, seed=1, output_dir=f"tmp_test/{era}")
        summary = sim.run()
        assert summary["final_population"] > 0
        assert summary["representative_city"]
        assert len(sim.metrics) == 24


def test_metrics_fields_are_reasonable():
    sim = HistoricalUrbanSimulator("industrial_london", years=1, population=100, seed=3, output_dir="tmp_test/industrial")
    sim.run()
    last = sim.metrics[-1]
    assert 0 <= last.disease_risk <= 1
    assert 0 <= last.pollution <= 1
    assert last.population > 0
