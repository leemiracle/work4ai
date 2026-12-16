<!-- source: DeepWiki mcp.deepwiki.com · repo shader-slang/slang · page 7 Testing & Build Infrastructure · fetched 2026-11-19 -->

# Testing & Build Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/cmake-options-matrix.json](.github/cmake-options-matrix.json)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [cmake/CompilerFlags.cmake](cmake/CompilerFlags.cmake)
- [cmake/SlangTarget.cmake](cmake/SlangTarget.cmake)
- [docs/building.md](docs/building.md)
- [external/CMakeLists.txt](external/CMakeLists.txt)
- [source/compiler-core/slang-test-server-protocol.cpp](source/compiler-core/slang-test-server-protocol.cpp)
- [source/compiler-core/slang-test-server-protocol.h](source/compiler-core/slang-test-server-protocol.h)
- [source/core/slang-http.cpp](source/core/slang-http.cpp)
- [source/core/slang-http.h](source/core/slang-http.h)
- [source/core/slang-io.cpp](source/core/slang-io.cpp)
- [source/core/slang-io.h](source/core/slang-io.h)
- [source/core/slang-platform.cpp](source/core/slang-platform.cpp)
- [source/core/slang-platform.h](source/core/slang-platform.h)
- [source/core/slang-process-util.cpp](source/core/slang-process-util.cpp)
- [source/core/slang-process-util.h](source/core/slang-process-util.h)
- [source/core/slang-process.h](source/core/slang-process.h)
- [source/core/slang-stream.cpp](source/core/slang-stream.cpp)
- [source/core/slang-stream.h](source/core/slang-stream.h)
- [source/core/slang-text-io.cpp](source/core/slang-text-io.cpp)
- [source/core/unix/slang-unix-process.cpp](source/core/unix/slang-unix-process.cpp)
- [source/core/windows/slang-win-process.cpp](source/core/windows/slang-win-process.cpp)
- [source/slang-glslang/CMakeLists.txt](source/slang-glslang/CMakeLists.txt)
- [source/slang/CMakeLists.txt](source/slang/CMakeLists.txt)
- [source/slang/slang-mimalloc.cpp](source/slang/slang-mimalloc.cpp)
- [tests/spvdb/CMakeLists.txt](tests/spvdb/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/slang-test/options.cpp](tools/slang-test/options.cpp)
- [tools/slang-test/options.h](tools/slang-test/options.h)
- [tools/slang-test/slang-test-main.cpp](tools/slang-test/slang-test-main.cpp)
- [tools/slang-test/test-context.cpp](tools/slang-test/test-context.cpp)
- [tools/slang-test/test-context.h](tools/slang-test/test-context.h)
- [tools/slang-test/test-reporter.cpp](tools/slang-test/test-reporter.cpp)
- [tools/slang-test/test-reporter.h](tools/slang-test/test-reporter.h)
- [tools/slang-unit-test/unit-test-io.cpp](tools/slang-unit-test/unit-test-io.cpp)
- [tools/slang-unit-test/unit-test-process.cpp](tools/slang-unit-test/unit-test-process.cpp)
- [tools/slang-unit-test/unit-test-stdin-compile.cpp](tools/slang-unit-test/unit-test-stdin-compile.cpp)
- [tools/slang-unit-test/unit-test-test-server-loss.cpp](tools/slang-unit-test/unit-test-test-server-loss.cpp)
- [tools/slang-unit-test/unit-test-unclosable-shared-library.cpp](tools/slang-unit-test/unit-test-unclosable-shared-library.cpp)
- [tools/test-process/test-process-main.cpp](tools/test-process/test-process-main.cpp)
- [tools/test-server/test-server-main.cpp](tools/test-server/test-server-main.cpp)
- [tools/unit-test/slang-unit-test.cpp](tools/unit-test/slang-unit-test.cpp)
- [tools/unit-test/slang-unit-test.h](tools/unit-test/slang-unit-test.h)

</details>



## Purpose and Scope

This page maps Slang’s testing and build infrastructure: the `slang-test` runner, graphics-oriented testing, CMake configuration, generated build inputs, dependencies, CI, releases, and measurement tools. The root CMake project sets build options and includes shared build modules; `docs/building.md` documents developer build workflows. For details, follow the child pages below. [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [docs/building.md:1-26]()

Sources: [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [docs/building.md:1-26]()

## Testing and Build at a Glance

The test runner’s entry point includes the option, context, and reporter components, along with render-test support. Its options expose test filtering and execution choices, including API selection, test servers, and output formats. [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

The build side uses CMake presets and the `slang_add_target` helper. CMake also defines generator targets, while `source/slang/CMakeLists.txt` wires generator output into the Slang build. These areas connect local developer workflows to the testing and packaging topics covered by the child pages. [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

### Test concepts mapped to code entities

This diagram connects testing concepts to code names that can be searched in the repository. [tools/slang-test/slang-test-main.cpp:69-168](), [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102]()

```mermaid
flowchart LR
    Discovery["Test discovery"] --> FileTestList["FileTestList"]
    PerTestSettings["Per-test settings"] --> TestOptions["TestOptions"]
    RunnerConfiguration["Runner options"] --> OptionsParse["Options::parse"]
    ExecutionContext["Execution context"] --> TestContext["TestContext"]
    ResultReporting["Result reporting"] --> TestReporter["TestReporter"]
    FileCheck["FileCheck support"] --> FileCheckPrefix["TestOptions::getFileCheckPrefix"]
```

Sources: [tools/slang-test/slang-test-main.cpp:69-168](), [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102]()

### Build concepts mapped to code entities

This diagram links build workflow concepts to CMake configuration and generator entities. The preset file includes `default`, `generators`, and `coverage` configurations; generator targets are registered through `tools/CMakeLists.txt`. [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/CMakeLists.txt:8-57](), [source/slang/CMakeLists.txt:30-55]()

```mermaid
flowchart LR
    ConfigureProject["Project configuration"] --> RootCMake["CMakeLists.txt"]
    DeveloperPreset["Default build preset"] --> DefaultPreset["CMakePresets.json: default"]
    GeneratorBuild["Generator build workflow"] --> GeneratorsPreset["CMakePresets.json: generators"]
    GeneratorTargets["Generator executables"] --> AllGenerators["all-generators"]
    TargetDefinition["Declarative target setup"] --> SlangAddTarget["slang_add_target"]
    GeneratedSources["Generated source outputs"] --> FiddleStamp["SLANG_FIDDLE_STAMP"]
```

Sources: [CMakeLists.txt:1-17](), [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/CMakeLists.txt:8-57](), [cmake/SlangTarget.cmake:6-30](), [source/slang/CMakeLists.txt:30-55]()

## Test Framework Architecture

`slang-test` brings together test options, `TestContext`, and `TestReporter`. Its command-line interface supports test prefixes, categories, API selection, output formats, and execution choices. For discovery, test execution details, FileCheck integration, and failure or skip handling, see [Test Framework Architecture](#7.1). [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:63-130]()

## Render Testing and RHI Tests

The test runner includes `render-test/slang-support.h`, and its options include API selection and RHI device caching controls. The build configuration also has optional graphics and device-related features. For render-test behavior, GPU execution, and RHI unit-test infrastructure, see [Render Testing & RHI Tests](#7.2). [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:80-117](), [CMakeLists.txt:87-136](), [CMakeLists.txt:209-211]()

Sources: [tools/slang-test/slang-test-main.cpp:24-38](), [tools/slang-test/options.cpp:80-117](), [CMakeLists.txt:87-136](), [CMakeLists.txt:209-211]()

## Test Server and Isolation

`slang-test` exposes options for test-server execution, fully isolated test-server execution, and server count. `TestContext` maintains per-thread test requirements and reporters, and initializes thread-indexed state for the configured runner count. For the JSON-RPC protocol, process isolation, and parallel execution details, see [Test Server & Isolation](#7.3). [tools/slang-test/options.cpp:87-101](), [tools/slang-test/test-context.cpp:59-82]()

Sources: [tools/slang-test/options.cpp:87-101](), [tools/slang-test/test-context.cpp:59-82]()

## CMake Build System

The root `CMakeLists.txt` configures the project, includes build modules such as `SlangTarget`, and defines options for features including sanitizers, coverage, and graphics. `CMakePresets.json` provides configurations for common build environments, while `slang_add_target` centralizes target creation. For target definitions, option matrices, and cross-compilation, see [CMake Build System](#7.4). [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [CMakeLists.txt:166-211](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30]()

Sources: [CMakeLists.txt:1-17](), [CMakeLists.txt:64-82](), [CMakeLists.txt:166-211](), [CMakePresets.json:8-19](), [cmake/SlangTarget.cmake:6-30]()

## Build-Time Code Generation

CMake registers generator executables such as `slang-fiddle`, `slang-embed`, and `slang-capability-generator`. The Slang build invokes `slang-fiddle` through a stamp-based custom command and defines a separate capability-generation command. For the bootstrap pipeline and generator inputs and outputs, see [Build-Time Code Generation](#7.5). [tools/CMakeLists.txt:8-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-55](), [source/slang/CMakeLists.txt:103-153]()

Sources: [tools/CMakeLists.txt:8-57](), [tools/CMakeLists.txt:117-137](), [source/slang/CMakeLists.txt:30-55](), [source/slang/CMakeLists.txt:103-153]()

## External Dependencies and Downstream Compilers

The external-dependency CMake configuration includes bundled libraries and supports override paths for selected dependencies. The root build also includes LLVM-related CMake configuration, and `slang-test` initializes downstream compiler support through `TestContext`. For dependency management and compiler integration details, see [External Dependencies & Downstream Compilers](#7.6). [external/CMakeLists.txt:69-123](), [CMakeLists.txt:64-82](), [tools/slang-test/test-context.cpp:207-217]()

Sources: [external/CMakeLists.txt:69-123](), [CMakeLists.txt:64-82](), [tools/slang-test/test-context.cpp:207-217]()

## CI/CD Pipeline

Build presets provide named configurations for development, generator, and coverage builds, while the test runner offers machine-readable output modes including xUnit and xUnit 2. For GitHub Actions workflows, runner configuration, and CI automation, see [CI/CD Pipeline](#7.7). [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/slang-test/options.cpp:121-130]()

Sources: [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [tools/slang-test/options.cpp:121-130]()

## Release Process and Packaging

`docs/building.md` documents a release workflow using CMake, and the build configuration defines install and export behavior through the shared target helper. For release workflows, platform-specific packaging, and licensing compliance, see [Release Process & Packaging](#7.8). [docs/building.md:1-6](), [cmake/SlangTarget.cmake:31-63]()

Sources: [docs/building.md:1-6](), [cmake/SlangTarget.cmake:31-63]()

## Coverage and Performance Benchmarking

The build configuration exposes `SLANG_ENABLE_COVERAGE`, and `CMakePresets.json` includes a `coverage` configure preset. For shader coverage, host coverage tooling, and compile-performance benchmarking, see [Coverage & Performance Benchmarking](#7.9). [CMakeLists.txt:191-196](), [CMakePresets.json:115-121]()

Sources: [CMakeLists.txt:191-196](), [CMakePresets.json:115-121]()

## Child Pages

- [Test Framework Architecture](#7.1) — `slang-test`, test discovery, `TestContext`, execution modes, options, reporting, FileCheck, and test lists.
- [Render Testing & RHI Tests](#7.2) — `render-test`, shader input layouts, GPU execution, graphics unit tests, helpers, and device caching.
- [Test Server & Isolation](#7.3) — JSON-RPC test server, isolated execution, parallel testing, process isolation, and static-linked unit tests.
- [CMake Build System](#7.4) — CMake configuration, targets, `SlangTarget.cmake`, presets, cross-compilation, and option matrices.
- [Build-Time Code Generation](#7.5) — Generator tools, metadata processing, core module embedding, and bootstrap pipeline.
- [External Dependencies & Downstream Compilers](#7.6) — External libraries, dependency fetching, generated SPIR-V tables, and downstream compiler setup.
- [CI/CD Pipeline](#7.7) — GitHub Actions, build matrix, GPU testing, caches, CI monitoring, automation, and formatting checks.
- [Release Process & Packaging](#7.8) — Release workflow, platform builds, signing, notarization, packaging, and licensing compliance.
- [Coverage & Performance Benchmarking](#7.9) — Shader and host coverage tooling, compile-performance benchmarking, and nightly performance workflows.

Sources: [tools/slang-test/options.cpp:63-130](), [tools/slang-test/test-context.cpp:59-102](), [CMakePresets.json:8-19](), [CMakePresets.json:105-121](), [cmake/SlangTarget.cmake:6-30]()

---

