<!-- source: DeepWiki mcp.deepwiki.com · repo firecracker-microvm/firecracker · page 9 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/monitor_libseccomp_releases.yml](.github/workflows/monitor_libseccomp_releases.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/kernel-policy.md](docs/kernel-policy.md)
- [docs/network-setup.md](docs/network-setup.md)
- [docs/rootfs-and-kernel-setup.md](docs/rootfs-and-kernel-setup.md)
- [docs/snapshotting/snapshot-support.md](docs/snapshotting/snapshot-support.md)
- [rust-toolchain.toml](rust-toolchain.toml)
- [tools/devctr/Dockerfile](tools/devctr/Dockerfile)
- [tools/devctr/poetry.lock](tools/devctr/poetry.lock)
- [tools/devctr/pyproject.toml](tools/devctr/pyproject.toml)
- [tools/devtool](tools/devtool)

</details>



This document provides a practical guide for developers working on Firecracker. It covers the development environment setup, build process, testing infrastructure, and common development workflows. The guide focuses on using the containerized development environment via the `devtool` wrapper script, which is the recommended approach for both local development and CI/CD.

For specific topics, see the following pages:
- [Getting Started](#9.1) — Quick start guide for building and running Firecracker locally.
- [Working with devtool](#9.2) — Complete guide to devtool commands, container usage, and development workflow.
- [Running Tests](#9.3) — Guide to running unit tests, integration tests, and debugging test failures.
- [Building Firecracker](#9.4) — Detailed build instructions, cross-compilation, release vs debug builds, and artifact management.
- [CPU Templates and Architecture Support](#9.5) — Explain CPU templates (C3, T2, T2CL, T2S, T2A, V1N1), custom templates, x86_64/aarch64 differences, CPUID normalization, MSR configuration, aarch64 `KVM_CAP_ARM_WRITABLE_IMP_ID_REGS` support, and AWS Graviton5 support.
- [GDB Debugging, Formal Verification, and Tracing](#9.6) — Explain the GDB remote debugging feature for guest kernels (`gdb` feature flag, `gdb_socket_path`), Kani-based formal verification harnesses for critical components, instrumentation-based tracing via `log-instrument` and `clippy-tracing`, and the `fuzzing` feature flag.

## Development Environment Philosophy

Firecracker uses a **containerized development environment** to ensure reproducibility and consistency across different host systems. All build and test operations are executed inside a Docker container (`devctr`) with pinned dependencies, eliminating "works on my machine" problems.

The development container approach provides:
- **Reproducible builds** — Same toolchain versions (Rust 1.82.0) across all environments. [rust-toolchain.toml:1-2]()
- **Dependency isolation** — All build tools, testing frameworks, and utilities are containerized. [tools/devctr/Dockerfile:113-156]()
- **Host independence** — Works identically on any Linux system with Docker installed. [tools/devtool:24-35]()
- **CI/CD parity** — Local builds use the same environment as CI pipelines. [tools/devtool:137-139]()

Sources: [tools/devtool:1-100](), [tools/devctr/Dockerfile:1-200](), [rust-toolchain.toml:1-2]()

## The devtool Wrapper Script

The `devtool` script at [tools/devtool:1-187]() is the primary interface for all development operations. It wraps Docker operations and provides a consistent CLI for building, testing, and maintaining Firecracker.

### devtool Architecture

Title: devtool Host-to-Container Mapping
```mermaid
graph TB
    subgraph "Host_System"
        [Developer] -->|"./devtool build"| [DevtoolScript]
        [DevtoolScript] -->|"docker run"| [Docker_Daemon]
        
        subgraph "Host_Filesystem"
            [FC_ROOT_DIR]
            [FC_BUILD_DIR]
            [CARGO_REGISTRY_DIR]
            [CARGO_GIT_REGISTRY_DIR]
            [CARGO_TARGET_DIR]
        end
    end
    
    subgraph "Development_Container_devctr"
        [ContainerFS]
        
        subgraph "Bind_Mounts"
            [CTR_FC_ROOT_DIR]
            [CTR_FC_BUILD_DIR]
            [CTRCargoReg]
            [CTRCargoGit]
        end
        
        subgraph "Toolchain"
            [Rust_1.82.0]
            [Python_3.12]
            [BuildTools]
        end
        
        subgraph "Commands"
            [cargo_build]
            [pytest]
            [checkstyle]
        end
    end
    
    [FC_ROOT_DIR] -.->|"bind mount"| [CTR_FC_ROOT_DIR]
    [FC_BUILD_DIR] -.->|"bind mount"| [CTR_FC_BUILD_DIR]
    
    [DevtoolScript] -->|"run_devctr()"| [cargo_build]
    [DevtoolScript] -->|"run_devctr()"| [pytest]
    
    [cargo_build] -->|"outputs to"| [CTR_FC_BUILD_DIR]
```

**devtool Key Functions and Variables:**

| Variable/Function | Purpose | Default Value |
|------------------|---------|---------------|
| `DEVCTR_IMAGE` | Development container image | `public.ecr.aws/firecracker/fcuvm:v93` [tools/devtool:71-76]() |
| `FC_ROOT_DIR` | Firecracker source root on host | `$(dirname devtool)/..` [tools/devtool:83]() |
| `FC_BUILD_DIR` | Build output directory | `${FC_ROOT_DIR}/build` [tools/devtool:86]() |
| `CARGO_TARGET_DIR` | Cargo target directory | `${FC_BUILD_DIR}/cargo_target` [tools/devtool:106]() |
| `ensure_docker()` | Validates Docker availability | [tools/devtool:181-187]() |

Sources: [tools/devtool:67-138](), [tools/devtool:181-187]()

## Development Container Contents

The development container (`devctr`) is built via a multi-stage Dockerfile based on Ubuntu 24.04. [tools/devctr/Dockerfile:1-34]()

### Installed Components

**Rust Toolchain:**
- Rust 1.82.0 (pinned via `rust-toolchain.toml`). [rust-toolchain.toml:1-2]()
- Targets: `x86_64-unknown-linux-musl`, `aarch64-unknown-linux-musl`. [tools/devtool:135]()
- Components: Includes `kani` for formal verification. [tools/devctr/Dockerfile:28]()

**Python Environment:**
- Python 3.12 with Poetry. [tools/devctr/Dockerfile:143-181](), [tools/devctr/pyproject.toml:32]()
- Testing: `pytest`, `pytest-timeout`, `pytest-xdist`, `pytest-repeat`, `pytest-rerunfailures`. [tools/devctr/pyproject.toml:26-31]()
- Analysis: `numpy`, `pandas`, `scipy`, `seaborn`. [tools/devctr/pyproject.toml:21-37]()
- Linting: `black`, `isort`, `pylint`, `gitlint`. [tools/devctr/pyproject.toml:10-25]()
- API: `requests`, `requests-unixsocket2`, `openapi-spec-validator`. [tools/devctr/pyproject.toml:22-35]()

**Build Tools:**
- C/C++: `gcc`, `clang`, `musl-tools`, `cmake`, `make`. [tools/devctr/Dockerfile:37-150]()
- Debugging: `gdb`, `gdbserver`, `strace`, `trace-cmd`. [tools/devctr/Dockerfile:122-154]()

**System Utilities:**
- Networking: `iperf3`, `socat`, `iproute2`, `iptables`. [tools/devctr/Dockerfile:138-140]()
- Storage: `squashfs-tools`, `zstd`, `fdisk`. [tools/devctr/Dockerfile:138-147]()
- Virtualization: `qemu` (vhost-user-blk backend), `iperf3-vsock`. [tools/devctr/Dockerfile:50-100]()

Sources: [tools/devctr/Dockerfile:1-220](), [tools/devctr/pyproject.toml:1-47](), [rust-toolchain.toml:1-2]()

## Common Development Workflows

### Workflow: Build and Test Locally

Title: Local Development Lifecycle
```mermaid
graph TB
    [Developer] --> [Check_Docker]
    [Check_Docker] -->|"ensure_docker()"| [PullContainer]
    [PullContainer] --> [Build]
    [Build] --> [CargoBuild]
    [CargoBuild] --> [Test]
    [Test] --> [PyTestRun]
    [PyTestRun] --> [Results]
```

**Command Examples:**

```bash
# Build debug binaries (musl libc)
./tools/devtool build

# Build release binaries
./tools/devtool build --release

# Run all integration tests
./tools/devtool test

# Run specific test file
./tools/devtool test -- tests/integration_tests/functional/test_api.py

# Open shell in container for manual work
./tools/devtool shell
```

Sources: [tools/devtool:1-56]()

### Workflow: Code Quality Checks

Firecracker enforces strict style and quality checks using both Rust and Python tools.

```bash
# Run style checks (Rust fmt/clippy + Python linting)
./tools/devtool checkstyle

# Check compilation for a specific architecture
./tools/devtool checkbuild --arch aarch64
```

Sources: [tools/devctr/Dockerfile:158-168](), [tools/devctr/pyproject.toml:10-25]()

## Directory Structure and Build Artifacts

### Host Filesystem Layout

```
firecracker/
├── tools/
│   ├── devtool              # Main development script
│   ├── devctr/              # Container definition
│   │   ├── Dockerfile
│   │   ├── poetry.lock
│   │   └── pyproject.toml
├── build/                   # Created by devtool
│   ├── cargo_target/        # Cargo build outputs
│   ├── cargo_registry/      # Cached crates.io dependencies
│   └── artifacts/           # Downloaded kernels and rootfs
├── src/                     # Source code (workspace members)
├── tests/
│   └── integration_tests/   # Pytest integration tests
└── Cargo.toml               # Workspace configuration
```

Sources: [tools/devtool:78-123](), [Cargo.toml:1-15]()

### Build Artifacts Path Resolution

Built binaries are placed in the `build/` directory, separated by target architecture and build profile.

```bash
# Default path for x86_64 debug build:
build/cargo_target/x86_64-unknown-linux-musl/debug/firecracker
```

Sources: [tools/devtool:105-117](), [README.md:57-58]()

## Build Process Details

### Compilation Targets

Firecracker primarily targets `musl` for production releases to ensure static linking and minimal dependencies. The `jailer` specifically requires static compilation to work correctly. [Cargo.toml:3-6]()

### Artifacts Management

Testing Firecracker requires guest kernel images and root file systems. The `devtool` script provides functions to fetch these from S3. [tools/devtool:150-168]()

```bash
# Query and download newest artifacts from S3
./tools/devtool download_ci_artifacts
```

Sources: [tools/devtool:146-173](), [docs/getting-started.md:101-148]()

## Quick Reference Card

### Essential Commands

| Command | Purpose | Notes |
|---------|---------|-------|
| `./tools/devtool build` | Build Firecracker + Jailer | Default: debug/musl [tools/devtool:41-45]() |
| `./tools/devtool test` | Run integration tests | Requires Docker [tools/devtool:47-50]() |
| `./tools/devtool shell` | Interactive container shell | Mounts root to `/firecracker` [tools/devtool:52-53]() |
| `./tools/devtool checkstyle` | Verify linting/formatting | Runs black, pylint, isort, etc. |

Sources: [tools/devtool:1-56]()

---

