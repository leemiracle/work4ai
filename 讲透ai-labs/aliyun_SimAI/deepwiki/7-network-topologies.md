<!-- source: DeepWiki mcp.deepwiki.com · repo aliyun/SimAI · page 7 Network Topologies · fetched 2026-11-19 -->

# Network Topologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py](astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py)
- [docs/images/DCN+.jpg](docs/images/DCN+.jpg)
- [docs/images/simai_raw.png](docs/images/simai_raw.png)
- [docs/images/simai_topo.png](docs/images/simai_topo.png)
- [docs/images/simai_visual.png](docs/images/simai_visual.png)

</details>



This page documents the network topology modeling and generation system in SimAI. The system provides tools to create detailed network configurations for large-scale AI clusters, supporting three major datacenter architectures: Spectrum-X, AlibabaHPN, and DCN+. These topologies are used primarily by the NS-3 simulation backend to model realistic contention, latency, and throughput for distributed AI training and inference workloads.

For details on specific architecture configurations, see [Topology Templates](#7.1). For information on using the generation tools, see [Topology Generation Script](#7.2).

## Supported Network Architectures

SimAI supports three production-scale datacenter network architectures, each optimized for different deployment scales and performance characteristics.

### Architecture Modeling Space

The following diagram bridges the high-level architecture concepts to the generation logic within the codebase.

```mermaid
graph TB
    subgraph "Natural Language Space"
        SX["Spectrum-X"]
        HPN["AlibabaHPN"]
        DCN["DCN+"]
    end

    subgraph "Code Entity Space (gen_Topo_Template.py)"
        F1["Rail_Opti_SingleToR()"]
        F2["Rail_Opti_DualToR_SinglePlane()"]
        F3["Rail_Opti_DualToR_DualPlane()"]
        F4["No_Rail_Opti_SingleToR()"]
        F5["No_Rail_Opti_DualToR()"]
    end

    SX --- F1
    HPN --- F2
    HPN --- F3
    DCN --- F4
    DCN --- F5
```
**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-586]()

### Architecture Characteristics

| Architecture | Primary Template Logic | Rail Optimization | Typical Scale |
|--------------|------------------------|-------------------|---------------|
| **Spectrum-X** | `Rail_Opti_SingleToR` | Enabled by default | Up to 4096 GPUs |
| **AlibabaHPN** | `Rail_Opti_DualToR_SinglePlane` | Enabled by default | Up to 15360 GPUs |
| **DCN+** | `No_Rail_Opti_SingleToR` | Disabled by default | Up to 512 GPUs |

**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:531-586]()

## Topology Generation Workflow

The topology generation process is handled by `gen_Topo_Template.py`. It translates user-defined parameters (GPU count, bandwidth, latency) into a structural representation of nodes and links.

### From Parameters to Topology File

```mermaid
flowchart TD
    subgraph "Input Parameters (argparse)"
        GPU["-g (Total GPUs)"]
        GPS["-gps (GPUs per Server)"]
        TOPO["-topo (Architecture)"]
    end

    subgraph "Generation Logic"
        Check["analysis_template()"]
        Gen["Rail_Opti / No_Rail_Opti Functions"]
    end

    subgraph "Output File Format"
        Header["Header: nodes, gpus_per_server, switch_nodes, links"]
        SwitchIDs["Switch Node ID List"]
        LinkEntries["Link: src, dst, bw, lat, error_rate"]
    end

    GPU --> Check
    GPS --> Check
    TOPO --> Check
    Check --> Gen
    Gen --> Header
    Header --> SwitchIDs
    SwitchIDs --> LinkEntries
```
**Sources:** [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:469-514](), [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:40-42]()

## Network Hierarchy and Components

The system models a multi-tier hierarchy consisting of internal server connections and external fabric switches.

- **Intra-Server**: Modeled using `nv_switch` entities and `nvlink_bw` bandwidth [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:28-33]().
- **Access Layer**: Modeled as `asw_switch` (Access Switches), typically connecting servers within a rack [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:44-54]().
- **Aggregation Layer**: Modeled as `psw_switch` (Pod Switches) for inter-rack communication [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:55-56]().
- **Core Layer**: Modeled as `dsw_switch` (DataCenter Switches) for cross-pod traffic [astra-sim-alibabacloud/inputs/topo/gen_Topo_Template.py:57-58]().

## Integration with Simulation

The generated topology files are essential for the `SimAI-Simulation` mode. The NS-3 backend parses these files to build the network graph used for packet-level simulation.

- **NS-3 Parsing**: The `AstraSimNetwork` class in the NS-3 frontend reads the generated topology to initialize the simulation environment [astra-sim-alibabacloud/astra-sim/network_frontend/ns3/AstraSimNetwork.cc:272-284]().
- **Communication Groups**: Topology information informs the `MockNcclGroup` how to map logical ranks to physical node IDs for collective algorithms like Ring or Tree [astra-sim-alibabacloud/astra-sim/system/MockNcclGroup.cc:26-160]().

---

## Child Pages
- [Topology Templates](#7.1) — Document predefined templates: Spectrum-X, AlibabaHPN, DCN+, with their characteristics.
- [Topology Generation Script](#7.2) — Explain `gen_Topo_Template.py` usage, parameters, and output format.

---

