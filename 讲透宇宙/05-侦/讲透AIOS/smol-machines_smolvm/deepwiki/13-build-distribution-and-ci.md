<!-- source: DeepWiki mcp.deepwiki.com · repo smol-machines/smolvm · page 13 Build, Distribution, and CI · fetched 2026-11-16 -->

# Build, Distribution, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-libkrun.yml](.github/workflows/build-libkrun.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [crates/smolvm-network/README.md](crates/smolvm-network/README.md)
- [crates/smolvm-pack/README.md](crates/smolvm-pack/README.md)
- [crates/smolvm-protocol/README.md](crates/smolvm-protocol/README.md)
- [crates/smolvm-registry/README.md](crates/smolvm-registry/README.md)
- [crates/smolvm-smolfile/README.md](crates/smolvm-smolfile/README.md)
- [lib/linux-x86_64/libkrunfw.so](lib/linux-x86_64/libkrunfw.so)
- [lib/linux-x86_64/libkrunfw.so.5](lib/linux-x86_64/libkrunfw.so.5)
- [scripts/build-agent-rootfs.sh](scripts/build-agent-rootfs.sh)
- [scripts/build-dist.sh](scripts/build-dist.sh)
- [scripts/build-libkrun-linux.sh](scripts/build-libkrun-linux.sh)
- [scripts/install-local.sh](scripts/install-local.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/rebuild-agent.sh](scripts/rebuild-agent.sh)
- [scripts/update-formula.sh](scripts/update-formula.sh)
- [src/storage.rs](src/storage.rs)

</details>



This page provides a high-level overview of the build orchestration, distribution pipeline, and automated CI/CD workflows for `smolvm` [.github/workflows/ci.yml:1-22](). The build and release system handles cross-platform complexities such as macOS code signing, Linux KVM requirements, specialized GPU remoting shims, and the construction of a customized Alpine guest agent rootfs [.github/workflows/ci.yml:10-22](), [scripts/build-agent-rootfs.sh:1-10]().

For detailed breakdowns, refer to the child pages:
- [Build Pipeline and Agent Rootfs](#13.1)
- [Packaging, Release Workflows and Distribution Channels](#13.2)

---

## Build System Overview

`smolvm` uses automated scripts and GitHub Actions workflows to orchestrate complex development and release tasks that involve environment variable injection, platform-specific code signing, and multi-crate coordination [.github/workflows/ci.yml:1-22](), [scripts/build-dist.sh:1-37]().

### Developer Workflow
The primary entry point for local distribution building is `scripts/build-dist.sh`, which bundles libraries and packages artifacts [.github/workflows/release.yml:1-18](), [scripts/build-dist.sh:1-37](). Distribution packages and agent rootfs provisioning are handled by automated scripts such as `scripts/build-dist.sh` and `scripts/build-agent-rootfs.sh` [scripts/build-dist.sh:1-37](), [scripts/build-agent-rootfs.sh:1-10](). Local installations are facilitated by helper scripts like `scripts/install-local.sh` and global installs via `scripts/install.sh` [scripts/install.sh:1-35](), [scripts/install-local.sh:1-15]().

### Build System Architecture

Title: "Build System Coordination and Pipelines"
```mermaid
graph TD
    subgraph "Code Entity Space"
        CI_YML[".github/workflows/ci.yml"]
        RELEASE_YML[".github/workflows/release.yml"]
        BUILD_DIST["scripts/build-dist.sh"]
        BUILD_ROOTFS["scripts/build-agent-rootfs.sh"]
        INSTALL_SH["scripts/install.sh"]
    end

    subgraph "Natural Language Space"
        CI_YML -->|"validates"| CI_CHECKS["Format, Clippy, Audit, Provenance & Glibc Floor"]
        RELEASE_YML -->|"automates"| RELEASE_PIPELINE["Multi-arch Release & Packaging"]
        BUILD_ROOTFS -->|"generates"| AGENT_ROOTFS["Agent Rootfs (Alpine + crun + crane)"]
        BUILD_DIST -->|"produces"| DIST_TARBALL["Distributable Tarball dist/"]
        INSTALL_SH -->|"installs"| USER_INSTALL["Host Installation & PATH Setup"]
    end
```
Sources: [.github/workflows/ci.yml:1-67](), [.github/workflows/release.yml:1-35](), [scripts/build-dist.sh:1-37](), [scripts/build-agent-rootfs.sh:1-10](), [scripts/install.sh:1-35]()

---

## Child Pages

- **[Build Pipeline and Agent Rootfs](#13.1)**: For details on build scripts (`build-dist.sh`, `build-agent-rootfs.sh`), storage template generation, static krun export checks, glibc floor assertions, and driver fetching, see [Build Pipeline and Agent Rootfs](#13.1) [.github/workflows/ci.yml:45-73](), [scripts/build-dist.sh:1-207](), [scripts/build-agent-rootfs.sh:1-180]().
- **[Packaging, Release Workflows and Distribution Channels](#13.2)**: For details on GitHub Actions CI/release pipelines (`release.yml`), local and remote installers (`install.sh`, `install-local.sh`), and distribution channels, see [Packaging, Release Workflows and Distribution Channels](#13.2) [.github/workflows/release.yml:1-164](), [scripts/install.sh:1-110](), [scripts/install-local.sh:1-145]().

Sources: [.github/workflows/ci.yml:45-73](), [.github/workflows/release.yml:1-164](), [scripts/build-dist.sh:1-207](), [scripts/build-agent-rootfs.sh:1-180](), [scripts/install.sh:1-110](), [scripts/install-local.sh:1-145]()

---

