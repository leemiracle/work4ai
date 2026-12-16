<!-- source: DeepWiki mcp.deepwiki.com · repo k3s-io/k3s · page 2 Installation & Distribution · fetched 2026-11-19 -->

# Installation & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILDING.md](BUILDING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [channel.yaml](channel.yaml)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/Dockerfile](package/Dockerfile)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [scripts/git_version.sh](scripts/git_version.sh)
- [scripts/image_scan.sh](scripts/image_scan.sh)
- [scripts/package-image](scripts/package-image)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



This section covers K3s's installation system, distribution mechanisms, and release management infrastructure. As a parent page, it provides a high-level overview of how K3s binaries and components are packaged, distributed, and installed on target systems. For detailed technical mechanics, consult the child pages linked throughout this section.

## Installation & Distribution Overview

K3s is packaged as a single binary and distributed through multiple channels, supporting quick network installations, air-gapped environments, and containerized deployments [README.md:13-35](). The packaging and distribution pipeline integrates release management, installation scripts, system configuration, and container image generation.

```mermaid
graph TB
    subgraph "Distribution Sources"
        CHANNELS["channel.yaml"]
        GITHUB["GitHub Releases"]
        S3["AWS S3 CI Builds"]
    end
    
    subgraph "Packaging and Build"
        DOCKERFILE["package/Dockerfile"]
        MAKEFILE["Makefile"]
    end
    
    subgraph "Installation System"
        INSTALL_SH["install.sh"]
        RPM_INSTALL["package/rpm/install.sh"]
    end
    
    subgraph "Target Execution"
        SYSTEMD["k3s.service"]
        SYSSETUP["pkg/agent/syssetup/setup.go"]
    end
    
    CHANNELS --> INSTALL_SH
    GITHUB --> INSTALL_SH
    S3 --> INSTALL_SH
    MAKEFILE --> DOCKERFILE
    INSTALL_SH --> SYSTEMD
    SYSTEMD --> SYSSETUP
```
Sources: `[channel.yaml:1-84]`, `[install.sh:1-1219]`, `[package/Dockerfile:1-37]`, `[Makefile:1-84]`, `[k3s.service:1-28]`, `[pkg/agent/syssetup/setup.go:1-127]`

## 2.1. Install Script Mechanics

The primary installation vector relies on `install.sh` and `package/rpm/install.sh`, which automate environment detection, system supervisor selection (`systemd` or `OpenRC`), binary downloading, checksum verification, and service registration [install.sh:122-132](), [package/rpm/install.sh:115-126](). The script performs initial validation using functions like `verify_system()` and `setup_env()` to parse execution modes and environment flags [install.sh:122-132](), [install.sh:173-208]().

For a comprehensive deep dive into system detection, SELinux policy installation, systemd/OpenRC service unit creation, and utility script generation (`k3s-killall.sh`, `k3s-uninstall.sh`), see [Install Script Mechanics](#2.1).

Sources: `[install.sh:122-208]`, `[package/rpm/install.sh:115-220]`

## 2.2. Installation Options & Configuration

K3s accepts configuration via command-line arguments, environment variables prefixed with `K3S_`, and configuration files [install.sh:16-101](). Environment preservation ensures that flags like `INSTALL_K3S_EXEC`, `K3S_URL`, and `K3S_TOKEN` pass securely from the installer into systemd service environments defined in `k3s.service` [install.sh:16-38](), [k3s.service:1-27](). System setup routines also configure critical kernel modules and sysctls required for container networking and proxy operations [pkg/agent/syssetup/setup.go:29-55]().

For detailed documentation on available environment variables, configuration files, and deployment modes (server vs. agent), see [Installation Options & Configuration](#2.2).

Sources: `[install.sh:16-101]`, `[k3s.service:1-28]`, `[pkg/agent/syssetup/setup.go:29-55]`

## 2.3. Airgap Installation

In environments without outbound internet access, K3s supports offline installations using pre-downloaded airgap image bundles and architecture-specific image lists. The build system coordinates airgap packaging via the `airgap` target in the `Makefile`, producing compressed archives that bundle containerd images and binaries together [Makefile:77-80]().

For details on airgap image bundles, required image lists, and offline deployment procedures, see [Airgap Installation](#2.3).

Sources: `[Makefile:77-80]`

## 2.4. Release Channels

Version tracking and automated upgrades are managed through a channel configuration structure defined in `channel.yaml` [channel.yaml:1-83](). Channels such as `stable`, `latest`, and `testing` map version resolution rules, regular expression matchers (`latestRegexp`), and exclusion rules (`excludeRegexp`) to specific GitHub releases [channel.yaml:2-83]().

For a complete explanation of version resolution logic, channel endpoints, and stability tags, see [Release Channels](#2.4).

Sources: `[channel.yaml:1-84]`

## 2.5. Docker Image Packaging

K3s container images are constructed using a multi-stage `package/Dockerfile` that ingests architecture-specific data tarballs (`data-linux-${TARGETARCH}.tar.zst`), extracts root filesystem components, initializes runtime directories, and sets appropriate environment variables [package/Dockerfile:1-36](). The image packaging script (`scripts/package-image`) coordinates local Docker builds and container vulnerability scanning [scripts/package-image:1-20]().

For detailed documentation on the multi-stage Dockerfile, image tagging strategies, and container registry distribution, see [Docker Image Packaging](#2.5).

Sources: `[package/Dockerfile:1-37]`, `[scripts/package-image:1-21]`

---

