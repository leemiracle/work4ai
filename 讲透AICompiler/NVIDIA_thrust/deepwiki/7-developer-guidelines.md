<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/thrust · page 7 Developer Guidelines · fetched 2026-11-17 -->

# Developer Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/github_pages/releases.md](docs/github_pages/releases.md)
- [examples/version.cu](examples/version.cu)
- [thrust/version.h](thrust/version.h)

</details>



## Purpose and Scope

This document provides guidelines for developers working with, modifying, or contributing to the Thrust library. It covers the contribution workflow, code style conventions, version management, building and testing procedures, and best practices for Thrust development. For information about using Thrust in your own projects, see the [Overview](#1).

Sources: [README.md:155-200]()

## Contribution Workflow

The following diagram illustrates the typical workflow for contributing to Thrust:

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Repository <br> git clone --recursive"]
    B --> C["Set Up Build Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Changes"]
    E --> F["Build and Test <br> ci/local/build.bash"]
    F -- "Issues Found" --> E
    F -- "Tests Pass" --> G["Commit Changes"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Address Review Feedback"]
    J --> K["PR Merged"]
```

### Setting Up Development Environment

The recommended approach for Thrust development is to use the containerized development system:

1. Clone the repository recursively (to include submodules like CUB):
   ```bash
   git clone --recursive https://github.com/NVIDIA/thrust.git
   cd thrust
   ```

2. Build and run tests using the containerized environment:
   ```bash
   ci/local/build.bash
   ```

This script handles the environment setup, configuration, building, and testing in a clean containerized environment with all dependencies installed.

Sources: [README.md:162-169](), [README.md:174-192]()

### Manual Build Setup

If you prefer not to use the containerized environment, you can manually set up your build:

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure the build using one of these methods:
   - Command line: `cmake ..`
   - ncurses GUI (Linux only): `ccmake ..`
   - Graphical UI: `cmake-gui` (set source/build directories in the app)

3. Build:
   ```bash
   cmake --build . -j ${NUM_JOBS}
   ```

4. Run tests:
   ```bash
   ctest
   ```

Sources: [README.md:174-192]()

## Build System Architecture

Thrust uses CMake as its build system, with support for multiple configurations and backends:

```mermaid
graph TD
    A["CMake Build System"] --> B["Configuration"]
    B --> C["Host System <br> CPP/OMP/TBB"]
    B --> D["Device System <br> CUDA/CPP/OMP/TBB"]
    B --> E["C++ Dialect <br> C++14/C++17"]
    A --> F["Build Targets"]
    F --> G["Unit Tests"]
    F --> H["Examples"]
    F --> I["Header Tests"]
    A --> J["Installation"]
    J --> K["CMake Package Config"]
    
    subgraph "Multi-Config Options"
        L["THRUST_ENABLE_MULTICONFIG"]
        M["thrust_build_target_list"]
    end
    
    L --> A
```

### Multi-Configuration Support

Thrust's CMake system supports multi-config builds, allowing you to build and test multiple combinations of host and device systems at once. See the CONTRIBUTING.md file in the repository for detailed information on multi-config CMake options.

Sources: [README.md:155-169](), [README.md:195-197]()

## Version Management

Thrust uses a structured versioning scheme defined in the `thrust/version.h` header file. This is the only Thrust header guaranteed to change with every release.

```mermaid
graph TD
    A["THRUST_VERSION <br> (single number)"] --> B["THRUST_MAJOR_VERSION <br> (THRUST_VERSION / 100000)"]
    A --> C["THRUST_MINOR_VERSION <br> (THRUST_VERSION / 100 % 1000)"]
    A --> D["THRUST_SUBMINOR_VERSION <br> (THRUST_VERSION % 100)"]
    A --> E["THRUST_PATCH_NUMBER <br> (always 0 for future releases)"]
```

### Accessing Version Information

You can access version information in your code using the macros defined in `thrust/version.h`:

```cpp
#include <thrust/version.h>

// Version components
int major = THRUST_MAJOR_VERSION;     // 2
int minor = THRUST_MINOR_VERSION;     // 0 
int subminor = THRUST_SUBMINOR_VERSION; // 0
int patch = THRUST_PATCH_NUMBER;      // 0
```

Current version is 2.0.0 (as of this writing).

Sources: [thrust/version.h:30-75](), [examples/version.cu:1-14](), [docs/github_pages/releases.md:10-13]()

## Code Style and Conventions

When contributing to Thrust, adhere to the following conventions:

### Deprecation Markings

When functionality is deprecated:

1. Use the `THRUST_DEPRECATED` macro to mark deprecated APIs
2. If needed, provide an alternative functionality or migration path
3. Document the deprecation in code comments and in the pull request

### Cross-Platform Compatibility

Thrust supports multiple backends (CUDA, CPP, OpenMP, TBB) and must maintain compatibility across them:

1. Use appropriate execution policy tags to dispatch algorithms
2. Test changes across all supported backends
3. Use appropriate abstractions rather than backend-specific code

### Memory Management Conventions

When working with Thrust's memory system:

1. Use appropriate allocators based on which memory space you need (host, device, universal)
2. Consider using the memory resource system based on C++17's `std::pmr` for advanced allocation needs
3. For cross-system operations, use `thrust::is_contiguous_iterator` and `thrust::is_trivially_relocatable` to ensure optimal performance

Sources: [CHANGELOG.md:50-112]()

## Testing Framework

Thrust has a comprehensive testing infrastructure:

```mermaid
graph TD
    A["Testing System"] --> B["Unit Tests <br> (via CTest)"]
    A --> C["Examples <br> (as functional tests)"]
    A --> D["Header Tests <br> (compilation only)"]
    
    B --> E["DECLARE_UNITTEST Macro"]
    B --> F["UnitTestDriver"]
    
    G["ci/local/build.bash"] --> H["Containerized Test Environment"]
    H --> I["Configure"]
    I --> J["Build"]
    J --> K["Test"]
```

### Writing Tests

When adding new features or fixing bugs, you should add or update tests:

1. Unit tests should be placed in the `testing/` directory
2. Examples demonstrating usage should be added to `examples/`
3. Use the `DECLARE_UNITTEST` macro to define new unit tests

### Running Tests

Tests can be run using CTest after building Thrust:

```bash
cd build
ctest
```

Or using the containerized environment:

```bash
ci/local/build.bash
```

Sources: [README.md:162-169](), [README.md:189-192]()

## Best Practices

### Performance Considerations

1. **Algorithm Selection**: Choose the appropriate Thrust algorithm for your task; often there are specialized algorithms that will perform better than generic ones
2. **Memory Transfers**: Minimize data movement between host and device
3. **Execution Policies**: Use the appropriate execution policy for your needs:
   - `thrust::host` for CPU execution
   - `thrust::device` for GPU execution
   - `thrust::cuda::par` for CUDA-specific tuning
   - `thrust::cuda::par_nosync` when you need to avoid synchronization

### Extending Thrust

When extending Thrust with custom functionality:

1. **Custom Iterators**: For specialized data access patterns, implement custom iterators by inheriting from `thrust::iterator_facade` or `thrust::iterator_adaptor`
2. **Custom Function Objects**: Create reusable function objects for use with algorithms like `thrust::transform`
3. **Custom Allocators**: For specialized memory management, implement custom allocators using the memory resource framework

Sources: [CHANGELOG.md:194-259]()

### Common Pitfalls

1. **Synchronization**: Remember that synchronous Thrust algorithms block until completion; use asynchronous algorithms when you need non-blocking behavior
2. **Large Element Counts**: Be aware that some algorithms may have limitations with very large element counts (>2^31-1)
3. **Debug vs. Release Performance**: Thrust algorithms may have significantly different performance in debug builds

Sources: [CHANGELOG.md:194-234]()

## Compatibility Considerations

### Compiler Support

Thrust requires modern C++ compilers. As of Thrust 2.0:

- C++03 is no longer supported
- C++11 is deprecated
- GCC < 5, Clang < 7, and MSVC < 2019 are deprecated

### CUDA Compatibility

Thrust works best with recent CUDA versions:

1. Test your code with the CUDA version targeted by your application
2. Be aware of CUDA-specific limitations or optimizations
3. Check the version matrix in the documentation to ensure compatibility between Thrust and CUDA versions

Sources: [CHANGELOG.md:41-112](), [docs/github_pages/releases.md:9-30]()