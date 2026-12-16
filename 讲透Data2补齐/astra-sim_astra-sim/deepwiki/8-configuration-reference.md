<!-- source: DeepWiki mcp.deepwiki.com · repo astra-sim/astra-sim · page 8 Configuration Reference · fetched 2026-11-22 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/remote_memory/analytical/no_memory_expansion.json](examples/remote_memory/analytical/no_memory_expansion.json)
- [inputs/network/dgx_v100_4gpu.yml](inputs/network/dgx_v100_4gpu.yml)
- [inputs/network/dgx_v100_8gpu.yml](inputs/network/dgx_v100_8gpu.yml)
- [inputs/network/hgx_h100_16gpu.yml](inputs/network/hgx_h100_16gpu.yml)
- [inputs/network/hgx_h100_8gpu.yml](inputs/network/hgx_h100_8gpu.yml)
- [inputs/network/tpu_v3_32_2dtorus.yml](inputs/network/tpu_v3_32_2dtorus.yml)
- [inputs/network/tpu_v3_32_ring.yml](inputs/network/tpu_v3_32_ring.yml)
- [inputs/network/tpu_v3_8.yml](inputs/network/tpu_v3_8.yml)
- [inputs/system/analytical/dgx_v100_8gpu.json](inputs/system/analytical/dgx_v100_8gpu.json)
- [inputs/system/analytical/hgx_h100_8gpu.json](inputs/system/analytical/hgx_h100_8gpu.json)
- [inputs/system/analytical/tpu_v3_32_2dtorus.json](inputs/system/analytical/tpu_v3_32_2dtorus.json)

</details>



ASTRA-sim utilizes a multi-file configuration approach to define the hardware environment, communication strategies, and memory characteristics of a distributed system. These configurations decouple the logical workload from the physical hardware implementation, allowing researchers to explore various architectural trade-offs.

### Configuration Hierarchy

The simulation behavior is governed by three primary configuration files:
1.  **System Configuration (JSON)**: Defines NPU-level behaviors, scheduling policies, and collective communication algorithms.
2.  **Network Configuration (YAML)**: Specifies the physical topology, link bandwidths, and latencies.
3.  **Remote Memory Configuration (JSON)**: Defines the memory expansion model and remote memory access characteristics.

### Configuration-to-Code Mapping

The following diagram illustrates how configuration parameters are consumed by the core ASTRA-sim classes.

**Configuration Entity Mapping**
```mermaid
graph TD
    subgraph "Configuration Files"
        SYS_JSON["system.json"]
        NET_YAML["network.yml"]
        MEM_JSON["memory.json"]
    end

    subgraph "Code Entities"
        SysClass["Sys Class (astra-sim/system/Sys.h)"]
        AnalyticalNet["AnalyticalNetwork (astra-sim/network_backend/analytical/...)"]
        RemoteMem["RemoteMemory (astra-sim/remote_memory/...)"]
    end

    SYS_JSON -- "scheduling-policy" --> SysClass
    SYS_JSON -- "all-reduce-implementation" --> SysClass
    NET_YAML -- "topology / npus_count" --> AnalyticalNet
    NET_YAML -- "bandwidth / latency" --> AnalyticalNet
    MEM_JSON -- "memory-type" --> RemoteMem
```
Sources: [astra-sim/system/Sys.h:1-100](), [inputs/system/analytical/dgx_v100_8gpu.json:1-14](), [inputs/network/dgx_v100_8gpu.yml:1-16]()

---

### [System Configuration](#8.1)

The system configuration file (typically `.json`) controls the internal logic of the NPUs and how they coordinate. It defines the `SchedulingPolicy` for managing concurrent streams and maps specific collective operations (e.g., `AllReduce`, `AllGather`) to physical algorithms like `ring` or `direct` across different network dimensions.

Key parameters include:
*   **scheduling-policy**: Determines the order of operation execution (e.g., `LIFO`, `FIFO`).
*   **collective-implementation**: A per-dimension array specifying the algorithm used for collectives [inputs/system/analytical/dgx_v100_8gpu.json:6-9]().
*   **roofline-enabled**: Toggles compute modeling based on peak performance and operational intensity [inputs/system/analytical/hgx_h100_8gpu.json:14-15]().

For detailed field definitions and hardware-specific examples (DGX, HGX), see **[System Configuration](#8.1)**.

---

### [Network Configuration](#8.2)

The network configuration (typically `.yml`) defines the interconnect topology for the `AnalyticalNetwork` backend. It uses a multi-dimensional approach where each entry in the configuration arrays represents a level in the network hierarchy (e.g., intra-node vs. inter-node).

**Network Topology Abstraction**
```mermaid
graph LR
    subgraph "Logical View"
        Config["YAML Config"]
    end

    subgraph "Code Implementation"
        Topology["LogicalTopology Class"]
        AstraNet["AstraNetworkAPI"]
    end

    Config -- "topology: [Ring, Switch]" --> Topology
    Config -- "bandwidth: [400, 50]" --> AstraNet
    Config -- "latency: [936, 1000]" --> AstraNet
```
Sources: [inputs/network/hgx_h100_16gpu.yml:4-18](), [inputs/network/tpu_v3_32_2dtorus.yml:8-17]()

Commonly modeled topologies include:
*   **Ring**: Used in TPU v3 and DGX V100 configurations [inputs/network/tpu_v3_8.yml:8-17]().
*   **Switch**: Used for NVLink-based HGX H100 systems [inputs/network/hgx_h100_8gpu.yml:4-18]().
*   **FullyConnected**: For direct peer-to-peer topologies.

For details on calculating link latencies and bandwidths for various hardware targets, see **[Network Configuration](#8.2)**.

---

### Remote Memory Configuration

The remote memory configuration defines how the simulator handles memory requests that exceed local NPU capacity. Currently, ASTRA-sim supports basic memory expansion models.

Example of a null-memory expansion configuration:
```json
{
    "memory-type": "NO_MEMORY_EXPANSION"
}
```
Sources: [examples/remote_memory/analytical/no_memory_expansion.json:1-3]()

### Reference Hardware Profiles

ASTRA-sim provides pre-configured profiles for industry-standard hardware. These serve as the baseline for performance validation.

| Hardware | Network Topology | BW (GB/s) | System Policy |
| :--- | :--- | :--- | :--- |
| **DGX V100** | 3D Ring [inputs/network/dgx_v100_8gpu.yml:4]() | TBD | LIFO [inputs/system/analytical/dgx_v100_8gpu.json:2]() |
| **HGX H100** | Switch/Ring [inputs/network/hgx_h100_16gpu.yml:4]() | 400 / 50 | LIFO [inputs/system/analytical/hgx_h100_8gpu.json:2]() |
| **TPU v3** | 2D Torus (Ring) [inputs/network/tpu_v3_32_2dtorus.yml:8]() | 80.0 | LIFO [inputs/system/analytical/tpu_v3_32_2dtorus.json:2]() |

Sources: [inputs/network/dgx_v100_8gpu.yml:1-16](), [inputs/network/hgx_h100_16gpu.yml:1-19](), [inputs/network/tpu_v3_32_2dtorus.yml:1-18]()

---

