<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 3 Simulation Modes · fetched 2026-11-19 -->

# Simulation Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Tutorial.md](docs/Tutorial.md)
- [docs/images/Sim-phynet_finished.png](docs/images/Sim-phynet_finished.png)

</details>



## Purpose and Scope

This page provides an overview of SimAI's primary operational modes: **SimAI-Analytical**, **SimAI-Simulation**, **SimAI-Physical**, and the recently introduced **Multi-Request Inference**. Each mode represents a different trade-off between simulation speed, accuracy, and resource requirements. This page explains the conceptual differences between modes, their use cases, and how they map to the underlying system architecture.

For detailed setup instructions, configuration parameters, and usage examples for each mode, see:
- [SimAI-Analytical Mode](#3.1) for rapid workload analysis with bus bandwidth abstraction.
- [SimAI-Simulation Mode (NS-3)](#3.2) for high-fidelity packet-level network simulation.
- [SimAI-Physical Mode](#3.3) for physical RDMA traffic generation on real hardware.
- [Multi-Request Inference (SimAI 1.5)](#3.4) for complex serving scenarios with request scheduling and GPU memory modeling.

**Sources**: [README.md:86-100](), [docs/Tutorial.md:1-29]()

## Overview

SimAI provides distinct operational modes that enable researchers to analyze distributed AI training and inference at different levels of fidelity. The modes share common components but differ in how they model network communication and compute tasks:

*   **SimAI-Analytical**: Abstracts network communication details using `busbw` (bus bandwidth) parameters to estimate collective operation latency. It is designed for rapid design space exploration and parameter tuning [docs/Tutorial.md:5-15]().
*   **SimAI-Simulation (NS-3)**: Provides full-stack, packet-level network simulation using `ns-3-alibabacloud` as the backend. It models detailed network behavior including topology, congestion, and protocols [docs/Tutorial.md:17-25]().
*   **SimAI-Physical**: Generates real RDMA traffic on physical CPU clusters. This mode produces ground-truth measurements of network behavior under NCCL-like communication patterns [docs/Tutorial.md:27-28]().
*   **Multi-Request Inference**: A specialized mode introduced in SimAI 1.5 that integrates `vidur-alibabacloud` for request scheduling and models prefill/decode separation [README.md:19-25]().

**Sources**: [README.md:86-108](), [docs/Tutorial.md:1-29]()

## Mode Comparison

The following table summarizes the key characteristics of the primary simulation modes:

| Characteristic | SimAI-Analytical | SimAI-Simulation | SimAI-Physical |
| :--- | :--- | :--- | :--- |
| **Execution Time** | Minutes | Hours | Real-time |
| **Network Modeling** | Abstract (busbw) | Packet-level (NS-3) | Physical hardware |
| **Primary Use Case** | Design space exploration | Protocol/topology research | Validation/ground truth |
| **Hardware Requirements** | Any server | Any server | CPU cluster with RDMA |
| **Configuration Input** | `busbw.yaml` | Network topology file | `hostlist` (IP addresses) |
| **Binary Executable** | `./bin/SimAI_analytical` | `./bin/SimAI_simulator` | `./bin/SimAI_phynet` |
| **Build Command** | `-c analytical` | `-c ns3` | `-c phy` |

**Sources**: [README.md:78-80](), [docs/Tutorial.md:52-57](), [docs/Tutorial.md:99-112]()

## Architecture Mapping

The operational modes map to different implementations of the network abstraction layer. The core simulation engine remains consistent while the network backend is swapped.

### Mode to Code Entity Association

The following diagram bridges the high-level modes to the specific code entities and binaries that implement them.

Title: Mode to Code Mapping
```mermaid
graph TB
    subgraph "Execution Binaries"
        BinA["./bin/SimAI_analytical"]
        BinS["./bin/SimAI_simulator"]
        BinP["./bin/SimAI_phynet"]
    end

    subgraph "astra-sim-alibabacloud Backend Classes"
        NetA["AnalyticalNetwork"]
        NetS["ASTRASimNetwork"]
        NetP["PhysicalNetwork"]
    end

    subgraph "External Components"
        NS3["ns-3-alibabacloud"]
        Vidur["vidur-alibabacloud"]
        RDMA["libverbs / MPI"]
    end

    BinA --> NetA
    BinS --> NetS
    BinP --> NetP

    NetS --- NS3
    NetP --- RDMA
    
    %% Inference mode integration
    BinS -.-> Vidur
```

**Key Code Entities**:
*   **Analytical Mode**: Compiled via `./scripts/build.sh -c analytical` [docs/Tutorial.md:53](). It uses the `busbw.yaml` file to estimate communication time [docs/Tutorial.md:71-75]().
*   **Simulation Mode**: Compiled via `./scripts/build.sh -c ns3` [docs/Tutorial.md:56](). It links with the `ns-3-alibabacloud` repository for packet-level detail [README.md:106]().
*   **Physical Mode**: Uses the `SimAI_phynet` binary and requires an MPI environment [docs/Tutorial.md:333-356]().

**Sources**: [README.md:103-108](), [docs/Tutorial.md:52-57](), [docs/Tutorial.md:333-356]()

## Mode Selection Decision Tree

Title: Simulation Mode Selection
```mermaid
graph TD
    Start["Select Simulation Mode"]
    
    Q1{"Need ground truth<br/>on real NICs?"}
    Q2{"Simulating serving<br/>with multiple requests?"}
    Q3{"Need packet-level<br/>congestion analysis?"}
    
    Physical["SimAI-Physical<br/>(Physical Mode)"]
    Inference["Multi-Request Inference<br/>(SimAI 1.5+)"]
    Simulation["SimAI-Simulation<br/>(NS-3 Mode)"]
    Analytical["SimAI-Analytical<br/>(Analytical Mode)"]
    
    Start --> Q1
    Q1 -- "Yes" --> Physical
    Q1 -- "No" --> Q2
    Q2 -- "Yes" --> Inference
    Q2 -- "No" --> Q3
    Q3 -- "Yes" --> Simulation
    Q3 -- "No" --> Analytical
```

**Decision Criteria**:
*   **SimAI-Analytical**: Use for optimizing TP/EP/PP parameters and scale-up/out bandwidth selection where speed is critical [docs/Tutorial.md:5-13]().
*   **SimAI-Simulation**: Use for collective communication algorithm research and novel network architecture design [docs/Tutorial.md:17-23]().
*   **Multi-Request Inference**: Use for modeling modern LLMs (DeepSeek, Qwen3) with prefill/decode separation and KV cache modeling [README.md:14-25]().

**Sources**: [README.md:14-25](), [docs/Tutorial.md:5-23]()

## Build System and Mode Selection

The compilation process determines which network backend is linked into the final executable. The build script `scripts/build.sh` uses the `-c` flag to select the mode.

**Build Commands**:
```bash
# Analytical mode
./scripts/build.sh -c analytical

# Simulation mode (NS-3)
./scripts/build.sh -c ns3

# Physical mode (Requires MPI environment)
./scripts/build.sh -c phy
```

For Physical mode, users must also export environment variables such as `MPI_INCLUDE_PATH` and `MPI_BIN_PATH` before building [docs/Tutorial.md:333-356]().

**Sources**: [docs/Tutorial.md:52-57](), [docs/Tutorial.md:333-356]()

## Runtime Configuration

Each mode requires specific input files and environment variables to control its behavior.

| Mode | Key Input File | Primary CLI Argument | Environment Variables |
| :--- | :--- | :--- | :--- |
| **Analytical** | `busbw.yaml` | `-busbw` | `AS_LOG_LEVEL` |
| **Simulation** | Network Topology | `-n` (topology dir) | `AS_SEND_LAT`, `AS_NVLS_ENABLE` |
| **Physical** | `hostlist` | `hostlist` (positional) | `AS_LOG_LEVEL` |
| **Inference** | `vidur_config.yaml` | `-vidur_config` | GPU specific flags |

**Sources**: [docs/Tutorial.md:99-112](), [docs/Tutorial.md:250-256](), [docs/Tutorial.md:347-356]()

---

