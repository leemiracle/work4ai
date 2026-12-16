<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 5 Analysis Tools · fetched 2026-11-22 -->

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/buildstack.py](tools/buildstack.py)
- [tools/cpistack.py](tools/cpistack.py)
- [tools/cpistack_items.py](tools/cpistack_items.py)
- [tools/cpistack_results.py](tools/cpistack_results.py)
- [tools/dumpstats.py](tools/dumpstats.py)
- [tools/gen_topology.py](tools/gen_topology.py)
- [tools/gnuplot.py](tools/gnuplot.py)
- [tools/mcpat.py](tools/mcpat.py)
- [tools/sniper_config.py](tools/sniper_config.py)
- [tools/sniper_lib.py](tools/sniper_lib.py)
- [tools/sniper_stats.py](tools/sniper_stats.py)
- [tools/sniper_stats_compat.py](tools/sniper_stats_compat.py)
- [tools/sniper_stats_db.py](tools/sniper_stats_db.py)
- [tools/sniper_stats_jobid.py](tools/sniper_stats_jobid.py)
- [tools/sniper_stats_sqlite.py](tools/sniper_stats_sqlite.py)
- [tools/viz/css/visualization.css](tools/viz/css/visualization.css)
- [tools/viz/images/sniperlogo.png](tools/viz/images/sniperlogo.png)
- [tools/viz/index.html](tools/viz/index.html)
- [tools/viz/level2.py](tools/viz/level2.py)
- [tools/viz/level3.py](tools/viz/level3.py)
- [tools/viz/levels/level2/cyclestacks.html](tools/viz/levels/level2/cyclestacks.html)
- [tools/viz/levels/level2/mcpatviz.html](tools/viz/levels/level2/mcpatviz.html)
- [tools/viz/levels/level3/level3.html](tools/viz/levels/level3/level3.html)
- [tools/viz/levels/topology/topology.html](tools/viz/levels/topology/topology.html)
- [tools/viz/rickshaw/src/css/extensions.css](tools/viz/rickshaw/src/css/extensions.css)
- [tools/viz/scripts/header.js](tools/viz/scripts/header.js)
- [tools/viz/topology.py](tools/viz/topology.py)
- [tools/viz/viz.py](tools/viz/viz.py)

</details>



This page provides an overview of the various tools available in Sniper for analyzing simulation results. These tools help researchers understand performance bottlenecks, energy consumption patterns, and other aspects of the simulated system to gain insights into architectural design choices.

For instructions on running simulations, see [Running Simulations](#2.2).

## Overview of Analysis Tools

The Sniper simulator includes a comprehensive set of analysis tools that work together to help interpret simulation results:

```mermaid
graph TD
    SimResults["Simulation Results"] --> CPI["CPI Stack Analysis"]
    SimResults --> McPAT["McPAT Power Analysis"]
    SimResults --> Viz["Visualization Tools"]
    SimResults --> Stats["Statistics Tools"]
    
    CPI --> CpiViz["CPI Stack Visualization"]
    McPAT --> PowerViz["Power/Energy Visualization"]
    
    subgraph "Visualization Levels"
        Viz --> Level1["Level 1: Basic Statistics"]
        Viz --> Level2["Level 2: Time-based Analysis"]
        Viz --> Level3["Level 3: 3D Visualization"]
        Viz --> Topo["Topology Visualization"]
    end
```

Sources: [tools/viz/viz.py:20-149](), [tools/cpistack.py:1-193](), [tools/mcpat.py:3-40]()

## CPI Stack Analysis

CPI (Cycles Per Instruction) stack analysis is a technique for breaking down where processor cycles are spent during program execution. It provides insights into performance bottlenecks by categorizing cycles into different components.

### How CPI Stack Analysis Works

```mermaid
flowchart LR
    stats["SniperStats"] --> cpidata["CpiData: Data Collection"]
    cpidata --> cpistack["cpistack_compute"]
    cpiitems["CpiItems: Component Definition"] --> cpistack
    cpistack --> cpiresults["CpiResults: Result Formatting"]
    cpiresults --> viz["Visualization"]
    cpiresults --> output["output_cpistack_text"]
```

The CPI stack analysis process consists of several steps:
1. Collecting cycle data from simulation statistics using `CpiData` [tools/cpistack_data.py]().
2. Categorizing cycles into components defined in `CpiItems` [tools/cpistack_items.py:125-133]().
3. Calculating the contribution of each component to overall CPI via `cpistack_compute` [tools/cpistack.py:15-32]().
4. Formatting results for visualization or textual output [tools/cpistack.py:35-50]().

For details, see [CPI Stack Analysis](#5.1).

Sources: [tools/cpistack.py:14-33](), [tools/cpistack_items.py:3-42](), [tools/cpistack_results.py:2-44]()

### CPI Stack Components

```mermaid
graph TD
    CPI["CPI Stack Components"] --> Compute["Compute"]
    CPI --> Memory["Memory"]
    CPI --> Sync["Synchronization"]
    
    Compute --> Base["base"]
    Compute --> Branch["branch"]
    Compute --> Issue["dispatch_width"]
    Compute --> Depend["depend"]
    
    Memory --> ITLB["itlb"]
    Memory --> DTLB["dtlb"]
    Memory --> IFetch["ifetch"]
    Memory --> Mem["mem"]
    
    Mem --> L1D["l1d"]
    Mem --> L2["l2"]
    Mem --> L3["l3"]
    Mem --> DRAM["dram"]
    
    Sync --> Futex["futex"]
    Sync --> Mutex["mutex"]
    Sync --> Barrier["barrier"]
```

The CPI stack breaks down execution time into various components, including:
- **Compute**: Base computation, dispatch width limitations, and functional unit dependencies [tools/cpistack_items.py:109-111]().
- **Memory**: Cache accesses (L1/L2/L3), DRAM accesses, and TLB misses [tools/cpistack_items.py:41-52]().
- **Synchronization**: Mutex operations, barriers, and futex calls [tools/cpistack_items.py:78-91]().

Sources: [tools/cpistack_items.py:2-101]()

## Power and Energy Analysis with McPAT

Sniper integrates with McPAT (Multicore Power, Area, and Timing) for power and energy estimation. This integration allows researchers to evaluate the energy efficiency of different architectural configurations.

### How McPAT Analysis Works

```mermaid
flowchart LR
    stats["SniperStats"] --> edit_XML["edit_XML: Generate McPAT XML"]
    edit_XML --> mcpat_run["mcpat_run: Run McPAT Tool"]
    mcpat_run --> parse_output["Parse McPAT Output"]
    parse_output --> power_dat["power_dat: Power Stack"]
    power_dat --> viz["Visualization"]
    power_dat --> output["Text/CSV Output"]
```

The McPAT analysis process consists of several steps:
1. Generating XML input for McPAT based on simulation statistics via `edit_XML` [tools/mcpat.py:135]().
2. Running the McPAT binary via `mcpat_run` [tools/mcpat.py:98-100]().
3. Parsing McPAT output to extract power and energy data [tools/mcpat.py:143-192]().
4. Computing DRAM power separately using `compute_dram_power` [tools/mcpat.py:43-67]().

For details, see [Power and Energy Estimation](#5.2).

Sources: [tools/mcpat.py:78-97](), [tools/mcpat.py:127-207]()

## Visualization Tools

Sniper includes several visualization tools that provide different views of the simulation results, from high-level overviews to detailed time-based analyses.

### Visualization Levels

```mermaid
flowchart TD
    Viz["viz.py"] --> Level1["level1.py: Basic Statistics"]
    Viz --> Level2["level2.py: Time-Based Analysis"]
    Viz --> Level3["level3.py: 3D Visualization"]
    Viz --> Topo["topology.py: Visualization"]
    
    Level2 --> CpiViz["cyclestacks.html"]
    Level2 --> PowerViz["mcpatviz.html"]
    
    Level3 --> WebGL["level3.html: 3D IPC"]
    
    Topo --> SVG["gen_topology.py: SVG Output"]
```

The visualization pipeline in `viz.py` coordinates multiple analysis scripts to generate a web-based interface [tools/viz/viz.py:144-149]().

### Level 2: Time-Based Analysis
Level 2 visualization provides time-based analysis of metrics like CPI stacks and power [tools/viz/level2.py:90-161](). It supports normalized views and absolute CPI values [tools/viz/levels/level2/cyclestacks.html:106-110]().

### Level 3: 3D Visualization
Level 3 provides a 3D view of IPC across time and cores using WebGL [tools/viz/level3.py:18-169]().

### Topology Visualization
The `gen_topology.py` script generates SVG or text representations of the simulated hardware layout, including core-to-cache mappings [tools/gen_topology.py:6-64]().

For details, see [Visualization Tools](#5.3).

Sources: [tools/viz/viz.py:19-180](), [tools/viz/level2.py:10-39](), [tools/gen_topology.py:63-102]()

## Statistics Tools

Sniper collects comprehensive statistics during simulation, managed by the `SniperStats` factory which handles different backend formats [tools/sniper_stats.py:53-67]().

### Statistics Collection Architecture

```mermaid
flowchart LR
    Simulator["Simulator Core"] --> StatsDB["sim.stats.sqlite3"]
    StatsDB --> SnStats["SniperStats Factory"]
    
    SnStats --> SQLite["SniperStatsSqlite"]
    SnStats --> BDB["SniperStatsDb"]
    SnStats --> Compat["SniperStatsCompat"]
    
    subgraph "Access Tools"
        SnLib["sniper_lib.py"]
        DumpStats["dumpstats.py"]
    end
    
    SnStats --> SnLib
    SnLib --> DumpStats
```

The statistics system supports:
- **SQLite Backend**: `SniperStatsSqlite` [tools/sniper_stats_sqlite.py]().
- **Legacy/Compat Backend**: `SniperStatsCompat` [tools/sniper_stats_compat.py]().
- **Dump Utility**: `dumpstats.py` for listing snapshots, markers, and events [tools/dumpstats.py:73-121]().

Sources: [tools/sniper_stats.py:1-67](), [tools/sniper_lib.py:40-58](), [tools/dumpstats.py:5-60]()

## Summary

| Tool | Purpose | Key Features |
|------|---------|--------------|
| `cpistack.py` | Identify performance bottlenecks | Component breakdown, text/graph output |
| `mcpat.py` | Estimate power and energy | McPAT XML generation, DRAM power modeling |
| `viz.py` | Interactive result exploration | Web-based 2D/3D visualizations |
| `dumpstats.py` | Access raw simulation data | Event/Marker listing, snapshot diffs |
| `gen_topology.py` | Visualize hardware layout | SVG generation of cache hierarchy |

Sources: [tools/sniper_lib.py:25-59](), [tools/cpistack.py:123-183](), [tools/mcpat.py:127-142]()

---

