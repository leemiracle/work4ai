<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 4 Command-Line Interface · fetched 2026-11-22 -->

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

