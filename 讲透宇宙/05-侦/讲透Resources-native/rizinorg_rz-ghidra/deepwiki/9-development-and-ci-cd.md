<!-- source: DeepWiki mcp.deepwiki.com · repo rizinorg/rz-ghidra · page 9 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.travis.yml](.travis.yml)

</details>



## Purpose and Scope

This document explains the continuous integration and development infrastructure for rz-ghidra. It covers the automated build, test, and deployment workflows that ensure code quality across multiple platforms and architectures. The CI/CD system validates every pull request and commit to the `dev` and `stable` branches, running comprehensive builds and tests on Linux, Windows, and various CPU architectures.

For information about the test suite structure and test cases themselves, see [Testing Infrastructure](#8). For build system configuration and compilation options, see [Build and Installation](#7).

---

## CI/CD System Overview

The rz-ghidra project uses two complementary continuous integration platforms to provide comprehensive platform and architecture coverage:

| CI Platform | Primary Use | Architectures Covered | Operating Systems |
|-------------|-------------|----------------------|-------------------|
| **GitHub Actions** | Main CI, Docker builds, Windows | x86_64 | Linux (Docker), Windows |
| **Travis CI** | Multi-architecture validation | x86_64, ARM64, S390X, PPC64LE | Linux (Ubuntu Jammy) |

Both CI systems perform:
- Full source checkout with submodule initialization
- Rizin dependency installation and build
- rz-ghidra compilation with various configurations
- Test suite execution

**CI/CD Workflow**

```mermaid
flowchart TB
    Trigger["Push or Pull Request<br/>(dev/stable branches)"]
    
    subgraph "GitHub Actions Workflow"
        GH_Matrix["Build Matrix:<br/>- Bullseye/default<br/>- Arch/GENERATE_PARSERS"]
        GH_Docker["Docker Build<br/>Dockerfile.bullseye<br/>Dockerfile.arch"]
        GH_Script["scripts/ci-script<br/>(with matrix args)"]
        GH_Test["Run Test Suite"]
    end
    
    subgraph "Travis CI Workflow"
        TR_Matrix["Architecture Matrix:<br/>x86_64, ARM64,<br/>S390X, PPC64LE"]
        TR_Rizin["Build Rizin<br/>from source (Meson)"]
        TR_Build["CMake Build<br/>BUILD_SLEIGH_PLUGIN=ON"]
        TR_Test["Run Test Suite"]
    end
    
    subgraph "Windows Build (GitHub)"
        WIN_Setup["Setup MSVC<br/>Install Meson/Ninja"]
        WIN_Rizin["Build Rizin"]
        WIN_RzGhidra["Build rz-ghidra<br/>CMake + Ninja"]
        WIN_Install["Install Artifacts"]
    end
    
    Trigger --> GH_Matrix
    Trigger --> TR_Matrix
    Trigger --> WIN_Setup
    
    GH_Matrix --> GH_Docker
    GH_Docker --> GH_Script
    GH_Script --> GH_Test
    
    TR_Matrix --> TR_Rizin
    TR_Rizin --> TR_Build
    TR_Build --> TR_Test
    
    WIN_Setup --> WIN_Rizin
    WIN_Rizin --> WIN_RzGhidra
    WIN_RzGhidra --> WIN_Install
    
    GH_Test --> Success["CI Success"]
    TR_Test --> Success
    WIN_Install --> Success
    
    Success --> Report["Status Report<br/>to GitHub"]
```

**Sources:** [.github/workflows/ci.yml:1-87](), [.travis.yml:1-64]()

---

## GitHub Actions Workflow

The GitHub Actions configuration in [.github/workflows/ci.yml]() defines the primary CI workflow, executing on every push and pull request to the `dev` and `stable` branches.

### Workflow Configuration

**Environment Variables:**

```yaml
ARTIFACT_NAME: rz-ghidra-git
RIZIN_INSTALL_PREFIX: ${{ github.workspace }}/rizin-prefix
CUTTER_INSTALL_PATH: ${{ github.workspace }}/cutter
RIZIN_PLUGIN_PATH: /rizin/lib/plugins
CUTTER_PLUGIN_PATH: /cutter/plugins/native
```

These variables establish consistent paths across all jobs for dependency installation and plugin deployment [.github/workflows/ci.yml:10-14]().

### Build Matrix Strategy

The workflow uses a matrix strategy to test multiple configurations:

| Configuration | Docker Image | CMake Arguments | Purpose |
|---------------|--------------|-----------------|---------|
| **Bullseye/default** | `bullseye` | (none) | Standard Debian build with default options |
| **Arch/GENERATE_PARSERS** | `arch` | `-DGENERATE_PARSERS=ON`<br/>`-DBUILD_DECOMPILE_EXECUTABLE=ON`<br/>`-DBUILD_DECOMPILE_CLI_EXECUTABLE=ON` | Validates parser generation and builds optional executables |

**Sources:** [.github/workflows/ci.yml:18-27]()

### Docker-Based Linux Builds

The Linux builds execute inside Docker containers to ensure reproducible build environments. Each job performs:

1. **Repository checkout with submodules** [.github/workflows/ci.yml:31-35]()
2. **Docker image build** using architecture-specific Dockerfiles [.github/workflows/ci.yml:36-37]()
3. **Build and test execution** via the `scripts/ci-script` wrapper [.github/workflows/ci.yml:38-39]()

**Docker Build Process:**

```mermaid
flowchart LR
    Checkout["git checkout<br/>git submodule init/update"]
    BuildImg["docker build<br/>-f Dockerfile.$matrix.image"]
    RunBuild["docker run<br/>/build mounted"]
    CIScript["scripts/ci-script<br/>$matrix.args"]
    Tests["make test"]
    
    Checkout --> BuildImg
    BuildImg --> RunBuild
    RunBuild --> CIScript
    CIScript --> Tests
```

**Sources:** [.github/workflows/ci.yml:30-39]()

### Windows Build Configuration

The Windows build job differs significantly from Linux, as it doesn't use Docker. Instead, it:

1. **Sets up the MSVC toolchain** using `ilammy/msvc-dev-cmd@v1` with x64 architecture [.github/workflows/ci.yml:48-50]()
2. **Installs Python dependencies** (pip, meson, ninja, PyYAML) [.github/workflows/ci.yml:51-54]()
3. **Builds Rizin from source** using Meson and Ninja [.github/workflows/ci.yml:55-71]()
4. **Builds rz-ghidra** using CMake and Ninja with specific configurations [.github/workflows/ci.yml:72-86]()

**Windows Build Configuration:**

```cmake
cmake .. -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH="$RIZIN_INSTALL_PREFIX;..." \
  -DCMAKE_INSTALL_PREFIX=$ARTIFACT_PATH \
  -DBUILD_CUTTER_PLUGIN=OFF \
  -DBUILD_SLEIGH_PLUGIN=OFF \
  -DRIZIN_INSTALL_PLUGDIR=$RIZIN_PLUGIN_PATH
```

Note that both the Cutter plugin and Sleigh plugin are disabled on Windows [.github/workflows/ci.yml:83]().

**Sources:** [.github/workflows/ci.yml:40-86]()

---

## Travis CI Configuration

Travis CI provides multi-architecture Linux testing on platforms not easily available in GitHub Actions. The configuration in [.travis.yml]() focuses on validating rz-ghidra across diverse CPU architectures.

### Architecture Matrix

The build matrix includes four architectures:

| Architecture | Travis Arch | Distribution | Purpose |
|--------------|-------------|--------------|---------|
| **X86_64** | (default) | Ubuntu Jammy | Standard Intel/AMD 64-bit |
| **S390X** | `s390x` | Ubuntu Jammy | IBM System z (mainframe) |
| **PPC64** | `ppc64le` | Ubuntu Jammy | PowerPC 64-bit Little Endian |
| **ARM64** | `arm64` | Ubuntu Jammy | ARM 64-bit (AArch64) |

**Sources:** [.travis.yml:10-25]()

### Travis Build Pipeline

**Dependency Installation:**

Travis installs system packages via APT and Python packages via pip:

```yaml
addons:
  apt:
    packages:
      - python3-pip
      - python3-setuptools
      - ninja-build
      - qtbase5-dev
      - libgl1-mesa-dev
```

**Sources:** [.travis.yml:27-34]()

**Build Steps:**

```mermaid
flowchart TD
    InstallMeson["pip3 install meson"]
    CloneRizin["git clone rizin"]
    BuildRizin["meson setup build<br/>ninja<br/>ninja install"]
    CMakeConfig["cmake<br/>-DBUILD_SLEIGH_PLUGIN=ON<br/>-DBUILD_CUTTER_PLUGIN=OFF"]
    Make["make -j4<br/>make install"]
    SetupEnv["export LD_LIBRARY_PATH<br/>export PATH<br/>export RZ_LIBR_PLUGINS"]
    RunTests["cd test<br/>make"]
    
    InstallMeson --> CloneRizin
    CloneRizin --> BuildRizin
    BuildRizin --> CMakeConfig
    CMakeConfig --> Make
    Make --> SetupEnv
    SetupEnv --> RunTests
```

**Sources:** [.travis.yml:39-63]()

### Key Configuration Differences

Travis CI builds differ from GitHub Actions in several ways:

| Aspect | Travis CI | GitHub Actions |
|--------|-----------|----------------|
| Sleigh Plugin | `BUILD_SLEIGH_PLUGIN=ON` | (varies by matrix) |
| Cutter Plugin | `BUILD_CUTTER_PLUGIN=OFF` | `OFF` on Windows, varies on Linux |
| Rizin Source | Clones from GitHub | Depends on Docker image |
| Build Tool | Make (Unix Makefiles) | Ninja (all platforms) |
| Primary Focus | Multi-architecture validation | Docker reproducibility + Windows |

**Sources:** [.travis.yml:48-58](), [.github/workflows/ci.yml:83]()

---

## Docker Build Environments

While the Dockerfiles themselves aren't included in the provided files, the CI configuration references them and provides insight into their structure.

### Docker Image Types

The GitHub Actions workflow references two Docker images:

**Dockerfile.bullseye:**
- Based on Debian Bullseye (stable)
- Used for default build configuration testing
- Likely includes pre-installed Rizin and build dependencies

**Dockerfile.arch:**
- Based on Arch Linux (rolling release)
- Used for testing parser generation and optional executables
- Validates compatibility with bleeding-edge toolchains

**Sources:** [.github/workflows/ci.yml:22-27]()

### Docker Execution Pattern

The Docker execution follows a consistent pattern:

```bash
cd scripts && docker build -t rz-ghidra . -f Dockerfile.${{ matrix.image }}
docker run --rm -v "`pwd`:/build" -t rz-ghidra /bin/bash -c "cd /build && scripts/ci-script ${{ matrix.args }}"
```

This approach:
1. Builds the Docker image in the `scripts/` directory
2. Mounts the current working directory (repository root) to `/build` inside the container
3. Executes `scripts/ci-script` with matrix-specific arguments
4. Automatically removes the container after execution (`--rm`)

**Sources:** [.github/workflows/ci.yml:36-39]()

### CI Script Abstraction

The `scripts/ci-script` wrapper abstracts the build and test process, accepting CMake arguments as parameters. This allows the same Docker images to test different build configurations through command-line arguments:

```bash
scripts/ci-script                              # Default configuration
scripts/ci-script -DGENERATE_PARSERS=ON ...    # Parser generation configuration
```

**Sources:** [.github/workflows/ci.yml:39]()

---

## CI/CD Coverage Matrix

The combined GitHub Actions and Travis CI infrastructure provides comprehensive coverage:

**Platform and Architecture Coverage:**

```mermaid
graph TB
    subgraph "Operating Systems"
        Linux["Linux"]
        Windows["Windows"]
    end
    
    subgraph "Linux Distributions"
        Bullseye["Debian Bullseye"]
        Arch["Arch Linux"]
        Jammy["Ubuntu Jammy"]
    end
    
    subgraph "CPU Architectures"
        X86["x86_64"]
        ARM["ARM64/AArch64"]
        S390["S390X"]
        PPC["PPC64LE"]
    end
    
    subgraph "Build Configurations"
        Default["Default Build"]
        Parser["GENERATE_PARSERS=ON"]
        Executables["BUILD_*_EXECUTABLE=ON"]
        SleighPlugin["BUILD_SLEIGH_PLUGIN=ON"]
    end
    
    subgraph "CI Systems"
        GHA["GitHub Actions"]
        Travis["Travis CI"]
    end
    
    GHA --> Linux
    GHA --> Windows
    Travis --> Linux
    
    Linux --> Bullseye
    Linux --> Arch
    Linux --> Jammy
    
    Windows --> X86
    Bullseye --> X86
    Arch --> X86
    Jammy --> X86
    Jammy --> ARM
    Jammy --> S390
    Jammy --> PPC
    
    GHA --> Default
    GHA --> Parser
    GHA --> Executables
    Travis --> SleighPlugin
```

**Build Configuration Matrix:**

| Platform | OS/Dist | Arch | Sleigh Plugin | Cutter Plugin | Parser Gen | Executables |
|----------|---------|------|---------------|---------------|------------|-------------|
| GitHub Actions | Debian Bullseye | x86_64 | (default) | (default) | No | No |
| GitHub Actions | Arch Linux | x86_64 | (default) | (default) | **Yes** | **Yes** |
| GitHub Actions | Windows | x86_64 | **Off** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | x86_64 | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | ARM64 | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | S390X | **On** | **Off** | No | No |
| Travis CI | Ubuntu Jammy | PPC64LE | **On** | **Off** | No | No |

**Sources:** [.github/workflows/ci.yml:18-87](), [.travis.yml:10-64]()

---

## Dependency Management in CI

Both CI systems must build or install Rizin before building rz-ghidra. The approaches differ:

### GitHub Actions: Docker Pre-Built

The Docker images likely contain pre-built Rizin installations, making builds faster. The Windows job explicitly builds Rizin from source during CI [.github/workflows/ci.yml:55-71]().

### Travis CI: Build from Source

Travis CI always clones and builds Rizin from source:

```yaml
install:
  - pip3 install meson
  - git clone --depth 1 https://github.com/rizinorg/rizin
  - cd rizin && mkdir build && cd build
  - meson --prefix="$INSTALL_PREFIX" ..
  - ninja
  - ninja install
```

This ensures Travis tests against the latest Rizin development version, catching integration issues early.

**Sources:** [.travis.yml:39-46]()

### Runtime Library Configuration

Travis CI explicitly configures runtime library paths after installation:

```bash
export LD_LIBRARY_PATH="$INSTALL_PREFIX/lib:$INSTALL_PREFIX/lib/x86_64-linux-gnu:$LD_LIBRARY_PATH"
export PATH="$INSTALL_PREFIX/bin:$PATH"
export RZ_LIBR_PLUGINS="$INSTALL_PREFIX/share/rizin/plugins"
```

This ensures the test suite finds both Rizin libraries and installed plugins [.travis.yml:59-61]().

**Sources:** [.travis.yml:59-61]()

---

## Test Execution Integration

Both CI systems integrate with the test suite documented in [Testing Infrastructure](#8). The test execution patterns differ slightly:

**GitHub Actions:**
- Tests run inside `scripts/ci-script` (implementation not shown in provided files)
- Executed within Docker containers with mounted source directory

**Travis CI:**
- Tests run via `make` in the `test/` directory [.travis.yml:62-63]()
- Direct execution on the Travis CI runner (no containerization)

The test suite itself contains:
- 370+ decompilation tests ([Decompilation Tests](#8.2))
- Multi-architecture disassembly and analysis tests ([Assembly and Analysis Tests](#8.3))

**Sources:** [.travis.yml:62-63](), [.github/workflows/ci.yml:39]()

---

## Branch Strategy

Both CI systems are configured to run only on specific branches:

- **`dev`**: Development branch for active work
- **`stable`**: Stable release branch

This selective execution prevents unnecessary CI runs on feature branches while ensuring all code merged to main branches is validated.

**Sources:** [.github/workflows/ci.yml:3-7](), [.travis.yml:3-6]()

---

## CI/CD Best Practices Implemented

The rz-ghidra CI/CD infrastructure demonstrates several best practices:

1. **Multi-platform validation**: Covers Linux, Windows, x86_64, ARM64, S390X, and PPC64LE
2. **Matrix testing**: Tests multiple build configurations (default, parser generation, executables)
3. **Reproducible builds**: Docker-based builds ensure consistent environments
4. **Dependency isolation**: Each job uses isolated installation prefixes
5. **Comprehensive testing**: Runs full test suite on every platform
6. **Fast feedback**: Uses `fail-fast: false` to see all failures, not just the first [.github/workflows/ci.yml:19]()
7. **Submodule management**: Properly initializes Git submodules before build [.github/workflows/ci.yml:32-35]()
8. **Artifact naming**: Consistent artifact naming scheme (`rz-ghidra-git`) [.github/workflows/ci.yml:10]()

**Sources:** [.github/workflows/ci.yml:1-87](), [.travis.yml:1-64]()

---

