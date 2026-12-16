<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/nvidia-retimer · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [concurrent-update/updateRetimerMain.c](concurrent-update/updateRetimerMain.c)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)

</details>



The `nvidia-retimer` codebase is an OpenBMC component suite designed for managing NVIDIA HGX PCIe retimers [README.md:1-2](). It provides a robust set of binaries, D-Bus daemons, and command-line utilities to perform firmware updates over I2C via FPGA DPRAM, compute firmware hashes, manage hardware inventory, and integrate with OpenBMC's system management frameworks [meson.build:41-50]().

For detailed technical breakdowns, refer to the child pages:
- [Architecture and Component Map](#1.1) — Detailed mapping of binaries, subsystems, and their interactions with hardware layers and OpenBMC D-Bus.
- [Getting Started: Build and Configuration](#1.2) — Complete guide to Meson build options, configuration flags, and dependencies.

Sources: `README.md:1-3]`, `meson.build:41-50`

---

## High-Level Repository Architecture

The repository is structured into distinct functional modules managed through the top-level build script [meson.build:1-50](). Each module targets a specific aspect of retimer lifecycle management, ranging from low-level I2C register manipulation to high-level D-Bus inventory exposure.

### Diagram: Component and Binary Architecture Map
```mermaid
graph TD
    subgraph "Concurrent Update Subsystem"
      A["updateRetimerMain.c"] --> B["updateRetimerFwOverI2C.h"]
    end
    subgraph "D-Bus Services"
      C["dbus-service-retimer.c"] --> D["RetimerHashCompute"]
    end
    subgraph "Inventory Subsystem"
      E["rt_config.json"] --> F["rt_util.hpp"]
    end
    subgraph "Build Configuration"
      G["meson.build"] --> H["meson_options.txt"]
    end
```
Sources: `concurrent-update/updateRetimerMain.c:1-36]`, `meson.build:1-36]`, `meson_options.txt:1-46`

---

## Build System Integration

The project uses the Meson build system (`meson.build`) alongside configurable build parameters (`meson_options.txt`) to control feature enablement, target memory limits, and platform-specific compilation flags [meson.build:1-50](), [meson_options.txt:1-45](). 

### Diagram: Build Configuration to Source Directory Mapping
```mermaid
graph LR
    M["meson.build"] --> |"subdir('concurrent-update')"| CU["concurrent-update/updateRetimerMain.c"]
    M --> |"subdir('inventory')"| INV["inventory/main.cpp"]
    M --> |"subdir('services')"| SRV["services/dbus-service-retimer.c"]
    M --> |"retimer_app_support"| APP["nvidia-retimer-app/"]
    MO["meson_options.txt"] --> |"fpga_i2c_cntrl_addr"| M
    MO --> |"fw_image_size"| M
```
Sources: `meson.build:41-50]`, `meson_options.txt:9-20`

For instructions on configuring options such as `fpga_i2c_cntrl_addr`, `fw_image_size`, and `PLATFORM_TYPE`, see [Getting Started: Build and Configuration](#1.2).

Sources: `meson.build:1-51]`, `meson_options.txt:1-46`

---

