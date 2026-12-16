<!-- source: DeepWiki mcp.deepwiki.com · repo recastnavigation/recastnavigation · page 7 Building and Integration · fetched 2026-11-12 -->

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- Detour/CMakeLists.txt
- Recast/CMakeLists.txt
- RecastDemo/premake5.lua
- Tests/Detour/Tests_Detour.cpp
- Tests/Recast/Tests_Recast.cpp

</details>



This page provides an overview of building Recast Navigation from source and integrating it into applications. The library is designed for portability and minimal dependencies, with support for both CMake and Premake5 build systems. Detailed configuration is covered in child pages: [Build System Configuration](#7.1), [Integration Patterns](#7.2), and [Testing and Validation](#7.3).

## Library Architecture

Recast Navigation is organized as five independent static libraries with minimal dependencies:

```mermaid
graph TB
    subgraph "Core Libraries (C++98)"
        Recast["Recast<br/>Navigation Mesh Generation"]
        Detour["Detour<br/>Pathfinding Runtime"]
    end
    
    subgraph "Extension Libraries"
        DetourCrowd["DetourCrowd<br/>Multi-Agent Simulation"]
        DetourTileCache["DetourTileCache<br/>Dynamic Obstacles"]
        DebugUtils["DebugUtils<br/>Visualization Helpers"]
    end
    
    subgraph "Build Outputs"
        RecastLib["libRecast.a / Recast.lib"]
        DetourLib["libDetour.a / Detour.lib"]
        CrowdLib["libDetourCrowd.a / DetourCrowd.lib"]
        CacheLib["libDetourTileCache.a / DetourTileCache.lib"]
        DebugLib["libDebugUtils.a / DebugUtils.lib"]
    end
    
    Recast --> RecastLib
    Detour --> DetourLib
    DetourCrowd --> CrowdLib
    DetourTileCache --> CacheLib
    DebugUtils --> DebugLib
    
    DetourCrowd -.depends on.-> Detour
    DetourCrowd -.depends on.-> Recast
    DetourTileCache -.depends on.-> Detour
    DetourTileCache -.depends on.-> Recast
    DebugUtils -.depends on.-> Detour
    DebugUtils -.depends on.-> Recast
    DebugUtils -.depends on.-> DetourTileCache
```

Sources: [RecastDemo/premake5.lua:59-154](), [CMakeLists.txt:52-56]()

## Supported Platforms and Compilers

Recast Navigation is written in C++98 and compiles on multiple platforms with no external dependencies for the core libraries:

| Platform | Compilers | Build Tools |
|----------|-----------|-------------|
| Windows | MSVC, MinGW | CMake, Premake5, Visual Studio |
| Linux | GCC, Clang | CMake, Premake5, Make |
| macOS | Clang, Xcode | CMake, Premake5, Xcode |

The libraries use no RTTI and no exceptions (`exceptionhandling "Off"`, `rtti "Off"` in [RecastDemo/premake5.lua:24-25]()) for maximum portability and performance.

Sources: [RecastDemo/premake5.lua:28-57](), [CMakeLists.txt:10]()

## Quick Start

### Building with CMake

```bash
# Clone repository
git clone https://github.com/recastnavigation/recastnavigation.git
cd recastnavigation

# Build
mkdir build && cd build
cmake ..
cmake --build .

# Optional: Install
cmake --install . --prefix /usr/local
```

### Building with Premake5

```bash
# Clone repository
git clone https://github.com/recastnavigation/recastnavigation.git
cd recastnavigation/RecastDemo

# Generate project files
premake5 vs2019  # or gmake, xcode4, etc.

# Build using generated project
# For Visual Studio: open Build/vs2019/recastnavigation.sln
# For Make: cd Build/gmake && make
```

Build outputs are placed in `RecastDemo/Bin` for executables and `Build/[action]/lib/[config]` for libraries.

Sources: [RecastDemo/premake5.lua:6-39](), [CMakeLists.txt:1-4]()

## Build Process Overview

The build process follows a standard workflow for both CMake and Premake:

```mermaid
graph LR
    A["Source Files"] --> B["Build Configuration"]
    B --> C["Compiler"]
    C --> D["Static Libraries"]
    D --> E["Link Applications"]
    
    B1["CMakeLists.txt<br/>premake5.lua"] -.configures.-> B
    
    subgraph "Build Artifacts"
        D1["Recast.lib/.a"]
        D2["Detour.lib/.a"]
        D3["DetourCrowd.lib/.a"]
        D4["DetourTileCache.lib/.a"]
        D5["DebugUtils.lib/.a"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    
    E1["RecastDemo"] -.links.-> D
    E2["Tests"] -.links.-> D
    E3["Your Application"] -.links.-> D
```

Sources: [RecastDemo/premake5.lua:59-154](), [CMakeLists.txt:52-97]()

## Configuration Options

Both build systems support configuration through options that control behavior at compile time:

| Option | CMake | Premake | Description |
|--------|-------|---------|-------------|
| 64-bit poly refs | `RECASTNAVIGATION_DT_POLYREF64=ON` | Manual define | Enables 64-bit polygon references in `dtNavMesh` |
| Virtual query filter | `RECASTNAVIGATION_DT_VIRTUAL_QUERYFILTER=ON` | Manual define | Enables dynamic dispatch for `dtQueryFilter` |
| Disable asserts | `RECASTNAVIGATION_ENABLE_ASSERTS=OFF` | `RC_DISABLE_ASSERTS` | Disables assertions for release builds |
| Fast math | N/A | `floatingpoint "Fast"` | Enables fast math optimizations |

These options are applied via preprocessor definitions (`DT_POLYREF64`, `DT_VIRTUAL_QUERYFILTER`, `RC_DISABLE_ASSERTS`) that affect compiled behavior. See [Build System Configuration](#7.1) for details.

Sources: [CMakeLists.txt:15-17](), [Detour/CMakeLists.txt:9-18](), [RecastDemo/premake5.lua:17-22]()

## Integration with Your Projects

After building the libraries, you can integrate them into your own projects in several ways.

### CMake Integration

If your project uses CMake, you can use the installed RecastNavigation package:

```cmake
find_package(recastnavigation REQUIRED)

target_link_libraries(YourApp PRIVATE 
    RecastNavigation::Recast
    RecastNavigation::Detour
    RecastNavigation::DetourCrowd
    RecastNavigation::DetourTileCache
    RecastNavigation::DebugUtils
)
```

### Manual Integration

For projects not using CMake, you'll need to:

1. Add the include directories for each component
2. Link against the static/shared libraries
3. Define compile-time options as needed

```mermaid
graph TD
    A["Your Application"] --> B["Include Headers"]
    A --> C["Link Libraries"]
    A --> D["Configure Options"]
    
    subgraph "Include Headers"
        B1["Recast/Include"]
        B2["Detour/Include"]
        B3["DetourCrowd/Include"]
        B4["DetourTileCache/Include"]
        B5["DebugUtils/Include"]
    end
    
    subgraph "Link Libraries"
        C1["libRecast.a/.lib"]
        C2["libDetour.a/.lib"]
        C3["libDetourCrowd.a/.lib"]
        C4["libDetourTileCache.a/.lib"]
        C5["libDebugUtils.a/.lib"]
    end
    
    subgraph "Configure Options"
        D1["DT_POLYREF64"]
        D2["DT_VIRTUAL_QUERYFILTER"]
        D3["RC_DISABLE_ASSERTS"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    
    D --> D1
    D --> D2
    D --> D3
```

### Required Compile-Time Definitions

Depending on your configuration, you might need to define these preprocessor macros:

| Macro | Description | When to Use |
|-------|-------------|-------------|
| `DT_POLYREF64` | Use 64-bit poly references instead of 32-bit | For very large navigation meshes |
| `DT_VIRTUAL_QUERYFILTER` | Enable virtual dtQueryFilter | For custom query filter implementations |
| `RC_DISABLE_ASSERTS` | Disable assertion checks | In release builds for performance |

Sources: [CMakeLists.txt:12-17](), [Detour/CMakeLists.txt:8-18](), [Recast/CMakeLists.txt:13-15]()

## Memory Management

RecastNavigation allows for customization of memory management through the Recast and Detour APIs. While there isn't a dedicated memory management API, there are mechanisms to control allocation behavior:

1. The `rcContext` class in Recast provides mechanisms for tracking allocations and custom logging
2. Some functions accept custom allocator callbacks

Example of using `rcContext` to track memory usage:

```cpp
class MyCustomContext : public rcContext {
public:
    virtual void doResetLog() override { ... }
    virtual void doLog(const rcLogCategory category, const char* msg, const int len) override { ... }
};

MyCustomContext ctx;
// Use ctx with Recast functions that accept an rcContext*
```

For tests and debugging, RecastNavigation has built-in assertion checks that can be disabled via the `RC_DISABLE_ASSERTS` preprocessor definition, typically in release builds.

Sources: [Tests/Recast/Tests_Recast.cpp:400-437]()

## Debug Visualization

RecastNavigation provides debug visualization utilities through the DebugUtils library. This library offers classes and functions to render navigation meshes and internal data structures, which is useful for debugging.

```mermaid
graph TD
    A["Your Application"] --> B["DebugUtils Library"]
    B --> C["Duktape"]
    B --> D["Recast Debug Draw"]
    B --> E["Detour Debug Draw"]
    
    C --> F["duDebugDraw Interface"]
    D --> G["rcDebugDraw Interface"]
    E --> H["dtDebugDraw Interface"]
    
    subgraph "DebugDraw Implementations"
        I["RecastDebugDraw"]
        J["DetourDebugDraw"]
    end
    
    F --> I
    G --> I
    H --> J
    
    I --> K["Rendering Backend"]
    J --> K
```

To use the debug visualization:

1. Include the DebugUtils headers
2. Link against the DebugUtils library
3. Implement the debug draw interfaces or use the provided implementations
4. Call the appropriate debug visualization functions

The DebugUtils library allows for:
- Visualizing the input mesh
- Showing the voxelization process
- Rendering the resulting navigation mesh
- Displaying pathfinding queries
- Visualizing agent movement in crowds

Sources: [RecastDemo/premake5.lua:59-71]()

## Testing

RecastNavigation includes a comprehensive test suite that uses the Catch2 framework. The tests cover both Recast and Detour functionality and can be built using either CMake or Premake.

Building and running tests:

```bash
# CMake
cmake -DRECASTNAVIGATION_TESTS=ON ..
cmake --build .
cd Tests
./Tests

# Premake
premake5 vs2019  # or other action
# Build Tests project
# Run Tests executable
```

The test suite is useful for verifying that your integration of RecastNavigation is working correctly, especially if you've made modifications to the library.

Sources: [RecastDemo/premake5.lua:204-288](), [CMakeLists.txt:94-97]()

---

