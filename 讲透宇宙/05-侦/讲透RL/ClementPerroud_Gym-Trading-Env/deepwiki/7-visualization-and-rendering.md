<!-- source: DeepWiki mcp.deepwiki.com · repo ClementPerroud/Gym-Trading-Env · page 7 Visualization and Rendering · fetched 2026-11-13 -->

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/render.rst](docs/source/render.rst)
- [src/gym_trading_env/renderer.py](src/gym_trading_env/renderer.py)

</details>



## Purpose and Scope

This section covers the visualization system for analyzing trading episodes and agent performance. The renderer is a Flask-based web application that loads saved episode logs and displays interactive charts using pyecharts. The system is designed to run separately from training to avoid performance overhead during agent learning.

For information about how to save episode logs during training, see the `save_for_render` method in [TradingEnv API](#9.1). For details on custom metrics tracked during training, see [Performance Metrics](#5.4). For information on the History object structure that underlies the visualization data, see [History Object](#8.4).

---

## Architecture Overview

The visualization system follows a **decoupled architecture** where training and rendering occur in separate processes. This design prevents rendering overhead from impacting training performance.

```mermaid
graph TB
    subgraph "Training Process"
        ENV["TradingEnv / MultiDatasetTradingEnv"]
        HISTORY["History Object<br/>(episode state)"]
        SAVE["save_for_render()"]
        ENV --> HISTORY
        HISTORY --> SAVE
    end
    
    subgraph "File System"
        PKL["Episode Logs<br/>.pkl files"]
        SAVE --> PKL
    end
    
    subgraph "Visualization Process"
        RENDERER["Renderer Class"]
        FLASK["Flask Web Server<br/>localhost:5000"]
        PYECHARTS["pyecharts Charts<br/>Interactive Visualization"]
        
        PKL --> RENDERER
        RENDERER --> FLASK
        FLASK --> PYECHARTS
    end
    
    subgraph "User Interface"
        BROWSER["Web Browser"]
        PYECHARTS --> BROWSER
    end
```

**Sources:** [src/gym_trading_env/renderer.py:1-66](), [docs/source/render.rst:1-99]()

---

## Two-Script Workflow

The visualization system requires two separate Python scripts to maintain training performance:

### Training Script

In the training script, call `save_for_render()` at the end of episodes you want to visualize:

```python
# Training script
env = gym.make("TradingEnv", ...)

for episode in range(num_episodes):
    obs, info = env.reset()
    done = False
    
    while not done:
        action = agent.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
    
    # Save episode for visualization
    env.save_for_render(dir="render_logs")
```

### Rendering Script

In a separate script, create a `Renderer` instance and launch the web server:

```python
# render_script.py
from gym_trading_env.renderer import Renderer

renderer = Renderer(render_logs_dir="render_logs")
renderer.run()
```

This launches a Flask server typically at `http://127.0.0.1:5000`.

**Sources:** [docs/source/render.rst:13-42]()

---

## Renderer Class Architecture

The `Renderer` class [src/gym_trading_env/renderer.py:13-66]() manages the Flask application and chart generation:

```mermaid
graph TB
    subgraph "Renderer Class"
        INIT["__init__(render_logs_dir)"]
        ADD_METRIC["add_metric(name, function)"]
        ADD_LINE["add_line(name, function, line_options)"]
        COMPUTE["compute_metrics(df)"]
        RUN["run()"]
    end
    
    subgraph "Flask Application"
        ROUTE_INDEX["Route: /<br/>Lists available episodes"]
        ROUTE_UPDATE["Route: /update_data/&lt;name&gt;<br/>Loads episode data"]
        ROUTE_METRICS["Route: /metrics<br/>Returns computed metrics"]
    end
    
    subgraph "Internal State"
        APP["self.app (Flask)"]
        DF["self.df (DataFrame)"]
        METRICS["self.metrics (list)"]
        LINES["self.lines (list)"]
    end
    
    INIT --> APP
    INIT --> METRICS
    INIT --> LINES
    ADD_METRIC --> METRICS
    ADD_LINE --> LINES
    RUN --> ROUTE_INDEX
    RUN --> ROUTE_UPDATE
    RUN --> ROUTE_METRICS
    ROUTE_UPDATE --> DF
    ROUTE_METRICS --> COMPUTE
```

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `self.app` | Flask | Web server instance |
| `self.df` | DataFrame | Currently loaded episode data |
| `self.metrics` | list | Metric definitions (name, function) |
| `self.lines` | list | Custom line definitions (name, function, options) |
| `render_logs_dir` | str | Directory containing .pkl files |

**Sources:** [src/gym_trading_env/renderer.py:13-31]()

---

## Flask Routes and Endpoints

The renderer exposes three HTTP endpoints:

```mermaid
graph LR
    subgraph "Client Browser"
        PAGE["HTML Page"]
        JS["JavaScript"]
    end
    
    subgraph "Flask Routes"
        ROOT["GET /<br/>index.html"]
        UPDATE["GET /update_data/&lt;name&gt;<br/>Returns chart config"]
        METRICS["GET /metrics<br/>Returns JSON metrics"]
    end
    
    subgraph "Backend Processing"
        GLOB["glob.glob()<br/>Find .pkl files"]
        PICKLE["pd.read_pickle()<br/>Load DataFrame"]
        CHARTS["charts(df, lines)<br/>Generate visualization"]
        COMPUTE["compute_metrics(df)<br/>Calculate values"]
    end
    
    PAGE -->|Initial request| ROOT
    ROOT --> GLOB
    JS -->|AJAX request| UPDATE
    UPDATE --> PICKLE
    PICKLE --> CHARTS
    JS -->|AJAX request| METRICS
    METRICS --> COMPUTE
```

### Route: `/` (Index)
- **Purpose:** Displays the main page with episode selector
- **Implementation:** [src/gym_trading_env/renderer.py:45-49]()
- **Behavior:** Scans `render_logs_dir` for `.pkl` files and passes filenames to template

### Route: `/update_data/<name>`
- **Purpose:** Loads episode data and returns chart configuration
- **Implementation:** [src/gym_trading_env/renderer.py:51-58]()
- **Behavior:** 
  - Reads specified `.pkl` file using `pd.read_pickle()`
  - Calls `charts()` function from `utils.charts` module
  - Returns pyecharts configuration as JSON

### Route: `/metrics`
- **Purpose:** Computes and returns metric values for current episode
- **Implementation:** [src/gym_trading_env/renderer.py:60-63]()
- **Behavior:** Executes metric functions on current DataFrame and returns JSON

**Sources:** [src/gym_trading_env/renderer.py:45-65]()

---

## Episode Log File Format

Episode logs are saved as pickled pandas DataFrames containing the complete History object state:

### File Structure

| Property | Description |
|----------|-------------|
| **Format** | Pickle (.pkl) |
| **Content** | pandas DataFrame (converted from History object) |
| **Naming** | User-specified or auto-generated |
| **Location** | Directory specified in `save_for_render(dir=...)` |

### DataFrame Columns

The DataFrame includes all data tracked by the History object:

| Column Type | Examples | Source |
|-------------|----------|--------|
| **Price Data** | `open`, `high`, `low`, `close`, `volume` | Original market data |
| **Portfolio State** | `portfolio_valuation`, `portfolio_distribution` | Portfolio calculations |
| **Position Info** | `position`, `real_position` | Trading positions |
| **Transaction Costs** | `fee`, `interest_payed` | Cost tracking |
| **Custom Metrics** | User-defined via `add_metric()` | Custom tracking |
| **Features** | All observation features | Feature engineering output |

### DataFrame Index

The DataFrame index contains timestamps from the original market data, enabling time-series analysis and annualized return calculations.

**Sources:** [src/gym_trading_env/renderer.py:56](), [docs/source/render.rst:18-23]()

---

## Default Metrics

The Renderer includes two built-in metrics calculated on episode load:

```mermaid
graph LR
    subgraph "Built-in Metrics"
        MR["Market Return<br/>(close[-1] / close[0] - 1) * 100"]
        PR["Portfolio Return<br/>(portfolio_valuation[-1] / portfolio_valuation[0] - 1) * 100"]
    end
    
    subgraph "DataFrame"
        CLOSE["df['close']"]
        PORT["df['portfolio_valuation']"]
    end
    
    CLOSE --> MR
    PORT --> PR
```

### Implementation

Default metrics are defined in the Renderer constructor [src/gym_trading_env/renderer.py:20-29]():

| Metric | Formula | Format |
|--------|---------|--------|
| **Market Return** | `(close[-1] / close[0] - 1) * 100` | Percentage (2 decimals) |
| **Portfolio Return** | `(portfolio_valuation[-1] / portfolio_valuation[0] - 1) * 100` | Percentage (2 decimals) |

**Sources:** [src/gym_trading_env/renderer.py:20-29]()

---

## Adding Custom Lines

Custom lines overlay additional data series on the price chart. The `add_line()` method accepts a function that processes the History DataFrame:

### Method Signature

```python
renderer.add_line(name, function, line_options=None)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Display name for the line |
| `function` | callable | Function that takes DataFrame and returns Series/array |
| `line_options` | dict (optional) | Visual styling: `{"color": str, "width": int}` |

### Example: Moving Averages

```python
renderer = Renderer(render_logs_dir="render_logs")

# Add 10-period simple moving average
renderer.add_line(
    name="sma10",
    function=lambda df: df["close"].rolling(10).mean(),
    line_options={"width": 1, "color": "purple"}
)

# Add 20-period simple moving average
renderer.add_line(
    name="sma20",
    function=lambda df: df["close"].rolling(20).mean(),
    line_options={"width": 1, "color": "blue"}
)

renderer.run()
```

### Function Contract

The function parameter must:
- Accept a pandas DataFrame (the History object converted to DataFrame)
- Return a pandas Series, 1-D numpy array, or list
- Return values with length equal to `len(df)`
- Handle any missing data appropriately (e.g., NaN for rolling calculations)

**Sources:** [docs/source/render.rst:44-69](), [src/gym_trading_env/renderer.py:36-40]()

---

## Adding Custom Metrics

Custom metrics display scalar values computed from episode data. The `add_metric()` method accepts a function that processes the History DataFrame:

### Method Signature

```python
renderer.add_metric(name, function)
```

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | str | Display name for the metric |
| `function` | callable | Function that takes DataFrame and returns formatted string |

### Example: Annualized Returns

```python
renderer = Renderer(render_logs_dir="render_logs")

# Annualized market return
renderer.add_metric(
    name="Annual Market Return",
    function=lambda df: (
        f"{((df['close'].iloc[-1] / df['close'].iloc[0]) ** "
        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
    )
)

# Annualized portfolio return
renderer.add_metric(
    name="Annual Portfolio Return",
    function=lambda df: (
        f"{((df['portfolio_valuation'].iloc[-1] / df['portfolio_valuation'].iloc[0]) ** "
        f"(pd.Timedelta(days=365) / (df.index.values[-1] - df.index.values[0])) - 1) * 100:0.2f}%"
    )
)

renderer.run()
```

### Function Contract

The function parameter must:
- Accept a pandas DataFrame (the History object converted to DataFrame)
- Return a string (formatted for display)
- Handle any edge cases (division by zero, empty data, etc.)

### Metric Computation Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Flask
    participant Renderer
    participant MetricFunctions
    
    Browser->>Flask: GET /metrics
    Flask->>Renderer: compute_metrics(self.df)
    loop For each metric
        Renderer->>MetricFunctions: metric["function"](df)
        MetricFunctions-->>Renderer: formatted string
        Renderer->>Renderer: metric["value"] = result
    end
    Renderer-->>Flask: List of {name, value} dicts
    Flask-->>Browser: JSON response
```

**Sources:** [docs/source/render.rst:72-99](), [src/gym_trading_env/renderer.py:32-35](), [src/gym_trading_env/renderer.py:41-43]()

---

## Visualization Technology Stack

The renderer uses a modern web technology stack for interactive charting:

```mermaid
graph TB
    subgraph "Backend"
        FLASK["Flask 2.x<br/>Web Framework"]
        PANDAS["pandas<br/>Data Processing"]
        PYECHARTS["pyecharts<br/>Chart Generation"]
    end
    
    subgraph "Frontend"
        HTML["HTML Template<br/>index.html"]
        ECHARTS["Apache ECharts<br/>JavaScript Library"]
        AJAX["AJAX Requests<br/>Dynamic Updates"]
    end
    
    subgraph "Configuration"
        CURRENT_CONFIG["CurrentConfig<br/>pyecharts settings"]
        OPTS["opts module<br/>Chart options"]
    end
    
    FLASK --> HTML
    PYECHARTS --> ECHARTS
    PYECHARTS --> CURRENT_CONFIG
    PYECHARTS --> OPTS
    HTML --> AJAX
    AJAX --> FLASK
    PANDAS --> PYECHARTS
```

### Key Dependencies

| Library | Purpose | Version Reference |
|---------|---------|-------------------|
| **Flask** | HTTP server and routing | [src/gym_trading_env/renderer.py:1]() |
| **pyecharts** | Python bindings for Apache ECharts | [src/gym_trading_env/renderer.py:3-5]() |
| **pandas** | DataFrame operations | [src/gym_trading_env/renderer.py:10]() |

### Template System

The renderer uses Flask's template rendering:
- **Static files:** Served from `./templates/` directory [src/gym_trading_env/renderer.py:15]()
- **Template loading:** Debug mode with explicit template loading [src/gym_trading_env/renderer.py:17]()
- **Main template:** `index.html` displays episode selector and charts [src/gym_trading_env/renderer.py:49]()

**Sources:** [src/gym_trading_env/renderer.py:1-17](), [docs/source/render.rst:6-8]()

---

## Performance Considerations

The visualization system is designed with specific performance characteristics:

### Design Principles

| Principle | Rationale | Implementation |
|-----------|-----------|----------------|
| **Decoupled Processes** | Training performance unaffected by rendering | Separate scripts [docs/source/render.rst:16]() |
| **Lazy Loading** | Charts generated on-demand | Episode loaded only when selected [src/gym_trading_env/renderer.py:56]() |
| **Post-Processing** | Complex calculations after training complete | Metrics computed in render script [src/gym_trading_env/renderer.py:41-43]() |
| **File-Based Storage** | No real-time streaming overhead | Pickle serialization [src/gym_trading_env/renderer.py:56]() |

### Performance Note from Documentation

> "For the render not to perturb the training, it needs to be performed in a separate python script. This way you can explore your episode results without disturbing your RL-agent training."

This architecture ensures that:
- Training runs at maximum speed without Flask/charting overhead
- Multiple episodes can be saved and compared later
- Heavy computations (custom metrics, line calculations) occur offline
- Interactive exploration doesn't impact agent learning

**Sources:** [docs/source/render.rst:16]()

---

## Summary

The visualization system provides:

1. **Decoupled Architecture:** Separate training and visualization processes for optimal performance
2. **File-Based Logs:** Episode data saved as pickled DataFrames for offline analysis
3. **Web Interface:** Flask-based server with pyecharts for interactive charting
4. **Extensibility:** Custom lines and metrics via function-based API
5. **Default Metrics:** Built-in market and portfolio return calculations
6. **HTTP API:** RESTful endpoints for episode selection and metric computation

The system balances ease of use (simple two-script workflow) with flexibility (customizable visualizations) while maintaining training performance through complete process separation.

**Sources:** [docs/source/render.rst:1-99](), [src/gym_trading_env/renderer.py:1-66]()

---

