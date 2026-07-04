from __future__ import annotations

import csv
import json
import math
import random
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List, Tuple

from .eras import get_preset
from .models import CityMetrics, District, EraPreset, Event, Person


class HistoricalUrbanSimulator:
    def __init__(
        self,
        era_key: str,
        years: int = 80,
        population: int | None = None,
        seed: int = 42,
        output_dir: str | Path = "results/run",
    ):
        self.preset: EraPreset = get_preset(era_key)
        self.years = years
        self.months = years * 12
        self.seed = seed
        self.random = random.Random(seed)
        self.output_dir = Path(output_dir)
        self.people: List[Person] = []
        self.districts: Dict[str, District] = {d.name: d for d in self.preset.districts}
        self.metrics: List[CityMetrics] = []
        self.events: List[Event] = []
        self.next_person_id = 1

        self.food = 0.72
        self.water = self.preset.parameters.get("water_system_strength", 0.65)
        self.wealth = 0.55
        self.trade = self.preset.parameters.get("trade_base", 0.55)
        self.pollution = 0.12
        self.stability = 0.70
        self.innovation = 0.08
        self.inequality = 0.25

        self._init_population(population or self.preset.initial_population)

    def _init_population(self, population: int):
        roles = list(self.preset.roles.items())
        district_names = list(self.districts.keys())
        for _ in range(population):
            role = self._weighted_choice(roles)
            age = self._initial_age(role)
            district = self.random.choice(district_names)
            person = Person(
                id=self.next_person_id,
                age=age,
                role=role,
                district=district,
                health=self.random.uniform(0.50, 0.95),
                wealth=self._initial_wealth(role),
                education=self._initial_education(role),
                social_status=self._initial_status(role),
            )
            self.next_person_id += 1
            self.people.append(person)
        self._update_district_population()

    def _weighted_choice(self, weighted):
        r = self.random.random()
        total = 0.0
        for item, weight in weighted:
            total += weight
            if r <= total:
                return item
        return weighted[-1][0]

    def _initial_age(self, role: str) -> int:
        if role == "child":
            return self.random.randint(0, 11)
        if role == "student":
            return self.random.randint(12, 22)
        if role in {"elite", "noble", "industrialist", "administrator", "clergy", "priest"}:
            return self.random.randint(25, 70)
        return self.random.randint(16, 62)

    def _initial_wealth(self, role: str) -> float:
        high = {"elite", "noble", "industrialist", "financier", "merchant", "administrator"}
        skilled = {"artisan", "guild_artisan", "engineer", "printer_scholar", "scribe", "clerk"}
        if role in high:
            return self.random.uniform(0.65, 1.00)
        if role in skilled:
            return self.random.uniform(0.38, 0.72)
        return self.random.uniform(0.10, 0.50)

    def _initial_education(self, role: str) -> float:
        learned = {"scribe", "printer_scholar", "engineer", "administrator", "financier", "clerk", "student"}
        if role in learned:
            return self.random.uniform(0.55, 0.95)
        return self.random.uniform(0.05, 0.50)

    def _initial_status(self, role: str) -> float:
        high = {"elite", "noble", "industrialist", "administrator", "financier"}
        if role in high:
            return self.random.uniform(0.70, 1.00)
        return self.random.uniform(0.10, 0.70)

    def run(self):
        for month in range(1, self.months + 1):
            self.step(month)
        self.write_outputs()
        return self.summary()

    def step(self, month: int):
        year = (month - 1) // 12 + 1
        seasonal = 0.5 + 0.5 * math.sin(2 * math.pi * (month % 12) / 12.0)

        self._economic_cycle(seasonal)
        self._infrastructure_cycle()
        self._health_cycle(seasonal)
        births = self._birth_cycle()
        deaths = self._death_cycle(month, year)
        in_migration, out_migration = self._migration_cycle()
        self._education_and_role_cycle(month)
        self._shock_cycle(month, year)
        self._update_district_population()
        self._record_metrics(month, year, births, deaths, in_migration, out_migration)

    def _economic_cycle(self, seasonal: float):
        p = self.preset.parameters
        workers = sum(1 for person in self.people if person.alive and person.age_group() == "working_age")
        population = max(1, self.population)

        labor_ratio = workers / population
        production = sum(d.production for d in self.districts.values()) / len(self.districts)
        trade_access = sum(d.trade_access for d in self.districts.values()) / len(self.districts)
        era_multiplier = (
            1.0
            + p.get("finance_multiplier", 0)
            + p.get("factory_multiplier", 0)
            + p.get("rail_multiplier", 0)
            + p.get("agora_multiplier", 0)
            + p.get("maritime_multiplier", 0)
            + p.get("subsistence_multiplier", 0) * 0.5
            + p.get("temple_administration_multiplier", 0)
            + p.get("irrigation_multiplier", 0) * 0.5
            + p.get("grid_planning_multiplier", 0)
            + p.get("monument_multiplier", 0) * 0.5
            + p.get("cathedral_multiplier", 0)
            + p.get("guild_multiplier", 0)
            + p.get("renaissance_planning_multiplier", 0)
            + p.get("road_network_multiplier", 0)
        )

        self.trade = self._clip(
            self.trade * 0.985 + (p["trade_base"] * trade_access * era_multiplier) * 0.015,
            0.0,
            1.5,
        )
        income = (0.20 * labor_ratio + 0.16 * production + 0.18 * self.trade) * era_multiplier
        self.wealth = self._clip(self.wealth * 0.992 + income * 0.025 - self.inequality * 0.004, 0.0, 2.0)

        import_dependence = p.get("food_import_dependence", 0.6)
        local_supply = 0.52 + 0.16 * seasonal
        imported_supply = self.trade * import_dependence
        consumption = 0.52 + population / (self.preset.initial_population * 5.5)
        self.food = self._clip(self.food * 0.965 + (local_supply + imported_supply - consumption) * 0.060, 0.0, 1.5)

        cohesion = p.get("kinship_cohesion", 0) + p.get("civic_cohesion", 0)
        self.inequality = self._clip(
            self.inequality + p.get("inequality_pressure", 0.004) - 0.002 * p.get("governance_strength", 0.5) - 0.002 * cohesion,
            0.02,
            0.95,
        )

        for person in self.people:
            if not person.alive:
                continue
            role_bonus = 0.005 if person.role in {"merchant", "financier", "industrialist", "elite", "noble"} else 0.001
            person.wealth = self._clip(person.wealth + role_bonus + self.wealth * 0.002 - self.inequality * 0.003, 0.0, 2.0)

    def _infrastructure_cycle(self):
        p = self.preset.parameters
        decay = p.get("infrastructure_decay", 0.006)
        repair = p.get("repair_capacity", 0.008) * (0.4 + self.wealth)
        for district in self.districts.values():
            district.infrastructure = self._clip(district.infrastructure - decay + repair * 0.25, 0.0, 1.0)
            district.sanitation = self._clip(district.sanitation + p.get("sanitation_investment", 0.003) * (0.5 + self.wealth) - self.pollution * 0.002, 0.0, 1.0)
            district.safety = self._clip(district.safety + p.get("governance_strength", 0.5) * 0.002 - self.inequality * 0.002, 0.0, 1.0)

        infra = self.average_infrastructure
        sanitation = self.average_sanitation
        self.water = self._clip(self.water * 0.990 + (p.get("water_system_strength", 0.6) * infra) * 0.010, 0.0, 1.2)
        self.pollution = self._clip(
            self.pollution + p.get("pollution_growth", 0.004) * (0.5 + self.trade) - sanitation * 0.006,
            0.0,
            1.0,
        )
        self.innovation = self._clip(self.innovation + p.get("innovation_rate", 0.002) * (0.5 + self.average_education), 0.0, 1.5)

    def _health_cycle(self, seasonal: float):
        disease_risk = self.disease_risk
        for person in self.people:
            if not person.alive:
                continue
            age_penalty = 0.004 if person.age > 60 else 0.001
            resource_bonus = (self.food + self.water + self.average_sanitation) * 0.003
            person.health = self._clip(person.health + resource_bonus - disease_risk * 0.010 - self.pollution * 0.006 - age_penalty, 0.0, 1.0)

    def _birth_cycle(self) -> int:
        p = self.preset.parameters
        births = 0
        adults = [person for person in self.people if person.alive and 18 <= person.age <= 42]
        birth_rate = p.get("base_birth_rate", 0.002) * (0.5 + self.food) * (0.5 + self.stability)
        max_births = max(1, int(len(adults) * birth_rate))
        for _ in range(max_births):
            if self.random.random() < birth_rate * 4.0:
                district = self.random.choice(list(self.districts.keys()))
                self.people.append(Person(
                    id=self.next_person_id,
                    age=0,
                    role="child",
                    district=district,
                    health=self.random.uniform(0.55, 0.95),
                    wealth=self.random.uniform(0.05, 0.30),
                    education=0.0,
                    social_status=self.random.uniform(0.05, 0.35),
                ))
                self.next_person_id += 1
                births += 1
        return births

    def _death_cycle(self, month: int, year: int) -> int:
        deaths = 0
        p = self.preset.parameters
        base = p.get("base_death_rate", 0.0015)
        for person in list(self.people):
            if not person.alive:
                continue
            person.age += 1 if month % 12 == 0 else 0
            age_factor = 0.0003 * max(0, person.age - 45)
            health_factor = 0.006 * (1.0 - person.health)
            resource_factor = 0.004 * max(0, 0.55 - self.food) + 0.003 * max(0, 0.55 - self.water)
            risk = base + age_factor + health_factor + resource_factor + self.disease_risk * 0.004
            if self.random.random() < risk:
                person.alive = False
                deaths += 1
        if deaths:
            self.events.append(Event(month, year, "mortality", f"{deaths} deaths recorded this month.", min(1.0, deaths / max(1, self.population))))
        return deaths

    def _migration_cycle(self) -> Tuple[int, int]:
        p = self.preset.parameters
        attractiveness = p.get("migration_attractiveness", 0.004) + self.trade * 0.003 + self.wealth * 0.002 + self.stability * 0.001
        stress = self.disease_risk * 0.006 + self.inequality * 0.003 + max(0, 0.45 - self.food) * 0.004

        in_migration = 0
        out_migration = 0

        for _ in range(int(self.population * attractiveness)):
            if self.random.random() < 0.65:
                role = self._weighted_choice(list(self.preset.roles.items()))
                if role == "child":
                    role = "laborer"
                district = self.random.choice(list(self.districts.keys()))
                self.people.append(Person(
                    id=self.next_person_id,
                    age=self.random.randint(16, 45),
                    role=role,
                    district=district,
                    health=self.random.uniform(0.45, 0.90),
                    wealth=self._initial_wealth(role),
                    education=self._initial_education(role),
                    social_status=self._initial_status(role),
                ))
                self.next_person_id += 1
                in_migration += 1

        for person in self.people:
            if person.alive and person.age_group() == "working_age" and self.random.random() < stress:
                person.alive = False
                out_migration += 1

        return in_migration, out_migration

    def _education_and_role_cycle(self, month: int):
        if month % 12 != 0:
            return
        for person in self.people:
            if not person.alive:
                continue
            if person.role == "child" and person.age >= 12:
                person.role = "student"
            elif person.role == "student" and person.age >= 18:
                if self.preset.key == "industrial_london" and self.random.random() < 0.25:
                    person.role = "factory_worker"
                elif self.preset.key == "early_modern_amsterdam" and self.random.random() < 0.20:
                    person.role = "merchant"
                elif self.preset.key == "medieval_constantinople" and self.random.random() < 0.18:
                    person.role = "guild_artisan"
                elif self.preset.key == "ancient_greek_polis" and self.random.random() < 0.22:
                    person.role = "citizen_farmer" if self.random.random() < 0.50 else "artisan"
                elif self.preset.key in {"tribal_village", "neolithic_proto_city"} and self.random.random() < 0.35:
                    person.role = "farmer_supplier" if self.random.random() < 0.55 else "herder"
                elif self.preset.key in {"mesopotamian_temple_city", "egyptian_ritual_city"} and self.random.random() < 0.18:
                    person.role = "scribe" if self.random.random() < 0.35 else "artisan"
                elif self.preset.key == "hellenistic_alexandria" and self.random.random() < 0.20:
                    person.role = "scribe" if self.random.random() < 0.40 else "merchant"
                elif self.preset.key == "medieval_cathedral_city" and self.random.random() < 0.20:
                    person.role = "guild_artisan"
                elif self.preset.key == "renaissance_planned_city" and self.random.random() < 0.20:
                    person.role = "architect_builder" if self.random.random() < 0.35 else "artisan"
                else:
                    person.role = "artisan" if "artisan" in self.preset.roles else "laborer"
            person.education = self._clip(person.education + 0.01 * self.innovation, 0.0, 1.0)

    def _shock_cycle(self, month: int, year: int):
        for shock, probability in self.preset.shocks.items():
            if self.random.random() < probability:
                severity = self.random.uniform(0.15, 0.85)
                self._apply_shock(shock, severity)
                self.events.append(Event(month, year, shock, self._shock_description(shock, severity), severity))

    def _apply_shock(self, shock: str, severity: float):
        if shock in {"grain_shortage", "trade_blockade", "harbor_disruption", "harvest_failure", "drought"}:
            food_loss = 0.32 if shock in {"harvest_failure", "drought"} else 0.25
            trade_loss = 0.08 if shock in {"harvest_failure", "drought"} else 0.20
            self.food = self._clip(self.food - food_loss * severity, 0.0, 1.5)
            self.water = self._clip(self.water - (0.18 * severity if shock == "drought" else 0.03 * severity), 0.0, 1.2)
            self.trade = self._clip(self.trade - trade_loss * severity, 0.0, 1.5)
        elif shock in {"plague_wave", "epidemic", "cholera_wave"}:
            for person in self.people:
                if person.alive and self.random.random() < 0.020 * severity:
                    person.health = self._clip(person.health - 0.35 * severity, 0.0, 1.0)
            self.stability = self._clip(self.stability - 0.10 * severity, 0.0, 1.0)
        elif shock in {"fire", "factory_accident"}:
            for district in self.districts.values():
                if self.random.random() < 0.35:
                    district.infrastructure = self._clip(district.infrastructure - 0.22 * severity, 0.0, 1.0)
                    district.housing = self._clip(district.housing - 0.16 * severity, 0.0, 1.0)
            self.stability = self._clip(self.stability - 0.08 * severity, 0.0, 1.0)
        elif shock in {"riot", "labor_unrest", "inter_clan_conflict", "factional_stasis", "war_mobilization"}:
            stability_loss = 0.24 if shock in {"inter_clan_conflict", "factional_stasis", "war_mobilization"} else 0.18
            self.stability = self._clip(self.stability - stability_loss * severity, 0.0, 1.0)
            self.trade = self._clip(self.trade - 0.08 * severity, 0.0, 1.5)
            if shock == "war_mobilization":
                self.wealth = self._clip(self.wealth - 0.10 * severity, 0.0, 2.0)
        elif shock == "siege":
            self.food = self._clip(self.food - 0.18 * severity, 0.0, 1.5)
            self.trade = self._clip(self.trade - 0.25 * severity, 0.0, 1.5)
            self.stability = self._clip(self.stability - 0.12 * severity, 0.0, 1.0)
        elif shock == "market_crash":
            self.wealth = self._clip(self.wealth - 0.25 * severity, 0.0, 2.0)
            self.trade = self._clip(self.trade - 0.20 * severity, 0.0, 1.5)
        elif shock == "smog_event":
            self.pollution = self._clip(self.pollution + 0.20 * severity, 0.0, 1.0)
            for person in self.people:
                if person.alive:
                    person.health = self._clip(person.health - 0.10 * severity, 0.0, 1.0)

    def _shock_description(self, shock: str, severity: float) -> str:
        label = shock.replace("_", " ")
        return f"{label.title()} occurred with severity {severity:.2f}."

    def _record_metrics(self, month, year, births, deaths, in_migration, out_migration):
        alive = [p for p in self.people if p.alive]
        population = len(alive)
        avg_health = sum(p.health for p in alive) / population if population else 0.0
        avg_age = sum(p.age for p in alive) / population if population else 0.0
        workers = sum(1 for p in alive if p.age_group() == "working_age")
        elites = sum(1 for p in alive if p.social_status > 0.75)
        poor = sum(1 for p in alive if p.wealth < 0.25)

        self.metrics.append(CityMetrics(
            month=month,
            year=year,
            population=population,
            births=births,
            deaths=deaths,
            in_migration=in_migration,
            out_migration=out_migration,
            food=self.food,
            water=self.water,
            wealth=self.wealth,
            trade=self.trade,
            infrastructure=self.average_infrastructure,
            sanitation=self.average_sanitation,
            pollution=self.pollution,
            disease_risk=self.disease_risk,
            stability=self.stability,
            innovation=self.innovation,
            inequality=self.inequality,
            average_health=avg_health,
            average_age=avg_age,
            workers=workers,
            elites=elites,
            poor=poor,
        ))

    def _update_district_population(self):
        for district in self.districts.values():
            district.population = 0
        for person in self.people:
            if person.alive and person.district in self.districts:
                self.districts[person.district].population += 1

    def write_outputs(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._write_metrics()
        self._write_events()
        self._write_summary()
        self._write_svg_timeline()

    def _write_metrics(self):
        path = self.output_dir / "metrics.csv"
        rows = [asdict(m) for m in self.metrics]
        with path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)

    def _write_events(self):
        path = self.output_dir / "events.csv"
        rows = [asdict(e) for e in self.events]
        with path.open("w", newline="") as f:
            fieldnames = ["month", "year", "event_type", "description", "severity"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def _write_summary(self):
        path = self.output_dir / "summary.json"
        data = self.summary()
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def _write_svg_timeline(self):
        if not self.metrics:
            return
        path = self.output_dir / "population_timeline.svg"
        width, height = 900, 420
        margin = 54
        pops = [m.population for m in self.metrics]
        health = [m.average_health for m in self.metrics]
        min_pop, max_pop = min(pops), max(pops)
        if min_pop == max_pop:
            max_pop += 1
        def x(i):
            return margin + i * (width - 2 * margin) / max(1, len(pops) - 1)
        def y_pop(v):
            return height - margin - (v - min_pop) * (height - 2 * margin) / (max_pop - min_pop)
        def y_health(v):
            return height - margin - v * (height - 2 * margin)

        pop_points = " ".join(f"{x(i):.1f},{y_pop(v):.1f}" for i, v in enumerate(pops))
        health_points = " ".join(f"{x(i):.1f},{y_health(v):.1f}" for i, v in enumerate(health))

        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<rect width="100%" height="100%" fill="white"/>
<text x="{margin}" y="30" font-family="Arial" font-size="20">{self.preset.representative_city} Simulation Timeline</text>
<line x1="{margin}" y1="{height-margin}" x2="{width-margin}" y2="{height-margin}" stroke="#222"/>
<line x1="{margin}" y1="{margin}" x2="{margin}" y2="{height-margin}" stroke="#222"/>
<polyline points="{pop_points}" fill="none" stroke="#1f77b4" stroke-width="3"/>
<polyline points="{health_points}" fill="none" stroke="#2ca02c" stroke-width="2" stroke-dasharray="6 4"/>
<text x="{margin}" y="{height-18}" font-family="Arial" font-size="12">Month</text>
<text x="{margin+10}" y="{margin+18}" font-family="Arial" font-size="12">Population and normalized health trend</text>
<text x="{width-240}" y="42" font-family="Arial" font-size="12" fill="#1f77b4">Population</text>
<text x="{width-240}" y="60" font-family="Arial" font-size="12" fill="#2ca02c">Average health</text>
</svg>
"""
        path.write_text(svg, encoding="utf-8")

    def summary(self):
        final = self.metrics[-1] if self.metrics else None
        return {
            "era": self.preset.key,
            "representative_city": self.preset.representative_city,
            "period_label": self.preset.period_label,
            "historical_order": self.preset.historical_order,
            "architectural_stage": self.preset.architectural_stage,
            "years": self.years,
            "seed": self.seed,
            "final_population": final.population if final else self.population,
            "final_wealth": final.wealth if final else self.wealth,
            "final_trade": final.trade if final else self.trade,
            "final_infrastructure": final.infrastructure if final else self.average_infrastructure,
            "final_sanitation": final.sanitation if final else self.average_sanitation,
            "final_pollution": final.pollution if final else self.pollution,
            "final_disease_risk": final.disease_risk if final else self.disease_risk,
            "total_births": sum(m.births for m in self.metrics),
            "total_deaths": sum(m.deaths for m in self.metrics),
            "total_in_migration": sum(m.in_migration for m in self.metrics),
            "total_out_migration": sum(m.out_migration for m in self.metrics),
            "event_count": len(self.events),
        }

    @property
    def population(self):
        return sum(1 for p in self.people if p.alive)

    @property
    def average_infrastructure(self):
        return sum(d.infrastructure for d in self.districts.values()) / len(self.districts)

    @property
    def average_sanitation(self):
        return sum(d.sanitation for d in self.districts.values()) / len(self.districts)

    @property
    def average_education(self):
        alive = [p for p in self.people if p.alive]
        return sum(p.education for p in alive) / max(1, len(alive))

    @property
    def disease_risk(self):
        crowding = sum(max(0, d.population / max(1, d.housing * 400) - 1.0) for d in self.districts.values()) / len(self.districts)
        return self._clip(0.15 + crowding * 0.25 + (1 - self.average_sanitation) * 0.35 + self.pollution * 0.20 + max(0, 0.5 - self.water) * 0.25, 0.0, 1.0)

    @staticmethod
    def _clip(value, low, high):
        return max(low, min(high, value))
