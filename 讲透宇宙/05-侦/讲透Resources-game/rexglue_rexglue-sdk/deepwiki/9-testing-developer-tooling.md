<!-- source: DeepWiki mcp.deepwiki.com · repo rexglue/rexglue-sdk · page 9 Testing & Developer Tooling · fetched 2026-11-16 -->

# Testing & Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [cmake/ppc_test_pipeline.cmake](cmake/ppc_test_pipeline.cmake)
- [include/rex/graphics/pipeline/render_target/cache.h](include/rex/graphics/pipeline/render_target/cache.h)
- [include/rex/graphics/util/draw.h](include/rex/graphics/util/draw.h)
- [resources/templates/test/ppc_test_cases_cpp.inja](resources/templates/test/ppc_test_cases_cpp.inja)
- [scripts/PSReX/PSReX.psd1](scripts/PSReX/PSReX.psd1)
- [scripts/PSReX/Public/Get-ReXClangFormat.ps1](scripts/PSReX/Public/Get-ReXClangFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXFormat.ps1](scripts/PSReX/Public/Invoke-ReXFormat.ps1)
- [scripts/PSReX/Public/Invoke-ReXSetup.ps1](scripts/PSReX/Public/Invoke-ReXSetup.ps1)
- [scripts/git/hook-pre-commit.ps1](scripts/git/hook-pre-commit.ps1)
- [scripts/requirements-dev.txt](scripts/requirements-dev.txt)
- [src/codegen/CMakeLists.txt](src/codegen/CMakeLists.txt)
- [src/rexglue/commands/test_recompiler.cpp](src/rexglue/commands/test_recompiler.cpp)
- [src/system/CMakeLists.txt](src/system/CMakeLists.txt)
- [tests/ppc/CMakeLists.txt](tests/ppc/CMakeLists.txt)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/system/achievement_manager_test.cpp](tests/unit/system/achievement_manager_test.cpp)

</details>



The ReXGlue SDK includes a comprehensive testing infrastructure designed to validate the correctness of the static recompilation pipeline and the underlying hardware emulation. This infrastructure ranges from low-level PowerPC (PPC) instruction validation to high-level unit tests for core subsystems. Additionally, the SDK provides a suite of developer scripts and tools to streamline project setup, binary analysis, and build management.

## Test Infrastructure

The testing architecture is split into two primary categories: the PPC Instruction Test Suite and standard C++ Unit Tests. Both utilize the [Catch2](https://github.com/catchorg/Catch2) framework for test discovery and execution [tests/unit/CMakeLists.txt:35-39]().

### PPC Instruction Test Suite
The PPC instruction test suite validates that the recompiler correctly translates PowerPC assembly into functional C++ code. It uses a custom pipeline to assemble raw `.s` files into binaries, recompile them using the SDK, and then run them against expected register and memory states.

*   **Assembly Test Cases:** Located in `tests/ppc/asm/`, containing numerous individual instruction test files [tests/ppc/CMakeLists.txt:16-24]().
*   **Recompilation Pipeline:** Managed by `ppc_test_pipeline.cmake`, which coordinates the assembly and linking of test cases [tests/ppc/CMakeLists.txt:4-5]().
*   **Test Generation:** The `rexglue recompile-tests` command parses assembly files for `REGISTER_IN`, `MEMORY_IN`, and corresponding `OUTPUT` directives to generate Catch2 test cases [src/rexglue/commands/test_recompiler.cpp:144-153]()[src/rexglue/commands/test_recompiler.cpp:212-223]().
*   **Execution Environment:** Tests run within a minimal environment to verify instruction side-effects on the `PPCContext` and memory [tests/ppc/CMakeLists.txt:64-69]().

### Unit Tests
Unit tests target individual C++ components of the SDK, such as the memory allocator, kernel object tables, and configuration logic.

*   **Core & System Tests:** Validate fundamental utilities like `fiber_test.cpp`, `filesystem_test.cpp`, and `achievement_manager_test.cpp` [tests/unit/CMakeLists.txt:7-12]()[tests/unit/CMakeLists.txt:15-16]().
*   **Codegen & PPC:** Test the `codegen_writer_test.cpp`, `stack_test.cpp`, and `function_dispatcher_test.cpp` logic [tests/unit/CMakeLists.txt:14-21]().
*   **Catch2 Integration:** Tests are discovered using `catch_discover_tests` and labeled for easy filtering during CI [tests/unit/CMakeLists.txt:71-77]().

For details, see [Test Infrastructure](#9.1).

### Test System Flow
The following diagram illustrates how assembly source files are transformed into executable C++ tests.

**PPC Test Pipeline Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Test Definitions)"
        A["ASM Source (.s)"] -- "REGISTER_IN / MEMORY_IN comments" --> B["TestSpec"]
    end

    subgraph "CodeEntitySpace (Build Pipeline)"
        B --> C["rexglue_recompile-tests"]
        A --> D["powerpc-none-elf-as"]
        D --> E["powerpc-none-elf-ld"]
        E --> F[".bin / .map files"]
        F --> C
        C -- "Uses inja templates" --> G["ppc_test_cases.cpp"]
        G -- "Catch2" --> H["ppc_tests.exe"]
    end

    subgraph "RuntimeVerification"
        H --> I["PPCContext"]
        I -- "Validate" --> J["Register/Memory State"]
    end
```
Sources: [tests/ppc/CMakeLists.txt:34-45](), [src/rexglue/commands/test_recompiler.cpp:63-70](), [tests/unit/CMakeLists.txt:35-39]()

---

## Developer Scripts & Tools

The SDK provides several tools to automate the development workflow, primarily centered around the `PSReX` PowerShell module, code formatting, and CI/CD linting.

### PSReX PowerShell Module
`PSReX` is the primary interface for managing the SDK environment. It wraps complex CMake and CLI commands into simple PowerShell functions [scripts/PSReX/PSReX.psd1:8-17]():
*   `Invoke-ReXSetup`: Configures the build environment and dependencies.
*   `Invoke-ReXBuild`: Compiles the SDK and project targets.
*   `Invoke-ReXTest`: Executes the unit and instruction test suites.
*   `Invoke-ReXFormat`: Formats C/C++ source files using `clang-format` [scripts/PSReX/Public/Invoke-ReXFormat.ps1:10-21]().
*   `Invoke-ReXLint`: Runs static analysis and formatting checks.

### CI/CD and Linting
The SDK maintains high code quality through automated checks in GitHub Actions.
*   **Format Check:** Uses `clang-format` to verify that all code in `include`, `src`, and `tests` adheres to the project style guide [.github/workflows/lint.yaml:24-29]().
*   **Dependency Pins:** A specialized script `check_vulkan_stack.py` ensures Vulkan-related dependencies remain consistent [.github/workflows/lint.yaml:30-31]().
*   **Script Testing:** Python-based developer scripts are themselves tested using `pytest` [.github/workflows/lint.yaml:33-34]().

### IDA Pro Integration
To facilitate binary analysis, the SDK includes scripts to bridge the gap between IDA Pro and the ReXGlue configuration format.
*   **`export_named_funcs.py`**: An IDA script that scans the database for named functions and exports them to a project's TOML configuration file.

### Bundled Toolchain
The SDK relies on a `powerpc-none-elf` binutils toolchain (assembler, linker, nm) to ensure consistent test compilation across different developer environments without requiring manual toolchain installation [tests/ppc/CMakeLists.txt:34-45]().

For details, see [Developer Scripts & Tools](#9.2).

### Developer Tooling Overview
The following diagram shows the relationship between external analysis tools and the SDK configuration.

**Analysis to Codegen Tooling**
```mermaid
graph LR
    subgraph "ExternalAnalysis"
        IDA["IDA Pro (IDB)"] -- "export_named_funcs.py" --> TOML["RecompilerConfig (.toml)"]
    end

    subgraph "SDKTooling"
        TOML -- "rexglue codegen" --> CPP["ProjectRecompiler"]
        PS["PSReX Module"] -- "Invoke-ReXBuild" --> CPP
        PS -- "Invoke-ReXTest" --> TESTS["unit_tests"]
    end

    subgraph "Toolchain"
        BIN["binutils (powerpc-none-elf-*)"] -- "Assemble/Link" --> PPC_BIN[".bin / .map"]
    end

    PPC_BIN -- "Input for Validation" --> TESTS
```
Sources: [src/codegen/CMakeLists.txt:28-31](), [tests/ppc/CMakeLists.txt:34-45](), [tests/unit/CMakeLists.txt:3-22]()

## Summary Table of Tools

| Category | Tool/Script | Purpose |
| :--- | :--- | :--- |
| **Testing** | `ppc_tests` | Validates PPC -> C++ instruction translation [tests/ppc/CMakeLists.txt:47-50](). |
| **Testing** | `unit_tests` | Validates core SDK C++ logic [tests/unit/CMakeLists.txt:3-22](). |
| **CLI** | `rexglue` | The main driver for recompilation and test generation [src/rexglue/commands/test_recompiler.cpp:38-40](). |
| **Templates** | `Inja` | Logic-less templating used for C++ code generation [src/codegen/CMakeLists.txt:53-57](). |
| **Workflow** | `PSReX` | PowerShell module for setup, build, and test automation [scripts/PSReX/PSReX.psd1:8-17](). |
| **Toolchain** | `binutils` | Bundled PPC cross-assembler and linker for test suite generation. |

Sources: [tests/ppc/CMakeLists.txt:1-110](), [tests/unit/CMakeLists.txt:1-77](), [src/codegen/CMakeLists.txt:1-117](), [scripts/PSReX/PSReX.psd1:1-29]()

---

