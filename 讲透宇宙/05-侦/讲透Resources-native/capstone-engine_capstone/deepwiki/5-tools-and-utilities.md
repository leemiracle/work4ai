<!-- source: DeepWiki mcp.deepwiki.com · repo capstone-engine/capstone · page 5 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [bindings/python/capstone/__init__.py](bindings/python/capstone/__init__.py)
- [config.mk](config.mk)
- [cs.c](cs.c)
- [cs_priv.h](cs_priv.h)
- [cstool/Makefile](cstool/Makefile)
- [cstool/cstool.c](cstool/cstool.c)
- [cstool/getopt.c](cstool/getopt.c)
- [cstool/getopt.h](cstool/getopt.h)
- [docs/cs_v6_release_guide.md](docs/cs_v6_release_guide.md)
- [include/capstone/capstone.h](include/capstone/capstone.h)
- [make.sh](make.sh)
- [suite/cstest/include/test_mapping.h](suite/cstest/include/test_mapping.h)
- [suite/fuzz/platform.c](suite/fuzz/platform.c)
- [tests/details/cs_common_details.yaml](tests/details/cs_common_details.yaml)

</details>



This page provides an overview of the tools and utilities included with the Capstone Disassembly Engine. These tools serve as practical implementations that demonstrate the capabilities of Capstone and provide convenient ways for users to interact with the engine without writing their own code.

## cstool: Command-Line Disassembler

The `cstool` utility is a versatile command-line application that leverages Capstone's disassembly capabilities. It allows users to quickly disassemble binary code for any supported architecture through a simple interface. The tool is built using the standard Capstone build system and is enabled by default in the top-level build [CMakeLists.txt:76]().

```mermaid
flowchart TD
    A["User Input"] --> B["cstool.c:main()"]
    B --> C{"Arch Selection"}
    C --> D["cs_disasm()"]
    D --> E["Output Assembly"]
    
    subgraph "Options"
        F["-d: CS_OPT_DETAIL"]
        G["-r: Real Instructions"]
        H["-a: CS_OPT_SYNTAX_CS_REG_ALIAS"]
        I["-s: CS_OPT_SKIPDATA"]
        J["-u: CS_OPT_UNSIGNED"]
    end
    
    subgraph "Architecture Options"
        L["+att: CS_OPT_SYNTAX_ATT"]
        M["+intel: CS_OPT_SYNTAX_INTEL"]
        N["+masm: CS_OPT_SYNTAX_MASM"]
        O["+noregname: CS_OPT_SYNTAX_NOREGNAME"]
        P["+thumb: CS_MODE_THUMB"]
    end
    
    F --> B
    G --> B
    H --> B
    I --> B
    J --> B
    
    L --> B
    M --> B
    N --> B
    O --> B
    P --> B
```
Sources: [cstool/cstool.c:18-242](), [cstool/cstool.c:509-786]().

### Command-Line Interface

The `cstool` utility follows this syntax pattern:

```bash
cstool [-d|-a|-r|-s|-u|-v] <arch+opts> <assembly-hexstring> [start-address]
```

Where:
- `-d`: Show detailed information of instructions.
- `-r`: Show detailed information of real instructions (even for aliases).
- `-a`: Print Capstone register alias (e.g., `r9` as `sb` on ARM).
- `-s`: Decode in `SKIPDATA` mode to handle unrecognized bytes [include/capstone/capstone.h:237]().
- `-u`: Show immediates as unsigned values [include/capstone/capstone.h:240]().
- `-v`: Show version & Capstone core build info.

Sources: [cstool/cstool.c:337-375]().

### Architecture Specification

The `<arch+opts>` parameter specifies the target architecture and additional modes defined in `cs_arch` and `cs_mode`.

| Architecture | Description | Code Symbol |
|--------------|-------------|-------------|
| `arm` | ARM architecture | `CS_ARCH_ARM` |
| `aarch64` | 64-bit ARM | `CS_ARCH_AARCH64` |
| `x86` | x86 (16, 32, 64) | `CS_ARCH_X86` |
| `riscv` | RISC-V | `CS_ARCH_RISCV` |
| `ppc` | PowerPC | `CS_ARCH_PPC` |

Modes can be appended using `+`, such as `arm+thumb` (`CS_MODE_THUMB`) or `x64+intel` (`CS_OPT_SYNTAX_INTEL`).

Sources: [cstool/cstool.c:249-335](), [include/capstone/capstone.h:93-127]().

For details, see [cstool](#5.1).

## Test Suite

The Capstone project includes a comprehensive test suite that verifies the correctness of the disassembly engine across all supported architectures. The core of the modern testing infrastructure is `cstest`, a YAML-driven framework.

### cstest Framework
The `cstest` utility processes YAML files containing hex strings and expected disassembly results. It maps human-readable architecture names to `cs_arch` values using internal mapping tables [suite/cstest/include/test_mapping.h:18-66]().

```mermaid
flowchart LR
    YAML["YAML Test Case"] --> Runner["cstest runner"]
    Runner --> Engine["Capstone Engine"]
    Engine --> Output["cs_insn results"]
    Output --> Comp["Comparator"]
    Comp --> Result["Pass/Fail"]

    subgraph "Mapping Space"
        M1["test_arch_map"]
        M2["test_mode_map"]
    end
    M1 -.-> Runner
    M2 -.-> Runner
```
Sources: [suite/cstest/include/test_mapping.h:18-160]().

### Regression and Unit Tests
Capstone maintains several types of tests:
- **MC-level tests**: Regression tests derived from LLVM's Machine Code tests.
- **Issue tests**: Specific tests targeting bugs reported in the GitHub tracker.
- **Unit tests**: Direct tests for internal components like `SStream` or `Mapping`.
- **Fuzzing**: Infrastructure for continuous testing via OSS-Fuzz [suite/fuzz/platform.c:5-40]().

For details, see [Test Suite](#5.2).

## Fuzzing Infrastructure

Capstone utilizes fuzzing to ensure robustness against malformed input. The fuzzing entry point typically targets the `cs_disasm` function, feeding it mutated byte streams to identify potential crashes or hangs.

- **OSS-Fuzz**: Integration with Google's OSS-Fuzz project.
- **Local Fuzzing**: Scripts in `suite/fuzz/` allow developers to run fuzzing locally using `AFL++` or `libFuzzer`.

Sources: [suite/fuzz/platform.c:5-40](), [Makefile:640-660]().

## Build System Integration

The tools are integrated into both the `Makefile` and `CMakeLists.txt`.
- In the `Makefile`, `cstool` is built by the `all` target if the required dependencies are met [cstool/Makefile:29-37]().
- In `CMake`, the `CAPSTONE_BUILD_CSTOOL` option controls whether the utility is compiled [CMakeLists.txt:76]().

Sources: [Makefile:1-100](), [CMakeLists.txt:70-85]().

---

