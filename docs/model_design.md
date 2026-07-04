# Model Design

This project models historical city types as parameterized urban systems. Each preset defines a representative settlement or city, its occupational structure, districts, infrastructure profile, governance level, economic base, resource constraints, and shock risks.

## Historical and Architectural Ordering

The model sequence follows two dimensions:

1. Historical development: village society, proto-urban settlement, early state city, classical city-state, imperial city, medieval fortified city, Renaissance planning, mercantile city, and industrial metropolis.
2. Architectural development: vernacular housing, dense mudbrick agglomeration, temple precinct, monumental river city, polis with agora and acropolis, grid-planned metropolis, Roman infrastructure city, medieval fortified city, cathedral/guild city, Renaissance perspective planning, canal city, and industrial infrastructure city.

## Monthly Simulation Cycle

Each month, the simulator updates:

- economy and production
- food and water supply
- infrastructure decay and repair
- sanitation and pollution
- health and disease risk
- births and deaths
- migration
- education and role transitions
- shock events
- recorded metrics

## District Model

Each district has:

- housing capacity
- infrastructure quality
- safety
- sanitation
- production
- trade access
- population count

Districts represent architectural and functional zones such as temple precincts, harbors, agora spaces, walls, piazzas, factory belts, or canal rings.

## Interpretation

The model is comparative and experimental. It does not claim exact historical reconstruction. It is designed to make historical urban logic testable through simplified parameters and repeatable simulations.
