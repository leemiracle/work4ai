<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/ibex · page 6 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/ibex-rtl-ci-steps/action.yml](.github/actions/ibex-rtl-ci-steps/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr_lint.yml](.github/workflows/pr_lint.yml)
- [CREDITS.md](CREDITS.md)
- [ci/install-build-deps.sh](ci/install-build-deps.sh)
- [ci/run-cosim-test.sh](ci/run-cosim-test.sh)
- [ci/setup-cosim.sh](ci/setup-cosim.sh)
- [ci/vars.env](ci/vars.env)
- [dv/formal/check/peek/abs.sv](dv/formal/check/peek/abs.sv)
- [dv/uvm/core_ibex/scripts/objdump.sh](dv/uvm/core_ibex/scripts/objdump.sh)
- [dv/uvm/core_ibex/scripts/prettify.sh](dv/uvm/core_ibex/scripts/prettify.sh)
- [examples/simple_system/spike-simple-system.sh](examples/simple_system/spike-simple-system.sh)
- [ibex_configs.yaml](ibex_configs.yaml)
- [syn/lec_sv2v.sh](syn/lec_sv2v.sh)
- [syn/python/build_translated_names.py](syn/python/build_translated_names.py)
- [syn/python/get_kge.py](syn/python/get_kge.py)
- [syn/python/translate_timing_csv.py](syn/python/translate_timing_csv.py)
- [syn/syn_setup.example.sh](syn/syn_setup.example.sh)
- [syn/translate_timing_rpts.sh](syn/translate_timing_rpts.sh)

</details>



This document provides high-level information for developers working on or with the Ibex RISC-V core. It covers the build system, continuous integration infrastructure, synthesis flows, and contribution guidelines. Ibex is maintained by lowRISC and was originally developed as "Zero-riscy" at ETH Zürich [CREDITS.md:4-7]().

## Build System

Ibex uses **FuseSoC** as its primary build manager to handle IP dependencies and tool flows. The core's structure and build targets are defined in CAPI2 `.core` files, which specify filesets for RTL, benchmarks, and verification [syn/lec_sv2v.sh:25-26]().

Configuration is managed via `ibex_configs.yaml`, which defines named parameter sets such as `small`, `opentitan`, and `maxperf` [ibex_configs.yaml:19-64](). Developers can use the `ibex_config.py` utility to generate the appropriate FuseSoC parameters for a specific core target.

For details, see [Build System](#6.1).

## CI Infrastructure

The project utilizes **GitHub Actions** and **Azure Pipelines** to ensure code quality through automated checks [.github/workflows/ci.yml:7-9](). The CI pipeline performs several critical tasks:

*   **Linting**: Uses `verible-verilog-lint` for RTL style checks and `clang-format` for C/C++ code [.github/workflows/ci.yml:52-83]().
*   **RTL Simulation**: Runs regressions across multiple configurations (`small`, `opentitan`, `maxperf`, etc.) to catch functional regressions [.github/workflows/ci.yml:107-130]().
*   **Co-simulation**: Validates RTL behavior against the Spike ISA simulator using the `ibex_simple_system_cosim` target [ci/run-cosim-test.sh:26-27]().
*   **Tool Pinning**: Tool versions (Verilator, Spike, Toolchains) are strictly pinned in `ci/vars.env` to ensure reproducible environments [ci/vars.env:8-15]().

For details, see [CI Infrastructure](#6.2).

## Synthesis Flow

Ibex includes an experimental synthesis flow based on **Yosys** and **OpenSTA**. This flow allows developers to track area and timing estimates without requiring proprietary tools.

| Component | Role | Code Entity |
| --- | --- | --- |
| **Logic Synthesis** | RTL to Netlist | `yosys` |
| **Static Timing** | Timing Analysis | `OpenSTA` |
| **Equivalence** | SV to V Conversion | `sv2v` [syn/lec_sv2v.sh:47-50]() |
| **Area Analysis** | Gate Count Estimation | `get_kge.py` [syn/python/get_kge.py:46-61]() |

The flow supports logical equivalence checking (LEC) by converting SystemVerilog to Verilog and comparing them using Cadence Conformal [syn/lec_sv2v.sh:7-12]().

For details, see [Synthesis Flow](#6.3).

## Contributing

Contributions are welcomed and managed through GitHub Pull Requests. All code must adhere to the project's coding styles and pass the mandatory CI checks [.github/workflows/pr_lint.yml:9-21]().

*   **Style**: SystemVerilog follows the lowRISC style guide, enforced by Verible [pr_lint.yml:23-24]().
*   **Vendor Management**: Third-party IP is managed via a `vendor` mechanism to keep external code separate from core Ibex RTL.
*   **Review Process**: Changes require technical review and must maintain the core's verification status.

For details, see [Contributing](#6.4).

## System Entity Map

The following diagram maps high-level development tasks to the scripts and tools found in the repository.

```mermaid
graph TD
    subgraph "Development Tasks"
        Task_Setup["Environment Setup"]
        Task_Build["Core Building"]
        Task_Test["Co-Simulation"]
        Task_Syn["Synthesis/Area"]
    end

    subgraph "Code Entities"
        Script_Deps["ci/install-build-deps.sh"]
        Script_Cosim["ci/run-cosim-test.sh"]
        Script_Spike["examples/simple_system/spike-simple-system.sh"]
        Script_KGE["syn/python/get_kge.py"]
        Yaml_Configs["ibex_configs.yaml"]
    end

    Task_Setup --> Script_Deps
    Task_Build --> Yaml_Configs
    Task_Test --> Script_Cosim
    Task_Test --> Script_Spike
    Task_Syn --> Script_KGE
```
Sources: [ci/install-build-deps.sh:6-18](), [ci/run-cosim-test.sh:1-7](), [examples/simple_system/spike-simple-system.sh:6-9](), [syn/python/get_kge.py:7-8](), [ibex_configs.yaml:5-7]()

## CI Pipeline Logic

The CI environment is orchestrated to run checks in parallel across different Ibex configurations.

```mermaid
graph TD
    subgraph "GitHub Actions Pipeline"
        Trigger["on: push/pull_request"]
        Env["ci/vars.env"]
        Install["ci/install-build-deps.sh"]
        
        subgraph "Job: lint_dv"
            VLint["verible-verilog-lint"]
            CLint["clang-format-diff"]
            CSR["tb_cs_registers"]
        end

        subgraph "Job: ibex-rtl-ci-steps"
            Small["config: small"]
            OT["config: opentitan"]
            Max["config: maxperf"]
        end
    end

    Trigger --> Env
    Env --> Install
    Install --> VLint
    Install --> CLint
    Install --> CSR
    Install --> Small
    Install --> OT
    Install --> Max
```
Sources: [.github/workflows/ci.yml:9-18](), [.github/workflows/ci.yml:38-42](), [.github/workflows/ci.yml:52-90](), [.github/workflows/ci.yml:107-118]()

---

