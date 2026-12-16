<!-- source: DeepWiki mcp.deepwiki.com · repo andreasfertig/cppinsights · page 5 Build System and CI/CD · fetched 2026-11-17 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitpod.yml](.gitpod.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [ClangCompat.h](ClangCompat.h)
- [Readme.md](Readme.md)
- [codecov.yml](codecov.yml)
- [docs/CMakeLists.txt](docs/CMakeLists.txt)
- [docs/Doxyfile.in](docs/Doxyfile.in)
- [docs/header.html](docs/header.html)
- [docs/style.css](docs/style.css)
- [scripts/llvm-coverage.py](scripts/llvm-coverage.py)
- [scripts/prepare-release.py](scripts/prepare-release.py)
- [tests/Readme.md](tests/Readme.md)
- [tests/runTest.py](tests/runTest.py)
- [version.h.in](version.h.in)

</details>



This page documents the build system and continuous integration/continuous deployment (CI/CD) pipeline for C++ Insights. It covers how the project is built, tested, and deployed, including the CMake build configuration, GitHub Actions workflows, and testing infrastructure.

## Build System Overview

C++ Insights uses CMake as its build system generator, enabling cross-platform builds. The project can be built either as a standalone project or inside the LLVM source tree.

```mermaid
flowchart TD
    A["Source Code"] -->|"Configured by"| B["CMakeLists.txt"]
    B -->|"Generates"| C["Build System"]
    C -->|"Builds"| D["insights executable"]
    
    subgraph "Build Options"
        E1["INSIGHTS_STRIP - Strip binary"]
        E2["INSIGHTS_STATIC - Static linking"]
        E3["INSIGHTS_COVERAGE - Code coverage"]
        E4["DEBUG - Debug build"]
        E5["INSIGHTS_USE_LIBCPP - Use libc++"]
        E6["INSIGHTS_TIDY - Run clang-tidy"]
    end
    
    subgraph "Build Dependencies"
        F1["LLVM"]
        F2["Clang"]
        F3["clangTooling"]
        F4["clangASTMatchers"]
    end
    
    B --> E1
    B --> E2
    B --> E3
    B --> E4
    B --> E5
    B --> E6
    
    F1 -->|"Required by"| C
    F2 -->|"Required by"| C
    F3 -->|"Required by"| C
    F4 -->|"Required by"| C
```

Sources: [CMakeLists.txt:1-860](), [Readme.md:117-182]()

### Build Configuration

The build is configured through CMake, which handles platform differences, compiler options, and dependencies. The minimum required CMake version is 3.20.

#### Key Build Options

| Option | Description | Default | 
|--------|-------------|---------|
| INSIGHTS_STRIP | Strip insights binary after build | ON |
| INSIGHTS_STATIC | Use static linking | OFF |
| INSIGHTS_COVERAGE | Enable code coverage | OFF |
| DEBUG | Enable debug build | OFF |
| INSIGHTS_TIDY | Run clang-tidy | OFF |
| INSIGHTS_IWYU | Run include-what-you-use | OFF |
| INSIGHTS_USE_LIBCPP | Use libc++ instead of libstdc++ | OFF |
| INSIGHTS_USE_SYSTEM_INCLUDES | Elevate includes to system includes | ON |

Sources: [CMakeLists.txt:15-31](), [CMakeLists.txt:164-174]()

### Building Inside vs. Outside LLVM

C++ Insights can be built either inside the LLVM source tree (as part of the Clang tools) or as a standalone project. The build process differs slightly for each approach.

#### Building Outside LLVM

When building outside the LLVM tree, the build system needs to find a Clang installation in the search path:

```bash
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G"Ninja" ../cppinsights
ninja
```

The build system will locate the required LLVM/Clang headers and libraries using the `llvm-config` tool, which must be available in the path. It then configures the build accordingly, linking against the necessary LLVM and Clang libraries.

Sources: [CMakeLists.txt:60-265](), [Readme.md:134-144]()

#### Building Inside LLVM

Building inside the LLVM source tree uses the `LLVM_EXTERNAL_PROJECTS` option:

```bash
git clone https://github.com/llvm/llvm-project.git
git clone https://github.com/andreasfertig/cppinsights.git
mkdir build && cd build
cmake -G Ninja -D=CMAKE_BUILD_TYPE=Release -DLLVM_EXTERNAL_PROJECTS=cppinsights -DLLVM_EXTERNAL_CPPINSIGHTS_SOURCE_DIR=<PATH/TO/cppinsights> ../llvm-project/llvm
ninja
```

This approach integrates C++ Insights as an external project within the LLVM build system, simplifying dependency management.

Sources: [CMakeLists.txt:38-54](), [CMakeLists.txt:421-426](), [Readme.md:146-159]()

## Build Targets

The build system defines several targets for building, testing, and maintaining the project.

```mermaid
flowchart LR
    A["insights"] -->|"Main target"| B["C++ Insights executable"]
    
    C1["tests"] -->|"Run all tests"| D["Test suite execution"]
    C2["update-tests"] -->|"Update failing tests"| D
    C3["docker-tests"] -->|"Run tests in Docker"| D
    
    E1["coverage"] -->|"Generate"| F["Coverage data"]
    E2["coverage-html"] -->|"Generate"| G["HTML coverage report"]
    
    H["doc"] -->|"Generate"| I["API documentation"]
    
    J1["docker-build"] -->|"Build in Docker"| K["Docker-based build"]
    J2["docker-coverage"] -->|"Run coverage in Docker"| K
    J3["docker-build-run"] -->|"Open shell in Docker"| K
```

Sources: [CMakeLists.txt:525-537](), [CMakeLists.txt:652-717](), [CMakeLists.txt:612-621](), [CMakeLists.txt:735-829]()

### Main Target

The primary build target is the `insights` executable, which performs the C++ source-to-source transformations. It's built from the core source files and linked with the necessary LLVM and Clang libraries.

Sources: [CMakeLists.txt:525-537](), [CMakeLists.txt:548-557]()

### Test Targets

Several targets are available for running tests:

- `tests` - Runs the full test suite
- `update-tests` - Updates failing tests with new expected output
- `docker-tests` - Runs tests in a Docker container for a consistent environment

The tests are executed using the Python script `tests/runTest.py`, which compares the transformed output against expected results.

Sources: [CMakeLists.txt:652-673](), [CMakeLists.txt:677-682]()

### Documentation Targets

The `doc` target generates API documentation using Doxygen:

Sources: [CMakeLists.txt:608-620](), [docs/Doxyfile.in:1-457]()

### Coverage Targets

For measuring code coverage:

- `coverage` - Generates coverage data
- `coverage-html` - Generates an HTML report of coverage data

These targets work with different coverage tools depending on the platform (gcov/lcov for GCC, llvm-cov for Clang).

Sources: [CMakeLists.txt:721-829](), [scripts/llvm-coverage.py:1-65]()

### Docker Targets

Several targets facilitate building and testing in Docker containers:

- `docker-build` - Builds C++ Insights in a Docker container
- `docker-coverage` - Runs coverage analysis in Docker
- `docker-build-run` - Opens a shell in the Docker container

Sources: [CMakeLists.txt:677-705]()

## CI/CD Pipeline with GitHub Actions

C++ Insights uses GitHub Actions for continuous integration and deployment. The workflow is defined in `.github/workflows/ci.yml`.

```mermaid
flowchart TD
    A["Push/PR to Repository"] -->|"Triggers"| B["GitHub Actions Workflow"]
    
    B -->|"Initial Check"| C["Format Check"]
    C -->|"If Passed"| D["Build Matrix"]
    
    D -->|"Build Platform"| E1["Linux Build (Docker)"]
    D -->|"Build Platform"| E2["macOS Build"]
    D -->|"Build Platform"| E3["Windows Build"]
    D -->|"Special Build"| E4["In-Source LLVM Build"]
    
    E1 -->|"Run Tests"| F1["Linux Tests"]
    E2 -->|"Run Tests"| F2["macOS Tests"]
    E3 -->|"Run Tests"| F3["Windows Tests"]
    
    E1 -->|"Generate"| G1["Linux Coverage"]
    E2 -->|"Generate"| G2["macOS Coverage"]
    E3 -->|"Generate"| G3["Windows Coverage"]
    
    G1 -->|"Upload to"| H["CodeCov"]
    G2 -->|"Upload to"| H
    G3 -->|"Upload to"| H
    
    F1 -->|"If main/tag"| I["Deploy"]
    F2 -->|"If main/tag"| I
    F3 -->|"If main/tag"| I
    
    I -->|"Create"| J1["GitHub Release"]
    I -->|"Generate"| J2["Documentation"]
    I -->|"Publish"| J3["Binary Distributions"]
```

Sources: [.github/workflows/ci.yml:1-785]()

### Workflow Structure

The CI/CD workflow consists of several main jobs:

1. **Format Check** - Verifies code formatting using clang-format
2. **Build** - Compiles on different platforms with various configurations
3. **Docker Build** - Builds in Linux Docker containers (including ARM64)
4. **In-Source Tree Build** - Tests building inside LLVM source tree
5. **Deploy** - Handles release creation and artifact publishing

Sources: [.github/workflows/ci.yml:22-57](), [.github/workflows/ci.yml:60-445](), [.github/workflows/ci.yml:451-635](), [.github/workflows/ci.yml:639-688](), [.github/workflows/ci.yml:692-789]()

### Build Matrix

The workflow uses matrix builds to test multiple configurations:

- **Operating Systems**: Ubuntu, macOS, Windows
- **Compilers**: GCC, Clang, MSVC
- **Build Types**: Release, Debug
- **Features**: Coverage, Static linking, libc++

For Linux builds, there's an additional architecture matrix for amd64 and arm64.

Sources: [.github/workflows/ci.yml:62-179](), [.github/workflows/ci.yml:458-514]()

### Testing in CI

The workflow runs the test suite on each platform, executing `insights` against test cases and comparing against expected output. For coverage builds, it also uploads reports to [codecov.io](https://codecov.io).

Sources: [.github/workflows/ci.yml:382-399](), [.github/workflows/ci.yml:402-426]()

### Deployment Process

When a push is made to the main branch or a tag is created, the workflow:

1. Creates GitHub releases with binary artifacts
2. Generates and publishes documentation to GitHub Pages
3. Notifies other repositories through GitHub repository dispatch events

The release process uses the `tag_name` derived from either the tag name (for tagged releases) or "continuous" (for main branch builds).

Sources: [.github/workflows/ci.yml:692-789]()

## Test Framework

C++ Insights uses a custom testing framework to verify code transformations. The framework is implemented in Python.

```mermaid
flowchart TD
    A["Test Input (.cpp)"] -->|"Processed by"| B["insights binary"]
    B -->|"Produces"| C["Transformed Output"]
    
    C -->|"Compared with"| D["Expected Output (.expect)"]
    D -->|"Match?"| E["Pass/Fail Report"]
    
    C -->|"Compiled by"| F["C++ Compiler"]
    F -->|"Success?"| G["Compile Pass/Fail"]
    
    H["Expected Compiler Error (.cerr)"] -.->|"Optional"| F
    
    subgraph "Test Execution"
        I["runTest.py"]
        I -->|"Executes"| B
        I -->|"Manages"| C
        I -->|"Performs"| D
        I -->|"Invokes"| F
        I -->|"Generates"| E
        I -->|"Checks"| G
    end
```

Sources: [tests/runTest.py:1-268](), [tests/Readme.md:1-61]()

### Test Architecture

Each test consists of a C++ source file (`.cpp`) and an expected output file (`.expect`). Optionally, a `.cerr` file may exist to capture expected compiler errors.

The test system:
1. Runs `insights` on the input file
2. Compares output with the expected file
3. Attempts to compile the transformed output
4. Reports pass/fail status for both transformation and compilation

Sources: [tests/runTest.py:42-116](), [tests/Readme.md:19-36]()

### Running Tests

Tests can be executed using:

```bash
cmake --build . --target tests
```

Or directly with the Python script:

```bash
./runTest.py --insights=PATH-TO-insights --cxx=PATH-TO-COMPILER TestFile.cpp
```

The test system is integrated with CI/CD, running on all platforms as part of the build process.

Sources: [tests/runTest.py:120-263](), [tests/Readme.md:3-16]()

### Updating Tests

When the expected output changes due to intentional changes in transformation behavior, tests can be updated:

```bash
cmake --build . --target update-tests
```

This updates failing tests with new expected output.

Sources: [tests/runTest.py:222-246](), [tests/Readme.md:51-60](), [CMakeLists.txt:664-673]()

## Version Management and Release Process

C++ Insights maintains version information in `version.h.in`, which is configured during the build process.

```mermaid
flowchart TD
    A["version.h.in"] -->|"Configured by"| B["CMake"]
    B -->|"Generates"| C["version.h"]
    
    D["git repository"] -->|"Extract Commit Hash"| B
    D -->|"Extract Repo URL"| B
    
    E["prepare-release.py"] -->|"Updates"| F1["version.h.in"]
    E -->|"Updates"| F2["CMakeLists.txt"]
    E -->|"Updates"| F3[".github/workflows/ci.yml"]
    
    G["Tag Creation"] -->|"Triggers"| H["CI/CD Workflow"]
    H -->|"Creates"| I["GitHub Release"]
    I -->|"Publishes"| J1["Binary Assets"]
    I -->|"Publishes"| J2["Documentation"]
```

Sources: [CMakeLists.txt:458-486](), [version.h.in:1-20](), [scripts/prepare-release.py:1-85]()

### Version Structure

Version numbers follow this pattern:
- `INSIGHTS_VERSION_MAJOR` - Major version (usually aligned with LLVM version)
- `INSIGHTS_VERSION_MINOR` - Minor version
- `INSIGHTS_VERSION_PATCH` - Patch version
- `INSIGHTS_VERSION_SUFFIX` - Version suffix (e.g., "git")

The build system also captures Git commit information and repository URL to include in the binary.

Sources: [CMakeLists.txt:129-144](), [CMakeLists.txt:458-476](), [version.h.in:4-7]()

### Release Preparation

The `prepare-release.py` script automates release preparation by:
1. Updating version numbers
2. Updating LLVM/Clang version requirements
3. Updating CI configuration to use new compiler versions
4. Creating a Git tag

Sources: [scripts/prepare-release.py:14-82]()

### Release Publishing

When a tag starting with `v_` is pushed, the CI/CD workflow:
1. Builds the project on all platforms
2. Runs tests to ensure quality
3. Creates a GitHub release with generated artifacts
4. Updates documentation on GitHub Pages

Sources: [.github/workflows/ci.yml:692-789]()

## Additional Build Configurations

### Building with Docker

Docker can be used for development and testing in a consistent environment:

```bash
cmake --build . --target docker-build
```

This uses the `andreasfertig/cppinsights-builder` Docker image, which contains all required dependencies.

Sources: [CMakeLists.txt:677-705](), [.gitpod.yml:1-6]()

### Building on Windows

Windows builds use MSVC or Clang-CL as the compiler and have special configuration options:

```bash
cmake -G "Visual Studio 16 2019" -A x64 ../cppinsights
```

See [Readme_Windows.md]() for detailed Windows build instructions.

Sources: [CMakeLists.txt:94-107](), [CMakeLists.txt:314-352](), [Readme.md:121-123]()

### Building for ARM on macOS

For ARM-based Macs, an additional configuration is needed:

```bash
cmake -DCMAKE_OSX_ARCHITECTURES=arm64 ../cppinsights
```

Sources: [CMakeLists.txt:175-181](), [.github/workflows/ci.yml:85-85]()

## Summary

The C++ Insights build system and CI/CD pipeline provide a robust infrastructure for developing, testing, and deploying the project across multiple platforms. Key features include:

1. Flexible CMake-based build system supporting various compilers and configurations
2. Comprehensive GitHub Actions workflow for continuous integration and deployment
3. Extensive testing framework to ensure transformation correctness
4. Automated release process with binary distribution and documentation publishing
5. Support for code coverage and static analysis tools

This infrastructure allows contributors to focus on development while ensuring quality and stability across platforms.

---

