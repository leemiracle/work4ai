<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · page 5 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/defaults.yaml](.circleci/defaults.yaml)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/on-create-command.sh](.devcontainer/on-create-command.sh)
- [.devcontainer/update-content-command.sh](.devcontainer/update-content-command.sh)
- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build_main_against_distros.yml](.github/workflows/build_main_against_distros.yml)
- [.github/workflows/claude.yml](.github/workflows/claude.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/update_ci_image.yaml](.github/workflows/update_ci_image.yaml)
- [.vscode/tasks.json](.vscode/tasks.json)
- [Dockerfile](Dockerfile)
- [codecov.yml](codecov.yml)
- [doc/development/codespaces.md](doc/development/codespaces.md)
- [nav2_dwb_controller/nav2_dwb_controller/CMakeLists.txt](nav2_dwb_controller/nav2_dwb_controller/CMakeLists.txt)
- [nav2_mppi_controller/benchmark/CMakeLists.txt](nav2_mppi_controller/benchmark/CMakeLists.txt)
- [nav2_util/test/test_string_utils.cpp](nav2_util/test/test_string_utils.cpp)
- [navigation2/CMakeLists.txt](navigation2/CMakeLists.txt)
- [tools/code_coverage_report.bash](tools/code_coverage_report.bash)
- [tools/distro.Dockerfile](tools/distro.Dockerfile)
- [tools/pyproject.toml](tools/pyproject.toml)
- [tools/source.Dockerfile](tools/source.Dockerfile)
- [tools/underlay.repos](tools/underlay.repos)

</details>



## Purpose and Scope

This document provides an overview of the development and testing infrastructure for Navigation2. It introduces the build system, CI/CD pipeline, Docker-based development environment, and testing framework that enable efficient development and quality assurance.

For detailed information on specific topics:
- Build system configuration and workspace management: See [Build System](#5.1)
- CI/CD pipeline configuration and workflows: See [CI/CD Pipeline](#5.2)
- Docker development containers and visualization: See [Docker Development](#5.3)
- Testing strategies and test execution: See [Testing Framework](#5.4)
- Creating custom plugins: See [Plugin Development](#5.5)
- Message and action interfaces: See [Message and Action Definitions](#5.6)
- Utility libraries for development: See [Utility Libraries](#5.7)

---

## Development Infrastructure Overview

Navigation2 employs a comprehensive development infrastructure that supports a large, multi-package ROS 2 project with contributions from 100+ developers. The infrastructure emphasizes build optimization, automated testing, and developer experience through containerization.

### Development Infrastructure Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        LocalDev["Local Development<br/>Dev Container"]
        Codespaces["GitHub Codespaces<br/>Cloud IDE"]
    end
    
    subgraph "Source Control"
        GitHub["GitHub Repository<br/>ros-navigation/navigation2"]
        Branches["Feature Branches"]
        PRs["Pull Requests"]
    end
    
    subgraph "Build System"
        Colcon["colcon build tool"]
        Workspaces["Workspace Layering<br/>/opt/ros_ws → underlay_ws → overlay_ws"]
        Ccache["ccache<br/>Compiler Cache"]
        Mixins["Colcon Mixins<br/>release, ccache, lld, coverage-gcc"]
    end
    
    subgraph "CI/CD Pipeline"
        CircleCI["CircleCI<br/>Build Matrix"]
        GHA["GitHub Actions<br/>Quick Checks"]
        BuildFarm["ROS Build Farm<br/>Debian Packages"]
    end
    
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests<br/>GTest/Pytest"]
        IntegTests["Integration Tests<br/>Launch Tests"]
        SystemTests["System Tests<br/>nav2_system_tests"]
        Coverage["Code Coverage<br/>fastcov → codecov.io"]
    end
    
    subgraph "Artifacts"
        DockerImages["Docker Images<br/>ghcr.io/ros-navigation"]
        DebianPkgs["Debian Packages<br/>apt.ros.org"]
        Documentation["API Documentation<br/>GitHub Pages"]
    end
    
    LocalDev --> GitHub
    Codespaces --> GitHub
    Branches --> PRs
    PRs --> GitHub
    
    GitHub --> CircleCI
    GitHub --> GHA
    
    CircleCI --> Colcon
    Colcon --> Workspaces
    Colcon --> Ccache
    Colcon --> Mixins
    
    Colcon --> UnitTests
    Colcon --> IntegTests
    Colcon --> SystemTests
    
    UnitTests --> Coverage
    IntegTests --> Coverage
    SystemTests --> Coverage
    
    CircleCI --> BuildFarm
    CircleCI --> DockerImages
    BuildFarm --> DebianPkgs
    BuildFarm --> Documentation
```

**Sources:** [.circleci/config.yml:1-634](), [Dockerfile:1-228]()

---

## Workspace Layering Strategy

Navigation2 uses a three-tier workspace structure to optimize build times and manage dependencies effectively. This layering enables incremental compilation and efficient caching in CI/CD pipelines.

### Workspace Architecture

```mermaid
graph TB
    subgraph "Workspace Hierarchy"
        RosBase["/opt/ros_ws<br/>ROS 2 Base Installation<br/>From apt packages"]
        Underlay["/opt/underlay_ws<br/>Underlay Workspace<br/>External dependencies"]
        Overlay["/opt/overlay_ws<br/>Overlay Workspace<br/>Navigation2 packages"]
    end
    
    subgraph "Underlay Contents"
        UnderlayRepos["tools/underlay.repos<br/>• BehaviorTree.CPP<br/>• angles<br/>• bond_core<br/>• diagnostics"]
    end
    
    subgraph "Overlay Contents"
        CorePkgs["Core Packages<br/>nav2_util, nav2_msgs,<br/>nav2_costmap_2d, nav2_core"]
        AlgoPkgs["Algorithm Packages<br/>nav2_planner, nav2_controller,<br/>nav2_bt_navigator"]
        SystemPkgs["System Packages<br/>nav2_bringup,<br/>nav2_system_tests"]
    end
    
    RosBase --> Underlay
    Underlay --> Overlay
    
    UnderlayRepos --> Underlay
    
    CorePkgs --> Overlay
    AlgoPkgs --> Overlay
    SystemPkgs --> Overlay
    
    style RosBase fill:#f5f5f5
    style Underlay fill:#e8f4f8
    style Overlay fill:#fff8e8
```

**Key workspace directories:**
- `/opt/ros_ws`: Base ROS 2 installation from distribution packages
- `/opt/underlay_ws`: External dependencies built from source (defined in `tools/underlay.repos`)
- `/opt/overlay_ws`: Navigation2 packages being developed

**Environment sourcing chain:**
```bash
source /opt/ros_ws/install/setup.sh
source /opt/underlay_ws/install/setup.sh
source /opt/overlay_ws/install/setup.sh
```

This layering enables:
- **Minimal rebuilds**: Only changed packages and their dependents rebuild
- **Efficient caching**: Each layer is cached independently in CI
- **Dependency isolation**: External dependencies stay stable while nav2 changes

**Sources:** [.circleci/config.yml:488-501](), [Dockerfile:10-11](), [Dockerfile:17-25]()

---

## Build System Components

Navigation2 uses `colcon` as the build tool with several optimizations for faster builds and better developer experience.

### Build Configuration Table

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| **colcon** | Meta-build tool | Parallel builds, workspace overlay support |
| **ccache** | Compiler cache | `CCACHE_DIR`, `CCACHE_MAXSIZE=200M` |
| **lld** | LLVM linker | Faster linking than GNU ld |
| **colcon mixins** | Build profiles | `release`, `debug`, `ccache`, `coverage-gcc` |
| **rosdep** | Dependency manager | Installs system dependencies |
| **colcon-cache** | Build cache manager | Tracks package build state |
| **colcon-clean** | Workspace cleaner | Selective package cleaning |

**Sources:** [.circleci/config.yml:493-500](), [Dockerfile:48-68]()

### Colcon Mixins

The build system uses mixins to configure build profiles:

| Mixin | Flags | Use Case |
|-------|-------|----------|
| `release` | `-DCMAKE_BUILD_TYPE=Release` | Optimized production builds |
| `debug` | `-DCMAKE_BUILD_TYPE=Debug -g` | Debugging with symbols |
| `ccache` | `CMAKE_C_COMPILER_LAUNCHER=ccache`<br/>`CMAKE_CXX_COMPILER_LAUNCHER=ccache` | Cached compilation |
| `lld` | `-DCMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld`<br/>`-DCMAKE_SHARED_LINKER_FLAGS=-fuse-ld=lld` | Fast linking |
| `coverage-gcc` | `--coverage -fprofile-arcs -ftest-coverage` | Code coverage collection |

**Sources:** [.circleci/config.yml:390](), [.circleci/config.yml:404](), [.circleci/config.yml:512](), [Dockerfile:86-92]()

---

## CI/CD Pipeline Architecture

The CI/CD pipeline uses CircleCI for comprehensive build and test matrix execution, with staged builds to optimize caching and parallelization.

### CircleCI Workflow Stages

```mermaid
graph LR
    subgraph "Workflow: build_and_test"
        CoreBuild["core_build<br/>Job"]
        AlgoBuild["algorithm_build<br/>Job"]
        SystemBuild["system_build<br/>Job"]
        ReleaseTest["release_test<br/>Job<br/>parallelism=1"]
    end
    
    subgraph "Core Build Packages"
        CorePkgs["nav2_common<br/>nav2_util<br/>nav2_msgs<br/>nav2_costmap_2d<br/>nav2_core<br/>nav2_behavior_tree"]
    end
    
    subgraph "Algorithm Build Packages"
        AlgoPkgs["nav2_planner<br/>nav2_controller<br/>nav2_bt_navigator<br/>nav2_dwb_controller<br/>nav2_regulated_pure_pursuit_controller"]
    end
    
    subgraph "System Build Packages"
        SystemPkgs["nav2_bringup<br/>nav2_system_tests<br/>nav2_rviz_plugins<br/>navigation2"]
    end
    
    CoreBuild --> AlgoBuild
    AlgoBuild --> SystemBuild
    SystemBuild --> ReleaseTest
    
    CorePkgs --> CoreBuild
    AlgoPkgs --> AlgoBuild
    SystemPkgs --> SystemBuild
```

**Sources:** [.circleci/config.yml:585-603]()

### Nightly Build Matrix

The nightly workflow tests against multiple RMW (ROS Middleware) implementations:

```mermaid
graph TB
    subgraph "Nightly Workflow"
        NightlyCore["core_build"]
        NightlyAlgo["algorithm_build"]
        NightlySystem["system_build"]
        TestMatrix["release_test<br/>Matrix Strategy"]
    end
    
    subgraph "RMW Implementations"
        Cyclone["rmw_cyclonedds_cpp"]
        FastRTPS["rmw_fastrtps_cpp"]
        Zenoh["rmw_zenoh_cpp"]
    end
    
    NightlyCore --> NightlyAlgo
    NightlyAlgo --> NightlySystem
    NightlySystem --> TestMatrix
    
    TestMatrix --> Cyclone
    TestMatrix --> FastRTPS
    TestMatrix --> Zenoh
    
    style TestMatrix fill:#f5f5f5
```

**Nightly schedule:** Daily at 13:00 UTC on main branch

**Sources:** [.circleci/config.yml:604-633]()

---

## Build Cache Management

The CI system uses sophisticated caching to minimize build times while ensuring correctness.

### Cache Strategy

**Cache key composition:**
```
<workspace>-v45-<arch>-<branch>-<pr_number>-<lockfile_hash>-<epoch>
```

**Lockfile generation** tracks:
1. ROS base installation timestamp (`/ros_entrypoint.sh` modification time)
2. Underlay source versions (`vcs export --exact`)
3. Installed dependencies (`dpkg --list`)
4. Cache nonce (environment variable)

**Cache restoration priority:**
1. Exact match (same branch, same PR, same dependencies)
2. Main branch fallback (same dependencies)

**Sources:** [.circleci/config.yml:25-73](), [.circleci/config.yml:347-360]()

### Incremental Build Logic

The build system uses `colcon-cache` to determine which packages need rebuilding:

```mermaid
graph TD
    Start["colcon cache lock<br/>Lock current state"]
    
    CheckUnfinished["Check packages with<br/>--packages-skip-build-finished"]
    CheckFailed["Check packages with<br/>--packages-select-build-failed"]
    CheckInvalid["Check packages with<br/>--packages-select-cache-invalid"]
    
    Compute["Compute BUILD_PACKAGES<br/>--packages-above"]
    Clean["colcon clean packages<br/>--base-select install"]
    Build["colcon build<br/>--packages-select BUILD_PACKAGES"]
    
    Start --> CheckUnfinished
    CheckUnfinished --> CheckFailed
    CheckFailed --> CheckInvalid
    CheckInvalid --> Compute
    Compute --> Clean
    Clean --> Build
```

**Sources:** [.circleci/config.yml:159-228]()

---

## Docker Multi-Stage Build

The Dockerfile uses multi-stage builds to optimize image size, build time, and support multiple use cases (testing, development, visualization).

### Docker Build Stages

```mermaid
graph TB
    subgraph "Multi-Stage Dockerfile"
        Cacher["cacher<br/>Copy sources<br/>Extract manifests"]
        Builder["builder<br/>Install CI dependencies<br/>Build underlay"]
        Tester["tester<br/>Build overlay<br/>Run tests"]
        Dever["dever<br/>Add dev tools<br/>bash-completion, gdb"]
        Caddyer["caddyer<br/>Build Caddy web server<br/>with modules"]
        Visualizer["visualizer<br/>RViz2, Gazebo/gzweb<br/>Foxglove, Caddy"]
        Exporter["exporter<br/>Final stage"]
    end
    
    subgraph "Stage Purposes"
        CacherPurpose["Separate sources from<br/>dependency resolution"]
        BuilderPurpose["Shared base for<br/>multiple final stages"]
        TesterPurpose["Automated testing<br/>in CI/CD"]
        DeverPurpose["Interactive development<br/>with debugger"]
        VisualizerPurpose["Browser-based<br/>visualization"]
    end
    
    FROM_IMAGE["FROM ros:rolling"] --> Cacher
    Cacher --> Builder
    Builder --> Tester
    Builder --> Dever
    Dever --> Visualizer
    Tester --> Exporter
    
    Cacher -.-> CacherPurpose
    Builder -.-> BuilderPurpose
    Tester -.-> TesterPurpose
    Dever -.-> DeverPurpose
    Visualizer -.-> VisualizerPurpose
```

**Build arguments:**
- `FROM_IMAGE`: Base ROS 2 image (default: `ros:rolling`)
- `UNDERLAY_MIXINS`: Build configuration for underlay (default: `release ccache lld`)
- `OVERLAY_MIXINS`: Build configuration for overlay (default: `release ccache lld`)
- `RUN_TESTS`: Enable test execution during build
- `FAIL_ON_TEST_FAILURE`: Exit with error if tests fail

**Sources:** [Dockerfile:1-228]()

### Visualization Container Features

The `visualizer` stage provides browser-based access to ROS 2 tools:

| Tool | Purpose | Access |
|------|---------|--------|
| **Foxglove Studio** | ROS 2 visualization and debugging | Web UI via Caddy |
| **gzweb** | Gazebo simulation in browser | Web UI via Caddy |
| **RViz2** | Native visualization | VNC or X11 forwarding |
| **Caddy** | Web server with reverse proxy | Port 8080 |

**Sources:** [Dockerfile:157-225]()

---

## Testing Infrastructure

Navigation2 employs a comprehensive testing strategy with unit tests, integration tests, and system tests.

### Test Execution Flow

```mermaid
graph TB
    subgraph "Test Execution Pipeline"
        Identify["Identify Test Packages<br/>colcon list --packages-skip-test-passed"]
        Split["Split Tests Across Workers<br/>circleci tests split --split-by=timings"]
        Clean["Clean Previous Results<br/>colcon clean --base-select test_result"]
        CleanGcov["Clean Coverage Data<br/>Remove *.gcda files"]
        Test["Run Tests<br/>colcon test --packages-select"]
        Results["Collect Results<br/>colcon test-result --verbose"]
        Coverage["Generate Coverage<br/>fastcov → lcov"]
        Upload["Upload to CodeCov<br/>codecov.io"]
    end
    
    Identify --> Split
    Split --> Clean
    Clean --> CleanGcov
    CleanGcov --> Test
    Test --> Results
    Results --> Coverage
    Coverage --> Upload
```

**Sources:** [.circleci/config.yml:237-344](), [.circleci/config.yml:420-439]()

### Test Categories

| Test Type | Framework | Location Pattern | Purpose |
|-----------|-----------|------------------|---------|
| **Unit Tests** | GTest (C++)<br/>pytest (Python) | `<package>/test/` | Test individual classes/functions |
| **Integration Tests** | launch_testing | `<package>/test/` | Test component interactions |
| **System Tests** | launch_testing | `nav2_system_tests/` | End-to-end navigation scenarios |
| **Benchmarks** | Google Benchmark | `<package>/benchmark/` | Performance measurement |

**Test exclusions for coverage:**
- Message packages (`*_msgs`)
- Test packages (`*_tests`)
- RViz plugins (`*_rviz*`)
- Test files (`test_*.*`, `*_tests.*`)
- Benchmark files (`benchmark_*.*`, `*_benchmark.*`)

**Sources:** [tools/code_coverage_report.bash:1-81](), [codecov.yml:1-14]()

---

## Code Coverage Collection

Navigation2 uses `fastcov` for efficient coverage data collection and `codecov.io` for reporting.

### Coverage Collection Process

```mermaid
graph LR
    subgraph "Coverage Data Flow"
        Build["Build with<br/>--coverage flags"]
        Execute["Execute tests<br/>Generate .gcda files"]
        Collect["fastcov --lcov<br/>Collect from build/"]
        Filter["Filter exclusions<br/>test/, thirdparty/"]
        Report["Generate report<br/>total_coverage.info"]
        Upload["Upload to codecov.io<br/>with branch/RMW context"]
    end
    
    Build --> Execute
    Execute --> Collect
    Collect --> Filter
    Filter --> Report
    Report --> Upload
```

**Fastcov command:**
```bash
fastcov --lcov \
  -d build \
  --exclude test/ $EXCLUDE_PACKAGES thirdparty/ \
  --include $INCLUDE_PACKAGES \
  --process-gcno \
  --validate-sources \
  --dump-statistic \
  --output lcov/total_coverage.info
```

**CodeCov context:**
- RMW implementation name (e.g., `rmw_cyclonedds_cpp`)
- Branch name
- Source path remapping for GitHub integration

**Sources:** [tools/code_coverage_report.bash:38-81](), [.circleci/config.yml:420-439](), [codecov.yml:1-3]()

---

## Developer Workflow Example

A typical development workflow using the Nav2 infrastructure:

### Local Development Cycle

```mermaid
graph TB
    subgraph "Local Development"
        Clone["git clone<br/>ros-navigation/navigation2"]
        DevContainer["Start Dev Container<br/>Docker or Codespaces"]
        Edit["Edit source files<br/>VS Code + extensions"]
        Build["colcon build<br/>--symlink-install<br/>--mixin debug ccache"]
        Test["colcon test<br/>--packages-select <pkg>"]
        Debug["gdb or IDE debugger"]
    end
    
    subgraph "Contribution Process"
        Branch["Create feature branch"]
        Commit["Commit changes"]
        Push["Push to fork"]
        PR["Create Pull Request"]
        CICheck["CI checks run<br/>CircleCI + GitHub Actions"]
        Review["Code review"]
        Merge["Merge to main"]
    end
    
    Clone --> DevContainer
    DevContainer --> Edit
    Edit --> Build
    Build --> Test
    Test --> Debug
    Debug --> Edit
    
    Build --> Branch
    Branch --> Commit
    Commit --> Push
    Push --> PR
    PR --> CICheck
    CICheck --> Review
    Review --> Merge
```

**Development container features:**
- Pre-configured ROS 2 environment
- Nav2 dependencies pre-installed
- Build tools (colcon, ccache) configured
- Visualization tools (RViz2, Foxglove) available
- VS Code extensions for C++ and Python

**Sources:** [Dockerfile:138-156](), [doc/development/codespaces.md:1-24]()

---

## Environment Variables

Key environment variables used throughout the development infrastructure:

| Variable | Value | Purpose |
|----------|-------|---------|
| `ROS_WS` | `/opt/ros_ws` | Base ROS 2 workspace path |
| `UNDERLAY_WS` | `/opt/underlay_ws` | Underlay workspace path |
| `OVERLAY_WS` | `/opt/overlay_ws` | Overlay workspace path |
| `UNDERLAY_MIXINS` | `release ccache lld` | Build configuration for underlay |
| `OVERLAY_MIXINS` | `release ccache coverage-gcc lld` | Build configuration for overlay |
| `CCACHE_DIR` | `$WORKSPACE/.ccache` | Compiler cache directory |
| `CCACHE_MAXSIZE` | `200M` | Maximum cache size |
| `MAKEFLAGS` | `-j 2 -l 2` | Parallel make jobs |
| `COLCON_DEFAULTS_FILE` | `/tmp/defaults.yaml` | Colcon configuration file |
| `RMW_IMPLEMENTATION` | `rmw_cyclonedds_cpp` | ROS middleware implementation |
| `DEBIAN_FRONTEND` | `noninteractive` | Non-interactive apt |
| `PYTHONUNBUFFERED` | `1` | Unbuffered Python output |

**Sources:** [.circleci/config.yml:488-501](), [Dockerfile:46]()

---

## Summary

The Navigation2 development and testing infrastructure provides:

1. **Optimized builds** through workspace layering and ccache (10-100x speedup)
2. **Comprehensive testing** with unit, integration, and system tests across multiple RMW implementations
3. **Automated CI/CD** with staged builds and parallel test execution
4. **Developer-friendly containers** with pre-configured environments and visualization tools
5. **Quality metrics** through automated code coverage reporting

For detailed information on specific aspects, see the subsections:
- [Build System](#5.1) for colcon configuration and workspace management
- [CI/CD Pipeline](#5.2) for CircleCI workflow details
- [Docker Development](#5.3) for container-based development
- [Testing Framework](#5.4) for testing strategies and execution
- [Plugin Development](#5.5) for extending Nav2 with custom algorithms
- [Message and Action Definitions](#5.6) for ROS interface definitions
- [Utility Libraries](#5.7) for reusable development utilities

**Sources:** [.circleci/config.yml:1-634](), [Dockerfile:1-228](), [tools/code_coverage_report.bash:1-81]()

---

