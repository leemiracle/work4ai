<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 7 Validation and Analysis · fetched 2026-11-22 -->

# Validation and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/plot.py](scripts/plot.py)
- [scripts/run.py](scripts/run.py)
- [scripts/run_case_studies.py](scripts/run_case_studies.py)
- [scripts/run_simulator.py](scripts/run_simulator.py)
- [scripts/run_validation_exp.py](scripts/run_validation_exp.py)

</details>



This document covers the validation and analysis capabilities of ATLAHS, which provide systematic methods to evaluate simulator accuracy and demonstrate system capabilities through predefined case studies. The validation system compares predicted simulator runtimes against measured application performance, while the analysis components generate comprehensive visualizations and performance insights.

For detailed information about running specific validation experiments, see [Validation Experiments](#7.1). For information about predefined case studies and performance comparisons, see [Case Studies](#7.2).

## Overview

The ATLAHS validation and analysis system serves three primary functions:

1. **Simulator Validation**: Compares predicted runtimes from LogGOPSim, HTSim, and AstraSim against measured application performance to quantify simulator accuracy
2. **Case Study Evaluation**: Demonstrates system capabilities through predefined scenarios including storage protocol comparisons, job allocation strategies, and simulator trade-offs  
3. **Results Analysis**: Generates comprehensive visualizations and statistical analysis of validation results and case study outcomes

## Validation Workflow

The validation process follows a systematic workflow from trace collection to accuracy analysis:

```mermaid
graph TD
    subgraph "Data Sources"
        TRACED[["Traced Applications"]]
        STORAGE[["Storage Server\nstorage2.spcl.ethz.ch"]]
    end

    subgraph "Validation Orchestration"
        RUNVAL["run_validation_exp.py\nMain validation orchestrator"]
        RUNSIM["run_simulator.py\nIndividual simulator runner"]
    end

    subgraph "Runtime Extraction"
        AIRUNTIME["get_measured_runtime_ai.py\nExtract AI runtime from nsys"]
        HPCRUNTIME["get_real_runtime_for_hpc_traces()\nExtract HPC runtime from MPI traces"]
    end

    subgraph "Simulator Execution"
        LGS["LogGOPSim\nFlow-level simulation"]
        HTSIM["HTSim\nPacket-level simulation"] 
        ASTRASIM["AstraSim\nAI training simulation"]
    end

    subgraph "Results Collection"
        MEASURED["measured.csv\nReal application runtimes"]
        LGSCV["atlahs_lgs.csv\nLGS predicted runtimes"]
        HTSIMCSV["atlahs_htsim.csv\nHTSim predicted runtimes"]
        ASTRACSV["astra_sim.csv\nAstraSim predicted runtimes"]
    end

    subgraph "Analysis"
        PLOT["plot.py\nVisualization generator"]
        VALIDATION["Validation Analysis\nAccuracy metrics & error analysis"]
    end

    TRACED --> RUNVAL
    STORAGE --> RUNVAL
    RUNVAL --> RUNSIM
    RUNVAL --> AIRUNTIME
    RUNVAL --> HPCRUNTIME
    
    RUNSIM --> LGS
    RUNSIM --> HTSIM  
    RUNSIM --> ASTRASIM

    AIRUNTIME --> MEASURED
    HPCRUNTIME --> MEASURED
    LGS --> LGSCV
    HTSIM --> HTSIMCSV
    ASTRASIM --> ASTRACSV

    MEASURED --> PLOT
    LGSCV --> PLOT
    HTSIMCSV --> PLOT
    ASTRACSV --> PLOT
    PLOT --> VALIDATION
```

**Sources:** [scripts/run_validation_exp.py:1-379](), [scripts/run_simulator.py:1-391](), [scripts/plot.py:1-741]()

## Key Components

### Validation Experiment Runner

The `run_validation_exp.py` script serves as the main orchestrator for validation experiments:

```mermaid
graph TD
    subgraph "run_validation_exp.py Functions"
        GETWORKLOADS["get_workload_dirs()\nDiscover AI/HPC workload directories"]
        GETREAL["get_real_runtime_for_workload()\nExtract measured runtime"]
        WRITEREAL["write_real_runtime_to_file()\nSave measured.csv"]
        RUNSIMS["Execute simulators\nLGS, HTSim, AstraSim"]
    end

    subgraph "Runtime Extraction Methods"
        AIREAL["get_real_runtime_for_ai_traces()\nParse nsys SQLite databases"]
        HPCREAL["get_real_runtime_for_hpc_traces()\nParse MPI trace timestamps"]
    end

    subgraph "Configuration"
        LGSCONFIG["lgs_{app_type}_config.yaml\nLogGOPS parameters"]
        ASTRACONFIG["astrasim_network.yml\nAstraSim network config"]
    end

    GETWORKLOADS --> GETREAL
    GETREAL --> AIREAL
    GETREAL --> HPCREAL
    GETREAL --> WRITEREAL
    WRITEREAL --> RUNSIMS
    LGSCONFIG --> RUNSIMS
    ASTRACONFIG --> RUNSIMS
```

**Sources:** [scripts/run_validation_exp.py:56-87](), [scripts/run_validation_exp.py:114-151](), [scripts/run_validation_exp.py:154-189](), [scripts/run_validation_exp.py:224-365]()

### Simulator Runner

The `run_simulator.py` script handles individual simulator execution and trace processing:

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `run_lgs_simulator()` | Execute LogGOPSim | Binary file + config | Predicted runtime (ns) |
| `run_astrasim_simulator()` | Execute AstraSim | Workload dir + config | Predicted runtime (cycles) |
| `convert_raw_traces_to_bin_for_ai()` | Convert AI traces | nsys reports | GOAL binary file |
| `convert_raw_traces_to_bin_for_hpc()` | Convert HPC traces | MPI traces | GOAL binary file |
| `get_pred_runtime_for_lgs_simulator()` | Parse LGS output | Simulator stdout | Max host time |

**Sources:** [scripts/run_simulator.py:121-152](), [scripts/run_simulator.py:155-199](), [scripts/run_simulator.py:285-306](), [scripts/run_simulator.py:250-282]()

## Case Studies System

The case studies demonstrate specific ATLAHS capabilities through predefined scenarios:

```mermaid
graph TD
    subgraph "Case Study Types"
        STORAGE["Storage Protocol Comparison\nUEC vs NDP performance"]
        JOBALLOC["Job Allocation Strategies\nPacked vs Random placement"]
        SIMCOMP["Simulator Comparison\nLGS vs HTSim trade-offs"]
    end

    subgraph "run_case_studies.py Functions"
        RUNSTORAGE["run_storage()\nExecute storage scenarios"]
        RUNJOB["run_job_alloc()\nExecute allocation scenarios"]
        RUNLGSHTSIM["run_lgs_vs_htsim()\nExecute simulator comparison"]
    end

    subgraph "Execution Parameters"
        TOPOLOGIES["Network Topologies\nleaf_spine_128_1os.topo\nleaf_spine_128_8os.topo"]
        PROTOCOLS["Protocol Executables\nhtsim_uec\nhtsim_ndp"]
        GOALFILES["Workload Files\nstorage.bin\nllama_packed.bin\nllama_random.bin"]
    end

    STORAGE --> RUNSTORAGE
    JOBALLOC --> RUNJOB
    SIMCOMP --> RUNLGSHTSIM

    RUNSTORAGE --> TOPOLOGIES
    RUNSTORAGE --> PROTOCOLS
    RUNSTORAGE --> GOALFILES
    RUNJOB --> TOPOLOGIES
    RUNJOB --> GOALFILES
    RUNLGSHTSIM --> TOPOLOGIES
    RUNLGSHTSIM --> GOALFILES
```

**Sources:** [scripts/run_case_studies.py:38-63](), [scripts/run_case_studies.py:64-83](), [scripts/run_case_studies.py:85-102]()

## Analysis and Visualization

The plotting system generates comprehensive visualizations for validation results and case studies:

### Validation Plots

The validation plotting functions compare predicted vs measured runtimes:

| Plot Type | Function | Purpose | Metrics Displayed |
|-----------|----------|---------|-------------------|
| AI Validation | `plot_ai_validation_exp()` | Compare AI simulators | Runtime per iteration, error percentages |
| HPC Validation | `plot_hpc_validation_exp()` | Compare HPC simulators | Total runtime, error percentages |
| Trace Size | `plot_ai_validation_exp()` | Compare trace formats | GOAL vs Chakra file sizes |

**Sources:** [scripts/plot.py:478-641](), [scripts/plot.py:351-474](), [scripts/plot.py:644-708]()

### Case Study Plots

The case study plotting functions demonstrate specific performance scenarios:

```mermaid
graph TD
    subgraph "Case Study Visualizations"
        VIOLIN["plot_four_violins()\nStorage protocol comparison\nViolin plots with statistics"]
        JOBPLOT["plot_job_allocation_case_study()\nAllocation strategy comparison\nGrouped bar charts"]
        LGSHTSIM["plot_lgs_vs_htsim()\nSimulator comparison\nRuntime & packet drops"]
    end

    subgraph "Statistical Analysis"
        MAXVALS["Maximum values\nPeak performance"]
        P99["99th percentile\nTail latency"]
        MEANS["Mean values\nAverage performance"]
        PCTDIFF["Percentage differences\nRelative performance"]
    end

    subgraph "Output Formats"
        PDF["PDF files\nHigh-resolution plots"]
        ANNOTATIONS["Text annotations\nPerformance metrics"]
    end

    VIOLIN --> MAXVALS
    VIOLIN --> P99
    VIOLIN --> MEANS
    JOBPLOT --> PCTDIFF
    LGSHTSIM --> PCTDIFF

    MAXVALS --> PDF
    P99 --> PDF
    MEANS --> PDF
    PCTDIFF --> ANNOTATIONS
```

**Sources:** [scripts/plot.py:87-165](), [scripts/plot.py:191-256](), [scripts/plot.py:258-330]()

## Data Flow and File Organization

The validation system organizes results in a structured directory hierarchy:

```
/workspace/data/
├── validation/
│   ├── ai/
│   │   ├── measured.csv          # Real AI application runtimes
│   │   ├── atlahs_lgs.csv       # LGS predicted runtimes
│   │   ├── atlahs_htsim.csv     # HTSim predicted runtimes
│   │   ├── astra_sim.csv        # AstraSim predicted runtimes
│   │   └── trace_sizes.csv      # GOAL vs Chakra size comparison
│   └── hpc/
│       ├── measured.csv          # Real HPC application runtimes
│       ├── atlahs_lgs.csv       # LGS predicted runtimes
│       └── atlahs_htsim.csv     # HTSim predicted runtimes
├── case_studies/
│   ├── case_study_storage/       # Storage protocol results
│   ├── case_study_job_alloc/     # Job allocation results
│   └── case_study_lgs_vs_htsim/  # Simulator comparison results
└── plots/
    ├── validation_ai_runtime.pdf
    ├── validation_hpc_runtime.pdf
    └── case_studies/
        ├── case_study_1.pdf      # Storage protocols
        ├── case_study_2.pdf      # LGS vs HTSim
        └── case_study_3.pdf      # Job allocation
```

**Sources:** [scripts/run_validation_exp.py:12-13](), [scripts/run_case_studies.py:10-16](), [scripts/plot.py:161-164]()

## Configuration and Parameters

The validation system uses several configuration files to control simulator behavior:

| Configuration | Purpose | Key Parameters |
|---------------|---------|----------------|
| `lgs_ai_config.yaml` | LogGOPSim for AI workloads | L=5000, o=250, g=5, G=0.04 |
| `lgs_hpc_config.yaml` | LogGOPSim for HPC workloads | L=5000, o=250, g=5, G=0.04 |
| `astrasim_network.yml` | AstraSim network configuration | NPU counts, topology settings |
| `astrasim_sys.json` | AstraSim system configuration | Hardware specifications |

The HTSim simulator parameters are configured directly in the validation scripts with topology-specific settings for link speeds, queue sizes, and routing strategies.

**Sources:** [scripts/run_validation_exp.py:14](), [scripts/run_validation_exp.py:23-24](), [scripts/run_simulator.py:23](), [scripts/run_validation_exp.py:286-304]()

---

