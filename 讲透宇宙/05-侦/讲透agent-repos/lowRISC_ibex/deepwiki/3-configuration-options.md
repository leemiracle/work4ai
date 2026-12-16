<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 3 Configuration Options · fetched 2026-11-19 -->

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [doc/02_user/integration.rst](doc/02_user/integration.rst)
- [dv/riscv_compliance/ibex_riscv_compliance.core](dv/riscv_compliance/ibex_riscv_compliance.core)
- [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv](dv/riscv_compliance/rtl/ibex_riscv_compliance.sv)
- [dv/uvm/core_ibex/tb/core_ibex_tb_top.sv](dv/uvm/core_ibex/tb/core_ibex_tb_top.sv)
- [dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core](dv/verilator/simple_system_cosim/ibex_simple_system_cosim.core)
- [examples/simple_system/ibex_simple_system.core](examples/simple_system/ibex_simple_system.core)
- [examples/simple_system/rtl/ibex_simple_system.sv](examples/simple_system/rtl/ibex_simple_system.sv)
- [ibex_configs.yaml](ibex_configs.yaml)
- [ibex_core.core](ibex_core.core)
- [ibex_top.core](ibex_top.core)
- [ibex_top_tracing.core](ibex_top_tracing.core)
- [rtl/ibex_lockstep.sv](rtl/ibex_lockstep.sv)
- [rtl/ibex_top.sv](rtl/ibex_top.sv)
- [rtl/ibex_top_tracing.sv](rtl/ibex_top_tracing.sv)

</details>



This page provides an overview of the various configuration options available for the Ibex RISC-V core. These options allow users to customize Ibex's functionality, performance, area, power consumption, and security features to meet different application requirements.

For details on individual RTL parameters, see [RTL Parameters](#3.1). For details on predefined configurations, see [Named Configurations](#3.2).

## Overview of Configuration System

Ibex provides extensive configurability through its parameter system, allowing the core to be optimized for different use cases ranging from minimal area embedded controllers to more feature-rich, security-hardened implementations.

### Configuration Architecture

The following diagram illustrates how configuration flows from high-level definitions down to the RTL implementation.

```mermaid
flowchart TD
    subgraph "Configuration Sources"
        Config["ibex_configs.yaml<br/>Named Configurations"]
        IbexPkg["ibex_pkg.sv<br/>Parameter Enums/Types"]
        TopParams["ibex_top.sv<br/>Module Parameters"]
    end

    subgraph "Configuration Tools"
        ConfigTool["ibex_config.py<br/>Config Management Tool"]
    end

    subgraph "Configuration Outputs"
        Fusesoc["FuseSoC .core Files"]
        Direct["Direct RTL Parameters"]
    end

    Config --> ConfigTool
    IbexPkg --> TopParams
    ConfigTool --> Fusesoc
    ConfigTool --> Direct
    TopParams --> RTL["ibex_core.sv<br/>RTL Implementation"]
    
    style RTL stroke-width:2px
```

Sources: [ibex_configs.yaml:1-5](), [rtl/ibex_top.sv:15-60](), [ibex_core.core:49-170](), [ibex_top.core:38-159]()

### Configuration Flow

Users typically interact with the configuration system by selecting a named profile or overriding specific parameters during the build process.

```mermaid
flowchart LR
    subgraph "User Flow"
        direction TB
        A["Select Profile<br/>(ibex_configs.yaml)"] --> B["Customize Parameters<br/>(vlogparam / vlogdefine)"]
        B --> C["Run FuseSoC<br/>(fusesoc run ...)"]
        C --> D["Synthesis / Simulation"]
    end

    subgraph "Predefined Profiles"
        direction TB
        small["small"]
        opentitan["opentitan"]
        maxperf["maxperf"]
    end

    A -.-> Profiles["Named Configurations"]
    Profiles --- small
    Profiles --- opentitan
    Profiles --- maxperf
```

Sources: [ibex_configs.yaml:19-104](), [ibex_top.core:160-199](), [doc/02_user/integration.rst:68-74]()

## Core Parameters

Ibex parameters are categorized into groups that affect different aspects of the core. The table below summarizes the key parameters available in the top-level `ibex_top` module. For a full technical deep-dive, see [RTL Parameters](#3.1).

| Parameter Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| **ISA Configuration** | `RV32E`, `RV32M`, `RV32B`, `RV32ZC` | Control the RISC-V ISA features implemented [rtl/ibex_top.sv:24-27]() |
| **Pipeline Features** | `BranchTargetALU`, `WritebackStage` | Control pipeline optimizations for performance [rtl/ibex_top.sv:29-30]() |
| **Register File** | `RegFile` | Select implementation (FF, Latch, FPGA) [rtl/ibex_top.sv:28]() |
| **Memory Systems** | `ICache`, `ICacheECC`, `ICacheScramble` | Enable/configure instruction cache [rtl/ibex_top.sv:31-32, 40]() |
| **Security Features** | `SecureIbex`, `PMPEnable`, `LockstepOffset` | Enable hardening and memory protection [rtl/ibex_top.sv:16, 36-37]() |
| **Debug** | `DbgTriggerEn`, `DmBaseAddr` | Configure debug capabilities [rtl/ibex_top.sv:34, 44]() |
| **Performance** | `MHPMCounterNum`, `MHPMCounterWidth` | Configure hardware performance monitors [rtl/ibex_top.sv:19-20]() |

Sources: [rtl/ibex_top.sv:15-60](), [ibex_core.core:64-170]()

### ISA and Pipeline Customization

The core can be configured for various RISC-V extensions. For example, the `RV32M` parameter accepts values from the `ibex_pkg::rv32m_e` enum, such as `RV32MSingleCycle` or `RV32MFast` [rtl/ibex_top.sv:25](). Performance can be further tuned by enabling the `WritebackStage` to create a 3-stage pipeline or the `BranchTargetALU` to reduce branch penalties [ibex_core.core:105-116]().

### Security and Protection

Security is a primary focus of Ibex. The `SecureIbex` parameter acts as a master switch for several hardening features, including data-independent timing and dummy instruction insertion [rtl/ibex_top.sv:36-38](). Memory protection is handled via the `PMPEnable` parameter, which allows defining up to 16 regions via `PMPNumRegions` [rtl/ibex_top.sv:16-18]().

For details on security implementation, see [Security Features](#2.7).

## Predefined Configurations

Ibex provides several named configurations in `ibex_configs.yaml` to simplify the selection of parameters for common use cases. For a detailed list of all profiles, see [Named Configurations](#3.2).

### Supported Configurations

These configurations are the focus of verification and development:

*   **small**: Optimized for minimum area with a 2-stage pipeline and `RV32MFast` multiplier [ibex_configs.yaml:19-37]().
*   **opentitan**: The security-hardened configuration used in the OpenTitan project, featuring ICache, ECC, scrambling, and a 3-stage pipeline [ibex_configs.yaml:40-58]().
*   **maxperf**: Performance-optimized with a 3-stage pipeline and single-cycle multiplier [ibex_configs.yaml:64-82]().

### Experimental Configurations

*   **experimental-branch-predictor**: Enables the `BranchPredictor` parameter for testing static branch prediction logic [ibex_configs.yaml:183-200]().

Sources: [ibex_configs.yaml:1-200]()

## Configuration in Example Systems

The configuration system is used extensively in the provided example designs to tailor the core for specific simulation or FPGA targets.

*   **Simple System**: The `ibex_simple_system` module exposes these parameters to the top level, allowing users to pass them via FuseSoC during simulation [examples/simple_system/rtl/ibex_simple_system.sv:46-64]().
*   **Compliance**: The `ibex_riscv_compliance` wrapper uses parameters to ensure the core matches the requirements of the RISC-V formal and compliance suites [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv:18-36]().

Sources: [examples/simple_system/rtl/ibex_simple_system.sv:199-230](), [dv/riscv_compliance/rtl/ibex_riscv_compliance.sv:142-166]()

---

