from __future__ import annotations

import csv
import math
import random
from pathlib import Path
from typing import Dict, Iterable, List, Sequence

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from .eras import get_preset, list_presets
from .models import EraPreset


DISTRICT_COLORS = {
    "housing": "lightgray",
    "kinship_housing": "lightgray",
    "dense_roof_access_housing": "lightgray",
    "workshop_production": "tab:orange",
    "craft": "tab:orange",
    "market": "tab:orange",
    "trade": "tab:orange",
    "harbor": "tab:blue",
    "river_transport": "tab:blue",
    "irrigation_transport": "tab:blue",
    "ritual": "tab:purple",
    "ritual_and_memory": "tab:purple",
    "ritual_administration": "tab:purple",
    "monumental_religious_core": "tab:purple",
    "defense": "black",
    "defense_boundary": "black",
    "administration": "tab:brown",
    "food_storage": "tab:green",
    "subsistence_farming": "tab:green",
    "field_and_pasture": "tab:green",
    "nile_agriculture": "tab:green",
}

ROLE_COLORS = {
    "elite": "tab:brown",
    "noble": "tab:brown",
    "industrialist": "tab:brown",
    "administrator": "tab:brown",
    "financier": "tab:brown",
    "merchant": "tab:orange",
    "sailor_trader": "tab:blue",
    "trader": "tab:orange",
    "artisan": "tab:orange",
    "guild_artisan": "tab:orange",
    "craft_specialist": "tab:orange",
    "engineer": "tab:red",
    "scribe": "tab:purple",
    "philosopher_scribe": "tab:purple",
    "printer_scholar": "tab:purple",
    "priest": "tab:purple",
    "clergy": "tab:purple",
    "ritual_elder": "tab:purple",
    "farmer_supplier": "tab:green",
    "citizen_farmer": "tab:green",
    "hunter_gatherer": "tab:green",
    "herder": "tab:green",
    "laborer": "tab:gray",
    "worker": "tab:blue",
    "factory_worker": "tab:blue",
    "canal_worker": "tab:blue",
    "guard": "black",
    "hoplite_guard": "black",
    "warrior_guard": "black",
    "student": "tab:cyan",
    "child": "tab:pink",
    "elder": "tab:olive",
}

STATE_FIELDS = [
    ("food", "Food"),
    ("water", "Water"),
    ("wealth", "Wealth"),
    ("trade", "Trade"),
    ("infrastructure", "Infrastructure"),
    ("sanitation", "Sanitation"),
    ("disease_risk", "Disease risk"),
    ("pollution", "Pollution"),
]

TIMELINE_FIELDS = [
    ("population", "population"),
    ("average_health", "health"),
    ("trade", "trade"),
    ("stability", "stability"),
    ("disease_risk", "disease risk"),
]


def load_metrics(metrics_csv: str | Path) -> List[dict]:
    path = Path(metrics_csv)
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    converted: List[dict] = []
    for row in rows:
        item = {}
        for key, value in row.items():
            try:
                if key in {"month", "year", "population", "births", "deaths", "in_migration", "out_migration", "workers", "elites", "poor"}:
                    item[key] = int(float(value))
                else:
                    item[key] = float(value)
            except (TypeError, ValueError):
                item[key] = value
        converted.append(item)
    return converted


def _district_layout(preset: EraPreset, width: int = 32, height: int = 22) -> Dict[str, tuple[float, float]]:
    districts = preset.districts
    n = max(1, len(districts))
    order = max(1, preset.historical_order)
    center_x, center_y = width / 2.0, height / 2.0
    radius_x = 7.0 + min(order, 12) * 0.25
    radius_y = 4.7 + min(order, 12) * 0.12

    layout: Dict[str, tuple[float, float]] = {}
    for i, district in enumerate(districts):
        angle = 2.0 * math.pi * i / n - math.pi / 2.0
        spiral = 1.0 + 0.06 * i
        x = center_x + math.cos(angle) * radius_x * spiral
        y = center_y + math.sin(angle) * radius_y * spiral
        layout[district.name] = (float(np.clip(x, 1.0, width - 2.0)), float(np.clip(y, 1.0, height - 2.0)))
    return layout


def _normalize_series(values: Sequence[float]) -> List[float]:
    arr = np.asarray(values, dtype=float)
    mn, mx = float(np.nanmin(arr)), float(np.nanmax(arr))
    if mx - mn < 1e-12:
        return [0.5 for _ in values]
    return [float((v - mn) / (mx - mn)) for v in arr]


def _sample_indices(length: int, max_frames: int) -> List[int]:
    if length <= max_frames:
        return list(range(length))
    return sorted(set(int(round(v)) for v in np.linspace(0, length - 1, max_frames)))


def _weighted_roles(preset: EraPreset) -> List[str]:
    roles = list(preset.roles.items())
    expanded: List[str] = []
    for role, weight in roles:
        expanded.extend([role] * max(1, int(round(weight * 100))))
    return expanded or ["resident"]


def _district_target_for_role(role: str, district_names: List[str], phase: float) -> int:
    role_l = role.lower()
    if "child" in role_l or "student" in role_l:
        return int((1 + phase * len(district_names)) % len(district_names))
    if "merchant" in role_l or "trader" in role_l or "sailor" in role_l or "financier" in role_l:
        return int((len(district_names) - 1 + phase * 2) % len(district_names))
    if "priest" in role_l or "scribe" in role_l or "scholar" in role_l or "ritual" in role_l:
        return int((phase * 1.5) % len(district_names))
    if "guard" in role_l or "warrior" in role_l or "hoplite" in role_l:
        return int((len(district_names) // 2 + phase * 2) % len(district_names))
    return int((2 + phase * 3) % len(district_names))


def build_animation_frames(preset: EraPreset, metrics: List[dict], max_frames: int = 36, max_agents: int = 180, seed: int = 42):
    rng = random.Random(seed + preset.historical_order * 17)
    width, height = 32, 22
    layout = _district_layout(preset, width, height)
    district_names = list(layout.keys())
    role_pool = _weighted_roles(preset)

    if not metrics:
        raise ValueError("metrics must not be empty")

    peak_population = max(1, max(int(m["population"]) for m in metrics))
    agent_count = max(35, min(max_agents, peak_population))
    agents = []
    for idx in range(agent_count):
        home = rng.choice(district_names)
        role = rng.choice(role_pool)
        home_x, home_y = layout[home]
        agents.append({
            "id": idx,
            "role": role,
            "home": home,
            "base_x": home_x + rng.uniform(-0.7, 0.7),
            "base_y": home_y + rng.uniform(-0.7, 0.7),
            "jitter": rng.random() * 2 * math.pi,
        })

    indices = _sample_indices(len(metrics), max_frames)
    frames = []
    for frame_no, metric_idx in enumerate(indices):
        row = metrics[metric_idx]
        visible_agents = max(5, int(agent_count * int(row["population"]) / peak_population))
        month_phase = (int(row["month"]) % 12) / 12.0
        economic_pull = float(row.get("trade", 0.5))
        disease_pull = float(row.get("disease_risk", 0.2))
        travel_weight = float(np.clip(0.25 + 0.45 * economic_pull - 0.20 * disease_pull, 0.08, 0.82))

        xs, ys, roles = [], [], []
        for agent in agents[:visible_agents]:
            home_x, home_y = agent["base_x"], agent["base_y"]
            target_idx = _district_target_for_role(agent["role"], district_names, month_phase)
            target_name = district_names[target_idx]
            target_x, target_y = layout[target_name]
            rhythm = 0.5 + 0.5 * math.sin(2 * math.pi * month_phase + agent["jitter"])
            weight = travel_weight * rhythm
            x = (1 - weight) * home_x + weight * target_x + rng.uniform(-0.35, 0.35)
            y = (1 - weight) * home_y + weight * target_y + rng.uniform(-0.35, 0.35)
            xs.append(float(np.clip(x, 0, width - 1)))
            ys.append(float(np.clip(y, 0, height - 1)))
            roles.append(agent["role"])

        heat, _, _ = np.histogram2d(ys, xs, bins=[height, width], range=[[0, height], [0, width]])
        frames.append({
            "frame": frame_no,
            "metric_index": metric_idx,
            "month": int(row["month"]),
            "year": int(row["year"]),
            "agents": {"x": xs, "y": ys, "role": roles},
            "congestion_grid": heat,
            "metrics": row,
        })
    return {"width": width, "height": height, "layout": layout, "frames": frames}


def save_historical_city_animation(
    era_key: str,
    metrics_csv: str | Path,
    output: str | Path,
    fps: int = 4,
    max_frames: int = 36,
    max_agents: int = 180,
    seed: int = 42,
) -> Path:
    preset = get_preset(era_key)
    metrics = load_metrics(metrics_csv)
    scene = build_animation_frames(preset, metrics, max_frames=max_frames, max_agents=max_agents, seed=seed)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    frames = scene["frames"]
    layout = scene["layout"]
    width, height = scene["width"], scene["height"]
    max_heat = max(2.0, max(float(f["congestion_grid"].max()) for f in frames))

    fig = plt.figure(figsize=(12, 7))
    gs = fig.add_gridspec(2, 2, height_ratios=[2.0, 1.0])
    ax_map = fig.add_subplot(gs[0, 0])
    ax_state = fig.add_subplot(gs[0, 1])
    ax_time = fig.add_subplot(gs[1, :])

    heat = ax_map.imshow(frames[0]["congestion_grid"], origin="lower", cmap="Reds", vmin=0, vmax=max_heat, alpha=0.45)

    for district in preset.districts:
        x, y = layout[district.name]
        color = DISTRICT_COLORS.get(district.function, DISTRICT_COLORS.get(district.function.split("_")[0], "gray"))
        ax_map.scatter([x], [y], s=130, marker="s", c=color, edgecolors="black", linewidths=0.6)
        ax_map.text(x + 0.3, y + 0.25, district.name[:20], fontsize=6)

    first_agents = frames[0]["agents"]
    agent_scatter = ax_map.scatter(
        first_agents["x"],
        first_agents["y"],
        s=18,
        c=[ROLE_COLORS.get(r, "gray") for r in first_agents["role"]],
        alpha=0.78,
    )
    ax_map.set_xlim(-0.5, width - 0.5)
    ax_map.set_ylim(-0.5, height - 0.5)
    ax_map.set_aspect("equal")
    ax_map.set_title("Historical city activity map")

    bar_names = [label for _, label in STATE_FIELDS]
    bars = ax_state.barh(bar_names, np.zeros(len(bar_names)))
    ax_state.set_xlim(0, 1.05)
    ax_state.set_title("City-scale state")

    x_vals = list(range(len(frames)))
    metric_by_frame = [f["metrics"] for f in frames]
    normalized = {field: _normalize_series([float(m.get(field, 0.0)) for m in metric_by_frame]) for field, _ in TIMELINE_FIELDS}
    for field, label in TIMELINE_FIELDS:
        ax_time.plot(x_vals, normalized[field], label=label)
    marker, = ax_time.plot([], [], marker="o", color="black", markersize=8)
    ax_time.set_ylim(0, 1.08)
    ax_time.set_xlabel("animation frame")
    ax_time.set_title("Historical lifecycle -> resources -> infrastructure -> risk")
    ax_time.legend(loc="upper left", ncol=5, fontsize=8)

    def update(i: int):
        frame = frames[i]
        row = frame["metrics"]
        agents = frame["agents"]
        heat.set_data(frame["congestion_grid"])
        agent_scatter.set_offsets(np.column_stack([agents["x"], agents["y"]]))
        agent_scatter.set_color([ROLE_COLORS.get(r, "gray") for r in agents["role"]])

        ax_map.set_title(
            f"{preset.representative_city} | {preset.period_label}\n"
            f"year={row['year']} month={row['month']} | population={row['population']} | disease risk={float(row['disease_risk']):.2f}"
        )
        values = []
        for field, _ in STATE_FIELDS:
            raw = float(row.get(field, 0.0))
            if field in {"wealth", "trade", "water"}:
                value = raw / max(1.2, raw, 1e-9)
            else:
                value = raw
            values.append(float(np.clip(value, 0.0, 1.0)))
        for bar, value in zip(bars, values):
            bar.set_width(value)
        ax_state.set_title(
            "City-scale state\n"
            f"food={float(row['food']):.2f} | trade={float(row['trade']):.2f} | infrastructure={float(row['infrastructure']):.2f}"
        )
        marker.set_data([i], [normalized["population"][i]])
        return heat, agent_scatter, marker, *bars

    animation = FuncAnimation(fig, update, frames=len(frames), interval=220, blit=False)
    animation.save(output, writer="pillow", fps=fps, dpi=65)
    plt.close(fig)
    return output


def generate_animations_for_results(
    results_dir: str | Path,
    eras: Iterable[str] | None = None,
    fps: int = 4,
    max_frames: int = 30,
    max_agents: int = 160,
    seed: int = 42,
) -> List[Path]:
    results_dir = Path(results_dir)
    outputs: List[Path] = []
    era_keys = list(eras) if eras is not None else list_presets()
    for era_key in era_keys:
        metrics_csv = results_dir / era_key / "metrics.csv"
        if not metrics_csv.exists():
            continue
        output = results_dir / era_key / "historical_city_animation.gif"
        outputs.append(save_historical_city_animation(
            era_key,
            metrics_csv,
            output,
            fps=fps,
            max_frames=max_frames,
            max_agents=max_agents,
            seed=seed,
        ))
    return outputs
