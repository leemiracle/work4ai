<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-boom/riscv-boom · page 3 Building and Testing BOOM · fetched 2026-11-19 -->

# Building and Testing BOOM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/README.md](.circleci/README.md)
- [.circleci/build-run-csmith-tests.sh](.circleci/build-run-csmith-tests.sh)
- [.circleci/build-toolchains.sh](.circleci/build-toolchains.sh)
- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/create-hash.sh](.circleci/create-hash.sh)
- [.circleci/defaults.sh](.circleci/defaults.sh)
- [.circleci/do-rtl-build.sh](.circleci/do-rtl-build.sh)
- [.circleci/prepare-for-rtl-build.sh](.circleci/prepare-for-rtl-build.sh)
- [.circleci/run-tests.sh](.circleci/run-tests.sh)
- [.gitignore](.gitignore)
- [CHIPYARD.hash](CHIPYARD.hash)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)

</details>



This document provides comprehensive instructions for building and testing the BOOM (Berkeley Out-of-Order Machine) processor. It covers local development workflows, available configurations, test suites, and continuous integration infrastructure. For information about BOOM's architecture and design, see [BOOM Architecture Overview](#2), and for developer-specific information, see [Developer Guide](#4).

## Build Environment Prerequisites

Before building BOOM, you need to set up the necessary environment:

1. **RISC-V Toolchain**: Required for compiling and testing RISC-V programs
2. **Chipyard Dependencies**: BOOM is built within the Chipyard framework
3. **Verilator**: For RTL simulation
4. **SBT or Mill**: Scala build tools

BOOM requires Chisel version 6.5.0 and depends on several RocketChip libraries, as specified in the build files.

Sources: [build.sbt:3-36](), [build.sc:1-36]()

## BOOM Configurations

BOOM provides multiple pre-defined configurations with different performance/area tradeoffs:

| Configuration | Description | Test Suite Coverage |
|---------------|-------------|-------------------|
| SmallBoomConfig | Minimal configuration | Assembly & benchmark tests |
| MediumBoomConfig | Balanced configuration | Assembly & benchmark tests |
| LargeBoomConfig | High-performance configuration | Benchmark tests only |
| MegaBoomConfig | Maximum performance configuration | Benchmark tests only |
| SmallRV32BoomConfig | 32-bit variant | Assembly tests only |
| HwachaLargeBoomConfig | With vector acceleration | Vector tests only |

Sources: [.circleci/defaults.sh:136-148](), [.circleci/run-tests.sh:31-60]()

## Building BOOM

### Using SBT

BOOM can be built using SBT (Scala Build Tool), which is configured in `build.sbt`:

```bash
# At the root of the BOOM repository
sbt compile
```

The build depends on several Chisel and RocketChip libraries that are automatically fetched from Maven repositories.

### Using Mill

Alternatively, BOOM can be built using Mill:

```bash
# At the root of the BOOM repository
mill boom.compile
```

### Building with Chipyard

The recommended way to build and test BOOM is through the Chipyard framework:

```mermaid
flowchart TD
    subgraph "Build Process"
        A["Clone Chipyard"]
        B["Initialize Submodules"]
        C["Setup Toolchain"]
        D["Build BOOM Configuration"]
        E["Run Tests"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

To build a specific BOOM configuration through Chipyard:

```bash
cd sims/verilator
make CONFIG=SmallBoomConfig
```

Sources: [.circleci/do-rtl-build.sh:1-62](), [.circleci/prepare-for-rtl-build.sh:1-44]()

## Testing BOOM

BOOM has comprehensive test infrastructure covering different types of tests:

### 1. RISC-V Tests

These are standard RISC-V ISA tests from the official RISC-V test suite:

```bash
# Run assembly tests
make run-asm-tests-fast

# Run benchmark tests
make run-bmark-tests-fast
```

Different configurations have different test coverage as noted in the configuration table above.

Sources: [.circleci/run-tests.sh:18-29]()

### 2. Csmith Random Tests

BOOM includes support for running Csmith-generated random C programs to stress-test the processor:

```bash
cd util/csmith
./install-csmith.sh
./run-csmith.sh --sim PATH_TO_SIMULATOR --run NUMBER_OF_TESTS
```

These tests are particularly useful for finding bugs in the processor pipeline and memory system.

Sources: [.circleci/build-run-csmith-tests.sh:1-28]()

## Continuous Integration

BOOM uses CircleCI for continuous integration testing. The CI pipeline runs a comprehensive suite of tests for different BOOM configurations.

```mermaid
flowchart TD
    subgraph "CircleCI Workflow"
        ToolchainBuild["Install RISC-V Toolchain"]
        ESPBuild["Install ESP Toolchain (for Hwacha)"]
        PrepEnv["Prepare Build Environment"]
        
        subgraph "Configuration Builds"
            SmallBuild["Build SmallBoomConfig"]
            MediumBuild["Build MediumBoomConfig"]
            LargeBuild["Build LargeBoomConfig"]
            MegaBuild["Build MegaBoomConfig"]
            HwachaBuild["Build HwachaBoomConfig"]
        end
        
        subgraph "Tests"
            RISCVTests["RISC-V ISA Tests"]
            CsmithTests["Csmith Random Tests"]
            VectorTests["Vector Tests (for Hwacha)"]
        end
        
        subgraph "FireSim Integration"
            BuildAFI["Build FPGA Image"]
            PrepareWorkloads["Prepare Workloads"]
            RunWorkloads["Run on FPGA"]
        end
    end
    
    ToolchainBuild --> PrepEnv
    ESPBuild --> PrepEnv
    PrepEnv --> SmallBuild & MediumBuild & LargeBuild & MegaBuild
    ESPBuild --> HwachaBuild
    
    SmallBuild & MediumBuild --> RISCVTests & CsmithTests
    LargeBuild & MegaBuild --> RISCVTests & CsmithTests
    HwachaBuild --> VectorTests
    
    LargeBuild --> BuildAFI
    BuildAFI --> PrepareWorkloads
    PrepareWorkloads --> RunWorkloads
    
    style ToolchainBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ESPBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PrepEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SmallBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MediumBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LargeBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MegaBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style HwachaBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RISCVTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CsmithTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style VectorTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style BuildAFI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PrepareWorkloads fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunWorkloads fill:#f5f5f5,stroke:#333,stroke-width:1px
```

The CI workflow includes:

1. **Toolchain Installation**: Installing the required RISC-V and ESP (for Hwacha) toolchains
2. **Build Environment Preparation**: Setting up the Chipyard dependencies
3. **Configuration Builds**: Building different BOOM configurations
4. **Test Execution**: Running RISC-V tests and Csmith random tests
5. **FireSim Integration**: For larger configurations, testing on FPGA

Sources: [.circleci/config.yml:489-580]()

### FireSim Integration

For more extensive testing and performance evaluation, BOOM can be run on FPGAs using FireSim:

```mermaid
flowchart LR
    subgraph "BOOM Repository"
        BoomCore["BOOM Core"]
    end
    
    subgraph "CI Process"
        BuildAFI["Build FPGA Image (AFI)"]
        CreateWorkload["Create Workload"]
        LaunchFarm["Launch FPGA Farm"]
        RunSimulation["Run Simulation"]
        CollectResults["Collect Results"]
    end
    
    BoomCore --> BuildAFI
    BuildAFI --> CreateWorkload
    CreateWorkload --> LaunchFarm
    LaunchFarm --> RunSimulation
    RunSimulation --> CollectResults
    
    style BoomCore fill:#f5f5f5,stroke:#333,stroke-width:1px
    style BuildAFI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CreateWorkload fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LaunchFarm fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunSimulation fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CollectResults fill:#f5f5f5,stroke:#333,stroke-width:1px
```

FireSim allows running larger workloads including:
- Linux distributions (Buildroot, Fedora)
- CoreMark benchmarks
- SPEC CPU benchmarks

For more details on FireSim integration, see [FireSim Integration](#3.2).

Sources: [.circleci/config.yml:582-641]()

## Troubleshooting Common Issues

### Build Issues

1. **Missing Dependencies**: Ensure all dependencies are installed by following the Chipyard setup
2. **Version Mismatches**: BOOM requires specific versions of Chisel (6.5.0) and Rocket-Chip libraries
3. **Memory Issues**: Building large configurations may require more memory, adjust Java memory settings if needed

### Test Failures

1. **Test Environment**: Ensure RISCV environment variables are set correctly
2. **Simulator Issues**: Verilator version compatibility issues may arise, BOOM is tested with Verilator 4.034
3. **Path Issues**: Ensure the simulator path is correctly specified for test scripts

Sources: [.circleci/defaults.sh:104]()

## Performance Evaluation

BOOM can be evaluated using various benchmark suites:

| Benchmark | Configuration | Description |
|-----------|--------------|-------------|
| CoreMark | LargeBoomConfig | Industry-standard CPU benchmark |
| SPEC17 IntSpeed | LargeBoomConfig | Compute-intensive integer benchmarks |
| Linux Boot | LargeBoomConfig | Full system emulation with Linux |

These benchmarks are typically run on FPGA using FireSim for better performance and can be used to compare different BOOM configurations or track performance improvements across versions.

Sources: [.circleci/config.yml:432-444]()

This page covers the essentials of building and testing BOOM. For detailed architectural information, refer to [BOOM Architecture Overview](#2), and for information about BOOM's CI/CD infrastructure, see [CI/CD Infrastructure](#3.1).

---

