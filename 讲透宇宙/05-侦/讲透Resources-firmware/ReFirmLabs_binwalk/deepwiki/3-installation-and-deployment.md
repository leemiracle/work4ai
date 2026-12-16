<!-- source: DeepWiki mcp.deepwiki.com · repo ReFirmLabs/binwalk · page 3 Installation and Deployment · fetched 2026-11-16 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [dependencies/pip.sh](dependencies/pip.sh)
- [dependencies/requirements.txt](dependencies/requirements.txt)
- [dependencies/ubuntu.sh](dependencies/ubuntu.sh)

</details>



This document provides comprehensive guidance for installing and deploying binwalk v3 across different environments and platforms. It covers the three primary installation methods: Docker containerization, Cargo package manager installation, and building from source. Each method has different dependency requirements and use cases.

For information about using the command-line interface after installation, see [Command Line Interface](#4). For details about integrating binwalk as a Rust library, see [Library API Reference](#5.1).

## Installation Methods Overview

Binwalk v3 supports multiple installation approaches to accommodate different user needs and system constraints. The choice of installation method depends on your environment, dependency management preferences, and whether you need all external tools.

```mermaid
graph TD
    START["Installation Options"] --> DOCKER["Docker Installation"]
    START --> CARGO["Cargo Installation"]
    START --> SOURCE["Source Build"]
    
    DOCKER --> DOCKERFILE["Dockerfile"]
    DOCKER --> DEPS_ALL["All Dependencies Included"]
    DOCKER --> READY["Ready to Use"]
    
    CARGO --> RUST_ONLY["Rust Binary Only"]
    CARGO --> MANUAL_DEPS["Manual Dependency Install"]
    
    SOURCE --> CLONE["Git Clone"]
    SOURCE --> BUILD_DEPS["Build Dependencies"]
    SOURCE --> CARGO_BUILD["cargo build --release"]
    
    DOCKERFILE --> BUILD_STAGE["Multi-stage Build"]
    BUILD_STAGE --> UBUNTU_BASE["ubuntu:25.04"]
    BUILD_STAGE --> EXTERNAL_TOOLS["External Tools"]
    
    EXTERNAL_TOOLS --> SASQUATCH["sasquatch"]
    EXTERNAL_TOOLS --> DUMPIFS["dumpifs"]
    EXTERNAL_TOOLS --> LZFSE["lzfse"]
    EXTERNAL_TOOLS --> DMG2IMG["dmg2img/vfdecrypt"]
    EXTERNAL_TOOLS --> PYTHON_TOOLS["Python Tools"]
    
    PYTHON_TOOLS --> UEFI_FIRMWARE["uefi_firmware"]
    PYTHON_TOOLS --> JEFFERSON["jefferson"]
    PYTHON_TOOLS --> UBI_READER["ubi-reader"]
    PYTHON_TOOLS --> VMLINUX_TO_ELF["vmlinux-to-elf"]
```

Sources: [README.md:17-24](), [Dockerfile:1-135]()

## Quick Start Installation

### Docker (Recommended)

The Docker installation provides the most complete experience with all dependencies pre-installed:

```bash
# Build Docker image
docker build -t binwalk .

# Run analysis on firmware file
docker run --rm -v $(pwd):/analysis binwalk firmware.bin

# Run with extraction enabled
docker run --rm -v $(pwd):/analysis binwalk firmware.bin --extract
```

### Cargo Installation

For Rust developers who prefer system package management:

```bash
# Install binwalk binary only
cargo install binwalk

# Manually install system dependencies (Ubuntu/Debian)
sudo ./dependencies/ubuntu.sh
```

Sources: [README.md:19-23](), [dependencies/ubuntu.sh:1-47]()

## System Requirements

### Core Requirements

| Component | Purpose | Installation Method |
|-----------|---------|-------------------|
| Rust toolchain | Core binary compilation | `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs \| sh` |
| System tools | Archive/compression support | Distribution package manager |
| Python tools | Specialized firmware formats | pip/uv package manager |

### Architecture Support

Binwalk v3 supports multiple architectures through the Docker build system, with architecture-specific dependency downloads handled automatically.

```mermaid
graph LR
    CARGO_TOML["Cargo.toml"] --> RUST_DEPS["Rust Dependencies"]
    UBUNTU_SH["dependencies/ubuntu.sh"] --> SYSTEM_DEPS["System Dependencies"]
    PIP_SH["dependencies/pip.sh"] --> PYTHON_DEPS["Python Dependencies"]
    REQUIREMENTS_TXT["dependencies/requirements.txt"] --> PYTHON_PACKAGES["Python Packages"]
    
    RUST_DEPS --> AHO_CORASICK["aho-corasick"]
    RUST_DEPS --> CLAP["clap"]
    RUST_DEPS --> SERDE["serde"]
    RUST_DEPS --> FLATE2["flate2"]
    
    SYSTEM_DEPS --> SEVEN_ZIP["7zip"]
    SYSTEM_DEPS --> ZSTD["zstd"]
    SYSTEM_DEPS --> UNRAR["unrar"]
    SYSTEM_DEPS --> SLEUTHKIT["sleuthkit"]
    
    PYTHON_PACKAGES --> UEFI_FIRMWARE["uefi_firmware"]
    PYTHON_PACKAGES --> JEFFERSON["jefferson"]
    PYTHON_PACKAGES --> UBI_READER["ubi-reader"]
    PYTHON_PACKAGES --> VMLINUX_TO_ELF["vmlinux-to-elf"]
```

Sources: [dependencies/ubuntu.sh:7-35](), [dependencies/pip.sh:1-12](), [dependencies/requirements.txt:1-7]()

## Docker Deployment

The Docker deployment provides a complete, isolated environment with all dependencies pre-configured. The build process uses a multi-stage approach to minimize the final image size while including all necessary tools.

### Docker Build Process

```mermaid
graph TD
    BUILD_STAGE["Build Stage: ubuntu:25.04"] --> INSTALL_BUILD_DEPS["Install Build Dependencies"]
    INSTALL_BUILD_DEPS --> CLONE_TOOLS["Clone External Tools"]
    CLONE_TOOLS --> BUILD_TOOLS["Build dumpifs, lzfse, dmg2img"]
    BUILD_TOOLS --> INSTALL_RUST["Install Rust Toolchain"]
    INSTALL_RUST --> CARGO_BUILD["cargo build --release"]
    
    PROD_STAGE["Production Stage: ubuntu:25.04"] --> COPY_ARTIFACTS["Copy Build Artifacts"]
    COPY_ARTIFACTS --> INSTALL_RUNTIME["Install Runtime Dependencies"]
    INSTALL_RUNTIME --> INSTALL_PYTHON["Install Python Tools"]
    INSTALL_PYTHON --> CLEANUP["Cleanup & Size Optimization"]
    
    BUILD_TOOLS --> DUMPIFS_BUILD["make -C dumpifs"]
    BUILD_TOOLS --> LZFSE_BUILD["make -C lzfse install"]
    BUILD_TOOLS --> DMG2IMG_BUILD["make -C dmg2img HAVE_LZFSE=1"]
    
    INSTALL_PYTHON --> UV_PIP["uv pip install"]
    UV_PIP --> UEFI_TOOLS["uefi_firmware"]
    UV_PIP --> JFFS_TOOLS["jefferson"]
    UV_PIP --> UBI_TOOLS["ubi-reader"]
    UV_PIP --> VMLINUX_TOOLS["vmlinux-to-elf"]
```

Sources: [Dockerfile:1-50](), [Dockerfile:52-135]()

### Runtime Configuration

The Docker container includes several environment configurations for optimal operation:

| Environment Variable | Purpose | Default Value |
|---------------------|---------|---------------|
| `DEBIAN_FRONTEND` | Non-interactive package installation | `noninteractive` |
| `TZ` | Timezone configuration | `Etc/UTC` |
| `UV_SYSTEM_PYTHON` | Use system Python with uv | `1` |
| `BINWALK_RM_EXTRACTION_SYMLINK` | Remove symlinks in container | `1` |

The container runs as the `ubuntu` user and sets `/analysis` as the default working directory for firmware analysis.

Sources: [Dockerfile:60-61](), [Dockerfile:127-133]()

## Dependency Management

### System Dependencies

The system dependency installation is handled through distribution-specific scripts that install both build-time and runtime requirements.

```mermaid
graph TD
    UBUNTU_SH["ubuntu.sh"] --> APT_INSTALL["apt-get install"]
    UBUNTU_SH --> SASQUATCH_DEB["Download sasquatch.deb"]
    UBUNTU_SH --> PIP_DEPS["Source pip.sh"]
    UBUNTU_SH --> SRC_DEPS["Source src.sh"]
    
    APT_INSTALL --> COMPRESSION["Compression Tools"]
    APT_INSTALL --> ARCHIVES["Archive Tools"]
    APT_INSTALL --> DEVELOPMENT["Development Tools"]
    APT_INSTALL --> LIBRARIES["System Libraries"]
    
    COMPRESSION --> ZSTD_PKG["zstd"]
    COMPRESSION --> LZ4_PKG["lz4"]
    COMPRESSION --> LZOP_PKG["lzop"]
    
    ARCHIVES --> SEVEN_ZIP_PKG["7zip"]
    ARCHIVES --> UNRAR_PKG["unrar"]
    ARCHIVES --> CABEXTRACT_PKG["cabextract"]
    
    DEVELOPMENT --> BUILD_ESSENTIAL["build-essential"]
    DEVELOPMENT --> CLANG_PKG["clang"]
    DEVELOPMENT --> GIT_PKG["git"]
    
    LIBRARIES --> ZLIB_DEV["zlib1g-dev"]
    LIBRARIES --> LIBLZ4_DEV["liblz4-dev"]
    LIBRARIES --> LIBSSL_DEV["libssl-dev"]
```

Sources: [dependencies/ubuntu.sh:7-35](), [dependencies/ubuntu.sh:37-40]()

### Python Dependencies

Python tools are managed through a `requirements.txt` file and installed using either `uv` (preferred) or `pip` as fallback:

| Package | Purpose | Repository |
|---------|---------|------------|
| `uefi_firmware` | UEFI firmware parsing | PyPI |
| `jefferson` | JFFS2 filesystem extraction | PyPI |
| `ubi-reader` | UBI filesystem parsing | PyPI |
| `vmlinux-to-elf` | Kernel image conversion | GitHub |

The installation process automatically detects the presence of `uv` and uses it for faster dependency resolution when available.

Sources: [dependencies/requirements.txt:1-7](), [dependencies/pip.sh:7-11]()

## Build Verification

### Testing Installation

After installation, verify binwalk functionality with these commands:

```bash
# Check version and basic functionality
binwalk --help

# Test signature detection (no extraction)
binwalk /path/to/firmware.bin

# Verify extraction capability
binwalk --extract /path/to/firmware.bin

# Check entropy analysis
binwalk --entropy /path/to/firmware.bin
```

### Docker Verification

For Docker installations, verify the container includes all dependencies:

```bash
# Check installed external tools
docker run --rm binwalk --help

# Verify Python tools are available
docker run --rm --entrypoint python3 binwalk -c "import uefi_firmware; print('UEFI tools available')"

# Test with sample file
docker run --rm -v $(pwd):/analysis binwalk sample_firmware.bin
```

### Build Artifacts

Successful compilation produces the following key artifacts:

| Artifact | Location | Purpose |
|----------|----------|---------|
| `binwalk` binary | `target/release/binwalk` | Main executable |
| Docker image | Local registry | Complete environment |
| External tools | `/usr/local/bin/` | Extraction utilities |

Sources: [Dockerfile:70](), [Dockerfile:125-134]()

---

