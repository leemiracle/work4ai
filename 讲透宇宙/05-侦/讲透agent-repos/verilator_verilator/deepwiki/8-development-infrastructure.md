<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 8 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/issue.md](.github/ISSUE_TEMPLATE/issue.md)
- [.github/ISSUE_TEMPLATE/questions.md](.github/ISSUE_TEMPLATE/questions.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/actions/setup-venv/action.yml](.github/actions/setup-venv/action.yml)
- [.github/actions/update-pr-label/action.yml](.github/actions/update-pr-label/action.yml)
- [.github/actions/upload-pr-notification/action.yml](.github/actions/upload-pr-notification/action.yml)
- [.github/labels.toml](.github/labels.toml)
- [.github/workflows/contributor.yml](.github/workflows/contributor.yml)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/format.yml](.github/workflows/format.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/pr-automation.yml](.github/workflows/pr-automation.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [.github/workflows/reusable-build.yml](.github/workflows/reusable-build.yml)
- [.github/workflows/reusable-lint-py.yml](.github/workflows/reusable-lint-py.yml)
- [.github/workflows/reusable-rtlmeter-run.yml](.github/workflows/reusable-rtlmeter-run.yml)
- [.github/workflows/reusable-test.yml](.github/workflows/reusable-test.yml)
- [.github/workflows/rtlmeter.yml](.github/workflows/rtlmeter.yml)
- [AGENTS.md](AGENTS.md)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile.in](Makefile.in)
- [bin/verilator](bin/verilator)
- [ci/ci-coverage-report.bash](ci/ci-coverage-report.bash)
- [ci/ci-pages-notify.bash](ci/ci-pages-notify.bash)
- [ci/ci-pages.bash](ci/ci-pages.bash)
- [ci/ci-rtlmeter-cases.py](ci/ci-rtlmeter-cases.py)
- [ci/ci-rtlmeter-report.bash](ci/ci-rtlmeter-report.bash)
- [ci/ci-rtlmeter-report.py](ci/ci-rtlmeter-report.py)
- [configure.ac](configure.ac)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/CONTRIBUTING.rst](docs/CONTRIBUTING.rst)
- [docs/guide/exe_verilator.rst](docs/guide/exe_verilator.rst)
- [docs/guide/install-cmake.rst](docs/guide/install-cmake.rst)
- [docs/guide/warnings.rst](docs/guide/warnings.rst)
- [include/AGENTS.md](include/AGENTS.md)
- [include/verilated.mk.in](include/verilated.mk.in)
- [nodist/fuzzer/actual_fail](nodist/fuzzer/actual_fail)
- [nodist/fuzzer/generate_dictionary](nodist/fuzzer/generate_dictionary)
- [python-dev-requirements.txt](python-dev-requirements.txt)
- [src/AGENTS.md](src/AGENTS.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Makefile.in](src/Makefile.in)
- [src/Makefile_obj.in](src/Makefile_obj.in)
- [src/V3EmitMk.cpp](src/V3EmitMk.cpp)
- [src/V3Error.cpp](src/V3Error.cpp)
- [src/V3Error.h](src/V3Error.h)
- [src/V3FileLine.cpp](src/V3FileLine.cpp)
- [src/V3FileLine.h](src/V3FileLine.h)
- [src/V3Global.cpp](src/V3Global.cpp)
- [src/V3Global.h](src/V3Global.h)
- [src/V3Options.cpp](src/V3Options.cpp)
- [src/V3Options.h](src/V3Options.h)
- [src/Verilator.cpp](src/Verilator.cpp)
- [src/config_package.h.in](src/config_package.h.in)
- [src/config_rev](src/config_rev)
- [test_regress/AGENTS.md](test_regress/AGENTS.md)
- [test_regress/Makefile_obj](test_regress/Makefile_obj)
- [test_regress/t/t_concat_string.py](test_regress/t/t_concat_string.py)
- [test_regress/t/t_const_number_unsized_parse.py](test_regress/t/t_const_number_unsized_parse.py)
- [test_regress/t/t_flag_make_cmake_pch.py](test_regress/t/t_flag_make_cmake_pch.py)

</details>



This section covers the development infrastructure for building, testing, verifying, and maintaining Verilator. It spans user-facing build integrations ([Build System Integration](#8.1), [CMake Integration](#8.2)), developer testing frameworks ([Testing Framework](#8.3)), CI/CD automation pipelines ([CI/CD Pipeline](#8.4)), and companion tools and documentation generators ([Auxiliary Tools and Documentation](#8.5)).

As a parent page, this overview provides high-level architectural relationships. For comprehensive documentation on each topic, refer to the respective child pages.

```mermaid
graph TB
    DevInfra["Development Infrastructure<br/>bin/verilator configure.ac"]
    BuildSys["Build System Integration<br/>Makefile.in verilated.mk.in"]
    CMakeSys["CMake Integration<br/>CMakeLists.txt verilator-config.cmake.in"]
    TestFramework["Testing Framework<br/>test_regress/driver.py"]
    CICDPipeline["CI/CD Pipeline<br/>.github/workflows/*.yml"]
    AuxTools["Auxiliary Tools & Docs<br/>verilator_coverage docs/"]

    DevInfra --> BuildSys
    DevInfra --> CMakeSys
    DevInfra --> TestFramework
    DevInfra --> CICDPipeline
    DevInfra --> AuxTools
```
Sources: [bin/verilator:1-43](), [configure.ac:1-21](), [Makefile.in:1-121](), [CMakeLists.txt:1-212]()

---

## 8.1 Build System Integration

Verilator compiles Verilog code into C++ source files (`Vtop.h`, `Vtop.cpp`) and generates support artifacts such as `Vtop.mk`. Users integrate Verilator into traditional Make-based build environments by invoking the wrapper script `bin/verilator` with parameters like `-cc --exe --build` [bin/verilator:1-60](). The build process utilizes `include/verilated.mk` to orchestrate C++ compiler flags, source file splits (slow vs. fast code paths), and final executable linking.

For details, see [Build System Integration](#8.1).

```mermaid
graph TB
    UserMakefile["User Makefile<br/>examples/make_hello_c/Makefile"]
    VerilatorWrapper["Verilator Script<br/>bin/verilator"]
    VerilatedMk["Generated Make File<br/>include/verilated.mk"]
    Compiler["C++ Toolchain<br/>g++ / clang++"]
    Executable["Simulation Binary<br/>Vtop"]

    UserMakefile --> VerilatorWrapper
    VerilatorWrapper --> VerilatedMk
    VerilatedMk --> Compiler
    Compiler --> Executable
```
Sources: [bin/verilator:1-60](), [src/V3Options.cpp:65-109]()

---

## 8.2 CMake Integration

For modern C++ projects, Verilator provides native CMake support configured via `CMakeLists.txt` and exported through `verilator-config.cmake.in`. Projects can locate the compiler toolchain using `find_package(verilator)` and invoke the core `verilate()` macro to automatically parse Verilog sources, generate intermediate C++ models, parse JSON build manifests, and construct target libraries or executables.

For details, see [CMake Integration](#8.2).

```mermaid
graph TB
    CMakeUser["User CMake Project<br/>CMakeLists.txt"]
    FindVerilator["CMake Package Finder<br/>verilator-config.cmake"]
    VerilateMacro["Verilate Function<br/>verilate()"]
    JsonManifest["JSON Build Manifest<br/>*.tree.json"]

    CMakeUser --> FindVerilator
    FindVerilator --> VerilateMacro
    VerilateMacro --> JsonManifest
```
Sources: [CMakeLists.txt:1-212]()

---

## 8.3 Testing Framework

Verilator's regression testing suite is managed by `test_regress/driver.py`, a Python-based test orchestrator. It handles test discovery under `test_regress/t/`, scenario partitioning via hashsets (`--hashset`), parallel worker distribution using internal forking mechanisms, and status reporting. It ensures that compiler passes, lint rules, and runtime execution behaviors maintain correctness across single-threaded (`--vlt`), multi-threaded (`--vltmt`), and distributed scenarios.

For details, see [Testing Framework](#8.3).

```mermaid
graph TB
    DriverScript["Test Orchestrator<br/>test_regress/driver.py"]
    TestRunner["VlTest Execution Engine<br/>test_regress/t/"]
    ScenarioManager["Scenario & Hashset Filter<br/>--hashset=0/4"]
    ResultCollector["Status & Coverage Reporting<br/>obj_coverage/"]

    DriverScript --> TestRunner
    TestRunner --> ScenarioManager
    ScenarioManager --> ResultCollector
```
Sources: [python-dev-requirements.txt:1-35]()

---

## 8.4 CI/CD Pipeline

Continuous integration and delivery are implemented using GitHub Actions workflows located under `.github/workflows/`. These pipelines manage multi-platform build matrices (Linux, macOS, Windows), ASAN/gcov code coverage collection (`.github/workflows/coverage.yml`), RTLMeter performance benchmarking on industrial designs (`.github/workflows/rtlmeter.yml`), Docker image creation, and GitHub Pages report deployments.

For details, see [CI/CD Pipeline](#8.4).

```mermaid
graph TB
    GHWorkflow["GitHub Actions<br/>.github/workflows/build-test.yml"]
    ReusableBuild["Reusable Build Job<br/>.github/workflows/reusable-build.yml"]
    ReusableTest["Reusable Test Job<br/>.github/workflows/reusable-test.yml"]
    CoverageReport["Coverage & Metrics<br/>.github/workflows/coverage.yml"]

    GHWorkflow --> ReusableBuild
    ReusableBuild --> ReusableTest
    ReusableTest --> CoverageReport
```
Sources: [.github/workflows/coverage.yml:1-186]()

---

## 8.5 Auxiliary Tools and Documentation

Verilator includes a rich set of companion utility binaries and documentation generators. These include performance profiling utilities (`verilator_profcfunc`), trace file coverage processors (`bin/verilator_coverage`), execution timeline visualizers (`verilator_gantt`), AST tree diff tools (`verilator_difftree`), and cache analyzers (`verilator_ccache_report`). Documentation is built using Sphinx under `docs/`, and auxiliary licensing files are maintained under `LICENSES/`.

For details, see [Auxiliary Tools and Documentation](#8.5).

```mermaid
graph TB
    AuxBinaries["Companion Utilities<br/>bin/verilator_coverage"]
    SphinxDocs["Documentation Build<br/>docs/conf.py"]
    DevScripts["Developer Scripts<br/>nodist/"]

    AuxBinaries --> SphinxDocs
    SphinxDocs --> DevScripts
```
Sources: [Makefile.in:1-219]()

---

