<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/build.sh](scripts/build.sh)

</details>



This page guides new users through the initial setup and execution of their first SimAI simulation. It covers the prerequisites, installation workflow, and provides an overview of the primary simulation modes. For detailed installation instructions, see [Installation and Building](#2.1). For step-by-step examples, see [Quick Start Guide](#2.2).

For information about the overall system architecture and components, see [System Architecture](#1.1). For detailed usage scenarios and mode selection, see [Simulation Modes](#3).

## Prerequisites and System Requirements

SimAI can be built and run on different platforms depending on your simulation needs:

**Minimum Requirements for Analytical/Simulation Modes:**
- Operating System: Ubuntu 20.04 or compatible Linux distribution
- Compiler: GCC/G++ 9.4.0 or later
- Python: 3.8.10 or later
- Git with submodule support
- Standard build tools (make, cmake)

**Additional Requirements for Multi-Request Inference (SimAI 1.5+):**
- Docker with GPU support (`--gpus all`)
- NVIDIA GPU: Hopper architecture (SM90) or Blackwell architecture (SM100)
- Hardware-accelerated libraries: DeepGEMM, FlashMLA [README.md:19-23]()

**Recommended Environment:**
The SimAI full-stack toolkit is best executed within the latest NVIDIA NGC container image, which provides a pre-configured environment with all necessary dependencies for workload generation and profiling.

**Important Note:** When building SimAI-Simulation mode, you must remove ninja if it is pre-installed (common in NGC images):
```bash
apt remove ninja-build && pip uninstall ninja
```

Sources: [README.md:134-157](), [README.md:182-192]()

## Installation Workflow

```mermaid
flowchart TD
    Start(["User begins installation"]) --> Clone["git clone<br/>https://github.com/aliyun/SimAI.git"]
    Clone --> CDDir["cd ./SimAI/"]
    CDDir --> InitSub["git submodule update<br/>--init --recursive"]
    InitSub --> UpdateSub["git submodule update<br/>--remote"]
    
    UpdateSub --> ModeChoice{"Choose build mode"}
    
    ModeChoice -->|"Fast simulation"| BuildAnalytical["./scripts/build.sh -c analytical<br/>Creates: ./bin/SimAI_analytical"]
    ModeChoice -->|"Detailed simulation"| BuildNS3["./scripts/build.sh -c ns3<br/>Creates: ./bin/SimAI_simulator"]
    ModeChoice -->|"Multi-request inference"| BuildDocker["docker build -t image:latest .<br/>Requires: Hopper/Blackwell GPU"]
    ModeChoice -->|"Physical traffic"| BuildPhysical["./scripts/build.sh -c phy<br/>Creates: ./bin/SimAI_phynet"]
    
    BuildAnalytical --> Ready["Ready to simulate"]
    BuildNS3 --> Ready
    BuildDocker --> Ready
    BuildPhysical --> Ready
    
    Ready --> NextSteps["See Quick Start Guide"]
    
    style ModeChoice fill:#f9f9f9
    style Ready fill:#e8f5e9
```

**Key Build Artifacts:**

| Build Mode | Script Command | Output Executable | Dependencies |
|------------|----------------|-------------------|--------------|
| Analytical | `./scripts/build.sh -c analytical` | `./bin/SimAI_analytical` | Standard C++ toolchain |
| Simulation | `./scripts/build.sh -c ns3` | `./bin/SimAI_simulator` | ns-3-alibabacloud (submodule) |
| Physical | `./scripts/build.sh -c phy` | `./bin/SimAI_phynet` | libverbs, MPI, openmpi-devel |
| Inference | `docker build` | Docker image | NVIDIA GPU with SM90/SM100 |

Sources: [scripts/build.sh:12-47](), [README.md:142-157]()

## Understanding the Simulation Modes

SimAI provides distinct execution modes, each backed by different code paths and configuration requirements. SimAI 1.5 and 1.6 have specifically expanded capabilities for multi-request inference [README.md:14-23]().

```mermaid
graph TB
    subgraph Analytical["SimAI-Analytical Mode"]
        direction TB
        A_Exec["./bin/SimAI_analytical"]
        A_Input1["Workload file<br/>(-w workload.txt)"]
        A_Input2["busbw.yaml<br/>(-busbw config)"]
        A_Params["-g GPUs<br/>-g_p_s GPUs per server<br/>-r result prefix"]
        
        A_Input1 --> A_Exec
        A_Input2 --> A_Exec
        A_Params --> A_Exec
        A_Exec --> A_Out["CSV results + optional visualization"]
    end
    
    subgraph Simulation["SimAI-Simulation Mode"]
        direction TB
        S_Exec["./bin/SimAI_simulator"]
        S_Input1["Workload file<br/>(-w workload.txt)"]
        S_Input2["Topology file<br/>(-n topology_dir)"]
        S_Input3["SimAI.conf<br/>(-c config)"]
        S_TopoGen["gen_Topo_Template.py<br/>Generates topology"]
        S_Env["Environment variables:<br/>AS_SEND_LAT<br/>AS_NVLS_ENABLE<br/>AS_PXN_ENABLE"]
        
        S_TopoGen --> S_Input2
        S_Input1 --> S_Exec
        S_Input2 --> S_Exec
        S_Input3 --> S_Exec
        S_Env --> S_Exec
        S_Exec --> S_Out["Detailed packet-level results"]
    end
    
    subgraph Physical["SimAI-Physical Mode"]
        direction TB
        P_Exec["./bin/SimAI_phynet"]
        P_MPI["mpirun wrapper"]
        P_Input1["Workload file<br/>(-w workload.txt)"]
        P_Input2["hostlist file<br/>(IP addresses)"]
        P_Params["-g GPUs<br/>-i gid_index"]
        
        P_MPI --> P_Exec
        P_Input1 --> P_Exec
        P_Input2 --> P_Exec
        P_Params --> P_Exec
        P_Exec --> P_Out["Physical RDMA traffic"]
    end
    
    User["User selects mode"] --> Analytical
    User --> Simulation
    User --> Physical
    
    Analytical -.->|"Speed: ~seconds"| Perf1["Trade-off:<br/>Fast but abstract"]
    Simulation -.->|"Speed: ~minutes/hours"| Perf2["Trade-off:<br/>Slow but accurate"]
    Physical -.->|"Speed: Real-time"| Perf3["Trade-off:<br/>Hardware required"]
```

**Mode Selection Guide:**

| Mode | When to Use | Key Code Entity | Configuration Required |
|------|-------------|-----------------|------------------------|
| **Analytical** | Parameter sweeps, quick design space exploration | `SimAI_analytical` | Workload + `busbw.yaml` |
| **Simulation** | Network protocol research, topology design, timing | `SimAI_simulator` | Workload + Topology + `SimAI.conf` |
| **Physical** | Hardware validation, NIC behavior study | `SimAI_phynet` | Workload + hostlist |
| **Inference** | Multi-request serving simulation, scheduling research | `vidur-alibabacloud` | Request config + AICB profiles |

Sources: [README.md:14-23](), [README.md:100-108](), [scripts/build.sh:7-9]()

## Core Input Artifacts

All SimAI modes require specific input files. Understanding these artifacts is essential before running your first simulation:

```mermaid
graph LR
    subgraph Workload["Workload Generation"]
        AICB["AICB tool<br/>(github.com/aliyun/aicb)"]
        Profile["Profile compute<br/>kernels on GPU"]
        WF["workload.txt<br/>Format: Layer specs<br/>with compute/comm"]
        
        AICB --> Profile
        Profile --> WF
    end
    
    subgraph ConfigAnalytical["Analytical Config"]
        BusBW["busbw.yaml<br/>Defines bandwidth per<br/>parallelism type:<br/>TP/DP/EP/PP"]
        BusBW --> Params1["Example:<br/>TP allreduce: 300GB/s<br/>DP allgather: 380GB/s"]
    end
    
    subgraph ConfigSimulation["Simulation Config"]
        TopoScript["gen_Topo_Template.py<br/>-topo Spectrum-X<br/>-g 128 -bw 400Gbps"]
        TopoDir["Topology directory<br/>Contains switch/link<br/>definitions"]
        ConfFile["SimAI.conf<br/>astra-sim-alibabacloud/<br/>inputs/config/SimAI.conf"]
        
        TopoScript --> TopoDir
    end
    
    WF --> Analytical["./bin/SimAI_analytical"]
    BusBW --> Analytical
    
    WF --> Simulation["./bin/SimAI_simulator"]
    TopoDir --> Simulation
    ConfFile --> Simulation
```

**Workload File Structure:**
A workload file contains header lines specifying parallelism (TP, DP, PP, EP) and per-layer specifications including compute time and communication operations (ALLREDUCE, ALLGATHER, etc.).

**Bus Bandwidth Configuration (`busbw.yaml`):**
Used in analytical mode to define the effective bandwidth for different collective operations under specific parallelism strategies [README.md:162-169]().

Sources: [README.md:159-169](), [README.md:171-179]()

## Common Command Patterns

### Analytical Mode Example
```bash
./bin/SimAI_analytical \
  -w example/workload_analytical.txt \
  -g 9216 \
  -g_p_s 8 \
  -r test- \
  -busbw example/busbw.yaml
```
Sources: [README.md:159-169]()

### Simulation Mode Example
```bash
# Generate topology
python3 ./astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py \
  -topo Spectrum-X -g 128 -gt A100 -bw 100Gbps -nvbw 2400Gbps

# Run simulation
AS_SEND_LAT=3 AS_NVLS_ENABLE=1 ./bin/SimAI_simulator \
  -t 16 \
  -w ./example/microAllReduce.txt \
  -n ./Spectrum-X_128g_8gps_100Gbps_A100 \
  -c astra-sim-alibabacloud/inputs/config/SimAI.conf
```
Sources: [README.md:171-179]()

## Initial Setup Checklist

| Step | Artifact | How to Obtain |
|------|----------|---------------|
| 1 | SimAI repository | `git clone https://github.com/aliyun/SimAI.git` |
| 2 | Submodules | `git submodule update --init --recursive` |
| 3 | Build artifacts | `./scripts/build.sh -c <mode>` |
| 4 | Workload file | Generate with [AICB](https://github.com/aliyun/aicb) or use examples |
| 5 | Mode-specific config | `busbw.yaml` (analytical) or topology (simulation) |

Sources: [README.md:142-157](), [scripts/build.sh:75-85]()

## Next Steps

1. **For detailed build instructions**, see [Installation and Building](#2.1)
2. **For hands-on step-by-step examples**, see [Quick Start Guide](#2.2)
3. **To understand mode selection trade-offs**, see [Simulation Modes](#3)
4. **To learn about workload creation**, see [Workload Specification](#8) and [AICB Integration](#10.1)
5. **For advanced multi-request inference**, see [Multi-Request Inference (SimAI 1.5)](#3.4)

---

