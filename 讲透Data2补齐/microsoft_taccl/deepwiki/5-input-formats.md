<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 5 Input Formats · fetched 2026-11-22 -->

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

