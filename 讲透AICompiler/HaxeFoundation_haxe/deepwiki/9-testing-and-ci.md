<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 9 Testing and CI · fetched 2026-11-17 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [Makefile.win](Makefile.win)
- [extra/choco/haxe.nuspec](extra/choco/haxe.nuspec)
- [extra/installer.nsi](extra/installer.nsi)
- [extra/mac-installer/scripts/haxe-postinstall.sh](extra/mac-installer/scripts/haxe-postinstall.sh)
- [extra/mac-installer/scripts/haxe-preinstall.sh](extra/mac-installer/scripts/haxe-preinstall.sh)
- [extra/mac-installer/scripts/install.sh](extra/mac-installer/scripts/install.sh)
- [extra/mac-installer/scripts/neko-postinstall.sh](extra/mac-installer/scripts/neko-postinstall.sh)
- [extra/mac-installer/scripts/neko-preinstall.sh](extra/mac-installer/scripts/neko-preinstall.sh)
- [tests/RunCi.hx](tests/RunCi.hx)
- [tests/runci/Config.hx](tests/runci/Config.hx)
- [tests/runci/Deployment.hx](tests/runci/Deployment.hx)
- [tests/runci/Linux.hx](tests/runci/Linux.hx)
- [tests/runci/System.hx](tests/runci/System.hx)
- [tests/runci/targets/Cpp.hx](tests/runci/targets/Cpp.hx)
- [tests/runci/targets/Flash.hx](tests/runci/targets/Flash.hx)
- [tests/runci/targets/Hl.hx](tests/runci/targets/Hl.hx)
- [tests/runci/targets/Js.hx](tests/runci/targets/Js.hx)
- [tests/runci/targets/Jvm.hx](tests/runci/targets/Jvm.hx)
- [tests/runci/targets/Lua.hx](tests/runci/targets/Lua.hx)
- [tests/runci/targets/Macro.hx](tests/runci/targets/Macro.hx)
- [tests/runci/targets/Neko.hx](tests/runci/targets/Neko.hx)
- [tests/runci/targets/Php.hx](tests/runci/targets/Php.hx)
- [tests/runci/targets/Python.hx](tests/runci/targets/Python.hx)
- [tests/unit/compile-lua.hxml](tests/unit/compile-lua.hxml)
- [tests/unit/src/RunSauceLabs.hx](tests/unit/src/RunSauceLabs.hx)
- [tests/unit/src/unit/Test.hx](tests/unit/src/unit/Test.hx)
- [tests/unit/src/unit/TestNaN.hx](tests/unit/src/unit/TestNaN.hx)

</details>



The Haxe compiler repository employs a multi-layered testing infrastructure designed to ensure cross-platform consistency and prevent regressions across its numerous compilation targets. The system combines traditional unit testing with a robust Continuous Integration (CI) pipeline that orchestrates complex environments for various operating systems and runtimes.

## System Architecture

The testing ecosystem bridges the OCaml-based compiler with the Haxe-based test suites and external runtime environments.

### Testing Infrastructure Overview
The following diagram illustrates the relationship between the build system, the CI runner, and the target-specific test execution.

```mermaid
graph TD
    subgraph "Build Phase"
        M["Makefile"] -- "dune build" --> H["haxe.exe"]
        M -- "haxelib_unix/win" --> HLB["haxelib.exe"]
    end

    subgraph "CI Orchestration (RunCi.hx)"
        RC["RunCi::main()"] --> ST["runci.System"]
        RC --> CFG["runci.Config"]
        RC --> TR["runci.targets.*"]
    end

    subgraph "Target Execution"
        TR -- "haxe compile-lua.hxml" --> LUA["Lua Runtime"]
        TR -- "haxe compile-cpp.hxml" --> CPP["C++ / hxcpp"]
        TR -- "haxe compile-hl.hxml" --> HL["HashLink"]
        TR -- "haxe --interp" --> EV["Eval (Macro)"]
    end

    H -.-> TR
    HLB -.-> TR
```
**Sources:** [tests/RunCi.hx:11-91](), [Makefile:68-70](), [tests/runci/targets/Lua.hx:150-165]()

## CI/CD Pipeline

The Haxe CI/CD pipeline is primarily hosted on GitHub Actions. It handles the automated building of compiler binaries for Windows, Linux (x86 and ARM64), and macOS, followed by the execution of a massive test matrix.

*   **Build Jobs**: The pipeline compiles the OCaml source using `dune` and `make` across different platforms [Makefile:68-70](). Build jobs include `windows64-build` [.github/workflows/main.yml:16-61]() and `linux-build` [.github/workflows/main.yml:63-129](), which utilize `Makefile.win` [Makefile.win:1-116]() and the standard `Makefile` [Makefile:1-210]() respectively.
*   **Test Matrix**: Tests are split by target (e.g., `js`, `cpp`, `hl`, `jvm`, `lua`) and executed in parallel jobs [.github/workflows/main.yml:156-160]().
*   **RunCi Framework**: A custom Haxe-based tool located in `tests/RunCi.hx` acts as the entry point for CI logic. It detects the environment via `runci.System` [tests/runci/System.hx](), installs dependencies, and dispatches tests to target-specific modules in `runci.targets.*` [tests/RunCi.hx:56-81]().
*   **Artifact Management**: Successful builds generate binaries (e.g., `haxe_bin.tar.gz` or `haxe_bin.zip`) that are uploaded as GitHub artifacts [.github/workflows/main.yml:56-61](), [.github/workflows/main.yml:124-129]() and eventually deployed to S3 via `runci.Deployment.deploy()` [tests/RunCi.hx:90]().

For details, see [CI/CD Pipeline](#9.1).

**Sources:** [.github/workflows/main.yml:15-160](), [tests/RunCi.hx:10-92](), [Makefile:1-210](), [Makefile.win:1-116]()

## Unit and System Tests

Haxe utilizes several specialized test suites to verify different aspects of the compiler's behavior.

### Test Categories
| Suite Type | Description | Code Location |
| :--- | :--- | :--- |
| **Unit Tests** | Core language feature tests using the `utest` library. | `tests/unit/` |
| **System Tests** | Tests for `sys` APIs (File I/O, Sockets, Processes). | `tests/sys/` |
| **Optimization** | Verifies that the compiler correctly applies optimizations. | `tests/optimization/` |
| **Null Safety** | Validates the `@:nullSafety` metadata behavior. | `tests/nullsafety/` |
| **Display/IDE** | Tests JSON-RPC services and completion. | `tests/display/` |
| **Eval/Macro** | Tests the macro interpreter and `eval` target. | `tests/RunCi.hx:57-58]() |

### Target-Specific Runners
Each target has a dedicated runner module in `tests/runci/targets/` that manages its specific requirements:
*   **Lua**: Uses `hererocks` to manage multiple Lua versions (5.1-5.5) and JIT [tests/runci/targets/Lua.hx:93-106](). It handles dependencies like `luasocket` and `luasec` [tests/runci/targets/Lua.hx:136-137]().
*   **HashLink**: Manages the compilation of the HashLink runtime from source [tests/runci/targets/Hl.hx:41-78]() and testing both JIT and C-transpilation (HLC) modes [tests/runci/targets/Hl.hx:125-137]().
*   **C++**: Interfaces with `hxcpp` to compile and run native binaries [tests/runci/targets/Cpp.hx:78-81](), including support for `cppia` script testing [tests/runci/targets/Cpp.hx:105-116]().
*   **PHP**: Ensures `php-mbstring` and `php-sqlite3` are available [tests/runci/targets/Php.hx:45-70]() and tests with optional namespace prefixes [tests/runci/targets/Php.hx:80-84]().

For details, see [Unit and System Tests](#9.2).

**Sources:** [tests/unit/src/unit/Test.hx:13-77](), [tests/runci/targets/Lua.hx:8-167](), [tests/runci/targets/Hl.hx:10-195](), [tests/runci/targets/Cpp.hx:7-117](), [tests/runci/targets/Php.hx:8-102]()

## Code Entity Mapping

This diagram maps high-level testing concepts to specific files and classes in the repository.

```mermaid
classDiagram
    class RunCi {
        <<Haxe Class>>
        +main()
        +parseTargetArg()
    }
    class TestTarget {
        <<Enum>>
        Macro
        Js
        Cpp
        Php
        Lua
    }
    class TargetModule {
        <<runci.targets.*>>
        +getDependencies()
        +run()
    }
    class UTestFramework {
        <<utest.ITest>>
        +eq(v1, v2)
        +feq(f1, f2)
        +aeq(expected, actual)
    }

    RunCi --> TestTarget : selects
    RunCi --> TargetModule : invokes
    TargetModule ..> UTestFramework : executes suite
```
**Sources:** [tests/RunCi.hx:10-27](), [tests/runci/targets/Lua.hx:89-166](), [tests/unit/src/unit/Test.hx:13-28]()

---

**Next Steps:**
*   Learn about the [CI/CD Pipeline](#9.1) implementation details.
*   Explore the [Unit and System Tests](#9.2) structure and writing new tests.

---

