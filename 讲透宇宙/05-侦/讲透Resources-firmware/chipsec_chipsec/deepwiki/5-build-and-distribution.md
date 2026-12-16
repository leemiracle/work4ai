<!-- source: DeepWiki mcp.deepwiki.com · repo chipsec/chipsec · page 5 Build and Distribution · fetched 2026-11-16 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/dependency-review.yml](.github/workflows/dependency-review.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [chipsec_tools/compression/Bra86.c](chipsec_tools/compression/Bra86.c)
- [chipsec_tools/compression/EfiCompressor.c](chipsec_tools/compression/EfiCompressor.c)
- [chipsec_tools/compression/Include/7zTypes.h](chipsec_tools/compression/Include/7zTypes.h)
- [chipsec_tools/compression/Include/Bra.h](chipsec_tools/compression/Include/Bra.h)
- [chipsec_tools/compression/setup.py](chipsec_tools/compression/setup.py)
- [chipsec_tools/log_parser/Dockerfile](chipsec_tools/log_parser/Dockerfile)
- [scripts/build_exe_win7-amd64.py](scripts/build_exe_win7-amd64.py)
- [scripts/build_exe_win7-x86.py](scripts/build_exe_win7-x86.py)
- [setup.py](setup.py)

</details>



This document covers CHIPSEC's comprehensive build and distribution system, including cross-platform compilation, CI/CD pipelines, packaging strategies, and security compliance measures. The build system handles Python packaging, kernel driver compilation, and multi-platform distribution through various channels including PyPI, standalone executables, and Linux package managers.

For information about kernel driver implementation details, see [Kernel Drivers](#2.4). For platform-specific configuration during build processes, see [Platform Configuration](#4.2).

## Build System Architecture

CHIPSEC employs a sophisticated build system centered around a custom `setup.py` implementation that handles cross-platform compilation, driver building, and packaging. The system supports multiple build targets and distribution methods while maintaining compatibility across Linux, Windows, and EFI environments.

```mermaid
graph TD
    subgraph "Main Build Entry Points"
        SETUP["setup.py"]
        BUILD_WIN_AMD64["scripts/build_exe_win7-amd64.py"]
        BUILD_WIN_X86["scripts/build_exe_win7-x86.py"]
    end
    
    subgraph "Custom Build Commands"
        BUILD_EXT["build_ext"]
        INSTALL_CMD["install"]
        BUILD_CMD["build"]
        SDIST_CMD["sdist"]
    end
    
    subgraph "Platform-Specific Builders"
        LINUX_DRIVER["_build_linux_driver()"]
        WIN_DRIVER["_build_all_win_drivers()"]
        EFI_COMPRESSION["EfiCompressor Extension"]
    end
    
    subgraph "Build Artifacts"
        KERNEL_MODULE["chipsec.ko"]
        WIN_DRIVERS["chipsec_hlpr.sys<br/>pcifilter drivers"]
        PYTHON_PKG["Python Package"]
        WIN_EXE["Windows Executables"]
    end
    
    SETUP --> BUILD_EXT
    SETUP --> INSTALL_CMD
    SETUP --> BUILD_CMD
    SETUP --> SDIST_CMD
    
    BUILD_EXT --> LINUX_DRIVER
    BUILD_EXT --> WIN_DRIVER
    BUILD_EXT --> EFI_COMPRESSION
    
    LINUX_DRIVER --> KERNEL_MODULE
    WIN_DRIVER --> WIN_DRIVERS
    BUILD_EXT --> PYTHON_PKG
    
    BUILD_WIN_AMD64 --> WIN_EXE
    BUILD_WIN_X86 --> WIN_EXE
```

The core build system implements several custom setuptools commands:

**build_ext Command**: Extends the standard `build_ext` to handle kernel driver compilation. The `build_ext` class [setup.py:67-138]() includes platform detection and conditional driver building:

| Platform | Build Function | Artifacts |
|----------|----------------|-----------|
| Linux | `_build_linux_driver()` | `chipsec.ko` kernel module |
| Windows | `_build_all_win_drivers()` | `chipsec_hlpr.sys`, PCI filter drivers |
| Cross-platform | EFI Compression | `EfiCompressor` Python extension |

**install Command**: The custom `install` class [setup.py:140-154]() handles the `--skip-driver` option and detects the presence of `README.NO_KERNEL_DRIVER` marker files for PyPI distributions.

**sdist Command**: Creates source distributions with special handling for PyPI packages that exclude pre-built kernel drivers [setup.py:165-179]().

Sources: `setup.py`, `scripts/build_exe_win7-amd64.py`, `scripts/build_exe_win7-x86.py`

## Cross-Platform Compilation System

The build system handles platform-specific compilation requirements through conditional logic and specialized build functions.

```mermaid
graph LR
    subgraph "Platform Detection"
        PLATFORM_CHECK["platform.system().lower()"]
    end
    
    subgraph "Linux Build Path"
        LINUX_MAKE["make -C drivers/linux"]
        DKMS_BUILD["DKMS Integration"]
        LINUX_KO["chipsec.ko"]
    end
    
    subgraph "Windows Build Path"
        WIN_INSTALL["install.cmd"]
        WIN_ARCH_32["install.cmd 32"]
        WIN_SYS["chipsec_hlpr.sys"]
        PCI_FILTER["pcifilter drivers"]
    end
    
    subgraph "Compression Tools"
        EFI_SOURCES["EfiCompressor.c<br/>Compress.c<br/>Decompress.c"]
        EFI_EXT["EfiCompressor Extension"]
    end
    
    PLATFORM_CHECK -->|"linux"| LINUX_MAKE
    PLATFORM_CHECK -->|"windows"| WIN_INSTALL
    
    LINUX_MAKE --> DKMS_BUILD
    DKMS_BUILD --> LINUX_KO
    
    WIN_INSTALL --> WIN_SYS
    WIN_INSTALL --> PCI_FILTER
    PLATFORM_CHECK -->|"64-bit"| WIN_INSTALL
    PLATFORM_CHECK -->|"32-bit"| WIN_ARCH_32
    
    EFI_SOURCES --> EFI_EXT
```

**Linux Driver Compilation**: The `_build_linux_driver()` method [setup.py:81-96]() handles Linux kernel module building by:
- Copying driver sources to build directory
- Executing `make -C build_directory`
- Installing the resulting `chipsec.ko` to the appropriate location
- Supporting both development (`inplace=True`) and installation modes

**Windows Driver Compilation**: The `_build_win_driver()` method [setup.py:98-106]() manages Windows driver building through:
- Architecture detection (32-bit vs 64-bit)
- Execution of `install.cmd` with appropriate parameters
- Building both main CHIPSEC driver and PCI filter driver

**EFI Compression Tools**: Cross-platform compilation of native extensions [setup.py:196-235]() includes multiple C source files and platform-specific include directories.

Sources: `setup.py:81-138`, `chipsec_tools/compression/EfiCompressor.c`, `chipsec_tools/compression/setup.py`

## CI/CD Pipeline System

CHIPSEC implements a comprehensive CI/CD system using GitHub Actions with multiple workflows covering testing, security analysis, and supply chain security.

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["Push to main/dev"]
        PR["Pull Requests"]
        SCHEDULE["Scheduled Runs"]
        BRANCH_PROTECTION["Branch Protection Rules"]
    end
    
    subgraph "Security Workflows"
        SCORECARD["scorecards.yml<br/>OpenSSF Scorecard"]
        CODEQL["codeql.yml<br/>Python & C++ Analysis"]
        DEPENDENCY_REVIEW["dependency-review.yml<br/>Vulnerability Scan"]
    end
    
    subgraph "Testing Workflows"
        LINUX_KM["Linux Kernel Module<br/>Multi-distro Matrix"]
        WINDOWS_DRIVER["Windows Driver<br/>Multi-version Matrix"]
        UBUNTU_TEST["Ubuntu Testing<br/>Python Matrix"]
    end
    
    subgraph "Build Artifacts"
        KERNEL_MODULES["chipsec.ko variants"]
        WINDOWS_DRIVERS["Windows drivers"]
        COVERAGE_REPORTS["Coverage Reports"]
        SARIF_RESULTS["Security Analysis Results"]
    end
    
    PUSH --> SCORECARD
    PUSH --> CODEQL
    PR --> DEPENDENCY_REVIEW
    SCHEDULE --> SCORECARD
    BRANCH_PROTECTION --> SCORECARD
    
    PUSH --> LINUX_KM
    PR --> LINUX_KM
    PUSH --> WINDOWS_DRIVER
    PR --> WINDOWS_DRIVER
    PUSH --> UBUNTU_TEST
    PR --> UBUNTU_TEST
    
    LINUX_KM --> KERNEL_MODULES
    WINDOWS_DRIVER --> WINDOWS_DRIVERS
    UBUNTU_TEST --> COVERAGE_REPORTS
    SCORECARD --> SARIF_RESULTS
    CODEQL --> SARIF_RESULTS
```

**Multi-Platform Testing Matrix**: The `tests.yml` workflow [.github/workflows/tests.yml:9-306]() implements comprehensive testing across:

| Job | Distributions/Versions | Python Versions | Architecture |
|-----|----------------------|-----------------|--------------|
| `build-linux-km` | Alpine 3.14-3.18, Arch, CentOS Stream 9, Debian 10-12, Ubuntu 22.04-24.04 | N/A (kernel module) | x86_64 |
| `windows_driver` | Windows 2019, 2022 | 3.8, 3.9, 3.10, 3.11, 3.13 | x64 |
| `ubuntu-test` | Ubuntu 22.04, 24.04 | 3.8, 3.9, 3.10, 3.11, 3.13 | x64 |

**Security Analysis Pipeline**: Multiple security-focused workflows provide comprehensive coverage:
- **OpenSSF Scorecard** [.github/workflows/scorecards.yml:20-76](): Supply chain security assessment
- **CodeQL Analysis** [.github/workflows/codeql.yml:14-56](): Static analysis for Python and C++ code
- **Dependency Review** [.github/workflows/dependency-review.yml:15-27](): Vulnerability scanning for dependencies

**DKMS Integration Testing**: The Linux kernel module job includes extensive DKMS testing [.github/workflows/tests.yml:116-137]() with:
- Dynamic kernel version detection across distributions
- Automated DKMS installation where not packaged
- Module compilation verification with `modinfo` output
- Artifact collection for each distribution/kernel combination

Sources: `.github/workflows/tests.yml`, `.github/workflows/codeql.yml`, `.github/workflows/scorecards.yml`, `.github/workflows/dependency-review.yml`

## Distribution Methods and Packaging

CHIPSEC supports multiple distribution channels with different packaging strategies to accommodate various deployment scenarios and security requirements.

```mermaid
graph TB
    subgraph "Source Distribution"
        SOURCE_REPO["GitHub Repository"]
        SIGNED_COMMITS["Signed Commits<br/>DCO Compliance"]
    end
    
    subgraph "PyPI Distribution"
        SDIST_MARKER["sdist with<br/>README.NO_KERNEL_DRIVER"]
        PYPI_PKG["PyPI Package<br/>(no kernel driver)"]
        PIP_INSTALL["pip install chipsec"]
    end
    
    subgraph "Standalone Distribution" 
        WIN_EXE_AMD64["Windows x64 Executable"]
        WIN_EXE_X86["Windows x86 Executable"]
        BUNDLED_DRIVERS["Bundled Drivers<br/>& Dependencies"]
    end
    
    subgraph "Linux Package Distribution"
        DKMS_PKG["DKMS Package"]
        AUTO_REBUILD["Automatic Kernel<br/>Module Rebuild"]
        DISTRO_PKG["Distribution Packages"]
    end
    
    subgraph "Container Distribution"
        DOCKER_BASE["Docker Base Images"]
        LOG_PARSER["chipsec_tools/log_parser<br/>Dockerfile"]
    end
    
    SOURCE_REPO --> SIGNED_COMMITS
    SIGNED_COMMITS --> SDIST_MARKER
    SIGNED_COMMITS --> WIN_EXE_AMD64
    SIGNED_COMMITS --> WIN_EXE_X86
    SIGNED_COMMITS --> DKMS_PKG
    
    SDIST_MARKER --> PYPI_PKG
    PYPI_PKG --> PIP_INSTALL
    
    WIN_EXE_AMD64 --> BUNDLED_DRIVERS
    WIN_EXE_X86 --> BUNDLED_DRIVERS
    
    DKMS_PKG --> AUTO_REBUILD
    AUTO_REBUILD --> DISTRO_PKG
    
    DOCKER_BASE --> LOG_PARSER
```

**PyPI Distribution Strategy**: The `sdist` command creates special PyPI-compatible packages by:
- Adding `README.NO_KERNEL_DRIVER` marker file [setup.py:168-178]()
- Excluding pre-built kernel drivers from the package
- Including installation instructions for building from source
- Allowing installation on systems with existing kernel drivers

**Windows Executable Generation**: Specialized build scripts create standalone Windows executables:
- `build_exe_win7-amd64.py` [scripts/build_exe_win7-amd64.py:85-94]() for 64-bit systems
- `build_exe_win7-x86.py` [scripts/build_exe_win7-x86.py:85-94]() for 32-bit systems
- Includes all necessary drivers, configuration files, and dependencies
- Bundles platform-specific drivers in appropriate subdirectories

**Package Data Management**: The setup system includes comprehensive package data definitions [setup.py:181-194]()):

| Platform | Package Data Includes |
|----------|----------------------|
| Windows | `windows_amd64/*.sys`, compression tools, UEFI blocklists |
| Linux | Compression tools, documentation in `/usr/share/doc/chipsec` |
| Cross-platform | Configuration files (`*.ini`, `*.cfg`, `*.json`), XML configurations |

**Container Support**: Docker integration through `chipsec_tools/log_parser/Dockerfile` [chipsec_tools/log_parser/Dockerfile:1-23]() provides containerized deployment options with Ubuntu base images.

Sources: `setup.py:165-194`, `scripts/build_exe_win7-amd64.py`, `scripts/build_exe_win7-x86.py`, `chipsec_tools/log_parser/Dockerfile`

## DKMS Integration System

Dynamic Kernel Module Support (DKMS) integration enables automatic kernel driver compilation and management across Linux distributions, handling kernel updates transparently.

```mermaid
graph LR
    subgraph "DKMS Configuration"
        DKMS_CONF["dkms.conf"]
        MODULE_INFO["Module Metadata"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "Build Process"
        DKMS_ADD["dkms add drivers/linux"]
        DKMS_INSTALL["dkms install -m chipsec"]
        KERNEL_HEADERS["Kernel Headers Detection"]
    end
    
    subgraph "Distribution Integration"
        PACKAGE_MANAGERS["APT/YUM/DNF/Pacman"]
        KERNEL_UPDATES["Kernel Package Updates"]
        AUTO_REBUILD["Automatic Module Rebuild"]
    end
    
    subgraph "Testing Matrix"
        ALPINE["Alpine Linux"]
        ARCH["Arch Linux"] 
        CENTOS["CentOS Stream"]
        DEBIAN["Debian"]
        UBUNTU["Ubuntu"]
    end
    
    DKMS_CONF --> MODULE_INFO
    MODULE_INFO --> BUILD_CONFIG
    BUILD_CONFIG --> DKMS_ADD
    DKMS_ADD --> DKMS_INSTALL
    DKMS_INSTALL --> KERNEL_HEADERS
    
    KERNEL_HEADERS --> PACKAGE_MANAGERS
    PACKAGE_MANAGERS --> KERNEL_UPDATES
    KERNEL_UPDATES --> AUTO_REBUILD
    
    AUTO_REBUILD --> ALPINE
    AUTO_REBUILD --> ARCH
    AUTO_REBUILD --> CENTOS
    AUTO_REBUILD --> DEBIAN
    AUTO_REBUILD --> UBUNTU
```

**DKMS Testing Infrastructure**: The CI system validates DKMS functionality across multiple distributions [.github/workflows/tests.yml:82-123]():

| Distribution | DKMS Source | Kernel Package | Headers Package |
|--------------|-------------|----------------|-----------------|
| Alpine | Manual install from GitHub v3.0.5 | `linux-lts-dev` | Included |
| Arch Linux | `pacman -S dkms` | `linux-headers` | `linux-*-headers` |
| CentOS Stream | Manual install from GitHub v3.0.5 | `kernel-devel` | Included |
| Debian/Ubuntu | `apt install dkms` | Auto-detected | `linux-headers-*` |

**Kernel Version Detection**: Sophisticated kernel version parsing logic [.github/workflows/tests.yml:82-114]() handles distribution-specific package naming:
- Alpine: Parses module paths from package contents
- Arch: Extracts version from pacman query output  
- CentOS: Uses RPM source package information
- Debian/Ubuntu: Parses dependency information from dpkg

**Build Verification**: Each DKMS build undergoes comprehensive verification:
- Module compilation success validation
- `modinfo` output verification [.github/workflows/tests.yml:125-130]()
- Artifact collection with distribution-specific naming
- Upload to GitHub Actions artifacts for debugging

The DKMS integration ensures CHIPSEC kernel modules remain functional across kernel updates without manual intervention, critical for enterprise deployments and long-term system maintenance.

Sources: `.github/workflows/tests.yml:9-138`

## Security and Supply Chain Management

CHIPSEC implements comprehensive security measures throughout the build and distribution pipeline, addressing supply chain security, code quality, and vulnerability management.

```mermaid
graph TD
    subgraph "Code Security"
        SIGNED_COMMITS["Signed Commits<br/>DCO Required"]
        BRANCH_PROTECTION["Branch Protection<br/>Rules"]
        PRE_COMMIT["Pre-commit Hooks<br/>Code Quality"]
    end
    
    subgraph "Automated Security Analysis"
        OSSF_SCORECARD["OpenSSF Scorecard<br/>Supply Chain Assessment"]
        CODEQL_PYTHON["CodeQL Python<br/>Security Analysis"]
        CODEQL_CPP["CodeQL C++<br/>Driver Analysis"]
        DEP_REVIEW["Dependency Review<br/>Vulnerability Scan"]
    end
    
    subgraph "Security Hardening"
        HARDEN_RUNNER["step-security/harden-runner<br/>Network Egress Control"]
        PINNED_ACTIONS["Pinned Action Versions<br/>SHA256 Hashes"]
        MINIMAL_PERMS["Minimal Permissions<br/>GITHUB_TOKEN"]
    end
    
    subgraph "Vulnerability Management"
        DEPENDABOT["Dependabot<br/>Automated Updates"]
        SARIF_UPLOAD["SARIF Results<br/>Security Dashboard"]
        BADGE_REPORTING["Public Security<br/>Scorecard Badge"]
    end
    
    SIGNED_COMMITS --> OSSF_SCORECARD
    BRANCH_PROTECTION --> OSSF_SCORECARD
    PRE_COMMIT --> CODEQL_PYTHON
    
    OSSF_SCORECARD --> SARIF_UPLOAD
    CODEQL_PYTHON --> SARIF_UPLOAD
    CODEQL_CPP --> SARIF_UPLOAD
    DEP_REVIEW --> SARIF_UPLOAD
    
    HARDEN_RUNNER --> PINNED_ACTIONS
    PINNED_ACTIONS --> MINIMAL_PERMS
    
    DEPENDABOT --> DEP_REVIEW
    SARIF_UPLOAD --> BADGE_REPORTING
```

**OpenSSF Scorecard Integration**: Comprehensive supply chain security assessment [.github/workflows/scorecards.yml:43-61]() evaluating:
- Branch protection enforcement
- Signed commit requirements
- Dependency update practices
- Vulnerability disclosure handling
- Security policy documentation

**CodeQL Security Analysis**: Multi-language static analysis [.github/workflows/codeql.yml:23-56]() covers:
- Python security patterns and vulnerabilities
- C++ kernel driver security analysis
- Security and quality query sets (`+security-and-quality`)
- Integration with GitHub Security tab for results tracking

**Action Security Hardening**: All workflows implement security best practices:
- **step-security/harden-runner** usage in every job [.github/workflows/tests.yml:34-37]()
- Pinned action versions with SHA256 hashes rather than tags
- Minimal GITHUB_TOKEN permissions with explicit scopes
- Network egress policy auditing

**Dependency Management**: Automated dependency security through:
- **Dependabot** configuration [.github/dependabot.yml:1-16]() for GitHub Actions, Docker, and pip
- **Dependency Review Action** [.github/workflows/dependency-review.yml:26-27]() blocking vulnerable dependencies
- Daily automated scanning and update notifications

**Pre-commit Code Quality**: Basic code quality enforcement [.pre-commit-config.yaml:1-7]() including:
- End-of-file fixing
- Trailing whitespace removal
- Consistent code formatting

The security framework ensures that CHIPSEC maintains high security standards throughout development, building, and distribution, protecting both the codebase and end users from supply chain attacks and vulnerabilities.

Sources: `.github/workflows/scorecards.yml`, `.github/workflows/codeql.yml`, `.github/workflows/dependency-review.yml`, `.github/dependabot.yml`, `.pre-commit-config.yaml`

---

