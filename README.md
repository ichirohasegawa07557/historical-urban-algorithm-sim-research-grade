# historical-urban-algorithm-sim

A historical and architectural extension of an urban life algorithm simulator.

This project models representative settlement and city systems in an order based on both social history and architectural history. The sequence is not only chronological; it also follows major changes in built form, urban institutions, infrastructure, and spatial organization.

## Corrected Historical and Architectural Sequence

| Order | Stage | Representative model | Architectural / urban focus |
|---:|---|---|---|
| 1 | Pre-urban vernacular settlement | Ethnic Kinship Village | clan housing, ritual landscape, seasonal production zones |
| 2 | Neolithic proto-urban settlement | Catalhoyuk | dense mudbrick housing, roof access, shrine rooms, no formal streets |
| 3 | Early urban temple city | Uruk | temple precinct, mudbrick walls, canal system, administrative storage |
| 4 | Ancient Egyptian ceremonial city | Thebes | river axis, temple complexes, processional routes, monumental masonry |
| 5 | Classical Greek polis | Classical Athens | acropolis, agora, theater, stoas, temples, harbor link |
| 6 | Hellenistic planned metropolis | Alexandria | orthogonal grid, royal quarter, library, lighthouse, harbor infrastructure |
| 7 | Roman imperial city | Ancient Rome | forum, basilica, aqueducts, baths, amphitheater, insulae, road network |
| 8 | Byzantine medieval fortified city | Medieval Constantinople | triple walls, basilicas, cisterns, harbors, imperial-religious core |
| 9 | Medieval communal city | Medieval Florence | cathedral, piazza, guild halls, bridges, defensive towers, compact streets |
| 10 | Renaissance humanist planned city | Pienza | perspective piazza, palazzo, cathedral facade, axial and proportional planning |
| 11 | Early modern mercantile city | Early Modern Amsterdam | canal ring, warehouses, exchange, townhouses, docks, printing quarter |
| 12 | Industrial modern metropolis | Industrial London | factories, rail terminals, warehouses, working-class housing, sewers, public works |

## Concept

The simulator extends the idea of an urban human-life algorithm into historically ordered city archetypes. Each model uses different assumptions for population structure, districts, infrastructure, resource systems, trade, risk, disease, migration, social hierarchy, and technological change.

The goal is not to reproduce exact historical numbers. The goal is to build a practical and extensible simulation framework for comparing how settlement and city systems behave under different constraints.

## What Is Simulated

Each run simulates monthly dynamics for:

- population
- births and deaths
- migration
- food supply
- water systems
- wealth
- trade
- infrastructure
- sanitation
- pollution
- disease risk
- stability
- innovation
- inequality
- average health
- age structure
- worker, elite, and poor populations
- historical shocks

## Animation Integration

This version reuses the animation style from the earlier urban human-life simulator. Each historical model can generate a GIF with a city map, resident movement, district activity, state bars, congestion heatmap, and a time-series panel. The animation translates monthly historical metrics into a visual urban activity scene while preserving the historical and architectural order.

Additional animation outputs include:

```text
results_animated/<era>/historical_city_animation.gif
```

## Outputs

Each run generates:

```text
results/
├── tribal_village/
│   ├── metrics.csv
│   ├── events.csv
│   ├── summary.json
│   ├── population_timeline.svg
│   └── historical_city_animation.gif
├── neolithic_proto_city/
├── mesopotamian_temple_city/
├── egyptian_ritual_city/
├── ancient_greek_polis/
├── hellenistic_alexandria/
├── ancient_rome/
├── medieval_constantinople/
├── medieval_cathedral_city/
├── renaissance_planned_city/
├── early_modern_amsterdam/
├── industrial_london/
├── all_summaries.json
└── historical_city_report.html
```

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e . pytest
python -m pytest -q
python scripts/run_fast_demo.py
open results_fast/historical_city_report.html
```


## Run Animated Demo

```bash
python scripts/run_animated_demo.py
open results_animated/historical_city_report.html
open results_animated/ancient_greek_polis/historical_city_animation.gif
```

## Run One Animated Model

```bash
python scripts/run_one_animation.py --era ancient_greek_polis --years 20 --population 260 --out results_one_animation
open results_one_animation/ancient_greek_polis/historical_city_animation.gif
```

## Run CLI With Animation

```bash
python -m historical_urban_sim.cli --era ancient_rome --years 40 --out results --animate
open results/ancient_rome/historical_city_animation.gif
```

## Run Full Simulation

```bash
python scripts/run_all_eras.py
open results/historical_city_report.html
```

## Run One Model

```bash
python -m historical_urban_sim.cli --era tribal_village --years 80 --out results
python -m historical_urban_sim.cli --era neolithic_proto_city --years 80 --out results
python -m historical_urban_sim.cli --era mesopotamian_temple_city --years 80 --out results
python -m historical_urban_sim.cli --era egyptian_ritual_city --years 80 --out results
python -m historical_urban_sim.cli --era ancient_greek_polis --years 80 --out results
python -m historical_urban_sim.cli --era hellenistic_alexandria --years 80 --out results
python -m historical_urban_sim.cli --era ancient_rome --years 80 --out results
python -m historical_urban_sim.cli --era medieval_constantinople --years 80 --out results
python -m historical_urban_sim.cli --era medieval_cathedral_city --years 80 --out results
python -m historical_urban_sim.cli --era renaissance_planned_city --years 80 --out results
python -m historical_urban_sim.cli --era early_modern_amsterdam --years 80 --out results
python -m historical_urban_sim.cli --era industrial_london --years 80 --out results
```

## Research Use

This project can be used as a foundation for:

- comparative urban systems modeling
- historical city simulation
- agent-based urban dynamics
- architectural history education
- infrastructure and disease-risk experiments
- trade and migration scenario analysis
- long-term urban resilience modeling
- transition modeling from vernacular settlements to planned cities and industrial metropolitan systems
- computational social science education

## Notes

This is an algorithmic simulation, not a historical reconstruction. Parameter values are simplified modeling assumptions and should be refined with historical, archaeological, or urban-history datasets for research-grade analysis.
