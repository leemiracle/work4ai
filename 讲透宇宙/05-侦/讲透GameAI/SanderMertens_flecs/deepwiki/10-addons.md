<!-- source: DeepWiki mcp.deepwiki.com · repo SanderMertens/flecs · page 10 Addons · fetched 2026-11-12 -->

# Addons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/pages.yml
- README.md
- docs/BuildingFlecs.md
- docs/Docs.md
- docs/cfg/Doxyfile
- include/flecs/private/addon_defines.h
- include/flecs/private/addons.h
- project.json
- src/addons/constraint_traits/constraint_traits.h
- src/addons/stats/monitor.c

</details>



Flecs addons are optional modular extensions that add specialized functionality to the core ECS engine. Addons are conditionally compiled using preprocessor macros, allowing applications to include only the features they need. This page provides an overview of the addon system architecture and build configuration.

For detailed information about specific addon categories, see the child pages:
- [Units](#10.1) — Unit annotation system and dimensional analysis.
- [Statistics and Metrics](#10.2) — Stats collection, monitoring, and alerts.
- [Modules](#10.3) — Module system, imports, and entity documentation.

## Addon System Overview

The Flecs addon ecosystem provides functionality across several categories. The core configuration and inclusion of these addons are managed in [include/flecs/private/addons.h:1-193]().

| Category | Addons | Macro |
|----------|--------|-------|
| **Core Systems** | System, Pipeline, Timer | `FLECS_SYSTEM`, `FLECS_PIPELINE`, `FLECS_TIMER` |
| **Reflection** | Meta, Units, Doc | `FLECS_META`, `FLECS_UNITS`, `FLECS_DOC` |
| **Serialization** | JSON, Script, Parser | `FLECS_JSON`, `FLECS_SCRIPT`, `FLECS_PARSER` |
| **Remote Access** | Http, Rest | `FLECS_HTTP`, `FLECS_REST` |
| **Monitoring** | Stats, Metrics, Alerts | `FLECS_STATS`, `FLECS_METRICS`, `FLECS_ALERTS` |
| **Platform** | App, OS API Impl | `FLECS_APP`, `FLECS_OS_API_IMPL` |

Sources: [include/flecs/private/addons.h:11-180](), [project.json:13-44]()

### Addon Dependency Structure

Addons often depend on one another. These dependencies are automatically resolved in [include/flecs/private/addon_defines.h:103-266](). For example, enabling `FLECS_REST` automatically enables `FLECS_HTTP`, `FLECS_JSON`, and `FLECS_PIPELINE` [include/flecs/private/addon_defines.h:112-122]().

```mermaid
graph TD
    subgraph "Core Addons"
        Module["FLECS_MODULE<br/>src/addons/module.c"]
        System["FLECS_SYSTEM<br/>src/addons/system.c"]
        Pipeline["FLECS_PIPELINE<br/>src/addons/pipeline.c"]
        Timer["FLECS_TIMER<br/>src/addons/timer.c"]
    end
    
    subgraph "Reflection & Data"
        Meta["FLECS_META<br/>src/addons/meta/"]
        Units["FLECS_UNITS<br/>src/addons/units.c"]
        JSON["FLECS_JSON<br/>src/addons/json/"]
    end
    
    subgraph "Monitoring"
        Stats["FLECS_STATS<br/>src/addons/stats/"]
        Metrics["FLECS_METRICS<br/>src/addons/metrics.c"]
        Alerts["FLECS_ALERTS<br/>src/addons/alerts.c"]
    end
    
    System --> Pipeline
    Pipeline --> Timer
    Module --> Meta
    Meta --> Units
    Meta --> JSON
    Stats --> Metrics
    Metrics --> Alerts
    
    style Module stroke-dasharray: 5 5
```

Sources: [include/flecs/private/addon_defines.h:103-266](), [include/flecs/private/addons.h:1-193]()

## Build Configuration

Addons are conditionally compiled. By default, the standard distribution ([distr/flecs.c]()) includes all addons [project.json:7-9]().

### Customizing the Build

To exclude addons, you can use the `FLECS_NO_` prefix macros. If a required dependency is missing, the build will trigger an `#error` [include/flecs/private/addons.h:16-20]().

- **Amalgamation Options**: The `project.json` defines a `flecs_no_addons` target which disables 32+ optional features to minimize binary size [project.json:10-46]().
- **Dependency Resolution**: If you enable a high-level addon like `FLECS_STATS`, the system ensures `FLECS_MODULE`, `FLECS_PIPELINE`, and `FLECS_TIMER` are also defined [include/flecs/private/addon_defines.h:151-161]().

Sources: [project.json:10-46](), [include/flecs/private/addon_defines.h:11-101](), [include/flecs/private/addons.h:16-180]()

## Addon Categories

### Monitoring and Performance
The monitoring stack allows for real-time inspection of the ECS world.
- **Stats** (`FLECS_STATS`): Collects world and system performance data using the `FlecsStats` component [src/addons/stats/monitor.c:12]().
- **Metrics** (`FLECS_METRICS`): Provides gauges and counters for user-defined data, often used with `FLECS_UNITS` for dimensional analysis.
- **Alerts** (`FLECS_ALERTS`): Monitors queries for specific conditions and triggers notifications.

For details, see [Statistics and Metrics](#10.2).

Sources: [src/addons/stats/monitor.c:8-36](), [include/flecs/private/addon_defines.h:124-137]()

### Reflection and Serialization
These addons bridge the gap between C/C++ types and runtime data.
- **Meta** (`FLECS_META`): The foundation for type reflection, enabling other addons like JSON and Script to understand component layouts.
- **JSON** (`FLECS_JSON`): Provides functions to serialize entities and worlds to JSON strings.
- **Units** (`FLECS_UNITS`): Allows annotating components with physical units (e.g., Meters, Seconds) [src/addons/units.c:1-14]().

For details, see [Units](#10.1) and [Meta and Serialization](#page:9).

Sources: [include/flecs/private/addon_defines.h:178-215](), [src/addons/units.c:8-14]()

### Organization and Logic
- **Modules** (`FLECS_MODULE`): Allows grouping entities, components, and systems into namespaces [include/flecs/private/addons.h:174-179]().
- **Systems & Pipeline** (`FLECS_SYSTEM`, `FLECS_PIPELINE`): The standard way to execute logic across archetypes.

For details, see [Modules](#10.3) and [Systems and Pipeline](#page:5).

Sources: [include/flecs/private/addon_defines.h:217-240](), [include/flecs/private/addons.h:71-83]()

## Addon Initialization Flow

Addons typically register their own components and systems during the world initialization or via an explicit import function.

```mermaid
graph LR
    WorldInit["ecs_init()<br/>src/world.c"] --> Bootstrap["flecs_bootstrap()<br/>src/bootstrap.c"]
    Bootstrap --> AddonCheck["Check FLECS_... Macros<br/>include/flecs/private/addons.h"]
    
    subgraph "Addon Initialization"
        StatsInit["flecs_stats_api_import()<br/>src/addons/stats/monitor.c:250"]
        MetaInit["flecs_meta_init()<br/>src/addons/meta/meta.c"]
        UnitsInit["FlecsUnitsImport()<br/>src/addons/units.c"]
    end
    
    AddonCheck --> StatsInit
    AddonCheck --> MetaInit
    MetaInit --> UnitsInit
```

Sources: [src/addons/stats/monitor.c:250-265](), [include/flecs/private/addons.h:1-193](), [include/flecs/private/addon_defines.h:202-209]()

---

