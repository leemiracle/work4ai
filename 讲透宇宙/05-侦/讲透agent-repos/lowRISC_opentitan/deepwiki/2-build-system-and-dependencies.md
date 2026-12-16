<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · page 2 Build System and Dependencies · fetched 2026-11-19 -->

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelignore](.bazelignore)
- [.bazelrc](.bazelrc)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [ci/scripts/test-airgapped-build.sh](ci/scripts/test-airgapped-build.sh)
- [doc/contributing/style_guides/c_cpp_coding_style.md](doc/contributing/style_guides/c_cpp_coding_style.md)
- [doc/contributing/sw/README.md](doc/contributing/sw/README.md)
- [doc/getting_started/README.md](doc/getting_started/README.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [hw/bitstream/BUILD](hw/bitstream/BUILD)
- [hw/bitstream/cw340/BUILD](hw/bitstream/cw340/BUILD)
- [hw/bitstream/universal/BUILD](hw/bitstream/universal/BUILD)
- [hw/bitstream/vivado/BUILD](hw/bitstream/vivado/BUILD)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_power_sleep_load_vseq.sv)
- [hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv](hw/top_earlgrey/dv/env/seq_lib/chip_sw_sysrst_ctrl_inputs_vseq.sv)
- [rules/bitstreams.bzl](rules/bitstreams.bzl)
- [rules/fusesoc.bzl](rules/fusesoc.bzl)
- [rules/host.bzl](rules/host.bzl)
- [rules/nonhermetic.bzl](rules/nonhermetic.bzl)
- [rules/opentitan/static_library.bzl](rules/opentitan/static_library.bzl)
- [rules/rv.bzl](rules/rv.bzl)
- [rules/scripts/bitstreams_workspace.py](rules/scripts/bitstreams_workspace.py)
- [rules/scripts/bitstreams_workspace_test.py](rules/scripts/bitstreams_workspace_test.py)
- [rules/tock.bzl](rules/tock.bzl)
- [rules/ujson.bzl](rules/ujson.bzl)
- [signing/tokens/BUILD](signing/tokens/BUILD)
- [sw/device/silicon_creator/rom/doc/e2e_tests.md](sw/device/silicon_creator/rom/doc/e2e_tests.md)
- [sw/device/tests/doc/sival/README.md](sw/device/tests/doc/sival/README.md)
- [sw/host/hsmtool/BUILD](sw/host/hsmtool/BUILD)
- [sw/host/opentitanlib/BUILD](sw/host/opentitanlib/BUILD)
- [sw/host/opentitanlib/reexport.rs](sw/host/opentitanlib/reexport.rs)
- [sw/host/opentitanlib/src/app/config/mod.rs](sw/host/opentitanlib/src/app/config/mod.rs)
- [sw/host/opentitanlib/src/backend/mod.rs](sw/host/opentitanlib/src/backend/mod.rs)
- [sw/host/opentitanlib/src/transport/mod.rs](sw/host/opentitanlib/src/transport/mod.rs)
- [sw/host/opentitanlib/src/util/fs.rs](sw/host/opentitanlib/src/util/fs.rs)
- [sw/host/opentitanlib/src/util/mod.rs](sw/host/opentitanlib/src/util/mod.rs)
- [sw/host/opentitanlib/src/util/regex.rs](sw/host/opentitanlib/src/util/regex.rs)
- [sw/host/opentitantool/src/command/transport.rs](sw/host/opentitantool/src/command/transport.rs)
- [sw/host/ot_transports/dediprog/BUILD](sw/host/ot_transports/dediprog/BUILD)
- [sw/host/ot_transports/dediprog/config/dediprog.json5](sw/host/ot_transports/dediprog/config/dediprog.json5)
- [sw/host/ot_transports/dediprog/src/gpio.rs](sw/host/ot_transports/dediprog/src/gpio.rs)
- [sw/host/ot_transports/ftdi/BUILD](sw/host/ot_transports/ftdi/BUILD)
- [sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5](sw/host/ot_transports/ftdi/config/opentitan_ftdi_voyager.json5)
- [sw/host/ot_transports/ftdi/src/chip.rs](sw/host/ot_transports/ftdi/src/chip.rs)
- [sw/host/ot_transports/ftdi/src/gpio.rs](sw/host/ot_transports/ftdi/src/gpio.rs)
- [sw/host/ot_transports/ftdi/src/lib.rs](sw/host/ot_transports/ftdi/src/lib.rs)
- [sw/host/ot_transports/verilator/BUILD](sw/host/ot_transports/verilator/BUILD)
- [sw/host/ot_transports/verilator/config/opentitan_verilator.json5](sw/host/ot_transports/verilator/config/opentitan_verilator.json5)
- [sw/host/ot_transports/verilator/src/gpio.rs](sw/host/ot_transports/verilator/src/gpio.rs)
- [sw/host/ot_transports/verilator/src/lib.rs](sw/host/ot_transports/verilator/src/lib.rs)
- [sw/host/ot_transports/verilator/src/subprocess.rs](sw/host/ot_transports/verilator/src/subprocess.rs)
- [sw/host/ot_transports/verilator/src/transport.rs](sw/host/ot_transports/verilator/src/transport.rs)
- [third_party/cc/patches/BUILD](third_party/cc/patches/BUILD)
- [third_party/cc/patches/remove_gold.patch](third_party/cc/patches/remove_gold.patch)
- [third_party/hsm/BUILD.opensc.bazel](third_party/hsm/BUILD.opensc.bazel)
- [third_party/rust/BUILD](third_party/rust/BUILD)
- [third_party/rust/Cargo.lock](third_party/rust/Cargo.lock)
- [third_party/rust/Cargo.toml](third_party/rust/Cargo.toml)
- [third_party/rust/extensions.bzl](third_party/rust/extensions.bzl)
- [third_party/tock/BUILD](third_party/tock/BUILD)
- [tool_data.json](tool_data.json)
- [toolchain/README.md](toolchain/README.md)
- [util/prep-bazel-airgapped-build.sh](util/prep-bazel-airgapped-build.sh)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document describes the OpenTitan build system infrastructure, including Bazel configuration via Bzlmod, external dependency management for Rust and Python, execution environments for multi-target validation, and the autogeneration pipeline mapping HJSON specifications to hardware RTL and software headers.

For details on continuous integration workflows, see [GitHub Actions Workflows](#7.1). For top-level hardware generation, see [Top-Level Generation with topgen.py](#3.1).

---

## Bazel Build System Overview

OpenTitan uses Bazel as its primary build system with Bzlmod enabled (`--enable_bzlmod`), replacing legacy WORKSPACE configurations [.bazelrc:5-7](). The build infrastructure relies on several core configuration and lock files:

- **Module Declarations**: `MODULE.bazel` specifies external repository dependencies and toolchains [MODULE.bazel:1-23]().
- **Locking & Reproducibility**: `MODULE.bazel.lock` enforces strict version pinning for registry modules [MODULE.bazel.lock:1-10]().
- **Project Settings**: `.bazelrc` defines default flags, compiler options (such as `-std=gnu++17` for C++ and `-std=gnu11` for C), and configurations like `--config=riscv32` [.bazelrc:12-35]().

```mermaid
graph TD
    subgraph "Bazel Build Control Plane"
        RC[".bazelrc<br/>(Flags & Configs)"]
        MOD["MODULE.bazel<br/>(bazel_dep declarations)"]
        LOCK["MODULE.bazel.lock<br/>(Lockfile State)"]
    end

    subgraph "Workspace & Execution Rules"
        FUSESOC["rules/fusesoc.bzl<br/>(fusesoc_build)"]
        EXEC["rules/opentitan/exec_env.bzl<br/>(ExecEnvInfo)"]
        WORKSPACE_STATUS["util/get_workspace_status.sh<br/>(Workspace Status)"]
    end

    RC -->|enforces| MOD
    MOD -->|resolves via| LOCK
    RC -->|configures| WORKSPACE_STATUS
    MOD -->|invokes| FUSESOC
    MOD -->|supplies| EXEC

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Bazel Build System Architecture**

Sources: [MODULE.bazel:1-413](), [.bazelrc:1-35](), [rules/fusesoc.bzl:117-150]()

For a detailed walkthrough of Bzlmod setup, patch management via `single_version_override` and `archive_override`, and reproducibility guarantees, see [Bazel Build Framework](#2.1).

---

## Dependency Management Architecture

OpenTitan manages dependencies across multiple languages and tooling ecosystems, ensuring hermetic builds and airgapped compatibility.

```mermaid
graph TD
    subgraph "Dependency Inputs"
        CARGO["third_party/rust/Cargo.toml<br/>(Cargo Manifest)"]
        CARGO_LOCK["third_party/rust/Cargo.lock<br/>(Cargo Lockfile)"]
        PY_PROJECT["pyproject.toml<br/>(Python Metadata)"]
        FLAKE["flake.nix<br/>(Nix EDA Environment)"]
    end

    subgraph "Bazel Integration Layer"
        CRATE_EXT["rules_rust crate_universe<br/>(crate_index)"]
        RULE_PY["rules_python<br/>(Pip Extension)"]
        AIRGAPPED["util/prep-bazel-airgapped-build.sh<br/>(Airgapped Bundling)"]
    end

    CARGO -->|parsed by| CRATE_EXT
    CARGO_LOCK -->|locked by| CRATE_EXT
    PY_PROJECT -->|integrated via| RULE_PY
    FLAKE -->|supplies tools| AIRGAPPED
    CRATE_EXT -->|generates targets| BAZEL_BUILD["Bazel Build Actions"]
    RULE_PY -->|generates targets| BAZEL_BUILD
    AIRGAPPED -->|bundles cache| BAZEL_BUILD

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Dependency Management and Integration Pipeline**

Sources: [third_party/rust/Cargo.toml:1-16](), [third_party/rust/Cargo.lock:1-10](), [util/prep-bazel-airgapped-build.sh:1-20](), [flake.nix:1-88]()

### Rust Dependencies
Rust crates are declared in `third_party/rust/Cargo.toml` [third_party/rust/Cargo.toml:16-98]() and locked via `third_party/rust/Cargo.lock` [third_party/rust/Cargo.lock:1-10](). Bazel integrates these through `rules_rust`'s `crate_universe` extension to establish the `@crate_index` repository [MODULE.bazel:148-174]().

### Python and C++ Dependencies
Python requirements are tracked through standard project metadata and locked for deterministic packaging. C++ libraries leverage standard BCR modules such as `abseil-cpp` and `googletest` [MODULE.bazel:8-10]().

### Airgapped Builds
To support isolated environments without external network connectivity, OpenTitan provides packaging scripts like `util/prep-bazel-airgapped-build.sh` to vendor repository cache entries and dependencies [util/prep-bazel-airgapped-build.sh:1-40]().

For detailed instructions on managing Cargo, `uv`-based Python packaging, Nix flakes, and airgapped CI validation (`check-lock-files`), see [Dependency Management](#2.2).

---

## Execution Environments

OpenTitan defines an execution environment abstraction (`exec_env`) via rules such as `opentitan_binary` and `opentitan_test`. This mechanism allows identical software binaries to target multiple execution fabrics without source modification.

- **Supported Target Fabrics**: Includes simulation models (`sim_dv`, `sim_verilator`), FPGA platforms (`fpga_cw310`, `fpga_cw340`), emulation (`qemu`), and physical silicon (`silicon`) [rules/opentitan/exec_env.bzl:1-40]().
- **Test Target Groups**: Pre-configured groupings like `EARLGREY_TEST_ENVS` and `DARJEELING_TEST_ENVS` bundle the relevant target environments for each chip design variant.

For detailed information on environment parameters, providers (`ExecEnvInfo`), and target mappings, see [Execution Environments](#2.3).

Sources: [rules/opentitan/exec_env.bzl:1-42]()

---

## Code and Hardware Autogeneration

OpenTitan uses an autogeneration pipeline to ensure synchronization between hardware IP register specifications (written in HJSON) and software interfaces.

```mermaid
graph TD
    subgraph "Specification Sources"
        HJSON["IP Specification<br/>(*.hjson)"]
    end

    subgraph "Autogeneration Tools"
        REGTOOL["util/regtool.py<br/>(Register Generation)"]
        AUTODIF["util/autogen_dif.py<br/>(DIF Generation)"]
        DTTOOL["util/dttool.py<br/>(Device Table Gen)"]
    end

    subgraph "Generated Code Artifacts"
        CHEAD["C Header<br/>(ip_regs.h)"]
        RUSTMOD["Rust Module<br/>(ip.rs)"]
        DIF_CODE["DIF Library<br/>(dif_ip.c / h)"]
        DT_CODE["Device Tables<br/>(dt_ip.h)"]
    end

    HJSON --> REGTOOL
    HJSON --> AUTODIF
    HJSON --> DTTOOL

    REGTOOL --> CHEAD
    REGTOOL -->RUSTMOD
    AUTODIF --> DIF_CODE
    DTTOOL --> DT_CODE

    classDef code fill:#f9f,stroke:#333,stroke-width:2px;
```
**Autogeneration Pipeline Architecture**

Sources: [rules/autogen.bzl:22-167](), [util/dtgen/helper.py:1-24]()

### Pipeline Components
- **Register Generation**: `regtool.py` processes HJSON specifications to emit C register headers (`opentitan_ip_c_header`) and Rust register modules (`opentitan_ip_rust_module`) [rules/autogen.bzl:68-153]().
- **Device Interface Functions**: `autogen_dif.py` generates boilerplate DIF implementation stubs (`opentitan_autogen_dif`) [rules/autogen.bzl:201-220]().
- **Device Tables**: `dttool.py` compiles system topology into structured device tables (`opentitan_top_dt_gen`) [util/dtgen/helper.py:4-15]().

For further details on register RTL generation via `reggen`, template instantiation via `ipgen` and `tlgen`, and software header generation, see [Code and Hardware Autogeneration](#2.4).

---

## Build System Details

For deeper technical documentation on specific sub-systems, refer to the respective child pages:

- [Bazel Build Framework](#2.1) — Detailed MODULE.bazel setup, patch overrides, and lockfile behavior.
- [Dependency Management](#2.2) — Crate management, Python requirements, and airgapped build execution.
- [Execution Environments](#2.3) — Target environments (`sim_verilator`, `fpga_cw340`, etc.) and test configurations.
- [Code and Hardware Autogeneration](#2.4) — HJSON pipeline, reggen, and DIF/header generation.

---

