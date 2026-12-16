<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 7 Visualization and Analysis · fetched 2026-11-13 -->

# Visualization and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [getting_started/test_episodereplay.py](getting_started/test_episodereplay.py)
- [grid2op/Episode/EpisodeReplay.py](grid2op/Episode/EpisodeReplay.py)
- [grid2op/Plot/BasePlot.py](grid2op/Plot/BasePlot.py)
- [grid2op/Plot/EpisodeReplay.py](grid2op/Plot/EpisodeReplay.py)
- [grid2op/Plot/PlotMatplotlib.py](grid2op/Plot/PlotMatplotlib.py)
- [grid2op/Plot/PlotPlotly.py](grid2op/Plot/PlotPlotly.py)
- [grid2op/Plot/PlotPyGame.py](grid2op/Plot/PlotPyGame.py)
- [grid2op/Plot/Plotting.py](grid2op/Plot/Plotting.py)
- [grid2op/Plot/__init__.py](grid2op/Plot/__init__.py)
- [grid2op/PlotGrid/BasePlot.py](grid2op/PlotGrid/BasePlot.py)
- [grid2op/PlotGrid/LayoutUtil.py](grid2op/PlotGrid/LayoutUtil.py)
- [grid2op/PlotGrid/PlotMatplot.py](grid2op/PlotGrid/PlotMatplot.py)
- [grid2op/PlotGrid/PlotPlotly.py](grid2op/PlotGrid/PlotPlotly.py)
- [grid2op/PlotGrid/PlotUtil.py](grid2op/PlotGrid/PlotUtil.py)
- [grid2op/tests/BaseRedispTest.py](grid2op/tests/BaseRedispTest.py)
- [grid2op/tests/test_RedispatchEnv.py](grid2op/tests/test_RedispatchEnv.py)

</details>



This page covers Grid2Op's visualization and analysis capabilities, which provide tools for displaying power grid states, analyzing agent performance, and creating visual representations of simulation episodes. The system offers both static plotting of grid observations and dynamic episode replay functionality with video export capabilities.

For information about episode data storage and management, see [Episode Management](#4.2).

## System Overview

Grid2Op's visualization system is built around two main components: the modern **PlotGrid** module for static grid visualization, and the **EpisodeReplay** system for dynamic episode analysis. The PlotGrid module provides flexible plotting backends (matplotlib and plotly) with customizable display options, while EpisodeReplay enables frame-by-frame episode visualization with video export.

### Visualization Architecture

```mermaid
graph TB
    subgraph "Visualization Layer"
        PLOTMATPLOT["PlotMatplot<br/>matplotlib backend"]
        PLOTPLOTLY["PlotPlotly<br/>plotly backend"]
        EPISODEREPLAY["EpisodeReplay<br/>episode visualization"]
    end
    
    subgraph "Core Plotting System"
        BASEPLOT["BasePlot<br/>abstract interface"]
        PLOTUTIL["PlotUtil<br/>geometric utilities"]
        LAYOUTUTIL["LayoutUtil<br/>layout computation"]
    end
    
    subgraph "Data Sources"
        OBSERVATION["BaseObservation<br/>grid state"]
        EPISODEDATA["EpisodeData<br/>episode records"]
        OBSSPACE["ObservationSpace<br/>grid metadata"]
    end
    
    subgraph "Output Formats"
        MATPLOTLIB["matplotlib.figure.Figure"]
        PLOTLYOBJ["plotly.graph_objects.Figure"]
        NUMPY["numpy arrays"]
        GIFVIDEO["GIF/Video files"]
    end
    
    BASEPLOT --> PLOTMATPLOT
    BASEPLOT --> PLOTPLOTLY
    PLOTUTIL --> BASEPLOT
    LAYOUTUTIL --> BASEPLOT
    
    OBSERVATION --> PLOTMATPLOT
    OBSERVATION --> PLOTPLOTLY
    OBSSPACE --> BASEPLOT
    
    EPISODEDATA --> EPISODEREPLAY
    PLOTMATPLOT --> EPISODEREPLAY
    
    PLOTMATPLOT --> MATPLOTLIB
    PLOTMATPLOT --> NUMPY
    PLOTPLOTLY --> PLOTLYOBJ
    EPISODEREPLAY --> GIFVIDEO
```

Sources: [grid2op/PlotGrid/BasePlot.py:22-45](), [grid2op/PlotGrid/PlotMatplot.py:70-152](), [grid2op/Episode/EpisodeReplay.py:20-56]()

## PlotGrid Module

The PlotGrid module provides the core visualization infrastructure through an abstract base class and concrete implementations for different plotting backends.

### BasePlot Abstract Interface

The `BasePlot` class defines the common interface and core functionality for all plotting implementations:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `plot_obs()` | Plot grid observation with data | `observation`, `line_info`, `load_info`, `gen_info` |
| `plot_info()` | Plot custom data on grid | `line_values`, `load_values`, `gen_values` |
| `plot_layout()` | Plot grid layout without data | None |

The plotting process follows a consistent pattern across implementations:

```mermaid
graph LR
    INPUT["Grid Observation"] --> LAYOUT["Compute Layout"]
    LAYOUT --> ELEMENTS["Draw Grid Elements"]
    ELEMENTS --> LEGEND["Add Legend"]
    LEGEND --> OUTPUT["Return Figure"]
    
    subgraph "Grid Elements"
        SUBS["draw_substation()"]
        LINES["draw_powerline()"]
        LOADS["draw_load()"]
        GENS["draw_gen()"]
        STORAGE["draw_storage()"]
    end
```

Sources: [grid2op/PlotGrid/BasePlot.py:83-156](), [grid2op/PlotGrid/BasePlot.py:512-697]()

### PlotMatplot Implementation

`PlotMatplot` provides matplotlib-based plotting with extensive customization options:

**Key Features:**
- **Substations**: Drawn as circles with configurable radius and colors
- **Power Lines**: Colored by thermal loading (`rho`) with flow direction arrows
- **Loads/Generators**: Polygon shapes with customizable resolution and colors
- **Buses**: Small circles indicating connection status (bus 1/2 or disconnected)

**Color Palette System:**
```mermaid
graph TB
    ASSIGN["assign_line_palette()"] --> COLORS["Color Scheme Array"]
    ASSIGN_GEN["assign_gen_palette()"] --> GEN_COLORS["Generator Colors"]
    
    COLORS --> LINE_DRAW["Line Drawing"]
    GEN_COLORS --> GEN_DRAW["Generator Drawing"]
    
    RESTORE_LINE["restore_line_palette()"] --> COLORS
    RESTORE_GEN["restore_gen_palette()"] --> GEN_COLORS
```

**Configuration Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `width`, `height` | 1280, 720 | Figure dimensions in pixels |
| `sub_radius` | 15 | Substation circle radius |
| `load_radius`, `gen_radius` | 8 | Load and generator shape size |
| `line_color_scheme` | ["blue", "orange", "red"] | Power line color progression |

Sources: [grid2op/PlotGrid/PlotMatplot.py:154-246](), [grid2op/PlotGrid/PlotMatplot.py:725-767](), [grid2op/PlotGrid/PlotMatplot.py:768-828]()

### Layout Computation

The `LayoutUtil` module computes optimal positioning for grid elements using NetworkX graph algorithms:

```mermaid
graph TB
    OBSSPACE["ObservationSpace"] --> GRAPH["NetworkX Graph"]
    GRAPH --> ALGO["Graph Layout Algorithm"]
    ALGO --> POSITIONS["Element Positions"]
    
    subgraph "Layout Algorithms"
        KAMADA["kamada_kawai_layout<br/>force-directed"]
        SPRING["spring_layout<br/>physics-based"]
    end
    
    subgraph "Position Types"
        SUB_POS["Substation Positions"]
        LOAD_POS["Load Positions"]
        GEN_POS["Generator Positions"]
        STOR_POS["Storage Positions"]
    end
    
    ALGO --> KAMADA
    ALGO --> SPRING
    POSITIONS --> SUB_POS
    POSITIONS --> LOAD_POS
    POSITIONS --> GEN_POS
    POSITIONS --> STOR_POS
```

The `layout_obs_sub_load_and_gen()` function is the primary entry point for layout computation, handling both automatic layout generation and refinement of existing layouts.

Sources: [grid2op/PlotGrid/LayoutUtil.py:56-111](), [grid2op/PlotGrid/LayoutUtil.py:152-190]()

## Information Display System

Grid2Op supports displaying various types of information on grid elements:

### Line Information Types
- **`rho`**: Thermal loading percentage (default)
- **`a`**: Current flow in amperes  
- **`p`**: Active power flow in MW
- **`v`**: Voltage magnitude in kV

### Load/Generator Information Types
- **`p`**: Active power in MW
- **`v`**: Voltage magnitude in kV

### Usage Example Pattern

```python
# Basic observation plotting
plot_helper = PlotMatplot(env.observation_space)
fig = plot_helper.plot_obs(obs, line_info="rho", load_info="p")

# Custom data projection
thermal_limits = env.get_thermal_limit()
fig = plot_helper.plot_info(line_values=thermal_limits, line_unit="A")
```

Sources: [grid2op/PlotGrid/BasePlot.py:708-856](), [grid2op/PlotGrid/BasePlot.py:62-66]()

## Episode Replay System

The `EpisodeReplay` class provides dynamic visualization of complete episodes with video export capabilities.

### Episode Replay Architecture

```mermaid
graph TB
    EPISODE_DATA["EpisodeData.from_disk()"] --> OBSERVATIONS["Observation Sequence"]
    OBSERVATIONS --> PLOT_RUNNER["PlotMatplot Instance"]
    PLOT_RUNNER --> FRAMES["Frame Generation"]
    FRAMES --> EXPORT["Video Export"]
    
    subgraph "Frame Processing"
        OBS_RENDER["plot_obs()"]
        NUMPY_CONVERT["convert_figure_to_numpy_HWC()"]
        TIMING["FPS Control"]
    end
    
    subgraph "Export Formats"
        GIF["GIF Files"]
        MP4["MP4 Videos"]
        PNG_SEQ["PNG Sequences"]
    end
    
    FRAMES --> OBS_RENDER
    OBS_RENDER --> NUMPY_CONVERT
    NUMPY_CONVERT --> TIMING
    
    EXPORT --> GIF
    EXPORT --> MP4
    EXPORT --> PNG_SEQ
```

### Key Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `replay_episode()` | Main replay function | `episode_id`, `fps`, `gif_name`, `display` |
| Frame control | Segment selection | `start_step`, `end_step` |
| Information display | Customizable data | `line_info`, `load_info`, `gen_info` |

**Video Export Process:**
1. Load episode data from disk using `EpisodeData.from_disk()`
2. Create `PlotMatplot` instance with specified dimensions
3. Iterate through observations, rendering each frame
4. Convert matplotlib figures to numpy arrays via `convert_figure_to_numpy_HWC()`
5. Export frame sequence using `imageio.mimwrite()`

Sources: [grid2op/Episode/EpisodeReplay.py:67-117](), [grid2op/Episode/EpisodeReplay.py:144-210]()

### Video Export Dependencies

The episode replay system requires additional dependencies for video generation:

- **`imageio`**: Core video writing functionality
- **`pygifsicle`**: GIF optimization (optional, reduces file size ~3x)

```python
# Usage example
episode_replay = EpisodeReplay(agent_path="logs/")
episode_replay.replay_episode(
    episode_id="000", 
    fps=2.0,
    gif_name="episode_visualization",
    start_step=0,
    end_step=100
)
```

Sources: [grid2op/Episode/EpisodeReplay.py:188-210](), [grid2op/Episode/EpisodeReplay.py:212-237]()

## Integration with Analysis Workflows

The visualization system integrates with Grid2Op's broader analysis capabilities:

### Runner Integration
Episodes generated by the `Runner` system can be directly visualized:

```mermaid
graph LR
    RUNNER["Runner.run()"] --> EPISODE_SAVE["Episode Storage"]
    EPISODE_SAVE --> EPISODE_REPLAY["EpisodeReplay"]
    EPISODE_REPLAY --> VIDEO_OUTPUT["Video Analysis"]
    
    RUNNER --> REAL_TIME["Real-time Plotting"]
    REAL_TIME --> PLOT_OBS["plot_obs()"]
```

### Performance Analysis
The visualization system supports comparative analysis through:
- **Multi-episode comparison**: Visualizing different agent strategies
- **Temporal analysis**: Tracking grid state evolution over time  
- **Statistical overlay**: Projecting computed metrics onto grid topology

Sources: [grid2op/Episode/EpisodeReplay.py:20-43](), [getting_started/test_episodereplay.py:32-43]()

---

