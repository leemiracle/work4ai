<!-- source: DeepWiki mcp.deepwiki.com · repo zephyrproject-rtos/zephyr · page 2 Build System and Configuration · fetched 2026-11-19 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/SECURITY.md](.github/SECURITY.md)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Kconfig.zephyr](Kconfig.zephyr)
- [arch/Kconfig](arch/Kconfig)
- [arch/arc/core/fault.c](arch/arc/core/fault.c)
- [arch/arc/core/mpu/arc_core_mpu.c](arch/arc/core/mpu/arc_core_mpu.c)
- [arch/arc/core/smp.c](arch/arc/core/smp.c)
- [arch/arc/core/timestamp.c](arch/arc/core/timestamp.c)
- [arch/arc/core/tls.c](arch/arc/core/tls.c)
- [arch/arc/include/swap_macros.h](arch/arc/include/swap_macros.h)
- [arch/arm/Kconfig](arch/arm/Kconfig)
- [arch/arm/core/CMakeLists.txt](arch/arm/core/CMakeLists.txt)
- [arch/arm/core/Kconfig](arch/arm/core/Kconfig)
- [arch/arm/core/arm9/Kconfig](arch/arm/core/arm9/Kconfig)
- [arch/arm/core/cortex_a_r/thread.c](arch/arm/core/cortex_a_r/thread.c)
- [arch/arm/core/cortex_m/CMakeLists.txt](arch/arm/core/cortex_m/CMakeLists.txt)
- [arch/arm/core/cortex_m/Kconfig](arch/arm/core/cortex_m/Kconfig)
- [arch/arm/core/cortex_m/arm-m-switch.c](arch/arm/core/cortex_m/arm-m-switch.c)
- [arch/arm/core/cortex_m/coredump.c](arch/arm/core/cortex_m/coredump.c)
- [arch/arm/core/cortex_m/fault.c](arch/arm/core/cortex_m/fault.c)
- [arch/arm/core/cortex_m/fault_s.S](arch/arm/core/cortex_m/fault_s.S)
- [arch/arm/core/cortex_m/svc.S](arch/arm/core/cortex_m/svc.S)
- [arch/arm/core/cortex_m/swap_helper.S](arch/arm/core/cortex_m/swap_helper.S)
- [arch/arm/core/cortex_m/thread.c](arch/arm/core/cortex_m/thread.c)
- [arch/arm/core/cortex_m/vector_table.S](arch/arm/core/cortex_m/vector_table.S)
- [arch/arm/core/elf.c](arch/arm/core/elf.c)
- [arch/arm/core/fatal.c](arch/arm/core/fatal.c)
- [arch/arm/core/mmu/Kconfig](arch/arm/core/mmu/Kconfig)
- [arch/arm/core/mpu/arm_core_mpu.c](arch/arm/core/mpu/arm_core_mpu.c)
- [arch/arm/core/offsets/offsets_aarch32.c](arch/arm/core/offsets/offsets_aarch32.c)
- [arch/arm/core/stacktrace.c](arch/arm/core/stacktrace.c)
- [arch/arm/core/tls.c](arch/arm/core/tls.c)
- [arch/arm/core/userspace.S](arch/arm/core/userspace.S)
- [arch/arm/include/cortex_m/kernel_arch_func.h](arch/arm/include/cortex_m/kernel_arch_func.h)
- [arch/arm64/core/fpu.c](arch/arm64/core/fpu.c)
- [boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi](boards/beagle/pocketbeagle_2/pocketbeagle_2_m4-pinctrl.dtsi)
- [boards/google/twinkie_v2/google_twinkie_v2.dts](boards/google/twinkie_v2/google_twinkie_v2.dts)
- [boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts](boards/nuvoton/npck3m8k_evb/npck3m8k_evb.dts)
- [boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts](boards/nuvoton/npcx7m6fb_evb/npcx7m6fb_evb.dts)
- [boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts](boards/nuvoton/npcx9m6f_evb/npcx9m6f_evb.dts)
- [boards/phytec/reel_board/reel_board_nrf52840_2.overlay](boards/phytec/reel_board/reel_board_nrf52840_2.overlay)
- [boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay](boards/shields/st_b_dsi_mb1314/st_b_dsi_mb1314.overlay)
- [cmake/bintools/gnu/target_bintools.cmake](cmake/bintools/gnu/target_bintools.cmake)
- [cmake/compiler/arcmwdt/compiler_flags.cmake](cmake/compiler/arcmwdt/compiler_flags.cmake)
- [cmake/compiler/clang/target_arm.cmake](cmake/compiler/clang/target_arm.cmake)
- [cmake/emu/qemu.cmake](cmake/emu/qemu.cmake)
- [cmake/gcc-m-fpu.cmake](cmake/gcc-m-fpu.cmake)
- [cmake/linker/iar/config_file_script.cmake](cmake/linker/iar/config_file_script.cmake)
- [cmake/linker_script/arm/linker.cmake](cmake/linker_script/arm/linker.cmake)
- [cmake/llext-edk.cmake](cmake/llext-edk.cmake)
- [cmake/modules/FindCcache.cmake](cmake/modules/FindCcache.cmake)
- [cmake/modules/FindTargetTools.cmake](cmake/modules/FindTargetTools.cmake)
- [cmake/modules/extensions.cmake](cmake/modules/extensions.cmake)
- [cmake/modules/git.cmake](cmake/modules/git.cmake)
- [cmake/modules/kernel.cmake](cmake/modules/kernel.cmake)
- [cmake/modules/zephyr_default.cmake](cmake/modules/zephyr_default.cmake)
- [cmake/sca/eclair/ECL/analysis.ecl](cmake/sca/eclair/ECL/analysis.ecl)
- [cmake/sca/eclair/ECL/deviations.ecl](cmake/sca/eclair/ECL/deviations.ecl)
- [cmake/sca/eclair/ECL/zephyr_common_config.ecl](cmake/sca/eclair/ECL/zephyr_common_config.ecl)
- [cmake/toolchain/iar/Kconfig.defconfig](cmake/toolchain/iar/Kconfig.defconfig)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Makefile](doc/Makefile)
- [doc/_static/css/custom.css](doc/_static/css/custom.css)
- [doc/_static/images/chatbot.webp](doc/_static/images/chatbot.webp)
- [doc/_static/js/.gitignore](doc/_static/js/.gitignore)
- [doc/_static/js/custom.js](doc/_static/js/custom.js)
- [doc/_templates/layout.html](doc/_templates/layout.html)
- [doc/build/dts/macros.bnf](doc/build/dts/macros.bnf)
- [doc/conf.py](doc/conf.py)
- [doc/contribute/documentation/guidelines.rst](doc/contribute/documentation/guidelines.rst)
- [doc/develop/toolchains/zephyr_sdk.rst](doc/develop/toolchains/zephyr_sdk.rst)
- [doc/package-lock.json](doc/package-lock.json)
- [doc/package.json](doc/package.json)
- [doc/releases/eol_releases.rst](doc/releases/eol_releases.rst)
- [doc/releases/index.rst](doc/releases/index.rst)
- [doc/requirements.in](doc/requirements.in)
- [doc/requirements.txt](doc/requirements.txt)
- [doc/services/connectivity/networking/networking_with_multiple_instances.rst](doc/services/connectivity/networking/networking_with_multiple_instances.rst)
- [doc/templates/board.tmpl](doc/templates/board.tmpl)
- [dts/arm/elan/em32fxxx.dtsi](dts/arm/elan/em32fxxx.dtsi)
- [dts/arm64/qemu/qemu-virt-a53.dtsi](dts/arm64/qemu/qemu-virt-a53.dtsi)
- [dts/arm64/qemu/qemu-virt-arm64.dtsi](dts/arm64/qemu/qemu-virt-arm64.dtsi)
- [dts/bindings/test/vnd,controller-device-setting.yaml](dts/bindings/test/vnd,controller-device-setting.yaml)
- [dts/bindings/test/vnd,controller.yaml](dts/bindings/test/vnd,controller.yaml)
- [dts/bindings/test/vnd,device-extender.yaml](dts/bindings/test/vnd,device-extender.yaml)
- [dts/bindings/test/vnd,device.yaml](dts/bindings/test/vnd,device.yaml)
- [dts/bindings/test/vnd,phandle-holder.yaml](dts/bindings/test/vnd,phandle-holder.yaml)
- [dts/bindings/test/vnd,test-foreach-reg-unique.yaml](dts/bindings/test/vnd,test-foreach-reg-unique.yaml)
- [dts/bindings/test/vnd,test-foreach-reg.yaml](dts/bindings/test/vnd,test-foreach-reg.yaml)
- [include/zephyr/arch/arm/arm-m-switch.h](include/zephyr/arch/arm/arm-m-switch.h)
- [include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld](include/zephyr/arch/arm/cortex_a_r/scripts/linker.ld)
- [include/zephyr/arch/arm/cortex_m/scripts/linker.ld](include/zephyr/arch/arm/cortex_m/scripts/linker.ld)
- [include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h](include/zephyr/arch/arm/mpu/arm_mpu_mem_cfg.h)
- [include/zephyr/arch/arm/thread.h](include/zephyr/arch/arm/thread.h)
- [include/zephyr/arch/arm64/scripts/linker.ld](include/zephyr/arch/arm64/scripts/linker.ld)
- [include/zephyr/arch/mips/linker.ld](include/zephyr/arch/mips/linker.ld)
- [include/zephyr/arch/openrisc/linker.ld](include/zephyr/arch/openrisc/linker.ld)
- [include/zephyr/arch/riscv/common/linker.ld](include/zephyr/arch/riscv/common/linker.ld)
- [include/zephyr/arch/rx/linker.ld](include/zephyr/arch/rx/linker.ld)
- [include/zephyr/arch/x86/memory.ld](include/zephyr/arch/x86/memory.ld)
- [include/zephyr/devicetree.h](include/zephyr/devicetree.h)
- [include/zephyr/devicetree/sram.h](include/zephyr/devicetree/sram.h)
- [include/zephyr/kernel/internal/mm.h](include/zephyr/kernel/internal/mm.h)
- [include/zephyr/linker/linker-tool-gcc.h](include/zephyr/linker/linker-tool-gcc.h)
- [include/zephyr/llext/llext.h](include/zephyr/llext/llext.h)
- [include/zephyr/llext/llext_internal.h](include/zephyr/llext/llext_internal.h)
- [include/zephyr/llext/loader.h](include/zephyr/llext/loader.h)
- [include/zephyr/sys/byteorder.h](include/zephyr/sys/byteorder.h)
- [include/zephyr/toolchain/gcc.h](include/zephyr/toolchain/gcc.h)
- [misc/llext_edk/CMakeLists.txt](misc/llext_edk/CMakeLists.txt)
- [samples/subsys/llext/modules/prj.conf](samples/subsys/llext/modules/prj.conf)
- [scripts/build/gen_offset_header.py](scripts/build/gen_offset_header.py)
- [scripts/ci/check_compliance.py](scripts/ci/check_compliance.py)
- [scripts/coredump/gdbstubs/arch/arm_cortex_m.py](scripts/coredump/gdbstubs/arch/arm_cortex_m.py)
- [scripts/dts/gen_defines.py](scripts/dts/gen_defines.py)
- [scripts/dts/python-devicetree/src/devicetree/dtlib.py](scripts/dts/python-devicetree/src/devicetree/dtlib.py)
- [scripts/dts/python-devicetree/src/devicetree/edtlib.py](scripts/dts/python-devicetree/src/devicetree/edtlib.py)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max-len.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml](scripts/dts/python-devicetree/tests/test-bindings/min-max.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml](scripts/dts/python-devicetree/tests/test-bindings/phandle-array-controller-2.yaml)
- [scripts/dts/python-devicetree/tests/test-bindings/props.yaml](scripts/dts/python-devicetree/tests/test-bindings/props.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-address-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-size-cells-default.yaml)
- [scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml](scripts/dts/python-devicetree/tests/test-wrong-bindings/wrong-status-default.yaml)
- [scripts/dts/python-devicetree/tests/test.dts](scripts/dts/python-devicetree/tests/test.dts)
- [scripts/dts/python-devicetree/tests/test_dtlib.py](scripts/dts/python-devicetree/tests/test_dtlib.py)
- [scripts/dts/python-devicetree/tests/test_edtlib.py](scripts/dts/python-devicetree/tests/test_edtlib.py)
- [scripts/requirements-actions.txt](scripts/requirements-actions.txt)
- [scripts/schemas/build-schema.yml](scripts/schemas/build-schema.yml)
- [subsys/debug/thread_info.c](subsys/debug/thread_info.c)
- [subsys/llext/buf_loader.c](subsys/llext/buf_loader.c)
- [subsys/llext/llext.c](subsys/llext/llext.c)
- [subsys/llext/llext_link.c](subsys/llext/llext_link.c)
- [subsys/llext/llext_load.c](subsys/llext/llext_load.c)
- [subsys/llext/llext_mem.c](subsys/llext/llext_mem.c)
- [tests/benchmarks/sched_queues/testcase.yaml](tests/benchmarks/sched_queues/testcase.yaml)
- [tests/kernel/common/testcase.yaml](tests/kernel/common/testcase.yaml)
- [tests/lib/devicetree/api/app.overlay](tests/lib/devicetree/api/app.overlay)
- [tests/lib/devicetree/api/src/main.c](tests/lib/devicetree/api/src/main.c)
- [tests/subsys/llext/CMakeLists.txt](tests/subsys/llext/CMakeLists.txt)

</details>



## Purpose and Scope

This page provides an overview of Zephyr's build infrastructure, configuration system, and validation pipeline. It covers the interaction between CMake (build orchestration), Kconfig (feature configuration), Devicetree (hardware description), and West (module management), as well as the compliance checking system that enforces project standards.

For detailed information on specific subsystems:
- CMake build orchestration and toolchains: see [CMake Build System](#2.1)
- Kconfig symbol resolution and configuration: see [Kconfig Configuration System](#2.2)
- Devicetree structure and bindings: see [Device Tree System](#2.3)
- CI/CD pipeline and compliance checks: see [CI/CD Pipeline and Compliance Checks](#2.4)
- LLEXT dynamic loading system: see [LLEXT Dynamic Loading System](#2.5)

## Build System Architecture

The Zephyr build system orchestrates multiple configuration and code generation phases before compiling application code. The system is designed to support diverse hardware platforms through abstraction layers while maintaining compile-time optimization. Zephyr uses a dynamic number of linking stages (up to three: `zephyr_pre0`, `zephyr_pre1`, and `zephyr_final`) based on configuration needs like Userspace or Device Dependencies [CMakeLists.txt:44-92]().

```mermaid
graph TB
    subgraph "Input Configuration"
        WEST[west.yml<br/>Module Manifest]
        APP_CONFIG[prj.conf<br/>Application Config]
        BOARD_DTS[board.dts<br/>Hardware Description]
        KCONFIG_FILES[Kconfig Files<br/>Feature Definitions]
    end
    
    subgraph "Build Orchestration"
        CMAKE[CMakeLists.txt<br/>cmake/]
        WEST_TOOL[west build<br/>Meta-tool]
    end
    
    subgraph "Configuration Processing"
        KCONFIG_PROC[Kconfig Processing<br/>kconfiglib]
        DTS_PROC[DTS Processing<br/>scripts/dts/]
        MODULE_PROC[Module Integration<br/>zephyr_module.py]
    end
    
    subgraph "Code Generation"
        AUTOCONF[autoconf.h<br/>Kconfig Symbols]
        DTS_HEADER[devicetree_generated.h<br/>DT Macros]
        SYSCALL_GEN[syscall_list.h<br/>System Calls]
        OFFSET_GEN[offsets.h<br/>Struct Offsets]
    end
    
    subgraph "Build Outputs"
        ZEPHYR_ELF[zephyr.elf]
        ZEPHYR_BIN[zephyr.bin]
        ZEPHYR_HEX[zephyr.hex]
    end
    
    WEST --> WEST_TOOL
    WEST_TOOL --> CMAKE
    APP_CONFIG --> KCONFIG_PROC
    KCONFIG_FILES --> KCONFIG_PROC
    BOARD_DTS --> DTS_PROC
    WEST --> MODULE_PROC
    
    CMAKE --> KCONFIG_PROC
    CMAKE --> DTS_PROC
    CMAKE --> MODULE_PROC
    
    KCONFIG_PROC --> AUTOCONF
    DTS_PROC --> DTS_HEADER
    CMAKE --> SYSCALL_GEN
    CMAKE --> OFFSET_GEN
    
    AUTOCONF --> ZEPHYR_ELF
    DTS_HEADER --> ZEPHYR_ELF
    SYSCALL_GEN --> ZEPHYR_ELF
    OFFSET_GEN --> ZEPHYR_ELF
    
    ZEPHYR_ELF --> ZEPHYR_BIN
    ZEPHYR_ELF --> ZEPHYR_HEX
```

**Sources:** [CMakeLists.txt:44-92](), [Kconfig.zephyr:8-54](), [scripts/ci/check_compliance.py:613-638](), [scripts/dts/python-devicetree/src/devicetree/edtlib.py:9-27]()

## Configuration System Layers

Zephyr employs a multi-layered configuration approach where different aspects of system configuration are managed by specialized tools:

### Kconfig: Feature Configuration

Kconfig provides compile-time feature selection using a hierarchical menu system [Kconfig.zephyr:40-54](). Configuration symbols prefixed with `CONFIG_` control code paths, architecture selection (e.g., `CONFIG_ARM`, `CONFIG_RISCV`), and endianness [arch/Kconfig:21-203]().

| Configuration File | Purpose | Scope |
|-------------------|---------|-------|
| `Kconfig.zephyr` | Root configuration file | Global feature definitions [Kconfig.zephyr:1-54]() |
| `prj.conf` | Application configuration | Per-application settings |
| `arch/Kconfig` | Architecture symbols | Arch-specific options [arch/Kconfig:1-163]() |
| `.config` | Generated merged config | Build output |

**Sources:** [Kconfig.zephyr:1-54](), [arch/Kconfig:1-203]()

### Devicetree: Hardware Description

Devicetree (DTS) describes hardware topology. The `edtlib.py` library provides a high-level interface to parse DTS files and match them against YAML bindings [scripts/dts/python-devicetree/src/devicetree/edtlib.py:9-27]().

**Key Devicetree Macros:**
- `DT_PATH(...)` - Get node identifier for a path [include/zephyr/devicetree.h:141]()
- `DT_NODELABEL(label)` - Get node identifier for a label [include/zephyr/devicetree.h:197]()
- `DT_PROP(node, prop)` - Access property values

**Sources:** [include/zephyr/devicetree.h:84-197](), [scripts/dts/python-devicetree/src/devicetree/edtlib.py:109-197]()

### Integration Pattern

Configuration from both systems is consumed during compilation. For example, architecture-specific features like the ARM Cortex-M context switch are gated by `CONFIG_CPU_HAS_FPU` and `CONFIG_MULTITHREADING` [arch/arm/core/cortex_m/arm-m-switch.c:158-189]().

```mermaid
graph LR
    subgraph "Kconfig Domain"
        KCONFIG_SYM["CONFIG_CPU_HAS_FPU"]
    end
    
    subgraph "Devicetree Domain"
        DT_NODE["serial@40001000"]
        DT_PROP["current-speed = <115200>"]
    end
    
    subgraph "Code Space"
        SWITCH_C["arch/arm/core/cortex_m/arm-m-switch.c"]
        DT_H["include/zephyr/devicetree.h"]
    end
    
    KCONFIG_SYM -->|"IS_ENABLED()"| SWITCH_C
    DT_NODE -->|"DT_NODELABEL()"| DT_H
    DT_PROP -->|"DT_PROP()"| DT_H
```

**Sources:** [arch/arm/core/cortex_m/arm-m-switch.c:188-190](), [include/zephyr/devicetree.h:150-170]()

## Build Process and Toolchain

The build system uses CMake extensions to manage compiler and linker flags [cmake/modules/extensions.cmake:44-165](). It abstracts toolchain-specific commands like `zephyr_compile_options()` and `zephyr_link_libraries()` [cmake/modules/extensions.cmake:111-146]().

### Build Phases and Code Generation

1.  **Configuration**: Kconfig and Devicetree are processed.
2.  **Code Generation**: Headers like `syscall_list.h` and `offsets.h` are generated [CMakeLists.txt:95-102]().
3.  **Compilation**: Sources are compiled into libraries. The `zephyr_interface` library encapsulates global compiler options [CMakeLists.txt:112-118]().
4.  **Linking**: Multiple passes may occur. `zephyr_pre0` and `zephyr_pre1` generate intermediate ELF files to resolve symbol addresses [CMakeLists.txt:47-73]().

**Sources:** [CMakeLists.txt:44-123](), [cmake/modules/extensions.cmake:86-165]()

## Compliance and Validation System

Zephyr maintains high code quality through a comprehensive compliance suite implemented in `scripts/ci/check_compliance.py`.

### Compliance Check Categories

| Check Class | Purpose | Code Reference |
|-------------|---------|----------------|
| `CheckPatch` | Coding style validation | [scripts/ci/check_compliance.py:268]() |
| `KconfigCheck` | Undefined symbol detection | [scripts/ci/check_compliance.py:613]() |
| `DevicetreeBindingsCheck` | Binding property naming | [scripts/ci/check_compliance.py:414]() |
| `LicenseAndCopyrightCheck` | REUSE compliance | [scripts/ci/check_compliance.py:1017]() |

**Sources:** [scripts/ci/check_compliance.py:268-1017]()

### CI/CD Pipeline Integration

The compliance script is integrated into GitHub Actions and produces JUnit XML reports [scripts/ci/check_compliance.py:47-51](). It validates everything from commit messages to vendor prefixes in `board.yml` [scripts/ci/check_compliance.py:327-371]().

```mermaid
graph TB
    subgraph "CI Pipeline Entities"
        COMP_PY["scripts/ci/check_compliance.py"]
        EDTLIB["devicetree.edtlib"]
        MAINTAINERS["get_maintainer.Maintainers"]
    end
    
    subgraph "Validation Targets"
        KCONFIG["arch/Kconfig"]
        DTS["dts/Kconfig"]
        BINDINGS["bindings_properties_allowlist.yaml"]
    end
    
    COMP_PY --> EDTLIB
    COMP_PY --> MAINTAINERS
    EDTLIB --> DTS
    COMP_PY --> KCONFIG
    COMP_PY --> BINDINGS
```

**Sources:** [scripts/ci/check_compliance.py:58-86](), [scripts/ci/check_compliance.py:414-612]()

## Build System Dependencies

The build and documentation systems rely on specific Python and Node.js environments:
- **Core Build**: `pyyaml`, `west`, `pyelftools`.
- **Compliance**: `pylint`, `ruff`, `gitlint`, `yamllint` [scripts/ci/check_compliance.py:45-51]().
- **Documentation**: `sphinx`, `sphinx_rtd_theme`, `mermaid` [doc/conf.py:72-99]().

**Sources:** [doc/conf.py:72-99](), [doc/requirements.txt:1-100](), [scripts/requirements-actions.txt:1-100]()

---

