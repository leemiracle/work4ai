<!-- source: DeepWiki mcp.deepwiki.com · repo oracle/graal · page 2 Build System and Configuration · fetched 2026-11-17 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common.json](common.json)
- [compiler/mx.compiler/mx_compiler.py](compiler/mx.compiler/mx_compiler.py)
- [compiler/mx.compiler/suite.py](compiler/mx.compiler/suite.py)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckLTSTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMain.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMaxValueTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckMiscTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckOpenJDKTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckTest.java)
- [compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java](compiler/src/jdk.graal.compiler.test/src/jdk/graal/compiler/hotspot/test/JVMCIVersionCheckVendorTest.java)
- [compiler/src/jdk.graal.compiler/.checkstyle_checks.xml](compiler/src/jdk.graal.compiler/.checkstyle_checks.xml)
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java](compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java)
- [espresso/mx.espresso/mx_espresso.py](espresso/mx.espresso/mx_espresso.py)
- [espresso/mx.espresso/suite.py](espresso/mx.espresso/suite.py)
- [regex/mx.regex/mx_regex.py](regex/mx.regex/mx_regex.py)
- [regex/mx.regex/suite.py](regex/mx.regex/suite.py)
- [sdk/mx.sdk/mx_sdk.py](sdk/mx.sdk/mx_sdk.py)
- [sdk/mx.sdk/mx_sdk_shaded.py](sdk/mx.sdk/mx_sdk_shaded.py)
- [sdk/mx.sdk/mx_sdk_toolchain.py](sdk/mx.sdk/mx_sdk_toolchain.py)
- [sdk/mx.sdk/mx_sdk_vm.py](sdk/mx.sdk/mx_sdk_vm.py)
- [sdk/mx.sdk/mx_sdk_vm_impl.py](sdk/mx.sdk/mx_sdk_vm_impl.py)
- [sdk/mx.sdk/mx_sdk_vm_ng.py](sdk/mx.sdk/mx_sdk_vm_ng.py)
- [sdk/mx.sdk/suite.py](sdk/mx.sdk/suite.py)
- [sdk/src/org.graalvm.launcher.native/src/launcher.cc](sdk/src/org.graalvm.launcher.native/src/launcher.cc)
- [substratevm/mx.substratevm/mx_substratevm.py](substratevm/mx.substratevm/mx_substratevm.py)
- [substratevm/mx.substratevm/suite.py](substratevm/mx.substratevm/suite.py)
- [sulong/mx.sulong/mx_sulong.py](sulong/mx.sulong/mx_sulong.py)
- [sulong/mx.sulong/mx_sulong_fuzz.py](sulong/mx.sulong/mx_sulong_fuzz.py)
- [sulong/mx.sulong/mx_sulong_path_helpers.py](sulong/mx.sulong/mx_sulong_path_helpers.py)
- [sulong/mx.sulong/mx_sulong_suite_constituents.py](sulong/mx.sulong/mx_sulong_suite_constituents.py)
- [sulong/mx.sulong/suite.py](sulong/mx.sulong/suite.py)
- [sulong/tests/toolchain-launchers-tests/CMakeLists.txt](sulong/tests/toolchain-launchers-tests/CMakeLists.txt)
- [sulong/tests/toolchain-launchers-tests/runner.cpp](sulong/tests/toolchain-launchers-tests/runner.cpp)
- [tools/mx.tools/mx_tools.py](tools/mx.tools/mx_tools.py)
- [tools/mx.tools/suite.py](tools/mx.tools/suite.py)
- [truffle/mx.truffle/mx_truffle.py](truffle/mx.truffle/mx_truffle.py)
- [truffle/mx.truffle/suite.py](truffle/mx.truffle/suite.py)
- [visualizer/mx.visualizer/mx_visualizer.py](visualizer/mx.visualizer/mx_visualizer.py)
- [vm/mx.vm/mx_vm.py](vm/mx.vm/mx_vm.py)
- [vm/mx.vm/suite.py](vm/mx.vm/suite.py)
- [wasm/mx.wasm/suite.py](wasm/mx.wasm/suite.py)

</details>



This document describes the build system and configuration for the GraalVM project, explaining how the components are organized, built, and assembled into distributions. The build system manages dependencies between components, compilation processes, and the creation of final products including both JVM-based and native image distributions.

## Overview

GraalVM uses a custom build tool called `mx` that orchestrates the build process across multiple suites (components). This tool handles dependency resolution, compilation, testing, and the creation of distributions.

Title: mx Build Tool Interaction
```mermaid
flowchart TD
    MX["mx Build Tool"]
    MX --> CMDS["Commands"]
    MX --> SUITES["Suites"]
    MX --> DIST["Distribution"]
    
    CMDS --> CMD1["mx build"]
    CMDS --> CMD2["mx clean"]
    CMDS --> CMD3["mx gate"]
    CMDS --> CMD4["mx vm"]
    
    SUITES --> S1["compiler"]
    SUITES --> S2["sdk"]
    SUITES --> S3["truffle"]
    SUITES --> S4["substratevm"]
    SUITES --> S5["vm"]
    SUITES --> S6["sulong"]
    SUITES --> S7["espresso"]
    
    DIST --> D1["GraalVM CE"]
    DIST --> D2["GraalVM EE"]
    DIST --> D3["Language-specific distributions"]
```

Sources:
- [vm/mx.vm/suite.py:1-40]()
- [substratevm/mx.substratevm/mx_substratevm.py:46-70]()
- [common.json:7-10]()

## Suite Structure

The codebase is organized into "suites," each representing a major component of GraalVM. Each suite is defined by a `suite.py` file that specifies its metadata, dependencies, projects, and distribution information.

Title: Suite Dependency Hierarchy
```mermaid
flowchart TD
    VM["vm (coordinator)"] --> SDK["sdk (common APIs)"]
    VM --> COMPILER["compiler (Graal compiler)"]
    VM --> SVN["substratevm (Native Image)"]
    VM --> TRUFFLE["truffle (language framework)"]
    
    TRUFFLE --> SULONG["sulong (LLVM runtime)"]
    TRUFFLE --> ESPRESSO["espresso (Java on Truffle)"]
    TRUFFLE --> WASM["wasm (WebAssembly)"]
    
    COMPILER --> SDK
    SVN --> COMPILER
    
    style VM stroke-width:2px
```

Each suite typically contains:

| Element | Description |
|---------|-------------|
| `name` | The suite identifier [vm/mx.vm/suite.py:2]() |
| `version` | The version number (e.g., "25.1.0") [vm/mx.vm/suite.py:3]() |
| `imports` | Dependencies on other suites [vm/mx.vm/suite.py:22-31]() |
| `libraries` | External library dependencies [substratevm/mx.substratevm/suite.py:41-97]() |
| `projects` | Software components defined by the suite [compiler/mx.compiler/suite.py:138-200]() |
| `distributions` | Deliverable artifacts produced by the suite [vm/mx.vm/suite.py:88-99]() |

Sources:
- [compiler/mx.compiler/suite.py:1-44]()
- [truffle/mx.truffle/suite.py:41-68]()
- [substratevm/mx.substratevm/suite.py:1-39]()
- [sulong/mx.sulong/suite.py:1-28]()

## Projects and Dependencies

Projects are defined within suites and represent individual components that can be built and packaged. Projects can depend on each other, and the build system resolves these dependencies to determine the build order.

### Project Types

- **Java projects**: Most common, defined with source directories and dependencies [compiler/mx.compiler/suite.py:142-156]()
- **Native projects**: C/C++ code, often using specialized builders like `CMakeNinjaProject` [compiler/mx.compiler/mx_compiler.py:45]()
- **Distribution projects**: For creating deliverable artifacts [vm/mx.vm/suite.py:88-99]()

### Project Definition Example

The `jdk.graal.compiler` project in the `compiler` suite depends on `sdk:WORD`, `sdk:COLLECTIONS`, and `truffle:TRUFFLE_COMPILER` [compiler/mx.compiler/suite.py:158-166](). It also specifies module requirements for `jdk.internal.vm.ci` [compiler/mx.compiler/suite.py:168-170]().

Sources:
- [truffle/mx.truffle/suite.py:41-68]()
- [substratevm/mx.substratevm/suite.py:2-39]()
- [compiler/mx.compiler/suite.py:138-200]()

## Build System Commands

The `mx` tool provides commands for various build operations. In `mx_substratevm.py`, the build directory is determined by `svmbuild_dir` [substratevm/mx.substratevm/mx_substratevm.py:122-126]().

| Command | Description |
|---------|-------------|
| `mx build` | Compiles all projects in the current suite |
| `mx clean` | Removes build artifacts |
| `mx gate` | Runs verification tasks via `mx_gate` [compiler/mx.compiler/mx_compiler.py:47]() |
| `mx vm` | Builds a GraalVM distribution |
| `mx unittest` | Invokes the unit testing framework [compiler/mx.compiler/mx_compiler.py:49-50]() |

Sources:
- [substratevm/mx.substratevm/mx_substratevm.py:46-61]()
- [compiler/mx.compiler/mx_compiler.py:26-63]()

## GraalVM Component Architecture

GraalVM is constructed from a collection of registered components. Each component has metadata that describes its dependencies, its content, and how it integrates with other components. For details, see [Component Model and Registration](#2.1).

Title: Component to Code Mapping
```mermaid
flowchart TD
    REG["mx_sdk_vm.register_graalvm_component"] --> COMP["GraalVmComponent Class"]
    COMP --> ATTR1["name: 'VisualVM'"]
    COMP --> ATTR2["short_name: 'vvm'"]
    COMP --> ATTR3["suite: _suite ('vm')"]
    
    subgraph "Code Entities"
        SDK_VM["mx_sdk_vm.py"]
        VM_PY["vm/mx.vm/mx_vm.py"]
        SDK_IMPL["mx_sdk_vm_impl.py"]
    end
    
    REG --- VM_PY
    COMP --- SDK_VM
```

### Component Registration

Components are registered using the `GraalVmComponent` class [vm/mx.vm/mx_vm.py:55-65](). This registration includes defining `license_files`, `dependencies`, and `support_distributions` [vm/mx.vm/mx_vm.py:60-63]().

Sources:
- [vm/mx.vm/mx_vm.py:55-80]()
- [sdk/mx.sdk/mx_sdk_vm_impl.py:96-120]()

### VM Configuration

VM configurations define collections of components that form a complete GraalVM distribution. The `community` configuration is registered with a specific list of short names like `cmp`, `gvm`, and `ni` [vm/mx.vm/mx_vm.py:96-99]().

Sources:
- [vm/mx.vm/mx_vm.py:83-116]()
- [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()

## JDK Version Management

GraalVM requires specific JDK versions for building and running. These are defined in `common.json` [common.json:10-58](). The build system strictly enforces that Graal requires JDK 25 or later [compiler/mx.compiler/mx_compiler.py:169-171]().

### JVMCI Compatibility

The build system performs a `_check_jvmci_version` to ensure the host JDK supports the minimum JVMCI API required by Graal [compiler/mx.compiler/mx_compiler.py:174-187](). This involves running a Java utility `JVMCIVersionCheck.java` to compare versions [compiler/mx.compiler/mx_compiler.py:113-118]().

Sources:
- [common.json:10-60]()
- [compiler/mx.compiler/mx_compiler.py:78-196]()
- [compiler/src/jdk.graal.compiler/src/jdk/graal/compiler/hotspot/JVMCIVersionCheck.java:1-100]()

## CI and Benchmarking

The build system integrates with a complex CI infrastructure and benchmarking framework. Benchmarks are registered via `mx_vm_benchmark.register_graalvm_vms()` [vm/mx.vm/mx_vm.py:122-123](). For details, see [Benchmarking and CI Infrastructure](#2.2).

Sources:
- [vm/mx.vm/mx_vm.py:122-123]()
- [compiler/mx.compiler/mx_compiler.py:43-62]()
- [truffle/mx.truffle/mx_truffle.py:84-117]()

## Distribution Creation

The final GraalVM distribution is assembled by resolving component dependencies and creating a layout. The `registered_graalvm_components` function calculates the list of components to include, handling stage1 and final stage requirements [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]().

Sources:
- [sdk/mx.sdk/mx_sdk_vm_impl.py:120-178]()
- [vm/mx.vm/mx_vm.py:83-116]()

---

