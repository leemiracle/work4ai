<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/taccl · page 6 Examples · fetched 2026-11-22 -->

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

