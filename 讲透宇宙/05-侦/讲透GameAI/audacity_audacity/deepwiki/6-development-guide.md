<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- BUILDING.md
- CHANGELOG.txt
- CONTRIBUTING.md
- INSTALL
- README.md
- buildscripts/ci/linux/ci_build_utests.cmake
- generate_sln.bat
- help/audacity.appdata.xml

</details>



This guide provides an overview for developers who want to build, modify, test, and contribute to Audacity. As Audacity transitions to version 4 with a Qt/QML frontend and a legacy C++ backend (`au3/`), developer workflows combine modern CMake configuration with multi-platform IDE setups. For detailed, step-by-step instructions, see the child pages:
- [Building Audacity](#6.1) — Detailed CMake flags, dependency management, and configuration options.
- [Platform-Specific Development](#6.2) — OS-specific IDE configurations, packaging, and CI workflows.
- [Testing](#6.3) — Unit testing infrastructure, gmock patterns, and testflow scripting.
- [Project Evolution and Features](#6.4) — Version history, migration paths, and contribution guidelines.

Sources: [README.md:7-9](), [BUILDING.md:1-3]()

---

## 6.1. Building Audacity

Building Audacity requires Git, CMake 3.24+, Ninja, a modern C++ compiler (MSVC 2022, GCC, or Clang), and Qt 6.10+ with required modules (`qt5compat`, `qtnetworkauth`, `qtshadertools`) [BUILDING.md:5-16](). Developers can clone the repository with submodules using `git clone --recurse-submodules https://github.com/audacity/audacity.git` [BUILDING.md:27-29]().

On Windows, developers can use the `generate_sln.bat` helper script to automatically configure a Visual Studio solution in the `build/` directory and build the `install` target [generate_sln.bat:3-26](). Alternatively, standard command-line CMake or Qt Creator can be used across platforms [BUILDING.md:45-60]().

```mermaid
graph TD
    Root["RootWorkspace"] --> CMakeLists["CMakeLists.txt"]
    CMakeLists --> SetupConfig["SetupConfigure.cmake"]
    CMakeLists --> BuildScripts["buildscripts/"]
    BuildScripts --> GenSln["generate_sln.bat"]
    GenSln --> VSBuild["audacity.sln"]
```
*Diagram 1: Build Configuration and Orchestration Flow mapping natural language build actions to CMake and batch script entities.*

Sources: [BUILDING.md:5-64](), [generate_sln.bat:1-34]()

For comprehensive details on configuration flags (`AU_BUILD_*`), preset configurations, and dependency consumption modes, see [Building Audacity](#6.1).

---

## 6.2. Platform-Specific Development

Platform development encompasses IDE setup across Windows, macOS, Linux, and BSD. Supported developer environments include Qt Creator, Visual Studio, and VSCode via workspace settings in `.vscode/` [BUILDING.md:45-86]().

The CI infrastructure leverages modular scripts inside `buildscripts/ci/` to handle continuous integration builds, static analysis, and packaging (such as AppImage, MSI, and DMG bundles) [buildscripts/ci/linux/ci_build_utests.cmake:10-68](). Code signing, notarization scripts (`buildscripts/ci/macos/notarize.sh`), and macOS bundle configurations are integrated into release workflows.

For complete documentation on IDE configuration, platform dependencies, and packaging pipelines, see [Platform-Specific Development](#6.2).

Sources: [BUILDING.md:45-86](), [buildscripts/ci/linux/ci_build_utests.cmake:1-75]()

---

## 6.3. Testing

Audacity features a robust testing infrastructure covering unit tests located in `au3/tests/` and `src/*/tests/`, using a gmock-based mocking pattern. Test execution is orchestrated via CMake options such as `MUSE_ENABLE_UNIT_TESTS` and specialized CI build scripts like `buildscripts/ci/linux/ci_build_utests.cmake` [buildscripts/ci/linux/ci_build_utests.cmake:57-65]().

Additionally, the testflow scripting framework (located in `share/testflowscripts/`) enables end-to-end automation and functional verification. CI pipelines enforce code style checks and automated unit test validation on pull requests.

```mermaid
graph TD
    TestRunner["CI Test Orchestrator"] --> UTestConfig["buildscripts/ci/linux/ci_build_utests.cmake"]
    UTestConfig --> CMakeExec["cmake -DBUILD_CONFIGURATION=UTEST"]
    CMakeExec --> UnitTests["src/*/tests/ & au3/tests/"]
    UnitTests --> TestFlow["share/testflowscripts/"]
```
*Diagram 2: Testing and Automation Architecture mapping CI test execution scripts to unit test suites and testflow scripts.*

Sources: [buildscripts/ci/linux/ci_build_utests.cmake:57-70]()

For full details on writing mocks, running unit tests, and configuring test environments, see [Testing](#6.3).

---

## 6.4. Project Evolution and Features

Audacity is undergoing a major architectural evolution, moving from Audacity 3 to Audacity 4 with a redesigned Qt/QML UI and refactored clip-editing workflows [README.md:7-9](), [CHANGELOG.txt:3-7](). 

Historical version changes and bug fixes are tracked in `CHANGELOG.txt` [CHANGELOG.txt:1-13](). Contribution guidelines, Code of Conduct, Contributor License Agreement (CLA) requirements, and issue reporting standards are outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-12](). Desktop application metadata and release history are maintained in `help/audacity.appdata.xml` [help/audacity.appdata.xml:1-44]().

Sources: [README.md:7-15](), [CHANGELOG.txt:1-10](), [CONTRIBUTING.md:1-33](), [help/audacity.appdata.xml:1-44]()

For detailed contribution workflows, version history, and migration guides, see [Project Evolution and Features](#6.4).

---

