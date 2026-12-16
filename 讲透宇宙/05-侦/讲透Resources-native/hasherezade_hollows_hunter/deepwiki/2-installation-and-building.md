<!-- source: DeepWiki mcp.deepwiki.com · repo hasherezade/hollows_hunter · page 2 Installation and Building · fetched 2026-11-16 -->

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.appveyor.yml](.appveyor.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)

</details>



This page provides detailed instructions for obtaining, building, and installing hollows_hunter. It covers system requirements, build dependencies, compilation steps, and testing procedures. For information about using the application after installation, please refer to the [Command Line Interface](#4) page.

## System Requirements and Dependencies

hollows_hunter is designed to run on Windows operating systems and requires several dependencies to build successfully.

### Platform Support

- Windows Vista or newer (required by ETW functionality)
- Both 32-bit (x86) and 64-bit (x64) architectures are supported

### Build Requirements

- **CMake** (version 3.0 or newer)
- **C++ Compiler** with C++11 support:
  - Microsoft Visual C++ (recommended)
  - MinGW-w64/GNU GCC (requires additional configuration)
- **Git** (for cloning the repository)

### External Dependencies

hollows_hunter depends on the following external libraries, which are included as submodules:

- **PE-sieve**: Core scanning engine for detecting malicious implants
- **ParamKit**: Parameter handling library
- **krabsetw**: ETW (Event Tracing for Windows) library (when ETW feature is enabled)

Sources: [CMakeLists.txt:35-36]()

## Obtaining the Source Code

To obtain the source code, clone the repository using Git:

```bash
git clone https://github.com/hasherezade/hollows_hunter.git
cd hollows_hunter
git submodule update --init --recursive
```

The last command is crucial as it initializes and updates the submodules (PE-sieve, ParamKit) that hollows_hunter depends on.

Sources: [.appveyor.yml:12]()

## Build Process

hollows_hunter uses CMake to generate build files for your platform. The following diagram illustrates the build process:

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Initialize Submodules"]
    B --> C["Configure with CMake"]
    C --> D["Build Project"]
    D --> E["Run Tests (Optional)"]
    E --> F["Install"]

    subgraph "Configuration Options"
        G["HH_BUILD_TESTING (ON/OFF)"]
        H["USE_ETW (ON/OFF)"]
        I["PESIEVE_AS_DLL (ON/OFF)"]
    end

    C --- G
    C --- H
    C --- I
```

Sources: [CMakeLists.txt:4-11](), [CMakeLists.txt:97-103]()

### Build Configuration Options

hollows_hunter provides several build options that can be configured:

| Option | Default | Description |
|--------|---------|-------------|
| `HH_BUILD_TESTING` | ON | Enable or disable building the test suite |
| `USE_ETW` | ON | Enable or disable Event Tracing for Windows functionality |
| `PESIEVE_AS_DLL` | - | Use PE-sieve as a DLL (if unset, PESIEVE_AS_STATIC_LIB is ON) |
| `PESIEVE_AS_STATIC_LIB` | - | Use PE-sieve as a static library (if unset, PESIEVE_AS_DLL is ON) |

Sources: [CMakeLists.txt:4-11](), [CMakeLists.txt:97-103]()

### Building with Visual Studio (Windows)

1. Create a build directory and navigate to it:

```bash
mkdir build
cd build
```

2. Configure the project with CMake for your architecture:

For 64-bit:
```bash
cmake .. -A x64
```

For 32-bit:
```bash
cmake .. -A Win32
```

3. Build the project:

```bash
cmake --build . --config Release
```

Replace `Release` with `Debug` for a debug build.

4. (Optional) Install the project:

```bash
cmake --build . --target install
```

Sources: [.appveyor.yml:28-38]()

### Building with MinGW/GCC (Windows)

hollows_hunter includes special configurations for GNU compilers:

1. Create a build directory and navigate to it:

```bash
mkdir build
cd build
```

2. Configure the project with CMake for MinGW:

```bash
cmake .. -G "MinGW Makefiles"
```

3. Build the project:

```bash
cmake --build .
```

Note that when building with GNU compilers, static linking options are available by enabling the `LINK_STATICALLY` option.

Sources: [CMakeLists.txt:14-32]()

## Project Structure and Build Components

The following diagram shows the main components and their relationships in the build system:

```mermaid
flowchart TD
    subgraph "Source Files"
        MainSrc["Main Source Files
        - main.cpp
        - hh_scanner.cpp
        - hh_params.cpp
        - hh_report.cpp"]
        
        Utilities["Utility Modules
        - term_util.cpp
        - suspend.cpp
        - process_privilege.cpp
        - time_util.cpp
        - strings_util.cpp"]
        
        ETWFiles["ETW Components
        - etw_listener.cpp
        - etw_settings.cpp"]
        
        Resources["Resource Files
        - hh_res.rc
        - hollows_hunter.manifest"]
    end
    
    subgraph "Dependencies"
        PESieve["PE-sieve Library"]
        ParamKit["ParamKit Library"]
        KrabsETW["krabsetw (ETW Library)"]
    end
    
    subgraph "Build System"
        CMake["CMakeLists.txt"]
        BuildOptions["Build Options"]
        Testing["Test Suite"]
    end
    
    MainSrc --> CMake
    Utilities --> CMake
    ETWFiles --> CMake
    Resources --> CMake
    
    CMake --> BuildOptions
    CMake --> Testing
    
    CMake --> PESieve
    CMake --> ParamKit
    ETWFiles --> KrabsETW
```

Sources: [CMakeLists.txt:46-94]()

## Testing

hollows_hunter includes a comprehensive test suite, which is enabled by default with the `HH_BUILD_TESTING` option. The test suite uses CTest and includes several tests to verify functionality:

1. **Basic Run Test** - Verifies that the application runs and displays help
2. **False Positives Test** - Checks that the scanner doesn't report false positives in a clean environment
3. **Caching Test** - Tests the caching functionality
4. **IAT Scan Test** - Tests Import Address Table scanning
5. **Hooks Scan Test** - Tests hooks detection
6. **Threads Scan Test** - Tests thread scanning functionality
7. **Code Pattern Scan Test** - Tests code pattern scanning without dumping

Running tests:

```bash
cd build
ctest -V
```

The `-V` flag provides verbose output showing all test details.

```mermaid
flowchart LR
    subgraph "Test Suite Structure"
        TestRuns["TestRuns
        Basic application running"]
        
        TestFalsePositives["TestFalsePositives
        Clean environment scan"]
        
        TestCaching["TestCaching
        Scanner caching feature"]
        
        TestIatScan["TestIatScan
        Import Address Table scanning"]
        
        TestHooksScan["TestHooksScan
        Hooks detection"]
        
        TestThreadsScan["TestThreadsScan
        Thread scanning"]
        
        TestCodeScan["TestCodeScanNoDump
        Code pattern scanning"]
    end
    
    CTest["CTest Runner"] --> TestRuns
    CTest --> TestFalsePositives
    CTest --> TestCaching
    CTest --> TestIatScan
    CTest --> TestHooksScan
    CTest --> TestThreadsScan
    CTest --> TestCodeScan
```

Sources: [CMakeLists.txt:129-159](), [.appveyor.yml:49]()

## Continuous Integration

hollows_hunter uses AppVeyor for continuous integration, which automatically builds and tests the project for different configurations.

### AppVeyor Build Matrix

The CI builds include:
- Both Release and Debug configurations
- Both x64 and x86 architectures
- Tests run with CTest after each build

The build artifacts (compiled binaries) are saved for each build.

Sources: [.appveyor.yml:1-59]()

## Documentation Generation

Documentation for hollows_hunter is generated using Doxygen and published to GitHub Pages automatically when changes are pushed to the master branch. This process is handled by GitHub Actions.

Sources: [.github/workflows/main.yml:1-39]()

## Troubleshooting Build Issues

If you encounter issues during the build process, consider the following:

1. **Missing Submodules**: Ensure you've initialized submodules with `git submodule update --init --recursive`
2. **CMake Version**: Make sure you're using CMake 3.0 or newer
3. **Compiler Compatibility**: Verify your compiler supports the required C++ features
4. **Build Directory**: Always build in a separate directory, not in the source directory

If building with MinGW/GCC, note the special configuration and linking options for this compiler family in the CMakeLists.txt file.

---

