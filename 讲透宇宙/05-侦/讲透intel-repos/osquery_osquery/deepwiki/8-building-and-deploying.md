<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 8 Building and Deploying · fetched 2026-11-19 -->

# Building and Deploying

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/wiki/development/building.md](docs/wiki/development/building.md)
- [docs/wiki/installation/install-macos.md](docs/wiki/installation/install-macos.md)
- [libraries/cmake/formula/modules/utils.cmake](libraries/cmake/formula/modules/utils.cmake)
- [osquery/CMakeLists.txt](osquery/CMakeLists.txt)
- [osquery/config/CMakeLists.txt](osquery/config/CMakeLists.txt)
- [osquery/core/CMakeLists.txt](osquery/core/CMakeLists.txt)
- [osquery/database/CMakeLists.txt](osquery/database/CMakeLists.txt)
- [osquery/devtools/CMakeLists.txt](osquery/devtools/CMakeLists.txt)
- [osquery/dispatcher/CMakeLists.txt](osquery/dispatcher/CMakeLists.txt)
- [osquery/events/CMakeLists.txt](osquery/events/CMakeLists.txt)
- [osquery/filesystem/CMakeLists.txt](osquery/filesystem/CMakeLists.txt)
- [osquery/logger/CMakeLists.txt](osquery/logger/CMakeLists.txt)
- [osquery/registry/CMakeLists.txt](osquery/registry/CMakeLists.txt)
- [osquery/tables/CMakeLists.txt](osquery/tables/CMakeLists.txt)
- [tools/ci/Makefile](tools/ci/Makefile)
- [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile](tools/ci/osquery-ubuntu20.04-toolchain.dockerfile)
- [tools/ci/scripts/install_openssl_formula_dependencies.ps1](tools/ci/scripts/install_openssl_formula_dependencies.ps1)
- [tools/deployment/certs.pem](tools/deployment/certs.pem)
- [tools/wel/osquery.rc.in](tools/wel/osquery.rc.in)
- [tools/windows_resources.rc.in](tools/windows_resources.rc.in)

</details>



This page provides detailed information about how to build osquery from source code and create deployment packages for various platforms. It covers the build system architecture, platform-specific build requirements, third-party dependency management, and packaging processes.

For information about deploying osquery in production environments, see [Command-line Tools](#6).

## Build System Architecture

The osquery build system uses CMake to manage the build process across multiple platforms (Linux, macOS, and Windows). The system handles source code compilation, third-party dependency management, and packaging for distribution.

```mermaid
flowchart TB
    subgraph "Source Code"
        src["Source Files"]
        specs["Table Specifications"]
        libs["Third-Party Libraries"]
    end
    
    subgraph "Build System"
        cmake["CMake Configuration"]
        codegen["Code Generation"]
        compiler["Compiler"]
        linker["Linker"]
    end
    
    subgraph "Artifacts"
        exec["Executables
        (osqueryi, osqueryd)"]
        packs["Query Packs"]
        certs["Certificate Store"]
        libs_built["Compiled Libraries"]
    end
    
    subgraph "Packaging"
        package["Packaging Tools"]
        deb["DEB Package"]
        rpm["RPM Package"]
        msi["MSI Package"]
        pkg["macOS Package"]
    end
    
    src --> cmake
    specs --> codegen
    codegen --> src
    libs --> cmake
    cmake --> compiler
    compiler --> linker
    linker --> exec
    exec --> package
    packs --> package
    certs --> package
    libs_built --> package
    package --> deb
    package --> rpm
    package --> msi
    package --> pkg
```

Sources: [CMakeLists.txt:1-219](), [docs/wiki/development/building.md:1-484]()

## Build Prerequisites

osquery requires the following tools and dependencies to build from source:

| Requirement | Version | Notes |
|-------------|---------|-------|
| Git | ≥ 2.14.0 | For source control |
| CMake | ≥ 3.21.4 | Build system |
| Python 3 | Any recent version | Used in build scripts |
| C++ Compiler | LLVM/Clang 9.0.1 (Linux), MSVC v142 (Windows), AppleClang (macOS) | Platform-specific |

Additionally, osquery requires at least 8GB of system memory for building to prevent compiler crashes during compilation of third-party dependencies.

Sources: [docs/wiki/development/building.md:10-17]()

## Building from Source

### Linux

Building on Linux requires the osquery toolchain, which provides a consistent build environment:

```bash
# Install the prerequisites
sudo apt install --no-install-recommends git python3 bison flex make

# Download and install the osquery toolchain
export ARCH=$(uname -m)
wget https://github.com/osquery/osquery-toolchain/releases/download/1.1.0/osquery-toolchain-1.1.0-${ARCH}.tar.xz
sudo tar xvf osquery-toolchain-1.1.0-${ARCH}.tar.xz -C /usr/local

# Download and install a newer CMake
wget https://cmake.org/files/v3.21/cmake-3.21.4-linux-${ARCH}.tar.gz
sudo tar xvf cmake-3.21.4-linux-${ARCH}.tar.gz -C /usr/local --strip 1

# Build osquery
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -DOSQUERY_TOOLCHAIN_SYSROOT=/usr/local/osquery-toolchain ..
cmake --build . -j10 # where 10 is the number of parallel build jobs
```

Sources: [docs/wiki/development/building.md:19-52]()

### macOS

Building on macOS requires macOS 12 Monterey or newer and Xcode 14:

```bash
# Install prerequisites
xcode-select --install
brew install ccache git git-lfs cmake python clang-format flex bison

# Build osquery
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -DCMAKE_OSX_DEPLOYMENT_TARGET=10.15 -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ ..
cmake --build . -j $(sysctl -n hw.ncpu)
```

Note that on macOS, some features like EndpointSecurity require special entitlements and code signing. Without these, certain tables (`es_process_events` and `es_process_file_events`) will be disabled at runtime.

Sources: [docs/wiki/development/building.md:54-106]()

### Windows

Building on Windows requires Visual Studio 2019 and additional tools:

```powershell
# Build
git clone https://github.com/osquery/osquery
cd osquery
mkdir build; cd build
cmake -G "Visual Studio 16 2019" -A x64 ..
cmake --build . --config RelWithDebInfo -j10
```

Windows-specific prerequisites include:
- Visual Studio 2019 (Build Tools or Community edition)
- Windows 10 SDK
- Git for Windows
- Python 3 (64-bit)
- Wix Toolset (for packaging)
- Strawberry Perl (for OpenSSL)

Sources: [docs/wiki/development/building.md:126-176](), [tools/ci/scripts/install_openssl_formula_dependencies.ps1:1-26]()

## Third-Party Dependencies Management

osquery manages third-party dependencies through CMake's `find_package` mechanism. Dependencies are specified in the main CMakeLists.txt and imported based on the target platform.

```mermaid
flowchart LR
    subgraph "CMake Import System"
        libraries["Library Definitions"]
        import["importLibraries()"]
        register["Register Targets"]
        alias["Create Aliases"]
    end
    
    subgraph "Dependencies by Platform"
        common["Common Libraries
        - openssl
        - boost
        - gflags
        - rocksdb
        - sqlite
        - thrift"]
        
        linux["Linux-specific
        - libaudit
        - libudev
        - librpm
        - util-linux"]
        
        macos["macOS-specific
        - OpenBSM"]
        
        windows["Windows-specific
        - krabsetw (if ETW enabled)"]
    end
    
    libraries --> import
    import --> register
    register --> alias
    common --- import
    linux --- import
    macos --- import
    windows --- import
```

The dependency management process:

1. The main CMakeLists.txt defines a list of required libraries per platform
2. The `importLibraries()` function processes this list and uses `find_package()` to locate each dependency
3. Each dependency gets imported with a standard `thirdparty_*` naming convention
4. The build system links components against these standardized targets

Sources: [CMakeLists.txt:87-216](), [libraries/cmake/formula/modules/utils.cmake:1-50]()

## Building with Options

osquery provides several build options to customize the final binary:

| Option | Default | Description |
|--------|---------|-------------|
| `OSQUERY_BUILD_TESTS` | OFF | Build with tests |
| `OSQUERY_BUILD_AWS` | ON | Include AWS integrations |
| `OSQUERY_BUILD_BPF` | ON (Linux) | Include BPF and eBPF features |
| `OSQUERY_BUILD_ETW` | OFF (Windows) | Include Windows ETW support |
| `OSQUERY_BUILD_DPKG` | OFF | Include DPKG support |
| `OSQUERY_ENABLE_CLANG_TIDY` | OFF | Enable clang-tidy code analysis |

To enable an option, add it to the CMake configure command:

```bash
cmake -DOSQUERY_BUILD_TESTS=ON ..
```

Sources: [CMakeLists.txt:126-148](), [osquery/events/CMakeLists.txt:67-78](), [osquery/events/CMakeLists.txt:118-123]()

## Package Creation

The packaging process occurs in two steps:

1. Generate package data from the osquery build
2. Create the platform-specific packages using a separate repository ([osquery-packaging](https://github.com/osquery/osquery-packaging))

```mermaid
flowchart TD
    subgraph "Step 1: Create Package Data"
        build["Build osquery"]
        install["cmake --build . --target install"]
        data["Package Data Directory"]
    end
    
    subgraph "Step 2: Generate Package"
        repo["osquery-packaging repository"]
        config["Configure CMake with package type"]
        package["Create package"]
    end
    
    subgraph "Package Contents"
        executables["Executables:
        - osqueryd
        - osqueryi"]
        certs["Certificate Store"]
        packs["Query Packs"]
        augeas["Augeas Lenses"]
        scripts["Platform Scripts"]
        services["Service Definitions"]
    end
    
    build --> install
    install --> data
    data --> config
    repo --> config
    config --> package
    package --> executables
    package --> certs
    package --> packs
    package --> augeas
    package --> scripts
    package --> services
```

### Linux Packages (DEB/RPM)

To create Linux packages:

```bash
# Step 1: Create package data
mkdir package_data
export DESTDIR=$(pwd)/package_data
cmake --build . --target install

# Step 2: Generate packages (requires osquery-packaging repo)
git clone https://github.com/osquery/osquery-packaging
cd osquery-packaging
mkdir build && cd build

# For DEB package
cmake -DCPACK_GENERATOR=DEB \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ..

# For RPM package
cmake -DCPACK_GENERATOR=RPM \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ..

cmake --build . --target package
```

Sources: [docs/wiki/development/building.md:335-435]()

### macOS Packages

For macOS, the process is similar but uses the `productbuild` generator:

```bash
cmake -DCPACK_GENERATOR=productbuild \
  -DOSQUERY_PACKAGE_VERSION=${OSQUERY_VERSION} \
  -DOSQUERY_DATA_PATH=${DESTDIR} \
  ../osquery-packaging

cmake --build . --target package
```

The macOS package installs osquery as an app bundle at `/opt/osquery/lib/osquery.app` with symlinks to the binaries in `/usr/local/bin`.

Sources: [docs/wiki/development/building.md:458-472](), [docs/wiki/installation/install-macos.md:1-76]()

### Windows Packages (MSI)

For Windows MSI packages:

```powershell
cmake -DCPACK_GENERATOR=WIX ^
  -DOSQUERY_PACKAGE_VERSION=%OSQUERY_VERSION% ^
  -DOSQUERY_DATA_PATH=%DESTDIR% ^
  -DOSQUERY_BITNESS=64 ^
  ..\osquery-packaging

cmake --build . --config Release --target package
```

Windows packages also include resources like Windows Event Log formatting definitions.

Sources: [docs/wiki/development/building.md:437-456](), [osquery/main/CMakeLists.txt:71-76](), [tools/windows_resources.rc.in:1-56]()

## Testing the Build

osquery includes a comprehensive test suite that can be executed after building:

```bash
# Build with tests enabled
cmake -DOSQUERY_BUILD_TESTS=ON ..
cmake --build .

# Run all tests
cmake --build . --target test

# Or with more verbose output
CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test

# Run a specific test
ctest -R <testName> -V
```

For Windows, the process is slightly different:

```powershell
# Run tests
cmake --build . --config <RelWithDebInfo|Release|Debug> --target run_tests

# Run a specific test
$Env:GTEST_FILTER='windowsEventLog.*'
ctest -R tests_integration_tables-test -C RelWithDebInfo -V
```

Sources: [docs/wiki/development/building.md:178-233]()

## Code Formatting and Static Analysis

osquery uses various tools to maintain code quality:

1. **clang-format**: Used to format code
   ```bash
   # Check format
   cmake --build . --target format_check
   
   # Apply formatting
   cmake --build . --target format
   ```

2. **cppcheck**: Static analysis tool
   ```bash
   cmake --build . --target cppcheck
   ```

3. **clang-tidy**: More advanced static analysis (Linux only)
   ```bash
   # Configure with clang-tidy enabled
   cmake -DOSQUERY_ENABLE_CLANG_TIDY=ON ..
   
   # Optionally specify checks
   cmake -DOSQUERY_CLANG_TIDY_CHECKS=check1,check2 ..
   
   # Build (will run clang-tidy)
   cmake --build .
   ```

Sources: [docs/wiki/development/building.md:235-291]()

## Continuous Integration

osquery uses GitHub Actions for continuous integration, with separate workflows for different platforms. The CI system builds osquery with various configurations and runs the test suite to ensure compatibility.

For Linux CI, osquery uses a custom Docker container with the necessary build tools pre-installed:

```mermaid
flowchart TD
    subgraph "CI System"
        trigger["Commit/PR Trigger"]
        matrix["Build Matrix
        - Linux
        - macOS
        - Windows"]
        dependencies["Install Dependencies"]
        build["Build osquery"]
        test["Run Tests"]
        publish["Publish Artifacts"]
    end
    
    trigger --> matrix
    matrix --> dependencies
    dependencies --> build
    build --> test
    test --> publish
```

Sources: [tools/ci/Makefile:1-23](), [tools/ci/osquery-ubuntu20.04-toolchain.dockerfile:1-77]()

## Build Performance Considerations

When building osquery, consider these performance tips:

1. Use parallel builds with `-j N` where N is the number of CPU cores
2. Enable ccache by installing it before building to speed up rebuilds
3. Ensure at least 8GB of RAM to prevent compiler crashes
4. For faster testing, run specific tests rather than the full suite
5. Use a fast SSD for compilation to improve I/O performance

osquery's build system automatically configures ccache if available, which significantly reduces rebuild times.

Sources: [docs/wiki/development/building.md:474-484](), [cmake/ccache.cmake]()

---

