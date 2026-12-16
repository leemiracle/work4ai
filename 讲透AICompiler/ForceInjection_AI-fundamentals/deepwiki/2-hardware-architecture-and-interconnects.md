<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 2 Hardware Architecture and Interconnects · fetched 2026-11-17 -->

# Hardware Architecture and Interconnects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/README.md](01_hardware_architecture/README.md)
- [01_hardware_architecture/ascend/Ascend950_微架构速查.md](01_hardware_architecture/ascend/Ascend950_微架构速查.md)
- [01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md](01_hardware_architecture/ascend/Ascend950_稀疏注意力Forward算子与优化技术简析.md)
- [01_hardware_architecture/pcie/03_pcie_topology_visualization.md](01_hardware_architecture/pcie/03_pcie_topology_visualization.md)
- [01_hardware_architecture/pcie/09_cxl_cli_tools.md](01_hardware_architecture/pcie/09_cxl_cli_tools.md)
- [01_hardware_architecture/performance/01_hbm_evolution.md](01_hardware_architecture/performance/01_hbm_evolution.md)
- [01_hardware_architecture/performance/02_single_gpu_topology_analysis.md](01_hardware_architecture/performance/02_single_gpu_topology_analysis.md)
- [01_hardware_architecture/performance/03_amx_vs_tensorcore.md](01_hardware_architecture/performance/03_amx_vs_tensorcore.md)
- [01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md](01_hardware_architecture/performance/05_pcie_nvlink_speed_reference.md)
- [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md](09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md)
- [09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png](09_inference_system/deepseek_ascend/img/dsasc01_dual_mode.png)
- [09_inference_system/deepseek_ascend/img/dsasc02_data_path.png](09_inference_system/deepseek_ascend/img/dsasc02_data_path.png)
- [09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png](09_inference_system/deepseek_ascend/img/dsasc03_pipeline.png)

</details>



## Purpose and Scope

This page provides a high-level overview of the hardware architecture layer within the AI infrastructure stack, spanning compute accelerators, internal buses, proprietary links, direct-memory data paths, and system-level integration [01_hardware_architecture/README.md:19-29](). The objective is to establish hardware bottleneck localization capabilities ranging from individual silicon dies to rack-scale multi-domain deployments [01_hardware_architecture/README.md:21-29](). 

For comprehensive technical depth, low-level configuration guides, and benchmarking scripts, refer to the child pages:
- PCIe, CXL and Topology
- NVLink, GPUDirect and Superchips
- NVIDIA GPU Microarchitecture and Ascend/TPU

---

## 2.1 PCIe, CXL and Topology

The interconnect stack for heterogeneous systems balances general-purpose buses like PCIe with emerging memory-semantic protocols like CXL [01_hardware_architecture/README.md:78-90](). PCIe handles device enumeration, control, and general DMA across Root Complexes, Bridges, Switches, and Endpoints (`0000:97:01.0`, `0000:98:00.0`) [01_hardware_architecture/pcie/03_pcie_topology_visualization.md:67-74](). Key operational areas include Advanced Error Reporting (AER) monitoring, BAR1 memory window mapping for Unified Memory, and Linux P2PDMA mechanics supporting GPUDirect Storage [01_hardware_architecture/README.md:78-99]().

Compute Express Link (CXL) extends CPU-memory semantics over physical PCIe layers, decomposing into protocol layers (CXL.io, CXL.cache, CXL.mem) across generations 1.1, 2.0, and 3.0 [01_hardware_architecture/pcie/09_cxl_cli_tools.md:5-15](). Managing CXL hardware resources involves a dedicated user-space toolchain comprising `cxl` (for device, decoder, and region management), `daxctl` (for DAX device reconfiguration between `devdax` and `system-ram`), and `ndctl` (for persistent memory namespace configuration) [01_hardware_architecture/pcie/09_cxl_cli_tools.md:24-32]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["PCIe Root Complex"] --> B["PCIe Switch/Bridge"]
        B --> C["GPU / NVMe / NIC Endpoint"]
        D["CXL Host Managed Device"] --> E["CXL.mem / CXL.cache"]
    end
    subgraph "Code Entity Space"
        F["/sys/bus/pci/devices/"]:::file
        G["cxl CLI /sys/bus/cxl/"]:::file
        H["daxctl reconfigure-device"]:::func
        I["ndctl create-namespace"]:::func
    end
    A -.-> F
    C -.-> F
    D -.-> G
    G --> H
    G --> I
```
*Diagram 1: Mapping PCIe/CXL physical hardware hierarchies to Linux sysfs paths and user-space management tools (`cxl`, `daxctl`, `ndctl`).*

For details, see [PCIe, CXL and Topology](#2.1).

**Sources:**
- `01_hardware_architecture/README.md:78-99`
- `01_hardware_architecture/pcie/03_pcie_topology_visualization.md:67-74`
- `01_hardware_architecture/pcie/09_cxl_cli_tools.md:5-44`

---

## 2.2 NVLink, GPUDirect and Superchips

As model parameters scale into hundreds of billions, the primary performance bottleneck shifts from raw arithmetic intensity to the memory wall and I/O wall [01_hardware_architecture/README.md:74-77](). High-bandwidth proprietary links such as NVLink (reaching 1.8 TB/s aggregate on Blackwell Gen5) and NVLink-C2C bridge processors directly within rack-scale superchip layouts like GB300 NVL72 [01_hardware_architecture/README.md:11-15]().

To circumvent CPU-mediated bottlenecks, the GPUDirect family enables direct memory access across devices [01_hardware_architecture/README.md:109-119](). GPUDirect P2P facilitates inter-GPU transfers via PCIe or NVLink fabrics, GPUDirect RDMA connects remote NICs directly to GPU video memory (VRAM), and GPUDirect Storage (GDS) provides zero-copy data paths between NVMe storage controllers and VRAM [01_hardware_architecture/README.md:113-118](). Simultaneously, High Bandwidth Memory (HBM) evolution—from HBM2e on A100 to HBM3e on H200 and B200—provides multi-terabyte-per-second near-memory bandwidth supported by wide 5120-bit to 8192-bit interfaces [01_hardware_architecture/performance/01_hbm_evolution.md:38-46]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["NVLink 5.0 Fabric"] --> B["GB300 Superchip"]
        C["GPUDirect Storage GDS"] --> D["NVMe SSD Storage"]
        E["HBM3e Memory Stacks"] --> F["Tensor Core Engine"]
    end
    subgraph "Code Entity Space"
        G["03_hbm_bandwidth_bench.cu"]:::file
        H["gpudirect/03_gds_basics.md"]:::file
        I["superchips/nvidia_gb300.md"]:::file
    end
    B -.-> I
    D -.-> H
    F -.-> G
```
*Diagram 2: Bridging hardware superchips and GPUDirect paths to corresponding codebase benchmark scripts and documentation files.*

For details, see [NVLink, GPUDirect and Superchips](#2.2).

**Sources:**
- `01_hardware_architecture/README.md:11-15`
- `01_hardware_architecture/README.md:109-119`
- `01_hardware_architecture/performance/01_hbm_evolution.md:38-46`

---

## 2.3 NVIDIA GPU Microarchitecture and Ascend/TPU

AI accelerators diverge into general-purpose GPU architectures (Volta, Ampere, Hopper, Blackwell) featuring Streaming Multiprocessors (SM) and Tensor Cores, versus dedicated Domain-Specific Architectures (DSA) like Google Tensor Processing Units (TPU) and Huawei Ascend NPUs [01_hardware_architecture/README.md:32-35](). 

The Ascend 950 microarchitecture, analyzed alongside sparse attention operators like FlashMLA, exemplifies dedicated NPU design points: each AI Core integrates `1 CUBE Core + 2 VECTOR Core`, partitioned L1 SRAM banks (512 KB), MTE2 asynchronous copy queues (depth 16), and FixPipe output movement engines (`128 Byte/cycle/AI Core`) [01_hardware_architecture/ascend/Ascend950_微架构速查.md:5-30](). These features are orchestrated via specialized compilation frameworks and operator libraries to optimize prefill and decoding phases for mixture-of-experts models [09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md:5-24]().

For details, see [NVIDIA GPU Microarchitecture and Ascend/TPU](#2.3).

**Sources:**
- `01_hardware_architecture/README.md:32-71`
- `01_hardware_architecture/ascend/Ascend950_微架构速查.md:5-30`
- `09_inference_system/deepseek_ascend/deepseek-ascend-open-source.md:5-24`

---

