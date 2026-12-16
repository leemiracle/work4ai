<!-- source: DeepWiki mcp.deepwiki.com · repo pwndbg/pwndbg · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/lock.yml](.github/workflows/lock.yml)
- [.github/workflows/releases.yml](.github/workflows/releases.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [README.md](README.md)
- [docs/install.sh](docs/install.sh)
- [docs/setup.md](docs/setup.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [gdbinit.py](gdbinit.py)
- [lint.sh](lint.sh)
- [nix/bundle/nfpm.yaml](nix/bundle/nfpm.yaml)
- [nix/devshell.nix](nix/devshell.nix)
- [nix/overlay/gdb.nix](nix/overlay/gdb.nix)
- [nix/portable.nix](nix/portable.nix)
- [nix/pwndbg.nix](nix/pwndbg.nix)
- [nix/pyenv.nix](nix/pyenv.nix)
- [pwndbg/aglib/heap/jemalloc.py](pwndbg/aglib/heap/jemalloc.py)
- [pwndbg/lib/version.py](pwndbg/lib/version.py)
- [pyproject.toml](pyproject.toml)
- [scripts/release.sh](scripts/release.sh)
- [setup-dev.sh](setup-dev.sh)
- [setup.sh](setup.sh)
- [uv.lock](uv.lock)

</details>



This page details the various methods to install and set up pwndbg, a powerful debugging enhancement tool for GDB and LLDB. You'll find instructions for different platforms, installation methods, and configuration options to get pwndbg running on your system.

## Overview

Pwndbg supports multiple installation methods depending on your preferences and requirements:

1. **Source installation** - Installing directly from the GitHub repository
2. **Package-based installation** - Using platform-specific packages
3. **Portable installation** - Using pre-built portable binaries
4. **Nix package manager** - Quick installation on any distribution

```mermaid
flowchart TD
    start([Start Installation]) --> decision{"Choose Installation\nMethod"}
    
    decision -->|"Source"| sourceMethod["Clone Repository\nand Run setup.sh"]
    decision -->|"Package"| packageMethod["Install RPM/DEB/APK/etc.\nPackage"]
    decision -->|"Portable"| portableMethod["Extract Prebuilt Tarball"]
    decision -->|"Nix"| nixMethod["Use Nix Package Manager"]
    
    sourceMethod --> sourceSetup["Dependencies installation\nand virtual environment setup"]
    packageMethod --> packageSetup["Package manager handles\ndependencies"]
    portableMethod --> portableSetup["Self-contained - No\ndependencies required"]
    nixMethod --> nixSetup["Nix handles dependencies\nand environment"]
    
    sourceSetup --> complete
    packageSetup --> complete
    portableSetup --> complete
    nixSetup --> complete
    
    complete([Installation Complete])
```

Sources: [README.md:82-133](), [setup.sh:1-233]()

## System Requirements

Pwndbg is compatible with various platforms and architectures. The installation process varies slightly depending on your environment.

### Compatibility Table

| Component | Supported Version | Notes |
|-----------|-------------------|-------|
| pwndbg-gdb | Python 3.10+ & GDB 12.1+ | Battle-tested on Ubuntu 22.04/24.04 |
| pwndbg-lldb | Python 3.12+ & LLDB 19+ | Experimental/early-stage support |
| qemu-user | QEMU 8.1+ | vFile API is needed for vmmap |
| qemu-system | QEMU 6.2+ | Supported version since Ubuntu 22.04 |

### Debugger Selection Guide

Pwndbg supports both GDB and LLDB, each with specific use cases:

| Use Case | Recommended Debugger |
|----------|----------------------|
| Debugging Linux binaries/ELF files | GDB or LLDB |
| Debugging Mach-O binaries on macOS | LLDB |
| Linux kernel debugging (qemu-system) | GDB or LLDB |
| Linux user-space emulation (qemu-user) | GDB |
| Embedded debugging (ARM Cortex/RISC-V) | GDB or LLDB |

Sources: [README.md:52-78](), [pyproject.toml:1-134]()

## Installation Methods

### Method 1: Installing from Source

This is the traditional method, installing directly from the pwndbg GitHub repository:

```bash
git clone https://github.com/pwndbg/pwndbg
cd pwndbg
./setup.sh
```

The `setup.sh` script automatically:
1. Installs required system dependencies
2. Creates a Python virtual environment
3. Installs Python dependencies
4. Configures GDB to load pwndbg at startup

For developers who also want to set up the development environment:

```bash
./setup-dev.sh
```

Sources: [README.md:103-122](), [setup.sh:1-233](), [setup-dev.sh:1-352]()

### Method 2: Using Nix Package Manager

The Nix package manager provides a straightforward method to install pwndbg on any distribution:

```bash
# For GDB
nix shell github:pwndbg/pwndbg
pwndbg ./your-binary

# For LLDB
nix shell github:pwndbg/pwndbg#pwndbg-lldb
pwndbg-lldb ./your-binary
```

Sources: [README.md:96-100](), [flake.nix:1-242]()

### Method 3: Portable Installation

This method uses pre-built binaries with all dependencies included, requiring no additional system packages.

```mermaid
flowchart LR
    download["Download Portable\nPackage"] --> extract["Extract Package"]
    extract --> run["Run Binary"]
    
    subgraph "Binary Options"
    runGDB["pwndbg\n(For GDB)"]
    runLLDB["pwndbg-lldb\n(For LLDB)"]
    end
    
    run --> runGDB
    run --> runLLDB
```

#### Option 1: Using tarball (works on any distribution)

```bash
tar -v -xf ./pwndbg_2025.04.18_amd64.tar.xz
# Run with ./pwndbg/bin/pwndbg
```

#### Option 2: Using platform-specific packages

For RPM-based systems (CentOS/Alma/Rocky/RHEL):
```bash
dnf install ./pwndbg-2025.04.18.x86_64.rpm
# Run with pwndbg
```

For DEB-based systems (Debian/Ubuntu/Kali):
```bash
apt install ./pwndbg_2025.04.18_amd64.deb
# Run with pwndbg
```

For Alpine:
```bash
apk add --allow-untrusted ./pwndbg_2025.04.18_x86_64.apk
# Run with pwndbg
```

For Arch Linux:
```bash
pacman -U ./pwndbg-2025.04.18-1-x86_64.pkg.tar.zst
# Run with pwndbg
```

Sources: [README.md:144-205](), [nix/portable.nix:1-202](), [docs/install.sh:1-217]()

### Method 4: Quick Installation Script

For a streamlined experience, you can use the provided installation script:

```bash
curl -sL https://raw.githubusercontent.com/pwndbg/pwndbg/dev/docs/install.sh | bash -s -- -t pwndbg-gdb
# OR
curl -sL https://raw.githubusercontent.com/pwndbg/pwndbg/dev/docs/install.sh | bash -s -- -t pwndbg-lldb
```

Sources: [docs/install.sh:1-217]()

## Installation Process Details

The installation process involves several key components regardless of the method chosen:

```mermaid
flowchart TD
    subgraph "Installation Components"
        dep[/"System Dependencies"/]
        python[/"Python Environment"/]
        cfg[/"GDB/LLDB Configuration"/]
        src[/"Pwndbg Source Code"/]
    end
    
    subgraph "Setup Script Flow"
        detect["Detect OS"] --> distro["Identify Distribution"]
        distro --> install["Install Dependencies"]
        install --> venv["Create Python Virtual Environment"]
        venv --> pyDeps["Install Python Dependencies"]
        pyDeps --> gdbInit["Configure GDB/LLDB initialization"]
    end
    
    dep --- install
    python --- venv
    python --- pyDeps
    cfg --- gdbInit
    src --- gdbInit
```

### System Dependencies

The `setup.sh` script automatically detects your Linux distribution and installs the required dependencies using the appropriate package manager:

- Ubuntu/Debian: `apt-get install -y git gdb gdbserver python3-dev python3-venv python3-setuptools libglib2.0-dev libc6-dbg curl`
- Fedora/RHEL: `dnf -y install gdb gdb-gdbserver python-devel python3-devel glib2-devel make curl`
- Arch Linux: `pacman -S --noconfirm --needed git gdb python which debuginfod curl`
- And others...

For x86_64 systems, it also installs 32-bit debugging symbols to help debug 32-bit applications.

Sources: [setup.sh:21-72]()

### Python Environment Setup

Pwndbg creates a Python virtual environment to manage its dependencies:

1. It determines the Python version used by GDB using:
   ```bash
   PYVER=$(gdb -batch -q --nx -ex 'pi import sysconfig; print(sysconfig.get_config_var("VERSION"))')
   ```

2. Creates a virtual environment at `./.venv` (or at `$PWNDBG_VENV_PATH` if set)

3. Installs dependencies using the `uv` package manager:
   ```bash
   uv sync --extra gdb
   ```

The installation process verifies Python version compatibility (3.10+).

Sources: [setup.sh:180-220](), [gdbinit.py:1-227](), [pyproject.toml:1-134]()

### GDB/LLDB Configuration

After installation, pwndbg configures your debugger to load automatically:

- For GDB: Adds `source /path/to/pwndbg/gdbinit.py` to your `~/.gdbinit` file
- For LLDB: Installation varies depending on whether you're using source or portable installation

The initialization files handle:
1. Python environment setup
2. Path configuration
3. Loading pwndbg components
4. Setting up UTF-8 encoding

Sources: [gdbinit.py:1-227](), [setup.sh:224-233]()

## Post-Installation Configuration

After installation, you can customize pwndbg's behavior through configuration commands.

### Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `PWNDBG_VENV_PATH` | Path to virtual environment | `./.venv` |
| `PWNDBG_NO_AUTOUPDATE` | Disable automatic dependency updates | Not set |
| `PWNDBG_LOGLEVEL` | Log level for debugging | `WARNING` |
| `PWNDBG_PROFILE` | Enable performance profiling | Not set |
| `DEBUGINFOD_URLS` | URLs for debuginfod servers | Varies by distribution |

Sources: [gdbinit.py:135-139](), [gdbinit.py:150-151](), [gdbinit.py:168-169](), [setup.sh:83-85]()

### Automatic Updates

By default, pwndbg automatically updates its dependencies when loaded in GDB. You can disable this by setting:

```bash
export PWNDBG_NO_AUTOUPDATE=1
```

This prevents pwndbg from checking and updating its dependencies each time it's loaded.

Sources: [gdbinit.py:69-108](), [gdbinit.py:181-184]()

### Virtual Environment Management

Pwndbg uses a Python virtual environment to manage its dependencies. By default, this is located at `./.venv` in the pwndbg directory, but you can specify a different location using:

```bash
export PWNDBG_VENV_PATH=/custom/path/to/venv
```

Alternatively, to skip using the virtual environment:

```bash
export PWNDBG_VENV_PATH=PWNDBG_PLEASE_SKIP_VENV
```

This is useful in environments where you manage Python dependencies differently.

Sources: [gdbinit.py:135-139](), [gdbinit.py:142-146]()

## Troubleshooting

### Common Installation Issues

1. **GDB Python version mismatch**:
   - Message: `Error: '/path/to/python' does not exist or is not executable.`
   - Solution: Install the specific Python version needed by your GDB build:
     ```bash
     sudo apt install python3.X  # X matches the version needed
     ```

2. **Python version not supported**:
   - Message: `Your system has unsupported python version`
   - Solution: Use an appropriate pwndbg release:
     - For Python 3.8-3.9: `git checkout 2024.08.29`
     - For Python 3.6-3.7: `git checkout 2023.07.17`

3. **Debuginfod services not working**:
   - For Arch Linux, set: `export DEBUGINFOD_URLS=https://debuginfod.archlinux.org`
   - Or restart your system after installation

4. **Permission issues**:
   - If you encounter permission errors, try running:
     ```bash
     sudo apt install python3-venv  # For Ubuntu/Debian
     ```

Sources: [setup.sh:186-206](), [setup.sh:200-206]()

### Platform-Specific Notes

#### macOS

For macOS users, the recommended installation method is using the portable package or Nix:

```bash
# Using portable package
tar -v -xf ./pwndbg_2025.04.18_macos_amd64.tar.xz  # For Intel Macs
tar -v -xf ./pwndbg_2025.04.18_macos_arm64.tar.xz  # For Apple Silicon

# Using Nix
nix shell github:pwndbg/pwndbg
```

Direct source installation using `setup.sh` is not supported on macOS.

Sources: [setup.sh:121-125](), [README.md:144-170]()

#### Cross-Architecture Debugging

For cross-architecture debugging, portable packages are available for:
- ARM (aarch64, armv7)
- RISC-V (riscv64)
- PowerPC (powerpc64, powerpc64le)
- s390x
- LoongArch (loongarch64)

Sources: [README.md:155-160](), [.github/workflows/releases.yml:10-28]()

## Verifying Installation

After installation, you can verify that pwndbg is working correctly by running:

```bash
# For GDB
pwndbg
# Within GDB
pwndbg> help
pwndbg> version

# For LLDB
pwndbg-lldb
# Within LLDB
(lldb) pwndbg
pwndbg> help
pwndbg> version
```

The `version` command should display the installed pwndbg version, confirming successful installation.

Sources: [pwndbg/lib/version.py:1-36]()

---

