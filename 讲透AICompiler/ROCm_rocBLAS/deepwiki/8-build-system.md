<!-- source: DeepWiki mcp.deepwiki.com · repo ROCm/rocBLAS · page 8 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bump_develop_version.sh](bump_develop_version.sh)
- [bump_release-staging_version.sh](bump_release-staging_version.sh)
- [clients/CMakeLists.txt](clients/CMakeLists.txt)
- [clients/benchmarks/CMakeLists.txt](clients/benchmarks/CMakeLists.txt)
- [clients/cmake/FindROCmSMI.cmake](clients/cmake/FindROCmSMI.cmake)
- [clients/gtest/CMakeLists.txt](clients/gtest/CMakeLists.txt)
- [clients/samples/CMakeLists.txt](clients/samples/CMakeLists.txt)
- [install.sh](install.sh)
- [library/CMakeLists.txt](library/CMakeLists.txt)
- [library/src/CMakeLists.txt](library/src/CMakeLists.txt)
- [tensile_tag.txt](tensile_tag.txt)

</details>



The rocBLAS build system provides tools and configurations to compile, test, and package the rocBLAS library. This document explains how to build rocBLAS from source code, detailing the build infrastructure, configuration options, and supporting scripts. For information about installing pre-built packages, see the main documentation.

## Build System Architecture

The rocBLAS build system is based primarily on CMake with supporting Python and shell scripts to simplify the build process. It's designed to work across multiple platforms with a focus on Linux and Windows support.

```mermaid
flowchart TD
    subgraph "Build Entry Points"
        rmake["rmake.py (Python script)"]
        install["install.sh (Linux script)"]
        cmake["Direct CMake usage"]
    end
    
    subgraph "Configuration"
        CMakeLists["CMakeLists.txt"]
        libCMake["library/CMakeLists.txt"]
        srcCMake["library/src/CMakeLists.txt"]
        clientCMake["clients/CMakeLists.txt"]
        BOptions["Build options"]
        TOptions["Toolchain options"]
    end
    
    subgraph "Dependencies"
        Tensile["Tensile"]
        HIP["HIP Runtime"]
        ROCm["ROCm Platform"]
        hipBLASLt["hipBLASLt"]
        BLAS["BLAS Library"]
    end
    
    subgraph "Build Artifacts"
        Library["rocBLAS Library"]
        ClientBin["Client Binaries"]
        Package["DEB/RPM Packages"]
        Tests["Test Suite"]
    end
    
    rmake --> CMakeLists
    install --> rmake
    cmake --> CMakeLists
    
    CMakeLists --> libCMake
    CMakeLists --> clientCMake
    CMakeLists --> BOptions
    CMakeLists --> TOptions
    libCMake --> srcCMake
    
    CMakeLists --> Tensile
    CMakeLists --> HIP
    CMakeLists --> ROCm
    CMakeLists --> hipBLASLt
    clientCMake --> BLAS
    
    srcCMake --> Library
    clientCMake --> ClientBin
    clientCMake --> Tests
    
    Library --> Package
    ClientBin --> Package
```

Sources: [CMakeLists.txt:23-367](), [library/CMakeLists.txt:22-148](), [library/src/CMakeLists.txt:22-100](), [clients/CMakeLists.txt:22-100]()

## Build Tools

### CMake

rocBLAS requires CMake 3.16.8 or newer. CMake is used to configure the build, generate build files, and handle dependencies. The main configuration happens in the top-level CMakeLists.txt files.

### Build Scripts

Two primary scripts simplify the build process:

1. **rmake.py**: A Python script that acts as the primary build tool, providing a simplified interface to CMake with many rocBLAS-specific options.

2. **install.sh** (Linux only): A bash script that handles dependency installation and invokes rmake.py for the actual build process.

```mermaid
flowchart TD
    subgraph "Entry Points"
        install["install.sh"]
        rmake["rmake.py"]
        cmake["Direct CMake"]
    end
    
    subgraph "Build Process"
        deps["Install Dependencies"]
        config["Configure with CMake"]
        compile["Compile Sources"]
        pack["Package/Install"]
    end
    
    install --> deps
    install --> rmake
    rmake --> config
    cmake --> config
    config --> compile
    compile --> pack
```

Sources: [install.sh:245-500](), [rmake.py:245-400](), [CMakeLists.txt:22-100]()

## Building rocBLAS from Source

### Basic Build Process

The basic process to build rocBLAS is:

1. Clone the repository:
   ```
   git clone https://github.com/ROCm/rocBLAS.git
   cd rocBLAS
   ```

2. Choose a build approach:

   **Linux with install.sh (recommended):**
   ```
   ./install.sh -d    # Install dependencies
   ./install.sh       # Build library
   ```

   **Using rmake.py directly:**
   ```
   python3 rmake.py [options]
   ```

   **Using CMake directly:**
   ```
   mkdir build && cd build
   cmake ..
   make -j$(nproc)
   ```

3. Find the built library in the output directory (default: `./build/release/rocblas-install`)

### Key Build Options

The most common build options can be specified either to install.sh, rmake.py, or directly to CMake:

| Option | Description | Default |
|--------|-------------|---------|
| `--build_dir` | Directory for build files | `./build` |
| `-c`, `--clients` | Build benchmark and test clients | OFF |
| `-g`, `--debug` | Build in debug mode | OFF (Release) |
| `-i`, `--install` | Install library after building | OFF |
| `-a`, `--architecture` | Specify GPU architectures to build for | "all" |
| `-s`, `--static` | Build static libraries | OFF (shared) |
| `--no_tensile` | Build without Tensile integration | OFF (with Tensile) |
| `--no_hipblaslt` | Build without hipBLASLt | OFF (with hipBLASLt) |

Sources: [rmake.py:40-175](), [install.sh:280-339](), [CMakeLists.txt:80-142]()

### GPU Architecture Selection

rocBLAS can be built for specific AMD GPU architectures by specifying the `-a/--architecture` option:

```
./install.sh -a "gfx900;gfx906:xnack-;gfx908:xnack-"
```

The architecture list is specified in the CMakeLists.txt file and depends on the ROCm version. For example:

```
gfx900 - Vega 10
gfx906 - Vega 20
gfx908 - MI100
gfx90a - MI200 series
gfx1030 - RDNA2 (Navi 2x)
gfx1100 - RDNA3 (Navi 3x)
```

Setting this to "all" builds for all supported architectures. Setting it to "auto" builds only for the architectures detected on the build machine.

Sources: [CMakeLists.txt:84-113](), [rmake.py:49-51]()

## Dependencies

### Core Dependencies

- **ROCm Platform**: Foundation for GPU computing on AMD hardware
- **HIP Runtime**: HIP libraries and compiler
- **CMake**: Build system generator (minimum 3.16.8)
- **Python**: Required for build scripts (Python 3)

### Optional Dependencies

- **Tensile**: High-performance GEMM implementation for AMD GPUs
- **hipBLASLt**: Lightweight BLAS-like library for AMD GPUs
- **BLAS Library**: Required for reference implementations in testing (BLIS or OpenBLAS)
- **GTest**: Google Test framework for unit testing

### Tensile Integration

Tensile provides optimized matrix multiplication kernels for AMD GPUs. The integration works in two ways:

1. **Default mode**: Tensile is downloaded and built during the rocBLAS build process
2. **Local development mode**: A local Tensile directory can be specified with `--test_local_path`

The Tensile version is controlled by:
- `tensile_tag.txt`: Specifies the Git commit hash to use
- `CMakeLists.txt`: Specifies the Tensile version number

```mermaid
flowchart TD
    subgraph "Tensile Integration"
        tensileBuild["TensileCreateLibraryFiles()"]
        TensileLib["TensileHost Library"]
        tensileTag["tensile_tag.txt"]
        tensileVer["TENSILE_VERSION in CMakeLists.txt"]
    end
    
    subgraph "rocBLAS Build"
        rocBuild["rocBLAS Library Build"]
        gemm["GEMM Implementation"]
    end
    
    tensileTag --> tensileBuild
    tensileVer --> tensileBuild
    tensileBuild --> TensileLib
    TensileLib --> rocBuild
    rocBuild --> gemm
```

Sources: [CMakeLists.txt:182-208](), [library/src/CMakeLists.txt:33-109](), [tensile_tag.txt:1]()

## Building Client Applications

rocBLAS includes several client applications for benchmarking, testing, and examples.

### Types of Clients

1. **Benchmarks**: Performance measurement tools
2. **Tests**: Correctness verification tests
3. **Samples**: Example code demonstrating library usage

### Building Clients

To build the client applications:

```
./install.sh -c    # Build with clients
```

or using rmake.py:
```
python3 rmake.py --clients
```

Client binaries are placed in `<build_dir>/release/clients/staging`.

### Client Build Configuration

Client applications have their own CMake configuration in the `clients/` directory:

- `clients/CMakeLists.txt`: Main client build configuration
- `clients/benchmarks/CMakeLists.txt`: Benchmark-specific configuration
- `clients/gtest/CMakeLists.txt`: Test-specific configuration
- `clients/samples/CMakeLists.txt`: Sample code configuration

Clients require additional dependencies like Google Test and a reference BLAS implementation (BLIS or OpenBLAS).

Sources: [clients/CMakeLists.txt:22-263](), [clients/benchmarks/CMakeLists.txt:22-113](), [clients/gtest/CMakeLists.txt:22-216](), [clients/samples/CMakeLists.txt:22-127]()

## Testing Infrastructure

rocBLAS includes a comprehensive testing infrastructure with multiple test levels.

```mermaid
flowchart TD
    subgraph "Test Configuration"
        YAML["YAML Test Definitions"]
        gentest["rocblas_gentest.py"]
        testData["Generated Test Data"]
    end
    
    subgraph "Test Execution"
        rtest["rtest.py"]
        gtest["Google Test Framework"]
        rtestXML["rtest.xml Test Sets"]
    end
    
    subgraph "Test Categories"
        smoke["Smoke Tests"]
        quick["Quick Tests"]
        nightly["Nightly Tests"]
        reg["Regression Tests"]
    end
    
    YAML --> gentest
    gentest --> testData
    testData --> gtest
    rtestXML --> rtest
    rtest --> gtest
    gtest --> smoke
    gtest --> quick
    gtest --> nightly
    gtest --> reg
```

### Test Configuration

Tests are defined in YAML files and processed by `rocblas_gentest.py` to generate test data. The main YAML files include:

- `rocblas_common.yaml`: Common definitions
- `rocblas_template.yaml`: Function templates
- `rocblas_smoke.yaml`: Minimal smoke tests
- `rocblas_gtest.yaml`: Main test suite

### Running Tests

Tests can be run using the `rtest.py` script or directly using the built test binaries:

```
cd <build_dir>/release/clients/staging
./rtest.py -t smoke    # Run smoke tests
./rocblas-test --gtest_filter=*quick*  # Run quick tests
```

Test sets are defined in `rtest.xml` and include options for smoke, regression, nightly, and other test categories.

Sources: [clients/common/rocblas_gentest.py:22-100](), [rtest.py:22-60](), [rtest.xml:1-30](), [clients/gtest/rocblas_gtest.yaml:1-6](), [clients/include/rocblas_smoke.yaml:1-50]()

## Packaging and Installation

rocBLAS can be packaged for distribution in various formats.

### Package Generation

To generate installable packages:

```
./install.sh -i    # Build and install
```

This will create DEB/RPM packages on Linux, depending on the distribution.

### Installation Structure

The installation includes:

- Headers in `${CMAKE_INSTALL_PREFIX}/include/rocblas/`
- Libraries in `${CMAKE_INSTALL_PREFIX}/lib/`
- Clients (if built) in `${CMAKE_INSTALL_PREFIX}/bin/`
- Tensile library files (if built with Tensile) in `${CMAKE_INSTALL_PREFIX}/lib/rocblas/`

### CMake Package Config

rocBLAS installs CMake package configuration files to make it easier for other projects to find and use rocBLAS:

- `rocblas-config.cmake`
- `rocblas-config-version.cmake`

Sources: [CMakeLists.txt:315-369](), [library/CMakeLists.txt:249-283](), [install.sh:540-577]()

## Advanced Topics

### Building for Multiple Architectures

rocBLAS supports building for multiple GPU architectures simultaneously:

```
./install.sh -a "gfx900;gfx906;gfx908"
```

### Static Library Build

To build rocBLAS as a static library:

```
./install.sh -s
```

### Code Coverage Build

For development and testing, rocBLAS supports code coverage builds:

```
python3 rmake.py --codecoverage --debug
```

### Custom Tensile Fork

For Tensile development, you can specify a custom fork and branch:

```
python3 rmake.py --fork MyGitHubUsername --branch my-feature-branch
```

Sources: [CMakeLists.txt:373-424](), [rmake.py:88-92](), [rmake.py:94-96]()

## Troubleshooting

### Common Build Issues

1. **CMake Version**: Ensure CMake 3.16.8 or newer is installed
2. **Missing Dependencies**: Run `./install.sh -d` to install required dependencies
3. **GPU Architecture Issues**: Specify the correct architecture with `-a/--architecture`
4. **Build Failures**: Check logs in the build directory for error details

### Getting Help

For build-related issues, refer to:
- GitHub Issues: Report problems on the rocBLAS repository
- ROCm Documentation: For information on ROCm installation and compatibility

Sources: [install.sh:455-480](), [rmake.py:450-475]()

---

