# Animation Design

This project uses the animation pattern from the earlier urban human-life algorithm simulator and adapts it to historical and architectural city models.

## Visual Structure

Each GIF contains three panels:

1. A city activity map with districts, residents, and a congestion heatmap.
2. A city-scale state panel with normalized resource and risk indicators.
3. A timeline panel showing population, health, trade, stability, and disease risk.

## Historical Adaptation

The historical simulator does not reproduce exact street maps. Instead, it converts each era preset into a synthetic spatial layout based on districts and architectural functions. Resident dots represent a scaled sample of the modeled population. Their movement is driven by role, trade intensity, disease risk, and seasonal rhythm.

## Output

The main animation file is:

```text
<results>/<era>/historical_city_animation.gif
```

The animation is intended for explanation, comparison, and portfolio presentation. It complements the CSV metrics and SVG timeline rather than replacing them.
