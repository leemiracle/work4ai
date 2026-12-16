<!-- source: DeepWiki mcp.deepwiki.com · repo KhronosGroup/SPIRV-Cross · page 6 Build System and CI/CD · fetched 2026-11-16 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [GLSL.std.450.h](GLSL.std.450.h)
- [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt)
- [LICENSES/CC-BY-4.0.txt](LICENSES/CC-BY-4.0.txt)
- [LICENSES/MIT.txt](LICENSES/MIT.txt)
- [README.md](README.md)
- [build_glslang_spirv_tools.sh](build_glslang_spirv_tools.sh)
- [checkout_glslang_spirv_tools.sh](checkout_glslang_spirv_tools.sh)
- [gn/BUILD.gn](gn/BUILD.gn)
- [reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/opt/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](reference/shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp](shaders-msl/comp/metal3_1_regression_patch.replace-recursive-inputs.msl3.comp)
- [spirv.h](spirv.h)
- [spirv.hpp](spirv.hpp)
- [test_shaders.sh](test_shaders.sh)
- [update_test_shaders.sh](update_test_shaders.sh)

</details>



This document covers the build system architecture, dependency management, and continuous integration infrastructure for SPIRV-Cross. It explains how the project builds across multiple platforms, manages external dependencies, and maintains quality through automated testing pipelines.

For information about the testing infrastructure and reference shader validation, see [Testing Infrastructure](#5). For details about external tool integration, see [Dependencies and External Tools](#6.1).

## Build System Architecture

SPIRV-Cross supports multiple build systems to accommodate different development environments and integration requirements. The primary build system is CMake, with additional support for Make and GN.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        A[CMakeLists.txt]
        B[Makefile]
        C[gn/BUILD.gn]
    end
    
    subgraph "Build Outputs"
        D[spirv-cross CLI]
        E[libspirv-cross-core]
        F[libspirv-cross-glsl]
        G[libspirv-cross-hlsl]
        H[libspirv-cross-msl]
        I[libspirv-cross-reflect]
        J[libspirv-cross-c]
    end
    
    subgraph "Configuration Options"
        K[SPIRV_CROSS_STATIC]
        L[SPIRV_CROSS_SHARED]
        M[SPIRV_CROSS_CLI]
        N[SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS]
        O[SPIRV_CROSS_WERROR]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> D
    C --> E
    
    K --> A
    L --> A
    M --> A
    N --> A
    O --> A
```

**CMake Configuration**

The primary CMake configuration supports flexible module building through boolean options. Key configuration variables include:

- `SPIRV_CROSS_STATIC`: Controls static library generation
- `SPIRV_CROSS_SHARED`: Controls shared library generation  
- `SPIRV_CROSS_CLI`: Controls command-line tool building
- `SPIRV_CROSS_ENABLE_TESTS`: Enables test suite compilation

**Alternative Build Systems**

The Make-based build system provides a fallback option for environments where CMake is not available, while the GN build system integrates with Google's build infrastructure.

Sources: [README.md:30-75](), [gn/BUILD.gn:17-68]()

## External Dependency Management

SPIRV-Cross relies on specific versions of external tools for compilation and testing. The dependency management system ensures reproducible builds across all platforms.

```mermaid
graph LR
    subgraph "Dependency Scripts"
        A[checkout_glslang_spirv_tools.sh]
        B[build_glslang_spirv_tools.sh]
    end
    
    subgraph "External Repositories"
        C["glslang@84581c2f"]
        D["spirv-tools@2550869"]
        E["spirv-headers@7c2f533"]
    end
    
    subgraph "Build Outputs"
        F[external/glslang-build/output]
        G[external/spirv-tools-build/output]
    end
    
    subgraph "CI Cache System"
        H[GitHub Actions Cache]
        I["Key: platform + hash(scripts)"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    
    C --> F
    D --> G
    E --> G
    
    H --> I
    I --> F
    I --> G
```

**Fixed Revision Strategy**

The build system uses fixed Git revisions for all external dependencies to ensure deterministic builds. These revisions are defined in [checkout_glslang_spirv_tools.sh:5-7]():

```bash
GLSLANG_REV=84581c2f9ec4c57775eef9794bc243b1a07c6e5f
SPIRV_TOOLS_REV=2550869855fcef23a96f67e8a9af9571c8fa1ac7
SPIRV_HEADERS_REV=7c2f5333e9c662620581361dffc327a99800bb52
```

**Caching Strategy**

The CI system implements aggressive caching to reduce build times. Cache keys incorporate both the platform identifier and content hashes of the dependency management scripts, ensuring cache invalidation when dependency versions change.

Sources: [checkout_glslang_spirv_tools.sh:1-53](), [build_glslang_spirv_tools.sh:1-29](), [.github/workflows/main.yml:29-47]()

## CI/CD Pipeline Architecture

The continuous integration pipeline implements a multi-stage build and test process across multiple platforms, with specialized mobile target support.

```mermaid
graph TB
    subgraph "Trigger Events"
        A[Push to main]
        B[Pull Request]
    end
    
    subgraph "Desktop Build Matrix"
        C[windows-latest]
        D[ubuntu-24.04]
        E[ubuntu-22.04]
        F[macos-15]
    end
    
    subgraph "Mobile Build Matrix"
        G[iOS iphoneos arm64]
        H[iOS iphonesimulator x86_64+arm64]
        I[tvOS appletvos arm64]
        J[tvOS appletvsimulator x86_64+arm64]
    end
    
    subgraph "Quality Gates"
        K[ctest Execution]
        L[REUSE License Check]
        M[Artifact Upload]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> K
    D --> K
    E --> K
    F --> K
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    K --> M
    L --> M
```

**Build Configuration**

Each platform uses standardized CMake configuration with platform-specific adaptations:

```cmake
cmake .. -DSPIRV_CROSS_WERROR=ON \
         -DSPIRV_CROSS_MISC_WARNINGS=ON \
         -DSPIRV_CROSS_SHARED=ON \
         -DCMAKE_INSTALL_PREFIX=output \
         -DCMAKE_BUILD_TYPE=Release \
         -DSPIRV_CROSS_ENABLE_TESTS=ON
```

**Mobile Platform Specialization**

Mobile builds include additional configuration for cross-compilation:

- `CMAKE_SYSTEM_NAME`: Set to iOS or tvOS
- `CMAKE_OSX_ARCHITECTURES`: Specifies target architectures
- `CMAKE_OSX_DEPLOYMENT_TARGET`: Sets minimum OS version
- `CMAKE_OSX_SYSROOT`: Points to platform-specific SDK

Sources: [.github/workflows/main.yml:1-153]()

## Cross-Platform Build Support

SPIRV-Cross maintains comprehensive cross-platform support through careful abstraction of platform-specific build requirements.

| Platform | Build System | Architecture Support | Special Requirements |
|----------|--------------|---------------------|---------------------|
| Windows | CMake + MSVC/MinGW | x86_64 | Visual Studio or MinGW-w64 |
| Linux | CMake/Make | x86_64, ARM64 | GCC 4.8+ or Clang 3.x+ |
| macOS | CMake | x86_64, ARM64 | Universal binary support |
| iOS | CMake | ARM64, x86_64 (sim) | Xcode SDK integration |
| tvOS | CMake | ARM64, x86_64 (sim) | Apple TV SDK |
| Android | CMake | ARM64, x86_64 | NDK integration |

**Compiler Requirements**

The build system enforces C++11 compatibility across all platforms. Platform-specific compiler flags are handled through CMake's built-in detection mechanisms and the GN configuration system for alternative builds.

**Exception Handling Configuration**

Both CMake and Make build systems support exception-to-assertion conversion for embedded environments:

```bash
# Make
make SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=1

# CMake  
cmake -DSPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=ON
```

Sources: [README.md:32-75](), [gn/BUILD.gn:52-67]()

## Testing Integration

The build system integrates tightly with the testing infrastructure to ensure quality across all supported configurations.

```mermaid
graph TB
    subgraph "Test Execution Scripts"
        A[test_shaders.sh]
        B[update_test_shaders.sh]
        C[test_shaders.py]
    end
    
    subgraph "Test Categories"
        D[shaders]
        E[shaders-opt]
        F[shaders-no-opt]
        G[shaders-msl]
        H[shaders-hlsl]
        I[shaders-reflection]
        J[shaders-ue4]
    end
    
    subgraph "Tool Dependencies"
        K[glslangValidator]
        L[spirv-opt]
        M[SPIRV_CROSS_PATH]
    end
    
    subgraph "CI Integration"
        N[ctest]
        O[GitHub Actions]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> A
    C --> K
    C --> L
    C --> M
    
    N --> A
    O --> N
```

**Test Script Architecture**

The [test_shaders.sh:1-32]() script orchestrates comprehensive testing across multiple shader backends:

- GLSL compilation with and without optimization
- MSL backend testing including UE4-specific shaders  
- HLSL backend validation
- Reflection API testing

**Environment Configuration**

Test execution requires proper PATH configuration to locate external tools:

```bash
export PATH="./external/glslang-build/output/bin:./external/spirv-tools-build/output/bin:.:$PATH"
```

**CI Test Execution**

The CI pipeline uses CMake's `ctest` for standardized test execution across all platforms, providing consistent reporting and failure detection.

Sources: [test_shaders.sh:1-32](), [update_test_shaders.sh:1-7](), [.github/workflows/main.yml:66-69]()

## Build Optimization and Caching

The build system implements several optimization strategies to reduce compilation times and resource usage.

**Dependency Caching**

GitHub Actions cache configuration uses content-addressable keys based on script hashes:

```yaml
key: ${{ matrix.platform }} externals ${{ hashFiles('checkout_glslang_spirv_tools.sh', 'build_glslang_spirv_tools.sh') }}
```

**Parallel Compilation**

Build scripts support configurable parallelism:

```bash
# Default parallel compilation
cmake --build . --config Release --parallel 4

# Configurable through script parameters
./build_glslang_spirv_tools.sh Release 4
```

**Artifact Management**

The CI system generates platform-specific build artifacts, enabling downstream consumption and debugging:

- Binary distributions for each platform
- Debug symbols for supported platforms
- Installation packages with proper directory structure

Sources: [.github/workflows/main.yml:29-46](), [build_glslang_spirv_tools.sh:7-19]()

# Build System and CI/CD

This document covers the build system architecture, dependency management, and continuous integration infrastructure for SPIRV-Cross. It explains how the project builds across multiple platforms, manages external dependencies, and maintains quality through automated testing pipelines.

For information about the testing infrastructure and reference shader validation, see [Testing Infrastructure](#5). For details about external tool integration, see [Dependencies and External Tools](#6.1).

## Build System Architecture

SPIRV-Cross supports multiple build systems to accommodate different development environments and integration requirements. The primary build system is CMake, with additional support for Make and GN.

```mermaid
graph TB
    subgraph "Build System Entry Points"
        A[CMakeLists.txt]
        B[Makefile]
        C[gn/BUILD.gn]
    end
    
    subgraph "Build Outputs"
        D[spirv-cross CLI]
        E[libspirv-cross-core]
        F[libspirv-cross-glsl]
        G[libspirv-cross-hlsl]
        H[libspirv-cross-msl]
        I[libspirv-cross-reflect]
        J[libspirv-cross-c]
    end
    
    subgraph "Configuration Options"
        K[SPIRV_CROSS_STATIC]
        L[SPIRV_CROSS_SHARED]
        M[SPIRV_CROSS_CLI]
        N[SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS]
        O[SPIRV_CROSS_WERROR]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> D
    C --> E
    
    K --> A
    L --> A
    M --> A
    N --> A
    O --> A
```

**CMake Configuration**

The primary CMake configuration supports flexible module building through boolean options. Key configuration variables include:

- `SPIRV_CROSS_STATIC`: Controls static library generation
- `SPIRV_CROSS_SHARED`: Controls shared library generation  
- `SPIRV_CROSS_CLI`: Controls command-line tool building
- `SPIRV_CROSS_ENABLE_TESTS`: Enables test suite compilation

**Alternative Build Systems**

The Make-based build system provides a fallback option for environments where CMake is not available, while the GN build system integrates with Google's build infrastructure.

Sources: [README.md:30-75](), [gn/BUILD.gn:17-68]()

## External Dependency Management

SPIRV-Cross relies on specific versions of external tools for compilation and testing. The dependency management system ensures reproducible builds across all platforms.

```mermaid
graph LR
    subgraph "Dependency Scripts"
        A[checkout_glslang_spirv_tools.sh]
        B[build_glslang_spirv_tools.sh]
    end
    
    subgraph "External Repositories"
        C["glslang@84581c2f"]
        D["spirv-tools@2550869"]
        E["spirv-headers@7c2f533"]
    end
    
    subgraph "Build Outputs"
        F[external/glslang-build/output]
        G[external/spirv-tools-build/output]
    end
    
    subgraph "CI Cache System"
        H[GitHub Actions Cache]
        I["Key: platform + hash(scripts)"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    
    C --> F
    D --> G
    E --> G
    
    H --> I
    I --> F
    I --> G
```

**Fixed Revision Strategy**

The build system uses fixed Git revisions for all external dependencies to ensure deterministic builds. These revisions are defined in [checkout_glslang_spirv_tools.sh:5-7]():

```bash
GLSLANG_REV=84581c2f9ec4c57775eef9794bc243b1a07c6e5f
SPIRV_TOOLS_REV=2550869855fcef23a96f67e8a9af9571c8fa1ac7
SPIRV_HEADERS_REV=7c2f5333e9c662620581361dffc327a99800bb52
```

**Caching Strategy**

The CI system implements aggressive caching to reduce build times. Cache keys incorporate both the platform identifier and content hashes of the dependency management scripts, ensuring cache invalidation when dependency versions change.

Sources: [checkout_glslang_spirv_tools.sh:1-53](), [build_glslang_spirv_tools.sh:1-29](), [.github/workflows/main.yml:29-47]()

## CI/CD Pipeline Architecture

The continuous integration pipeline implements a multi-stage build and test process across multiple platforms, with specialized mobile target support.

```mermaid
graph TB
    subgraph "Trigger Events"
        A[Push to main]
        B[Pull Request]
    end
    
    subgraph "Desktop Build Matrix"
        C[windows-latest]
        D[ubuntu-24.04]
        E[ubuntu-22.04]
        F[macos-15]
    end
    
    subgraph "Mobile Build Matrix"
        G[iOS iphoneos arm64]
        H[iOS iphonesimulator x86_64+arm64]
        I[tvOS appletvos arm64]
        J[tvOS appletvsimulator x86_64+arm64]
    end
    
    subgraph "Quality Gates"
        K[ctest Execution]
        L[REUSE License Check]
        M[Artifact Upload]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    B --> C
    B --> D
    B --> E
    B --> F
    
    C --> K
    D --> K
    E --> K
    F --> K
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    K --> M
    L --> M
```

**Build Configuration**

Each platform uses standardized CMake configuration with platform-specific adaptations:

```cmake
cmake .. -DSPIRV_CROSS_WERROR=ON \
         -DSPIRV_CROSS_MISC_WARNINGS=ON \
         -DSPIRV_CROSS_SHARED=ON \
         -DCMAKE_INSTALL_PREFIX=output \
         -DCMAKE_BUILD_TYPE=Release \
         -DSPIRV_CROSS_ENABLE_TESTS=ON
```

**Mobile Platform Specialization**

Mobile builds include additional configuration for cross-compilation:

- `CMAKE_SYSTEM_NAME`: Set to iOS or tvOS
- `CMAKE_OSX_ARCHITECTURES`: Specifies target architectures
- `CMAKE_OSX_DEPLOYMENT_TARGET`: Sets minimum OS version
- `CMAKE_OSX_SYSROOT`: Points to platform-specific SDK

Sources: [.github/workflows/main.yml:1-153]()

## Cross-Platform Build Support

SPIRV-Cross maintains comprehensive cross-platform support through careful abstraction of platform-specific build requirements.

| Platform | Build System | Architecture Support | Special Requirements |
|----------|--------------|---------------------|---------------------|
| Windows | CMake + MSVC/MinGW | x86_64 | Visual Studio or MinGW-w64 |
| Linux | CMake/Make | x86_64, ARM64 | GCC 4.8+ or Clang 3.x+ |
| macOS | CMake | x86_64, ARM64 | Universal binary support |
| iOS | CMake | ARM64, x86_64 (sim) | Xcode SDK integration |
| tvOS | CMake | ARM64, x86_64 (sim) | Apple TV SDK |
| Android | CMake | ARM64, x86_64 | NDK integration |

**Compiler Requirements**

The build system enforces C++11 compatibility across all platforms. Platform-specific compiler flags are handled through CMake's built-in detection mechanisms and the GN configuration system for alternative builds.

**Exception Handling Configuration**

Both CMake and Make build systems support exception-to-assertion conversion for embedded environments:

```bash
# Make
make SPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=1

# CMake  
cmake -DSPIRV_CROSS_EXCEPTIONS_TO_ASSERTIONS=ON
```

Sources: [README.md:32-75](), [gn/BUILD.gn:52-67]()

## Testing Integration

The build system integrates tightly with the testing infrastructure to ensure quality across all supported configurations.

```mermaid
graph TB
    subgraph "Test Execution Scripts"
        A[test_shaders.sh]
        B[update_test_shaders.sh]
        C[test_shaders.py]
    end
    
    subgraph "Test Categories"
        D[shaders]
        E[shaders-opt]
        F[shaders-no-opt]
        G[shaders-msl]
        H[shaders-hlsl]
        I[shaders-reflection]
        J[shaders-ue4]
    end
    
    subgraph "Tool Dependencies"
        K[glslangValidator]
        L[spirv-opt]
        M[SPIRV_CROSS_PATH]
    end
    
    subgraph "CI Integration"
        N[ctest]
        O[GitHub Actions]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    
    B --> A
    C --> K
    C --> L
    C --> M
    
    N --> A
    O --> N
```

**Test Script Architecture**

The [test_shaders.sh:1-32]() script orchestrates comprehensive testing across multiple shader backends:

- GLSL compilation with and without optimization
- MSL backend testing including UE4-specific shaders  
- HLSL backend validation
- Reflection API testing

**Environment Configuration**

Test execution requires proper PATH configuration to locate external tools:

```bash
export PATH="./external/glslang-build/output/bin:./external/spirv-tools-build/output/bin:.:$PATH"
```

**CI Test Execution**

The CI pipeline uses CMake's `ctest` for standardized test execution across all platforms, providing consistent reporting and failure detection.

Sources: [test_shaders.sh:1-32](), [update_test_shaders.sh:1-7](), [.github/workflows/main.yml:66-69]()

## Build Optimization and Caching

The build system implements several optimization strategies to reduce compilation times and resource usage.

**Dependency Caching**

GitHub Actions cache configuration uses content-addressable keys based on script hashes:

```yaml
key: ${{ matrix.platform }} externals ${{ hashFiles('checkout_glslang_spirv_tools.sh', 'build_glslang_spirv_tools.sh') }}
```

**Parallel Compilation**

Build scripts support configurable parallelism:

```bash
# Default parallel compilation
cmake --build . --config Release --parallel 4

# Configurable through script parameters
./build_glslang_spirv_tools.sh Release 4
```

**Artifact Management**

The CI system generates platform-specific build artifacts, enabling downstream consumption and debugging:

- Binary distributions for each platform
- Debug symbols for supported platforms
- Installation packages with proper directory structure

Sources: [.github/workflows/main.yml:29-46](), [build_glslang_spirv_tools.sh:7-19]()

---

