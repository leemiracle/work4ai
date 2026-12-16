# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing TACCL (Tool for Algorithm Construction for Collectives). TACCL is a tool for generating efficient algorithms for collective communications on specific hardware configurations. This page covers the installation process and requirements.

For information about using TACCL after installation, please refer to the [Command-Line Interface](#4) documentation.

## System Requirements

TACCL has the following requirements:

- **Python**: Version 3.6 or later
- **Gurobi Optimizer**: Required for solving optimization problems during algorithm synthesis
- **Dependencies**: Several Python packages (see dependency list below)

Sources: [setup.py:23]()

## Installation Process

The installation of TACCL involves three main steps: setting up an environment, installing and configuring Gurobi, and installing TACCL itself.

### Installation Workflow

```mermaid
flowchart TD
    StartInstall["Start Installation"] --> SetupEnv["Setup Python Environment"]
    SetupEnv --> InstallGurobi["Install Gurobi"]
    InstallGurobi --> GurobiLicense["Obtain & Apply Gurobi License"]
    GurobiLicense --> InstallTACCL["Install TACCL Package"]
    InstallTACCL --> Verify["Verify Installation"]
    Verify --> EndInstall["Installation Complete"]
```

Sources: [README.md:15-26]()

### 1. Setting Up the Environment

We recommend using Anaconda to manage your Python environment for TACCL. This helps isolate dependencies and avoid conflicts.

```bash
# Create a new conda environment for TACCL
conda create -n taccl python=3.8
# Activate the environment
conda activate taccl
```

### 2. Installing Gurobi

TACCL uses Gurobi to solve optimization problems. Follow these steps:

1. Obtain a Gurobi license from the Gurobi website
2. Install Gurobi in your conda environment:

```bash
conda config --add channels http://conda.anaconda.org/gurobi
conda install -c conda-forge gurobi -y
# Replace with your actual Gurobi license activation command
```

Sources: [README.md:15-22]()

### 3. Installing TACCL

Once Gurobi is set up, install TACCL and its dependencies:

```bash
# Clone the repository (if needed)
git clone https://github.com/microsoft/taccl.git
cd taccl
# Install TACCL
pip install .
```

This will install TACCL along with all required dependencies listed in the setup.py file.

Sources: [README.md:23-26](), [setup.py:15-22]()

## TACCL Dependencies

The following table outlines the major dependencies of TACCL and their purposes:

| Dependency | Purpose |
|------------|---------|
| gurobipy | Optimization solver used for algorithm synthesis |
| z3-solver | SMT solver used for constraint solving |
| argcomplete | Command-line argument completion |
| lxml | XML processing for TACCL-EF format |
| numpy | Numerical computing for algorithm optimization |

```mermaid
graph TD
    TACCLApp["TACCL Application"]
    TACCLApp -->|"uses"| GurobiOpt["Gurobi Optimizer"]
    TACCLApp -->|"uses"| Z3Solver["Z3 Solver"]
    TACCLApp -->|"uses"| NumPyLib["NumPy"]
    TACCLApp -->|"uses"| LXMLLib["LXML Library"]
    TACCLApp -->|"uses"| ArgCompLib["ArgComplete"]
    
    subgraph "ExternalDependencies"
        GurobiOpt
        Z3Solver
        NumPyLib
        LXMLLib
        ArgCompLib
    end
    
    UserNode["User"] -->|"installs"| TACCLApp
    UserNode -->|"obtains license for"| GurobiOpt
```

Sources: [setup.py:15-22]()

## TACCL Installation Structure

The following diagram shows how the installation process connects to the TACCL codebase components:

```mermaid
graph TD
    SetupPy["setup.py"] -->|"defines dependencies"| Deps["Dependencies"]
    Deps -->|"includes"| Gurobi["gurobipy"]
    Deps -->|"includes"| Z3["z3-solver"]
    Deps -->|"includes"| Numpy["numpy"]
    Deps -->|"includes"| LXML["lxml"]
    Deps -->|"includes"| ArgComp["argcomplete"]
    
    SetupPy -->|"defines"| EntryPoint["taccl/__main__.py"]
    EntryPoint -->|"dispatches to"| CLICommands["CLI Commands"]
    CLICommands -->|"includes"| SolvePy["taccl/cli/solve.py"]
    CLICommands -->|"includes"| NcclizePy["taccl/cli/ncclize.py"]
    CLICommands -->|"includes"| CombinePy["taccl/cli/combine.py"]
    
    UserNode["User"] -->|"runs"| PipInstall["pip install ."]
    PipInstall -->|"executes"| SetupPy
```

Sources: [setup.py:6-24]()

## Verifying Installation

To verify that TACCL has been installed correctly, run a simple command:

```bash
taccl --help
```

You can also try running one of the examples provided in the repository:

```bash
cd taccl/examples
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This should generate an algorithm for Allgather on a DGX2 topology configuration.

Sources: [README.md:38-42]()

## Next Steps

After installing TACCL, you can:
- Learn about [Core Concepts](#3) to understand how TACCL works
- Check out the [Command-Line Interface](#4) for usage instructions
- Explore [Examples](#6) to see TACCL in action
- View [Input Formats](#5) to understand how to define topologies and sketches

## Troubleshooting

### Common Issues

1. **Gurobi License Issues**
   - Ensure you've correctly installed and activated your Gurobi license
   - Verify that the license is valid for your Gurobi version

2. **Dependency Conflicts**
   - If experiencing dependency conflicts, try installing TACCL in a fresh conda environment

3. **Python Version Compatibility**
   - TACCL requires Python 3.6 or later. If using an older version, you'll need to upgrade

4. **Installation Path Issues**
   - If the `taccl` command is not found after installation, check your PATH environment variable

Sources: [README.md:15-26](), [setup.py:23]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [taccl/algorithm.py](taccl/algorithm.py)
- [taccl/collectives.py](taccl/collectives.py)

</details>



This page explains the fundamental concepts and principles that form the foundation of TACCL (Tool for Algorithm Construction for Collectives). Understanding these core concepts is essential for effectively using TACCL to generate optimized collective communication algorithms.

For specific details about different collective operations, see [Collective Communications](#3.1). For information about defining network topologies, see [Topologies](#3.2). For guidance on creating communication sketches, see [Communication Sketches](#3.3).

## Overview of TACCL Core Concepts

TACCL is designed around several key concepts that work together to enable the generation of efficient collective communication algorithms for distributed GPU systems. These concepts form the building blocks of the TACCL system.

```mermaid
graph TD
    subgraph "Core Concepts"
        Collective["Collective Communication Operations"]
        Topology["Network Topology"]
        Sketch["Communication Sketch"]
        Algorithm["Generated Algorithm"]
        TACCL_EF["TACCL Execution Format"]
    end

    Collective -->|"defines data movement<br>requirements"| Algorithm
    Topology -->|"defines hardware<br>capabilities"| Algorithm
    Sketch -->|"guides synthesis<br>process"| Algorithm
    Algorithm -->|"lowered to"| TACCL_EF
```

Sources: [README.md:8-12]()

## Collectives and Data Movement

At the core of TACCL is the concept of collective communication operations, which define patterns of data movement across multiple nodes in a distributed system.

### Collective Types

TACCL supports various collective operations, each with specific data movement patterns:

```mermaid
classDiagram
    class Collective {
        +name: string
        +num_nodes: int
        +num_chunks: int
        +is_combining: bool
        +precondition(rank, chunk)
        +postcondition(rank, chunk)
    }

    class NonCombiningCollectives {
        <<interface>>
        +Broadcast()
        +Scatter()
        +Gather()
        +AllGather()
        +AllToAll()
    }

    class CombiningCollectives {
        <<interface>>
        +Reduce()
        +AllReduce()
        +ReduceScatter()
        +Scan()
    }

    Collective <|-- NonCombiningCollectives
    Collective <|-- CombiningCollectives
```

Sources: [taccl/collectives.py:19-69](), [taccl/collectives.py:134-150](), [taccl/collectives.py:153-172]()

### Chunks and Ranks

In TACCL, data is organized into chunks, and the movement of these chunks across ranks (nodes) is determined by the collective operation's pre- and post-conditions:

```mermaid
classDiagram
    class Chunk {
        +precondition: set
        +postcondition: set
        +address: int
    }

    class Rank {
        +precondition: set
        +postcondition: set
        +id: int
    }

    class Collective {
        +name: string
        +num_nodes: int
        +num_chunks: int
        +_chunks: list
        +_ranks: list
    }

    Collective "1" *-- "*" Chunk: contains
    Collective "1" *-- "*" Rank: contains
```

Sources: [taccl/collectives.py:8-18](), [taccl/collectives.py:19-69]()

## Algorithm Generation

TACCL generates algorithms based on the specified collective operation, topology, and communication sketch. An algorithm consists of a series of steps, each containing sends (data transfers) between nodes.

### Algorithm Structure

```mermaid
classDiagram
    class Algorithm {
        +name: string
        +topology: Topology
        +collective: Collective
        +instance: Instance
        +steps: list[Step]
        +input_map: dict
        +output_map: dict
        +cont: bool
        +check_implements()
        +make_implementation()
    }

    class Step {
        +rounds: int
        +sends: list
    }

    Algorithm "1" *-- "*" Step: contains
```

Sources: [taccl/algorithm.py:8-10](), [taccl/algorithm.py:12-23]()

### Algorithm Generation Process

The algorithm generation process in TACCL involves several key steps:

```mermaid
flowchart TD
    subgraph "Algorithm Generation"
        Input["Input Topology<br>and Sketch"]
        Parse["Parse and Process<br>Input Files"]
        BuildTopo["Build Topology<br>Model"]
        BuildColl["Build Collective<br>Operation"]
        Optimize["Optimize Algorithm<br>Generation"]
        Check["Check Implementation<br>Correctness"]
        Output["Output Algorithm<br>as JSON"]
    end

    Input --> Parse
    Parse --> BuildTopo
    Parse --> BuildColl
    BuildTopo --> Optimize
    BuildColl --> Optimize
    Optimize --> Check
    Check --> Output
```

Sources: [README.md:31-37](), [taccl/algorithm.py:29-58](), [taccl/algorithm.py:75-112]()

## TACCL Workflow

The end-to-end workflow of TACCL involves defining a topology, creating a communication sketch, generating an algorithm, and lowering it to the TACCL-EF format for execution.

```mermaid
flowchart LR
    subgraph "TACCL Workflow"
        direction LR
        Topo["Topology File<br>(JSON)"] --> Solve
        Sketch["Sketch File<br>(JSON)"] --> Solve
        
        Solve["taccl solve<br>Command"] --> Algo["Algorithm<br>(JSON)"]
        
        Algo --> Ncclize["taccl ncclize<br>Command"]
        Ncclize --> TACCL_EF["TACCL-EF File<br>(XML)"]
        
        TACCL_EF --> MSCCL["MSCCL Runtime"]
        MSCCL --> Execution["Execution on<br>Hardware"]
    end
```

Sources: [README.md:31-45](), [README.md:68-72](), [README.md:74-78]()

## Verification and Constraints

TACCL verifies that the generated algorithm correctly implements the intended collective operation and respects the hardware constraints of the topology.

### Implementation Verification

The `check_implements` method ensures that the algorithm correctly implements the specified collective operation by:
1. Verifying the topology and collective have the same number of nodes
2. Simulating the execution of data transfers
3. Checking that the postcondition holds after all steps are executed

Sources: [taccl/algorithm.py:75-112]()

### Bandwidth Constraints

The algorithm also checks bandwidth constraints to ensure that the generated algorithm is feasible on the given hardware:

```mermaid
flowchart TD
    subgraph "Constraint Checking"
        Algorithm["Algorithm Generation"]
        Update["Update Link Utilizations"]
        Check["Check Bandwidth Constraints"]
        CheckReal["Check Real Bandwidth<br>Constraints"]
        
        Algorithm --> Update
        Update --> Check
        Update --> CheckReal
        
        Check -->|"if regular algorithm"| Valid["Valid Algorithm"]
        CheckReal -->|"if continuous algorithm"| Valid
    end
```

Sources: [taccl/algorithm.py:23-27](), [taccl/algorithm.py:113-155]()

## Relationship Between Core Components

The following diagram illustrates the relationship between the core components of TACCL:

```mermaid
classDiagram
    class Collective {
        +name: string
        +num_nodes: int
        +num_chunks: int
        +precondition()
        +postcondition()
    }
    
    class Topology {
        +name: string
        +links: matrix
        +bandwidths: matrix
        +num_nodes()
    }
    
    class Sketch {
        +logical_topology
        +switches
        +symmetry_planes
    }
    
    class Algorithm {
        +name: string
        +collective: Collective
        +topology: Topology
        +steps: list[Step]
        +check_implements()
    }
    
    class TACCL_EF {
        +XML format
        +execution instructions
    }
    
    class MSCCL {
        +runtime execution
    }
    
    Collective --> Algorithm: defines requirements
    Topology --> Algorithm: defines capabilities
    Sketch --> Algorithm: guides synthesis
    Algorithm --> TACCL_EF: lowered to
    TACCL_EF --> MSCCL: executed by
```

Sources: [README.md:12](), [README.md:55-56](), [README.md:60-66](), [taccl/algorithm.py:12-23](), [taccl/collectives.py:19-37]()

## Building Blocks in Code

The following table summarizes the key building blocks of TACCL and their representation in code:

| Concept | Code Representation | File Path | Purpose |
|---------|-------------------|-----------|---------|
| Collective | `Collective` class | [taccl/collectives.py:19-98]() | Defines data movement requirements |
| Chunk | `Chunk` class | [taccl/collectives.py:8-12]() | Represents a piece of data to be transferred |
| Rank | `Rank` class | [taccl/collectives.py:14-18]() | Represents a node in the system |
| Algorithm | `Algorithm` class | [taccl/algorithm.py:12-173]() | Represents a generated algorithm |
| Step | `Step` class | [taccl/algorithm.py:8-10]() | Represents a single step in an algorithm |

Sources: [taccl/algorithm.py:8-173](), [taccl/collectives.py:8-98]()

## Summary

The core concepts of TACCL provide a framework for generating optimized collective communication algorithms for distributed GPU systems. By understanding these concepts, users can effectively leverage TACCL to create algorithms that are tailored to their specific hardware configurations and communication requirements.

Key concepts include:
- Collective operations that define data movement patterns
- Chunks and ranks that organize data and nodes
- Topology specifications that define hardware capabilities
- Communication sketches that guide algorithm synthesis
- Algorithm generation and verification
- The TACCL workflow from specification to execution

For more details on specific collective operations, see [Collective Communications](#3.1). For information about defining network topologies, see [Topologies](#3.2). For guidance on creating communication sketches, see [Communication Sketches](#3.3).

---

# Page: Collective Communications

# Collective Communications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [taccl/cli/known_collectives.py](taccl/cli/known_collectives.py)
- [taccl/collectives.py](taccl/collectives.py)

</details>



## Purpose and Scope

This document provides a technical overview of collective communications in TACCL, explaining what they are, how they're represented in the system, and their role within the TACCL workflow. Collective communications are fundamental operations in distributed computing that involve coordinated data transfer and computation across multiple processes or nodes.

For information about how to specify topologies, see [Topologies](#3.2). For details on how to guide algorithm synthesis using communication sketches, see [Communication Sketches](#3.3).

Sources: [README.md:12-12](), [taccl/collectives.py:19-98]()

## What Are Collective Communications?

Collective communications are operations that involve coordinated data exchanges between multiple processes in a distributed system. Unlike point-to-point communications (where one process directly sends data to another), collective communications involve multiple processes working together to achieve a communication goal, such as distributing data across all processes or aggregating data from all processes.

In TACCL, collective communications serve as the foundation for what the system aims to optimize. TACCL generates efficient algorithms for implementing these operations on specific hardware topologies.

```mermaid
flowchart TB
    subgraph "Types of Collective Operations"
        direction TB
        Non["Non-combining Collectives"] -->|Examples| NE["Broadcast, Scatter, Gather,<br>Allgather, Alltoall"]
        Comb["Combining Collectives"] -->|Examples| CE["Reduce, Allreduce,<br>ReduceScatter, Scan"]
    end
    
    subgraph "Communication Patterns"
        direction TB
        One["One-to-Many"] -->|Example| Bcast["Broadcast<br>(One sends to all)"]
        One2["One-to-Many<br>Distributed"] -->|Example| Scat["Scatter<br>(One distributes parts to all)"]
        Many["Many-to-One"] -->|Example| Gath["Gather<br>(All send parts to one)"]
        All["Many-to-Many"] -->|Example| AllG["Allgather<br>(All gather from all)"]
        All2["Many-to-Many<br>with Computation"] -->|Example| AllR["Allreduce<br>(All reduce and distribute)"]
    end
```

*Diagram: Types and Patterns of Collective Communications in TACCL*

Sources: [taccl/cli/known_collectives.py:13-25](), [taccl/collectives.py:135-189]()

## Representation in TACCL

In TACCL, collective communications are represented by the `Collective` class, which models the data distribution before and after a collective operation completes.

### Core Components

```mermaid
classDiagram
    class Collective {
        -name: string
        -num_nodes: int
        -num_chunks: int
        -num_addresses: int
        -is_combining: bool
        -_chunks: Chunk[]
        -_ranks: Rank[]
        -_triggers: dict
        +ranks(): range
        +chunks(): range
        +precondition(rank, chunk): bool
        +postcondition(rank, chunk): bool
        +address(chunk): int
        +trigger(rank, chunk): object
    }
    
    class Chunk {
        -precondition: set
        -postcondition: set
        -address: int
    }
    
    class Rank {
        -precondition: set
        -postcondition: set
        -id: int
    }
    
    Collective "1" *-- "many" Chunk: contains
    Collective "1" *-- "many" Rank: contains
```

*Diagram: Core Components of the Collective Class*

The key components of a collective operation are:

1. **Chunks**: Represent units of data to be transferred. Each chunk has:
   - **Precondition**: Set of ranks that initially have the chunk
   - **Postcondition**: Set of ranks that should have the chunk after the operation
   - **Address**: Logical memory address for the chunk

2. **Ranks**: Represent processes participating in the collective. Each rank has:
   - **Precondition**: Set of chunks the rank initially has
   - **Postcondition**: Set of chunks the rank should have after the operation
   - **ID**: Identifier for the rank

3. **Triggers**: Optional information used for combining operations

Sources: [taccl/collectives.py:4-98]()

### Preconditions and Postconditions

Collectives are defined by their preconditions (initial data distribution) and postconditions (final data distribution). These conditions define what data each process has before and after the operation.

```mermaid
flowchart LR
    subgraph "Before Operation (Precondition)"
        direction TB
        R0P["Rank 0"] --> C0P["Chunk 0"]
        R1P["Rank 1"] --> C1P["Chunk 1"]
        R2P["Rank 2"] --> C2P["Chunk 2"]
        R3P["Rank 3"] --> C3P["Chunk 3"]
    end
    
    subgraph "Allgather"
        direction LR
        OP[("Collective<br>Operation")]
    end
    
    subgraph "After Operation (Postcondition)"
        direction TB
        R0A["Rank 0"] --> C0A["Chunk 0"]
        R0A --> C1A["Chunk 1"]
        R0A --> C2A["Chunk 2"]
        R0A --> C3A["Chunk 3"]
        
        R1A["Rank 1"] --> C0A
        R1A --> C1A
        R1A --> C2A
        R1A --> C3A
        
        R2A["Rank 2"] --> C0A
        R2A --> C1A
        R2A --> C2A
        R2A --> C3A
        
        R3A["Rank 3"] --> C0A
        R3A --> C1A
        R3A --> C2A
        R3A --> C3A
    end
    
    "Before Operation (Precondition)" --> "Allgather"
    "Allgather" --> "After Operation (Postcondition)"
```

*Diagram: Preconditions and Postconditions for Allgather*

Sources: [taccl/collectives.py:46-52](), [taccl/collectives.py:59-72]()

## Supported Collective Operations

TACCL supports various collective operations that can be categorized into two main types:

### Non-combining Collectives

These operations involve data movement without combining values:

| Collective | Description | Function |
|------------|-------------|----------|
| Broadcast | One process (root) sends the same data to all processes | `broadcast(num_nodes, root)` |
| Scatter | One process (root) distributes different portions of data to each process | `scatter(num_nodes, root)` |
| Gather | All processes send their data to one process (root) | `gather(num_nodes, root)` |
| Allgather | All processes gather data from all processes | `allgather(num_nodes)` |
| Alltoall | All processes send distinct data to all processes | `alltoall(num_nodes)` |

### Combining Collectives

These operations involve both data movement and computation (typically some form of reduction):

| Collective | Description | Function |
|------------|-------------|----------|
| Reduce | All processes send data to one process (root), which combines the values | `reduce(num_nodes, root)` |
| Allreduce | All processes perform a reduction and distribute the result to all | `allreduce(num_nodes)` |
| ReduceScatter | All processes perform a reduction and scatter the results | `reduce_scatter(num_nodes)` |
| Scan | Inclusive prefix reduction across processes | `scan(num_nodes)` |

### Multi-root Collectives

TACCL also supports multi-root generalizations of MPI rooted collectives:

| Collective | Description | Function |
|------------|-------------|----------|
| MultirootBroadcast | Multiple roots broadcast to all processes | `multiroot_broadcast(num_nodes, roots)` |
| MultirootScatter | Multiple roots scatter data to all processes | `multiroot_scatter(num_nodes, roots)` |
| MultirootGather | All processes gather data to multiple roots | `multiroot_gather(num_nodes, roots)` |

Sources: [taccl/cli/known_collectives.py:10-26](), [taccl/collectives.py:135-189]()

## Visualization of Common Collectives

```mermaid
flowchart TB
    subgraph "Broadcast"
        direction TB
        BR0["Rank 0<br>(Root)"] -->|"Sends data"| BR1["Rank 1"]
        BR0 -->|"Sends data"| BR2["Rank 2"]
        BR0 -->|"Sends data"| BR3["Rank 3"]
    end
    
    subgraph "Scatter"
        direction TB
        SR0["Rank 0<br>(Root)"] -->|"Sends chunk 0"| SR0R["Rank 0"]
        SR0 -->|"Sends chunk 1"| SR1["Rank 1"]
        SR0 -->|"Sends chunk 2"| SR2["Rank 2"]
        SR0 -->|"Sends chunk 3"| SR3["Rank 3"]
    end
    
    subgraph "Allgather"
        direction TB
        AGR0["Rank 0"] -->|"Sends chunk 0"| AGR1["Rank 1"]
        AGR0 -->|"Sends chunk 0"| AGR2["Rank 2"]
        AGR0 -->|"Sends chunk 0"| AGR3["Rank 3"]
        
        AGR1 -->|"Sends chunk 1"| AGR0
        AGR1 -->|"Sends chunk 1"| AGR2
        AGR1 -->|"Sends chunk 1"| AGR3
        
        AGR2 -->|"Sends chunk 2"| AGR0
        AGR2 -->|"Sends chunk 2"| AGR1
        AGR2 -->|"Sends chunk 2"| AGR3
        
        AGR3 -->|"Sends chunk 3"| AGR0
        AGR3 -->|"Sends chunk 3"| AGR1
        AGR3 -->|"Sends chunk 3"| AGR2
    end
    
    subgraph "Allreduce"
        direction TB
        ARR0["Rank 0"] -->|"Reduce & Share"| ARR1["Rank 1"]
        ARR0 -->|"Reduce & Share"| ARR2["Rank 2"] 
        ARR0 -->|"Reduce & Share"| ARR3["Rank 3"]
        
        ARR1 -->|"Reduce & Share"| ARR0
        ARR1 -->|"Reduce & Share"| ARR2
        ARR1 -->|"Reduce & Share"| ARR3
        
        ARR2 -->|"Reduce & Share"| ARR0
        ARR2 -->|"Reduce & Share"| ARR1
        ARR2 -->|"Reduce & Share"| ARR3
        
        ARR3 -->|"Reduce & Share"| ARR0
        ARR3 -->|"Reduce & Share"| ARR1
        ARR3 -->|"Reduce & Share"| ARR2
    end
```

*Diagram: Visualization of Common Collective Operations*

Sources: [taccl/collectives.py:135-166]()

## Implementation in TACCL

### Collective Class

The `Collective` class in TACCL is the core abstraction for representing collective operations. It's defined in [taccl/collectives.py:19-98](). The constructor takes:

- `name`: A string identifier for the collective
- `num_nodes`: Number of participating nodes
- `chunks`: List of Chunk objects
- `ranks`: List of Rank objects
- `triggers`: Optional dictionary for combining operations

The class provides methods to:
- Query which ranks have which chunks before and after the operation
- Get the memory address for a chunk
- Check trigger conditions for combining operations

### Building Collectives

TACCL provides a helper function `build_collective` [taccl/collectives.py:100-113]() that simplifies creating new collective instances. This function takes:

- `name`: Name of the collective
- `num_nodes`: Number of nodes
- `num_chunks`: Number of data chunks
- `precondition`: Function determining initial data distribution
- `postcondition`: Function determining final data distribution
- `address`: Function mapping chunks to memory addresses (default: each chunk has its own address)
- `trigger`: Function for specifying triggers (default: no triggers)

### Creation in CLI

Collectives are created through the `KnownCollectives` class in [taccl/cli/known_collectives.py](), which maps collective names to their constructor functions. This allows TACCL to create the appropriate collective based on command-line arguments.

```mermaid
flowchart TD
    User["User"] -->|"Specifies collective type"| CLI["TACCL CLI"]
    CLI -->|"Creates"| KC["KnownCollectives"]
    KC -->|"Calls constructor"| Func["Collective constructor<br>function"]
    Func -->|"Calls"| BC["build_collective()"]
    BC -->|"Creates"| Coll["Collective instance"]
    Coll -->|"Used by"| Solver["TACCL Solver"]
```

*Diagram: Collective Creation Flow in TACCL*

Sources: [taccl/cli/known_collectives.py:10-64](), [taccl/collectives.py:100-113]()

## Common Collectives and Their Implementation

### Non-combining Collectives

The implementations of non-combining collectives are straightforward, focusing on data distribution:

- **Broadcast**: [taccl/collectives.py:136-137]()
  - One node (root) sends the same data to all nodes

- **Scatter**: [taccl/collectives.py:139-140]()
  - One node (root) sends different data chunks to different nodes

- **Gather**: [taccl/collectives.py:142-143]()
  - All nodes send their data to one node (root)

- **Allgather**: [taccl/collectives.py:145-146]()
  - Each node starts with its own chunk and ends with all chunks

- **Alltoall**: [taccl/collectives.py:148-149]()
  - Each node sends different data to each other node

### Combining Collectives

Combining collectives involve reduction operations (addition, multiplication, etc.) on data:

- **Reduce**: [taccl/collectives.py:159-160]()
  - All nodes send data to one node (root), which combines the values

- **Allreduce**: [taccl/collectives.py:162-163]()
  - All nodes perform a reduction and distribute the result to all

- **ReduceScatter**: [taccl/collectives.py:165-166]()
  - Each node gets a different portion of the reduction result

- **Scan**: [taccl/collectives.py:168-172]()
  - Each node i gets reductions of ranks 0 to i

The key difference is in the `address` function, which maps chunks to memory addresses. For combining collectives, multiple chunks can map to the same address, indicating they need to be combined.

Sources: [taccl/collectives.py:135-172]()

## Integration with TACCL Workflow

Collective communications form the foundation of what TACCL aims to optimize. The workflow typically involves:

1. **Defining a collective**: Specifying which collective operation to optimize
2. **Providing a topology**: Describing the hardware communication capability
3. **Creating a sketch**: Guiding the synthesis process
4. **Generating an algorithm**: TACCL produces an optimized communication algorithm
5. **Lowering to TACCL-EF**: Converting the algorithm to an executable format

```mermaid
flowchart LR
    subgraph "TACCL Workflow"
        direction LR
        Coll["Collective Definition"] --> Topo["Topology Definition"]
        Topo --> Sketch["Communication Sketch"]
        Sketch --> Solve["taccl solve"]
        Solve --> Algo["Optimized Algorithm"]
        Algo --> Ncclize["taccl ncclize"]
        Ncclize --> TACCL_EF["TACCL-EF"]
        TACCL_EF --> MSCCL["MSCCL Runtime"]
    end
    
    subgraph "Collective Definition" 
        direction TB
        Type["Collective Type<br>(e.g., Allgather)"] --> Params["Parameters<br>(e.g., num_nodes)"]
        Params --> ColObj["Collective Object"]
    end
```

*Diagram: Integration of Collectives in TACCL Workflow*

Sources: [README.md:29-43](), [taccl/cli/known_collectives.py:10-64]()

## Creating Combined Algorithms

TACCL can create combined algorithms for more complex collective operations like AllReduce, which can be built from other collectives like AllGather:

```mermaid
flowchart TD
    subgraph "Creating AllReduce from AllGather"
        direction LR
        AG["AllGather Algorithm"] -->|"Input to"| TC["taccl combine"]
        TC -->|"Creates"| AR["AllReduce Algorithm"]
    end
    
    subgraph "AllReduce Implementation"
        direction TB
        Reduce["Reduce Phase<br>(Each node combines values)"] --> Broadcast["Broadcast Phase<br>(Results distributed to all)"]
    end
```

*Diagram: Creating Combined Algorithms*

Sources: [README.md:44-49]()

## Summary

Collective communications in TACCL represent coordinated data movement patterns across distributed nodes. The system models these operations using the `Collective` class, which captures the initial and final data distribution through preconditions and postconditions. TACCL supports a wide range of collective operations, from simple broadcasts to complex combining operations like AllReduce.

By understanding how different collectives are represented in TACCL, users can effectively utilize the system to generate optimized algorithms for their specific hardware topologies and communication patterns.

---

# Page: Topologies

# Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INPUT_GUIDE.md](INPUT_GUIDE.md)
- [README.md](README.md)
- [taccl/cli/known_topologies.py](taccl/cli/known_topologies.py)

</details>



This page explains network topologies in the TACCL system - how they're defined, configured, and used to represent hardware configurations for collective communication algorithm synthesis. For information about communication sketches that use these topologies, see [Communication Sketches](#3.3).

## What is a Topology in TACCL?

In TACCL, a topology defines the hardware configuration on which collective communication algorithms will run. It describes:

1. The physical arrangement of GPUs and Network Interface Cards (NICs) within a node
2. The connectivity between devices (which GPUs can communicate with each other)
3. Performance characteristics of the links (bandwidth and latency)

Topologies are a fundamental input to the algorithm synthesis process as they define the constraints and costs that TACCL must work with when designing efficient communication schedules.

Sources: [README.md:54-57](), [INPUT_GUIDE.md:1-4]()

## Topology Representation

TACCL represents topologies primarily as connection matrices that specify how different processing units (GPUs) are connected to each other. For example, in a connection matrix, `links[dst][src] = 1` indicates there is a link going from source device `src` to destination device `dst`.

```mermaid
graph TD
    subgraph "Topology Representation"
        CM["Connection Matrix"] --> LM["Link Matrix<br>links[dst][src] = 1 if src→dst link exists"]
        CM --> BM["Bandwidth Matrix<br>betas[dst][src] = transfer cost"]
        CM --> TC["Total Cost Matrix<br>invbws[dst][src] = α + β"]
    end

    subgraph "Performance Parameters"
        alpha["Latency (α)"]
        beta["Bandwidth (β)"]
        invbw["Total Link Cost<br>(α + β)"]
    end
```

Sources: [README.md:55-56](), [INPUT_GUIDE.md:11-17]()

## Built-in Topology Types

TACCL provides several predefined topology types that model common hardware configurations used in high-performance computing. The link connection matrices for these topologies are defined in the codebase.

```mermaid
classDiagram
    class KnownTopologies {
        +constructors: dict
        +create(args): Topology
    }

    class Topology {
        -name: str
        -links: matrix
        -bandwidths: matrix
        +num_nodes()
    }

    KnownTopologies --> Topology: creates
    
    class BuiltInTopologies {
        HubAndSpoke
        DGX2
        NDv2
        custom
    }

    BuiltInTopologies --> Topology: instantiates
```

### Supported Topologies

1. **HubAndSpoke**: A simple topology where all GPUs connect through a central hub
2. **DGX2**: Models NVIDIA DGX-2 nodes with NVLink and NVSwitch connections
3. **NDv2**: Models Microsoft Azure NDv2 VM instances
4. **custom**: Allows user-defined topology specification

Sources: [taccl/cli/known_topologies.py:12-16](), [README.md:55-58]()

## Topology Configuration Files

Topology files are JSON documents that specify the profiling information for a node topology. These files include both node configuration and link profile information.

### Node Configuration Parameters

| Parameter | Description |
|-----------|-------------|
| `name` | Identifier for the topology |
| `gpus_per_node` | Number of GPUs in one node |
| `nics_per_node` | Number of NICs in a node |

### Link Profile Parameters

| Parameter | Description |
|-----------|-------------|
| `alpha` | Latency cost of intra-node links |
| `node_betas_list` | List of bandwidth costs for intra-node links |
| `node_invbws_list` | List of total costs (alpha + beta) for intra-node links |
| `remote_alpha` | Latency cost of inter-node links |
| `remote_beta` | Bandwidth cost of inter-node links |
| `remote_invbw` | Total cost of remote links (remote_alpha + remote_beta) |

For known topologies, the link connection matrix is already defined in the code, so the topology file only needs to provide the node configuration and link profile information.

```mermaid
flowchart LR
    subgraph "Topology File (.json)"
        NC["Node Configuration<br>- name<br>- gpus_per_node<br>- nics_per_node"]
        
        LP["Link Profile<br>- alpha<br>- node_betas_list<br>- node_invbws_list<br>- remote_alpha<br>- remote_beta<br>- remote_invbw"]
    end
    
    TF["taccl solve --topology-file"] --> DGX2["DGX2 Topology<br>(Example)"]
    TF --> NDv2["NDv2 Topology<br>(Example)"]
    
    DGX2 --> NC
    DGX2 --> LP
    
    NDv2 --> NC
    NDv2 --> LP
```

Sources: [INPUT_GUIDE.md:6-17](), [README.md:55-57]()

## Custom Topologies

For hardware configurations not covered by the built-in topologies, TACCL supports custom topology definitions. When using a custom topology:

1. Set the topology parameter to "custom" in the TACCL command
2. Provide a detailed topology file that includes:
   - All node configuration parameters
   - Direct specification of "links", "betas", and "invbws" matrices instead of the list-based parameters

This allows TACCL to work with any arbitrary network topology, provided it can be expressed as a connection matrix with appropriate performance characteristics.

Sources: [INPUT_GUIDE.md:23-24](), [README.md:58]()

## Providing Accurate Link Profiles

When specifying link profiles, keep these guidelines in mind:

1. Beta values should be calculated by multiplying a base beta value (in μs/MB) by the input size (MB) for which you're generating an algorithm.

2. Ensure all link profile costs have a sufficiently large integral part, as TACCL's ILP encoding rounds down costs to integers in some stages. For small values, multiply all profile costs by a common factor to prevent information loss.

```mermaid
graph TD
    subgraph "Link Profile Example"
        Original["Original Values<br>alpha=0.3<br>beta=0.5<br>invbw=0.8"]
        
        Scaled["Scaled Values (×10)<br>alpha=3<br>beta=5<br>invbw=8"]
        
        Original -->|"Scale by 10"| Scaled
    end
    
    Scaled -->|"Used for Algorithm Synthesis"| TACCL["TACCL Solver"]
```

Sources: [INPUT_GUIDE.md:19-22]()

## Topologies in the TACCL Workflow

Topologies are essential inputs to the TACCL workflow, working alongside Communication Sketches to generate efficient collective communication algorithms.

```mermaid
flowchart TD
    User([User]) -->|Creates| TP["Topology Configuration<br>(JSON)"]
    User -->|Creates| CS["Communication Sketch<br>(JSON)"]
    
    TP -->|Input to| TS["taccl solve<br>Command"]
    CS -->|Input to| TS
    
    subgraph "TACCL System"
        TS -->|Builds| TO["Topology Object"]
        TO -->|Provides constraints for| OE["Optimization Engine"]
        OE -->|Generates| AL["Algorithm"]
    end
    
    AL -->|Can be executed by| MSCCL["MSCCL Runtime"]
```

The topology information constrains the optimization problem that TACCL solves during algorithm synthesis, ensuring that the generated communication schedules respect the physical limitations and characteristics of the target hardware. The Topology object works alongside the Collective object to determine valid data transfers and their associated costs.

Sources: [README.md:29-41]()

## Example Usage

To use a topology with TACCL, provide a topology file when generating an algorithm:

```
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

TACCL includes example topology files for common hardware configurations in the `taccl/examples/topo` directory.

Sources: [README.md:38-42]()

---

# Page: Communication Sketches

# Communication Sketches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [taccl/examples/sketch/sk1-dgx2-n1.json](taccl/examples/sketch/sk1-dgx2-n1.json)
- [taccl/examples/sketch/sk1-ndv2-n1.json](taccl/examples/sketch/sk1-ndv2-n1.json)

</details>



## Introduction

Communication sketches are a central component of the TACCL workflow that enable users to guide the algorithm synthesis process. Rather than automatically generating collective communication algorithms from scratch, TACCL takes a human-in-the-loop approach where users provide high-level guidance in the form of sketches. These sketches help TACCL generate efficient communication algorithms while allowing users to leverage their domain expertise about hardware and communication patterns.

For information about the overall TACCL workflow, see [Overview](#1). For details about network topologies, see [Topologies](#3.2).

Sources: [README.md:12-12](), [README.md:61-66]()

## Purpose of Communication Sketches

Communication sketches serve three primary purposes in TACCL:

1. **Define Logical Topology**: Sketches establish how different nodes are logically connected to each other, which may differ from the physical topology.
2. **Annotate Switch Links**: They identify which links form a switch in the network, allowing optimization of switch-based communication patterns.
3. **Define Symmetry Planes**: They specify symmetry in the topology that can be exploited for optimization.

Together, these elements guide TACCL's routing, ordering, and scheduling components to generate optimized collective communication algorithms.

```mermaid
graph TD
    subgraph "Communication Sketch Functions"
        function1["Define Logical Topology"]
        function2["Annotate Switch Links"]
        function3["Define Symmetry Planes"]
    end
    
    subgraph "TACCL Components"
        component1["Routing"]
        component2["Ordering"]
        component3["Scheduling"]
    end
    
    function1 --> component1
    function2 --> component1
    function3 --> component3
    
    component1 --> component2
    component2 --> component3
    
    component3 --> output["Optimized Algorithm"]
```

Sources: [README.md:61-66]()

## Communication Sketches in TACCL Workflow

Communication sketches are a key input to the TACCL workflow, working alongside topology definitions to guide algorithm synthesis.

```mermaid
graph TD
    User([User]) -->|Creates| Sketch["Communication Sketch<br>(JSON)"]
    User -->|Defines| Topology["Topology Configuration<br>(JSON)"]
    
    Sketch -->|Input to| TacclSolve["taccl solve<br>Command"]
    Topology -->|Input to| TacclSolve
    
    TacclSolve -->|Uses sketch to guide| Routing["TACCL Routing"]
    Routing -->|Produces| Chunks["Communication Chunks"]
    
    Chunks -->|Input to| Ordering["Heuristic Orderer"]
    Ordering -->|Produces| OrderedChunks["Ordered Chunks"]
    
    OrderedChunks -->|Input to| Scheduling["TACCL Scheduler"]
    Scheduling -->|Produces| Algorithm["Algorithm<br>(JSON)"]
    
    Algorithm -->|Input to| TacclNcclize["taccl ncclize<br>Command"]
    TacclNcclize -->|Produces| TACCL_EF["TACCL-EF File"]
```

Sources: [README.md:32-36]()

## Structure of a Communication Sketch

Communication sketches are defined in JSON format with the following key components:

```mermaid
classDiagram
    class CommunicationSketch {
        +int nnodes
        +object intranode_sketch
        +array symmetry_offsets
        +object hyperparameters
    }
    
    class IntraNodeSketch {
        +string strategy
        +array switches
        +array switch_hyperedge_strategy
    }
    
    class Hyperparameters {
        +int input_chunkup
    }
    
    CommunicationSketch --> IntraNodeSketch: contains
    CommunicationSketch --> Hyperparameters: contains
```

### Key Components

1. **nnodes**: Specifies the number of nodes in the system.

2. **intranode_sketch**: Defines the communication pattern within nodes
   - **strategy**: Can be "switch" or "none"
     - "switch": Treats specified GPU groups as connected through a switch
     - "none": No special treatment for intra-node links
   - **switches**: For the "switch" strategy, lists groups of GPUs that form switches
   - **switch_hyperedge_strategy**: Strategy for handling switches (e.g., "uc-min")

3. **symmetry_offsets**: Defines symmetry planes in the topology that can be exploited for optimization.

4. **hyperparameters**: Additional parameters that affect algorithm generation
   - **input_chunkup**: Determines how input data is divided into chunks

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json:1-12](), [taccl/examples/sketch/sk1-ndv2-n1.json:1-10]()

## Sketch Strategies

TACCL supports different intra-node communication strategies that affect how the algorithm handles data transfers.

```mermaid
graph TD
    subgraph "Switch Strategy"
        SwitchStrategy["strategy: switch"]
        SwitchDesc["GPUs communicate<br>through central switch"]
        
        SwitchStrategy --> SwitchDesc
        
        subgraph "Switch Example"
            GPU0["GPU 0"] 
            GPU1["GPU 1"]
            GPU2["GPU 2"]
            GPU3["GPU 3"]
            SWITCH["Switch"]
            
            GPU0 --- SWITCH
            GPU1 --- SWITCH
            GPU2 --- SWITCH
            GPU3 --- SWITCH
        end
    end
    
    subgraph "None Strategy"
        NoneStrategy["strategy: none"]
        NoneDesc["GPUs communicate<br>based on hardware topology"]
        
        NoneStrategy --> NoneDesc
        
        subgraph "None Example"
            N_GPU0["GPU 0"]
            N_GPU1["GPU 1"]
            N_GPU2["GPU 2"]
            N_GPU3["GPU 3"]
            
            N_GPU0 --- N_GPU1
            N_GPU1 --- N_GPU2
            N_GPU2 --- N_GPU3
            N_GPU0 --- N_GPU3
        end
    end
```

### Switch Strategy

The "switch" strategy treats specified groups of GPUs as connected through a central switch. This is useful for hardware architectures with high-speed switch connections between GPUs, such as the NVIDIA DGX-2 platform.

Example (DGX-2):
```json
"intranode_sketch": {
    "strategy": "switch",
    "switches": [[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]],
    "switch_hyperedge_strategy": ["uc-min"]
}
```

### None Strategy

The "none" strategy doesn't apply any special treatment to intra-node links. It relies on the hardware topology defined in the topology file to determine communication patterns.

Example (NDv2):
```json
"intranode_sketch": {
    "strategy": "none"
}
```

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json:3-7](), [taccl/examples/sketch/sk1-ndv2-n1.json:3-5]()

## Symmetry in Communication Sketches

Symmetry is an important concept in communication sketches that allows TACCL to exploit repeating patterns in the topology. By identifying symmetry planes, the algorithm generator can reuse communication patterns across similar parts of the topology.

```mermaid
graph TD
    subgraph "Symmetry Definition"
        SymDef["symmetry_offsets: [[2, 16]]"]
        ExpDesc["Indicates repeating pattern<br>every 2 GPUs within groups of 16"]
    end
    
    subgraph "Impact on Algorithm"
        OptAlgo["Optimized Algorithm"]
        PatternReuse["Pattern Reuse"]
        ReducedComplexity["Reduced Complexity"]
    end
    
    SymDef --> ExpDesc
    ExpDesc --> PatternReuse
    PatternReuse --> ReducedComplexity
    ReducedComplexity --> OptAlgo
```

In the DGX-2 example, the symmetry offset `[2, 16]` indicates that there's a repeating pattern every 2 GPUs within groups of 16. This information helps TACCL generate more efficient algorithms by reusing communication patterns.

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json:8-8]()

## Example Sketches

TACCL provides example sketches for different hardware platforms. Let's examine two examples:

### DGX-2 Sketch Example

```json
{
    "nnodes": 1,
    "intranode_sketch": {
        "strategy": "switch",
        "switches": [[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]],
        "switch_hyperedge_strategy": ["uc-min"]
    },
    "symmetry_offsets": [[2, 16]],
    "hyperparameters": {
        "input_chunkup": 1
    }
}
```

This sketch for a DGX-2 system:
- Specifies a single node configuration
- Uses the "switch" strategy, treating all 16 GPUs as connected through a central switch
- Defines a symmetry offset of [2, 16], indicating a repeating pattern every 2 GPUs within groups of 16
- Sets the input chunk size to 1

### NDv2 Sketch Example

```json
{
    "nnodes": 1,
    "intranode_sketch": {
        "strategy": "none"
    },
    "symmetry_offsets": [],
    "hyperparameters": {
        "input_chunkup": 1
    }
}
```

This sketch for an NDv2 system:
- Specifies a single node configuration
- Uses the "none" strategy, meaning no special treatment for intra-node links
- Has no defined symmetry offsets
- Sets the input chunk size to 1

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json:1-12](), [taccl/examples/sketch/sk1-ndv2-n1.json:1-10]()

## How Sketches Guide Algorithm Synthesis

```mermaid
flowchart TD
    subgraph "Communication Sketch"
        SketchNodes["nnodes"]
        SketchStrategy["intranode_sketch.strategy"]
        SketchSwitches["intranode_sketch.switches"]
        SketchSymmetry["symmetry_offsets"]
    end
    
    subgraph "TACCL Algorithm Synthesis"
        GraphConstruction["Build Communication Graph"]
        SwitchDetection["Apply Switch-based Optimizations"]
        SymmetryAnalysis["Exploit Symmetry Patterns"]
        Routing["Generate Optimized Routes"]
    end
    
    subgraph "Resulting Algorithm"
        Steps["Communication Steps"]
        Parallelism["Parallel Transfers"]
        OptimizedRoutes["Efficient Data Routes"]
    end
    
    SketchNodes --> GraphConstruction
    SketchStrategy --> SwitchDetection
    SketchSwitches --> SwitchDetection
    SketchSymmetry --> SymmetryAnalysis
    
    GraphConstruction --> Routing
    SwitchDetection --> Routing
    SymmetryAnalysis --> Routing
    
    Routing --> Steps
    Routing --> Parallelism
    Routing --> OptimizedRoutes
```

The communication sketch guides algorithm synthesis through several key mechanisms:

1. **Topology Construction**: The `nnodes` parameter defines the scale of the problem, while the intra-node sketch defines how nodes are connected.

2. **Communication Patterns**: The `strategy` parameter influences how data flows between GPUs:
   - "switch" strategy: Optimizes for switch-based transfers when appropriate
   - "none" strategy: Uses standard routing based on the hardware topology

3. **Symmetry Exploitation**: The `symmetry_offsets` parameter identifies repeating patterns that can be exploited to simplify the algorithm and improve performance.

4. **Chunking Control**: The `input_chunkup` parameter in hyperparameters controls how data is divided, affecting parallelism in the algorithm.

The sketch provides essential guidance without dictating every detail, striking a balance between human expertise and algorithmic optimization.

Sources: [README.md:12-12](), [README.md:61-66]()

## Creating Effective Communication Sketches

When creating communication sketches for your specific hardware configuration:

1. **Match Hardware Reality**: Choose a strategy that matches your hardware architecture:
   - Use "switch" for systems with high-speed switch connections between GPUs
   - Use "none" for systems with direct GPU-to-GPU connections

2. **Identify Symmetry**: Look for repeating patterns in your hardware topology that can be expressed as symmetry offsets.

3. **Start Simple**: Begin with example sketches for similar hardware configurations and modify as needed.

4. **Iterative Refinement**: Test generated algorithms and refine your sketch based on performance results.

5. **Check Examples**: The `taccl/examples/sketch/` directory contains example sketches for different hardware platforms that can serve as starting points.

Sources: [README.md:66-66]()

## Using Communication Sketches with TACCL

To use a communication sketch with TACCL, provide it as input to the `taccl solve` command along with a topology file:

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> -o <output.json>
```

For example, to generate an AllGather algorithm for a DGX-2 system:

```
taccl solve DGX2 Allgather --topology-file topo-dgx2-1MB.json --sketch-file sk1-dgx2-n2.json
```

The generated algorithm can then be lowered to TACCL-EF format and executed using MSCCL.

Sources: [README.md:32-36](), [README.md:38-42]()

## Summary

Communication sketches are a powerful mechanism in TACCL that enable users to guide the algorithm synthesis process. By defining logical topologies, annotating switches, and identifying symmetry planes, sketches provide essential guidance while still allowing the optimization engine to find efficient algorithms. This human-in-the-loop approach combines human expertise about hardware and communication patterns with algorithmic optimization to produce highly efficient collective communication algorithms.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.sh](commands.sh)
- [taccl/__main__.py](taccl/__main__.py)
- [taccl/cli/__init__.py](taccl/cli/__init__.py)

</details>



This page provides documentation for the TACCL command-line interface, which allows users to generate, combine, and convert collective communication algorithms. The CLI is the primary way to interact with the TACCL system and offers three main commands: `solve`, `combine`, and `ncclize`. For detailed information about specific commands, see [solve Command](#4.1), [combine Command](#4.2), and [ncclize Command](#4.3).

## Overview of TACCL CLI

The TACCL command-line interface serves as the entry point for algorithm synthesis and processing within the TACCL workflow. It provides commands to:

1. Generate optimized algorithms from topology information and communication sketches
2. Combine existing algorithms to create more complex collective operations
3. Convert algorithms to execution format for use with the MSCCL runtime

```mermaid
flowchart LR
    CLI["taccl CLI"]
    Solve["solve command"]
    Combine["combine command"]
    Ncclize["ncclize command"]
    
    CLI --> Solve
    CLI --> Combine
    CLI --> Ncclize
    
    Solve --> Alg["Algorithm (JSON)"]
    Combine --> Alg
    Alg --> Ncclize
    Ncclize --> EF["TACCL-EF (XML)"]
```

Sources: [taccl/__main__.py:13-32](), [README.md:29-79]()

## CLI Architecture

The CLI is implemented as a Python application with a command dispatcher pattern. The main entry point parses command-line arguments and routes them to the appropriate handler for the selected command.

```mermaid
classDiagram
    class TacclMain {
        +main()
        -parse_arguments()
        -dispatch_command()
    }
    
    class SolveHandler {
        +handle_solve(args)
        -parse_topo_sketch()
        -optimize_algorithm()
    }
    
    class CombineHandler {
        +handle_combine(args)
        -load_previous_algorithm()
        -create_combined_algorithm()
    }
    
    class NcclizeHandler {
        +handle_ncclize(args)
        -convert_to_ef()
    }
    
    TacclMain --> SolveHandler: dispatches to
    TacclMain --> CombineHandler: dispatches to
    TacclMain --> NcclizeHandler: dispatches to
```

Sources: [taccl/__main__.py:13-32](), [taccl/cli/__init__.py:1-6]()

## Command Structure

All TACCL commands follow a similar structure:

```
taccl <command> [options] [arguments]
```

The CLI uses Python's `argparse` library with `argcomplete` for command-line completion, making it easier to use interactively.

### Common Option Patterns

| Option | Description | Used By |
|--------|-------------|---------|
| `--topology-file` | JSON file with topology information | `solve`, `combine` |
| `--sketch-file` | JSON file with communication sketch | `solve`, `combine` |
| `-o`, `--output` | Output file path | All commands |
| `--instances` | Number of channel instances to use | `ncclize` |

Sources: [taccl/__main__.py:13-32](), [README.md:29-79]()

## solve Command

The `solve` command is used to generate data transfer algorithms for a specific collective operation on a specified topology. It takes a topology file and a sketch file as input, then produces a JSON file containing the optimized algorithm.

### Syntax

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> [-o <output.json>]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `<topo>` | Topology type (e.g., "DGX2", "NDv2", "HubAndSpoke", "custom") |
| `<coll>` | Collective operation (e.g., "Allgather", "Alltoall") |
| `--topology-file` | Path to JSON file containing profiling information |
| `--sketch-file` | Path to JSON file containing communication sketch |
| `-o`, `--output` | Optional output file path (defaults to algorithm_<timestamp>.json) |

### Workflow

```mermaid
flowchart TB
    Start["taccl solve command"] --> LoadTopoFile["Load topology file"]
    LoadTopoFile --> LoadSketchFile["Load sketch file"]
    LoadSketchFile --> BuildTopology["Build topology model"]
    BuildTopology --> BuildCollective["Create collective specification"]
    BuildCollective --> OptimizeRouting["Optimize routing"]
    OptimizeRouting --> OptimizeOrdering["Optimize chunk ordering"]
    OptimizeOrdering --> OptimizeScheduling["Optimize scheduling"]
    OptimizeScheduling --> GenerateAlgorithm["Generate algorithm"]
    GenerateAlgorithm --> SaveToJSON["Save to JSON"]
```

Sources: [README.md:31-42](), [commands.sh:1-9]()

## combine Command

The `combine` command creates combined collective operations (like AllReduce) by using existing algorithms (like AllGather). This allows for building more complex operations from simpler building blocks.

### Syntax

```
taccl combine <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> --ts <timestamp>
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `<topo>` | Topology type (e.g., "DGX2", "NDv2") |
| `<coll>` | Base collective operation to combine (typically "Allgather") |
| `--topology-file` | Path to JSON file containing profiling information |
| `--sketch-file` | Path to JSON file containing communication sketch |
| `--ts` | Timestamp of previously generated algorithm file |

### Example: Creating AllReduce from AllGather

For example, to create an AllReduce algorithm using an existing AllGather algorithm:

1. First generate an AllGather algorithm
2. Then use `combine` with the timestamp from the AllGather algorithm file

```mermaid
flowchart LR
    AG["AllGather Algorithm"] --> Combine["taccl combine"]
    Topo["Topology File"] --> Combine
    Sketch["Sketch File"] --> Combine
    Combine --> AR["AllReduce Algorithm"]
```

Sources: [README.md:44-49](), [commands.sh:23-30]()

## ncclize Command

The `ncclize` command converts algorithm JSON files into TACCL-EF (Execution Format) XML files that can be executed by the MSCCL runtime. This step is necessary to prepare algorithms for actual execution on hardware.

### Syntax

```
taccl ncclize <algorithm.json> [--instances <num>]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `<algorithm.json>` | Path to algorithm JSON file |
| `--instances` | Number of channel instances (default: 1) |

### Transformation Process

```mermaid
flowchart TB
    Start["taccl ncclize command"] --> LoadAlgorithm["Load algorithm JSON"]
    LoadAlgorithm --> RemapBuffers["Remap scratch buffers"]
    RemapBuffers --> MergeMemory["Merge contiguous memory operations"]
    MergeMemory --> ScaleForRemote["Scale for remote communication"]
    ScaleForRemote --> GenerateXML["Generate TACCL-EF XML"]
    GenerateXML --> SaveXML["Save XML file (sccl.xml)"]
```

Sources: [README.md:68-72](), [README.md:74-79]()

## End-to-End CLI Workflow

The following diagram illustrates how the three TACCL commands work together in a typical workflow:

```mermaid
sequenceDiagram
    actor User
    participant Solve as "taccl solve"
    participant Combine as "taccl combine"
    participant Ncclize as "taccl ncclize"
    participant MSCCL as "MSCCL Runtime"
    
    User->>Solve: provide topology & sketch files
    Solve->>User: algorithm.json
    
    alt Complex collective needed
        User->>Combine: use previous algorithm
        Combine->>User: combined_algorithm.json
        User->>Ncclize: combined_algorithm.json
    else Simple collective
        User->>Ncclize: algorithm.json
    end
    
    Ncclize->>User: sccl.xml (TACCL-EF)
    User->>MSCCL: register TACCL-EF
    MSCCL->>User: optimized collective execution
```

Sources: [README.md:29-79](), [taccl/__main__.py:13-32]()

## Usage Examples

Here are some common usage examples of the TACCL CLI:

### Generate an AllGather Algorithm for DGX-2

```
taccl solve DGX2 Allgather --topology-file topo-dgx2-1MB.json --sketch-file sk1-dgx2-n2.json
```

### Create an AllReduce Algorithm from AllGather

```
taccl solve DGX2 Allgather --topology-file topo-dgx2-1MB.json --sketch-file sk1-dgx2-n2.json
taccl combine DGX2 Allgather --topology-file topo-dgx2-1MB.json --sketch-file sk1-dgx2-n2.json --ts <timestamp>
```

### Convert an Algorithm to TACCL-EF

```
taccl ncclize algorithm_<timestamp>.json --instances 1
```

Sources: [commands.sh:1-30](), [README.md:38-49]()

## Key Dependencies

The TACCL CLI depends on:

- Python's `argparse` for command-line argument parsing
- `argcomplete` for command-line completion
- Gurobi for solving optimization problems (required for the `solve` command)

Sources: [taccl/__main__.py:9-11](), [README.md:15-22]()

---

# Page: solve Command

# solve Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.sh](commands.sh)
- [taccl/cli/solve.py](taccl/cli/solve.py)

</details>



## Purpose and Overview

The `solve` command is a core component of the TACCL toolkit that generates optimized data transfer algorithms for collective communication operations. It takes a hardware topology description and a communication sketch as inputs, and produces a JSON file containing the step-by-step algorithm for implementing the specified collective operation.

For information about executing the generated algorithms, see [ncclize Command](#4.3). For information about creating combined collectives like AllReduce, see [combine Command](#4.2).

## Command Syntax and Arguments

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> [-o <output.json>]
```

### Required Arguments

| Argument | Description |
|----------|-------------|
| `<topo>` | Topology type (e.g., "DGX2", "NDv2", "custom") |
| `<coll>` | Collective operation (e.g., "Allgather", "Alltoall") |
| `--topology-file` | Path to JSON file with topology profiling information |
| `--sketch-file` | Path to JSON file containing the communication sketch |

### Optional Arguments

| Argument | Description |
|----------|-------------|
| `-o, --output` | Output file path for the generated algorithm (JSON) |
| `--ts-heur` | Timestamp for heuristic-based operation (default: -1) |

Sources: [taccl/cli/solve.py:88-114](), [README.md:31-42]()

## Workflow and Process

The `solve` command follows a sophisticated multi-stage process to generate optimized collective communication algorithms:

```mermaid
flowchart TD
    subgraph "Inputs"
        SketchFile["Sketch File (JSON)"]
        TopoFile["Topology File (JSON)"]
        TopologyType["Topology Type"]
        CollectiveType["Collective Type"]
    end

    subgraph "solve Command Processing"
        Init["Parse Arguments"]
        CreateNodeTopology["Create Node Topology"]
        ParseTopo["Parse and Get Topology"]
        CreateCollective["Create Collective"]
        Optimize["Optimize Communication Sketch"]
        
        subgraph "Optimization Pipeline"
            Routing["TACCLRouting.optimize()"]
            Ordering["HeuristicOrderer.perform_ordering()"]
            Scheduling["TACCLScheduler.optimize()"]
        end
        
        Output["Generate Algorithm Output"]
    end

    subgraph "Output"
        AlgoJSON["Algorithm JSON File"]
    end

    SketchFile --> Init
    TopoFile --> Init
    TopologyType --> Init
    CollectiveType --> Init
    
    Init --> CreateNodeTopology
    CreateNodeTopology --> ParseTopo
    ParseTopo --> CreateCollective
    CreateCollective --> Optimize
    
    Optimize --> Routing
    Routing --> Ordering
    Ordering --> Scheduling
    Scheduling --> Output
    
    Output --> AlgoJSON
```

Sources: [taccl/cli/solve.py:15-25](), [taccl/cli/solve.py:98-112]()

## Core Components

The `solve` command relies on three key optimization components that work together to generate the algorithm:

```mermaid
classDiagram
    class TACCLRouting {
        +topology
        +route_sketch
        +collective
        +optimize(distribute_over_links)
        +check_heuristic(ts_heur)
    }
    
    class HeuristicOrderer {
        +topology
        +route_sketch
        +collective
        +perform_ordering(chunk_send, time_send, chunk_recv, time_recv)
    }
    
    class TACCLScheduler {
        +topology
        +route_sketch
        +collective
        +optimize(chunk_recv, time_recv, ...)
    }
    
    class SolveCommand {
        +handle(args, command)
    }
    
    SolveCommand --> TACCLRouting: uses
    SolveCommand --> HeuristicOrderer: uses
    SolveCommand --> TACCLScheduler: uses
    
    TACCLRouting --> HeuristicOrderer: provides input
    HeuristicOrderer --> TACCLScheduler: provides input
```

1. **TACCLRouting**: Determines optimal data paths through the network for each chunk of data
2. **HeuristicOrderer**: Orders the communication operations to minimize contention and maximize parallelism
3. **TACCLScheduler**: Creates a final schedule by optimizing for bandwidth and latency

Sources: [taccl/cli/solve.py:15-25]()

## Optimization Process

The `optimize_comm_sketch` function is the core implementation that generates the optimized algorithm:

```mermaid
sequenceDiagram
    participant Solver as "solve Command"
    participant Router as "TACCLRouting"
    participant Orderer as "HeuristicOrderer"
    participant Scheduler as "TACCLScheduler"
    
    Solver->>Router: optimize(distribute_over_links)
    Router-->>Solver: chunk_send, time_send, chunk_recv, time_recv
    
    Solver->>Orderer: perform_ordering(chunk_send, time_send, chunk_recv, time_recv)
    Orderer-->>Solver: ordered chunks and timing data
    
    Solver->>Scheduler: optimize(chunk_recv, time_recv, ...)
    Scheduler-->>Solver: cont_algo (continuous algorithm)
    
    Solver-->>Solver: Output algorithm JSON
```

The process transforms the user-provided sketch and topology into a concrete algorithm:

1. **Routing**: Determines which paths will be used to transfer data between nodes
2. **Ordering**: Decides the sequence of operations to optimize resource utilization
3. **Scheduling**: Creates a detailed schedule of send/receive operations with precise timing

Sources: [taccl/cli/solve.py:15-25]()

## Input Requirements

### Topology Specification

The topology can be specified in two ways:
1. Using a predefined topology type (DGX2, NDv2, HubAndSpoke, etc.)
2. Using a "custom" topology with detailed specifications in the topology file

The topology file contains profiling information about:
- Latency and bandwidth costs of intra-node and inter-node transfers
- Number of GPUs and NICs in the node
- Other hardware-specific parameters

For more details on topology files, see [Topology Files](#5.1).

### Communication Sketch

The sketch file guides the algorithm synthesis process by specifying:
1. A logical topology that determines how different nodes are connected
2. Link annotations for switches
3. Symmetry planes in the topology

For more details on sketch files, see [Sketch Files](#5.2).

Sources: [README.md:54-66]()

## Example Usage

Basic example for generating an Allgather algorithm for NVIDIA DGX-2:

```
cd taccl/examples
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This command will:
1. Use the DGX2 topology type
2. Generate an algorithm for the Allgather collective
3. Use the provided topology file containing profiling information for 1MB data transfers
4. Follow the communication sketch specified in the sketch file
5. Output the algorithm to a JSON file

Sources: [README.md:38-42](), [commands.sh:2-3]()

## Integration with the TACCL Workflow

The `solve` command is part of a larger workflow within TACCL:

```mermaid
flowchart LR
    subgraph "User Input"
        Topology["Topology File"]
        Sketch["Sketch File"]
    end
    
    subgraph "TACCL Commands"
        Solve["taccl solve"]
        Combine["taccl combine"]
        Ncclize["taccl ncclize"]
    end
    
    subgraph "Outputs"
        Algorithm["Algorithm JSON"]
        TACCLEF["TACCL-EF File"]
    end
    
    subgraph "Execution"
        MSCCL["MSCCL Runtime"]
    end
    
    Topology --> Solve
    Sketch --> Solve
    Solve --> Algorithm
    
    Algorithm --> Combine
    Combine --> Algorithm
    
    Algorithm --> Ncclize
    Ncclize --> TACCLEF
    
    TACCLEF --> MSCCL
```

1. `solve` generates the basic algorithm from topology and sketch files
2. `combine` (optional) can combine algorithms for more complex collectives like AllReduce
3. `ncclize` converts the algorithm to TACCL-EF format for execution
4. The MSCCL runtime executes the TACCL-EF file on the hardware

Sources: [README.md:31-72]()

## Next Steps

After generating an algorithm with the `solve` command, you can:

1. Use the algorithm directly for simple collectives
2. Combine it with other algorithms using the [combine Command](#4.2) for more complex collectives
3. Lower it to TACCL-EF format using the [ncclize Command](#4.3) for execution
4. Execute it using MSCCL runtime

Sources: [README.md:69-78]()

---

# Page: combine Command

# combine Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.sh](commands.sh)
- [taccl/cli/solve.py](taccl/cli/solve.py)

</details>



## Purpose and Overview

The `combine` command in TACCL is used to create combined collective communication algorithms from previously generated algorithms. Its primary purpose is to generate complex collective operations (such as AllReduce) by combining simpler operations (such as AllGather and ReduceScatter). This approach leverages the optimized data transfer patterns from previously generated algorithms to build more sophisticated collective communication implementations.

For information about generating the initial algorithms used by the combine command, see [solve Command](#4.1).

Sources: [README.md:44-49](), [taccl/cli/solve.py:116-149]()

## Command Syntax

```
taccl combine <topology> <collective> --topology-file <topology-file> \
    --sketch-file <sketch-file> --ts <timestamp> [--prefer-local-reduce-first]
```

### Parameters

| Parameter | Description |
|-----------|-------------|
| `<topology>` | The target hardware topology (e.g., DGX2, NDv2) |
| `<collective>` | The collective operation to use as a base (e.g., Allgather) |
| `--topology-file` | JSON file containing profiling information about the hardware |
| `--sketch-file` | JSON file specifying the communication sketch |
| `--ts` | Timestamp identifier of the send_dict from the previously generated algorithm |
| `--prefer-local-reduce-first` | Optional flag to prioritize local reduction operations |

Sources: [taccl/cli/solve.py:121-124]()

## How the Command Works

The `combine` command builds upon previously generated algorithms to create more complex collective operations. For example, an AllReduce operation consists of two phases: a ReduceScatter phase followed by an AllGather phase.

### Algorithm Composition Process

```mermaid
flowchart TD
    subgraph "Input"
        Topology["Topology File"]
        Sketch["Sketch File"]
        TS["Timestamp from AllGather"]
    end
    
    subgraph "Process"
        Load["Load Send Dictionary"]
        Process["Process Dictionary"]
        Order["Reverse Ordering"]
        OptimizeRev["Optimize Reversed Order"]
        BuildAlgo["Build Combined Algorithm"]
    end
    
    subgraph "Output"
        FinalAlgo["Combined Algorithm<br>JSON File"]
    end
    
    Topology --> Process
    Sketch --> Process
    TS --> Load
    Load --> Process
    Process --> Order
    Order --> OptimizeRev
    OptimizeRev --> BuildAlgo
    BuildAlgo --> FinalAlgo
```

Sources: [taccl/cli/solve.py:62-86](), [taccl/cli/solve.py:135-146]()

### AllReduce Construction Example

```mermaid
flowchart LR
    subgraph "AllReduce Operation"
        direction TB
        subgraph "Phase 1: ReduceScatter"
            direction LR
            RS["ReduceScatter<br>Operation"]
        end
        subgraph "Phase 2: AllGather"
            direction LR
            AG["AllGather<br>Operation"]
        end
        RS --> AG
    end
    
    subgraph "Implementation"
        direction TB
        AG_Algo["AllGather Algorithm<br>from solve command"]
        Rev_Order["Reversed Order<br>for ReduceScatter"]
        Combine["TACCLRevScheduler.build_allreduce()"]
    end
    
    AG_Algo --> |"Original Pattern"| AG
    AG_Algo --> |"Reverse for ReduceScatter"| Rev_Order
    Rev_Order --> |"Creates ReduceScatter"| RS
    AG_Algo --> Combine
    Rev_Order --> Combine
    Combine --> |"Creates"| AllReduce
```

Sources: [taccl/cli/solve.py:82-84]()

## Implementation Details

The `combine` command is implemented in the `make_handle_combine_comm_sketch` function in [taccl/cli/solve.py:116-149](). It follows these key steps:

1. Parses command-line arguments and validates inputs
2. Creates a node topology and collectives based on the input files
3. Calls the `optimize_reduction` function to:
   - Retrieve the send dictionary from a previously generated algorithm
   - Process the dictionary to extract chunk and time information
   - Perform ordering (reversing the chunk order for ReduceScatter)
   - Optimize the reversed order
   - Build the combined algorithm using the original and reversed patterns

The central algorithm composition happens in the `optimize_reduction` function [taccl/cli/solve.py:62-86](), which:

```mermaid
sequenceDiagram
    participant User as CLI User
    participant CLI as TACCL CLI
    participant Dict as Dictionary Processor
    participant Orderer as HeuristicOrderer
    participant Scheduler as TACCLRevScheduler
    
    User->>CLI: taccl combine with parameters
    CLI->>Dict: get_send_dict_base(ts)
    Dict->>Dict: process_dict()
    Dict->>Orderer: perform_ordering()
    Orderer->>Scheduler: optimize_reversed()
    Scheduler->>Scheduler: build_allreduce()
    Scheduler-->>CLI: Return combined algorithm
    CLI-->>User: Output algorithm JSON
```

Sources: [taccl/cli/solve.py:62-86](), [taccl/cli/solve.py:66-67](), [taccl/cli/solve.py:70-82](), [taccl/cli/solve.py:84]()

## Usage Examples

### Creating an AllReduce Algorithm from AllGather

First, generate an AllGather algorithm:

```bash
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json \
    --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This will produce an algorithm JSON file with a timestamp suffix. Then, use that timestamp to create an AllReduce algorithm:

```bash
taccl combine DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json \
    --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json --ts <timestamp>
```

### Example Commands for Different Platforms

For NVIDIA DGX-2 with sketch-1 (1MB data chunks):
```bash
taccl combine DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json \
    --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json --ts <timestamp>
```

For NVIDIA DGX-2 with sketch-2 (1KB data chunks):
```bash
taccl combine DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1KB.json \
    --sketch-file ../taccl/examples/sketch/sk2-dgx2-n2.json --ts <timestamp>
```

For Azure NDv2 with sketch-1 (1MB data chunks):
```bash
taccl combine NDv2 Allgather --topology-file ../taccl/examples/topo/topo-ndv2-1MB.json \
    --sketch-file ../taccl/examples/sketch/sk1-ndv2-n2.json --ts <timestamp>
```

Sources: [README.md:44-49](), [commands.sh:23-30]()

## Technical Component Interaction

```mermaid
classDiagram
    class TacclCLI {
        +handle_combine_comm_sketch()
    }
    
    class HeuristicOrderer {
        +perform_ordering()
        -reverse: bool
    }
    
    class TACCLRevScheduler {
        +optimize_reversed()
        +build_allreduce()
    }
    
    class DictionaryProcessor {
        +get_send_dict_base()
        +process_dict()
    }
    
    class Algorithm {
        -name: str
        -collective: Collective
        -topology: Topology
        -steps: list
    }
    
    TacclCLI --> HeuristicOrderer: creates with reverse=True
    TacclCLI --> TACCLRevScheduler: creates
    TacclCLI --> DictionaryProcessor: uses
    HeuristicOrderer --> DictionaryProcessor: processes data from
    TACCLRevScheduler --> Algorithm: creates combined
```

Sources: [taccl/cli/solve.py:62-70](), [taccl/cli/solve.py:81-84](), [taccl/cli/solve.py:144-145]()

## Next Steps

After generating a combined algorithm using the `taccl combine` command, you can:

1. Examine the generated algorithm JSON file for the optimized data transfer steps
2. Convert the algorithm to TACCL-EF format using the [ncclize Command](#4.3)
3. Execute the algorithm using the MSCCL runtime

Sources: [README.md:68-73]()

---

# Page: ncclize Command

# ncclize Command

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.sh](commands.sh)
- [taccl/cli/ncclize.py](taccl/cli/ncclize.py)

</details>



## Purpose and Scope

The `ncclize` command is responsible for converting TACCL-generated algorithms into TACCL-EF (Execution Format) XML files that can be executed by the MSCCL runtime. This command represents the final step in the TACCL workflow, transforming the optimized communication algorithm into a format that can be directly executed on hardware.

This page covers the command-line interface, parameters, transformation process, and output format. For information about generating the algorithms to be converted, see [solve Command](#4.1) and [combine Command](#4.2).

Sources: [README.md:69-72](), [taccl/cli/ncclize.py:1-62]()

## Command Position in TACCL Workflow

```mermaid
flowchart LR
    User([User])
    TopoFile["Topology File\n(JSON)"]
    SketchFile["Sketch File\n(JSON)"]
    AlgoFile["Algorithm File\n(JSON)"]
    TacclEF["TACCL-EF\n(XML)"]
    MSCCL["MSCCL Runtime"]
    Hardware["Hardware\n(GPUs, NICs)"]

    User -->|Creates| TopoFile
    User -->|Creates| SketchFile
    TopoFile & SketchFile -->|Input to| SolveCmd["taccl solve"]
    SolveCmd -->|Generates| AlgoFile
    AlgoFile -->|Input to| NcclizeCmd["taccl ncclize"]
    NcclizeCmd -->|Produces| TacclEF
    TacclEF -->|Executed by| MSCCL
    MSCCL -->|Runs on| Hardware
```

Sources: [README.md:12-13](), [README.md:69-72]()

## Command Syntax

```
taccl ncclize <algorithm_file.json> [options]
```

### Required Arguments

- `<algorithm_file.json>`: Path to one or more algorithm files generated by the `solve` or `combine` commands

### Key Options

- `--instances <num>`: Number of interleaved instances of the algorithm to create (default: 1)
- `--scale-remote <num>`: Scaling factor for remote communications (default: 1)
- `--remap-scratch`: Remap scratch buffer indices into free input/output indices
- `--no-remap-scratch`: Don't remap scratch buffer indices (mutually exclusive with `--remap-scratch`)
- `--no-merge-contiguous`: Disable merging of sends/receives from/to contiguous memory
- `--extra-contig`: Enable additional contiguity optimizations
- `--channel-policy {MatchTopology, ...}`: Channel allocation policy (default: MatchTopology)
- `--prefix <string>`: Add a prefix to the output XML filename

Sources: [taccl/cli/ncclize.py:7-21](), [taccl/cli/ncclize.py:24-60]()

## The Ncclize Process

The `ncclize` command performs several important transformations when converting algorithms to TACCL-EF format:

```mermaid
flowchart TD
    AlgoJSON["Algorithm\n(JSON)"]
    
    subgraph "ncclize Transformations"
        RemapScratch["Remap Scratch Buffers"]
        MergeContiguous["Merge Contiguous Memory"]
        ScaleRemote["Scale for Remote Communication"]
        ChannelAlloc["Allocate Channels"]
        FormatXML["Format as XML"]
    end
    
    TACCLEF["TACCL-EF File\n(XML)"]
    
    AlgoJSON --> RemapScratch
    RemapScratch --> MergeContiguous
    MergeContiguous --> ScaleRemote
    ScaleRemote --> ChannelAlloc
    ChannelAlloc --> FormatXML
    FormatXML --> TACCLEF
```

Sources: [taccl/cli/ncclize.py:35-48]()

### 1. Buffer Remapping

When `--remap-scratch` is enabled, scratch buffer indices are remapped into free input/output indices. This optimization reduces the total number of buffers required to execute the algorithm.

### 2. Contiguous Memory Optimization

By default, the command merges sends and receives that operate on contiguous memory locations. This reduces the total number of operations and improves performance. This behavior can be disabled with `--no-merge-contiguous`.

### 3. Remote Communication Scaling

The `--scale-remote` parameter increases the number of channels used for inter-node (remote) communications. This can improve performance on systems where remote communications have higher latency and lower bandwidth compared to intra-node communications.

### 4. Channel Allocation

The `--channel-policy` parameter determines how communication channels are allocated. The default policy, `MatchTopology`, allocates channels to match the physical topology of the system.

Sources: [taccl/cli/ncclize.py:35-48]()

## Output Format: TACCL-EF

The output of the `ncclize` command is a TACCL-EF file in XML format. This file contains a detailed schedule of GPU data transfers that implement the target collective operation. The file follows a structure that can be interpreted by the MSCCL runtime.

The naming convention for the output file is:
```
<algorithm_name>_i<instances>_scRemote<scale_remote>[_extraContig][_IBContig]<prefix>.sccl.xml
```

Sources: [taccl/cli/ncclize.py:50-58]()

## Integration with MSCCL

The generated TACCL-EF file serves as input to the MSCCL runtime, which executes the algorithm on the target hardware. To use the generated file with MSCCL:

1. Set up MSCCL according to its repository instructions
2. Use the TACCL-EF file with MSCCL by setting the environment variable:
   ```
   MSCCL_XML_FILES=<path-to-taccl-ef-file>
   ```

Sources: [README.md:74-78]()

## Example Usage

Basic usage converting an algorithm file with default settings:
```
$ taccl ncclize algorithm.json
```

Usage with multiple instances for higher throughput:
```
$ taccl ncclize algorithm.json --instances 4
```

Optimizing for remote communications on a multi-node system:
```
$ taccl ncclize algorithm.json --instances 2 --scale-remote 2 --extra-contig
```

Complete workflow example for a 2-node DGX-2 AllGather operation:
```
$ taccl solve DGX2 Allgather --topology-file topo-dgx2-1MB.json --sketch-file sk1-dgx2-n2.json -o allgather.json
$ taccl ncclize allgather.json --instances 2 --scale-remote 2
```

The output will be a file named approximately: `Allgather_i2_scRemote2_IBContig.sccl.xml`

Sources: [README.md:69-72](), [commands.sh:1-42](), [taccl/cli/ncclize.py:50-58]()

## Performance Considerations

When choosing parameters for the `ncclize` command, consider:

1. **Number of instances**: More instances can increase throughput but may compete for resources. When there are already many threadblocks being used per GPU, using a single instance typically yields the best performance.

2. **Scale remote factor**: For multi-node operations where inter-node communication is a bottleneck, increasing this value can help balance performance.

3. **Contiguity optimizations**: The `--extra-contig` and default `IBContig` optimizations can significantly improve performance by reducing the number of transfers.

4. **Channel policy**: The default `MatchTopology` policy works well for most cases, but alternative policies may be better for specific hardware configurations.

Sources: [README.md:69-72](), [taccl/cli/ncclize.py:35-48]()

## Detailed Transformation Process

```mermaid
classDiagram
    class "AlgorithmJSON" {
        name: string
        collective: object
        topology: object
        steps: array
    }
    
    class "NcclizeTransformer" {
        remap_scratch()
        merge_contiguous()
        scale_remote_comm()
        allocate_channels()
        generate_xml()
    }
    
    class "TACCL-EF XML" {
        algorithms: array
        threads: array
        sends/recvs: array
    }
    
    "AlgorithmJSON" --> "NcclizeTransformer": input
    "NcclizeTransformer" --> "TACCL-EF XML": output
```

Sources: [taccl/cli/ncclize.py:35-48](), [README.md:12-13]()

## Troubleshooting

If you encounter issues with the generated TACCL-EF files:

1. **File size is unexpectedly large**: This may indicate that contiguous memory operations were not properly merged. Try using the `--extra-contig` flag.

2. **Performance is lower than expected**: Try adjusting the number of instances and scale-remote parameters to find the optimal configuration for your hardware.

3. **MSCCL runtime errors**: Ensure that the collective operation and topology used in the algorithm match the hardware configuration where MSCCL is running.

Sources: [README.md:74-78](), [taccl/cli/ncclize.py:35-48]()

---

# Page: Input Formats

# Input Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INPUT_GUIDE.md](INPUT_GUIDE.md)
- [README.md](README.md)

</details>



This document provides a comprehensive guide to the input file formats used by TACCL. It covers the structure, purpose, and usage of topology files and sketch files, which are essential components for generating efficient collective communication algorithms. For information on the CLI commands that use these input formats, see [Command-Line Interface](#4).

## Overview of Input Formats in TACCL

TACCL relies on two primary input formats to generate optimized collective communication algorithms:

1. **Topology Files**: JSON files that define the hardware configuration and contain profiling information about nodes, including latency and bandwidth costs.
2. **Sketch Files**: JSON files that define communication sketches to guide the algorithm synthesis process.

The following diagram illustrates how these input formats fit into the overall TACCL workflow:

```mermaid
flowchart TD
    subgraph "Input Formats"
        TopoFile["Topology File (.json)"]
        SketchFile["Sketch File (.json)"]
    end

    subgraph "TACCL Commands"
        SolveCmd["taccl solve"]
        NcclizeCmd["taccl ncclize"]
        CombineCmd["taccl combine"]
    end

    subgraph "Output"
        AlgoFile["Algorithm (.json)"]
        TACCLEF["TACCL-EF (.xml)"]
    end

    TopoFile -->|"Defines hardware<br>topology"| SolveCmd
    SketchFile -->|"Guides algorithm<br>synthesis"| SolveCmd
    SolveCmd -->|"Generates"| AlgoFile
    AlgoFile -->|"Input to"| NcclizeCmd
    AlgoFile -->|"Input to"| CombineCmd
    NcclizeCmd -->|"Produces"| TACCLEF
    CombineCmd -->|"Creates"| AlgoFile
```

Sources: [README.md:29-51]()

## Input Files Structure Relationship

The diagram below shows the relationship between the input file components and how they map to code entities:

```mermaid
classDiagram
    class TopologyFile {
        name: string
        gpus_per_node: int
        nics_per_node: int
        alpha: float
        node_betas_list: float[]
        node_invbws_list: float[]
        remote_alpha: float
        remote_beta: float
        remote_invbw: float
    }

    class SketchFile {
        collective: string
        sketch_type: string
        num_nodes: int
        switches: array
        symmetry: array
    }

    class NodeTopology {
        +parse_and_get_topo()
    }

    class RouteSketch {
        +parse_sketch()
    }

    class TacclSolve {
        +solve_command()
    }

    TopologyFile --> NodeTopology: "parsed by"
    SketchFile --> RouteSketch: "parsed by"
    NodeTopology --> TacclSolve: "used by"
    RouteSketch --> TacclSolve: "used by"
```

Sources: [INPUT_GUIDE.md:1-22](), [README.md:54-66]()

## Topology Files

Topology files in JSON format provide TACCL with the necessary information about the hardware configuration. They contain profiling data about the node, including latency and bandwidth costs for both intra-node and inter-node transfers.

### Structure of a Topology File

A typical topology file contains the following key components:

1. **Node Configuration**: Basic information about the node
2. **Link Profile**: Performance characteristics of the links

```mermaid
flowchart LR
    subgraph "Topology File"
        NC["Node Configuration"]
        LP["Link Profile"]
    end

    subgraph "Node Configuration"
        name["name: string"]
        gpus["gpus_per_node: int"]
        nics["nics_per_node: int"]
    end

    subgraph "Link Profile"
        alpha["alpha: float"]
        beta["node_betas_list: float[]"]
        invbw["node_invbws_list: float[]"]
        ralpha["remote_alpha: float"]
        rbeta["remote_beta: float"]
        rinvbw["remote_invbw: float"]
    end

    NC --- name
    NC --- gpus
    NC --- nics
    LP --- alpha
    LP --- beta
    LP --- invbw
    LP --- ralpha
    LP --- rbeta
    LP --- rinvbw
```

Sources: [INPUT_GUIDE.md:3-18]()

### Node Configuration Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Identifier for the algorithm |
| `gpus_per_node` | integer | Number of GPUs in one node |
| `nics_per_node` | integer | Number of NICs (Network Interface Cards) in a node |

### Link Profile Fields

| Field | Type | Description |
|-------|------|-------------|
| `alpha` | float | Alpha-cost (latency) of the intra-node links |
| `node_betas_list` | array of floats | List of beta-costs (bandwidth) of the intra-node links in ascending order |
| `node_invbws_list` | array of floats | List of total costs (alpha + beta) of the intra-node links |
| `remote_alpha` | float | Alpha-cost of an inter-node link |
| `remote_beta` | float | Beta-cost of an inter-node link |
| `remote_invbw` | float | Total cost of remote links (remote_alpha + remote_beta) |

Sources: [INPUT_GUIDE.md:6-17]()

### Known vs. Custom Topologies

TACCL supports both predefined ("known") topologies and custom topologies:

#### Known Topologies
For predefined topologies (such as "DGX2", "NDv2", "HubAndSpoke"), the link connection matrix is already defined in the codebase, specifically in `taccl/topologies/generic.py`. In this case, the topology file only needs to provide the node configuration and link profile information.

#### Custom Topologies
For custom topologies (specified with `<topo>` as "custom"), the topology file must also include:

| Field | Type | Description |
|-------|------|-------------|
| `links` | matrix | Connection matrix where `links[dst][src]` is 1 if there is a link from `src` to `dst` |
| `betas` | matrix | Matrix of beta-costs for each link |
| `invbws` | matrix | Matrix of total costs (alpha + beta) for each link |

Sources: [README.md:54-58](), [INPUT_GUIDE.md:23-24]()

### Guidelines for Link Profiles

1. Beta values are calculated by multiplying a beta (in us/MB) by the input size (MB) for which you are generating an algorithm.
2. Ensure that all link profile costs have a sufficiently large integral part, as TACCL's ILP encoding rounds down costs to integers in some stages. Multiplying all values by a small factor (e.g., 10) can help preserve precision without changing the synthesis problem.

Sources: [INPUT_GUIDE.md:19-22]()

### Example Topology File

Here's an abstract representation of what a topology file for a DGX2 system might contain:

```
{
  "name": "topo-dgx2-1MB",
  "gpus_per_node": 16,
  "nics_per_node": 8,
  "alpha": 1.2,
  "node_betas_list": [2.4, 3.6],
  "node_invbws_list": [3.6, 4.8],
  "remote_alpha": 5.0,
  "remote_beta": 8.0,
  "remote_invbw": 13.0
}
```

Sources: [README.md:41]()

## Sketch Files

Sketch files define communication sketches that guide TACCL's algorithm synthesis process. They play a crucial role in the human-in-the-loop approach that TACCL employs for designing efficient collective communication algorithms.

### Purpose of Communication Sketches

Communication sketches serve three main purposes:

1. Create a logical topology that determines how different nodes are connected to each other
2. Annotate links which form a switch
3. Annotate symmetry planes in the topology

```mermaid
flowchart TD
    subgraph "Communication Sketch"
        LT["Logical Topology"]
        SA["Switch Annotation"]
        SP["Symmetry Planes"]
    end

    LT -->|"Defines"| NT["Node Connections"]
    SA -->|"Identifies"| SL["Switch Links"]
    SP -->|"Optimizes"| GS["Generation & Scheduling"]

    subgraph "Algorithm Synthesis"
        R["Routing"]
        O["Ordering"]
        S["Scheduling"]
    end

    NT -->|"Input to"| R
    SL -->|"Constrains"| R
    GS -->|"Improves"| O
    GS -->|"Improves"| S
```

Sources: [README.md:60-66]()

### Structure of a Sketch File

A sketch file contains information about the collective operation, the sketch type, and the specifications for the logical topology:

| Field | Type | Description |
|-------|------|-------------|
| `collective` | string | The type of collective operation (e.g., "Allgather", "AllToAll") |
| `sketch_type` | string | The type of sketch (e.g., "ring", "tree") |
| `num_nodes` | integer | The number of nodes in the topology |
| `switches` | array | Annotation of links that form a switch |
| `symmetry` | array | Annotation of symmetry planes in the topology |

Sources: [README.md:60-66]()

### Relationship to Algorithm Synthesis

The sketch file guides the TACCL solver through the algorithm synthesis process. The solver uses the sketch to determine the routing, ordering, and scheduling of data transfers:

```mermaid
sequenceDiagram
    participant User
    participant Sketch as "Sketch File"
    participant Topo as "Topology File"
    participant Solve as "taccl solve"
    participant Route as "TACCL Routing"
    participant Order as "Heuristic Orderer"
    participant Schedule as "TACCL Scheduler"
    participant Algo as "Algorithm"

    User->>Sketch: Creates
    User->>Topo: Provides
    Sketch->>Solve: Input
    Topo->>Solve: Input
    Solve->>Route: Invokes with sketch constraints
    Route->>Order: Produces chunks and times
    Order->>Schedule: Provides ordered chunks
    Schedule->>Algo: Generates optimized algorithm
    Algo->>User: Generated JSON
```

Sources: [README.md:32-42]()

### Example Sketch File

Here's an abstract representation of what a sketch file for an Allgather operation on a DGX2 system might contain:

```
{
  "collective": "Allgather",
  "sketch_type": "ring",
  "num_nodes": 2,
  "switches": [[0, 1]],
  "symmetry": [[0, 1]]
}
```

Sources: [README.md:41-42]()

## Usage with TACCL Commands

The input files are used with the following TACCL commands:

### taccl solve

The `taccl solve` command uses both topology and sketch files to generate an algorithm:

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> -o <output.json>
```

Example:
```
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

### taccl combine

For combining collectives like AllReduce, the `taccl combine` command uses the output of `taccl solve` along with the original input files:

```
taccl combine <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> --ts <ts>
```

Where `<ts>` is the timestamp used to save the send_dict of the AllGather algorithm.

### taccl ncclize

Once an algorithm is generated, it can be lowered to TACCL-EF format using the `taccl ncclize` command:

```
taccl ncclize <output.json> --instances <instances>
```

Where `<instances>` determines the multiple used to increase the number of channels for sends and receives.

Sources: [README.md:32-51](), [README.md:68-73]()

## File Locations

Examples of input files can be found in the repository:

- Topology files: `taccl/examples/topo/`
- Sketch files: `taccl/examples/sketch/`

These example files can be used as templates for creating your own input files.

Sources: [README.md:41-42](), [README.md:66]()

## Best Practices

When creating input files for TACCL, consider the following best practices:

1. **Topology Files**:
   - Ensure link profile costs have sufficient precision (multiply by a factor if necessary)
   - Provide accurate profiling information for your specific hardware
   - For custom topologies, carefully define the connection matrices

2. **Sketch Files**:
   - Choose appropriate sketch types based on the collective operation
   - Define symmetry planes to enable optimization in the algorithm synthesis
   - Properly annotate switches to reflect the actual hardware topology

By following these guidelines, you can help TACCL generate more efficient algorithms for your specific hardware configuration.

Sources: [INPUT_GUIDE.md:19-22]()

---

# Page: Topology Files

# Topology Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INPUT_GUIDE.md](INPUT_GUIDE.md)
- [README.md](README.md)
- [taccl/cli/known_topologies.py](taccl/cli/known_topologies.py)

</details>



This document describes the format and usage of topology files in the TACCL system. Topology files are essential JSON configuration files that define the hardware architecture on which collective communication algorithms will run. They provide the system with critical information about the node configuration and performance characteristics of the communication links.

For information about communication sketches that work alongside topology files, see [Sketch Files](#5.2).

## Purpose of Topology Files

Topology files serve to:

1. Define the hardware configuration of nodes (number of GPUs, NICs)
2. Provide performance profiles for different communication links (intra-node and inter-node)
3. Support the algorithm generation process by enabling accurate modeling of data transfer costs

```mermaid
flowchart TD
    subgraph "TACCL Workflow"
        TopoFile["Topology File<br>(Hardware Configuration)"]
        SketchFile["Sketch File<br>(Communication Pattern)"]
        TacclSolve["taccl solve"]
        Algorithm["Generated Algorithm"]
        
        TopoFile -->|Input| TacclSolve
        SketchFile -->|Input| TacclSolve
        TacclSolve -->|Output| Algorithm
    end
```

Sources: [README.md:31-36]()

## Topology Types in TACCL

TACCL supports both predefined topology types and custom topologies:

```mermaid
classDiagram
    class KnownTopologies {
        +constructors
        +create(args)
    }
    
    class Topology {
        <<interface>>
        +links: matrix
        +bandwidths: matrix
    }
    
    class HubAndSpoke {
        +links: matrix
        +bandwidths: matrix
    }
    
    class DGX2 {
        +links: matrix
        +bandwidths: matrix
    }
    
    class NDv2 {
        +links: matrix
        +bandwidths: matrix
    }
    
    class Custom {
        +links: matrix
        +bandwidths: matrix
    }
    
    KnownTopologies --> Topology: creates
    Topology <|-- HubAndSpoke
    Topology <|-- DGX2
    Topology <|-- NDv2
    Topology <|-- Custom
```

Sources: [taccl/cli/known_topologies.py:8-45](), [README.md:54-58]()

## Topology File Format

Topology files are JSON documents with two main sections:
1. Node configuration information
2. Link profiling information

### Basic Structure

```mermaid
graph TD
    subgraph "Topology File<br>(JSON)"
        NodeConfig["Node Configuration<br>- name<br>- gpus_per_node<br>- nics_per_node"]
        LinkProfile["Link Profiling<br>- alpha<br>- node_betas_list<br>- node_invbws_list<br>- remote_alpha<br>- remote_beta<br>- remote_invbw"]
    end
```

Sources: [INPUT_GUIDE.md:6-17]()

### Required Fields

#### For Known Topologies

For predefined topologies (HubAndSpoke, DGX2, NDv2), the link connection matrix is already defined in the TACCL codebase. The topology file only needs to contain:

**Node Configuration:**
* `name`: Identifier for the topology/algorithm
* `gpus_per_node`: Number of GPUs in one node
* `nics_per_node`: Number of NICs in a node

**Link Profiling:**
* `alpha`: Alpha-cost (latency) of intra-node links
* `node_betas_list`: List of beta-costs (bandwidth-related) of intra-node links in ascending order
* `node_invbws_list`: List of total costs (alpha + beta) of intra-node links
* `remote_alpha`: Alpha-cost of inter-node links
* `remote_beta`: Beta-cost of inter-node links
* `remote_invbw`: Total cost of remote links (remote_alpha + remote_beta)

#### For Custom Topologies

When using the "custom" topology type, additional matrices are required:
* `links`: Connection matrix defining the topology
* `betas`: Matrix of bandwidth-related costs
* `invbws`: Matrix of total costs

Sources: [INPUT_GUIDE.md:3-21]()

## Example Topology File

Here's a simplified example of a topology file for a DGX2 node:

```json
{
  "name": "topo-dgx2-1MB",
  "gpus_per_node": 16,
  "nics_per_node": 8,
  "alpha": 5.0,
  "node_betas_list": [10.0, 20.0],
  "node_invbws_list": [15.0, 25.0],
  "remote_alpha": 20.0,
  "remote_beta": 50.0,
  "remote_invbw": 70.0
}
```

Sources: [README.md:41](), [INPUT_GUIDE.md:6-17]()

## Performance Profiling Guidelines

When creating topology files, it's important to follow certain guidelines for accurate algorithm generation:

1. **Beta value calculation**: Beta values are obtained by multiplying a beta (in μs/MB) by the input size (MB) for which you are trying to generate an algorithm.

2. **Value scaling**: Ensure all link profile costs have a significant integral part, as TACCL's ILP encoding rounds down costs to integers in some stages. For example, if your profile has small decimal values like `alpha=0.3`, multiply all values by a factor (e.g., 10) to prevent information loss.

3. **Relative costs**: The relationships between different link types should accurately reflect their relative performance in the actual hardware.

```mermaid
flowchart LR
    subgraph "Performance Profiling Process"
        Measure["Measure Link<br>Performance"]
        Calculate["Calculate<br>alpha & beta values"]
        Scale["Scale values for<br>ILP encoding"]
        Validate["Validate relative<br>performance ratios"]
        Export["Export to<br>Topology File"]
        
        Measure --> Calculate
        Calculate --> Scale
        Scale --> Validate
        Validate --> Export
    end
```

Sources: [INPUT_GUIDE.md:19-21]()

## Using Topology Files in TACCL

To use a topology file with TACCL, you provide it as an argument to the `solve` command along with the topology type and a sketch file:

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> -o <output.json>
```

Where:
- `<topo>` is one of: "custom", "HubAndSpoke", "DGX2", or "NDv2"
- `<topo-file.json>` is the path to your topology file
- `<coll>` is the collective operation (e.g., "Allgather")
- `<sketch.json>` is the path to your sketch file
- `<output.json>` is the output path for the generated algorithm

Examples of topology files can be found in the `taccl/examples/topo` directory, including files for DGX-2 and NDv2 nodes.

```mermaid
graph TD
    subgraph "TACCL solve Command"
        TopoArg["<topo><br>DGX2, NDv2, etc."]
        TopoFile["--topology-file<br><topo-file.json>"]
        CollArg["<coll><br>Allgather, AllReduce, etc."]
        SketchFile["--sketch-file<br><sketch.json>"]
        OutputFile["-o<br><output.json>"]
        
        TacclSolve["taccl solve"]
        
        TopoArg -->|1. Topology type| TacclSolve
        TopoFile -->|2. Profiling data| TacclSolve
        CollArg -->|3. Collective type| TacclSolve
        SketchFile -->|4. Communication pattern| TacclSolve
        TacclSolve -->|Output| OutputFile
    end
```

Sources: [README.md:31-42](), [taccl/cli/known_topologies.py:8-45]()

## Creating Custom Topologies

To create a custom topology:

1. Use "custom" as the topology type
2. Provide additional matrices in your topology file:
   - `links`: A matrix where `links[dst][src]` is 1 if there is a link from `src` to `dst`
   - `betas`: A matrix of bandwidth-related costs for each link
   - `invbws`: A matrix of total costs for each link

You can also add new node topologies by creating a separate function in `taccl/cli/known_topologies.py`.

Sources: [README.md:54-58](), [INPUT_GUIDE.md:23-24]()

## Relationship to Other TACCL Components

Topology files work in conjunction with sketch files to generate optimized collective communication algorithms. While topology files define the hardware capabilities, sketch files define the communication pattern to be implemented.

```mermaid
graph TD
    subgraph "TACCL System Data Flow"
        TopoFile["Topology File<br>(Hardware Definition)"]
        SketchFile["Sketch File<br>(Communication Pattern)"]
        
        NodeTopology["NodeTopology Object"]
        CollectiveObj["Collective Object"]
        
        TacclSolve["taccl solve"]
        AlgorithmObj["Algorithm Object"]
        OutputJson["Algorithm JSON"]
        
        TopoFile -->|Parsed into| NodeTopology
        SketchFile -->|Parsed into| CollectiveObj
        
        NodeTopology -->|Input to| TacclSolve
        CollectiveObj -->|Input to| TacclSolve
        
        TacclSolve -->|Creates| AlgorithmObj
        AlgorithmObj -->|Serialized to| OutputJson
    end
```

Sources: [README.md:31-36]()

## Summary

Topology files provide TACCL with the hardware configuration and performance characteristics needed to generate optimized collective communication algorithms. By accurately profiling your hardware and creating appropriate topology files, you can ensure that TACCL produces algorithms that are tailored to your specific hardware environment.

---

# Page: Sketch Files

# Sketch Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INPUT_GUIDE.md](INPUT_GUIDE.md)
- [README.md](README.md)
- [taccl/examples/sketch/sk1-dgx2-n2.json](taccl/examples/sketch/sk1-dgx2-n2.json)
- [taccl/examples/sketch/sk2-dgx2-n2.json](taccl/examples/sketch/sk2-dgx2-n2.json)

</details>



Sketch files are JSON configuration files that provide human guidance to TACCL's algorithm synthesis process. They define logical communication patterns that help optimize collective communication operations across distributed GPU systems.

For information about the overall TACCL workflow, see [Overview](#1). For details about topology files that are used alongside sketch files, see [Topology Files](#5.1).

## Purpose of Sketch Files

In TACCL's human-in-the-loop approach, sketch files serve three primary purposes:

1. Create a logical topology that determines how different nodes are connected to each other
2. Annotate links which form a switch within the topology
3. Annotate symmetry planes in the topology to enable optimizations

Sources: [README.md:60-66]()

## Sketch File Structure

A sketch file is a JSON document with the following key components:

| Field | Type | Description |
|-------|------|-------------|
| `nnodes` | Integer | Number of nodes in the system |
| `intranode_sketch` | Object | Defines how GPUs within a node are connected |
| `internode_sketch` | Object | Defines how nodes are connected to each other |
| `symmetry_offsets` | Array | Defines symmetry planes in the topology |
| `hyperparameters` | Object | Additional parameters for algorithm synthesis |

### Structure Diagram

```mermaid
classDiagram
    class SketchFile {
        +int nnodes
        +IntraNodeSketch intranode_sketch
        +InterNodeSketch internode_sketch
        +list symmetry_offsets
        +Hyperparameters hyperparameters
    }
    
    class IntraNodeSketch {
        +string strategy
        +list switches
        +list switch_hyperedge_strategy
    }
    
    class InterNodeSketch {
        +string strategy
        +object internode_conn
        +object gpus_to_sender_rev_map
        +boolean enforce_ordering
    }
    
    class Hyperparameters {
        +int input_chunkup
    }
    
    SketchFile --> IntraNodeSketch : contains
    SketchFile --> InterNodeSketch : contains
    SketchFile --> Hyperparameters : contains
```

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json:1-27](), [taccl/examples/sketch/sk2-dgx2-n2.json:1-34]()

## Component Details

### Intranode Sketch

The `intranode_sketch` defines how GPUs within a node are connected:

```json
"intranode_sketch": {
    "strategy": "switch",
    "switches": [[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]],
    "switch_hyperedge_strategy": ["uc-min"]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `strategy` | String | The connection strategy for GPUs within a node. Currently, "switch" is the main supported strategy. |
| `switches` | Array of Arrays | Lists of GPU IDs that form switches. Each list represents a separate switch. |
| `switch_hyperedge_strategy` | Array | Strategy for creating hyperedges within switches. Options include "uc-min" (minimize connections) and "uc-max" (maximize connections). |

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json:3-7](), [taccl/examples/sketch/sk2-dgx2-n2.json:3-7]()

### Internode Sketch

The `internode_sketch` defines how nodes are connected to each other:

```json
"internode_sketch": {
    "strategy": "relay",
    "internode_conn": {"1": [0], "3": [2], "5": [4], "7": [6]},
    "gpus_to_sender_rev_map": {
        "1": [0, 1],
        "3": [2, 3],
        "5": [4, 5],
        "7": [6, 7]
    },
    "enforce_ordering": true
}
```

| Field | Type | Description |
|-------|------|-------------|
| `strategy` | String | The connection strategy for nodes. Currently, "relay" is the main supported strategy. |
| `internode_conn` | Object or String | Defines how nodes are connected. Can be a mapping of node IDs to lists of connected node IDs, or the string "direct-map" for a one-to-one mapping. |
| `gpus_to_sender_rev_map` | Object | Maps GPUs to sending entities. Can group multiple GPUs under a single sender. |
| `enforce_ordering` | Boolean | (Optional) When true, enforces a specific ordering of operations. |

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json:8-22](), [taccl/examples/sketch/sk2-dgx2-n2.json:8-28]()

### Symmetry Offsets

The `symmetry_offsets` field defines symmetry planes in the topology:

```json
"symmetry_offsets": [[2, 16], [16, 32]]
```

Each pair of numbers represents a symmetry plane in the topology, which TACCL can leverage for optimizations.

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json:23](), [taccl/examples/sketch/sk2-dgx2-n2.json:29]()

### Hyperparameters

The `hyperparameters` field includes additional parameters for algorithm synthesis:

```json
"hyperparameters": {
    "input_chunkup": 2
}
```

| Field | Type | Description |
|-------|------|-------------|
| `input_chunkup` | Integer | Number of chunks to divide the input data into, affecting parallelism. |

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json:24-26](), [taccl/examples/sketch/sk2-dgx2-n2.json:30-32]()

## Sketch Files in TACCL Workflow

Sketch files are a key input to the TACCL algorithm synthesis process:

```mermaid
graph TD
    User([User]) -->|Creates| SketchFile["Sketch File (JSON)"]
    User -->|Creates| TopoFile["Topology File (JSON)"]
    
    SketchFile -->|Input to| TacclSolve["taccl solve command"]
    TopoFile -->|Input to| TacclSolve
    
    TacclSolve -->|Generates| Algorithm["Algorithm (JSON)"]
    
    Algorithm -->|Input to| TacclNcclize["taccl ncclize command"]
    TacclNcclize -->|Produces| TACCL_EF["TACCL-EF XML"]
    
    TACCL_EF -->|Executed by| MSCCL["MSCCL Runtime"]
```

Sources: [README.md:29-42]()

## Example Sketch Patterns

TACCL provides example sketch files in the `taccl/examples/sketch/` directory. Let's examine two different approaches to sketching a DGX-2 system with 2 nodes.

### Connection-Minimizing Sketch

```mermaid
graph TD
    subgraph "Node 0 GPUs"
        N0GPU0["GPU 0"] --- N0GPU1["GPU 1"]
        N0GPU2["GPU 2"] --- N0GPU3["GPU 3"]
        N0GPU4["GPU 4"] --- N0GPU5["GPU 5"]
        N0GPU6["GPU 6"] --- N0GPU7["GPU 7"]
    end
    
    subgraph "Node 1 GPUs"
        N1GPU0["GPU 16"] --- N1GPU1["GPU 17"]
        N1GPU2["GPU 18"] --- N1GPU3["GPU 19"]
        N1GPU4["GPU 20"] --- N1GPU5["GPU 21"]
        N1GPU6["GPU 22"] --- N1GPU7["GPU 23"]
    end
    
    N0GPU1 -.->|"internode_conn"| N1GPU0
    N0GPU3 -.->|"internode_conn"| N1GPU2
    N0GPU5 -.->|"internode_conn"| N1GPU4
    N0GPU7 -.->|"internode_conn"| N1GPU6
```

This pattern:
- Uses `"switch_hyperedge_strategy": ["uc-min"]` to minimize connections
- Groups pairs of GPUs under single senders in `gpus_to_sender_rev_map`
- Sets `"enforce_ordering": true` to maintain specific data flow
- Uses `"input_chunkup": 2` to divide input data into two chunks

Source: [taccl/examples/sketch/sk1-dgx2-n2.json:1-27]()

### Direct-Mapped Sketch

```mermaid
graph TD
    subgraph "Node 0 GPUs"
        N0GPU0["GPU 0"]
        N0GPU1["GPU 1"]
        N0GPU2["GPU 2"]
        N0GPU3["GPU 3"]
    end
    
    subgraph "Node 1 GPUs"
        N1GPU0["GPU 16"]
        N1GPU1["GPU 17"]
        N1GPU2["GPU 18"]
        N1GPU3["GPU 19"]
    end
    
    N0GPU0 -.->|"direct-map"| N1GPU0
    N0GPU1 -.->|"direct-map"| N1GPU1
    N0GPU2 -.->|"direct-map"| N1GPU2
    N0GPU3 -.->|"direct-map"| N1GPU3
```

This pattern:
- Uses `"switch_hyperedge_strategy": ["uc-max"]` to maximize connections
- Uses `"internode_conn": "direct-map"` for one-to-one GPU mapping
- Maps each GPU to its own sender in `gpus_to_sender_rev_map`
- Uses `"input_chunkup": 1` to keep input data as a single chunk

Source: [taccl/examples/sketch/sk2-dgx2-n2.json:1-34]()

## Using Sketch Files

Sketch files are used with the `taccl solve` command to generate algorithm JSON files:

```
taccl solve <topo> <coll> --topology-file <topo-file.json> --sketch-file <sketch.json> -o <output.json>
```

For example:

```
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This process is typically followed by using the `taccl ncclize` command to convert the generated algorithm to TACCL-EF format for execution with MSCCL.

Sources: [README.md:34-42]()

## Best Practices

1. **Start with examples**: Use the examples in `taccl/examples/sketch/` as a starting point
2. **Consider your hardware**: Choose strategies that match your hardware capabilities
3. **Experiment with strategies**: Try both "uc-min" and "uc-max" hyperedge strategies
4. **Define symmetry planes**: Properly defining symmetry planes can lead to more efficient algorithms
5. **Adjust chunking**: The `input_chunkup` parameter can be tuned for different data sizes and communication patterns

## Troubleshooting

Common issues when working with sketch files include:

- **JSON syntax errors**: Ensure your JSON is valid (proper commas, brackets, etc.)
- **Invalid GPU IDs**: Ensure all referenced GPU IDs exist in your topology
- **Connectivity conflicts**: Make sure your internode connections match your hardware capabilities
- **Performance issues**: If the generated algorithm doesn't perform well, try adjusting the `switch_hyperedge_strategy` or `input_chunkup` parameters

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [commands.sh](commands.sh)

</details>



This page provides practical examples of using TACCL in various scenarios. It demonstrates how to apply the tool to generate collective communication algorithms for different hardware platforms and communication patterns. For conceptual information about collective operations, see [Collective Communications](#3.1), and for detailed information about topologies, see [Topologies](#3.2).

## Basic Workflow Examples

Let's start with a demonstration of the typical TACCL workflow, which consists of three main steps:

1. Generate an algorithm using the `solve` command
2. (Optional) Combine algorithms for more complex collectives using the `combine` command
3. Lower the algorithm to TACCL-EF format using the `ncclize` command

The following diagram illustrates this workflow:

```mermaid
flowchart TD
    subgraph "Step 1: Algorithm Generation"
        TopoFile["Topology File\n(JSON)"] --> Solve["taccl solve"]
        SketchFile["Sketch File\n(JSON)"] --> Solve
        Solve --> AlgoFile["Algorithm\n(JSON)"]
    end
    
    subgraph "Step 2: Optional Combination"
        AlgoFile --> Combine["taccl combine"]
        Combine --> CombinedAlgo["Combined Algorithm\n(JSON)"]
    end
    
    subgraph "Step 3: Lowering to Execution Format"
        AlgoFile -- "Direct path" --> Ncclize["taccl ncclize"]
        CombinedAlgo -- "For combined algorithms" --> Ncclize
        Ncclize --> TACCL_EF["TACCL-EF\n(XML)"]
    end
    
    TACCL_EF --> MSCCL["MSCCL Runtime"]
    MSCCL --> Execution["Execution on Hardware"]
```

Sources: [README.md:29-78]()

### Basic AllGather Example

Here's a basic example demonstrating how to generate an AllGather algorithm for a DGX-2 system:

```bash
taccl solve DGX2 Allgather --topology-file taccl/examples/topo/topo-dgx2-1MB.json --sketch-file taccl/examples/sketch/sk1-dgx2-n2.json
```

This command generates an algorithm file (JSON) containing the data transfer steps for implementing an AllGather collective on a 2-node NVIDIA DGX-2 system using sketch-1 for 1MB data chunks.

Sources: [README.md:38-42](), [commands.sh:2-3]()

## DGX-2 Examples

NVIDIA DGX-2 is a common platform for AI training workloads. The following examples demonstrate how to generate collective communication algorithms optimized for this hardware.

### DGX-2 Hardware Characteristics

```mermaid
graph TD
    subgraph "DGX-2 Node"
        subgraph "GPU Cluster"
            GPU0["GPU 0"] --- GPU1["GPU 1"]
            GPU1 --- GPU2["GPU 2"]
            GPU2 --- GPU3["GPU 3"]
            GPU3 --- GPU4["GPU 4"]
            GPU4 --- GPU5["GPU 5"]
            GPU5 --- GPU6["GPU 6"]
            GPU6 --- GPU7["GPU 7"]
            GPU7 --- GPU0
            
            GPU0 --- GPU2
            GPU1 --- GPU3
            GPU2 --- GPU4
            GPU3 --- GPU5
            GPU4 --- GPU6
            GPU5 --- GPU7
            GPU6 --- GPU0
            GPU7 --- GPU1
        end
        
        NIC0["NIC 0"] --- NIC1["NIC 1"]
        NIC0 --- GPU0
        NIC0 --- GPU1
        NIC1 --- GPU2
        NIC1 --- GPU3
    end
```

Sources: [README.md:54-56]()

### DGX-2 AllGather Examples

The following examples demonstrate generating AllGather algorithms for DGX-2 systems with different data sizes:

| Example | Data Size | Sketch | Command |
|---------|-----------|--------|---------|
| dgx2-allgather-sk1-n2 | 1MB | sk1 | `taccl solve DGX2 Allgather --topology-file taccl/examples/topo/topo-dgx2-1MB.json --sketch-file taccl/examples/sketch/sk1-dgx2-n2.json` |
| dgx2-allgather-sk2-n2 | 1KB | sk2 | `taccl solve DGX2 Allgather --topology-file taccl/examples/topo/topo-dgx2-1KB.json --sketch-file taccl/examples/sketch/sk2-dgx2-n2.json` |

Sources: [commands.sh:2-6]()

### DGX-2 AlltoAll Examples

The following examples demonstrate generating AlltoAll algorithms for DGX-2 systems:

| Example | Data Size | Sketch | Command |
|---------|-----------|--------|---------|
| dgx2-alltoall-sk2-n2 | 1KB | sk2 | `taccl solve DGX2 Alltoall --topology-file taccl/examples/topo/topo-dgx2-1KB.json --sketch-file taccl/examples/sketch/sk2-dgx2-n2.json` |
| dgx2-alltoall-sk3-n2 | 1KB | sk3 | `taccl solve DGX2 Alltoall --topology-file taccl/examples/topo/topo-dgx2-1KB.json --sketch-file taccl/examples/sketch/sk3-dgx2-n2.json` |

Sources: [commands.sh:11-15]()

### DGX-2 AllReduce Examples

AllReduce is implemented as a composite collective derived from AllGather. The following examples demonstrate creating AllReduce algorithms from AllGather algorithms:

```bash
# First generate the AllGather algorithm
taccl solve DGX2 Allgather --topology-file taccl/examples/topo/topo-dgx2-1MB.json --sketch-file taccl/examples/sketch/sk1-dgx2-n2.json

# Then combine it to create an AllReduce algorithm
taccl combine DGX2 Allgather --topology-file taccl/examples/topo/topo-dgx2-1MB.json --sketch-file taccl/examples/sketch/sk1-dgx2-n2.json --ts <ts>
```

Note: The `<ts>` parameter is the timestamp used to save the send_dict of the AllGather algorithm and can be obtained from the suffix of the JSON algorithm file.

Sources: [README.md:44-49](), [commands.sh:23-27]()

## NDv2 Examples

Azure NDv2 is another platform commonly used for distributed training. The following examples demonstrate algorithm generation for this hardware.

### NDv2 Hardware Characteristics

```mermaid
graph TD
    subgraph "NDv2 Node"
        subgraph "GPU Cluster"
            GPU0["GPU 0"] --- GPU1["GPU 1"]
            GPU1 --- GPU2["GPU 2"]
            GPU2 --- GPU3["GPU 3"]
            GPU3 --- GPU0
        end
        
        NIC0["NIC 0"] --- GPU0
        NIC1["NIC 1"] --- GPU1
        NIC2["NIC 2"] --- GPU2
        NIC3["NIC 3"] --- GPU3
    end
```

Sources: [README.md:54-56]()

### NDv2 AllGather Examples

| Example | Data Size | Sketch | Node Count | Command |
|---------|-----------|--------|------------|---------|
| ndv2-allgather-sk1-n2 | 1MB | sk1 | 2 | `taccl solve NDv2 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n2.json` |
| ndv2-allgather-sk1-n4 | 1MB | sk1 | 4 | `taccl combine NDv2 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n4.json` |
| ndv2-allgather-sk1-n6 | 1MB | sk1 | 6 | `taccl solve DGX1 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n6.json` |
| ndv2-allgather-sk1-n8 | 1MB | sk1 | 8 | `taccl solve DGX1 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n8.json` |

Sources: [commands.sh:8-9](), [commands.sh:33-40]()

### NDv2 AlltoAll Examples

| Example | Data Size | Sketch | Command |
|---------|-----------|--------|---------|
| ndv2-alltoall-sk1-n2 | 1MB | sk1 | `taccl solve NDv2 Alltoall --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n2.json` |
| ndv2-alltoall-sk2-n2 | 1KB | sk2 | `taccl solve NDv2 Alltoall --topology-file taccl/examples/topo/topo-ndv2-1KB.json --sketch-file taccl/examples/sketch/sk2-ndv2-n2.json` |

Sources: [commands.sh:17-21]()

### NDv2 AllReduce Examples

Similar to DGX-2, AllReduce algorithms for NDv2 are derived from AllGather algorithms:

```bash
# First generate the AllGather algorithm
taccl solve NDv2 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n2.json

# Then combine it to create an AllReduce algorithm
taccl combine NDv2 Allgather --topology-file taccl/examples/topo/topo-ndv2-1MB.json --sketch-file taccl/examples/sketch/sk1-ndv2-n2.json --ts <ts>
```

Sources: [commands.sh:29-30]()

## Complete Workflow Example

This diagram shows the complete workflow from algorithm generation to execution on hardware:

```mermaid
sequenceDiagram
    participant User as "User"
    participant TACCL as "TACCL"
    participant MSCCL as "MSCCL Runtime"
    participant HW as "Hardware"
    
    User->>TACCL: taccl solve DGX2 Allgather --topology-file topo.json --sketch-file sketch.json
    TACCL-->>User: algorithm.json
    
    User->>TACCL: taccl ncclize algorithm.json --instances 1
    TACCL-->>User: sccl.xml (TACCL-EF format)
    
    User->>MSCCL: Run with MSCCL_XML_FILES=sccl.xml
    MSCCL->>HW: Execute on GPUs
    HW-->>MSCCL: Execution results
    MSCCL-->>User: Performance metrics
```

Sources: [README.md:68-78]()

## Running TACCL-Generated Algorithms

After generating a TACCL-EF file with the `ncclize` command, you can run it using the MSCCL runtime. Here's an example of how to run a TACCL-generated algorithm with NCCL tests:

```bash
mpirun -np <ngpus> -x LD_LIBRARY_PATH=msccl/build/lib/:$LD_LIBRARY_PATH \
  -x NCCL_DEBUG=INFO -x NCCL_DEBUG_SUBSYS=INIT,ENV \
  -x MSCCL_XML_FILES=<taccl-ef> -x NCCL_ALGO=MSCCL,RING,TREE \
  nccl-tests/build/<nccl-test-binary> -b 128 -e 32MB -f 2 -g 1 -c 1 -n 100 -w 100 -G 100 -z 0
```

Replace:
- `<ngpus>` with the number of GPUs
- `<taccl-ef>` with the path to your TACCL-EF file
- `<nccl-test-binary>` with the NCCL test binary (e.g., `all_reduce_perf` for AllReduce)

Sources: [README.md:74-78]()

## Mapping Examples to Algorithm Files

The relationship between example components and TACCL file structure is illustrated below:

```mermaid
classDiagram
    class UserInputs {
        Topology File
        Sketch File
        Collective Type
    }
    
    class TacclCommands {
        solve()
        combine()
        ncclize()
    }
    
    class OutputFiles {
        Algorithm JSON
        TACCL-EF (XML)
    }
    
    class Execution {
        MSCCL Runtime
        Performance Tests
    }
    
    UserInputs --> TacclCommands: inputs for
    TacclCommands --> OutputFiles: generates
    OutputFiles --> Execution: used by
```

Sources: [README.md:29-78]()

---

# Page: DGX-2 Examples

# DGX-2 Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands.sh](commands.sh)
- [taccl/examples/sketch/sk1-dgx2-n1.json](taccl/examples/sketch/sk1-dgx2-n1.json)
- [taccl/examples/sketch/sk1-dgx2-n2.json](taccl/examples/sketch/sk1-dgx2-n2.json)
- [taccl/examples/sketch/sk2-dgx2-n2.json](taccl/examples/sketch/sk2-dgx2-n2.json)

</details>



## Purpose and Scope

This page provides detailed examples of using TACCL with NVIDIA DGX-2 hardware. It covers available topology configurations, communication sketches specific to DGX-2, and example commands for implementing various collective operations on this platform. For examples related to other platforms like Azure NDv2, see [NDv2 Examples](#6.2).

## DGX-2 Architecture Overview

The NVIDIA DGX-2 is a high-performance computing system featuring 16 NVIDIA V100 GPUs in a single node. Each DGX-2 server has the following key characteristics that are relevant for TACCL implementations:

- 16 NVIDIA Tesla V100 GPUs (32GB memory each)
- NVSwitch fabric connecting all GPUs within a node
- InfiniBand connections for inter-node communication

```mermaid
graph TD
    subgraph "DGX-2 Architecture"
        subgraph "Node 0"
            NVS0["NVSwitch"]
            G0_0["GPU 0"] --- NVS0
            G0_1["GPU 1"] --- NVS0
            G0_2["GPU 2"] --- NVS0
            G0_3["GPU 3"] --- NVS0
            G0_4["GPU 4"] --- NVS0
            G0_5["GPU 5"] --- NVS0
            G0_6["GPU 6"] --- NVS0
            G0_7["GPU 7"] --- NVS0
            G0_8["GPU 8"] --- NVS0
            G0_9["GPU 9"] --- NVS0
            G0_10["GPU 10"] --- NVS0
            G0_11["GPU 11"] --- NVS0
            G0_12["GPU 12"] --- NVS0
            G0_13["GPU 13"] --- NVS0
            G0_14["GPU 14"] --- NVS0
            G0_15["GPU 15"] --- NVS0
        end

        subgraph "Node 1"
            NVS1["NVSwitch"]
            G1_0["GPU 16"] --- NVS1
            G1_1["GPU 17"] --- NVS1
            G1_2["GPU 18"] --- NVS1
            G1_3["GPU 19"] --- NVS1
            G1_4["GPU 20"] --- NVS1
            G1_5["GPU 21"] --- NVS1
            G1_6["GPU 22"] --- NVS1
            G1_7["GPU 23"] --- NVS1
            G1_8["GPU 24"] --- NVS1
            G1_9["GPU 25"] --- NVS1
            G1_10["GPU 26"] --- NVS1
            G1_11["GPU 27"] --- NVS1
            G1_12["GPU 28"] --- NVS1
            G1_13["GPU 29"] --- NVS1
            G1_14["GPU 30"] --- NVS1
            G1_15["GPU 31"] --- NVS1
        end

        IB["InfiniBand Interconnect"]
        NVS0 --- IB
        NVS1 --- IB
    end
```

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json]()

## DGX-2 Communication Sketches

TACCL provides several predefined sketches for DGX-2 systems that encode efficient communication patterns. Each sketch is designed for specific scenarios and performance characteristics.

### Available DGX-2 Sketches

| Sketch ID | Nodes | Strategy | Description |
|-----------|-------|----------|-------------|
| sk1-dgx2-n1 | 1 | Switch with "uc-min" | Single-node operations using NVSwitch |
| sk1-dgx2-n2 | 2 | Switch + Relay with "uc-min" | Two-node operations using dedicated relay GPUs for inter-node communication |
| sk2-dgx2-n2 | 2 | Switch + Direct with "uc-max" | Two-node operations using direct GPU-to-GPU mapping |

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json](), [taccl/examples/sketch/sk1-dgx2-n2.json](), [taccl/examples/sketch/sk2-dgx2-n2.json]()

### Sketch 1 for Single-Node DGX-2

This sketch (sk1-dgx2-n1.json) defines a single-node communication pattern where all 16 GPUs are connected via the NVSwitch fabric. The "uc-min" strategy minimizes the number of GPUs involved in each communication step.

```json
{
    "nnodes": 1,
    "intranode_sketch": {
        "strategy": "switch",
        "switches": [[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]],
        "switch_hyperedge_strategy": ["uc-min"]
    },
    "symmetry_offsets": [[2, 16]],
    "hyperparameters": {
        "input_chunkup": 1
    }
}
```

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json]()

### Sketch 1 for Dual-Node DGX-2

This sketch (sk1-dgx2-n2.json) describes a two-node DGX-2 configuration using a relay strategy where specific GPUs in each node are designated for inter-node communication.

```mermaid
graph TD
    subgraph "Sketch 1 for Dual-Node DGX-2"
        subgraph "Node 0"
            NVS0["NVSwitch"]
            G0["GPU 0"] --- NVS0
            G1["GPU 1"] --- NVS0
            G2["GPU 2"] --- NVS0
            G3["GPU 3"] --- NVS0
            G14["GPU 14"] --- NVS0
            G15["GPU 15"] --- NVS0
            %% Other GPUs omitted for clarity
        end

        subgraph "Node 1"
            NVS1["NVSwitch"]
            G16["GPU 16"] --- NVS1
            G17["GPU 17"] --- NVS1
            G18["GPU 18"] --- NVS1
            G19["GPU 19"] --- NVS1
            G30["GPU 30"] --- NVS1
            G31["GPU 31"] --- NVS1
            %% Other GPUs omitted for clarity
        end

        %% Relay connections
        G1 -- "Relay" --- G16
        G3 -- "Relay" --- G18
        G5 -- "Relay" --- G20
        G7 -- "Relay" --- G22
        G9 -- "Relay" --- G24
        G11 -- "Relay" --- G26
        G13 -- "Relay" --- G28
        G15 -- "Relay" --- G30
    end
```

Key characteristics:
- Uses even-numbered GPUs (1, 3, 5, etc.) as relay points for inter-node communication
- Within each node, uses the "switch" strategy with "uc-min" to minimize communication steps
- Defines mapped pairs for sender-receiver relationships across nodes
- Uses `input_chunkup: 2` to divide input data into two chunks for optimization

Sources: [taccl/examples/sketch/sk1-dgx2-n2.json]()

### Sketch 2 for Dual-Node DGX-2

This sketch (sk2-dgx2-n2.json) employs a direct-map strategy where each GPU communicates directly with its counterpart in the other node.

```mermaid
graph TD
    subgraph "Sketch 2 for Dual-Node DGX-2"
        subgraph "Node 0"
            NVS0["NVSwitch"]
            G0["GPU 0"] --- NVS0
            G1["GPU 1"] --- NVS0
            G2["GPU 2"] --- NVS0
            G3["GPU 3"] --- NVS0
            %% Other GPUs omitted for clarity
        end

        subgraph "Node 1"
            NVS1["NVSwitch"]
            G16["GPU 16"] --- NVS1
            G17["GPU 17"] --- NVS1
            G18["GPU 18"] --- NVS1
            G19["GPU 19"] --- NVS1
            %% Other GPUs omitted for clarity
        end

        %% Direct mapping connections
        G0 -- "Direct" --- G16
        G1 -- "Direct" --- G17
        G2 -- "Direct" --- G18
        G3 -- "Direct" --- G19
        %% Other connections omitted for clarity
    end
```

Key characteristics:
- Uses "direct-map" for inter-node connections where each GPU has a one-to-one mapping
- Within each node, uses the "switch" strategy with "uc-max" to maximize parallelism
- Sets `input_chunkup: 1` (no chunking of input data)

Sources: [taccl/examples/sketch/sk2-dgx2-n2.json]()

## DGX-2 Example Commands

TACCL provides several example commands for implementing collective operations on DGX-2 hardware. These examples demonstrate how to use different sketches and topologies to optimize communication patterns.

### AllGather Examples

#### Two-Node AllGather with 1MB Chunks (Sketch 1)

```bash
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json
```

This command generates an optimized AllGather algorithm for a two-node DGX-2 system with 1MB data chunks using relay-based communication (sketch 1).

#### Two-Node AllGather with 1KB Chunks (Sketch 2)

```bash
taccl solve DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1KB.json --sketch-file ../taccl/examples/sketch/sk2-dgx2-n2.json
```

This command creates an AllGather algorithm optimized for smaller 1KB data chunks using direct-mapped communication between nodes (sketch 2).

Sources: [commands.sh:2-6]()

### AlltoAll Examples

#### Two-Node AlltoAll with 1KB Chunks (Sketch 2)

```bash
taccl solve DGX2 Alltoall --topology-file ../taccl/examples/topo/topo-dgx2-1KB.json --sketch-file ../taccl/examples/sketch/sk2-dgx2-n2.json
```

This command generates an AlltoAll algorithm for 1KB data chunks using the direct-mapped sketch 2.

#### Two-Node AlltoAll with 1KB Chunks (Sketch 3)

```bash
taccl solve DGX2 Alltoall --topology-file ../taccl/examples/topo/topo-dgx2-1KB.json --sketch-file ../taccl/examples/sketch/sk3-dgx2-n2.json
```

This command creates an AlltoAll algorithm using sketch 3 (though the sketch file itself wasn't provided in the repo files).

Sources: [commands.sh:11-15]()

### AllReduce Examples

AllReduce algorithms in TACCL are created by combining AllGather algorithms with additional computation steps.

#### Two-Node AllReduce with 1MB Chunks (Sketch 1)

```bash
taccl combine DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-dgx2-n2.json --ts <ts>
```

#### Two-Node AllReduce with 1KB Chunks (Sketch 2)

```bash
taccl combine DGX2 Allgather --topology-file ../taccl/examples/topo/topo-dgx2-1KB.json --sketch-file ../taccl/examples/sketch/sk2-dgx2-n2.json --ts <ts>
```

The `--ts` parameter specifies the timestep parameter used for combining the algorithms.

Sources: [commands.sh:23-27]()

## TACCL Workflow for DGX-2 Examples

```mermaid
flowchart LR
    subgraph "Input"
        Topo["DGX-2 Topology File<br>(topo-dgx2-1MB.json)"]
        Sketch["DGX-2 Sketch File<br>(sk1-dgx2-n2.json)"]
    end
    
    subgraph "Processing"
        Solve["taccl solve"]
        Combine["taccl combine"]
        Ncclize["taccl ncclize"]
    end
    
    subgraph "Output"
        Algo["Algorithm JSON"]
        TACCL_EF["TACCL-EF File"]
    end
    
    Topo --> Solve
    Sketch --> Solve
    Solve --> Algo
    Algo --> Combine
    Algo --> Ncclize
    Combine --> Algo
    Ncclize --> TACCL_EF
```

Sources: [commands.sh]()

## Performance Considerations

When working with DGX-2 examples in TACCL, consider the following performance factors:

1. **Data size impact**: The examples include configurations for both 1MB and 1KB data chunks, which have different optimal communication patterns:
   - Larger chunks (1MB): Generally benefit from sketch 1's relay strategy to reduce the number of cross-node transfers
   - Smaller chunks (1KB): May perform better with sketch 2's direct mapping to maximize parallelism

2. **NVSwitch impact**: The internal NVSwitch fabric in DGX-2 enables high-bandwidth, all-to-all communication within a node. This is leveraged in both sketches with different strategies:
   - `uc-min`: Minimizes the number of communications at potential cost of latency
   - `uc-max`: Maximizes parallelism at potential cost of bandwidth congestion

3. **Chunking strategy**: The `input_chunkup` parameter in the sketch files determines how data is divided for processing:
   - Sketch 1 for dual-node uses `input_chunkup: 2` to optimize larger transfers
   - Sketch 2 uses `input_chunkup: 1` (no chunking) for direct mapping

For production deployments, it's recommended to benchmark the different sketches and potentially create custom sketches tailored to specific workloads.

Sources: [taccl/examples/sketch/sk1-dgx2-n1.json](), [taccl/examples/sketch/sk1-dgx2-n2.json](), [taccl/examples/sketch/sk2-dgx2-n2.json]()

---

# Page: NDv2 Examples

# NDv2 Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands.sh](commands.sh)
- [taccl/examples/sketch/sk1-ndv2-n1.json](taccl/examples/sketch/sk1-ndv2-n1.json)
- [taccl/examples/sketch/sk1-ndv2-n2.json](taccl/examples/sketch/sk1-ndv2-n2.json)
- [taccl/examples/sketch/sk1-ndv2-n4.json](taccl/examples/sketch/sk1-ndv2-n4.json)
- [taccl/examples/sketch/sk2-ndv2-n2.json](taccl/examples/sketch/sk2-ndv2-n2.json)
- [taccl/examples/sketch/sk2-ndv2-n4.json](taccl/examples/sketch/sk2-ndv2-n4.json)

</details>



## Purpose and Scope

This document provides detailed examples and usage patterns for running TACCL on Azure NDv2 (ND v2-series) virtual machines. NDv2 VMs are designed for AI and deep learning workloads, featuring NVIDIA Tesla V100 GPUs with high-speed interconnects. The examples demonstrate how to optimize collective communications for this specific hardware topology.

For general information about collective communications, see [Collective Communications](#3.1). For details on how to define topologies, see [Topologies](#3.2).

## NDv2 Architecture Overview

The Azure NDv2 VM series features 8 NVIDIA Tesla V100 GPUs per node with NVLink connections between GPUs and InfiniBand for inter-node communication. This architecture creates a hierarchical topology that TACCL can optimize for.

```mermaid
graph TB
    subgraph "NDv2 Node 0"
        direction TB
        subgraph "NVLink Interconnect"
            GPU0["GPU 0"] --- GPU1["GPU 1"]
            GPU0 --- GPU2["GPU 2"]
            GPU0 --- GPU3["GPU 3"]
            GPU1 --- GPU2
            GPU1 --- GPU3
            GPU2 --- GPU3
            GPU4["GPU 4"] --- GPU5["GPU 5"]
            GPU4 --- GPU6["GPU 6"]
            GPU4 --- GPU7["GPU 7"]
            GPU5 --- GPU6
            GPU5 --- GPU7
            GPU6 --- GPU7
            GPU0 --- GPU4
            GPU1 --- GPU5
            GPU2 --- GPU6
            GPU3 --- GPU7
        end
        NIC0["InfiniBand NIC"]
    end
    
    subgraph "NDv2 Node 1"
        direction TB
        subgraph "NVLink Interconnect 2"
            GPU8["GPU 8"] --- GPU9["GPU 9"]
            GPU8 --- GPU10["GPU 10"]
            GPU8 --- GPU11["GPU 11"]
            GPU9 --- GPU10
            GPU9 --- GPU11
            GPU10 --- GPU11
            GPU12["GPU 12"] --- GPU13["GPU 13"]
            GPU12 --- GPU14["GPU 14"]
            GPU12 --- GPU15["GPU 15"]
            GPU13 --- GPU14
            GPU13 --- GPU15
            GPU14 --- GPU15
            GPU8 --- GPU12
            GPU9 --- GPU13
            GPU10 --- GPU14
            GPU11 --- GPU15
        end
        NIC1["InfiniBand NIC"]
    end
    
    NIC0 <--> NIC1
```

Sources: [taccl/examples/sketch/sk1-ndv2-n2.json]()

## Available NDv2 Sketches

TACCL includes multiple sketches for NDv2 with different node counts and connectivity patterns:

| Sketch File | Nodes | Internode Strategy | Internode Connectivity | Use Case |
|-------------|-------|-------------------|------------------------|----------|
| sk1-ndv2-n1.json | 1 | none | N/A | Single-node operations |
| sk1-ndv2-n2.json | 2 | relay | Specific connection (0→1) | 2-node with minimal connections |
| sk2-ndv2-n2.json | 2 | relay | Fully-connected | 2-node with full connectivity |
| sk1-ndv2-n4.json | 4 | relay | Specific connection | 4-node with minimal connections |
| sk2-ndv2-n4.json | 4 | relay | Fully-connected | 4-node with full connectivity |

All sketches use symmetry offsets based on 8 GPUs per node (e.g., `[8,16]` for 2 nodes, `[8,32]` for 4 nodes).

Sources: 
- [taccl/examples/sketch/sk1-ndv2-n1.json]()
- [taccl/examples/sketch/sk1-ndv2-n2.json]()
- [taccl/examples/sketch/sk2-ndv2-n2.json]()
- [taccl/examples/sketch/sk1-ndv2-n4.json]()
- [taccl/examples/sketch/sk2-ndv2-n4.json]()

## Sketch Structure Comparison

The NDv2 sketches differ in their internode communication patterns:

```mermaid
graph TB
    subgraph "Sketch 1 (sk1-ndv2-n2.json)"
        direction LR
        n0["Node 0"] --> n1["Node 1"]
    end
    
    subgraph "Sketch 2 (sk2-ndv2-n2.json)"
        direction LR
        n2["Node 0"] <--> n3["Node 1"]
    end
```

Sketch 1 uses a directed connection from node 0 to node 1, while Sketch 2 uses fully-connected bidirectional connections between all nodes. This affects the communication pattern and potential performance characteristics.

Sources:
- [taccl/examples/sketch/sk1-ndv2-n2.json]()
- [taccl/examples/sketch/sk2-ndv2-n2.json]()

## NDv2 Example Commands

TACCL supports various collective operations on NDv2. Here are key examples:

### AllGather Examples

For 2 nodes with 1MB data chunks using sketch-1:

```
taccl solve NDv2 Allgather --topology-file ../taccl/examples/topo/topo-ndv2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-ndv2-n2.json
```

For 4 nodes with 1MB data chunks:

```
taccl combine NDv2 Allgather --topology-file ../taccl/examples/topo/topo-ndv2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-ndv2-n4.json
```

### AlltoAll Examples

For 2 nodes with 1MB data chunks using sketch-1:

```
taccl solve NDv2 Alltoall --topology-file ../taccl/examples/topo/topo-ndv2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-ndv2-n2.json
```

For 2 nodes with 1KB data chunks using sketch-2:

```
taccl solve NDv2 Alltoall --topology-file ../taccl/examples/topo/topo-ndv2-1KB.json --sketch-file ../taccl/examples/sketch/sk2-ndv2-n2.json
```

### AllReduce Examples

For 2 nodes with 1MB data chunks using sketch-1:

```
taccl combine NDv2 Allgather --topology-file ../taccl/examples/topo/topo-ndv2-1MB.json --sketch-file ../taccl/examples/sketch/sk1-ndv2-n2.json --ts <ts>
```

Sources: [commands.sh:8-40]()

## NDv2 Workflow Pattern

The following diagram illustrates the typical workflow for using TACCL with NDv2:

```mermaid
flowchart LR
    subgraph "Input"
        topo["NDv2 Topology File
        (topo-ndv2-1MB.json)"]
        sketch["NDv2 Sketch File
        (skX-ndv2-nY.json)"]
    end
    
    subgraph "Processing"
        solve["taccl solve NDv2 Collective"]
        combine["taccl combine NDv2 Allgather"]
    end
    
    subgraph "Output"
        algo["Algorithm JSON"]
        ncclize["taccl ncclize"]
        ef["TACCL-EF XML"]
    end
    
    topo --> solve
    sketch --> solve
    solve --> algo
    
    topo --> combine
    sketch --> combine
    combine --> algo
    
    algo --> ncclize
    ncclize --> ef
```

Sources: [commands.sh:8-40]()

## Symmetry Offsets in NDv2 Sketches

The NDv2 sketches use symmetry offsets to define how ranks are mapped across nodes. For example:

```mermaid
graph LR
    subgraph "2-Node NDv2 with [8,16] Symmetry Offset"
        subgraph "Node 0"
            R0["Rank 0"] --- R1["Rank 1"] --- R2["Rank 2"] --- R3["Rank 3"]
            R4["Rank 4"] --- R5["Rank 5"] --- R6["Rank 6"] --- R7["Rank 7"]
            R0 --- R4
            R1 --- R5
            R2 --- R6
            R3 --- R7
        end
        
        subgraph "Node 1"
            R8["Rank 8"] --- R9["Rank 9"] --- R10["Rank 10"] --- R11["Rank 11"]
            R12["Rank 12"] --- R13["Rank 13"] --- R14["Rank 14"] --- R15["Rank 15"]
            R8 --- R12
            R9 --- R13
            R10 --- R14
            R11 --- R15
        end
    end
```

The symmetry offset `[8,16]` indicates:
- Each node has 8 GPUs
- The total number of GPUs is 16 (for 2 nodes)
- Ranks on subsequent nodes start at 8, 16, etc.

Sources:
- [taccl/examples/sketch/sk1-ndv2-n2.json]()
- [taccl/examples/sketch/sk1-ndv2-n4.json]()

## Choosing the Right Sketch for NDv2

When working with NDv2 systems, consider the following when selecting a sketch:

1. **Node Count**: Use the appropriate sketch file matching your node count (n1, n2, n4)
2. **Connectivity Pattern**:
   - Sketch 1 (sk1): Uses specific connections, potentially more efficient for linear communications
   - Sketch 2 (sk2): Uses fully-connected topology, potentially better for all-to-all patterns
3. **Data Size**: Use the appropriate topology file (1MB vs 1KB) based on your data size

The sketch choice affects how TACCL routes data between GPUs and nodes, which can significantly impact performance based on the collective operation being performed.

Sources:
- [taccl/examples/sketch/sk1-ndv2-n2.json]()
- [taccl/examples/sketch/sk2-ndv2-n2.json]()
- [commands.sh:8-40]()

## NDv2 Collective Operation Implementation

This diagram shows how collective operations are implemented on NDv2 using different sketches:

```mermaid
flowchart TB
    subgraph "NDv2 Collectives"
        subgraph "AllGather"
            AG_SK1["Sketch 1
            (Relay with specific connections)"]
            AG_SK2["Sketch 2
            (Relay with fully-connected)"]
        end
        
        subgraph "AlltoAll"
            ATA_SK1["Sketch 1
            (Relay with specific connections)"]
            ATA_SK2["Sketch 2
            (Relay with fully-connected)"]
        end
        
        subgraph "AllReduce"
            AR["Combined from AllGather
            using taccl combine"]
        end
    end
    
    AG_SK1 --> AR
    AG_SK2 --> AR
```

Sources: [commands.sh:8-40]()

By selecting the appropriate NDv2 sketch and topology files, you can generate optimized algorithms for different collective operations tailored specifically to the NDv2 architecture.

---

# Page: Algorithm Implementation

# Algorithm Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taccl/algorithm.py](taccl/algorithm.py)
- [taccl/cli/common.py](taccl/cli/common.py)

</details>



## Purpose and Scope

This document provides a technical overview of how communication algorithms are represented, validated, and processed within the TACCL system. It focuses on the core algorithm implementation details, including the data structures, validation mechanisms, and execution model. For information about algorithm generation using the solve command, see [solve Command](#4.1). For details about converting algorithms to execution format, see [ncclize Command](#4.3).

## Core Algorithm Components

The TACCL algorithm implementation centers around two key classes: `Step` and `Algorithm`. These classes provide the foundation for representing collective communication algorithms in a format that can be optimized, validated, and eventually converted to hardware-specific execution code.

```mermaid
classDiagram
    class Step {
        +rounds: int
        +sends: list
    }
    
    class Algorithm {
        +name: str
        +topology: Topology
        +collective: Collective
        +instance: Instance
        +steps: list[Step]
        +input_map: dict
        +output_map: dict
        +cont: bool
        +make_implementation()
        +check_implements()
        +ranks()
        +num_steps()
        +extra_rounds()
        +is_pipelined()
    }
    
    Algorithm "1" *-- "many" Step : contains
```

Sources: [taccl/algorithm.py:4-22]()

### Step Class

The `Step` class is a simple dataclass that represents a single step in a communication algorithm. Each step contains:

- `rounds`: The number of rounds needed to complete the step
- `sends`: A list of send operations to be performed in this step

The `sends` list contains tuples that describe each communication operation, with varying formats depending on the context:
- 3-tuple format: `(address, source, destination)`
- 5-tuple format: `(address, source, destination, _, _)`
- 6-tuple format: `(address, source, destination, _, _, _)`

Sources: [taccl/algorithm.py:7-10]()

### Algorithm Class

The `Algorithm` class is the central component that represents a complete communication algorithm. It contains:

- `name`: A unique identifier for the algorithm
- `topology`: Reference to the network topology
- `collective`: The collective operation this algorithm implements
- `instance`: Configuration parameters for the algorithm
- `steps`: A list of `Step` objects that make up the algorithm
- `input_map`: Maps ranks to their input addresses
- `output_map`: Maps ranks to their output addresses
- `cont`: Flag indicating if the algorithm uses a continuous scheduler

Sources: [taccl/algorithm.py:12-22]()

## Algorithm Creation Process

### The make_implementation Method

The `make_implementation` class method is the primary factory method for creating `Algorithm` instances. This method:

1. Determines input and output addresses for each rank based on the collective's preconditions and postconditions
2. Creates a name for the algorithm based on the collective, topology, and instance parameters
3. Constructs the algorithm object and validates it
4. Checks that the algorithm respects the constraints on extra rounds

```mermaid
flowchart TD
    subgraph "make_implementation Method"
        A["Input: collective, topology, instance, steps"] --> B["Identify input/output addresses\nbased on pre/post conditions"]
        B --> C["Generate algorithm name\nbased on components"]
        C --> D["Create Algorithm instance"]
        D --> E["Validate algorithm using\ncheck_implements()"]
        E --> F["Check extra rounds\nconstraints"]
        F --> G["Return validated Algorithm"]
    end
```

Sources: [taccl/algorithm.py:29-58]()

### Input and Output Mapping

The algorithm identifies which ranks need which data chunks through the input and output mappings:

- `input_map`: A dictionary mapping ranks to sets of input addresses. An address is considered an input for a rank if any of its chunks appear in the collective's precondition for that rank.
- `output_map`: A dictionary mapping ranks to sets of output addresses. An address is considered an output for a rank if any of its chunks appear in the collective's postcondition for that rank.

Sources: [taccl/algorithm.py:31-47]()

## Algorithm Validation

### Correctness Checking

The `check_implements` method verifies that an algorithm correctly implements a collective operation. This validation follows these steps:

1. Verify that the topology and collective have the same number of nodes
2. Initialize a state array based on the collective's preconditions
3. Simulate the execution of each step in the algorithm, updating the state
4. Verify that the final state satisfies the collective's postconditions

This simulation ensures that every rank receives all the chunks required by the collective's postcondition by the end of the algorithm.

```mermaid
flowchart TD
    A["check_implements() starts with\ncollective as input"] --> B["Check topology and collective\nhave same number of nodes"]
    B --> C["Initialize state from\ncollective's preconditions"]
    C --> D["For each step in algorithm"]
    D --> E["Update state based on step's sends"]
    E --> F{"All steps\nprocessed?"}
    F -->|"No"| D
    F -->|"Yes"| G["Verify postconditions are met\nfor all ranks and chunks"]
    G --> H{"All postconditions\nsatisfied?"}
    H -->|"Yes"| I["Return success"]
    H -->|"No"| J["Raise RuntimeError"]
```

Sources: [taccl/algorithm.py:75-111]()

### Bandwidth Constraint Checking

TACCL enforces bandwidth constraints to ensure algorithms don't exceed the available bandwidth of the hardware topology. Two methods handle this verification:

- `_check_bandwidth_constraints`: Used for discrete algorithms, ensuring that total bandwidth utilization in each step doesn't exceed limits
- `_check_real_bandwidth_constraints`: Used for continuous algorithms, checking time-based constraints

The system tracks link utilization for each step and verifies that it doesn't exceed the bandwidth limits specified by the topology.

Sources: [taccl/algorithm.py:129-155]()

## Execution Model

### Communication Pattern Representation

TACCL algorithms represent communication patterns through a sequence of steps, where each step consists of multiple send operations. The execution model has these key components:

1. **Steps**: Each algorithm is composed of sequential steps
2. **Rounds**: Each step can require multiple rounds to complete
3. **Sends**: Each step contains multiple send operations that can execute in parallel

This model allows TACCL to represent both bandwidth-optimal and latency-optimal algorithms by adjusting the number of steps and rounds.

```mermaid
flowchart TD
    subgraph "TACCL Algorithm Execution Model"
        A["Algorithm"] --> B["Step 1"]
        A --> C["Step 2"]
        A --> D["..."]
        A --> E["Step N"]
        
        B --> B1["rounds: int"]
        B --> B2["send(addr1, src1, dst1)"]
        B --> B3["send(addr2, src2, dst2)"]
        B --> B4["..."]
        
        C --> C1["rounds: int"]
        C --> C2["send operations..."]
    end
```

Sources: [taccl/algorithm.py:7-10](), [taccl/algorithm.py:158-173]()

### Pipeline Support

TACCL algorithms can be pipelined, allowing different chunks to be processed in overlapping steps. The `is_pipelined` method checks if an algorithm uses pipelining based on the instance configuration. When pipelining is enabled, bandwidth constraint checking accounts for overlapping steps.

Sources: [taccl/algorithm.py:72-73](), [taccl/algorithm.py:136-139]()

## Integration with Other TACCL Components

### Relationship with Topologies and Collectives

The `Algorithm` class integrates with other core TACCL components:

- **Topology**: Provides the network structure, link capabilities, and bandwidth constraints
- **Collective**: Defines the communication operation (e.g., AllReduce, AllGather) through preconditions and postconditions
- **Instance**: Configures algorithm parameters such as steps, chunks, and pipelining options

```mermaid
classDiagram
    class Algorithm {
        +name: str
        +topology: Topology
        +collective: Collective
        +instance: Instance
        +steps: list[Step]
    }
    
    class Topology {
        +name: str
        +num_nodes(): int
        +bandwidth_constraints(): list
    }
    
    class Collective {
        +name: str
        +num_nodes: int
        +chunks(): list
        +ranks(): list
        +precondition(): bool
        +postcondition(): bool
    }
    
    class Instance {
        +steps: int
        +extra_rounds: int
        +chunks: int
        +pipeline: int
    }
    
    Algorithm "1" --> "1" Topology : uses
    Algorithm "1" --> "1" Collective : implements
    Algorithm "1" --> "1" Instance : configured by
```

Sources: [taccl/algorithm.py:12-22]()

### Algorithm Creation in the TACCL Workflow

The algorithm implementation fits into the broader TACCL workflow as follows:

1. User creates topology and sketch files
2. `taccl solve` command parses these files and builds topology and collective objects
3. Optimization components (routing, ordering, scheduling) generate an algorithm
4. The algorithm is validated using `check_implements`
5. The validated algorithm is serialized to JSON
6. Later, `taccl ncclize` converts the algorithm to TACCL-EF format for execution

```mermaid
sequenceDiagram
    participant User
    participant Solve as "solve command"
    participant Parser as "Input Parser"
    participant Optimizer as "Algorithm Optimizer"
    participant Algorithm as "Algorithm class"
    participant Serializer as "SCCLEncoder"
    
    User->>Solve: taccl solve --topology-file --sketch-file
    Solve->>Parser: parse_and_get_topo()
    Parser-->>Solve: topology, route_sketch
    Solve->>Optimizer: generate algorithm
    Optimizer->>Algorithm: make_implementation()
    Algorithm->>Algorithm: check_implements()
    Algorithm-->>Optimizer: validated algorithm
    Optimizer-->>Solve: algorithm
    Solve->>Serializer: encode(algorithm)
    Serializer-->>Solve: JSON serialized algorithm
    Solve-->>User: algorithm.json
```

Sources: [taccl/cli/common.py:227-364](), [taccl/algorithm.py:29-58]()

## String Representation

For debugging and display purposes, the `Algorithm` class provides a string representation that shows each step and its send operations. This representation is used when printing algorithms to the console.

Example format:
```
(step 1) chunk1:0→1, chunk2:1→0
(step 2, rounds=2) chunk1:1→2, chunk2:0→2
```

For steps with multiple rounds, the representation includes the round count.

Sources: [taccl/algorithm.py:158-173]()

## Serialization and Deserialization

TACCL algorithms can be serialized to JSON files and later deserialized. This allows algorithms to be saved, shared, and loaded for further processing or execution. The serialization process is handled by the `SCCLEncoder` class, which converts algorithm objects to JSON and back.

The serialized representation preserves all essential algorithm properties, including steps, rounds, and send operations. Files produced during serialization typically use the `.sccl.json` extension.

Sources: [taccl/cli/common.py:87-92](), [taccl/cli/common.py:126-131]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [taccl/cli/common.py](taccl/cli/common.py)

</details>



This page documents the common utility functions used throughout the TACCL codebase. These utilities provide reusable functionality for handling file I/O, command-line arguments, topology processing, and matrix manipulations that support TACCL's core operations.

For information about how these utilities are used in specific CLI commands, see [Command-Line Interface](#4).

## Utility Categories

The common utilities in TACCL can be categorized into several functional groups:

```mermaid
graph TD
    U["Common Utilities"]
    NH["Name Handling"]
    FD["File and Directory Operations"]
    CLA["Command-line Argument Handling"]
    VP["Value Parsing"]
    MM["Matrix Manipulation"]
    TP["Topology Processing"]
    
    U --> NH
    U --> FD
    U --> CLA
    U --> VP
    U --> MM
    U --> TP
    
    NH --> LN["_legalize_sccl_name()"]
    NH --> NSO["name_sccl_object()"]
    
    FD --> VOD["_validate_output_directory()"]
    FD --> HWTD["_handle_write_to_directory()"]
    
    CLA --> AOF["add_output_file()"]
    CLA --> AOA["add_output_algorithm()"]
    CLA --> AOT["add_output_topology()"]
    CLA --> AOSO["add_output_sccl_objects()"]
    CLA --> AIA["add_input_algorithm()"]
    CLA --> AI["add_instance()"]
    CLA --> MCC["make_cmd_category()"]
    
    VP --> PF["parse_fraction()"]
    
    MM --> MLM["_multiply_link_matrix()"]
    MM --> DBAA["_div_beta_add_alpha()"]
    MM --> FL["_filter_links()"]
    MM --> FI["_filter_invbws()"]
    
    TP --> PAGT["parse_and_get_topo()"]
```

Sources: [taccl/cli/common.py:1-364]()

## Name Handling Utilities

These utilities manage the naming conventions used for TACCL serialized objects.

### _legalize_sccl_name()

Transforms a name into a valid format for SCCL object filenames by replacing problematic characters:
- Replaces parentheses with periods
- Removes equals signs
- Replaces commas with periods

Sources: [taccl/cli/common.py:15-20]()

### name_sccl_object()

Generates a standardized filename for an SCCL object based on its name and an optional file ending.

Sources: [taccl/cli/common.py:22-23]()

## File and Directory Utilities

These utilities handle file system operations for TACCL outputs.

### _validate_output_directory()

Checks if a specified directory exists and is actually a directory. If the validation fails, it exits with an error message.

Sources: [taccl/cli/common.py:25-31]()

### _handle_write_to_directory()

Writes content to a file in a specified directory with the following features:
- Checks if the output file already exists
- Supports force overwriting with a flag
- Handles error conditions (e.g., output path is a directory)
- Provides user feedback about write operations

Sources: [taccl/cli/common.py:33-47]()

## Command-line Argument Handling Utilities

These utilities provide standardized argument parsing for TACCL's CLI commands.

```mermaid
graph TD
    PARSER["ArgumentParser"]
    
    PARSER --> AOF["add_output_file()"]
    PARSER --> AIA["add_input_algorithm()"]
    PARSER --> AI["add_instance()"]
    
    AOF --> |"Returns"| VAL_FUNC["validate_args Function"]
    AOF --> |"Returns"| HANDLE_FUNC["handle Function"]
    
    AIA --> |"Returns"| READ_FUNC["read_algorithm Function"]
    
    AI --> |"Returns"| INST_FUNC["handle_instance Function"]
    
    ARGS["Parsed Arguments"] --> VAL_FUNC
    ARGS --> READ_FUNC
    ARGS --> INST_FUNC
    ARGS --> HANDLE_FUNC
    
    ALG["Algorithm Result"] --> HANDLE_FUNC
    
    READ_FUNC --> |"Returns"| INPUT_ALG["Input Algorithm"]
    INST_FUNC --> |"Returns"| INSTANCE["Configuration Instance"]
    
    HANDLE_FUNC --> |"Writes"| OUTPUT["Output File"]
```

Sources: [taccl/cli/common.py:49-192]()

The following table summarizes the command-line argument utilities:

| Utility Function | Purpose | Returns |
|------------------|---------|---------|
| `add_output_file()` | Adds arguments for specifying output files or directories | `(validate_args, handle)` functions |
| `add_output_algorithm()` | Extends file output for algorithm objects | `(validate_args, handle)` functions |
| `add_output_topology()` | Extends file output for topology objects | `(validate_args, handle)` functions |
| `add_output_sccl_objects()` | Adds arguments for directory output of multiple objects | `(validate_args, handle)` functions |
| `add_input_algorithm()` | Adds arguments for specifying input algorithm files | Read function |
| `add_instance()` | Adds arguments for execution instance parameters | Instance creation function |
| `make_cmd_category()` | Creates a category of subcommands | Command handler function |

Sources: [taccl/cli/common.py:49-192]()

### add_instance()

This particularly important utility adds standardized command-line arguments for configuring execution instances:
- `--steps`: Number of execution steps
- `--rounds`: Total number of rounds (must be ≥ steps)
- `--chunks`: Number of data chunks
- `--pipeline`: Pipeline depth (optional)
- `--extra-memory`: Additional memory buffers (optional)
- `--allow-exchange`: Flag to allow data exchange operations

Sources: [taccl/cli/common.py:135-162]()

## Value Parsing Utilities

### parse_fraction()

Parses a string that represents either an integer or a fraction (in the format "numerator/denominator") into a numeric value:
- Returns an integer if the input can be parsed as one
- Returns a `Fraction` object if the input is in fraction format

Sources: [taccl/cli/common.py:164-173]()

## Matrix Manipulation Utilities

These utilities handle matrix operations needed for topology processing.

```mermaid
graph TD
    LINKS["Link Matrix"]
    FACTOR["Factor Matrix"]
    ALPHA["Alpha Value"]
    BETAS["Beta Matrix"]
    CONN["Connection Map"]
    INVBWS["Inverse Bandwidth Matrix"]
    
    LINKS --> MLM["_multiply_link_matrix()"]
    FACTOR --> MLM
    MLM --> NEW_LINKS["New Link Matrix"]
    
    ALPHA --> DBAA["_div_beta_add_alpha()"]
    BETAS --> DBAA
    FACTOR --> DBAA
    DBAA --> NEW_BETAS["New Beta Matrix"]
    DBAA --> NEW_INVBWS["New Inverse BW Matrix"]
    
    LINKS --> FL["_filter_links()"]
    CONN --> FL
    FL --> FILTERED_LINKS["Filtered Link Matrix"]
    
    INVBWS --> FI["_filter_invbws()"]
    CONN --> FI
    FI --> SCALED_INVBWS["Scaled Inverse BW Matrix"]
```

Sources: [taccl/cli/common.py:194-223]()

The following table summarizes these utilities:

| Utility Function | Purpose | Input | Output |
|------------------|---------|-------|--------|
| `_multiply_link_matrix()` | Element-wise multiplication of matrices | `links`, `factor_matrix` | New link matrix |
| `_div_beta_add_alpha()` | Divide beta values and add alpha | `alpha`, `betas`, `factor_matrix` | `(new_betas, new_invbws)` |
| `_filter_links()` | Filter links based on connection map | `links`, `conn` | Filtered link matrix |
| `_filter_invbws()` | Filter and scale inverse bandwidths | `invbws`, `conn` | Scaled invbw matrix |

Sources: [taccl/cli/common.py:194-223]()

## Topology Processing Utilities

### parse_and_get_topo()

This is one of the most complex and important utility functions in TACCL. It parses a communication sketch file and combines it with a node topology to produce a complete TACCL topology and route sketch.

```mermaid
graph TD
    NT["NodeTopology Input"]
    CSF["Communication Sketch File Input"]
    
    NT --> PAGT["parse_and_get_topo()"]
    CSF --> PAGT
    
    PAGT --> PARSE["Parse Sketch JSON"]
    PARSE --> |"Extract"| COPIES["Number of Nodes"]
    PARSE --> |"Extract"| NGPUS["GPUs per Node"]
    
    PARSE --> STRAT["Determine Intranode Strategy"]
    
    STRAT --> |"switch"| SWITCH["Process Switch Strategy"]
    STRAT --> |"maxmin/minmax"| MAXMIN["Process MaxMin Strategy"]
    STRAT --> |"none"| NONE["No Intranode Strategy"]
    
    SWITCH --> |"Update"| LINKS["Link Matrix"]
    SWITCH --> |"Update"| BW["Bandwidth Values"]
    
    COPIES --> |"multi-node"| INTER["Setup Internode Communication"]
    INTER --> |"Update"| REMOTE["Remote Communication Parameters"]
    
    REMOTE --> RS["Create RouteSketch"]
    LINKS --> TT["Create TACCLTopology"]
    BW --> TT
    
    RS --> RETURN["Return Topology, RouteSketch"]
    TT --> RETURN
```

The function performs the following key operations:
1. Loads and processes the communication sketch JSON
2. Handles different intranode communication strategies:
   - `switch`: Processes switch-based communication with bandwidth splitting
   - `maxmin`/`minmax`: Uses min/max-based strategies
   - `none`: No specific intranode strategy
3. Configures internode communication for multi-node setups
4. Adjusts bandwidth parameters based on connection patterns
5. Creates appropriate `TACCLTopology` and `RouteSketch` objects

Sources: [taccl/cli/common.py:227-364]()

## Integration with TACCL Commands

The common utilities are integrated into the TACCL CLI commands as shown below:

```mermaid
graph TD
    TM["TACCL Main __main__.py"]
    TS["taccl solve cli/solve.py"]
    TN["taccl ncclize cli/ncclize.py"]
    TC["taccl combine cli/combine.py"]
    
    CU["Common Utilities cli/common.py"]
    
    TM --> TS
    TM --> TN
    TM --> TC
    
    CU --> TS
    CU --> TN
    CU --> TC
    
    TS --> |"Uses"| AOF1["add_output_file()"]
    TS --> |"Uses"| PAGT["parse_and_get_topo()"]
    
    TN --> |"Uses"| AIA1["add_input_algorithm()"]
    TN --> |"Uses"| AOF2["add_output_file()"]
    
    TC --> |"Uses"| AIA2["add_input_algorithm()"]
    TC --> |"Uses"| AOF3["add_output_file()"]
```

Sources: [taccl/cli/common.py:49-192]()

## Example Usage Patterns

### Command-line Argument Handling

Example of how command-line argument utilities are used in a TACCL command:

```python
# Create a parser for the command
parser = subparsers.add_parser('example')

# Add output file handling
validate_output, handle_output = add_output_algorithm(parser)

# Add input algorithm handling
read_algorithm = add_input_algorithm(parser)

# Add instance configuration
handle_instance = add_instance(parser)

def handle_command(args):
    # Validate output arguments
    validate_output(args)
    
    # Read input algorithm
    algorithm = read_algorithm(args)
    
    # Create instance
    instance = handle_instance(args)
    
    # Process algorithm with instance
    result = process_algorithm(algorithm, instance)
    
    # Handle output
    handle_output(args, result)
```

### Topology Processing

Example of how `parse_and_get_topo()` is typically used:

```python
# Load node topology
node_topology = load_node_topology(topology_file)

# Open communication sketch file
with open(sketch_file, 'r') as f:
    # Parse topology and get route sketch
    topology, route_sketch = parse_and_get_topo(node_topology, f)

# Use the topology and route sketch for algorithm generation
```

## Conclusion

The common utilities in TACCL provide essential, reusable functionality across the codebase. By centralizing these utilities, TACCL maintains consistency in its interface and behavior while reducing code duplication. These utilities handle tasks ranging from simple file operations to complex topology processing, making them a critical foundation for TACCL's operation.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [SECURITY.md](SECURITY.md)
- [SUPPORT.md](SUPPORT.md)

</details>



This guide provides information for developers interested in contributing to the TACCL (Tool for Algorithm Construction for Collectives) project. It covers how to set up your environment, the contribution workflow, code structure, and key areas where contributions would be valuable.

## Getting Started

### Setting Up Your Development Environment

To contribute to TACCL, you'll need a Python development environment. TACCL is written in Python and organized as a standard Python package.

1. Fork the repository on GitHub
2. Clone your fork to your local machine
3. Set up a Python virtual environment (recommended)
4. Install development dependencies

Sources: [CODE_OF_CONDUCT.md]()

### Repository Structure

The TACCL repository is organized around several key components that work together to generate and optimize collective communication algorithms.

## Contribution Workflow

### Contribution Process

The following diagram illustrates the typical workflow for contributing to TACCL:

```mermaid
graph TD
    Issue["File Issue<br>GitHub Issues"] --> Fork["Fork Repository<br>github.com/microsoft/taccl"]
    Fork --> Develop["Develop Changes<br>Local Environment"]
    Develop --> Test["Test Changes"]
    Test --> PR["Pull Request<br>GitHub Pull Request"]
    PR --> Review["Code Review Process"]
    Review --> Merge["Merge to Main Branch"]
```

Sources: [SUPPORT.md:13-17]()

### Filing Issues

Before making changes, it's recommended to file an issue describing the bug or feature you're addressing:

1. Search existing issues to avoid duplicates
2. Provide clear, detailed information about the issue
3. Include steps to reproduce if applicable
4. Describe expected vs. actual behavior

### Pull Request Guidelines

When submitting a pull request:

1. Reference the issue your PR addresses
2. Provide a clear description of the changes
3. Include any necessary tests
4. Ensure all existing tests pass
5. Follow the coding style of the project

## Code Structure

To contribute effectively, it's important to understand how the codebase is organized.

### Core Components

The following diagram shows the main components of TACCL and their relationships:

```mermaid
graph TD
    MainEntry["Main Entry Point<br>taccl/__main__.py"] --> SolveCommand["Solve Command<br>taccl/cli/solve.py"]
    MainEntry --> NcclizeCommand["Ncclize Command<br>taccl/cli/ncclize.py"]
    MainEntry --> CombineCommand["Combine Command<br>taccl/cli/combine.py"]
    MainEntry --> KnownCommand["Known Collectives/Topologies<br>taccl/cli/known_*.py"]
    
    SolveCommand --> AlgorithmLogic["Algorithm Logic<br>taccl/algorithm.py"]
    SolveCommand --> CollectivesImpl["Collectives<br>taccl/collectives.py"]
    SolveCommand --> TopologyHandling["Topology Handling<br>taccl/cli/known_topologies.py"]
    
    NcclizeCommand --> AlgorithmLogic
    CombineCommand --> AlgorithmLogic
    
    AlgorithmLogic --> OptimizationEngine["Optimization Engine<br>Routing, Ordering, Scheduling"]
```

Sources: [taccl/__main__.py](), [taccl/cli/solve.py](), [taccl/cli/ncclize.py](), [taccl/algorithm.py](), [taccl/collectives.py](), [taccl/cli/known_topologies.py](), [taccl/cli/known_collectives.py]()

### Implementation Details

TACCL follows a modular architecture where:

1. The CLI entry point (`__main__.py`) dispatches commands to their implementations
2. Command implementations (in `taccl/cli/`) handle user input and orchestrate operations
3. Core components (in `taccl/`) implement the algorithm generation logic
4. Example configurations (in `taccl/examples/`) provide templates for users

## Areas for Contribution

There are several areas where contributions to TACCL would be particularly valuable:

```mermaid
graph TD
    ContribAreas["Contribution Areas"] --> AlgoImprove["Algorithm Improvements<br>taccl/algorithm.py"]
    ContribAreas --> NewCollectives["New Collectives<br>taccl/collectives.py"]
    ContribAreas --> NewTopologies["New Topologies<br>taccl/cli/known_topologies.py"]
    ContribAreas --> CLIEnhance["CLI Enhancements<br>taccl/__main__.py, taccl/cli/*.py"]
    ContribAreas --> Documentation["Documentation<br>README.md, Wiki"]
    ContribAreas --> Testing["Testing<br>tests/"]
```

Sources: [taccl/algorithm.py](), [taccl/collectives.py](), [taccl/cli/known_topologies.py]()

### Algorithm Improvements

Contributions that improve the efficiency or capabilities of the core algorithm generation logic are welcome. This includes optimizations to the routing, ordering, and scheduling components.

### Support for New Collectives

Implementing support for additional collective operations would extend TACCL's utility. Contributions should follow the patterns established in [taccl/collectives.py]().

### Support for New Topologies

Adding support for new hardware topologies makes TACCL more versatile. New topology definitions can be added to [taccl/cli/known_topologies.py]().

### CLI Enhancements

Improvements to the command-line interface to make it more user-friendly or to add new functionality are valuable contributions.

### Documentation

Enhancements to the documentation, including examples, tutorials, and API documentation, help users understand and utilize TACCL effectively.

### Testing

Increasing test coverage and adding new test cases ensures the reliability of TACCL.

## Community Guidelines

### Code of Conduct

This project has adopted the Microsoft Open Source Code of Conduct. By participating, you are expected to uphold this code. Please review the full code of conduct for details.

Sources: [CODE_OF_CONDUCT.md:1-9]()

### Reporting Security Issues

Security vulnerabilities should NOT be reported through public GitHub issues. Instead, report them to the Microsoft Security Response Center (MSRC) as detailed in the security policy.

Sources: [SECURITY.md:11-29]()

### Getting Support

For help and questions about using or contributing to TACCL, please search existing issues first. If you can't find an answer, file a new issue with clear details about your question or problem.

Sources: [SUPPORT.md:13-17]()

## Development Best Practices

### Coding Standards

While specific coding standards aren't explicitly documented in the repository, it's recommended to:

1. Follow PEP 8 style guidelines for Python code
2. Write clear, descriptive docstrings for functions and classes
3. Use meaningful variable and function names
4. Keep functions focused on a single responsibility

### Testing

When adding new features or fixing bugs:

1. Write unit tests for new functionality
2. Ensure existing tests continue to pass
3. Consider edge cases in your testing

### Documentation

Good documentation is crucial for a project like TACCL:

1. Update relevant documentation when making changes
2. Document complex algorithms with clear explanations
3. Include examples where appropriate

## Getting Help

If you need help with contributing to TACCL, the best resources are:

1. Existing documentation in the repository
2. GitHub issues (search before creating a new one)
3. The project maintainers via GitHub issues

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This page documents the license, security policies, and code of conduct that govern the TACCL project. Understanding these legal aspects is essential for both users and contributors to ensure proper usage and compliance.

## License

TACCL is released under the MIT License, a permissive open source license that allows for extensive freedom in usage while providing certain protections for the copyright holder.

```mermaid
graph TD
    TACCL["TACCL Repository"] -->|"Licensed under"| MIT["MIT License<br>(LICENSE file)"]
    MIT -->|"Covers"| Code["Source Code<br>- taccl/algorithm.py<br>- taccl/cli/*.py"]
    MIT -->|"Covers"| Examples["Example Files<br>- taccl/examples/sketch/*.json"]
    MIT -->|"Covers"| Docs["Documentation<br>- *.md files"]
    MIT -->|"Grants"| Rights["Rights:<br>- Use<br>- Copy<br>- Modify<br>- Distribute"]
    MIT -->|"Requires"| Notice["Include License &<br>Copyright Notice"]
    MIT -->|"Disclaims"| Warranty["No Warranty<br>No Liability"]
```

Sources: [LICENSE]()

### Key Terms of the MIT License

| Term | Description |
|------|-------------|
| Copyright | Copyright (c) Microsoft Corporation |
| Permissions | Use, copy, modify, publish, distribute, sublicense, and/or sell copies of the software |
| Conditions | The license and copyright notice must be included in all copies or substantial portions of the software |
| Limitations | The software is provided "as is" without warranty of any kind |
| Liability | The authors are not liable for any claims, damages, or other liability |

### License Compliance

When using TACCL code in your projects or making derivatives:

1. Include the full MIT License text from the [LICENSE]() file
2. Retain the copyright notice: "Copyright (c) Microsoft Corporation"
3. You are not required to make your own code open source, even if it incorporates TACCL code

## Security Policy

Microsoft takes the security of all its software products seriously, including the TACCL project. The security policy defined in SECURITY.md provides guidelines for reporting vulnerabilities.

```mermaid
sequenceDiagram
    participant User as "TACCL User"
    participant MSRC as "Microsoft Security<br>Response Center"
    participant Team as "TACCL Team"
    
    Note over User: "Discovers potential<br>security issue in TACCL"
    User->>MSRC: "Report vulnerability"
    Note over User,MSRC: "Follow SECURITY.md guidelines"
    Note over User,MSRC: "NOT via public GitHub issues"
    MSRC->>Team: "Forward validated report"
    Team->>Team: "Develop fix in private fork"
    Team->>Team: "Test fix against affected components"
    Team->>MSRC: "Submit patched version"
    MSRC->>User: "Coordinate disclosure"
```

Sources: [SECURITY.md]()

### Reporting Security Vulnerabilities

Security vulnerabilities should **not** be reported through public GitHub issues. Instead:

1. Report to the Microsoft Security Response Center (MSRC) at [https://msrc.microsoft.com/create-report](https://msrc.microsoft.com/create-report)
2. Or send an email to [secure@microsoft.com](mailto:secure@microsoft.com)
3. If possible, encrypt your message with MSRC's PGP key

When reporting, include as much information as possible:
- Type of issue
- Full paths of affected source files
- Steps to reproduce
- Potential impact
- Any proof-of-concept code

Microsoft follows the principle of Coordinated Vulnerability Disclosure, working with researchers to address issues before public disclosure.

## Code of Conduct

The TACCL project has adopted the Microsoft Open Source Code of Conduct to maintain a welcoming and inclusive community.

```mermaid
graph TD
    CoC["CODE_OF_CONDUCT.md"] -->|"Governs"| Interactions["TACCL Community Interactions"]
    
    Interactions -->|"When submitting"| PR["Pull Requests<br>to TACCL codebase"]
    Interactions -->|"When filing"| Issues["GitHub Issues<br>for bugs/features"]
    Interactions -->|"When reviewing"| Code["Code Reviews<br>on GitHub"]
    Interactions -->|"When discussing"| Discuss["Technical Discussions<br>in repository"]
    
    PR -->|"Expected behavior"| Respect["Respectful communication<br>& constructive feedback"]
    Issues -->|"Expected behavior"| Clear["Clear problem description<br>& civil discussion"]
    
    CoC -->|"Violations reported to"| Email["opencode@microsoft.com"]
```

Sources: [CODE_OF_CONDUCT.md]()

### Key Aspects of the Code of Conduct

- **Scope**: Applies to all spaces related to the TACCL project, including issues, pull requests, and discussions
- **Standards**: Sets expectations for respectful behavior and communication
- **Enforcement**: Violations can be reported to [opencode@microsoft.com](mailto:opencode@microsoft.com)
- **Full Document**: The complete code of conduct is available at [Microsoft Open Source Code of Conduct](https://opensource.microsoft.com/codeofconduct/)

The code of conduct helps ensure that all participants can engage with the project in a positive and harassment-free environment.

## Trademarks and Attribution

- TACCL is developed and maintained by Microsoft Corporation
- Microsoft and any Microsoft products referenced are trademarks of the Microsoft group of companies
- Other trademarks referenced in the project belong to their respective owners

When using TACCL in academic or research contexts, please consider citing the project and its authors appropriately.

## Related Resources

- For contribution guidelines, see [Contributing](#9)

Sources: [LICENSE](), [SECURITY.md](), [CODE_OF_CONDUCT.md]()