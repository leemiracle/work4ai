<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · page 6 Simulation Backends · fetched 2026-11-22 -->

# Simulation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [goal_gen/ai/README.md](goal_gen/ai/README.md)
- [goal_gen/storage/README.md](goal_gen/storage/README.md)
- [sim/LogGOPSim/LogGOPSim.cpp](sim/LogGOPSim/LogGOPSim.cpp)
- [sim/LogGOPSim/LogGOPSim.hpp](sim/LogGOPSim/LogGOPSim.hpp)
- [sim/LogGOPSim/Parser.hpp](sim/LogGOPSim/Parser.hpp)
- [sim/LogGOPSim/simulator.ggo](sim/LogGOPSim/simulator.ggo)
- [sim/README.md](sim/README.md)

</details>



## Purpose and Scope

This document covers the simulation backends in ATLAHS that consume GOAL files to perform network simulation. The simulation backends are responsible for executing the network communication patterns extracted from applications and predicting their performance on different network configurations.

For information about GOAL file generation, see [GOAL Generation](#5). For validation of simulation results against real measurements, see [Validation and Analysis](#7).

## Overview of Simulation Backends

ATLAHS provides three distinct simulation backends, each optimized for different use cases and accuracy requirements:

```mermaid
graph TB
    subgraph "Input Formats"
        GOALBIN["GOAL Binary Files<br/>(.bin format)"]
        GOALTEXT["GOAL Text Files<br/>(.goal format)"]
        CHAKRA["Chakra Files<br/>(AstraSim format)"]
    end

    subgraph "LogGOPSim Backend"
        LGS_CORE["LogGOPSim Core<br/>(LogGOPSim.cpp)"]
        LGS_PARSER["Parser<br/>(Parser.hpp)"]
        LGS_CONVERTER["txt2bin<br/>(Converter utility)"]
    end

    subgraph "HTSim Backend"
        HTS_CORE["HTSim Core<br/>(Packet simulation)"]
        HTS_UEC["UEC Protocol"]
        HTS_NDP["NDP Protocol"]
        HTS_TOPO["Network Topologies<br/>(FatTree, LeafSpine)"]
    end

    subgraph "AstraSim Backend"
        ASTRA_CORE["AstraSim Core<br/>(AI training simulation)"]
        ASTRA_SYS["System Config<br/>(astrasim_sys.json)"]
        ASTRA_NET["Network Config<br/>(astrasim_network.yml)"]
    end

    GOALTEXT --> LGS_CONVERTER
    LGS_CONVERTER --> GOALBIN
    GOALBIN --> LGS_PARSER
    LGS_PARSER --> LGS_CORE

    GOALBIN --> HTS_CORE
    HTS_UEC --> HTS_CORE
    HTS_NDP --> HTS_CORE
    HTS_TOPO --> HTS_CORE

    CHAKRA --> ASTRA_CORE
    ASTRA_SYS --> ASTRA_CORE
    ASTRA_NET --> ASTRA_CORE
```

**Backend Comparison**

| Backend | Simulation Level | Accuracy | Speed | Primary Use Case |
|---------|-----------------|----------|-------|------------------|
| LogGOPSim | Flow-level | Medium | Fast | Large-scale HPC/AI workloads |
| HTSim | Packet-level | High | Slow | Detailed network analysis |
| AstraSim | System-level | High (AI) | Medium | AI training optimization |

Sources: [sim/README.md:1-7](), [.gitmodules:40-42]()

## LogGOPSim: Flow-Level Network Simulation

LogGOPSim is an event-driven flow-level network simulator based on the LogGOPS performance model. It provides fast simulation of large-scale workloads by modeling network communication at the message level rather than individual packets.

### Core Architecture

```mermaid
graph TB
    subgraph "LogGOPSim Event-Driven Engine"
        AQ["Active Queue<br/>(priority_queue)"]
        RQ["Receive Queues<br/>(ruq_t per host)"]
        UQ["Unexpected Queues<br/>(ruq_t per host)"]
        NEXTO["nexto<br/>(CPU resources)"]
        NEXTGR["nextgr<br/>(NIC receive)"]
        NEXTGS["nextgs<br/>(NIC send)"]
    end

    subgraph "Event Types"
        OP_SEND["OP_SEND<br/>(Send operations)"]
        OP_RECV["OP_RECV<br/>(Receive operations)"]
        OP_LOCOP["OP_LOCOP<br/>(Local operations)"]
        OP_MSG["OP_MSG<br/>(Network messages)"]
    end

    subgraph "LogGOPS Parameters"
        L_PARAM["L (Latency)"]
        O_PARAM["o (Overhead)"]
        G_PARAM["g (Gap per message)"]
        BIG_G["G (Gap per byte)"]
        S_PARAM["S (Eager threshold)"]
    end

    AQ --> OP_SEND
    AQ --> OP_RECV
    AQ --> OP_LOCOP
    AQ --> OP_MSG

    OP_SEND --> RQ
    OP_RECV --> UQ
    OP_MSG --> RQ

    L_PARAM --> OP_MSG
    O_PARAM --> OP_SEND
    G_PARAM --> NEXTGR
    BIG_G --> NEXTGS
    S_PARAM --> OP_SEND
```

### Key Data Structures

The simulation engine uses several critical data structures defined in [sim/LogGOPSim/LogGOPSim.hpp:13-34]():

- `graph_node_properties`: Core event structure containing timing, size, target, and resource information
- `ruqelem_t`: Queue elements for message matching between sends and receives
- Resource tracking vectors: `nexto`, `nextgr`, `nextgs` for CPU and NIC availability

### Simulation Process

The main simulation loop in [sim/LogGOPSim/LogGOPSim.cpp:296-804]() implements:

1. **Event Processing**: Dequeue events from active queue in timestamp order
2. **Resource Checking**: Verify CPU/NIC availability for operations
3. **Message Matching**: Match sends with receives using queue-based matching
4. **Dependency Resolution**: Update executable operations as dependencies complete
5. **Event Generation**: Create new events (e.g., convert sends to network messages)

### Parser Integration

The `Parser` class in [sim/LogGOPSim/Parser.hpp:730-823]() handles GOAL file loading:

- **Memory Mapping**: Uses `mmap` for efficient large file handling
- **Binary Format**: Supports serialized binary GOAL files for performance
- **Dependency Tracking**: Maintains execution dependencies between operations

### Configuration Parameters

LogGOPSim supports extensive configuration through [sim/LogGOPSim/simulator.ggo:7-12]():

```bash
# Core LogGOPS parameters
--LogGOPS_L 2500    # Latency (nanoseconds)
--LogGOPS_o 1500    # Overhead per message
--LogGOPS_g 1000    # Gap per message 
--LogGOPS_G 6       # Gap per byte
--LogGOPS_S 65535   # Eager/rendezvous threshold
```

Sources: [sim/LogGOPSim/LogGOPSim.cpp:1-824](), [sim/LogGOPSim/Parser.hpp:1-824](), [sim/LogGOPSim/LogGOPSim.hpp:1-71](), [sim/LogGOPSim/simulator.ggo:1-24]()

## HTSim Backend: Packet-Level Network Simulation

HTSim provides detailed packet-level network simulation for more accurate modeling of network behavior, including congestion control, packet scheduling, and topology-specific effects.

### HTSim Capabilities

```mermaid
graph LR
    subgraph "HTSim Core Engine"
        PKT_SIM["Packet Simulation<br/>(Event-driven)"]
        FLOW_CTRL["Flow Control"]
        QUEUE_MGMT["Queue Management"]
    end

    subgraph "Protocol Support"
        UEC_PROTO["UEC Protocol<br/>(Ultra Ethernet Consortium)"]
        NDP_PROTO["NDP Protocol<br/>(New Datacenter Protocol)"]
        TCP_PROTO["TCP Variants"]
    end

    subgraph "Network Topologies"
        FATTREE["Fat-Tree<br/>(Multi-level tree)"]
        LEAFSPINE["Leaf-Spine<br/>(Two-tier architecture)"]
        CUSTOM_TOPO["Custom Topologies<br/>(DOT format)"]
    end

    subgraph "GOAL Integration"
        GOAL_PARSER["GOAL Parser<br/>(Binary format)"]
        SCHED_ENGINE["Schedule Engine"]
        RESULT_GEN["Result Generation"]
    end

    PKT_SIM --> UEC_PROTO
    PKT_SIM --> NDP_PROTO
    PKT_SIM --> TCP_PROTO

    FLOW_CTRL --> FATTREE
    FLOW_CTRL --> LEAFSPINE
    FLOW_CTRL --> CUSTOM_TOPO

    GOAL_PARSER --> SCHED_ENGINE
    SCHED_ENGINE --> PKT_SIM
    PKT_SIM --> RESULT_GEN
```

### Protocol Implementations

HTSim includes implementations of advanced datacenter protocols:

- **UEC (Ultra Ethernet Consortium)**: Modern datacenter protocol with advanced congestion control
- **NDP (New Datacenter Protocol)**: Research protocol optimized for short flows
- **Custom protocols**: Extensible framework for new protocol development

### Topology Support

HTSim supports various network topologies with detailed switch modeling:
- **Fat-Tree**: Hierarchical topology with multiple switching levels
- **Leaf-Spine**: Two-tier architecture common in modern datacenters  
- **Custom topologies**: DOT format support for arbitrary network graphs

Sources: [sim/README.md:4-6]()

## AstraSim Integration: AI Training Simulation

AstraSim specializes in simulating distributed AI training workloads with detailed modeling of computation and communication patterns specific to deep learning.

### AstraSim Architecture

```mermaid
graph TB
    subgraph "AstraSim Core"
        ASTRA_ENGINE["AstraSim Engine<br/>(Analytical + simulation)"]
        COLLECTIVE_LIB["Collective Library<br/>(AllReduce, AllGather, etc.)"]
        TOPO_MODEL["Topology Model<br/>(Network hierarchy)"]
    end

    subgraph "Input Formats"
        CHAKRA_FORMAT["Chakra Files<br/>(Execution traces)"]
        SYS_CONFIG["System Config<br/>(astrasim_sys.json)"]
        NET_CONFIG["Network Config<br/>(astrasim_network.yml)"]
    end

    subgraph "AI Workload Modeling"
        LAYER_SCHED["Layer Scheduling"]
        MEMORY_MODEL["Memory Hierarchy"]
        COMPUTE_MODEL["Compute Units"]
    end

    CHAKRA_FORMAT --> ASTRA_ENGINE
    SYS_CONFIG --> TOPO_MODEL
    NET_CONFIG --> COLLECTIVE_LIB

    ASTRA_ENGINE --> LAYER_SCHED
    COLLECTIVE_LIB --> MEMORY_MODEL
    TOPO_MODEL --> COMPUTE_MODEL
```

### AI-Specific Features

AstraSim provides specialized modeling for AI training:

- **Collective Operations**: Optimized simulation of AllReduce, AllGather, and other AI communication patterns
- **Memory Hierarchy**: Models GPU memory, host memory, and inter-node communication
- **Training Pipeline**: Simulates forward/backward pass scheduling and overlapping
- **Scale Modeling**: Supports simulation of thousands of GPUs with realistic performance

### Integration with ATLAHS

AstraSim integrates with ATLAHS through:
- **Chakra Format**: Input format for AI execution traces
- **GOAL Conversion**: Capability to consume GOAL files for AI workloads
- **Validation Framework**: Comparison with real AI training measurements

Sources: [.gitmodules:40-42]()

## Backend Selection Guide

### When to Use LogGOPSim

**Ideal for:**
- Large-scale HPC applications (1000+ processes)
- Initial performance estimates and scaling studies
- Parameter sweeps and design space exploration
- Workloads where network is not the bottleneck

**Limitations:**
- No detailed congestion modeling
- Limited protocol-specific behavior
- May miss packet-level effects

### When to Use HTSim

**Ideal for:**
- Detailed network analysis and protocol evaluation
- Congestion-sensitive workloads
- Custom protocol development
- Accuracy-critical simulations

**Limitations:**
- Slower simulation speed
- Higher memory requirements
- Complex configuration

### When to Use AstraSim

**Ideal for:**
- AI training workload optimization
- Collective communication analysis
- GPU cluster design
- Deep learning framework evaluation

**Limitations:**
- Specialized for AI workloads only
- Requires Chakra format traces
- Limited general-purpose applicability

### Performance vs Accuracy Trade-offs

```mermaid
graph LR
    subgraph "Simulation Speed"
        FAST["Fast<br/>(LogGOPSim)"]
        MEDIUM["Medium<br/>(AstraSim)"]
        SLOW["Slow<br/>(HTSim)"]
    end

    subgraph "Accuracy Level"
        LOW["Flow-level<br/>(LogGOPSim)"]
        AI_HIGH["AI-specific<br/>(AstraSim)"]
        PKT_HIGH["Packet-level<br/>(HTSim)"]
    end

    subgraph "Use Cases"
        EXPLORATION["Design Space<br/>Exploration"]
        AI_OPT["AI Training<br/>Optimization"]
        NET_ANALYSIS["Network<br/>Analysis"]
    end

    FAST --> EXPLORATION
    MEDIUM --> AI_OPT
    SLOW --> NET_ANALYSIS

    LOW --> EXPLORATION
    AI_HIGH --> AI_OPT
    PKT_HIGH --> NET_ANALYSIS
```

Sources: [sim/README.md:1-7]()

---

