<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 2 Build System and Configuration · fetched 2026-11-19 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [MODULE.bazel](MODULE.bazel)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/gz_sim_system_libraries.bzl](bazel/gz_sim_system_libraries.bzl)
- [include/gz/sim/components/Performer.hh](include/gz/sim/components/Performer.hh)
- [include/gz/sim/rendering/MarkerManager.hh](include/gz/sim/rendering/MarkerManager.hh)
- [package.xml](package.xml)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/bazel/InstallationDirectories.cc](src/bazel/InstallationDirectories.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/dvl/DopplerVelocityLogSystem.cc](src/systems/dvl/DopplerVelocityLogSystem.cc)
- [src/systems/environmental_sensor_system/TransformTypes.hh](src/systems/environmental_sensor_system/TransformTypes.hh)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/BUILD.bazel](test/BUILD.bazel)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/load_physics_system_static_registry.cc](test/integration/load_physics_system_static_registry.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



This page documents the CMake build system, configurable build options, required and optional dependencies, plugin install paths, and versioning for `gz-sim`. For per-topic deep dives, see:
- [CMake Build System](#2.1) — detailed `CMakeLists.txt` structure and `gz-cmake` macro reference.
- [Dependencies and Packages](#2.2) — per-package documentation.
- [Versioning and Migration](#2.3) — full migration notes between major versions.

---

## Project Identity

The project is declared at the top of [CMakeLists.txt:6-7]():

```cmake
project(gz-sim VERSION 11.0.0)
set(GZ_DISTRIBUTION "Rotary")
```

`GZ_DISTRIBUTION` identifies the named Gazebo suite release to which this version belongs. Semantic versioning (`MAJOR.MINOR.PATCH`) is used for the project version. The minimum required CMake version is 3.22.1 [CMakeLists.txt:1]().

---

## CMake Build Flow

The top-level [CMakeLists.txt]() follows the standard `gz-cmake` project layout. The key operations occur in a fixed sequence.

**Figure 1 — CMakeLists.txt build sequence (macro-level view)**

```mermaid
flowchart TD
    A["project(gz-sim VERSION 11.0.0)"] --> B["find_package(gz-cmake REQUIRED)"]
    B --> C["gz_configure_project(VERSION_SUFFIX pre1)"]
    C --> D["CMAKE_CXX_STANDARD = 17"]
    D --> E["Declare build options: ENABLE_GUI, ENABLE_PROFILER, SKIP_PYBIND11, ..."]
    E --> F["gz_find_package() -- required packages"]
    F --> G{"ENABLE_GUI=ON?"}
    G -->|"Yes"| H["gz_find_package(gz-gui) + gz_find_package(Qt6)"]
    G -->|"No"| I["Skip GUI packages"]
    H --> J["gz_configure_build(QUIT_IF_BUILD_ERRORS)"]
    I --> J
    J --> K["add_subdirectory(examples)"]
    J --> L["gz_create_packages()"]
    J --> M{"pybind11 found and SKIP_PYBIND11=OFF?"}
    M -->|"Yes"| N["add_subdirectory(python)"]
    M -->|"No"| O["Skip Python bindings"]
    L --> P["gz_create_docs(API_MAINPAGE_MD, TUTORIALS_MAINPAGE_MD, ...)"]
```

Sources: [CMakeLists.txt:1-300]()

### gz-cmake Macros

The build relies on macros provided by `gz-cmake`. These are the key call sites:

| Macro | Call Site | Purpose |
|---|---|---|
| `gz_configure_project(VERSION_SUFFIX)` | [CMakeLists.txt:21]() | Initializes project settings and prepares export configuration. |
| `gz_find_package(...)` | [CMakeLists.txt:87–222]() | Locates Gazebo and system packages with version enforcement. |
| `gz_configure_build(QUIT_IF_BUILD_ERRORS)` | [CMakeLists.txt:273]() | Configures all targets; aborts configure if required packages are missing. |
| `gz_create_packages()` | [CMakeLists.txt:280]() | Generates downstream CMake config files. |
| `gz_create_docs(...)` | [CMakeLists.txt:293–307]() | Generates Doxygen documentation targeting `src/systems` and `src/gui/plugins`. |

`QUIT_IF_BUILD_ERRORS` causes the configure step to stop immediately when a required package is missing, rather than proceeding with broken targets.

Sources: [CMakeLists.txt:13–310]()

---

## Build Options

All options are declared at [CMakeLists.txt:27–72]().

| Option | Default | Description |
|---|---|---|
| `ENABLE_GUI` | `ON` | Adds `gz-gui` and Qt6 as required dependencies. When `OFF`, all GUI targets and plugins are excluded. |
| `ENABLE_PROFILER` | `FALSE` | Adds compile definition `-DGZ_PROFILER_ENABLE=1` (or `0` when `FALSE`). Controls profiling instrumentation [CMakeLists.txt:27–33](). |
| `SKIP_PYBIND11` | `OFF` (auto `ON` on MSVC) | Disables Python binding generation via `pybind11`. Defaults to `ON` on MSVC [CMakeLists.txt:53–60](). |
| `USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` | `OFF` | Installs Python modules to standard system paths. Only available when `SKIP_PYBIND11=OFF`. |
| `USE_DIST_PACKAGES_FOR_PYTHON` | `OFF` | Uses `dist-packages` instead of `site-packages`. Only available when `SKIP_PYBIND11=OFF`. |

`USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` and `USE_DIST_PACKAGES_FOR_PYTHON` are declared as `cmake_dependent_option` [CMakeLists.txt:66–72]().

---

## C++ Standard

[CMakeLists.txt:18–19]() enforces C++17:

```cmake
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
```

---

## Dependencies

### Required Dependencies

All packages listed below must be present; `gz_configure_build(QUIT_IF_BUILD_ERRORS)` will abort if any are missing.

| Package | Required Components |
|---|---|
| `gz-cmake` | — |
| `sdformat` | — |
| `gz-plugin` | `loader`, `register` |
| `gz-transport` | `log`, `parameters` |
| `gz-msgs` | — |
| `gz-common` | `av`, `events`, `graphics`, `io`, `profiler`, `testing` |
| `gz-fuel_tools` | — |
| `gz-physics` | `heightmap`, `mesh`, `sdf` |
| `gz-sensors` | See sensor components table below |
| `gz-rendering` | — |
| `gz-math` | `eigen3` |
| `gz-utils` | `cli` |
| `GzProtobuf` | `all` |

Sources: [CMakeLists.txt:87–222]()

#### gz-sensors Component Order

`gz-sensors` components are declared in a specific order because rendering-dependent sensor components must be listed after their rendering dependencies [CMakeLists.txt:152–180]():

| Category | Components |
|---|---|
| Non-rendering | `air_pressure`, `air_speed`, `altimeter`, `cpu_lidar`, `imu`, `force_torque`, `logical_camera`, `magnetometer`, `navsat` |
| Rendering-dependent | `dvl`, `rendering`, `lidar`, `gpu_lidar` |
| Cameras | `camera`, `boundingbox_camera`, `segmentation_camera`, `depth_camera`, `rgbd_camera`, `thermal_camera`, `wide_angle_camera` |

### Optional Dependencies

| Package | Condition | Effect when Absent |
|---|---|---|
| `gz-gui` | `ENABLE_GUI=ON` | GUI targets not built [CMakeLists.txt:125](). |
| Qt6 ≥ 6.4 | `ENABLE_GUI=ON` | GUI targets not built [CMakeLists.txt:130](). |
| `libwebsockets` | `NOT WIN32` | `websocket_server` system plugin not built [CMakeLists.txt:210–215](). |
| `Python3` | `SKIP_PYBIND11=OFF` | Python bindings not generated [CMakeLists.txt:230–235](). |

---

## Package Dependency Map

**Figure 2 — gz-sim package dependencies (matches CMakeLists.txt gz_find_package calls)**

```mermaid
graph TD
    gzsim["gz-sim 11.0.0"] --> gzcmake["gz-cmake"]
    gzsim --> sdformat["sdformat"]
    gzsim --> gzplugin["gz-plugin (loader, register)"]
    gzsim --> gztransport["gz-transport (log, parameters)"]
    gzsim --> gzmsgs["gz-msgs"]
    gzsim --> gzcommon["gz-common (av, events, graphics, io, profiler, testing)"]
    gzsim --> gzfueltools["gz-fuel_tools"]
    gzsim --> gzphysics["gz-physics (heightmap, mesh, sdf)"]
    gzsim --> gzsensors["gz-sensors (18 components)"]
    gzsim --> gzrendering["gz-rendering"]
    gzsim --> gzmath["gz-math (eigen3)"]
    gzsim --> gzutils["gz-utils (cli)"]
    gzsim --> protobuf["GzProtobuf (all)"]
    gzsim -.->|"ENABLE_GUI=ON"| gzgui["gz-gui"]
    gzsim -.->|"ENABLE_GUI=ON"| qt6["Qt6 6.4+ (Core, Quick, QuickControls2)"]
    gzsim -.->|"not WIN32"| websockets["libwebsockets"]
    gzsim -.->|"SKIP_PYBIND11=OFF"| python3["Python3"]
```

Sources: [CMakeLists.txt:87–240](), [package.xml:13–51]()

---

## Plugin Install Paths

CMake variables define plugin installation locations [CMakeLists.txt:257–268]():

| Variable | Value |
|---|---|
| `GZ_SIM_PLUGIN_RELATIVE_INSTALL_DIR` | `<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins` |
| `GZ_SIM_PLUGIN_INSTALL_DIR` | `<CMAKE_INSTALL_PREFIX>/<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins` |
| `GZ_SIM_GUI_PLUGIN_RELATIVE_INSTALL_DIR` | `<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins/gui` |
| `GZ_SIM_GUI_PLUGIN_INSTALL_DIR` | `<CMAKE_INSTALL_PREFIX>/<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins/gui` |

For a system install with `CMAKE_INSTALL_PREFIX=/usr`, system plugins are placed in `/usr/lib/gz-sim-11/plugins/`.

**Figure 3 — Plugin target creation (gz_add_system macro flow)**

```mermaid
graph LR
    subgraph gz_add_system["gz_add_system(system_name)"]
        A["gz_add_component(${system_name}-system)"] --> B["target_link_libraries(${system_target})"]
        B --> C["install(TARGETS ${system_target} DESTINATION ${GZ_SIM_PLUGIN_RELATIVE_INSTALL_DIR})"]
    end
```

Sources: [src/systems/CMakeLists.txt:20–76]()

---

## Versioning

`gz-sim` uses semantic versioning (`MAJOR.MINOR.PATCH`). Major versions align with named Gazebo suite distributions.

| gz-sim Major | `GZ_DISTRIBUTION` | Highlights |
|---|---|---|
| 11 | Rotary | Current development branch [CMakeLists.txt:6–7](). |
| 10 | Jetty | RTF stability improvements, occupancy grid export, wheel slip tutorials [Changelog.md:5–169](). |

The project version is set to `11.0.0` [CMakeLists.txt:6]().

For complete API removal lists and step-by-step migration instructions, see [Versioning and Migration](#2.3).

Sources: [CMakeLists.txt:6–7](), [Changelog.md:1–113]()

---

## Bazel Support

In addition to CMake, the codebase provides a `MODULE.bazel` for the Bazel build system [MODULE.bazel:1–28](). The `BUILD.bazel` file defines the core `gz-sim` library and its dependencies [BUILD.bazel:125–166](). Bazel builds are verified via GitHub Actions [ .github/workflows/bazel.yml:1–27]().

**Figure 4 — Bazel Library Dependencies**

```mermaid
graph TD
    gz_sim_bazel["cc_library: gz-sim"] --> gz_common_bazel["@gz-common"]
    gz_sim_bazel --> gz_math_bazel["@gz-math"]
    gz_sim_bazel --> gz_physics_bazel["@gz-physics"]
    gz_sim_bazel --> gz_transport_bazel["@gz-transport"]
    gz_sim_bazel --> sdformat_bazel["@sdformat"]
    gz_sim_bazel --> protobuf_bazel["@com_google_protobuf"]
```

Sources: [BUILD.bazel:125–166](), [MODULE.bazel:1–28](), [.github/workflows/bazel.yml:1–27]()

---

