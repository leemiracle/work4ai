<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 10 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS](NEWS)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [docker/scripts/upload_json_benchmark.sh](docker/scripts/upload_json_benchmark.sh)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)

</details>



This guide provides comprehensive documentation for developers working on `gz-sim` or creating plugins and extensions. It covers the build system, development workflow, testing infrastructure, plugin creation patterns, and migration between versions.

**Scope**: This page focuses on the practical aspects of developing with and for `gz-sim`. For specific topics:
- For API changes between versions, see [Migration Guide](#10.1)
- For detailed testing practices and infrastructure, see [Testing Infrastructure](#10.2)
- For advanced ECS patterns and performance optimization, see [Advanced Plugin Patterns](#10.3)
- For a tutorial on migrating complex plugins, see [tutorials/migrating_ardupilot_plugin.md:1-50]()

## Development Environment Setup

### Prerequisites

The project requires:
- CMake 3.22.1 or higher [CMakeLists.txt:1]()
- C++17 standard
- Gazebo library dependencies (gz-cmake, gz-common, gz-math, gz-msgs, gz-transport, gz-plugin, gz-physics, gz-rendering, gz-sensors, gz-gui, gz-fuel_tools) [.github/ci/packages.apt:8-19]()
- SDFormat library [.github/ci/packages.apt:25]()
- Qt6 for GUI development [.github/ci/packages.apt:45-48]()
- Python 3 and pybind11 for Python bindings [.github/ci/packages.apt:30-34]()

### Build Configuration Options

Key CMake options:

| Option | Default | Purpose |
|--------|---------|---------|
| `ENABLE_GUI` | ON | Build with GUI support [CMakeLists.txt:122]() |
| `ENABLE_PROFILER` | FALSE | Enable Gazebo Profiler [CMakeLists.txt:27-33]() |
| `SKIP_PYBIND11` | OFF (ON on Windows) | Skip Python bindings [CMakeLists.txt:58-60]() |
| `USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` | OFF | Install Python modules to system paths [CMakeLists.txt:66-68]() |

Sources: [CMakeLists.txt:1-315](), [.github/ci/packages.apt:1-53]()

## Build System Architecture

### CMake Project Structure

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>gz-sim project"]
    
    Root --> Configure["gz_configure_project<br/>from gz-cmake"]
    Root --> FindDeps["Find Dependencies<br/>gz_find_package calls"]
    Root --> BuildConfig["gz_configure_build<br/>Configure compilation"]
    Root --> Subdirs["add_subdirectory calls"]
    
    Subdirs --> Examples["examples/<br/>Standalone examples"]
    Subdirs --> Python["python/<br/>Python bindings"]
    Subdirs --> SrcLib["src/<br/>Core library & systems"]
    
    SrcLib --> CoreLib["libgz-sim<br/>Core simulation library"]
    SrcLib --> GuiLib["libgz-sim-gui<br/>GUI library"]
    SrcLib --> Systems["src/systems/<br/>System plugins"]
    
    Examples --> Standalone["examples/standalone/<br/>Executable examples"]
    Standalone --> JoyTwist["joy_to_twist"]
    Standalone --> Keyboard["keyboard"]
```

Sources: [CMakeLists.txt:1-315](), [examples/standalone/keyboard/CMakeLists.txt:1-23](), [examples/standalone/joy_to_twist/CMakeLists.txt:1-14]()

### Standalone Examples

The codebase provides standalone examples that link against `gz-transport`, `sdformat`, and `gz-msgs` to demonstrate external interaction with the simulator [examples/standalone/keyboard/CMakeLists.txt:14-21](). These typically use `gz-transport::core` to communicate with a running `gz-sim` instance [examples/standalone/scene_requester/CMakeLists.txt:8-9]().

## Plugin Development Lifecycle

### System Plugin Workflow

In Gazebo, all systems are loaded as plugins at runtime. Migration from Gazebo Classic involves changing the base class from `ModelPlugin` to `gz::sim::System` and implementing ECS-compatible interfaces [tutorials/migrating_ardupilot_plugin.md:95-114]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Configure the Plugin"]
        S2["Apply Forces"]
        S3["Read State"]
    end

    subgraph "Code Entity Space"
        C1["ISystemConfigure::Configure"]
        C2["ISystemPreUpdate::PreUpdate"]
        C3["ISystemPostUpdate::PostUpdate"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
```

Sources: [tutorials/migrating_ardupilot_plugin.md:108-155](), [README.md:59-60]()

### System Interfaces

Developers must choose which subset of interfaces to implement based on the plugin's purpose. For example, a physics-based plugin like ArduPilot uses `PreUpdate` to apply motor forces and `PostUpdate` to read IMU data [tutorials/migrating_ardupilot_plugin.md:157-163]().

| Interface | Access | Purpose |
|-----------|--------|---------|
| `ISystemConfigure` | Read-Write | Executed once on load; replaces `Load()` [tutorials/migrating_ardupilot_plugin.md:127-135]() |
| `ISystemPreUpdate` | Read-Write | Applied before physics; used for `JointForceCmd` [tutorials/migrating_ardupilot_plugin.md:149-152]() |
| `ISystemPostUpdate`| Read-Only | Captures results after the step; used for reading sensors [tutorials/migrating_ardupilot_plugin.md:153-155]() |

Sources: [tutorials/migrating_ardupilot_plugin.md:108-163]()

## Testing Infrastructure Overview

### CI and Automated Testing

The project uses GitHub Actions for Continuous Integration, testing against multiple Ubuntu distributions including Noble [github/workflows/ci.yml:18-20]().

```mermaid
graph TD
    CI["GitHub Actions Workflow"]
    CI --> Noble["Ubuntu Noble CI"]
    CI --> NobleNoGui["Noble CI (GUI disabled)"]
    
    Noble --> GzCI["gazebo-tooling/action-gz-ci"]
    GzCI --> CMake["cmake -DENABLE_GUI=ON"]
    
    NobleNoGui --> GzCI_NG["gazebo-tooling/action-gz-ci"]
    GzCI_NG --> CMake_NG["cmake -DENABLE_GUI=OFF"]
```

**Key Testing Components**:
- **Xvfb**: Used in headless environments to provide a virtual frame buffer for GUI tests [.github/ci/packages.apt:50]().
- **Benchmarks**: Performance is tracked using scripts that upload JSON results to a central database [docker/scripts/upload_json_benchmark.sh:12]().
- **Integration Tests**: Located in `test/integration`, these verify system-wide behavior [README.md:144]().

Sources: [github/workflows/ci.yml:1-87](), [docker/scripts/upload_json_benchmark.sh:1-13](), [README.md:143-148]()

## Version Management and Migration

### Version Information

Current versioning follows Semantic Versioning [README.md:166](). Major version changes typically involve namespace updates and library renames (e.g., from `ignition-gazebo` to `gz-sim`) [tutorials/migrating_ardupilot_plugin.md:69-72]().

**Major Version 10 (Noble/Jetty)**:
- Full support for Ubuntu Noble 24.04 [.github/workflows/ci.yml:18]().
- Migration to Qt6 for GUI components [.github/ci/packages.apt:45-48]().

Sources: [CMakeLists.txt:1-10](), [README.md:165-167](), [tutorials/migrating_ardupilot_plugin.md:1-40]()

## Related Documentation

For detailed information on specific development topics:
- [Migration Guide](#10.1): API changes, namespace updates, and a case study on ArduPilot migration.
- [Testing Infrastructure](#10.2): GitHub Actions CI, headless setup with Xvfb, and benchmark reporting.
- [Advanced Plugin Patterns](#10.3): Execution ordering with priorities and dynamic system loading.

Sources: [README.md:117-126](), [tutorials/migrating_ardupilot_plugin.md:1-50]()

---

