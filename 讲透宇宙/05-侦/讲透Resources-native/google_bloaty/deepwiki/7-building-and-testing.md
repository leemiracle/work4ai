<!-- source: DeepWiki mcp.deepwiki.com · repo google/bloaty · page 7 Building and Testing · fetched 2026-11-16 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [tests/lit.cfg](tests/lit.cfg)

</details>



This document provides a comprehensive guide to building Bloaty McBloatface from source and running its test suite. It covers build system configuration, dependencies, platform-specific instructions, and details about the testing infrastructure.

## Build System Overview

Bloaty uses CMake as its build system with support for multiple platforms including Linux, macOS, and Windows. The build system manages dependencies, configuration options, and generates the appropriate build files for your platform.

```mermaid
flowchart TD
    subgraph "Build System Structure"
        CMake["CMakeLists.txt"]
        CMake --> Dependencies["Third-party dependencies"]
        CMake --> BuildOptions["Build options"]
        CMake --> Targets["Build targets"]
        
        Targets --> Bloaty["bloaty executable"]
        Targets --> LibBloaty["libbloaty library"]
        Targets --> Tests["Test targets"]
        
        Dependencies --> RE2["RE2\n(regex library)"]
        Dependencies --> Capstone["Capstone\n(disassembly)"]
        Dependencies --> Protobuf["Protocol Buffers"]
        Dependencies --> Zlib["Zlib"]
        Dependencies --> Abseil["Abseil-cpp"]
        Dependencies --> Demumble["Demumble"]
        Dependencies --> GoogleTest["GoogleTest\n(for testing)"]
    end
```

Sources: [CMakeLists.txt:1-410](), [.gitmodules:1-22]()

### Requirements

To build Bloaty, you'll need:

1. A C++17 compatible compiler (GCC, Clang, or MSVC)
2. CMake 3.5 or newer
3. Git (for checking out submodules)
4. Python (for running tests)

Optional dependencies that will be used if found in the system:
- RE2 library
- Capstone library
- Protocol Buffers
- Zlib
- Abseil-cpp

Sources: [CMakeLists.txt:1-9](), [CMakeLists.txt:19-58]()

## Dependencies Management

Bloaty manages its dependencies through Git submodules and system packages. The build system will automatically look for system versions of the required libraries and use them if available. If not, it will use the bundled versions in the `third_party` directory.

```mermaid
flowchart TD
    subgraph "Dependency Management Flow"
        Start["CMake configuration"]
        Start --> CheckSystem["Check for system libraries"]
        CheckSystem --> Decision{"System library\navailable?"}
        Decision -->|Yes| UseSystem["Use system library"]
        Decision -->|No| UseSubmodule["Use bundled submodule"]
        
        subgraph "Git Submodules"
            Submodules["Initialization"]
            Submodules --> RE2Git["third_party/re2"]
            Submodules --> CapstoneGit["third_party/capstone"]
            Submodules --> ProtobufGit["third_party/protobuf"]
            Submodules --> ZlibGit["third_party/zlib"]
            Submodules --> AbseilGit["third_party/abseil-cpp"]
            Submodules --> GoogleTestGit["third_party/googletest"]
            Submodules --> DemumbleGit["third_party/demumble"]
        end
        
        UseSubmodule --> Submodules
    end
```

Sources: [CMakeLists.txt:68-72](), [CMakeLists.txt:103-163](), [.gitmodules:1-22]()

## Building Bloaty

### Basic Build Instructions

Here's how to build Bloaty from source:

```bash
# Clone the repository
git clone https://github.com/google/bloaty
cd bloaty

# Initialize submodules
git submodule update --init --recursive

# Create a build directory
mkdir build
cd build

# Configure with CMake
cmake ..

# Build
cmake --build .
```

Sources: [CMakeLists.txt:68-72](), [CMakeLists.txt:326-328]()

### Build Options

Bloaty provides several build options you can configure with CMake:

| Option | Default | Description |
|--------|---------|-------------|
| BLOATY_ENABLE_ASAN | OFF | Enable address sanitizer |
| BLOATY_ENABLE_UBSAN | OFF | Enable undefined behavior sanitizer |
| BLOATY_ENABLE_CMAKETARGETS | ON | Enable installing cmake target files |
| BLOATY_ENABLE_BUILDID | ON | Enable build id |
| BLOATY_ENABLE_RE2 | ON | Enable the support for regular expression functions |
| BLOATY_PREFER_SYSTEM_CAPSTONE | YES | Prefer to use the system capstone if available |

To use these options:

```bash
cmake -DBLOATY_ENABLE_ASAN=ON -DBLOATY_ENABLE_UBSAN=ON ..
```

Sources: [CMakeLists.txt:11-17](), [CMakeLists.txt:198-206]()

### Platform-Specific Instructions

#### Linux/Unix

On Linux, you can install system dependencies through your package manager:

```bash
# For Debian/Ubuntu
sudo apt-get install libz-dev libre2-dev libcapstone-dev libprotobuf-dev protobuf-compiler

# Then build with system libraries
cmake ..
```

Sources: [CMakeLists.txt:19-51]()

#### macOS

On macOS, you can use Homebrew to install dependencies:

```bash
brew install re2 capstone protobuf zlib

# Then build with system libraries
cmake ..
```

Sources: [CMakeLists.txt:19-51](), [.github/workflows/build.yml:58-106]()

#### Windows

On Windows, the build system will use the bundled submodules by default:

```bash
# Create a build directory
mkdir build
cd build

# Configure with CMake (select your Visual Studio version)
cmake -G "Visual Studio 17 2022" -A x64 ..

# Build
cmake --build . --config Release
```

Sources: [CMakeLists.txt:82-98](), [.github/workflows/build.yml:13-57]()

## Testing Framework

Bloaty uses multiple testing frameworks for different testing purposes:

```mermaid
flowchart TD
    subgraph "Bloaty Testing Architecture"
        TestSystem["Testing System"]
        TestSystem --> UnitTests["Unit Tests\n(GoogleTest)"]
        TestSystem --> IntegrationTests["Integration Tests\n(LLVM Integrated Tester)"]
        TestSystem --> FuzzTests["Fuzz Testing"]
        
        UnitTests --> RangeMapTest["range_map_test"]
        UnitTests --> BloatyTest["bloaty_test"]
        UnitTests --> BloatyTestPE["bloaty_test_pe"]
        UnitTests --> BloatyMiscTest["bloaty_misc_test"]
        
        IntegrationTests --> LIT["LIT\n(LLVM Integrated Tester)"]
        IntegrationTests --> FileCheck["FileCheck\n(validates test output)"]
        
        FuzzTests --> FuzzTest["fuzz_test"]
        FuzzTests --> FuzzTarget["fuzz_target"]
    end
```

Sources: [CMakeLists.txt:344-403](), [tests/lit.cfg:1-54]()

### Unit Tests (GoogleTest)

Bloaty uses GoogleTest for its unit testing framework. The main test targets are:

1. `range_map_test` - Tests for the RangeMap component
2. `bloaty_test` - Main tests for Bloaty functionality on ELF/Mach-O formats
3. `bloaty_test_pe` - Tests specific to PE file format
4. `bloaty_misc_test` - Miscellaneous tests

To run the unit tests:

```bash
# Build and run all tests
cmake --build . --target test

# Or run individual tests
./range_map_test
./bloaty_test
```

Sources: [CMakeLists.txt:373-402]()

### Integration Tests (LIT)

Bloaty uses LLVM's Integrated Tester (LIT) for integration testing, which requires:

1. Python
2. The LIT script
3. FileCheck utility (from LLVM)
4. yaml2obj utility (from LLVM)

To run the integration tests:

```bash
# Build and run LIT tests
cmake --build . --target check-bloaty
```

Sources: [CMakeLists.txt:347-365](), [tests/lit.cfg:1-54]()

### Fuzz Testing

Bloaty includes fuzz testing capabilities:

1. `fuzz_test` - Runs the fuzzer against a corpus of test files
2. `fuzz_target` - Target built for integration with libFuzzer or OSS-Fuzz

To run the fuzz tests:

```bash
# Run fuzz testing with the test corpus
./fuzz_test
```

Sources: [CMakeLists.txt:386-402](), [CMakeLists.txt:321-325]()

## Continuous Integration

Bloaty uses GitHub Actions for continuous integration to ensure code quality across multiple platforms.

```mermaid
flowchart TD
    subgraph "CI/CD Process"
        PR["Pull Request"]
        PR --> CITrigger["GitHub Actions Triggered"]
        
        CITrigger --> MatrixBuilds["Matrix Build Strategy"]
        
        MatrixBuilds --> Windows["Windows Builds\n(Win32, x64)"]
        MatrixBuilds --> MacOS["macOS Builds\n(default, fmodules)"]
        MatrixBuilds --> Ubuntu["Ubuntu Builds\n(GCC, Clang)"]
        
        Windows --> WinBuild["Build Bloaty"]
        Windows --> WinTest["Run Tests"]
        
        MacOS --> MacBuild["Build Bloaty"]
        MacOS --> MacTest["Run Tests"]
        
        Ubuntu --> UbuntuBuild["Build Bloaty"]
        Ubuntu --> UbuntuTest["Run Tests"]
        
        WinTest --> Results["CI Results"]
        MacTest --> Results
        UbuntuTest --> Results
    end
```

Sources: [.github/workflows/build.yml:1-157]()

### GitHub Actions Workflow

The CI pipeline performs the following steps for each platform:

1. Build LLVM tools needed for testing (FileCheck, yaml2obj)
2. Configure Bloaty with CMake
3. Build Bloaty
4. Run unit tests
5. Run integration tests with LIT

The workflow includes the following build matrices:

- **Windows**: Win32 and x64 architectures
- **macOS**: Default build and build with fmodules
- **Ubuntu**: Build with both GCC and Clang

Sources: [.github/workflows/build.yml:13-157]()

## Debugging and Advanced Options

### Sanitizer Support

Bloaty supports both Address Sanitizer (ASAN) and Undefined Behavior Sanitizer (UBSAN) for catching memory errors and undefined behavior:

```bash
# Enable sanitizers
cmake -DBLOATY_ENABLE_ASAN=ON -DBLOATY_ENABLE_UBSAN=ON ..
```

Sources: [CMakeLists.txt:198-206]()

### Custom Compilation Flags

You can pass custom compilation flags to the build process:

```bash
# With environment variables
CXXFLAGS="-fsanitize=address" cmake ..

# Or with CMake options
cmake -DCMAKE_CXX_FLAGS="-fsanitize=address" ..
```

Sources: [CMakeLists.txt:208-210]()

---

