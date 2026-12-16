<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/weatherbench2 · page 5 Visualization and Results · fetched 2026-11-24 -->

# Visualization and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api.md](docs/source/api.md)
- [docs/source/evaluation.ipynb](docs/source/evaluation.ipynb)
- [weatherbench2/visualization.py](weatherbench2/visualization.py)

</details>



This page documents WeatherBench2's visualization system for displaying evaluation results through timeseries plots and scorecards. The visualization system takes computed evaluation metrics and creates publication-ready plots for comparing forecast performance across models, variables, regions, and lead times.

For information about computing the evaluation metrics that feed into visualization, see [Core Evaluation Framework](#2). For details about the configuration system that controls visualization parameters, see [Configuration System](#2.3).

## Overview

The WeatherBench2 visualization system consists of two main components: timeseries plots and scorecards. The system loads evaluation results from NetCDF or Zarr files and generates matplotlib-based visualizations that can be saved or displayed interactively.

```mermaid
graph TD
    A["evaluation results<br/>(NetCDF/Zarr files)"] --> B["load_results()"]
    B --> C["results dict<br/>(xr.Dataset objects)"]
    C --> D["plot_timeseries()"]
    C --> E["visualize_scorecard()"]
    D --> F["timeseries plots<br/>(metric vs lead_time)"]
    E --> G["scorecard plots<br/>(relative performance)"]
    H["config.Viz"] --> D
    H --> E
    I["config.Panel"] --> D
```

**Sources:** [weatherbench2/visualization.py:77-99](), [weatherbench2/visualization.py:254-302](), [weatherbench2/visualization.py:304-424]()

## Core Visualization Functions

The visualization system is built around four main functions in [weatherbench2/visualization.py]():

| Function | Purpose | Output |
|----------|---------|---------|
| `load_results()` | Load evaluation results from file paths or existing datasets | Dictionary of xr.Dataset objects |
| `plot_timeseries()` | Create individual timeseries panel plots | matplotlib.axes.Axes object |
| `visualize_timeseries()` | Generate multi-panel timeseries figures | Saved figure file |
| `visualize_scorecard()` | Create relative performance scorecards | Saved figure file |

```mermaid
graph LR
    A["load_results()"] --> B["Dict[str, xr.Dataset]"]
    B --> C["plot_timeseries()"]
    B --> D["visualize_scorecard()"]
    C --> E["matplotlib.axes.Axes"]
    D --> F["saved scorecard image"]
    G["visualize_timeseries()"] --> C
    G --> H["saved timeseries image"]
    I["config.Viz"] --> G
    I --> D
    J["config.Panel"] --> C
```

**Sources:** [weatherbench2/visualization.py:77-99](), [weatherbench2/visualization.py:144-251](), [weatherbench2/visualization.py:254-302](), [weatherbench2/visualization.py:304-424]()

## Timeseries Visualization

Timeseries plots show how forecast skill metrics evolve over lead time, typically from 0 to 10 days. The `plot_timeseries()` function handles individual panels while `visualize_timeseries()` orchestrates multi-panel layouts.

### Key Features

- **Perfect score injection**: Automatically adds perfect scores (ACC=1, RMSE=0) at lead_time=0 for reference
- **Relative metrics**: Can compute percentage improvements relative to a baseline model
- **Unit scaling**: Automatically scales humidity and precipitation metrics by 1000x for better readability
- **Climatology averaging**: Averages climatology baselines across all lead times when `average_climatology=True`

### Data Processing Pipeline

```mermaid
graph TD
    A["raw results<br/>(xr.Dataset)"] --> B["inject perfect scores<br/>at lead_time=0"]
    B --> C["scale units<br/>(humidity, precip × 1000)"]
    C --> D["compute relative metrics<br/>(if baseline specified)"]
    D --> E["select metric/variable/level"]
    E --> F["plot time series"]
    
    G["compute_relative_metrics()"] --> D
    H["datetime_to_xticks()"] --> F
```

The relative metrics computation follows the formula in [weatherbench2/visualization.py:121-127]():
- For RMSE/SEEPS: `(forecast - baseline) / baseline * 100`
- For ACC: `(forecast - baseline) / (1 - baseline) * 100`

**Sources:** [weatherbench2/visualization.py:88-98](), [weatherbench2/visualization.py:116-133](), [weatherbench2/visualization.py:144-251](), [weatherbench2/visualization.py:194-204]()

## Scorecard Visualization

Scorecards provide a heatmap view of relative model performance across all variables and lead times simultaneously. The `visualize_scorecard()` function creates publication-ready scorecards comparing two models.

### Scorecard Structure

The scorecard layout organizes variables into 3D (with pressure levels) and 2D categories:

```mermaid
graph TD
    A["Variables"] --> B["3D Variables<br/>(with pressure levels)"]
    A --> C["2D Variables<br/>(surface only)"]
    B --> D["geopotential<br/>temperature<br/>u/v_wind<br/>etc."]
    C --> E["2m_temperature<br/>precipitation<br/>MSLP<br/>etc."]
    
    F["Scorecard Layout"] --> G["rows: nlev × nvars_3d + nvars_2d"]
    F --> H["cols: lead_time steps"]
    F --> I["colors: relative performance %"]
```

### Variable Name Mapping

The system uses a `long2short` dictionary to map verbose variable names to concise labels for display:

| Long Name | Short Label |
|-----------|-------------|
| `geopotential` | Z |
| `temperature` | T |
| `2m_temperature` | T2M |
| `total_precipitation_6hr` | TP6h |
| `wind_speed` | WS |

**Sources:** [weatherbench2/visualization.py:29-45](), [weatherbench2/visualization.py:304-424](), [weatherbench2/visualization.py:326-329](), [weatherbench2/visualization.py:391-409]()

## Configuration Integration

The visualization system integrates with WeatherBench2's configuration framework through `config.Viz` and `config.Panel` dataclasses.

### Viz Configuration

The `config.Viz` class controls overall visualization settings:

```mermaid
graph LR
    A["config.Viz"] --> B["results: Dict[str, str]"]
    A --> C["figsize: Tuple[int, int]"]
    A --> D["colors: Dict[str, str]"]
    A --> E["labels: Dict[str, str]"]
    A --> F["save_kwargs: Dict"]
    
    B --> G["paths to result files"]
    C --> H["matplotlib figure size"]
    D --> I["line colors per model"]
    E --> J["display names per model"]
    F --> K["figure save parameters"]
```

### Panel Configuration

The `config.Panel` class controls individual panel settings:

```mermaid
graph LR
    A["config.Panel"] --> B["metric: str"]
    A --> C["variable: str"]
    A --> D["level: Optional[int]"]
    A --> E["region: Optional[str]"]
    A --> F["relative: Optional[str]"]
    
    B --> G["RMSE, ACC, CRPS, etc."]
    C --> H["temperature, geopotential, etc."]
    D --> I["pressure level (hPa)"]
    E --> J["geographic region"]
    F --> K["baseline model for relative"]
```

**Sources:** [weatherbench2/visualization.py:254-302](), [weatherbench2/config.py]() (referenced)

## Styling and Aesthetics

WeatherBench2 applies a consistent visual style through the `set_wb2_style()` function, which modifies matplotlib's default parameters:

### Style Settings

- **Grid**: Enabled with white gridlines on light gray background
- **Spines**: Right and top spines removed for cleaner appearance  
- **Line width**: Increased to 2 pixels for better visibility
- **Background**: Light gray (`0.95`) with transparent figure background

### Unit Handling

The system automatically handles unit conversions and labeling through the `units` dictionary, which maps variable names to their appropriate units for display.

**Sources:** [weatherbench2/visualization.py:66-75](), [weatherbench2/visualization.py:47-63]()

## Integration with Evaluation System

The visualization system operates downstream from the evaluation pipeline, consuming the NetCDF/Zarr files produced by metric computation:

```mermaid
graph LR
    A["scripts/evaluate.py"] --> B["evaluation results<br/>(NetCDF/Zarr)"]
    B --> C["weatherbench2/visualization.py"]
    C --> D["timeseries plots"]
    C --> E["scorecard plots"]
    
    F["weatherbench2/metrics.py"] --> A
    G["weatherbench2/evaluation.py"] --> A
    H["config.Eval"] --> A
    I["config.Viz"] --> C
```

The results loaded by `load_results()` contain metric values indexed by dimensions like `lead_time`, `level`, `region`, and `metric`, which the visualization functions slice and aggregate as needed for different plot types.

**Sources:** [weatherbench2/visualization.py:77-99](), [scripts/evaluate.py]() (referenced), [docs/source/evaluation.ipynb:16-20]()

---

