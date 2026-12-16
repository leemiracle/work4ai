<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fig/taccl_workflow_main.png](fig/taccl_workflow_main.png)
- [setup.py](setup.py)

</details>



TACCL (Tool for Algorithm Construction for Collectives) is a tool for generating optimized collective communication algorithms for distributed computing environments. This page introduces TACCL's architecture, components, and workflow.

## Purpose and Scope

TACCL creates efficient data transfer algorithms for collective communication operations (AllGather, AllToAll, AllReduce) on specific hardware configurations. Unlike generic algorithms that may not fully utilize available hardware, TACCL produces custom algorithms tailored to specific topologies. It employs a human-in-the-loop approach where users provide "communication sketches" to guide algorithm synthesis.

For detailed information about collective operations, see [Collective Communications](#3.1).
For information about network topology definitions, see [Topologies](#3.2).
For explanations of communication sketches, see [Communication Sketches](#3.3).

## System Architecture

TACCL System Architecture

```mermaid
graph TD
    User["User"] -->|"Defines"| Topology["Topology Configuration<br>(JSON)"]
    User -->|"Creates"| Sketch["Communication Sketch<br>(JSON)"]
    
    Topology -->|"Input to"| TacclSolve["taccl solve<br>(cli/solve.py)"]
    Sketch -->|"Input to"| TacclSolve
    
    TacclSolve -->|"Uses"| KnownTopologies["Known Topologies<br>(cli/known_topologies.py)"]
    TacclSolve -->|"Uses"| KnownCollectives["Known Collectives<br>(cli/known_collectives.py)"]
    TacclSolve -->|"Uses"| Common["Common Utilities<br>(cli/common.py)"]
    
    TacclSolve -->|"Creates"| Algorithm["Algorithm<br>(algorithm.py)"]
    KnownCollectives -->|"Defines"| Collectives["Collectives<br>(collectives.py)"]
    
    Algorithm -->|"Input to"| TacclNcclize["taccl ncclize<br>(cli/ncclize.py)"]
    TacclNcclize -->|"Uses"| Common
    TacclNcclize -->|"Produces"| TACCL_EF["TACCL-EF File<br>(XML)"]
    
    Algorithm -->|"Can be used by"| TacclCombine["taccl combine<br>Command"]
    TacclCombine -->|"Creates combined"| Algorithm
    
    TACCL_EF -->|"Executed by"| MSCCL["MSCCL Runtime"]
    MSCCL -->|"Runs on"| Hardware["Hardware<br>(GPUs, NICs)"]
```

Sources: [README.md:1-104]()

## Workflow

TACCL Workflow Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        Topo["Topology File<br>(JSON)"]
        Sketch["Sketch File<br>(JSON)"]
    end
    
    subgraph "SolvePhase"
        Parse["Parse Files"]
        BuildTopo["Build Topology"]
        BuildCollective["Build Collective"]
        Optimize["Optimize Algorithm"]
    end
    
    subgraph "NcclizePhase"
        Lower["Lower to TACCL-EF"]
        Encode["Encode as XML"]
    end
    
    subgraph "Execution"
        MSCCL["MSCCL Runtime"]
        HW["Hardware Execution"]
    end
    
    Topo --> Parse
    Sketch --> Parse
    
    Parse --> BuildTopo
    Parse --> BuildCollective
    
    BuildTopo --> Optimize
    BuildCollective --> Optimize
    
    Optimize --> Lower
    Lower --> Encode
    
    Encode --> MSCCL
    MSCCL --> HW
```

Sources: [README.md:29-79]()

## Core Components and Data Model

TACCL Core Component Model

```mermaid
classDiagram
    class Collective {
        -name: str
        -num_nodes: int
        -chunks: list
        -ranks: list
        +precondition()
        +postcondition()
    }
    
    class Algorithm {
        -name: str
        -collective: Collective
        -topology: Topology
        -steps: list
        +check_implements()
        +make_implementation()
    }
    
    class Step {
        +rounds: int
        +sends: list
    }
    
    class Topology {
        -name: str
        -links: matrix
        -bandwidths: matrix
        +num_nodes()
    }
    
    class OptimizationEngine {
        +TacclRouting
        +HeuristicOrderer
        +TacclScheduler
    }
    
    Algorithm o-- Step: contains
    Algorithm --> Collective: references
    Algorithm --> Topology: uses
    
    OptimizationEngine --> Algorithm: produces
```

Sources: [README.md:12-13]()

### Topology Definition

A `Topology` defines the hardware configuration on which collective communication will run. It includes:

- Connection patterns between GPUs
- Bandwidth and latency characteristics of links
- Number of GPUs and NICs per node

TACCL supports several predefined topologies (DGX2, NDv2, HubAndSpoke) and custom topologies.

The topology file specifies parameters including:
- `alpha`: Latency cost
- `betas`: Bandwidth costs
- `invbws`: Inverse bandwidth values
- `nics_per_node`: Number of NICs per node
- `remote_invbw`: Inverse bandwidth for remote connections
- `remote_alpha`: Latency for remote connections
- `remote_beta`: Bandwidth cost for remote connections

Sources: [README.md:54-58]()

### Communication Sketches

Communication sketches guide algorithm synthesis by:

1. Creating a logical topology that determines node connections
2. Annotating links which form a switch
3. Annotating symmetry planes in the topology

These sketches allow domain experts to influence algorithm generation based on hardware knowledge. Example sketches are provided in the `taccl/examples/sketch` directory.

Sources: [README.md:60-66]()

### Algorithm Generation

The `taccl solve` command generates an `Algorithm` based on topology and sketch inputs through these steps:

1. Parses topology and sketch files
2. Builds `Topology` and `Collective` objects
3. Optimizes routes through `TacclRouting`
4. Orders chunks using `HeuristicOrderer`
5. Schedules transfers with `TacclScheduler`
6. Outputs an algorithm in JSON format

Command structure:
```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> -o <output.json>
```

For complex collectives like AllReduce, the `taccl combine` command can combine simpler algorithms.

Sources: [README.md:31-51]()

### Conversion to Execution Format

The `taccl ncclize` command converts the algorithm to TACCL-EF (Execution Format), an XML file describing GPU data transfer schedules:

```
taccl ncclize <algorithm.json> --instances <instances>
```

The `instances` parameter determines the channel multiplication factor for sends and receives.

Sources: [README.md:68-72]()

### Integration with MSCCL

TACCL-EF files are executed using the MSCCL (Microsoft Collective Communication Library) runtime. The MSCCL integration enables:

- Execution on actual hardware
- Integration with frameworks like PyTorch and TensorFlow through the MSCCL toolkit
- Benchmarking using nccl-tests

Sources: [README.md:74-79]()

## Installation and Basic Usage

TACCL requires Gurobi for solving optimization problems. Installation steps:

```
conda config --add channels http://conda.anaconda.org/gurobi
conda install -c conda-forge gurobi -y
<command to add Gurobi license>
pip install .
```

The main dependencies include:
- gurobipy (optimization solver)
- z3-solver (constraint solver)
- lxml (XML processing)
- numpy (numerical operations)

Basic usage workflow:
1. Define topology and sketch files
2. Generate algorithm with `taccl solve`
3. (Optional) Combine algorithms for complex collectives with `taccl combine`
4. Convert to TACCL-EF with `taccl ncclize`
5. Execute with MSCCL runtime

For detailed installation instructions, see [Installation](#2).
For command-line interface documentation, see [Command-Line Interface](#4).

Sources: [README.md:15-28](), [setup.py:1-24]()

## Optimization Process

TACCL's algorithm generation involves three main optimization steps:

1. **Routing**: Determines optimal paths for data chunks to travel through the network
2. **Ordering**: Decides the sequence in which chunks should be transmitted
3. **Scheduling**: Creates a detailed schedule of GPU data transfers

This optimization process balances performance factors including bandwidth utilization, communication latency, and resource contention.

Sources: [README.md:12-13]()

---

