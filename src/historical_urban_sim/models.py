from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Person:
    id: int
    age: int
    role: str
    district: str
    health: float
    wealth: float
    education: float
    social_status: float
    alive: bool = True

    def age_group(self) -> str:
        if self.age < 12:
            return "child"
        if self.age < 18:
            return "student"
        if self.age < 60:
            return "working_age"
        return "elder"


@dataclass
class District:
    name: str
    function: str
    housing: float
    infrastructure: float
    safety: float
    sanitation: float
    production: float
    trade_access: float
    population: int = 0


@dataclass
class EraPreset:
    key: str
    display_name: str
    representative_city: str
    period_label: str
    description: str
    initial_population: int
    roles: Dict[str, float]
    districts: List[District]
    parameters: Dict[str, float]
    shocks: Dict[str, float]
    historical_order: int = 0
    architectural_stage: str = ""


@dataclass
class CityMetrics:
    month: int
    year: int
    population: int
    births: int
    deaths: int
    in_migration: int
    out_migration: int
    food: float
    water: float
    wealth: float
    trade: float
    infrastructure: float
    sanitation: float
    pollution: float
    disease_risk: float
    stability: float
    innovation: float
    inequality: float
    average_health: float
    average_age: float
    workers: int
    elites: int
    poor: int


@dataclass
class Event:
    month: int
    year: int
    event_type: str
    description: str
    severity: float
