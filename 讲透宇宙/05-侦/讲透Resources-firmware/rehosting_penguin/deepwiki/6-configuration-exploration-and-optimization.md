<!-- source: DeepWiki mcp.deepwiki.com · repo rehosting/penguin · page 6 Configuration Exploration and Optimization · fetched 2026-11-16 -->

# Configuration Exploration and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyplugins/analysis/indiv_debug.py](pyplugins/analysis/indiv_debug.py)
- [src/penguin/__main__.py](src/penguin/__main__.py)
- [src/penguin/common.py](src/penguin/common.py)
- [src/penguin/gen_image.py](src/penguin/gen_image.py)
- [src/penguin/genetic.py](src/penguin/genetic.py)
- [src/penguin/graph_search.py](src/penguin/graph_search.py)
- [src/penguin/graphs.py](src/penguin/graphs.py)
- [src/penguin/manager.py](src/penguin/manager.py)
- [src/penguin/patch_minimizer.py](src/penguin/patch_minimizer.py)
- [src/penguin/patch_search.py](src/penguin/patch_search.py)
- [src/penguin/penguin_config/__init__.py](src/penguin/penguin_config/__init__.py)
- [src/penguin/search_utils.py](src/penguin/search_utils.py)
- [src/penguin/utils.py](src/penguin/utils.py)

</details>



## Purpose and Scope

This document describes Penguin's automated configuration exploration and optimization strategies. These systems enable automatic discovery of optimal firmware configurations through failure-mitigation loops, where the system iteratively runs configurations, identifies failures through plugin-based analysis, generates potential mitigations, and evaluates new configurations.

For information about the Plugin System that provides failure detection and mitigation capabilities, see [Plugin System](#3.5). For details on Configuration System fundamentals including schemas and patches, see [Configuration System](#3.1). For execution mechanics, see [Orchestration and Runtime](#3.4).

## Overview of Search Strategies

Penguin provides four distinct configuration optimization strategies, each with different search heuristics and convergence properties:

| Strategy | Class | File | Search Heuristic | Primary Use Case |
|----------|-------|------|------------------|------------------|
| Graph-Based Search | `ConfigurationManager` | [src/penguin/graph_search.py]() | Weighted directed graph with learned edge weights | General exploration with dependency tracking |
| Patch Search | `PatchSearch` | [src/penguin/patch_search.py]() | Multi-Armed Bandit with Thompson Sampling | Probabilistic patch combination discovery |
| Genetic Algorithm | `ConfigPopulation` | [src/penguin/genetic.py]() | Population-based evolution with crossover/mutation | Parallel exploration of solution space |
| Patch Minimizer | `PatchMinimizer` | [src/penguin/patch_minimizer.py]() | Binary/exhaustive search for minimal patch set | Reducing working configurations |

All strategies share common infrastructure for executing configurations via `PandaRunner` ([src/penguin/manager.py:156-162]()), calculating multi-dimensional scores via `calculate_score` ([src/penguin/manager.py:41-53]()), and analyzing failures through plugin-based `mitigation_providers`.

**Sources:** [src/penguin/graph_search.py:517-523](), [src/penguin/patch_search.py:14-28](), [src/penguin/genetic.py:38-54](), [src/penguin/patch_minimizer.py:35-60](), [src/penguin/manager.py:41-162]()

## Core Concepts

### Graph Node Types

The search strategies model configurations, failures, and mitigations as graph nodes with specific relationships:

```mermaid
graph LR
    Configuration["Configuration<br/>(GraphNode)"]
    Failure["Failure<br/>(GraphNode)"]
    Mitigation["Mitigation<br/>(GraphNode)"]
    
    Configuration -->|"CF: observes"| Failure
    Failure -->|"FM: mitigated by"| Mitigation
    Mitigation -->|"MC: produces"| Configuration
    Configuration -->|"CC: parent-child"| Configuration
```

**Diagram: Graph Node Relationships and Edge Types**

- **Configuration** ([src/penguin/graphs.py:106-130]()): Represents a complete system configuration with `info` dictionary containing patches, env vars, plugins, etc. Has `run` flag, `health_score`, and optional `exclusive` flag for learning runs.
- **Failure** ([src/penguin/graphs.py:132-149]()): Represents an observed problem with `type` field matching a mitigation provider (e.g., "pseudofiles", "env", "interfaces") and `info` dictionary containing failure-specific details.
- **Mitigation** ([src/penguin/graphs.py:152-167]()): Represents a potential solution with `type` matching provider, optional `exclusive` flag indicating expensive learning runs, and `patch` dictionary to apply to configuration.

**Sources:** [src/penguin/graphs.py:43-167]()

### Failure Detection and Mitigation Pipeline

```mermaid
flowchart TD
    RunConfig["PandaRunner.run()<br/>Execute Configuration"]
    AnalyzeFailures["analyze_failures()<br/>Query Mitigation Providers"]
    ParseFailures["plugin.parse_failures()<br/>Examine Output Files"]
    FindMits["find_mitigations()<br/>Query Provider"]
    GetMits["plugin.get_potential_mitigations()<br/>Generate Mitigations"]
    ImplMits["plugin.implement_mitigation()<br/>Create New Configs"]
    
    RunConfig --> AnalyzeFailures
    AnalyzeFailures --> ParseFailures
    ParseFailures -->|"List[Failure]"| FindMits
    FindMits --> GetMits
    GetMits -->|"List[Mitigation]"| ImplMits
    ImplMits -->|"List[Configuration]"| RunConfig
    
    subgraph "Plugin Interface (PenguinAnalysis)"
        ParseFailures
        GetMits
        ImplMits
    end
```

**Diagram: Failure-Mitigation Pipeline with Plugin Integration**

The pipeline operates through `mitigation_providers` obtained via `get_mitigation_providers(config)` ([src/penguin/utils.py:241-255]()), which returns a dictionary mapping failure types to plugin analysis objects implementing the `PenguinAnalysis` interface ([src/penguin/utils.py:21]()).

**Sources:** [src/penguin/search_utils.py:223-272](), [src/penguin/graph_search.py:338-384](), [src/penguin/utils.py:21-255]()

## Shared Infrastructure

### ConfigSearch Base Class

The `ConfigSearch` base class ([src/penguin/search_utils.py:214-273]()) provides shared logic for search strategies like `PatchSearch` ([src/penguin/patch_search.py:14]()) and `Genetic Algorithm` ([src/penguin/genetic.py:20]()):

- **find_mitigations()**: Looks up mitigation provider by `failure.type`, calls `get_potential_mitigations()`, and validates return types.
- **analyze_failures()**: Iterates through all mitigation providers, calls `parse_failures()` on the output directory, and aggregates results.

**Sources:** [src/penguin/search_utils.py:214-273](), [src/penguin/patch_search.py:14](), [src/penguin/genetic.py:20]()

### Configuration Execution

All strategies execute configurations through `PandaRunner().run()` ([src/penguin/manager.py:156-224]()):

1. Load and validate configuration with patches applied using `load_config` ([src/penguin/penguin_config/__init__.py:194]()).
2. Generate or retrieve cached QCOW2 image via `make_image()` ([src/penguin/gen_image.py:119]()).
3. Initialize plugins via the plugin manager.
4. Build QEMU arguments and execute via subprocess management.

**Sources:** [src/penguin/manager.py:156-224](), [src/penguin/penguin_config/__init__.py:194](), [src/penguin/gen_image.py:119]()

### Score Calculation

The `calculate_score()` function ([src/penguin/manager.py:41-153]()) computes multi-dimensional fitness from output files:

| Metric | Source File | Description |
|--------|-------------|-------------|
| `execs` | `health_final.yaml` | Number of process executions (`nexecs`) |
| `bound_sockets` | `health_final.yaml` | Network sockets bound (`nbound_sockets`) |
| `devices_accessed` | `health_final.yaml` | Unique device files accessed (`nuniquedevs`) |
| `processes_run` | `coverage.csv` | Unique processes executed |
| `modules_loaded` | `coverage.csv` | Kernel modules loaded |
| `blocks_covered` | `coverage.csv` | Code blocks covered (module/offset pairs) |
| `script_lines_covered` | `shell_cov.csv` | Init script lines executed |
| `nopanic` | `console.log` | Binary: 1 if no "Kernel panic" found |
| `blocked_signals` | `core_config.yaml` | Negative count of signals blocked |

**Sources:** [src/penguin/manager.py:28-153](), [src/penguin/patch_minimizer.py:312-316]()

## Graph-Based Search

### ConfigurationGraph Structure

`ConfigurationGraph` ([src/penguin/graphs.py:170-224]()) maintains a directed graph using NetworkX with four edge types: CC (Configuration→Configuration), CF (Configuration→Failure), FM (Failure→Mitigation), and MC (Mitigation→Configuration).

```mermaid
graph TD
    Base["Configuration<br/>baseline<br/>run=True, health=1000"]
    InitFail["Failure<br/>missing init"]
    InitMit1["Mitigation<br/>init=/sbin/init"]
    Config1["Configuration<br/>init=/sbin/init<br/>run=True, health=5200"]
    Fail1["Failure<br/>missing /dev/mtd0"]
    Mit1["Mitigation<br/>add pseudofile"]
    NewConfig["Configuration<br/>with mtd0<br/>run=False"]
    
    Base -->|"CF"| InitFail
    InitFail -->|"FM<br/>weight=4200"| InitMit1
    InitMit1 -->|"MC"| Config1
    Base -->|"CC"| Config1
    
    Config1 -->|"CF"| Fail1
    Fail1 -->|"FM"| Mit1
    Mit1 -->|"MC"| NewConfig
    Config1 -->|"CC"| NewConfig
```

**Diagram: ConfigurationGraph Structure with Edge Weights**

**Sources:** [src/penguin/graphs.py:170-224](), [src/penguin/graphs.py:305-431]()

### Weight Learning and Selection

The graph learns edge weights from observed health scores. Selection of the next configuration uses `calculate_expected_config_health()` ([src/penguin/graphs.py:1078-1160]()), factoring in learned `fm_weight`, `global_mitigation_weight` ([src/penguin/graphs.py:13-40]()), and bonuses for new failures or exclusive configurations.

**Sources:** [src/penguin/graphs.py:1078-1160](), [src/penguin/graphs.py:13-40]()

## Patch Search with Multi-Armed Bandit

### MABWeightedSet Implementation

`MABWeightedSet` ([src/penguin/search_utils.py:10-32]()) models patch selection using Thompson Sampling with a Beta distribution. Each solution tracks `alpha` (success) and `beta` (failure) parameters ([src/penguin/search_utils.py:70-76]()).

### Selection and Updates

`probabilistic_mitigation_selection()` ([src/penguin/search_utils.py:78-129]()) selects solutions probabilistically. After a run, `report_result()` ([src/penguin/search_utils.py:166-202]()) updates parameters based on whether the final score exceeded the `observed_scores` average.

**Sources:** [src/penguin/search_utils.py:10-202]()

## Genetic Algorithm Search

### Chromosome and Gene Pool

A `ConfigChromosome` ([src/penguin/genetic.py:333-398]()) is a set of `MitigationPatch` genes. The `GenePool` ([src/penguin/genetic.py:287-331]()) tracks all discovered mitigations categorized by the failure they address.

### Genetic Operators

`ga_search` ([src/penguin/genetic.py:38-197]()) implements the evolution loop:
- **Selection**: Rank-based selection of parent configurations ([src/penguin/genetic.py:588-626]()).
- **Crossover**: Mixing genes from two parents to create children ([src/penguin/genetic.py:628-678]()).
- **Mutation**: Randomly replacing genes with others from the pool ([src/penguin/genetic.py:680-734]()).

**Sources:** [src/penguin/genetic.py:38-734]()

## Patch Minimizer

### Minimization Strategies

`PatchMinimizer` ([src/penguin/patch_minimizer.py:35-116]()) reduces a working configuration to its minimal necessary components. It supports binary search ([src/penguin/patch_minimizer.py:700-739]()) and exhaustive search ([src/penguin/patch_minimizer.py:741-763]()) modes.

### Verification Targets

Minimization is guided by `minimization_target` ([src/penguin/patch_minimizer.py:32]()), verifying viability through methods like `verify_www_started` ([src/penguin/patch_minimizer.py:418]()) or `verify_coverage` ([src/penguin/patch_minimizer.py:473]()).

**Sources:** [src/penguin/patch_minimizer.py:32-763]()

---

