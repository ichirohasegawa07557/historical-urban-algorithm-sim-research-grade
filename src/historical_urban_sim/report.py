from __future__ import annotations

import json
from pathlib import Path


def load_summary(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def generate_html_report(results_dir: str | Path = "results", output_file: str | Path = "results/historical_city_report.html"):
    results_dir = Path(results_dir)
    output_file = Path(output_file)
    summaries = [load_summary(summary_file) for summary_file in results_dir.glob("*/summary.json")]
    summaries.sort(key=lambda s: s.get("historical_order", 999))

    rows = []
    for s in summaries:
        rows.append(
            f"<tr><td>{s.get('historical_order', '')}</td><td>{s['period_label']}</td><td>{s['representative_city']}</td>"
            f"<td>{s.get('architectural_stage', '')}</td>"
            f"<td>{s['final_population']}</td><td>{s['total_births']}</td>"
            f"<td>{s['total_deaths']}</td><td>{s['event_count']}</td>"
            f"<td>{s['final_trade']:.3f}</td><td>{s['final_infrastructure']:.3f}</td>"
            f"<td>{s['final_pollution']:.3f}</td></tr>"
        )

    cards = []
    for s in summaries:
        rel_svg = f"{s['era']}/population_timeline.svg"
        rel_gif = f"{s['era']}/historical_city_animation.gif"
        gif_path = results_dir / s["era"] / "historical_city_animation.gif"
        gif_html = f"<h3>Urban-life-style animation</h3><img src='{rel_gif}' width='900' alt='animation for {s['representative_city']}'/>" if gif_path.exists() else ""
        cards.append(
            f"<section><h2>{s.get('historical_order', '')}. {s['representative_city']} ({s['period_label']})</h2>"
            f"<p><strong>Architectural stage:</strong> {s.get('architectural_stage', '')}</p>"
            f"<p>Final population: {s['final_population']} | Events: {s['event_count']} | "
            f"Trade: {s['final_trade']:.3f} | Infrastructure: {s['final_infrastructure']:.3f}</p>"
            f"{gif_html}"
            f"<h3>Population and health timeline</h3><img src='{rel_svg}' width='900' alt='timeline for {s['representative_city']}'/></section>"
        )

    html = f"""<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Historical and Architectural Urban Algorithm Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 32px; line-height: 1.5; color: #222; }}
table {{ border-collapse: collapse; width: 100%; margin: 20px 0; font-size: 14px; }}
th, td {{ border: 1px solid #ccc; padding: 8px; text-align: left; vertical-align: top; }}
th {{ background: #f5f5f5; }}
section {{ margin: 32px 0; padding-top: 12px; border-top: 1px solid #ddd; }}
img {{ max-width: 100%; border: 1px solid #ddd; }}
.note {{ background: #f7f7f7; border-left: 4px solid #555; padding: 12px; }}
</style>
</head>
<body>
<h1>Historical and Architectural Urban Algorithm Report</h1>
<p class="note">This report orders the models by historical development and architectural history: vernacular settlement, Neolithic proto-city, Mesopotamian temple city, Egyptian ritual river city, Greek polis, Hellenistic planned metropolis, Roman imperial city, Byzantine medieval fortified city, medieval cathedral/guild city, Renaissance planned city, early modern mercantile city, and industrial metropolis.</p>
<table>
<thead><tr><th>Order</th><th>Historical stage</th><th>Representative model</th><th>Architectural stage</th><th>Final population</th><th>Births</th><th>Deaths</th><th>Events</th><th>Trade</th><th>Infrastructure</th><th>Pollution</th></tr></thead>
<tbody>
{''.join(rows)}
</tbody>
</table>
{''.join(cards)}
</body>
</html>
"""
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(html, encoding="utf-8")
    return output_file
