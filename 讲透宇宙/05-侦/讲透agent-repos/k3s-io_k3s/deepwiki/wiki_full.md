# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [GOVERNANCE.md](GOVERNANCE.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docker-compose.yml](docker-compose.yml)
- [docs/adrs/add-dual-stack-support-to-netpol-agent.md](docs/adrs/add-dual-stack-support-to-netpol-agent.md)
- [docs/adrs/deprecating-and-removing-flags.md](docs/adrs/deprecating-and-removing-flags.md)
- [docs/adrs/gh-branch-strategy.md](docs/adrs/gh-branch-strategy.md)
- [docs/adrs/record-architecture-decisions.md](docs/adrs/record-architecture-decisions.md)
- [docs/adrs/standalone-containerd.md](docs/adrs/standalone-containerd.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



## Purpose and Scope

This document provides a comprehensive overview of K3s, explaining its purpose as a lightweight Kubernetes distribution, its architectural philosophy, and key differentiators from standard Kubernetes. It covers the fundamental design decisions, component organization, and distribution model that make K3s suitable for edge, IoT, and resource-constrained environments.

For detailed information about specific subsystems, see:
- Installation processes and mechanisms: [Installation & Distribution](#2)
- Runtime architecture and component lifecycle: [Core Runtime Architecture](#3)
- Embedded services and controllers: [Embedded Services & Controllers](#4)
- Build system and artifact generation: [Build System & Infrastructure](#5)

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:51-98](), [pkg/agent/run.go:55-115]()

## What is K3s

K3s is a certified, production-ready Kubernetes distribution designed to be lightweight, easy to install, and suitable for resource-constrained environments. It packages Kubernetes and all required dependencies into a single binary of less than 100MB, making it ideal for edge computing, IoT devices, CI/CD pipelines, and development environments.

The project maintains forks of core Kubernetes components (`k8s.io/*` replaced with `github.com/k3s-io/kubernetes` in `go.mod`) to optimize them for lightweight deployments while remaining fully compliant with upstream Kubernetes APIs and conformance tests.

Sources: [go.mod:38-78](), [pkg/cli/server/server.go:51-65](), [README.md:1-36]()

## Architectural Philosophy

### Single Binary Design

K3s implements a **multicall binary pattern** where a single executable (`k3s`) can operate as different components based on how it is invoked (`os.Args[0]` or subcommand dispatch). This design dramatically reduces disk footprint and simplifies deployment.

```mermaid
graph TB
    Binary["k3s_binary<br/>(multicall executable)"]
    
    Binary --> Server["pkg/cli/server/server.go<br/>Run()"]
    Binary --> Agent["pkg/cli/agent/agent.go<br/>Run()"]
    Binary --> Kubectl["kubectl<br/>CLI utility"]
    Binary --> Crictl["crictl<br/>Runtime CLI"]
    Binary --> EtcdSnapshot["etcd-snapshot<br/>Backup subcommand"]
    
    Server --> ControlPlane["pkg/daemons/control/server.go<br/>Server()"]
    Server --> DataStore["go.etcd.io/etcd<br/>or Kine Datastore"]
    Server --> EmbeddedAgent["Embedded Agent<br/>(optional)"]
    
    Agent --> Kubelet["k8s.io/kubelet<br/>Kubelet"]
    Agent --> KubeProxy["k8s.io/kube-proxy<br/>KubeProxy"]
    Agent --> Containerd["github.com/containerd/containerd/v2<br/>Containerd"]
    Agent --> Tunnel["pkg/agent/tunnel<br/>Tunnel Client"]

    style Binary fill:none
    style Server fill:none
    style Agent fill:none
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for multicall binary dispatch.*

Sources: [go.mod:11-31](), [pkg/cli/server/server.go:51-57](), [pkg/daemons/control/server.go:69-106]()

### Embedded Components Philosophy

Unlike standard Kubernetes which requires separate installation of essential services, K3s embeds critical components directly into the distribution via module replacements and statically compiled runtimes:

| Component | Purpose | Standard K8s | K3s Approach |
|-----------|---------|--------------|--------------|
| **Container Runtime** | Run containers | Separate installation (containerd/CRI-O) | Embedded containerd (`github.com/k3s-io/containerd/v2`) |
| **CNI Plugin** | Pod networking | Manual installation (Calico/Flannel/etc) | Embedded Flannel (`github.com/flannel-io/flannel`) |
| **CoreDNS** | Cluster DNS | Addon | Embedded manifest |
| **Ingress Controller** | HTTP routing | Separate installation | Embedded Traefik |
| **Metrics Server** | Resource metrics | Addon | Embedded manifest |
| **Storage Provisioner** | Dynamic volumes | Cloud-specific/manual | Embedded local-path-provisioner |
| **Service Load Balancer** | LoadBalancer services | Cloud-specific | Embedded Klipper LB |

Sources: [go.mod:11-22](), [pkg/daemons/config/types.go:34-104]()

### Kubernetes Fork Strategy

K3s maintains strategic forks of core Kubernetes ecosystem components to optimize for size, performance, and specific use cases. These forks are declared via `replace` directives in `go.mod`.

```mermaid
graph LR
    subgraph "Upstream Projects"
        K8sUpstream["kubernetes/kubernetes<br/>v1.37.0"]
        ContainerdUpstream["containerd/containerd<br/>v2.3.4"]
        EtcdUpstream["etcd-io/etcd<br/>v3.7.1"]
    end
    
    subgraph "K3s Forks"
        K8sFork["github.com/k3s-io/kubernetes<br/>v1.37.0-k3s1"]
        ContainerdFork["github.com/k3s-io/containerd/v2<br/>v2.3.4-k3s1"]
        EtcdFork["go.etcd.io/etcd<br/>v3.7.1-k3s1"]
    end
    
    subgraph "K3s Binary Execution"
        K3sExec["github.com/k3s-io/k3s<br/>Multicall Binary"]
    end
    
    K8sUpstream -.sync.-> K8sFork
    ContainerdUpstream -.sync.-> ContainerdFork
    EtcdUpstream -.sync.-> EtcdFork
    
    K8sFork --> K3sExec
    ContainerdFork --> K3sExec
    EtcdFork --> K3sExec

    style K3sExec fill:none
```

Sources: [go.mod:11-76]()

## Key Differentiators from Standard Kubernetes

### 1. Installation Simplicity

K3s provides a single installation script (`install.sh`) that automates downloading the binary, configuring systemd or OpenRC services, and setting up necessary system states.

Sources: [install.sh:1-132]()

### 2. Resource Footprint

By running core control plane components inside a single process and embedding lightweight container runtimes and storage providers, K3s achieves a significantly smaller memory and binary footprint compared to upstream Kubernetes toolchains.

Sources: [README.md:13-52]()

### 3. Database Flexibility

K3s supports multiple datastore backends through `github.com/k3s-io/kine` or embedded etcd (`go.etcd.io/etcd/server/v3`):
- SQLite (default for single-server)
- Embedded etcd (HA clusters)
- External PostgreSQL, MySQL, MariaDB via Kine

Sources: [go.mod:26-31](), [pkg/cli/cmds/server.go:60-63](), [pkg/daemons/control/server.go:69-106]()

### 4. Simplified Network Architecture

K3s utilizes a built-in WebSocket tunnel system (`remotedialer`) managed via `pkg/agent/tunnel` and `pkg/daemons/control` to enable secure, bi-directional communication between the control plane and worker nodes without requiring direct public exposure of the kubelet API port.

Sources: [pkg/daemons/control/server.go:40-65](), [pkg/agent/run.go:157-159]()

### 5. Cloud Controller Manager Integration

K3s integrates a lightweight cloud controller manager (`pkg/cloudprovider`) for node lifecycle management and service load balancing (`ServiceLB`).

Sources: [pkg/daemons/control/server.go:99-103](), [pkg/agent/run.go:25]()

## Core Components Map

The following diagram maps high-level system components to their exact code entry points and execution flow structures in the codebase:

```mermaid
graph TB
    subgraph "Server Control Plane"
        ServerCLI["pkg/cli/server/server.go<br/>Run()"]
        ServerCore["pkg/server/server.go<br/>StartServer()"]
        ControlPlane["pkg/daemons/control/server.go<br/>Server()"]
        APIServer["k8s.io/kubernetes/pkg/controlplane<br/>apiServer()"]
        Scheduler["k8s.io/kubernetes/pkg/scheduler<br/>scheduler()"]
        ControllerMgr["k8s.io/kubernetes/pkg/controller<br/>controllerManager()"]
    end
    
    subgraph "Agent Runtime"
        AgentCLI["pkg/cli/agent/agent.go<br/>Run()"]
        AgentCore["pkg/agent/run.go<br/>run()"]
        AgentConfig["pkg/agent/config/config.go<br/>Get()"]
        Kubelet["k8s.io/kubernetes/pkg/kubelet"]
    end
    
    ServerCLI --> ServerCore
    ServerCore --> ControlPlane
    ControlPlane --> APIServer
    ControlPlane --> Scheduler
    ControlPlane --> ControllerMgr
    
    AgentCLI --> AgentCore
    AgentCore --> AgentConfig
    AgentCore --> Kubelet

    style ServerCLI fill:none
    style AgentCLI fill:none
```
*Diagram 2: Code Entity Space mapping for Server and Agent initialization flows.*

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:72-78](), [pkg/daemons/control/server.go:67-106](), [pkg/agent/run.go:55-115](), [pkg/agent/config/config.go:49-75]()

## Distribution and Packaging Model

K3s produces self-contained binaries, container images (`rancher/k3s`), and air-gapped image bundles packaged via build scripts and container definitions.

Sources: [Dockerfile.test:1-14](), [install.sh:102-105]()

## Version and Release Management

K3s versioning follows the upstream Kubernetes release tag appended with the K3s patch level (e.g., `v1.37.0-k3s1`). Version resolution and update channels are controlled via channel definitions and release metadata.

Sources: [go.mod:38-78](), [install.sh:94-100]()

## Configuration Philosophy

K3s emphasizes convention over configuration, providing robust defaults (such as default cluster CIDRs, service CIDRs, and data directories) while permitting overrides via CLI flags, environment variables (`K3S_*`), and YAML configuration files.

Sources: [install.sh:16-101](), [pkg/cli/cmds/server.go:121-189](), [pkg/daemons/config/types.go:169-200]()

## Summary

K3s provides a complete, conformant Kubernetes distribution optimized for lightweight execution through a single multicall binary architecture, embedded container runtimes (`containerd`), integrated storage and networking (`Flannel`, `local-path-provisioner`), and streamlined control-plane initialization routines.

Sources: [go.mod:1-78](), [pkg/cli/server/server.go:51-73](), [README.md:1-52]()

---

# Page: Installation & Distribution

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

# Page: Install Script Mechanics

# Install Script Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



## Purpose and Scope

This document provides a detailed technical analysis of the K3s installation script (`install.sh`), which serves as the primary entry point for installing K3s on Linux systems. The script handles system detection, binary installation, SELinux configuration, service file generation, and system integration.

For information about installation configuration options and environment variables, see [Installation Options & Configuration](#2.2). For airgap installation procedures, see [Airgap Installation](#2.3). For release channel configuration, see [Release Channels](#2.4).

Sources: [install.sh:1-102](), [package/rpm/install.sh:1-91]()

## Installation Entry Point and Execution Flow

The install script is designed to be executed either directly or via `curl`:

```bash
curl -sfL https://get.k3s.io | sh -
# or with environment variables
curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--disable=traefik" sh -
```

### Overall Execution Flow

```mermaid
graph TB
    START[""Script Entry Point""]
    VERIFY[""verify_system()""]
    SETUP[""setup_env()""]
    DOWNLOAD[""download_and_verify()""]
    SYMLINKS[""create_symlinks()""]
    KILLALL[""create_killall()""]
    UNINSTALL[""create_uninstall()""]
    ENV_FILE[""create_env_file()""]
    SERVICE[""create_service_file()""]
    ENABLE[""service_enable_and_start()""]
    
    START --> VERIFY
    VERIFY --> SETUP
    SETUP --> DOWNLOAD
    DOWNLOAD --> SYMLINKS
    SYMLINKS --> KILLALL
    KILLALL --> UNINSTALL
    UNINSTALL --> ENV_FILE
    ENV_FILE --> SERVICE
    SERVICE --> ENABLE
```
Sources: [install.sh:1-1218](), [package/rpm/install.sh:1-814]()

## System Detection

The script supports two init systems: systemd and openrc. Detection occurs early in execution to determine how to register K3s as a system service.

### System Detection Logic

```mermaid
graph TB
    DETECT[""verify_system()""]
    OPENRC_CHECK[""Check /sbin/openrc-run executable?""]
    SYSTEMD_CHECK[""Check systemctl available?""]
    SET_OPENRC[""Set HAS_OPENRC=true""]
    SET_SYSTEMD[""Set HAS_SYSTEMD=true""]
    FATAL[""fatal: Can not find systemd or openrc""]
    
    DETECT --> OPENRC_CHECK
    OPENRC_CHECK -->|"Yes"| SET_OPENRC
    OPENRC_CHECK -->|"No"| SYSTEMD_CHECK
    SYSTEMD_CHECK -->|"Yes"| SET_SYSTEMD
    SYSTEMD_CHECK -->|"No"| FATAL
```
Sources: [install.sh:122-132](), [package/rpm/install.sh:116-126]()

The script sets `HAS_SYSTEMD` or `HAS_OPENRC` flags, which determine:
- Service file location and format
- Environment file location
- Service enable/start commands

| Init System | Service File Location | Environment File Location |
|-------------|----------------------|---------------------------|
| systemd | `/etc/systemd/system/${SERVICE_K3S}` | `/etc/systemd/system/${SERVICE_K3S}.env` |
| openrc | `/etc/init.d/${SYSTEM_NAME}` | `/etc/rancher/k3s/${SYSTEM_NAME}.env` |

Sources: [install.sh:122-132](), [package/rpm/install.sh:116-126]()

## Environment Variable Processing

The `setup_env()` function processes command-line arguments and environment variables to determine the installation mode and configuration.

### Command Determination Logic

```mermaid
graph TB
    SETUP[""setup_env()""]
    ARG_CHECK[""Check first argument""]
    FLAG_OR_EMPTY[""Flags only or empty?""]
    URL_CHECK[""K3S_URL set?""]
    TOKEN_CHECK[""K3S_TOKEN or K3S_TOKEN_FILE set?""]
    CMD_SERVER[""CMD_K3S=server""]
    CMD_AGENT[""CMD_K3S=agent""]
    CMD_EXPLICIT[""CMD_K3S=$1""]
    FATAL_TOKEN[""fatal: K3S_TOKEN required""]
    
    SETUP --> ARG_CHECK
    ARG_CHECK -->|"Flag or empty"| FLAG_OR_EMPTY
    FLAG_OR_EMPTY --> URL_CHECK
    URL_CHECK -->|"Not set"| CMD_SERVER
    URL_CHECK -->|"Set"| TOKEN_CHECK
    TOKEN_CHECK -->|"Set"| CMD_AGENT
    TOKEN_CHECK -->|"Not set"| FATAL_TOKEN
    ARG_CHECK -->|"Command provided"| CMD_EXPLICIT
```
Sources: [install.sh:173-192](), [package/rpm/install.sh:155-180]()

### System Name Resolution

The script determines the systemd service name based on the command:

| Condition | Service Name | Example |
|-----------|--------------|---------|
| `CMD_K3S=server` and no `INSTALL_K3S_NAME` | `k3s` | `k3s.service` |
| `CMD_K3S=agent` and no `INSTALL_K3S_NAME` | `k3s-agent` | `k3s-agent.service` |
| `INSTALL_K3S_NAME=worker1` | `k3s-worker1` | `k3s-worker1.service` |

Sources: [install.sh:199-208](), [package/rpm/install.sh:185-194]()

### Key Environment Variables

The following environment variables control script behavior:

| Variable | Default | Purpose |
|----------|---------|---------|
| `INSTALL_K3S_SKIP_DOWNLOAD` | false | Skip binary download |
| `INSTALL_K3S_SKIP_START` | false | Skip service start |
| `INSTALL_K3S_SKIP_ENABLE` | false | Skip service enable |
| `INSTALL_K3S_BIN_DIR` | `/usr/local/bin` | Binary installation directory |
| `INSTALL_K3S_SYSTEMD_DIR` | `/etc/systemd/system` | Systemd service directory |
| `INSTALL_K3S_CHANNEL` | `stable` | Release channel |
| `INSTALL_K3S_VERSION` | (latest) | Specific version to install |
| `K3S_URL` | (empty) | Server URL for agents |
| `K3S_TOKEN` | (empty) | Authentication token |

Sources: [install.sh:16-101](), [package/rpm/install.sh:15-91]()

## Binary Download and Verification

The download process involves architecture detection, version resolution, hash verification, and binary installation.

### Download Flow

```mermaid
graph TB
    DOWNLOAD[""download_and_verify()""]
    SKIP_CHECK[""INSTALL_K3S_SKIP_DOWNLOAD set?""]
    SKIP[""verify_k3s_is_executable()""]
    ARCH[""setup_verify_arch()""]
    DOWNLOADER[""verify_downloader()""]
    TMP[""setup_tmp()""]
    VERSION[""get_release_version()""]
    HASH[""download_hash()""]
    MATCH[""installed_hash_matches()?""]
    BIN[""download_binary()""]
    VERIFY[""verify_binary()""]
    INSTALL[""setup_binary()""]
    
    DOWNLOAD --> SKIP_CHECK
    SKIP_CHECK -->|"Yes"| SKIP
    SKIP_CHECK -->|"No"| ARCH
    ARCH --> DOWNLOADER
    DOWNLOADER --> TMP
    TMP --> VERSION
    VERSION --> HASH
    HASH --> MATCH
    MATCH -->|"No match"| BIN
    BIN --> VERIFY
    VERIFY --> INSTALL
    MATCH -->|"Match"| SKIP
```
Sources: [install.sh:730-751]()

### Architecture Detection

The script maps system architectures to K3s binary suffixes:

| System Architecture | K3s ARCH | Binary Suffix |
|---------------------|----------|---------------|
| `x86_64`, `amd64` | `amd64` | (none) |
| `aarch64`, `arm64` | `arm64` | `-arm64` |
| `arm*` | `arm` | `-armhf` |
| `s390x` | `s390x` | `-s390x` |

Sources: [install.sh:297-329]()

### Version Resolution

```mermaid
graph TB
    GET_VER[""get_release_version()""]
    PR_CHECK[""INSTALL_K3S_PR set?""]
    COMMIT_CHECK[""INSTALL_K3S_COMMIT set?""]
    VERSION_CHECK[""INSTALL_K3S_VERSION set?""]
    PR[""Get PR artifact""]
    COMMIT[""Use commit URL""]
    EXPLICIT[""Use explicit version""]
    CHANNEL[""Query channel URL""]
    
    GET_VER --> PR_CHECK
    PR_CHECK -->|"Yes"| PR
    PR_CHECK -->|"No"| COMMIT_CHECK
    COMMIT_CHECK -->|"Yes"| COMMIT
    COMMIT_CHECK -->|"No"| VERSION_CHECK
    VERSION_CHECK -->|"Yes"| EXPLICIT
    VERSION_CHECK -->|"No"| CHANNEL
```
Sources: [install.sh:358-382]()

### Binary Installation

The `setup_binary()` function performs:
1. Sets executable permissions (`chmod 755`)
2. Changes ownership to `root:root`
3. Moves binary to `${BIN_DIR}/k3s`

Sources: [install.sh:552-557]()

## SELinux Configuration

On SELinux-enabled systems, the script installs the `k3s-selinux` policy package and configures appropriate security contexts.

### SELinux Setup Flow

```mermaid
graph TB
    SETUP[""setup_selinux()""]
    CHANNEL_MAP[""Map channel to RPM channel""]
    OS_DETECT[""Detect OS distribution""]
    SKIP_CHECK[""Skip SELinux RPM?""]
    GET_VERSION[""get_k3s_selinux_version()""]
    INSTALL_RPM[""install_selinux_rpm()""]
    CHCON[""Apply container_runtime_exec_t""]
    CHECK[""Policy installed?""]
    WARN_REBOOT[""Warn: reboot required""]
    
    SETUP --> CHANNEL_MAP
    CHANNEL_MAP --> OS_DETECT
    OS_DETECT --> SKIP_CHECK
    SKIP_CHECK -->|"No"| GET_VERSION
    GET_VERSION --> INSTALL_RPM
    INSTALL_RPM --> CHCON
    CHCON --> CHECK
    CHECK -->|"Not found"| WARN_REBOOT
    SKIP_CHECK -->|"Yes"| CHCON
```
Sources: [install.sh:560-647](), [tests/docker/selinux/selinux_test.go:1-186]()

### Distribution Detection

The script identifies the Linux distribution to determine the correct package manager and repository configuration:

| Distribution | `rpm_target` | `rpm_site_infix` | Package Installer |
|--------------|--------------|------------------|-------------------|
| SUSE/SLE Micro | `sle` | `microos` or `slemicro` | `zypper` |
| CoreOS/Fedora IoT | `coreos` | `coreos` | `rpm-ostree` |
| RHEL/CentOS 7 | `el7` | `centos/7` | `yum` |
| RHEL/CentOS 8 | `el8` | `centos/8` | `yum`/`dnf` |
| RHEL/CentOS 9+ | `el9` | `centos/9` | `yum`/`dnf` |

Sources: [install.sh:578-605]()

### Security Context Application

After binary installation, the script applies the SELinux context using `chcon`:

```bash
chcon -u system_u -r object_r -t container_runtime_exec_t ${BIN_DIR}/k3s
```

Sources: [install.sh:635]()

## Service File Generation

The script generates systemd unit files or openrc init scripts based on the detected init system.

### Systemd Service File Structure

```mermaid
graph TB
    CREATE[""create_systemd_service_file()""]
    UNIT[""Unit section""]
    INSTALL[""Install section""]
    SERVICE[""Service section""]
    TYPE[""Type=notify / exec""]
    ENV[""EnvironmentFile directives""]
    LIMITS[""Resource limits""]
    PRE[""ExecStartPre""]
    EXEC[""ExecStart""]
    
    CREATE --> UNIT
    CREATE --> INSTALL
    CREATE --> SERVICE
    SERVICE --> TYPE
    SERVICE --> ENV
    SERVICE --> LIMITS
    SERVICE --> PRE
    SERVICE --> EXEC
```
Sources: [install.sh:978-1013](), [k3s.service:1-27]()

### Systemd Service File Content

The generated systemd service file includes:
- `Type=notify` (server) or `Type=exec` (agent)
- `EnvironmentFile=-/etc/default/%N`
- `EnvironmentFile=-/etc/sysconfig/%N`
- `EnvironmentFile=-${FILE_K3S_ENV}`
- `KillMode=process`
- `Delegate=yes`
- Resource limits set to infinity
- `ExecStartPre=-/sbin/modprobe br_netfilter`
- `ExecStartPre=-/sbin/modprobe overlay`
- `ExecStart=${BIN_DIR}/k3s ${CMD_K3S_EXEC}`
- `Restart=always`
- `RestartSec=5s`

Sources: [install.sh:978-1013](), [k3s.service:1-27]()

## Utility Script Generation

The install script generates two utility scripts: `k3s-killall.sh` for stopping K3s processes and `k3s-uninstall.sh` for complete removal.

### k3s-killall.sh Structure

```mermaid
graph TB
    KILLALL[""k3s-killall.sh generation""]
    ROOT_CHECK[""Root privilege check""]
    PATH_SETUP[""Add K3s bin dirs to PATH""]
    STOP_SERVICES[""Stop systemd/openrc services""]
    KILL_TREE[""Kill process tree""]
    KILL_SHIMS[""Kill containerd shims""]
    UNMOUNT[""Unmount filesystems""]
    NET_NS[""Remove CNI namespaces""]
    INTERFACES[""Remove network interfaces""]
    IPTABLES[""Clean iptables rules""]
    
    KILLALL --> ROOT_CHECK
    ROOT_CHECK --> PATH_SETUP
    PATH_SETUP --> STOP_SERVICES
    STOP_SERVICES --> KILL_SHIMS
    KILL_SHIMS --> UNMOUNT
    UNMOUNT --> NET_NS
    NET_NS --> INTERFACES
    INTERFACES --> IPTABLES
```
Sources: [install.sh:774-872]()

## Symlink Creation

The script creates symlinks for common Kubernetes tools that K3s provides through its multicall binary (`kubectl`, `crictl`, `ctr`).

Sources: [install.sh:754-771]()

## Integration with System Components

The install script integrates K3s with system components like kernel modules and sysctl configuration.

### Kernel Module Loading

The systemd service file and agent setup load required kernel modules:
- `br_netfilter`
- `overlay`
- `nf_conntrack`
- `iptable_nat`
- `iptable_filter`

Sources: [install.sh:1007-1008](), [pkg/agent/syssetup/setup.go:18-43]()

### Sysctl Configuration

K3s configures kernel parameters at runtime for networking:
- `net/ipv4/conf/all/forwarding = 1`
- `net/bridge/bridge-nf-call-iptables = 1`

Sources: [pkg/agent/syssetup/setup.go:48-59]()

---

# Page: Installation Options & Configuration

# Installation Options & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/configfilearg/defaultparser.go](pkg/configfilearg/defaultparser.go)
- [pkg/configfilearg/defaultparser_test.go](pkg/configfilearg/defaultparser_test.go)
- [pkg/configfilearg/parser.go](pkg/configfilearg/parser.go)
- [pkg/configfilearg/parser_test.go](pkg/configfilearg/parser_test.go)
- [pkg/configfilearg/testdata/data.yaml](pkg/configfilearg/testdata/data.yaml)
- [pkg/configfilearg/testdata/data.yaml.d/01-data.yml](pkg/configfilearg/testdata/data.yaml.d/01-data.yml)
- [pkg/configfilearg/testdata/data.yaml.d/02-data-ignore-this.txt](pkg/configfilearg/testdata/data.yaml.d/02-data-ignore-this.txt)
- [pkg/configfilearg/testdata/data.yaml.d/02-data.yaml](pkg/configfilearg/testdata/data.yaml.d/02-data.yaml)
- [pkg/configfilearg/testdata/defaultdata.yaml](pkg/configfilearg/testdata/defaultdata.yaml)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



This document covers installation modes, configuration options, and system requirements for K3s. It explains how K3s can be deployed as a server or agent, how configuration files and environment variables are parsed by `configfilearg.Parser`, and how system-level parameters are configured via `syssetup.Configure()`.

For details on install script execution mechanics, see [Install Script Mechanics](#2.1). For offline installation procedures, see [Airgap Installation](#2.3).

## Installation Modes

K3s supports two primary installation modes that determine the role of the node in the cluster, initialized by `setup_env()` in `install.sh`.

### Server vs Agent Mode Decision

```mermaid
flowchart TD
    Start["install.sh:setup_env()"] --> CheckArgs["Check first script argument"]
    CheckArgs --> IsCommand{"Explicit command<br/>(server/agent)?"}
    IsCommand -->|Yes| UseCommand["CMD_K3S = argument"]
    IsCommand -->|No| CheckURL{"K3S_URL set?"}
    CheckURL -->|No| DefaultServer["CMD_K3S = server"]
    CheckURL -->|Yes| CheckToken{"K3S_TOKEN or<br/>K3S_TOKEN_FILE set?"}
    CheckToken -->|No| Fatal["fatal() 'token required'"]
    CheckToken -->|Yes| DefaultAgent["CMD_K3S = agent"]
    
    UseCommand --> CreateService["Service creation"]
    DefaultServer --> CreateService
    DefaultAgent --> CreateService
```
Sources: [install.sh:173-192]()

### Server Mode

Server mode runs the Kubernetes control plane components, including the API server, scheduler, controller manager, and embedded etcd datastore.

- **Default Systemd Service Name:** `k3s` ([install.sh:199-204](), [package/rpm/install.sh:188-193]())
- **Default Systemd Type:** `notify` ([package/rpm/install.sh:214-215]())
- **Port:** Listens on port `6443` for API requests.

Sources: [install.sh:199-204](), [package/rpm/install.sh:188-219]()

### Agent Mode

Agent mode runs worker node components (`kubelet`, `kube-proxy`, container runtime) pointing to a server via `K3S_URL`.

- **Default Systemd Service Name:** `k3s-agent` ([install.sh:199-207]())
- **Default Systemd Type:** `exec` or `notify` ([package/rpm/install.sh:214-218]())

Sources: [install.sh:173-186](), [package/rpm/install.sh:210-218]()

---

## Configuration Methods & Parsing Architecture

K3s merges options from environment variables, command-line arguments, and YAML configuration files parsed by `configfilearg.Parser`.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ConfigFile["/etc/rancher/k3s/config.yaml"]
        EnvVars["Environment Variables (K3S_*)"]
        CLIArgs["CLI Arguments"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Parser["configfilearg.Parser<br/>pkg/configfilearg/parser.go"]
        ParseMethod["Parser.Parse()<br/>pkg/configfilearg/parser.go:38-62"]
        FindString["Parser.FindString()<br/>pkg/configfilearg/parser.go:105-150"]
        StripFlags["Parser.stripInvalidFlags()<br/>pkg/configfilearg/parser.go:64-99"]
    end

    ConfigFile --> Parser
    EnvVars --> Parser
    CLIArgs --> Parser
    Parser --> ParseMethod
    Parser --> FindString
    ParseMethod --> StripFlags
```
Sources: [pkg/configfilearg/parser.go:20-62](), [pkg/configfilearg/parser.go:64-99](), [pkg/configfilearg/parser.go:105-150]()

### Configuration File Parsing

The `configfilearg.Parser` struct reads YAML configuration files (and `.d` dropin directories via `dotDFiles()`), validates flags against `ValidFlags` using `stripInvalidFlags()`, and prepends them to CLI arguments.

- **Default Config Path:** `/etc/rancher/k3s/config.yaml` ([pkg/configfilearg/defaultparser.go:17]())
- **Environment Override:** `K3S_CONFIG_FILE` ([pkg/configfilearg/defaultparser.go:16]())

Sources: [pkg/configfilearg/parser.go:20-150](), [pkg/configfilearg/defaultparser.go:13-56]()

### Environment Variables

| Variable | Scope | Purpose |
|----------|-------|---------|
| `INSTALL_K3S_SKIP_DOWNLOAD` | Installer | Skip binary download |
| `INSTALL_K3S_VERSION` | Installer | Target release version |
| `K3S_URL` | Runtime | Server URL for agent connection |
| `K3S_TOKEN` | Runtime | Shared cluster authentication token |
| `K3S_TOKEN_FILE` | Runtime | Path to authentication token file |

Sources: [install.sh:16-101](), [package/rpm/install.sh:15-91]()

---

## System Requirements & Kernel Setup

K3s requires specific kernel modules and sysctl tuning applied through `syssetup.Configure()`.

```mermaid
flowchart TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Configure["syssetup.Configure()<br/>pkg/agent/syssetup/setup.go:32-55"]
        LoadMod["loadKernelModule()<br/>pkg/agent/syssetup/setup.go:18-27"]
        GetSysctls["kernelSysctls()<br/>pkg/agent/syssetup/setup.go:62-95"]
        Conntrack["getConntrackMax()<br/>pkg/agent/syssetup/setup.go:101-116"]
    end

    Configure --> LoadMod
    LoadMod -->|Modules| ModList["overlay, nf_conntrack,<br/>br_netfilter, iptable_nat"]
    Configure --> GetSysctls
    GetSysctls --> Conntrack
    Conntrack -->|nf_conntrack_max| SysctlApply["sys.SetSysctl()"]
```
Sources: [pkg/agent/syssetup/setup.go:18-126]()

### Kernel Modules and Sysctls

`syssetup.Configure()` ensures the following kernel modules and sysctls are active:
- `overlay`, `nf_conntrack`, `br_netfilter`, `iptable_nat`, `iptable_filter` ([pkg/agent/syssetup/setup.go:33-37]())
- IPv4/IPv6 forwarding enabled (`net/ipv4/conf/all/forwarding = 1`) ([pkg/agent/syssetup/setup.go:67]())
- Connection tracking maximum computed via `getConntrackMax()` ([pkg/agent/syssetup/setup.go:84-86](), [pkg/agent/syssetup/setup.go:101-116]())

Sources: [pkg/agent/syssetup/setup.go:18-126]()

---

## Service Configuration & Docker Integration

K3s supports systemd and OpenRC, managing service lifecycle via unit files like `k3s.service`.

- **Systemd Unit File:** Located at `/etc/systemd/system/k3s.service` ([k3s.service:1-27]()), configured with `Type=notify`, `LimitNOFILE=1048576`, and `Delegate=yes`.
- **Docker Compose Deployment:** Supported via `docker-compose.yml` ([docker-compose.yml:1-52]()), mounting `/var/lib/rancher/k3s` and setting privileged mode.

Sources: [k3s.service:1-27](), [docker-compose.yml:1-52]()

---

# Page: Airgap Installation

# Airgap Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/coredns.yaml](manifests/coredns.yaml)
- [manifests/local-storage.yaml](manifests/local-storage.yaml)
- [manifests/metrics-server/aggregated-metrics-reader.yaml](manifests/metrics-server/aggregated-metrics-reader.yaml)
- [manifests/metrics-server/metrics-server-deployment.yaml](manifests/metrics-server/metrics-server-deployment.yaml)
- [manifests/metrics-server/metrics-server-service.yaml](manifests/metrics-server/metrics-server-service.yaml)
- [manifests/metrics-server/resource-reader.yaml](manifests/metrics-server/resource-reader.yaml)
- [manifests/traefik.yaml](manifests/traefik.yaml)
- [scripts/airgap/generate-list.sh](scripts/airgap/generate-list.sh)
- [scripts/airgap/image-list.txt](scripts/airgap/image-list.txt)
- [scripts/clean](scripts/clean)
- [scripts/package](scripts/package)
- [scripts/package-airgap](scripts/package-airgap)
- [tests/integration/localstorage/testdata/localstorage_pod.yaml](tests/integration/localstorage/testdata/localstorage_pod.yaml)

</details>



## Purpose and Scope

This document explains the offline (airgap) installation process for K3s, covering the generation of airgap artifacts, the required container images, and the image preloading mechanism used in environments without internet access. For general installation procedures, see [Installation Options & Configuration](#2.2). For details on the build system that produces these artifacts, see [Build Process & Binary Generation](#5.2) and [Docker Image Packaging](#2.5).

Sources: [scripts/airgap/image-list.txt:1-8](), [scripts/package-airgap:1-29]()

## Overview

Airgap installation enables K3s deployment in environments where nodes cannot access external container registries. K3s achieves this by:

1. Pre-packaging all required container images into a compressed archive
2. Automatically loading these images into the containerd runtime during startup
3. Ensuring all core Kubernetes services can start without registry access

The airgap process separates artifact generation (performed on an internet-connected machine) from cluster deployment (performed in the restricted environment).

Sources: [scripts/package-airgap:1-29]()

## Airgap Artifacts

### Artifact Types

K3s produces three airgap artifacts per architecture:

| Artifact | Format | Purpose |
|----------|--------|---------|
| `k3s-airgap-images-<arch>.tar` | Uncompressed tar | Raw Docker image bundle |
| `k3s-airgap-images-<arch>.tar.zst` | Zstandard compressed | Recommended distribution format (high compression) |
| `k3s-airgap-images-<arch>.tar.gz` | Gzip compressed | Alternative format for compatibility |
| `k3s-images.txt` | Text file | Image manifest (amd64 only) |

Supported architectures: `amd64`, `arm64`, `arm` (ARMv7).

Sources: [scripts/package-airgap:23-29]()

### Required Container Images

The airgap bundle includes all images needed for core K3s functionality, as defined in [scripts/airgap/image-list.txt:1-8]():

| Image | Purpose | Component |
|-------|---------|-----------|
| `rancher/klipper-helm` | Helm chart deployment | HelmChart controller |
| `rancher/klipper-lb` | Service load balancing | ServiceLB controller |
| `rancher/local-path-provisioner` | Dynamic volume provisioning | Local storage |
| `rancher/mirrored-coredns-coredns` | Cluster DNS | CoreDNS |
| `rancher/mirrored-library-busybox` | Helper operations | Storage provisioner helper |
| `rancher/mirrored-library-traefik` | Ingress routing | Traefik ingress controller |
| `rancher/mirrored-metrics-server` | Resource metrics | Metrics Server |
| `rancher/mirrored-pause` | Pod sandbox | Containerd pause container |

These images correspond to the embedded services deployed via manifests in [manifests/]().

Sources: [scripts/airgap/image-list.txt:1-8](), [manifests/coredns.yaml:128](), [manifests/traefik.yaml:33-35](), [manifests/local-storage.yaml:69](), [manifests/metrics-server/metrics-server-deployment.yaml:46]()

## Airgap Archive Generation

### Generation Process Flow

Title: Airgap Packaging Process Flow

```mermaid
flowchart TD
    Start["scripts/package-airgap"] --> CheckOS{"OS == linux?"}
    CheckOS -->|No| Exit["Exit (skip)"]
    CheckOS -->|Yes| ParseArgs["Parse architecture argument<br/>Set OPT_PLATFORM if needed"]
    
    ParseArgs --> ReadList["Read image list<br/>scripts/airgap/image-list.txt"]
    ReadList --> PullImages["ctr -n moby images pull<br/>with OPT_PLATFORM flag"]
    
    PullImages --> SaveTar["ctr -n moby images export<br/>dist/artifacts/k3s-airgap-images-ARCH.tar"]
    SaveTar --> CompressZst["zstd compression<br/>-T0 -16 --long=25<br/>→ .tar.zst"]
    CompressZst --> CompressGz["pigz compression<br/>→ .tar.gz"]
    
    CompressGz --> ShaSum["sha256sum generation<br/>→ k3s-airgap-images-ARCH.sha256sum"]
    ShaSum --> Done["Done"]
    
    Done --> ArtifactOut["Output:<br/>dist/artifacts/k3s-airgap-images-ARCH.tar.zst<br/>dist/artifacts/k3s-airgap-images-ARCH.tar.gz<br/>dist/artifacts/k3s-airgap-images-ARCH.sha256sum"]
```

Sources: [scripts/package-airgap:1-29]()

### Script Implementation Details

The generation script [scripts/package-airgap:1-29]() performs the following operations:

**Architecture Handling** [scripts/package-airgap:13-21]():
- Accepts optional architecture argument for cross-platform builds
- Maps `arm` to `--platform=linux/arm/v6 --platform=linux/arm/v7`
- Other architectures use `--platform=linux/${ARCH}`

**Image Pulling & Export** [scripts/package-airgap:23-26]():
- Reads images from `scripts/airgap/image-list.txt`
- Pulls images using containerd (`ctr -n moby images pull`)
- Exports archives using `ctr -n moby images export`

**Compression** [scripts/package-airgap:27-29]():
- `zstd` with level 16 and long mode (25) for high compression
- `pigz` for parallel gzip compression
- `sha256sum` checksum generation

Sources: [scripts/package-airgap:1-29]()

### Integration with Pipeline

```mermaid
flowchart LR
    subgraph "Packaging Orchestration"
        Package["scripts/package"] --> PackageCLI["scripts/package-cli"]
        PackageCLI --> PackageImage["scripts/package-image"]
        PackageImage --> PackageAirgap["scripts/package-airgap"]
    end
    
    PackageAirgap --> Artifacts["dist/artifacts/<br/>k3s-airgap-images-*.tar.{zst,gz}"]
```

Sources: [scripts/package:1-17](), [scripts/package-airgap:1-29]()

## Installation with Airgap Artifacts

### File Placement

For airgap installation, place the compressed archive in the target directory:

**Required Location**: `/var/lib/rancher/k3s/agent/images/`

**Supported Archive Formats**:
- `.tar` (uncompressed)
- `.tar.gz` (gzip)
- `.tar.zst` (zstandard - recommended)

**Placement Example**:
```bash
sudo mkdir -p /var/lib/rancher/k3s/agent/images/
sudo cp k3s-airgap-images-amd64.tar.zst /var/lib/rancher/k3s/agent/images/
```

Sources: [scripts/package-airgap:26-28]()

### Installation Flow

Title: Airgap Installation Execution Flow

```mermaid
sequenceDiagram
    participant User as "Administrator"
    participant Files as "Filesystem"
    participant K3s as "k3s Server/Agent"
    participant Containerd as "Containerd Runtime"
    
    User->>Files: "Place archive in /var/lib/rancher/k3s/agent/images/"
    User->>K3s: "Start k3s service"
    
    K3s->>Containerd: "Initialize containerd runtime"
    Containerd->>Files: "Scan /var/lib/rancher/k3s/agent/images/"
    Files-->>Containerd: "Found archive files"
    
    Containerd->>Containerd: "Extract and import images"
    Containerd-->>K3s: "Images available in content store"
    
    K3s->>K3s: "Deploy core manifests & components"
```

Sources: [scripts/package-airgap:26-28]()

## Image Preloading Mechanism

### Containerd Image Discovery

Containerd scans `/var/lib/rancher/k3s/agent/images/` during startup to detect and load airgap image bundles.

**Discovery Process**:
1. **Scan**: Monitors the images directory for supported extensions (`.tar`, `.tar.gz`, `.tar.zst`).
2. **Decompression & Import**: Automatically handles decompression and imports layers into containerd's content store.
3. **Idempotency**: Skips already-imported images on subsequent startups.

Sources: [scripts/package-airgap:26-28]()

### Dynamic Image List Generation

To generate an image list from a running cluster, use [scripts/airgap/generate-list.sh:1-8]():

```bash
k3s crictl images -o json \
    | jq -r '.images[].repoTags[0] | select(. != null)' \
    | tee image-list.txt
```

Sources: [scripts/airgap/generate-list.sh:1-8]()

## Build Artifacts Cleanup

The build system includes cleanup utilities to purge temporary build and distribution directories:

**Cleanup Script** [scripts/clean:1-5]():
```bash
rm -rf dist bin build k3s hyperkube kubectl
```

Sources: [scripts/clean:1-5]()

---

# Page: Release Channels

# Release Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [channel.yaml](channel.yaml)
- [docs/release/expanded/cut_release.md](docs/release/expanded/cut_release.md)
- [docs/release/expanded/release_images.md](docs/release/expanded/release_images.md)
- [docs/release/kubernetes-upgrade.md](docs/release/kubernetes-upgrade.md)
- [docs/release/release.md](docs/release/release.md)

</details>



## Purpose and Scope

This document covers the K3s release channel system, which manages version distribution and provides users with different update tracks for K3s installations. The release channel system determines which K3s version is served to users based on their chosen channel, enabling stable production deployments, testing pre-release versions, or staying on specific Kubernetes minor versions.

For information about the installation process that consumes these channels, see [Install Script Mechanics](#2.1). For details about the overall build and release pipeline, see [CI/CD Pipeline](#5.4).

Sources: [channel.yaml:1-83](), [docs/release/release.md:1-54]()

## Release Channel System Overview

The K3s release channel system is configured through a centralized YAML configuration file that defines multiple release tracks. Each channel specifies version selection criteria using regular expressions and exclusion rules to determine the latest appropriate version for that channel.

### Channel Configuration Structure

The release channel system is defined in `channel.yaml`, which contains the primary configuration for all available channels, parsing schemas, GitHub repository metadata, and redirect URLs for release artifacts.

```mermaid
graph TB
    subgraph "Configuration File Space"
        CONFIG["channel.yaml"]
    end

    subgraph "YAML Schema Entities"
        CHANNELS["channels[]"]
        GH["github"]
        RB["redirectBase"]
    end

    subgraph "Channel Definition Entities"
        STABLE["name: stable<br/>latest: v1.36.4+k3s1"]
        LATEST["name: latest<br/>latestRegexp: .*"]
        TESTING["name: testing<br/>latestRegexp: -(alpha|beta|rc)"]
        VERSION["name: vX.Y<br/>latestRegexp: vX\.Y\..*"]
    end

    CONFIG --> CHANNELS
    CONFIG --> GH
    CONFIG --> RB

    CHANNELS --> STABLE
    CHANNELS --> LATEST
    CHANNELS --> TESTING
    CHANNELS --> VERSION
```

Sources: [channel.yaml:1-83]()

## Channel Types and Configuration

### Stable Channel

The stable channel provides the most stable, production-ready version of K3s. Unlike other channels that use pattern matching, the stable channel explicitly pins to a specific version.

| Configuration Field | Value | Purpose |
|---------------------|-------|---------|
| `name` | `stable` | Channel identifier |
| `latest` | `v1.36.4+k3s1` | Pinned stable version |

Sources: [channel.yaml:3-4]()

### Latest Channel

The latest channel serves the newest K3s releases while excluding pre-release versions and specific problematic releases. It uses regular expressions to include all versions but excludes pre-release tags and known issues.

| Configuration Field | Value | Purpose |
|---------------------|-------|---------|
| `name` | `latest` | Channel identifier |
| `latestRegexp` | `.*` | Matches all versions |
| `excludeRegexp` | `(^[^+]+-\|v1\.25\.5\+k3s1\|v1\.26\.0\+k3s1)` | Excludes pre-releases and specific versions |

Sources: [channel.yaml:5-7]()

### Testing Channel

The testing channel provides access to pre-release versions including alpha, beta, and release candidate builds for early testing and validation.

| Configuration Field | Value | Purpose |
|---------------------|-------|---------|
| `name` | `testing` | Channel identifier |
| `latestRegexp` | `-(alpha\|beta\|rc)` | Matches pre-release versions |

Sources: [channel.yaml:8-9]()

### Version-Specific Channels

K3s provides channels for specific Kubernetes minor versions, allowing users to receive patch updates while staying on a particular Kubernetes version. Each version channel includes an exclusion pattern to filter out pre-release versions.

```mermaid
graph LR
    subgraph "Channel Entry [channel.yaml]"
        V124["name: v1.24<br/>latestRegexp: v1\.24\..*"]
        V125["name: v1.25<br/>latestRegexp: v1\.25\..*"]
        V136["name: v1.36<br/>latestRegexp: v1\.36\..*"]
    end

    subgraph "Exclusion Filter Rules"
        EX1["excludeRegexp: (^[^+]+-|v1\.24\.9+k3s1)"]
        EX2["excludeRegexp: (^[^+]+-|v1\.25\.5+k3s1)"]
        EX3["excludeRegexp: ^[^+]+-"]
    end

    V124 --> EX1
    V125 --> EX2
    V136 --> EX3
```

Sources: [channel.yaml:10-79]()

## Version Selection Logic

The release channel system uses a combination of regular expressions and exclusion patterns defined in `channel.yaml` to determine the latest version for each channel. 

```mermaid
flowchart TD
    START["Client Version Resolution Request"] --> PARSE_YAML["Parse channel.yaml"]
    PARSE_YAML --> MATCH_CHANNEL{"Match Channel Name<br/>name: stable / latest / vX.Y"}
    
    MATCH_CHANNEL -->|Stable Channel| CHECK_PINNED["Read pinned 'latest' field"]
    MATCH_CHANNEL -->|Pattern Channel| FETCH_GH["Query GitHub API<br/>github.owner / github.repo"]
    
    CHECK_PINNED --> RETURN_VER["Return Target Version String"]
    
    FETCH_GH --> APPLY_REGEX["Evaluate latestRegexp"]
    APPLY_REGEX --> APPLY_EXCLUDE["Evaluate excludeRegexp"]
    APPLY_EXCLUDE --> SORT_SEMVER["Sort by Semantic Version / Pre-release"]
    SORT_SEMVER --> RETURN_VER
    
    RETURN_VER --> BUILD_URL["Construct redirectBase URL<br/>redirectBase + Version"]
```

Sources: [channel.yaml:1-83]()

### Regular Expression Patterns

The channel configuration uses specific regex patterns to match and exclude versions:

| Pattern Type | Example | Purpose |
|--------------|---------|---------|
| Version matching | `v1\.36\..*` | Matches all v1.36.x versions |
| Pre-release exclusion | `^[^+]+-` | Excludes versions without '+k3s' suffix or arbitrary pre-releases |
| Pre-release inclusion | `-(alpha\|beta\|rc)` | Includes alpha, beta, RC versions |
| Specific exclusion | `v1\.25\.5\+k3s1` | Excludes known problematic versions |

Sources: [channel.yaml:6-7](), [channel.yaml:43](), [channel.yaml:46](), [channel.yaml:49]()

## GitHub Integration and Artifact Distribution

The release channel system integrates with GitHub to fetch release information and provide artifact download URLs.

### GitHub Configuration

The system is configured to fetch releases from the official K3s repository using metadata specified in `channel.yaml`:

| Setting | Value | Purpose |
|---------|-------|---------|
| `github.owner` | `k3s-io` | GitHub organization |
| `github.repo` | `k3s` | Repository name |
| `redirectBase` | `https://github.com/k3s-io/k3s/releases/tag/` | Base URL for release artifacts |

Sources: [channel.yaml:80-83]()

### Channel Evolution Policy

The channel configuration reflects the evolution of K3s release management. Starting with K3s v1.19, the project discontinued creating separate testing channels for each individual minor version, consolidating pre-release evaluation into the global `testing` channel while maintaining standard minor version channels for stable patch tracks.

Sources: [channel.yaml:25]()

## Integration with Installation System

The release channel system works in conjunction with the K3s installation script to provide seamless version management. Users can specify a channel during installation, and the system automatically resolves to the appropriate version based on the rules defined in `channel.yaml`.

The channel system enables:
- Automatic updates within a chosen stability level
- Version pinning for production environments  
- Access to pre-release versions for testing
- Controlled rollout of new releases
- Exclusion of known problematic versions

Sources: [channel.yaml:1-83](), [docs/release/release.md:1-54]()

---

# Page: Docker Image Packaging

# Docker Image Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BUILDING.md](BUILDING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [package/Dockerfile](package/Dockerfile)
- [scripts/git_version.sh](scripts/git_version.sh)
- [scripts/image_scan.sh](scripts/image_scan.sh)
- [scripts/package-image](scripts/package-image)

</details>



## Purpose and Scope

This document describes how K3s packages its runtime components into Docker container images. It covers the multi-stage Dockerfile architecture, the image build process, security scanning integration, and container registry distribution.

For details on how the K3s binary and embedded assets are created before packaging, see [Build Process & Binary Generation](#5.2).

## Multi-Stage Dockerfile Architecture

K3s uses a multi-stage `package/Dockerfile` to create minimal container images from pre-built artifacts. The Dockerfile defines three distinct stages that progressively refine the image contents.

### Stage 1: Base Image Preparation

The `base` stage extracts the embedded data tarball and sets up the filesystem structure using an Alpine base:

[package/Dockerfile:1-16]()

This stage:
- Uses `alpine:3.24` as a temporary build environment (`[package/Dockerfile:1]`)
- Installs `ca-certificates`, `zstd`, and `tzdata` (`[package/Dockerfile:2]`)
- Extracts the architecture-specific data tarball (`data-linux-${TARGETARCH}.tar.zst`) into `/image` (`[package/Dockerfile:4-12]`)
- Sets up CNI plugin symlinks in `/image/var/lib/rancher/k3s/data/cni` (`[package/Dockerfile:13]`)
- Configures minimal user and group database files (`[package/Dockerfile:14-15]`)
- Copies CA certificates for TLS verification (`[package/Dockerfile:16]`)

### Stage 2: Metadata and Configuration

The `collect` stage adds runtime metadata and system configuration on top of a scratch canvas:

[package/Dockerfile:18-25]()

This stage:
- Accepts the `TAG` build argument (`[package/Dockerfile:19]`)
- Copies filesystem contents and timezone data from the `base` stage (`[package/Dockerfile:20-21]`)
- Creates `/etc/nsswitch.conf` to configure name service resolution (`[package/Dockerfile:22-23]`)
- Generates `/etc/os-release` containing the K3s version string (`[package/Dockerfile:24]`)
- Sets permissions on `/tmp` (`[package/Dockerfile:25]`)

### Stage 3: Final Scratch Image

The final stage produces the production container image from scratch:

[package/Dockerfile:27-36]()

This stage:
- Declares persistent data volumes for kubelet, K3s data, CNI, and logs (`[package/Dockerfile:28-31]`)
- Copies the assembled root filesystem from the `collect` stage (`[package/Dockerfile:32]`)
- Configures `PATH` and `CRI_CONFIG_FILE` environment variables (`[package/Dockerfile:33-34]`)
- Sets `/bin/k3s` as the entrypoint with `agent` as the default command (`[package/Dockerfile:35-36]`)

```mermaid
graph TB
    subgraph "package/Dockerfile:base"
        Alpine["alpine:3.24"] --> Extract["zstdcat data-linux-ARCH.tar.zst"]
        Extract --> ImageDir["Populate /image filesystem"]
        ImageDir --> CniLinks["Create CNI Symlinks"]
    end

    subgraph "package/Dockerfile:collect"
        ImageDir --> CollectCopy["COPY --from=base /image /"]
        CollectCopy --> OsRelease["Write /etc/os-release"]
        OsRelease --> Nsswitch["Write /etc/nsswitch.conf"]
    end

    subgraph "package/Dockerfile:final"
        CollectCopy --> FinalCopy["COPY --from=collect / /"]
        FinalCopy --> Volumes["Define VOLUME mounts"]
        Volumes --> Entrypoint["ENTRYPOINT /bin/k3s CMD agent"]
    end
```

**Sources:** [package/Dockerfile:1-36]()

## Image Build Process

The `image` target in the Makefile triggers binary generation followed by image packaging via `scripts/package-image`:

[scripts/package-image:1-20]()
[Makefile:72-76]()

### Build Configuration

`scripts/package-image` sources version parameters and exposes configurable environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `TAG` | `${VERSION_TAG}${SUFFIX}` | Target image tag (`[scripts/package-image:12]()`) |
| `REPO` | `rancher` | Container registry repository (`[scripts/package-image:13]()`) |
| `IMAGE_NAME` | `k3s` | Name of the container image (`[scripts/package-image:14]`) |
| `PLATFORM` | `${OS}/${ARCH}` | Target platform specification (`[scripts/package-image:15]`) |

### Build Execution Workflow

```mermaid
graph LR
    Make["make image"] --> Script["scripts/package-image"]
    Script --> VersionCheck["Source scripts/version.sh"]
    VersionCheck --> OsCheck{"OS == linux?"}
    OsCheck -->|Yes| DockerBuild["docker build package/Dockerfile"]
    DockerBuild --> Scan["scripts/image_scan.sh"]
    OsCheck -->|No| Skip["Exit Early"]
```

**Sources:** [Makefile:72-76](), [scripts/package-image:1-20]()

## Security Scanning

K3s integrates Trivy vulnerability scanning into the build pipeline via `scripts/image_scan.sh`.

### Trivy Configuration and Execution

[scripts/image_scan.sh:1-41]()

The scan routine:
- Validates that an image name argument is supplied (`[scripts/image_scan.sh:5-8]`)
- Checks for the presence of the `trivy` binary in the path (`[scripts/image_scan.sh:11-14]`)
- Filters for `HIGH` and `CRITICAL` vulnerabilities (`[scripts/image_scan.sh:21]`)
- Downloads Rancher's OpenVEX report to suppress false positives (`[scripts/image_scan.sh:33-36]`)
- Executes `trivy` with a custom text reporting template (`[scripts/image_scan.sh:38]`)

```mermaid
graph TD
    Start["scripts/image_scan.sh IMAGE"] --> CheckTrivy{"trivy installed?"}
    CheckTrivy -->|No| Warn["Skip scan with warning"]
    CheckTrivy -->|Yes| FetchVex["Download rancher.openvex.json"]
    FetchVex --> RunTrivy["trivy image --severity HIGH,CRITICAL --vex VEX_REPORT"]
    RunTrivy --> Cleanup["Remove temporary VEX report"]
    Cleanup --> Exit["Exit 0"]
```

**Sources:** [scripts/image_scan.sh:1-41]()

## Image Distribution and Tagging

### Version Tagging Strategy

Images are tagged according to their git release version tags and suffix modifiers:
```bash
IMAGE=${REPO}/${IMAGE_NAME}:${TAG}
```
[scripts/package-image:12-17]()

### Latest Tag Aliasing

The `tag-image-latest` target allows tagging the current build as latest:

[Makefile:32-34]()

This invokes helper scripts to alias the newly built architecture-specific image as the `latest` reference on local Docker daemon stores before pushing to target registries.

**Sources:** [Makefile:32-34](), [scripts/package-image:12-17]()

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/daemons/executor/executor.go](pkg/daemons/executor/executor.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/executor/embed/embed.go](pkg/executor/embed/embed.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)
- [pkg/vpn/vpn.go](pkg/vpn/vpn.go)

</details>



## Purpose and Scope

This page provides a high-level overview of k3s's runtime architecture, describing how the core components (server, agent, etcd, and containerd) interact during normal cluster operation. It focuses on component structure, communication patterns, and lifecycle orchestration.

Since this is a parent page, it provides a summary of each subsystem and links to its respective child page for deep technical details:
- **Server Components & Lifecycle**: For server startup flow, control plane initialization, and component orchestration, see [Server Components & Lifecycle](#3.1).
- **Agent Components & Lifecycle**: For agent startup, configuration retrieval, and kubelet/kube-proxy initialization, see [Agent Components & Lifecycle](#3.2).
- **Remote Dialer Tunnel System**: For WebSocket tunnel architecture, CIDR authorization, and bi-directional communication, see [Remote Dialer Tunnel System](#3.3).
- **ETCD Cluster Management**: For embedded etcd, cluster formation, learner promotion, and member management, see [ETCD Cluster Management](#3.4).
- **Bootstrap & Certificate System**: For bootstrap data storage/encryption, certificate generation, and node authentication, see [Bootstrap & Certificate System](#3.5).
- **Container Runtime Integration**: For containerd lifecycle, configuration generation, image preloading, and CRI integration, see [Container Runtime Integration](#3.6).
- **Network Architecture**: For Flannel setup, network configuration flow, CNI integration, and dual-stack support, see [Network Architecture](#3.7).

For build-time architecture, including the multicall binary mechanism and dependency management, see [Build System & Infrastructure](#5).

Sources: [pkg/cli/server/server.go:46-48](), [pkg/cli/agent/agent.go:31-33]()

---

## Runtime Component Overview

k3s organizes its runtime components into two primary node types: **server nodes** (running control plane components) and **agent nodes** (running workload components). Both roles are executed from a single multicall binary entry point `k3s`.

### k3s Binary Execution Paths

```mermaid
graph TB
    K3S["k3s binary<br/>(multicall entry point)"]
    
    SERVER_CMD["k3s server<br/>pkg/cli/server/server.go:Run()"]
    AGENT_CMD["k3s agent<br/>pkg/cli/agent/agent.go:Run()"]
    
    SERVER_PREP["PrepareServer()<br/>pkg/server/server.go:51"]
    SERVER_START["StartServer()<br/>pkg/server/server.go:72"]
    
    AGENT_RUN["agent.run()<br/>pkg/agent/run.go:55"]
    
    CONTROL_PREP["control.Prepare()<br/>pkg/daemons/control/server.go:40"]
    CONTROL_SERVER["control.Server()<br/>pkg/daemons/control/server.go:69"]
    
    AGENT_DAEMON["agent.Agent()<br/>pkg/daemons/agent/agent.go:35"]
    
    K3S --> SERVER_CMD
    K3S --> AGENT_CMD
    
    SERVER_CMD --> SERVER_PREP
    SERVER_PREP --> SERVER_START
    
    SERVER_PREP --> CONTROL_PREP
    SERVER_START --> CONTROL_SERVER
    
    AGENT_CMD --> AGENT_RUN
    AGENT_RUN --> AGENT_DAEMON
```

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:51-78](), [pkg/daemons/control/server.go:40-106](), [pkg/agent/run.go:55-178](), [pkg/daemons/agent/agent.go:35-56]()

---

## 3.1. Server Components & Lifecycle

Server nodes initialize the Kubernetes control plane (`apiServer`, `scheduler`, `controllerManager`, and `cloudControllerManager`) and manage datastore connections (such as embedded etcd or external kine/SQL). The server bootstrap workflow orchestrates state loading, certificate validation, and request handlers.

For detailed documentation on startup flows, control plane initialization, and component orchestration, see [Server Components & Lifecycle](#3.1).

Sources: [pkg/daemons/control/server.go:40-106](), [pkg/server/server.go:51-98]()

---

## 3.2. Agent Components & Lifecycle

Agent nodes retrieve configuration and certificates from the server supervisor via `agent/config.Get()`, establish remote tunnel connections, and launch container runtimes alongside `kubelet` and `kube-proxy`.

For detailed documentation on agent startup, configuration retrieval, and component initialization, see [Agent Components & Lifecycle](#3.2).

Sources: [pkg/agent/config/config.go:56-75](), [pkg/agent/run.go:55-178](), [pkg/daemons/agent/agent.go:35-56]()

---

## 3.3. Remote Dialer Tunnel System

To allow the control plane to communicate with node-level services (like `kubelet` and container runtimes) behind NAT or firewalls, k3s implements a WebSocket-based tunneling mechanism using `remotedialer`. The server runs a tunnel handler (`setupTunnel`), while agent nodes establish an outbound tunnel connection.

For detailed documentation on tunnel architecture, CIDR authorization modes (`agent`, `cluster`, `pod`, `disabled`), and bi-directional communication, see [Remote Dialer Tunnel System](#3.3).

Sources: [pkg/daemons/control/server.go:46-50](), [pkg/agent/tunnel/tunnel.go]()

---

## 3.4. ETCD Cluster Management

When run in embedded HA mode (`--cluster-init` or joining an etcd cluster), k3s manages an embedded `etcd` instance via the `managed.Driver` interface (`pkg/etcd/etcd.go`). This includes membership handling, periodic snapshots, learner node promotions, and health testing.

For detailed documentation on embedded etcd cluster formation, learner promotion, and member management, see [ETCD Cluster Management](#3.4).

Sources: [pkg/etcd/etcd.go:106-119](), [pkg/etcd/etcd.go:162-215]()

---

## 3.5. Bootstrap & Certificate System

New servers and agents bootstrap by authenticating against existing control plane nodes using shared tokens or client certificates. The bootstrap process ensures secure certificate generation, node password validation (`ensureNodePassword`), and secrets encryption setup.

For detailed documentation on bootstrap data storage, encryption, certificate generation, and node authentication, see [Bootstrap & Certificate System](#3.5).

Sources: [pkg/cluster/bootstrap.go:37-84](), [pkg/agent/config/config.go:138-192]()

---

## 3.6. Container Runtime Integration

k3s natively integrates with `containerd`, managing its configuration generation (`config_linux.go`), socket endpoints, airgap image preloading, and runtime lifecycle. Alternatively, it supports `cri-dockerd` or external CRI endpoints.

For detailed documentation on containerd lifecycle, configuration templates, and CRI integration, see [Container Runtime Integration](#3.6).

Sources: [pkg/agent/containerd/containerd.go:58-90](), [pkg/agent/containerd/config_linux.go:8-30]()

---

## 3.7. Network Architecture

Networking in k3s is primarily driven by `Flannel` for pod networking, supporting multiple backends (such as vxhost, host-gw, wireguard, and tailscale). CNI configuration files are automatically generated during agent startup, and network policies are managed by the built-in controller.

For detailed documentation on Flannel setup, network configuration flow, CNI plugin integration, and dual-stack support, see [Network Architecture](#3.7).

Sources: [pkg/agent/flannel/setup.go:68-126]()

---

# Page: Server Components & Lifecycle

# Server Components & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/daemons/control/server_test.go](pkg/daemons/control/server_test.go)
- [pkg/daemons/executor/executor.go](pkg/daemons/executor/executor.go)
- [pkg/executor/embed/embed.go](pkg/executor/embed/embed.go)
- [pkg/nodepassword/validate.go](pkg/nodepassword/validate.go)
- [pkg/server/handlers/handlers.go](pkg/server/handlers/handlers.go)
- [pkg/server/handlers/handlers_test.go](pkg/server/handlers/handlers_test.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/vpn/vpn.go](pkg/vpn/vpn.go)
- [tests/mock/core.go](tests/mock/core.go)

</details>



## Purpose and Scope

This document covers the K3s server components architecture, including the core Kubernetes control plane components, K3s-specific services, and their initialization and lifecycle orchestration process. The server components form the control plane of a K3s cluster, combining standard Kubernetes components (API server, scheduler, controller manager) with K3s-specific modules (supervisor, tunnel server, embedded etcd, and custom controllers).

For information about agent (worker node) components, see [Agent Components & Lifecycle](#3.2). For details on agent-server communication mechanisms, see [Remote Dialer Tunnel System](#3.3). For ETCD cluster management, see [ETCD Cluster Management](#3.4).

Sources: [pkg/cli/server/server.go:51-173](), [pkg/server/server.go:46-98]()

---

## Server Initialization Flow & Architecture

The K3s server command entrypoint initializes process titles, cgroup evacuation (for cgroup v2 environments), logging, signal contexts, and configures the control runtime structures before delegating to server preparation and control plane startup routines.

```mermaid
graph TD
    CLI["cli.Run()"] --> PROCTITLE["proctitle.SetProcTitle() pkg/cli/server/server.go"]
    PROCTITLE --> CGROUP["cmds.EvacuateCgroup2() pkg/cli/server/server.go"]
    CGROUP --> LOGGING["cmds.InitLogging() pkg/cli/server/server.go"]
    LOGGING --> CFGSETUP["cmds.Server ServerConfig setup pkg/cli/cmds/server.go"]
    CFGSETUP --> PREP["server.PrepareServer() pkg/server/server.go"]
    PREP --> C_PREP["control.Prepare() pkg/daemons/control/server.go"]
    C_PREP --> START["server.StartServer() pkg/server/server.go"]
    START --> C_SERVER["control.Server() pkg/daemons/control/server.go"]
```

Sources: [pkg/cli/server/server.go:51-122](), [pkg/server/server.go:51-70](), [pkg/daemons/control/server.go:40-65]()

The initialization flow progresses through distinct architectural phases:
1. **Environment Setup**: Setting process titles and evacuating cgroups when the agent is enabled `[pkg/cli/server/server.go:64-73]()`.
2. **Configuration Mapping**: Translating CLI flags `cmds.Server` into `server.Config` and `config.Control` structures `[pkg/cli/server/server.go:124-173]()`.
3. **Server Preparation**: Calling `server.PrepareServer()` which invokes `control.Prepare()` to load bootstrap data, setup tunnel endpoints, and construct HTTP request handlers `[pkg/server/server.go:51-70]()`.
4. **Control Plane Startup**: Launching the core Kubernetes control plane services via `control.Server()` `[pkg/server/server.go:75-78]()`.

Sources: [pkg/cli/server/server.go:51-173](), [pkg/server/server.go:51-78]()

---

## Core Kubernetes Components & Initialization

K3s orchestrates standard Kubernetes control plane components using dedicated initialization functions in `pkg/daemons/control/server.go`.

```mermaid
graph TB
    subgraph "Control Plane Orchestration"
        CS["control.Server() pkg/daemons/control/server.go"]
        AS["apiServer() pkg/daemons/control/server.go"]
        SCH["scheduler() pkg/daemons/control/server.go"]
        CM["controllerManager() pkg/daemons/control/server.go"]
        CCM["cloudControllerManager() pkg/daemons/control/server.go"]
    end
    subgraph "Executor Abstraction Layer"
        EX_API["executor.APIServer() pkg/daemons/executor/executor.go"]
        EX_SCH["executor.Scheduler() pkg/daemons/executor/executor.go"]
        EX_CM["executor.ControllerManager() pkg/daemons/executor/executor.go"]
        EX_CCM["executor.CloudControllerManager() pkg/daemons/executor/executor.go"]
    end

    CS --> AS
    CS --> SCH
    CS --> CM
    CS --> CCM
    AS --> EX_API
    SCH --> EX_SCH
    CM --> EX_CM
    CCM --> EX_CCM
```

Sources: [pkg/daemons/control/server.go:69-106](), [pkg/daemons/executor/executor.go:32-51]()

### API Server, Scheduler, and Controller Manager Configuration

| Component | Initializing Function | Key Parameters & Responsibilities | Sources |
| :--- | :--- | :--- | :--- |
| **API Server** | `apiServer()` | Configures OIDC, authentication handlers, storage backends (etcd/kine), admission plugins, and service account keys. | [pkg/daemons/control/server.go:69-86]() |
| **Scheduler** | `scheduler()` | Configures secure ports (`10259`), leader election, and waits for node readiness / untainted nodes before initializing scheduling loops. | [pkg/daemons/control/server.go:88-92]() |
| **Controller Manager** | `controllerManager()` | Configures root CA, service account signing keys, node CIDR allocation, and `tokencleaner` controllers on port `10257`. | [pkg/daemons/control/server.go:93-97]() |
| **Cloud Controller Manager** | `cloudControllerManager()` | Integrates embedded cloud provider logic and manages service load balancing (`DisableServiceLB`). | [pkg/daemons/control/server.go:99-103]() |

Sources: [pkg/daemons/control/server.go:69-153]()

---

## K3s-Specific Components & Runtime Orchestration

Beyond upstream control plane binaries, K3s spawns auxiliary controllers and management loops once the Kubernetes API server becomes ready (`executor.APIServerReadyChan()`).

```mermaid
graph LR
    subgraph "Post API-Ready Runtime"
        READY["executor.APIServerReadyChan()"] --> RUNCTRL["runControllers() pkg/server/server.go"]
        RUNCTRL --> NEWCTX["NewContext() pkg/server/server.go"]
        NEWCTX --> WRANGLER["Wrangler Controllers"]
        NEWCTX --> NODEPASS["nodepassword.Register()"]
        NEWCTX --> STAGE["stageFiles()"]
    end
    subgraph "Leader Election & Custom Hooks"
        RUNCTRL --> LEADER["leader.RunOrDie()"]
        LEADER --> API_CTRL["apiserverControllers()"]
        API_CTRL --> CORE_CTRL["coreControllers()"]
    end
```

Sources: [pkg/server/server.go:100-195]()

### Key Runtime Controllers
- **Node Password Controller (`nodepassword.Register`)**: Manages node authentication secrets in the cluster `[pkg/server/server.go:124-127]()`.
- **Staging Manifests (`stageFiles`)**: Deploys embedded manifests and Helm charts from `/var/lib/rancher/k3s/server/manifests` `[pkg/server/server.go:120-122]()`.
- **Leader Elected Controllers (`apiserverControllers`)**: Runs core singleton controllers requiring active leader locks via `leader.RunOrDie()` `[pkg/server/server.go:170-173](), [pkg/server/server.go:180-195]()`.

Sources: [pkg/server/server.go:100-195]()

---

## Component Configuration Structure

Server options are structured hierarchically, ensuring backward compatibility and strict high-availability validation across nodes.

```mermaid
graph TD
    CLI["cmds.Server CLI Flags pkg/cli/cmds/server.go"] --> CONTROL["config.Control Server Config pkg/daemons/config/types.go"]
    CONTROL --> CRITICAL["CriticalControlArgs HA Validation pkg/daemons/config/types.go"]
    CONTROL --> RUNTIME["ControlRuntime State pkg/daemons/config/types.go"]
    CRITICAL --> CIDR["ClusterIPRanges & ServiceIPRanges"]
    CRITICAL --> FLAGS["DisableCCM, DisableNPC, EncryptSecrets"]
```

Sources: [pkg/cli/cmds/server.go:26-119](), [pkg/daemons/config/types.go:171-200]()

### Critical Control Arguments
The `CriticalControlArgs` struct holds parameters that must match across all control-plane nodes in an HA topology to prevent split-brain states or configuration drift:
- `ClusterIPRanges` and `ServiceIPRanges` `[pkg/daemons/config/types.go:173-189]()`
- Feature flags such as `DisableCCM`, `DisableNPC`, `DisableServiceLB`, and `EncryptSecrets` `[pkg/daemons/config/types.go:177-183]()`
- `FlannelBackend` and `EgressSelectorMode` `[pkg/daemons/config/types.go:184-187]()`

Sources: [pkg/daemons/config/types.go:171-193]()

---

## Server Startup, Readiness and Lifecycle Sequence

The startup sequence coordinates asynchronous component initialization, blocking dependent controllers until the API server is fully responsive.

```mermaid
sequenceDiagram
    participant CLI as "server.Run()"
    participant Prep as "PrepareServer()"
    participant Ctrl as "control.Server()"
    participant Waiter as "startOnAPIServerReady()"
    participant Wrangler as "runControllers()"

    CLI->>Prep: Initialize paths, certificates, & tunnel
    Prep->>Ctrl: Start API server, scheduler, & CM
    Ctrl->>Waiter: Signal APIServerReadyChan()
    Waiter->>Wrangler: Initialize Wrangler context & start controllers
    Wrangler->>Wrangler: Acquire leader lease & start leader-elected loops
```

Sources: [pkg/cli/server/server.go:51-57](), [pkg/server/server.go:51-98](), [pkg/server/server.go:100-176]()

### Lifecycle Signals and Shutdown
- **Signal Handling**: Context is derived from `signals.SetupSignalContext()` and wrapped with `util.DelayCancel()` to permit graceful teardown of etcd and background controllers `[pkg/cli/server/server.go:82](), [pkg/daemons/control/server.go:78]()`.
- **Startup Hooks**: Custom startup hooks defined in `cmds.StartupHook` execute concurrently with readiness checks `[pkg/server/server.go:80-90]()`.

Sources: [pkg/cli/server/server.go:82](), [pkg/server/server.go:75-98](), [pkg/daemons/control/server.go:78]()

---

# Page: Agent Components & Lifecycle

# Agent Components & Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/config/config_linux.go](pkg/agent/config/config_linux.go)
- [pkg/agent/config/config_linux_test.go](pkg/agent/config/config_linux_test.go)
- [pkg/agent/config/config_windows.go](pkg/agent/config/config_windows.go)
- [pkg/agent/loadbalancer/config.go](pkg/agent/loadbalancer/config.go)
- [pkg/agent/loadbalancer/httpproxy.go](pkg/agent/loadbalancer/httpproxy.go)
- [pkg/agent/loadbalancer/httpproxy_test.go](pkg/agent/loadbalancer/httpproxy_test.go)
- [pkg/agent/loadbalancer/loadbalancer.go](pkg/agent/loadbalancer/loadbalancer.go)
- [pkg/agent/loadbalancer/loadbalancer_test.go](pkg/agent/loadbalancer/loadbalancer_test.go)
- [pkg/agent/loadbalancer/servers.go](pkg/agent/loadbalancer/servers.go)
- [pkg/agent/loadbalancer/utility_windows.go](pkg/agent/loadbalancer/utility_windows.go)
- [pkg/agent/proxy/apiproxy.go](pkg/agent/proxy/apiproxy.go)
- [pkg/agent/run_linux.go](pkg/agent/run_linux.go)
- [pkg/agent/run_windows.go](pkg/agent/run_windows.go)
- [pkg/cgroups/cgroups_linux.go](pkg/cgroups/cgroups_linux.go)
- [pkg/cgroups/cgroups_windows.go](pkg/cgroups/cgroups_windows.go)
- [pkg/daemons/agent/agent_linux.go](pkg/daemons/agent/agent_linux.go)
- [pkg/daemons/agent/agent_windows.go](pkg/daemons/agent/agent_windows.go)
- [pkg/etcd/etcdproxy.go](pkg/etcd/etcdproxy.go)

</details>



This document provides a deep technical dive into the K3s agent architecture, detailing its startup lifecycle, configuration retrieval, proxy/load-balancer mechanics, and initialization of core node runtimes like the kubelet, kube-proxy, containerd, and Flannel.

Sources: [pkg/daemons/agent/agent_linux.go:68-169](), [pkg/agent/proxy/apiproxy.go:27-67]()

---

## 1. Overview & Architecture

The K3s agent runs on worker and control-plane nodes, setting up the runtime environment and registering with the central K3s server. The agent coordinates multiple child processes and services, including `kubelet`, `kube-proxy`, `containerd`, and `flannel`, while maintaining resilient connectivity via local TCP load balancers and supervisor tunnels.

```mermaid
flowchart TB
    subgraph "Code Entity Space: pkg/agent/proxy"
        Proxy["Proxy (interface)\nproxy struct\npkg/agent/proxy/apiproxy.go:15"]
        NewSupervisorProxy["NewSupervisorProxy()\npkg/agent/proxy/apiproxy.go:34"]
    end

    subgraph "Code Entity Space: pkg/agent/loadbalancer"
        LB["LoadBalancer struct\npkg/agent/loadbalancer/loadbalancer.go:24"]
        SL["serverList struct\npkg/agent/loadbalancer/servers.go:32"]
        NewLB["loadbalancer.New()\npkg/agent/loadbalancer/loadbalancer.go:43"]
    end

    subgraph "Code Entity Space: pkg/etcd"
        ETCDProxy["etcdproxy struct\npkg/etcd/etcdproxy.go:44"]
        NewETCDProxy["NewETCDProxy()\npkg/etcd/etcdproxy.go:31"]
    end

    NewSupervisorProxy --> LB
    LB --> SL
    NewETCDProxy --> LB
    Proxy --> NewSupervisorProxy
```

Sources: [pkg/agent/proxy/apiproxy.go:15-67](), [pkg/agent/loadbalancer/loadbalancer.go:24-43](), [pkg/etcd/etcdproxy.go:31-48]()

---

## 2. Supervisor Proxy & Load Balancing

To handle server high availability and failover, the K3s agent implements a local load-balancer and supervisor proxy layer. Instead of dialing the upstream Kubernetes API server or supervisor endpoint directly, agent components route connections through a local loopback listener managed by `LoadBalancer`.

### Load Balancer Implementation

The `LoadBalancer` struct (`[pkg/agent/loadbalancer/loadbalancer.go:24-31]()`) wraps a `tcpproxy.Proxy` (`[github.com/inetaf/tcpproxy]`) listening on local loopback (`127.0.0.1` or `::1`). It tracks backend servers via `serverList` (`[pkg/agent/loadbalancer/servers.go:32-36]`). When a connection attempt fails or health checks timeout, the load balancer fails over to alternate healthy nodes without dropping active non-failing connections prematurely.

```mermaid
sequenceDiagram
    participant Component as "Agent Component (Kubelet/Client)"
    participant LB as "LoadBalancer (127.0.0.1:port)"
    participant SL as "serverList"
    participant Srv1 as "Primary Server"
    participant Srv2 as "Backup Server"

    Component->>LB: Dial local loopback address
    LB->>SL: dialContext() / select server
    SL->>Srv1: Forward connection
    Note over Srv1,SL: Srv1 fails health check or dial fails
    Srv1--xLB: Connection error / timeout
    SL->>SL: recordSuccess() / failover state transition
    LB->>Srv2: Fallback / redirect dial to Srv2
    Srv2-->>LB: Connection established
    LB-->>Component: Forward data stream
```

Sources: [pkg/agent/loadbalancer/loadbalancer.go:24-118](), [pkg/agent/loadbalancer/servers.go:32-100]()

### Supervisor Proxy Setup

The `NewSupervisorProxy` function (`[pkg/agent/proxy/apiproxy.go:34-67]`) initializes the proxy configuration, determining whether local load balancing is enabled for the supervisor (`loadbalancer.SupervisorServiceName`) and API server (`loadbalancer.APIServerServiceName`).

```mermaid
flowchart TD
    subgraph "Proxy Initialization Flow"
        Start["NewSupervisorProxy()"]
        CheckLB{{"lbEnabled?"}}
        InitHTTPProxy["loadbalancer.SetHTTPProxy()"]
        InitLBLB["loadbalancer.New() [SupervisorServiceName]"]
        ParseURL["url.Parse(initialSupervisorURL)"]
        ReturnProxy["Return &proxy struct"]
    end

    Start --> CheckLB
    CheckLB -- Yes --> InitHTTPProxy
    InitHTTPProxy --> InitLBLB
    InitLBLB --> ParseURL
    CheckLB -- No --> ParseURL
    ParseURL --> ReturnProxy
```

Sources: [pkg/agent/proxy/apiproxy.go:34-67](), [pkg/agent/loadbalancer/httpproxy.go:27-57]()

---

## 3. Kubelet & Kube-Proxy Configuration Generation

Before launching the core Kubernetes daemons, the agent constructs OS-specific arguments and structured configurations. 

### Kubelet Arguments & Structured Configuration

The function `kubeletArgsAndConfig` (`[pkg/daemons/agent/agent_linux.go:68-169]`, `[pkg/daemons/agent/agent_windows.go:44-104]()`) generates default `kubeletconfig.KubeletConfiguration` objects and CLI arguments (`argsMap`). It performs cgroup validation (`cgroups.CheckCgroups`), sets runtime endpoints (`ContainerRuntimeEndpoint`), configures node IPs, and manages user namespace settings for rootless execution.

```mermaid
flowchart TD
    subgraph "Kubelet Configuration Pipeline"
        Input["config.Agent"]
        DefaultConfig["defaultKubeletConfig()"]
        CheckCgroups["cgroups.CheckCgroups()"]
        OSSpecific{"OS Target"}
        LinuxConfig["kubeletArgsAndConfig (Linux)\npkg/daemons/agent/agent_linux.go:68"]
        WinConfig["kubeletArgsAndConfig (Windows)\npkg/daemons/agent/agent_windows.go:44"]
        Output["Returns: argsMap, KubeletConfiguration, error"]
    end

    Input --> DefaultConfig
    DefaultConfig --> CheckCgroups
    CheckCgroups --> OSSpecific
    OSSpecific -- Linux --> LinuxConfig
    OSSpecific -- Windows --> WinConfig
    LinuxConfig --> Output
    WinConfig --> Output
```

Sources: [pkg/daemons/agent/agent_linux.go:68-169](), [pkg/daemons/agent/agent_windows.go:44-104](), [pkg/cgroups/cgroups_linux.go:76-177]()

### Kube-Proxy Arguments

The function `kubeProxyArgs` (`[pkg/daemons/agent/agent_linux.go:36-66]`, `[pkg/daemons/agent/agent_windows.go:22-38]`) configures kube-proxy parameters such as proxy mode (`iptables` on Linux, `kernelspace` on Windows), cluster CIDRs, healthz bind addresses, and conntrack configurations.

Sources: [pkg/daemons/agent/agent_linux.go:36-66](), [pkg/daemons/agent/agent_windows.go:22-38]()

---

## 4. ETCD Proxy Architecture

When operating in embedded etcd multi-node configurations, agents utilize `NewETCDProxy` (`[pkg/etcd/etcdproxy.go:31-42]`) to spin up a local load balancer on port `2379` (`loadbalancer.ETCDServerServiceName`). This proxy establishes periodic health-checks against cluster members by issuing HTTP requests to the node supervisor ping endpoints (`[pkg/etcd/etcdproxy.go:77-107]()`).

```mermaid
flowchart LR
    subgraph "ETCD Proxy System"
        ETCDProxy["etcdproxy\npkg/etcd/etcdproxy.go:44"]
        LB["LoadBalancer\n(Port 2379)"]
        HealthCheck["createHealthCheck()\nGET https://node:supervisor/ping"]
        EtcdMembers["ETCD Cluster Members"]
    end

    ETCDProxy --> LB
    LB --> HealthCheck
    HealthCheck --> EtcdMembers
```

Sources: [pkg/etcd/etcdproxy.go:17-107]()

---

## 5. Agent Lifecycle & Component State

The agent bootstrap sequence transitions through configuration validation, runtime socket detection, load balancer activation, and component supervision.

```mermaid
stateDiagram-v2
    [*] --> StartAgent
    StartAgent --> LoadConfig: Parse CLI & Env
    LoadConfig --> InitProxy: NewSupervisorProxy()
    InitProxy --> SetupRuntime: Verify Containerd / CRI Sockets
    SetupRuntime --> VerifyCgroups: cgroups.Validate() / CheckCgroups()
    VerifyCgroups --> StartDaemons: Launch Kubelet & Kube-Proxy
    StartDaemons --> Running: Node Registered to API Server
    Running --> [*]: Shutdown Signal Received
```

Sources: [pkg/daemons/agent/agent_linux.go:68-169](), [pkg/agent/proxy/apiproxy.go:34-67](), [pkg/cgroups/cgroups_linux.go:20-74]()

---

# Page: Remote Dialer Tunnel System

# Remote Dialer Tunnel System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)

</details>



## Purpose and Scope

The Remote Dialer Tunnel System provides secure, bidirectional WebSocket connections between K3s agents and control-plane nodes, enabling agents to communicate with the API server and other cluster services even when behind NAT or firewalls. This system handles tunnel establishment, request routing, authorization, and endpoint synchronization.

For information about the agent proxy/load-balancer that sits in front of the tunnel, see the Agent Proxy System. For information about network configuration and CNI, see [Network Architecture](#3.7).

Sources: [pkg/daemons/control/tunnel.go:34-43](), [pkg/agent/tunnel/tunnel.go:52-107]()

## Architecture Overview

The tunnel system consists of server-side and agent-side components that work together to establish and maintain WebSocket connections. The server runs a `remotedialer.Server` that accepts connections from agents, while agents maintain persistent tunnel connections and route traffic through them.

```mermaid
graph TB
    subgraph "Control Plane Node"
        TunnelServer["TunnelServer<br/>(pkg/daemons/control/tunnel.go)"]
        RemoteDialer["remotedialer.Server<br/>(github.com/rancher/remotedialer)"]
        APIServer["API Server"]
        TunnelProxy["TunnelProxy<br/>(pkg/daemons/control/proxy)"]
        EgressConfig["EgressSelectorConfig<br/>(runtime.EgressSelectorConfig)"]
        
        TunnelServer --> RemoteDialer
        TunnelServer --> TunnelProxy
        APIServer --> EgressConfig
        EgressConfig --> TunnelProxy
    end
    
    subgraph "Agent Node"
        AgentTunnel["agentTunnel<br/>(pkg/agent/tunnel/tunnel.go)"]
        WSClient["WebSocket Client<br/>(remotedialer)"]
        Kubelet["Kubelet"]
        KubeProxy["Kube-proxy"]
        SupervisorProxy["SupervisorProxy<br/>(pkg/agent/proxy)"]
        
        AgentTunnel --> WSClient
        Kubelet --> SupervisorProxy
        KubeProxy --> SupervisorProxy
        SupervisorProxy --> WSClient
    end
    
    WSClient -->|"WebSocket<br/>wss://server:port/v1-k3s/connect"| RemoteDialer
    TunnelProxy -->|"Dial through tunnel"| WSClient
    
    subgraph "Authorization"
        Authorizer["authorizer()<br/>Validates system:node:*"]
        CIDRRanger["cidranger.Ranger<br/>CIDR-based filtering"]
        
        RemoteDialer --> Authorizer
        TunnelServer --> CIDRRanger
    end
```

**Diagram: Tunnel System Components and Connections**

Sources: [pkg/daemons/control/tunnel.go:34-43](), [pkg/agent/tunnel/tunnel.go:52-107]()

## Tunnel Server Initialization

The tunnel server is initialized during control-plane startup. The server sets up a `remotedialer.Server` instance with a custom authorizer and error writer via `setupTunnel`.

```mermaid
sequenceDiagram
    participant Prepare as control.Prepare()
    participant Setup as setupTunnel()
    participant TunnelServer as TunnelServer
    participant RemoteDialer as remotedialer.New()
    participant Runtime as cfg.Runtime
    
    Prepare->>Setup: Create tunnel
    Setup->>RemoteDialer: New(authorizer, loggingErrorWriter)
    RemoteDialer-->>Setup: server instance
    Setup->>TunnelServer: Create TunnelServer
    Setup->>TunnelServer: Initialize cidrs (cidranger)
    Setup->>Runtime: Set Runtime.Tunnel = tunnel
    Setup->>Runtime: Add tunnel.watch to ClusterControllerStarts
    Setup-->>Prepare: http.Handler
```

**Diagram: Tunnel Server Initialization Flow**

| Component | Type | Purpose |
|-----------|------|---------|
| `TunnelServer` | `struct` | Main server-side handler for tunnel connections [pkg/daemons/control/tunnel.go:62-69]() |
| `remotedialer.Server` | External library | Manages WebSocket connections and dialing [pkg/daemons/control/tunnel.go:67]() |
| `cidranger.Ranger` | CIDR tree | Fast CIDR-based authorization lookups [pkg/daemons/control/tunnel.go:64]() |
| `authorizer` | Function | Validates that clients are authenticated as `system:node:*` [pkg/daemons/control/tunnel.go:46-57]() |

Sources: [pkg/daemons/control/tunnel.go:35-44](), [pkg/daemons/control/tunnel.go:46-57](), [pkg/daemons/control/tunnel.go:62-69]()

## Agent Tunnel Setup

Agents establish tunnel connections during the agent startup process via `Setup`. The tunnel client connects to the supervisor endpoint and maintains a persistent WebSocket connection.

```mermaid
sequenceDiagram
    participant Agent as agent.Run()
    participant Setup as tunnel.Setup()
    participant AgentTunnel as agentTunnel
    participant Client as kubernetes.Interface
    participant Watches as startWatches()
    participant WS as WebSocket Connection
    
    Agent->>Setup: Setup(ctx, config, proxy)
    Setup->>Client: util.GetClientSet(KubeConfigK3sController)
    Setup->>AgentTunnel: Create agentTunnel instance
    Setup->>AgentTunnel: Initialize cidrs, ports, mode
    Setup->>Watches: go startWatches(ctx, config, proxy)
    
    Note over Watches: Wait for RBAC ready
    Watches->>Watches: watchPods() or clusterAuth()
    Watches->>Watches: watchEndpointSlices()
    Watches->>WS: Connect tunnels to supervisors
```

**Diagram: Agent Tunnel Setup Sequence**

The `agentTunnel` struct maintains state for tunnel authorization:

| Field | Type | Purpose |
|-------|------|---------|
| `client` | `kubernetes.Interface` | K8s client for watching resources [pkg/agent/tunnel/tunnel.go:52]() |
| `tlsConfig` | `*tls.Config` | TLS configuration from kubeconfig [pkg/agent/tunnel/tunnel.go:53]() |
| `cidrs` | `cidranger.Ranger` | Allowed CIDRs for tunnel authorization [pkg/agent/tunnel/tunnel.go:54]() |
| `ports` | `map[string]bool` | Allowed ports (for host-network pods) [pkg/agent/tunnel/tunnel.go:55]() |
| `mode` | `string` | EgressSelectorMode (agent/cluster/pod/disabled) [pkg/agent/tunnel/tunnel.go:56]() |
| `kubeletAddr` | `string` | Kubelet listen address [pkg/agent/tunnel/tunnel.go:57]() |
| `kubeletPort` | `string` | Kubelet port [pkg/agent/tunnel/tunnel.go:58]() |

Sources: [pkg/agent/tunnel/tunnel.go:51-60](), [pkg/agent/tunnel/tunnel.go:76-106]()

## Egress Selector Modes

The tunnel system supports four different modes that control when and how traffic is routed through the tunnel. This is configured via the `--egress-selector-mode` flag.

```mermaid
graph TB
    subgraph "agent mode"
        AgentMode["EgressSelectorModeAgent<br/>'agent'"]
        AgentDesc["All API server egress<br/>goes through tunnel"]
        AgentMode --> AgentDesc
    end
    
    subgraph "cluster mode"
        ClusterMode["EgressSelectorModeCluster<br/>'cluster'"]
        ClusterDesc["Allow cluster CIDRs<br/>+ Node IPs"]
        ClusterMode --> ClusterDesc
    end
    
    subgraph "pod mode"
        PodMode["EgressSelectorModePod<br/>'pod'"]
        PodDesc["Watch pods on node<br/>Allow pod IPs + host ports"]
        PodMode --> PodDesc
    end
    
    subgraph "disabled mode"
        DisabledMode["EgressSelectorModeDisabled<br/>'disabled'"]
        DisabledDesc["No tunnel routing<br/>Direct connections only"]
        DisabledMode --> DisabledDesc
    end
```

**Diagram: Egress Selector Modes**

Sources: [pkg/agent/tunnel/tunnel.go:134-141](), [pkg/daemons/control/tunnel.go:106-115]()

## Authorization Flow

Authorization happens at two levels: connection establishment (server-side) and request routing (both sides).

```mermaid
sequenceDiagram
    participant Agent
    participant Authorizer as authorizer()
    participant RemoteDialer as remotedialer.Server
    participant TunnelServer
    participant CIDR as cidranger.Ranger
    
    Agent->>RemoteDialer: WebSocket CONNECT
    RemoteDialer->>Authorizer: Validate request
    Authorizer->>Authorizer: Check user is system:node:*
    alt Authorized
        Authorizer-->>RemoteDialer: clientKey=nodeName, authed=true
        RemoteDialer-->>Agent: Connection established
    else Unauthorized
        Authorizer-->>RemoteDialer: authed=false
        RemoteDialer-->>Agent: 401 Unauthorized
    end
    
    Note over TunnelServer: Later, when routing requests
    
    RemoteDialer->>TunnelServer: serveConnect(req)
    TunnelServer->>TunnelServer: Parse target host:port
    TunnelServer->>CIDR: Check if target is allowed
    alt Allowed
        TunnelServer->>RemoteDialer: Dial(clientKey, network, address)
        RemoteDialer-->>Agent: Proxy connection
    else Not allowed
        TunnelServer-->>RemoteDialer: 503 Service Unavailable
    end
```

**Diagram: Tunnel Authorization Flow**

The `authorizer` function validates that tunnel clients are authenticated as Kubernetes nodes [pkg/daemons/control/tunnel.go:46-57]().

Sources: [pkg/daemons/control/tunnel.go:46-57](), [pkg/daemons/control/tunnel.go:92-99](), [pkg/daemons/control/tunnel.go:178-199]()

## Server-Side Request Routing

The `TunnelServer` implements `http.Handler` and handles both WebSocket upgrade requests and HTTP CONNECT requests [pkg/daemons/control/tunnel.go:92-99](). CONNECT requests are proxied through established tunnels [pkg/daemons/control/tunnel.go:178-199]().

```mermaid
graph TB
    Request["HTTP Request"]
    ServeHTTP["TunnelServer.ServeHTTP()"]
    
    Request --> ServeHTTP
    
    ServeHTTP --> CheckMethod{Method?}
    
    CheckMethod -->|CONNECT| ServeConnect["serveConnect()"]
    CheckMethod -->|GET/Upgrade| RemoteDialer["server.ServeHTTP()"]
    
    ServeConnect --> ParseAddr["Parse target address"]
    ParseAddr --> CheckAuth{Authorized?}
    
    CheckAuth -->|Yes| Dial["Dial through tunnel"]
    CheckAuth -->|No| Error503["503 Service Unavailable"]
    
    Dial --> Proxy["Proxy bidirectional"]
    
    RemoteDialer --> WSUpgrade["WebSocket upgrade"]
    WSUpgrade --> SessionEstablished["Tunnel session established"]
    
    subgraph "Authorization Checks"
        CheckAuth --> CheckReserved["IsReservedPort()?"]
        CheckAuth --> CheckCIDR["CIDR range check"]
        CheckAuth --> CheckEgress["Check egress map"]
    end
```

**Diagram: Server-Side Request Routing**

Key routing functions:

| Function | Location | Purpose |
|----------|----------|---------|
| `ServeHTTP` | [pkg/daemons/control/tunnel.go:92-99]() | Main handler, dispatches to `serveConnect` or remotedialer |
| `serveConnect` | [pkg/daemons/control/tunnel.go:178-199]() | Handles HTTP CONNECT proxy requests |
| `authorizer` | [pkg/daemons/control/tunnel.go:46-57]() | WebSocket connection authorizer |

Sources: [pkg/daemons/control/tunnel.go:46-57](), [pkg/daemons/control/tunnel.go:92-99](), [pkg/daemons/control/tunnel.go:178-199]()

## Agent-Side CIDR Management

Depending on the egress selector mode, the agent maintains a CIDR tree for authorization.

### Cluster Mode

In cluster mode, static CIDRs are inserted once during initialization. Node IPs and cluster CIDRs are managed via `agentTunnel` [pkg/agent/tunnel/tunnel.go:134-137]().

Sources: [pkg/agent/tunnel/tunnel.go:134-137]()

### Pod Mode

In pod mode, the agent watches pods and dynamically maintains the CIDR tree via `watchPods` [pkg/agent/tunnel/tunnel.go:139]().

The `podEntry` type implements `cidranger.RangerEntry` [pkg/agent/tunnel/tunnel.go:63-72]().

Sources: [pkg/agent/tunnel/tunnel.go:63-72](), [pkg/agent/tunnel/tunnel.go:139]()

## Endpoint Synchronization

The agent watches EndpointSlices for the `kubernetes` service to discover and maintain connections to all available API servers [pkg/agent/tunnel/tunnel.go:168-182]().

```mermaid
graph TB
    StartWatches["agentTunnel.startWatches()"]
    RBACReady["Wait for RBAC"]
    
    StartWatches --> RBACReady
    RBACReady --> SetKubeletPort["setKubeletPort()"]
    RBACReady --> WatchMode{Egress Mode?}
    
    WatchMode -->|cluster| ClusterAuth["clusterAuth()"]
    WatchMode -->|pod| WatchPods["watchPods()"]
    
    RBACReady --> WatchEndpoints["watchEndpointSlices()"]
    
    WatchEndpoints --> GetAPIServers["Get initial apiserver list"]
    WatchEndpoints --> StartInformer["Start EndpointSlice informer"]
    
    StartInformer --> EventLoop["Event loop"]
    EventLoop --> Debounce["Debounce updates<br/>(3 seconds)"]
    Debounce --> SyncProxy["syncProxyAddresses()"]
    SyncProxy --> UpdateProxy["proxy.Update(addresses)"]
```

**Diagram: Endpoint Synchronization Flow**

Sources: [pkg/agent/tunnel/tunnel.go:110-182](), [pkg/util/api.go:55-74]()

## Key Data Structures

### TunnelServer (Server-Side)

```go
type TunnelServer struct {
    sync.RWMutex
    cidrs  cidranger.Ranger
    client kubernetes.Interface
    config *config.Control
    server *remotedialer.Server
    egress map[string]bool
}
```
Location: [pkg/daemons/control/tunnel.go:62-69]()

### agentTunnel (Agent-Side)

```go
type agentTunnel struct {
    client      kubernetes.Interface
    tlsConfig   *tls.Config
    cidrs       cidranger.Ranger
    ports       map[string]bool
    mode        string
    kubeletAddr string
    kubeletPort string
    startTime   time.Time
}
```
Location: [pkg/agent/tunnel/tunnel.go:51-60]()

Sources: [pkg/daemons/control/tunnel.go:62-69](), [pkg/agent/tunnel/tunnel.go:51-60]()

## Configuration and Integration

The server configures the egress selector mode via `--egress-selector-mode` [pkg/cli/cmds/server.go](), which populates `ControlConfig.EgressSelectorMode` [pkg/daemons/control/tunnel.go:104](). The API server uses the generated configuration file to route traffic through `TunnelProxy` [pkg/daemons/control/deps/deps.go:155]().

Sources: [pkg/daemons/control/tunnel.go:104](), [pkg/daemons/control/deps/deps.go:155]()

## Error Handling

Errors encountered in the tunnel server are handled using `loggingErrorWriter` and `util.SendError` [pkg/daemons/control/tunnel.go:30-33](), which format errors as status responses.

Sources: [pkg/daemons/control/tunnel.go:30-33](), [pkg/util/apierrors.go:32-66]()

---

# Page: ETCD Cluster Management

# ETCD Cluster Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/etcd/apiaddresses_controller.go](pkg/etcd/apiaddresses_controller.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/etcd/etcd_linux_test.go](pkg/etcd/etcd_linux_test.go)
- [pkg/etcd/member_controller.go](pkg/etcd/member_controller.go)
- [pkg/etcd/metadata_controller.go](pkg/etcd/metadata_controller.go)
- [pkg/etcd/store/store.go](pkg/etcd/store/store.go)
- [pkg/server/handlers/cert.go](pkg/server/handlers/cert.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)
- [tests/mock/executor.go](tests/mock/executor.go)
- [tests/mock/executor_helpers.go](tests/mock/executor_helpers.go)
- [tests/unit.go](tests/unit.go)

</details>



## Purpose and Scope

This document covers the management of embedded etcd clusters in K3s, including initialization, member lifecycle, bootstrap data handling, and cluster reset/restore operations. For information about etcd snapshot creation and management, see [ETCD Snapshots & Backup](#8.1). For details on server startup and control plane initialization, see [Server Components & Lifecycle](#3.1). For bootstrap data encryption and certificate management, see [Bootstrap & Certificate System](#3.5).

Sources: `pkg/etcd/etcd.go:1-215`(), `pkg/cluster/bootstrap.go:1-84`()

## ETCD Driver Architecture

K3s uses a managed database driver pattern where etcd is one implementation of the `Driver` interface (`managed.Driver`). This abstraction allows K3s to support multiple datastore backends while providing consistent lifecycle management.

```mermaid
graph TB
    subgraph "Managed Driver Interface"
        Driver["managed.Driver<br/>pkg/cluster/managed/drivers.go:16-31"]
    end
    
    subgraph "ETCD Implementation"
        ETCD["ETCD struct<br/>pkg/etcd/etcd.go:110-118"]
        ETCDClient["clientv3.Client<br/>etcd client connection"]
        Config["config.Control<br/>cluster configuration"]
        S3Controller["s3.Controller<br/>S3 snapshot integration"]
        Cron["cron.Cron<br/>scheduled snapshots"]
    end
    
    subgraph "Executor Layer"
        ExecutorETCD["executor.ETCD()<br/>pkg/daemons/executor"]
        Embedded["Embedded.ETCD()<br/>pkg/daemons/executor"]
        EmbedStartEtcd["embed.StartEtcd()<br/>etcd v3 embedded server"]
    end
    
    Driver --> ETCD
    ETCD --> ETCDClient
    ETCD --> Config
    ETCD --> S3Controller
    ETCD --> Cron
    
    ETCD --> ExecutorETCD
    ExecutorETCD --> Embedded
    Embedded --> EmbedStartEtcd
```

Sources: `pkg/cluster/managed/drivers.go:16-31]`, `pkg/etcd/etcd.go:110-118`()

### Key Data Structures

The `ETCD` struct maintains the state and configuration for embedded etcd:

| Field | Type | Purpose |
|-------|------|---------|
| `client` | `*clientv3.Client` | Active etcd client connection |
| `config` | `*config.Control` | K3s control plane configuration |
| `name` | `string` | Unique member name (node-UUID) |
| `address` | `string` | Advertise address for member |
| `cron` | `*cron.Cron` | Snapshot scheduler |
| `s3` | `*s3.Controller` | S3 snapshot backend |
| `snapshotMu` | `*sync.Mutex` | Snapshot operation lock |

Sources: `pkg/etcd/etcd.go:110-118`()

## Cluster Initialization

ETCD initialization follows one of three paths: creating a new cluster, joining an existing cluster, or starting as an existing member.

```mermaid
stateDiagram-v2
    [*] --> CheckInitialized: "Start()"
    
    CheckInitialized --> NewCluster: "!isInitialized && !hasJoinURL"
    CheckInitialized --> JoinCluster: "!isInitialized && hasJoinURL"
    CheckInitialized --> ExistingMember: "isInitialized"
    
    NewCluster --> SetName: "cluster-init"
    JoinCluster --> PollJoin: "join via clientAccessInfo"
    ExistingMember --> SetName: "resume operation"
    
    SetName --> StartClient: "name from disk or generated"
    PollJoin --> MemberAddAsLearner: "add to cluster"
    
    StartClient --> StartETCD: "client connected"
    MemberAddAsLearner --> StartETCD: "member added"
    
    StartETCD --> ManageLearners: "etcd running"
    ManageLearners --> [*]: "operational"
```

Sources: `pkg/etcd/etcd.go:1-215]`, `pkg/cluster/bootstrap.go:34-84`()

### Member Name Assignment

Each etcd member requires a unique name that persists across restarts. The name format is `{ServerNodeName}-{8-char-UUID}`, stored at `{DataDir}/db/etcd/name`. This prevents collisions when nodes have the same hostname.

Sources: `pkg/etcd/etcd.go:110-191`()

### New Cluster Creation

When starting a new cluster (`--cluster-init`), K3s creates a single-member etcd cluster via `managed.Driver` methods.

**Process Flow:**
1. `newCluster()` called from `Start()`
2. Generates `InitialOptions` with state=`new`
3. Calls `cluster()` to start etcd via executor
4. Migrates data from SQLite if present

**Configuration URLs:**
- **Client URLs:** Listen on loopback and advertise address port `2379`
- **Peer URLs:** Listen on loopback and advertise address port `2380`
- **Metrics URLs:** Listen on loopback (and advertise if enabled) port `2381`

Sources: `pkg/cluster/managed.go:29-66]`, `pkg/cluster/storage.go:65-125`()

### Joining Existing Cluster

Joining an existing cluster involves coordination with current members through `clientAccessInfo` and endpoint querying (`pkg/etcd` and `pkg/cluster`).

**Key Functions:**
- `pollJoin()` - Retries join with backoff
- `join()` - Performs the join operation
- `ClientURLs()` - Retrieves member info from server

Sources: `pkg/cluster/bootstrap.go:91-144]`, `pkg/cluster/cluster.go:123-167`()

## Member Status and Lifecycle

ETCD members transition through several states during their lifecycle: `StatusUnjoined`, `StatusLearner`, `StatusVoter`, and `StatusUnhealthy`.

```mermaid
stateDiagram-v2
    [*] --> Unjoined: "MemberAdd called"
    Unjoined --> Learner: "etcd starts"
    Learner --> Voter: "promoteLearner()"
    Voter --> Unhealthy: "connection lost"
    Unhealthy --> Voter: "connection restored"
    Voter --> [*]: "MemberRemove()"
    
    note right of Learner
        "Non-voting member"
        "Syncing data"
        "Max 5 minute stall time"
    end note
    
    note right of Voter
        "Voting member"
        "Participates in consensus"
        "Updates node condition"
    end note
```

Sources: `pkg/etcd/etcd.go:62-101`()

### Learner Management

The `manageLearners()` goroutine continuously monitors learner status and promotes them when ready based on applied raft indices and stall timeouts (`learnerMaxStallTime = 5 * time.Minute`).

Sources: `pkg/etcd/etcd.go:62-101`()

### Member Removal

Members can be removed through automated node controllers (`metadataHandler` in `pkg/etcd/metadata_controller.go`) when nodes are deleted or via self-removal (`RemoveSelf()`) when disabling etcd on a control-plane-only node.

Sources: `pkg/etcd/metadata_controller.go:20-136]`, `pkg/cluster/cluster.go:123-167`()

## Bootstrap Data Management

Bootstrap data contains cluster certificates, keys, and configuration needed to initialize a K3s server. With embedded etcd, this data is stored in the etcd datastore itself, encrypted with the join token.

```mermaid
graph TB
    subgraph "Bootstrap Data Flow"
        DiskCerts["Certificate files<br/>DataDir/tls/*<br/>DataDir/cred/*"]
        Bootstrap["ControlRuntimeBootstrap<br/>struct"]
        JSON["JSON serialization"]
        Encrypt["encrypt(token, data)<br/>pkg/cluster/storage.go:84"]
        Storage["etcd key:<br/>/bootstrap/{hash}"]
    end
    
    subgraph "Reconciliation"
        Compare["Compare disk vs etcd"]
        TimestampCheck{"Which is newer?"}
        UpdateDisk["Write to disk"]
        Error["Error: disk newer"]
    end
    
    DiskCerts --> Bootstrap
    Bootstrap --> JSON
    JSON --> Encrypt
    Encrypt --> Storage
    
    Storage --> Compare
    DiskCerts --> Compare
    Compare --> TimestampCheck
    TimestampCheck -->|etcd newer| UpdateDisk
    TimestampCheck -->|disk newer| Error
```

Sources: `pkg/cluster/storage.go:65-125]`, `pkg/bootstrap/bootstrap.go:15-46`()

### Storage Key Format

Bootstrap data is stored at a key derived from the join token:
- **Key:** `/bootstrap/{sha256(token)}`
- **Encryption:** AES-GCM with PBKDF2-derived key from token
- **Migration:** Handles empty-string keys and old token formats

Sources: `pkg/cluster/storage.go:23-59]`, `pkg/cluster/storage.go:65-125`()

### Bootstrap Save Process

When saving bootstrap data to etcd via `Save()` (`pkg/cluster/storage.go`), the empty bootstrap key serves as a lock to coordinate concurrent initialization attempts across servers.

Sources: `pkg/cluster/storage.go:65-125`()

### Bootstrap Reconciliation

The `ReconcileBootstrapData()` function ensures consistency between disk and datastore, comparing modification timestamps and writing or halting as appropriate.

Sources: `pkg/cluster/bootstrap.go:37-84]`, `pkg/bootstrap/bootstrap.go:59-85`()

## Cluster Reset and Restore

Cluster reset allows rebuilding etcd from a snapshot, useful for disaster recovery or moving to a new cluster via `ClusterReset` configuration flags.

```mermaid
stateDiagram-v2
    [*] --> CheckReset: "Server starts"
    
    CheckReset --> NormalStart: "!ClusterReset"
    CheckReset --> CheckResetFlag: "ClusterReset=true"
    
    CheckResetFlag --> DoReset: "reset-flag absent"
    CheckResetFlag --> Error: "reset-flag present"
    
    DoReset --> DownloadSnapshot: "RestorePath from S3"
    DoReset --> RestoreSnapshot: "RestorePath local"
    DoReset --> ResetOnly: "No RestorePath"
    
    DownloadSnapshot --> RestoreSnapshot
    RestoreSnapshot --> SetName
    ResetOnly --> SetName
    
    SetName --> CreateResetFlag: "force=true (new UUID)"
    CreateResetFlag --> StartSingleNode: "state=new, ForceNewCluster=true"
    
    StartSingleNode --> WaitReady: "Poll Test()"
    WaitReady --> ClearAddresses: "Put AddressKey=''"
    ClearAddresses --> Rebootstrap: "call rebootstrap()"
    Rebootstrap --> GenServerDeps
    GenServerDeps --> CheckSingleMember
    
    CheckSingleMember --> Shutdown: "Single member"
    Shutdown --> [*]: "Remove --cluster-reset"
    
    NormalStart --> ClearResetFlag: "reset-flag exists"
    ClearResetFlag --> [*]: "Normal operation"
```

Sources: `pkg/cluster/managed.go:29-66]`, `pkg/etcd/etcd.go:1-215`()

### Reset Process Details

The reset process restores snapshots using `snapshotv3.Restore()`, forces a new member name/UUID, creates a reset flag at `{DataDir}/db/reset-flag`, starts a single-node cluster, and validates cluster health.

Sources: `pkg/etcd/etcd.go:1-215]`, `pkg/cluster/managed.go:29-66`()

## Client Connection Management

ETCD clients are created via `clientv3.New` with short dial timeouts (`defaultDialTimeout = 2 * time.Second`), keepalive parameters (`defaultKeepAliveTime = 30 * time.Second`), and custom resolvers for high availability.

Sources: `pkg/etcd/etcd.go:62-118]`, `pkg/etcd/store/store.go:47-83`()

## HTTP Endpoints

K3s exposes HTTP endpoints under `/db/` (such as `/db/info`) guarded by local authentication or the `k3s:server` role to return cluster member topology in JSON format.

Sources: `pkg/cluster/managed.go:145-158]`, `pkg/etcd/etcd.go:1-215`()

## Temporary ETCD for Reconciliation

When an existing etcd cluster member starts up without local initialization, K3s can instantiate a `TemporaryStore` (`pkg/etcd/store/store.go`) by copying the bbolt database files to a temp directory and opening a standalone store wrapper to read bootstrap data.

```mermaid
sequenceDiagram
    participant Startup as "Server Startup"
    participant Temp as "TemporaryStore<br/>pkg/etcd/store/store.go:162"
    participant Storage as "etcd datastore"
    participant Disk as "Filesystem"
    
    Startup->>Startup: Check isInitialized
    Note over Startup: Already have etcd data
    
    Startup->>Temp: NewTemporaryStore()<br/>(copy bbolt db to db-tmp)
    Startup->>Temp: Open Store wrapper
    
    Temp->>Storage: Read bootstrap key
    Storage->>Disk: Compare timestamps
    
    alt Datastore newer
        Storage->>Disk: Update files
    else Disk newer
        Note over Startup: Error and halt
    end
    
    Startup->>Temp: Close() & RemoveAll(tempDir)
    Startup->>Startup: Start normal etcd
```

Sources: `pkg/etcd/store/store.go:162-212]`, `pkg/cluster/storage.go:149-204`()

## Node Condition Updates

ETCD member status is reflected in Kubernetes `v1.Node` objects via the metadata controller (`registerMetadataHandlers` in `pkg/etcd/metadata_controller.go`), updating the `EtcdIsVoter` node condition and node-name/node-address annotations.

Sources: `pkg/etcd/metadata_controller.go:20-136]`, `pkg/etcd/etcd.go:81-96`()

## Test and Validation

The `Test()` method on `ETCD` validates local node membership as a voting member, checks leader presence, executes optional startup defragmentation (`defragment()`), and clears alarms (`clearAlarms()`).

Sources: `pkg/etcd/etcd.go:199-278]`

---

# Page: Bootstrap & Certificate System

# Bootstrap & Certificate System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adrs/etcd-snapshot-cr.md](docs/adrs/etcd-snapshot-cr.md)
- [pkg/authenticator/authenticator.go](pkg/authenticator/authenticator.go)
- [pkg/authenticator/basicauth/basicauth.go](pkg/authenticator/basicauth/basicauth.go)
- [pkg/authenticator/basicauth/basicauth_test.go](pkg/authenticator/basicauth/basicauth_test.go)
- [pkg/authenticator/basicauth/interfaces.go](pkg/authenticator/basicauth/interfaces.go)
- [pkg/authenticator/passwordfile/passwordfile.go](pkg/authenticator/passwordfile/passwordfile.go)
- [pkg/authenticator/passwordfile/passwordfile_test.go](pkg/authenticator/passwordfile/passwordfile_test.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/clientaccess/token.go](pkg/clientaccess/token.go)
- [pkg/clientaccess/token_linux_test.go](pkg/clientaccess/token_linux_test.go)
- [pkg/clientaccess/token_test.go](pkg/clientaccess/token_test.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/encrypt.go](pkg/cluster/encrypt.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/nodepassword/controller.go](pkg/nodepassword/controller.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)
- [pkg/util/token.go](pkg/util/token.go)
- [tests/mock/shared_index_informer.go](tests/mock/shared_index_informer.go)

</details>



## Purpose and Scope

The Bootstrap & Certificate System is responsible for initializing cluster security infrastructure and managing the lifecycle of certificates and authentication credentials. This system handles:

- **Bootstrap data**: Encrypted storage and distribution of cluster-wide CA certificates, private keys, service account keys, and encryption passphrases (`pkg/cluster/storage.go:65-125()`, `pkg/cluster/encrypt.go:25-50()`)
- **Certificate generation**: Creating and managing the PKI hierarchy for all cluster components (`pkg/cluster/https.go:31-81()`)
- **Node authentication**: Establishing node identity using passwords and client certificates (`pkg/clientaccess/token.go:127-142()`)
- **Secure cluster initialization**: Bootstrapping new clusters or joining nodes to existing clusters (`pkg/cluster/bootstrap.go:37-84()`)

For information about etcd cluster management and member operations, see [ETCD Cluster Management](#3.4). For information about the tunnel system that uses these certificates, see [Remote Dialer Tunnel System](#3.3).

Sources: [pkg/cluster/bootstrap.go:37-84](), [pkg/cluster/storage.go:65-125](), [pkg/cluster/encrypt.go:25-50](), [pkg/clientaccess/token.go:127-142]()

---

## Bootstrap Data Structure

Bootstrap data contains the complete security foundation of a K3s cluster, stored in the `ControlRuntimeBootstrap` structure. This data is encrypted using the cluster join token and stored in the datastore (`pkg/cluster/storage.go:65-87()`).

### Core Components

| Component | Purpose | File Location |
|-----------|---------|---------------|
| `ServerCA` / `ServerCAKey` | Signs serving certificates for the apiserver and other components | `tls/server-ca.{crt,key}` |
| `ClientCA` / `ClientCAKey` | Signs client certificates for cluster authentication | `tls/client-ca.{crt,key}` |
| `RequestHeaderCA` / `RequestHeaderCAKey` | Signs certificates for aggregation layer request authentication | `tls/request-header-ca.{crt,key}` |
| `ETCDServerCA` / `ETCDServerCAKey` | Signs etcd server certificates | `tls/etcd/server-ca.{crt,key}` |
| `ETCDPeerCA` / `ETCDPeerCAKey` | Signs etcd peer certificates for member communication | `tls/etcd/peer-ca.{crt,key}` |
| `ServiceKey` | Service account token signing key | `tls/service.key` |
| `PasswdFile` | Node password database for node authentication | `cred/node-passwd` |
| `EncryptionConfig` | Secrets encryption configuration | `cred/encryption-config.json` |

**Bootstrap Data Encryption Flow**

```mermaid
graph TB
    Token[""Cluster Token""]
    Normalize[""util.NormalizeToken() & storageKey()""]
    EncKey[""32-byte encryption key (pbkdf2)""]
    Bootstrap[""ControlRuntimeBootstrap & bootstrap.ReadFromDisk()""]
    Marshal[""JSON Marshal""]
    Encrypt[""encrypt() (AES-GCM)""]
    Store[""Encrypted Bootstrap Data in Datastore""]
    
    Token --> Normalize
    Normalize --> EncKey
    Bootstrap --> Marshal
    Marshal --> Encrypt
    EncKey --> Encrypt
    Encrypt --> Store
    
    Store -.->|"decrypt()"| Bootstrap
```

Sources: [pkg/cluster/storage.go:65-87](), [pkg/cluster/encrypt.go:19-50](), [pkg/bootstrap/bootstrap.go:15-46]()

---

## Certificate Architecture

K3s implements a multi-CA architecture where different certificate authorities are used for different trust domains within the cluster (`pkg/cluster/https.go:48-51()`).

### Certificate Authority Hierarchy

```mermaid
graph TB
    subgraph "Server CA Domain"
        ServerCA[""ServerCA server-ca.crt""]
        ServingKubeAPI[""ServingKubeAPICert""]
        ServingKubeController[""ServingKubeControllerCert""]
        ServingKubeScheduler[""ServingKubeSchedulerCert""]
        ServingKubelet[""ServingKubeletCert per node""]
        
        ServerCA -->|signs| ServingKubeAPI
        ServerCA -->|signs| ServingKubeController
        ServerCA -->|signs| ServingKubeScheduler
        ServerCA -->|signs| ServingKubelet
    end
    
    subgraph "Client CA Domain"
        ClientCA[""ClientCA client-ca.crt""]
        ClientAdmin[""ClientAdminCert client-admin.crt""]
        ClientKubeAPI[""ClientKubeAPICert""]
        ClientKubelet[""ClientKubeletCert per node""]
        ClientController[""ClientControllerCert""]
        ClientScheduler[""ClientSchedulerCert""]
        ClientKubeProxy[""ClientKubeProxyCert""]
        
        ClientCA -->|signs| ClientAdmin
        ClientCA -->|signs| ClientKubeAPI
        ClientCA -->|signs| ClientKubelet
        ClientCA -->|signs| ClientController
        ClientCA -->|signs| ClientScheduler
        ClientCA -->|signs| ClientKubeProxy
    end
```

Sources: [pkg/cluster/https.go:48-51](), [pkg/clientaccess/token.go:70-88]()

### Certificate Trust Relationships

The apiserver validates incoming requests using different CA certificates depending on the request type (`pkg/clientaccess/token.go:127-142()`):

| Request Type | Validated Against | Used By |
|--------------|-------------------|---------|
| Client authentication | `ClientCA` | kubectl, kubelet, controllers |
| Aggregated API extension | `RequestHeaderCA` | API aggregation layer |
| Kubelet serving cert | `ServerCA` | Apiserver connecting to kubelet |
| ETCD client | `ETCDServerCA` | Apiserver, etcd clients |
| ETCD peer | `ETCDPeerCA` | Etcd member-to-member |

Sources: [pkg/clientaccess/token.go:127-142](), [pkg/cluster/https.go:48-51]()

---

## Server Bootstrap Process

The server bootstrap process varies depending on whether the node is initializing a new cluster, joining an existing cluster, or restarting with existing data (`pkg/cluster/bootstrap.go:37-84()`).

### Bootstrap Decision Flow

```mermaid
graph TB
    Start[""Cluster.Bootstrap()""]
    AssignDriver[""assignManagedDriver()""]
    ShouldLoad{"c.shouldBootstrapLoad()"}
    HasManaged{"c.managedDB != nil?"}
    IsInitialized[""managedDB.IsInitialized()""]
    HasJoinURL{"config.JoinURL set?"}
    
    Start --> AssignDriver
    AssignDriver --> ShouldLoad
    ShouldLoad -->|Yes| DoBootstrap[""c.bootstrap()""]
    ShouldLoad -->|No| HasManaged
    
    HasManaged -->|Yes| IsInitialized
    HasManaged -->|No| Done[""Complete""]
    
    IsInitialized -->|Yes| HasJoinURL
    IsInitialized -->|No| InitCluster[""Initializing new cluster""]
    
    HasJoinURL -->|Yes| TryHTTP[""c.httpBootstrap()""]
    HasJoinURL -->|No| Done
    
    TryHTTP -->|Success| Done
    TryHTTP -->|Fail| Reconcile[""ReconcileBootstrapData()""]
    
    InitCluster --> Done
    Reconcile --> Done
    
    DoBootstrap --> LoadType{"Load source"}
    LoadType -->|"JoinURL"| HTTPLoad[""c.httpBootstrap()""]
    LoadType -->|"Local DB"| StorageLoad[""c.storageBootstrap()""]
    
    HTTPLoad --> Extract["Extract bootstrap data"]
    StorageLoad --> Extract
    Extract --> WriteCerts["Write certs/keys to disk"]
    WriteCerts --> Done
```

Sources: [pkg/cluster/bootstrap.go:37-84](), [pkg/cluster/bootstrap.go:91-144]()

### HTTP Bootstrap (Joining)

When a node joins an existing cluster using `--server` and `--token`, it retrieves bootstrap data via HTTP from the existing cluster (`pkg/cluster/bootstrap.go:37-84()`):

```mermaid
sequenceDiagram
    participant NewNode as "New Server Node"
    participant JoinServer as "Existing Server /v1-k3s/server-bootstrap"
    participant Datastore as "Datastore (etcd/kine)"
    
    NewNode->>JoinServer: GET /v1-k3s/server-bootstrap (Bearer token)
    JoinServer->>JoinServer: Validate token using clientaccess.ParseAndValidateToken()
    JoinServer->>Datastore: Read encrypted bootstrap data (/bootstrap/<token-hash>)
    Datastore-->>JoinServer: Encrypted bootstrap blob
    JoinServer-->>NewNode: Encrypted bootstrap data
    NewNode->>NewNode: decrypt() with token passphrase
    NewNode->>NewNode: Unmarshal ControlRuntimeBootstrap
    NewNode->>NewNode: Write CA certs/keys to disk via bootstrap.WriteToDiskFromStorage()
```

Sources: [pkg/cluster/bootstrap.go:37-84](), [pkg/clientaccess/token.go:127-142](), [pkg/bootstrap/bootstrap.go:59-85]()

### Storage Bootstrap (First Node)

The first server in a cluster generates all bootstrap data locally and saves it to the datastore (`pkg/cluster/storage.go:65-125()`):

```mermaid
graph LR
    Generate["Generate Bootstrap Data"]
    GenCAs["Generate CAs (ServerCA, ClientCA, etc.)"]
    Marshal["bootstrap.ReadFromDisk()"]
    Encrypt["encrypt() with token"]
    Store["Save to datastore (/bootstrap/<token-hash>)"]
    
    Generate --> GenCAs
    GenCAs --> Marshal
    Marshal --> Encrypt
    Encrypt --> Store
```

Sources: [pkg/cluster/storage.go:65-125](), [pkg/bootstrap/bootstrap.go:15-46](), [pkg/cluster/encrypt.go:25-50]()

---

## Implementation Details

### Key Data Structures

**ControlRuntimeBootstrap** - Contains all bootstrap data (`pkg/daemons/config/types.go` conceptual reference via `bootstrap.ReadFromDisk`):
- `ServerCA` / `ServerCAKey`
- `ClientCA` / `ClientCAKey`
- `ETCDServerCA` / `ETCDServerCAKey`
- `ETCDPeerCA` / `ETCDPeerCAKey`
- `RequestHeaderCA` / `RequestHeaderCAKey`
- `ServiceKey`
- `PasswdFile`

### Bootstrap Storage Keys

Bootstrap data is stored in the datastore using token-derived keys (`pkg/cluster/encrypt.go:19-21()`):
- `/bootstrap/<token-hash>`: Encrypted `ControlRuntimeBootstrap` payload (`pkg/cluster/storage.go:40-41()`, `pkg/cluster/encrypt.go:19-21()`)

### Critical Functions

- `Cluster.Bootstrap(ctx, clusterReset)`: Main cluster bootstrap dispatcher (`pkg/cluster/bootstrap.go:37-84()`)
- `Cluster.shouldBootstrapLoad(ctx)`: Evaluates bootstrap requirements (`pkg/cluster/bootstrap.go:91-144()`)
- `Save(ctx, config, override)`: Writes bootstrap data to datastore (`pkg/cluster/storage.go:65-125()`)
- `encrypt(passphrase, plaintext)`: AES-GCM encryption with PBKDF2 key derivation (`pkg/cluster/encrypt.go:25-50()`)
- `decrypt(passphrase, ciphertext)`: AES-GCM decryption (`pkg/cluster/encrypt.go:54-77()`)
- `ParseAndValidateToken(server, token, options...)`: Validates client access tokens and CA digests (`pkg/clientaccess/token.go:127-142()`)

Sources: [pkg/cluster/bootstrap.go:37-144](), [pkg/cluster/storage.go:65-125](), [pkg/cluster/encrypt.go:19-77](), [pkg/clientaccess/token.go:127-142]()

---

# Page: Container Runtime Integration

# Container Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/containerd/main.go](cmd/containerd/main.go)
- [manifests/runtimes.yaml](manifests/runtimes.yaml)
- [pkg/agent/containerd/config.go](pkg/agent/containerd/config.go)
- [pkg/agent/containerd/config_linux.go](pkg/agent/containerd/config_linux.go)
- [pkg/agent/containerd/config_test.go](pkg/agent/containerd/config_test.go)
- [pkg/agent/containerd/config_windows.go](pkg/agent/containerd/config_windows.go)
- [pkg/agent/containerd/containerd.go](pkg/agent/containerd/containerd.go)
- [pkg/agent/containerd/containerd_test.go](pkg/agent/containerd/containerd_test.go)
- [pkg/agent/containerd/runtimes.go](pkg/agent/containerd/runtimes.go)
- [pkg/agent/containerd/runtimes_test.go](pkg/agent/containerd/runtimes_test.go)
- [pkg/agent/containerd/watcher.go](pkg/agent/containerd/watcher.go)
- [pkg/agent/cri/cri.go](pkg/agent/cri/cri.go)
- [pkg/agent/cri/cri_linux.go](pkg/agent/cri/cri_linux.go)
- [pkg/agent/cri/cri_windows.go](pkg/agent/cri/cri_windows.go)
- [pkg/agent/cridockerd/config_linux.go](pkg/agent/cridockerd/config_linux.go)
- [pkg/agent/cridockerd/config_windows.go](pkg/agent/cridockerd/config_windows.go)
- [pkg/agent/cridockerd/cridockerd.go](pkg/agent/cridockerd/cridockerd.go)
- [pkg/agent/cridockerd/nocridockerd.go](pkg/agent/cridockerd/nocridockerd.go)
- [pkg/agent/templates/templates.go](pkg/agent/templates/templates.go)
- [pkg/agent/templates/templates_linux.go](pkg/agent/templates/templates_linux.go)
- [pkg/agent/templates/templates_windows.go](pkg/agent/templates/templates_windows.go)
- [pkg/containerd/builtins.go](pkg/containerd/builtins.go)
- [pkg/containerd/builtins_linux.go](pkg/containerd/builtins_linux.go)
- [pkg/containerd/main.go](pkg/containerd/main.go)
- [pkg/containerd/utility_linux.go](pkg/containerd/utility_linux.go)
- [pkg/containerd/utility_windows.go](pkg/containerd/utility_windows.go)
- [pkg/spegel/registry.go](pkg/spegel/registry.go)

</details>



## Purpose and Scope

This document describes how K3s integrates with containerd and `cri-dockerd` as its container runtimes. It covers the configuration generation process, containerd startup lifecycle, registry mirror management, image preloading mechanisms, and runtime selection. For information about how the kubelet and kube-proxy are configured to use the container runtime, see [Agent Components & Lifecycle](#3.2). For details on network integration, see [Network Architecture](#3.7).

## Overview

K3s uses containerd as its primary embedded container runtime, configured and managed by K3s itself. The integration involves:

- Generating containerd configuration files from templates based on user settings and platform requirements via `SetupContainerdConfig` [pkg/agent/containerd/config_linux.go:59]()
- Starting containerd as a subprocess with appropriate arguments inside `Run` [pkg/agent/containerd/containerd.go:56]()
- Configuring registry mirrors, authentication, and TLS for image pulls via `writeContainerdHosts` [pkg/agent/containerd/config.go:74]()
- Preloading images from tarballs or pulling from registries at startup via `PreloadImages` [pkg/agent/containerd/containerd.go:129]()
- Supporting multiple container runtimes (`runc`, `runhcs`, wasm runtimes, etc.) discovered via `findContainerRuntimes` [pkg/agent/containerd/config_linux.go:78]()

```mermaid
graph TB
    Start["K3s Agent/Server Start"]
    SetupConfig["pkg/agent/containerd.SetupContainerdConfig()"]
    GenConfig["pkg/agent/containerd.writeContainerdConfig()"]
    GenHosts["pkg/agent/containerd.writeContainerdHosts()"]
    RunContainerd["pkg/agent/containerd.Run()"]
    WaitCRI["pkg/agent/cri.WaitForService()"]
    PreloadImages["pkg/agent/containerd.PreloadImages()"]
    ClearLeases["clearLeases()"]
    ClearLabels["clearLabels()"]
    ImportFiles["pkg/agent/containerd.preloadFile()"]
    Done["Containerd Ready"]
    
    Start --> SetupConfig
    SetupConfig --> GenConfig
    SetupConfig --> GenHosts
    GenConfig --> RunContainerd
    GenHosts --> RunContainerd
    RunContainerd --> WaitCRI
    WaitCRI --> PreloadImages
    PreloadImages --> ClearLeases
    ClearLeases --> ClearLabels
    ClearLabels --> ImportFiles
    ImportFiles --> Done
```
Sources: [pkg/agent/containerd/containerd.go:56-159](), [pkg/agent/containerd/config_linux.go:59-115](), [pkg/agent/containerd/config.go:43-100]()

## Configuration Generation

K3s generates containerd's configuration dynamically by rendering templates with runtime-specific settings, registry configurations, and platform-specific options.

### Template Selection and Versioning

K3s supports configuration template versions prioritized by `templateGenerations` [pkg/agent/containerd/config.go:30-41]:

| Version | Template File | Base Template | Primary Use |
|---------|--------------|---------------|-------------|
| 3 | `config-v3.toml.tmpl` | `ContainerdConfigTemplateV3` [pkg/agent/templates/templates.go:180]() | Modern containerd 2.x configuration |
| 2 | `config.toml.tmpl` | `ContainerdConfigTemplate` [pkg/agent/templates/templates.go:49]() | Legacy containerd 1.x compatibility |

The configuration generation function `writeContainerdConfig` checks for user-provided templates in order of preference [pkg/agent/containerd/config.go:43-71].

Sources: [pkg/agent/containerd/config.go:24-71](), [pkg/agent/templates/templates.go:49-188]()

### Configuration Template Structure

The containerd configuration template defines core parameters, CRI plugin options, registry paths, and runtime handlers:

```mermaid
graph LR
    Template["templates.ContainerdConfig"]
    Core["Core Settings"]
    CRI["CRI Plugin Config"]
    Registry["Registry Config"]
    Runtimes["Runtime Definitions"]
    Snapshotter["Snapshotter Config"]
    
    Template --> Core
    Template --> CRI
    Template --> Registry
    Template --> Runtimes
    Template --> Snapshotter
    
    Core --> Root["root path"]
    Core --> State["state path"]
    Core --> Address["grpc address"]
    
    CRI --> SELinux["enable_selinux"]
    CRI --> Unprivileged["enable_unprivileged_ports/icmp"]
    CRI --> CNI["cni bin_dir/conf_dir"]
    CRI --> PauseImage["sandbox_image"]
    
    Registry --> ConfigPath["registry config_path"]
    Registry --> Auth["registry auth"]
    
    Runtimes --> Runc["runc"]
    Runtimes --> RunhcsWCOW["runhcs-wcow-process"]
    Runtimes --> Extra["ExtraRuntimes"]
    
    Snapshotter --> Type["snapshotter type"]
    Snapshotter --> StargzConfig["stargz config"]
```
Sources: [pkg/agent/templates/templates.go:17-47](), [pkg/agent/templates/templates.go:49-188]()

### Platform-Specific Configuration

#### Linux Configuration

On Linux, `SetupContainerdConfig` applies platform-specific validations and helper discoveries:

- **Cgroup Configuration**: Checks cgroup v2 controllers via `cgroups.CheckCgroups()` [pkg/agent/containerd/config_linux.go:61]()
- **Rootless Support**: Detects user namespaces via `userns.RunningInUserNS()` [pkg/agent/containerd/config_linux.go:60]()
- **Runtime Discovery**: Scans for additional runtimes via `findContainerRuntimes()` [pkg/agent/containerd/config_linux.go:78]()

```mermaid
graph TB
    Setup["SetupContainerdConfig()"]
    CheckUserNS["userns.RunningInUserNS()"]
    CheckCgroups["cgroups.CheckCgroups()"]
    CGDecision{"Cgroup v2<br/>controllers available?"}
    DisableCG["DisableCgroup = true"]
    SystemdCheck{"Running under<br/>systemd?"}
    SetSystemd["SystemdCgroup = true"]
    FindRuntimes["findContainerRuntimes()"]
    WriteConfig["writeContainerdConfig()"]
    WriteHosts["writeContainerdHosts()"]
    
    Setup --> CheckUserNS
    Setup --> CheckCgroups
    CheckUserNS --> CGDecision
    CheckCgroups --> CGDecision
    CGDecision -->|"No"| DisableCG
    CGDecision -->|"Yes"| SystemdCheck
    SystemdCheck -->|"Yes"| SetSystemd
    SystemdCheck -->|"No"| FindRuntimes
    DisableCG --> FindRuntimes
    SetSystemd --> FindRuntimes
    FindRuntimes --> WriteConfig
    WriteConfig --> WriteHosts
```
Sources: [pkg/agent/containerd/config_linux.go:59-115]()

#### Windows Configuration

On Windows, `SetupContainerdConfig` sets fixed configuration values for Windows container support (`runhcs-wcow-process` and `windows` snapshotter) [pkg/agent/containerd/config_windows.go:38-57].

Sources: [pkg/agent/containerd/config_windows.go:38-57]()

### Runtime Discovery

K3s discovers additional container runtimes by scanning PATH directories for known runtimes such as `crun`, NVIDIA runtimes, and Wasm shims (`lunatic`, `slight`, `spin`, `wws`, `wasmedge`, `wasmer`, `wasmtime`) via `searchForRuntimes` [pkg/agent/containerd/runtimes.go:20-40].

Sources: [pkg/agent/containerd/runtimes.go:1-115]()

## Registry Configuration

K3s supports registry mirror and authentication configuration through a templated `hosts.toml` mechanism managed in `writeContainerdHosts` [pkg/agent/containerd/config.go:74-100].

```mermaid
graph TB
    RegConfig["registries.Registry"]
    GetHostConfigs["getHostConfigs()"]
    NormalizeEP["normalizeEndpointAddress()"]
    DefaultHost["defaultHostConfig()"]
    HostConfig["templates.HostConfig"]
    WriteHosts["writeContainerdHosts()"]
    HostsToml["hosts.toml"]
    
    RegConfig --> GetHostConfigs
    GetHostConfigs --> NormalizeEP
    GetHostConfigs --> DefaultHost
    NormalizeEP --> HostConfig
    DefaultHost --> HostConfig
    HostConfig --> WriteHosts
    WriteHosts --> HostsToml
```
Sources: [pkg/agent/containerd/config.go:73-100](), [pkg/agent/containerd/config.go:144-204]()

## Containerd Startup

### Process Launch

`Run` launches containerd as a background goroutine executing `exec.CommandContext`, sets up logging with `lumberjack.Logger`, and waits for the CRI socket to become ready using `cri.WaitForService` [pkg/agent/containerd/containerd.go:56-123].

```mermaid
sequenceDiagram
    participant Agent as "K3s Agent"
    participant Run as "containerd.Run()"
    participant Proc as "containerd process"
    participant CRI as "cri.WaitForService()"
    participant Preload as "PreloadImages()"
    
    Agent->>Run: Run(ctx, cfg)
    Run->>Proc: exec.CommandContext()
    Run->>CRI: WaitForService(ctx, address)
    CRI-->>Run: Socket ready
    Run->>Preload: PreloadImages(ctx, cfg)
    Preload-->>Run: Done
```
Sources: [pkg/agent/containerd/containerd.go:56-123]()

## Image Preloading

`PreloadImages` reads tarballs or `.txt` pre-pull lists from the agent images directory (`cfg.Images`), clears old leases, clears pinned labels, and invokes `importAndWatchImages` [pkg/agent/containerd/containerd.go:129-159].

```mermaid
graph TB
    Preload["PreloadImages()"]
    Client["Client()"]
    CRIConn["cri.Connection()"]
    ClearLeases["clearLeases()"]
    ClearLabels["clearLabels()"]
    Watch["importAndWatchImages()"]
    
    Preload --> Client
    Preload --> CRIConn
    CRIConn --> ClearLeases
    ClearLeases --> ClearLabels
    ClearLabels --> Watch
```
Sources: [pkg/agent/containerd/containerd.go:129-159]()

## CRI and cri-dockerd Integration

In addition to containerd, K3s supports `cri-dockerd` via `cridockerd.Run` [pkg/agent/cridockerd/cridockerd.go:24], translating node configuration into Docker CRI parameters such as `container-runtime-endpoint`, `cri-dockerd-root-directory`, and network plugin parameters.

Sources: [pkg/agent/cridockerd/cridockerd.go:1-97]()

---

# Page: Network Architecture

# Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/ccm.yaml](manifests/ccm.yaml)
- [pkg/agent/config/config_internal_test.go](pkg/agent/config/config_internal_test.go)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/agent/flannel/setup_test.go](pkg/agent/flannel/setup_test.go)
- [pkg/agent/flannel/writefile_other.go](pkg/agent/flannel/writefile_other.go)
- [pkg/agent/flannel/writefile_windows.go](pkg/agent/flannel/writefile_windows.go)
- [pkg/agent/netpol/netpol.go](pkg/agent/netpol/netpol.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/cluster/bootstrap_test.go](pkg/cluster/bootstrap_test.go)
- [pkg/cluster/encrypt_test.go](pkg/cluster/encrypt_test.go)
- [pkg/node/controller.go](pkg/node/controller.go)
- [pkg/nodepassword/nodepassword.go](pkg/nodepassword/nodepassword.go)
- [pkg/nodepassword/nodepassword_test.go](pkg/nodepassword/nodepassword_test.go)
- [pkg/util/net.go](pkg/util/net.go)

</details>



## Purpose and Scope

This page documents K3s's network architecture, including CNI integration, network backends, CIDR management, IP address configuration, network policy enforcement, and the egress selector/tunnel system for agent-server communication. For information about specific embedded services like CoreDNS and Traefik, see [Core Kubernetes Services](#4.1). For detailed tunnel implementation, see [Remote Dialer Tunnel System](#3.3).

Sources: [pkg/agent/flannel/flannel.go:59-130](), [pkg/agent/netpol/netpol.go:47-180]()

## Network Configuration Overview

### CIDR Configuration

K3s configures three primary network ranges managed by the controller-manager and consumed by various network components:

| Range Type | Default IPv4 | Default IPv6 | Purpose |
|------------|--------------|--------------|---------|
| Cluster CIDR | 10.42.0.0/16 | fd00:42::/56 | Pod IP addresses |
| Service CIDR | 10.43.0.0/16 | fd00:43::/112 | Service virtual IPs |
| Service NodePort Range | 30000-32767 | N/A | NodePort service ports |

#### CIDR Configuration Flow (Code Entity Mapping)

```mermaid
graph TB
    CLI["CLI Flags<br/>--cluster-cidr<br/>--service-cidr"] --> ServerConfig["serverConfig.ControlConfig<br/>pkg/cli/server/server.go"]
    
    ServerConfig --> DefaultCheck{"CIDRs<br/>specified?"}
    DefaultCheck -->|No| GetDefaults["util.GetDefaultAddresses()<br/>pkg/util/net.go:207"]
    DefaultCheck -->|Yes| ParseCIDR["net.ParseCIDR()<br/>Parse and validate"]
    
    GetDefaults --> ParseCIDR
    
    ParseCIDR --> ClusterIPRanges["ClusterIPRanges []*net.IPNet<br/>All cluster CIDRs"]
    ParseCIDR --> ServiceIPRanges["ServiceIPRanges []*net.IPNet<br/>All service CIDRs"]
    
    ClusterIPRanges --> ClusterIPRange["ClusterIPRange *net.IPNet<br/>First CIDR (preferred family)"]
    ServiceIPRanges --> ServiceIPRange["ServiceIPRange *net.IPNet<br/>First CIDR (preferred family)"]
    
    ClusterIPRange --> ControllerManager["kube-controller-manager<br/>--cluster-cidr<br/>--allocate-node-cidrs"]
    ServiceIPRange --> APIServer["kube-apiserver<br/>--service-cluster-ip-range"]
```

Configuration occurs where CIDRs are parsed, validated, and stored in the control configuration. The first CIDR in each list determines the preferred IP family. Default address blocks are determined by `GetDefaultAddresses()` [pkg/util/net.go:207-217]().

Sources: [pkg/util/net.go:207-217]()

### IP Family Support

K3s supports three network modes determined by CIDR configuration:

```mermaid
graph LR
    IPValidation["IP Family Validation<br/>pkg/agent/run.go"]
    
    IPValidation --> IPv4Only["IPv4 Only<br/>Single IPv4 cluster CIDR<br/>Single IPv4 service CIDR"]
    IPValidation --> IPv6Only["IPv6 Only<br/>Single IPv6 cluster CIDR<br/>Single IPv6 service CIDR"]
    IPValidation --> DualStack["Dual Stack<br/>IPv4 + IPv6 cluster CIDRs<br/>IPv4 + IPv6 service CIDRs"]
    
    IPv4Only --> NodeIPCheck["Node IP must be IPv4<br/>or dual-stack"]
    IPv6Only --> NodeIPCheck2["Node IP must be IPv6<br/>or dual-stack"]
    DualStack --> NodeIPCheck3["Node IP must be<br/>dual-stack"]
```

The agent stores IP family flags (`EnableIPv4`, `EnableIPv6`) to configure network components appropriately.

Sources: [pkg/agent/flannel/setup_test.go:159-189]()

### Cluster DNS Configuration

ClusterDNS addresses are automatically derived from Service CIDRs using offset +10 (e.g., `10.43.0.10` for `10.43.0.0/16` or `fd00:43::a` for `fd00:43::/112`).

Sources: [pkg/util/net.go:207-217]()

## Flannel CNI Integration

### Architecture Overview

K3s uses Flannel as its default Container Network Interface plugin. Flannel provides L3 pod networking by allocating subnets to nodes and managing inter-node routing or overlay configuration.

```mermaid
graph TB
    subgraph "Configuration Phase"
        ServerStart["Server Start"] --> FlannelBackendConfig["FlannelBackend config<br/>--flannel-backend flag"]
        FlannelBackendConfig --> AgentConfig["Agent receives config<br/>nodeConfig.FlannelBackend"]
    end
    
    subgraph "Agent Preparation"
        AgentConfig --> FlannelPrepare["flannel.Prepare()<br/>pkg/agent/flannel/setup.go"]
        FlannelPrepare --> CreateCNIConf["createCNIConf()<br/>Write 10-flannel.conflist"]
        CreateCNIConf --> CNIConfFile["/var/lib/rancher/k3s/agent/etc/cni/net.d/<br/>10-flannel.conflist"]
    end
    
    subgraph "Runtime Phase"
        CNIConfFile --> FlannelRun["flannel.Run()<br/>pkg/agent/flannel/setup.go"]
        FlannelRun --> FlannelMain["flannel()<br/>pkg/agent/flannel/flannel.go:59"]
        
        FlannelMain --> SubnetManager["kube.NewSubnetManager()<br/>pkg/agent/flannel/flannel.go:65"]
        FlannelMain --> BackendManager["backend.NewManager()<br/>pkg/agent/flannel/flannel.go:81"]
        BackendManager --> RegisterNetwork["be.RegisterNetwork()<br/>pkg/agent/flannel/flannel.go:88"]
        RegisterNetwork --> WriteSubnet["WriteSubnetFile()<br/>pkg/agent/flannel/flannel.go:188"]
        
        WriteSubnet --> CNIPlugin["CNI Plugin<br/>Reads subnet.env"]
    end
```

Sources: [pkg/agent/flannel/flannel.go:59-130](), [pkg/agent/flannel/flannel.go:188-190]()

### Flannel Startup Sequence

```mermaid
sequenceDiagram
    participant AgentRun as agent.Run()
    participant Prepare as flannel.Prepare()
    participant Run as flannel.Run()
    participant Flannel as flannel() [flannel.go:59]
    participant Backend as Flannel Backend
    participant IPT as iptables [IPTablesManager]
    
    AgentRun->>Prepare: Create configs
    Prepare->>Prepare: createCNIConf()
    Prepare->>Prepare: createFlannelConf()
    Prepare-->>AgentRun: Configs written
    
    AgentRun->>Run: Start Flannel
    Run->>Flannel: Start in goroutine [flannel.go:59]
    
    Flannel->>Flannel: LookupExtInterface() [flannel.go:132]
    Flannel->>Flannel: kube.NewSubnetManager() [flannel.go:65]
    Flannel->>Flannel: GetNetworkConfig() [flannel.go:75]
    Flannel->>Backend: backend.NewManager() [flannel.go:81]
    Backend-->>Flannel: Backend instance
    Flannel->>Backend: RegisterNetwork() [flannel.go:88]
    Backend-->>Flannel: BackendNetwork + Lease
    
    Flannel->>IPT: trafficMngr.Init() [flannel.go:92]
    Flannel->>IPT: SetupAndEnsureMasqRules() [flannel.go:109]
    Flannel->>IPT: SetupAndEnsureForwardRules() [flannel.go:119]
    Flannel->>Flannel: WriteSubnetFile() [flannel.go:121]
    
    Flannel->>Backend: bn.Run(ctx) - blocks [flannel.go:128]
```

Sources: [pkg/agent/flannel/flannel.go:59-130](), [pkg/agent/flannel/flannel.go:132-182](), [pkg/agent/flannel/flannel.go:188-190]()

### External Interface Selection

Flannel selects the network interface for pod traffic via `LookupExtInterface()` [pkg/agent/flannel/flannel.go:132-182]():

```mermaid
graph TD
    LookupExt["LookupExtInterface(iface, nm)<br/>pkg/agent/flannel/flannel.go:132"]
    
    LookupExt --> IfaceCheck{"iface == nil?"}
    IfaceCheck -->|Yes| DefaultGate["ip.GetDefaultGatewayInterface()<br/>Default IPv4/v6 gateway iface"]
    IfaceCheck -->|No| UseSpecified["Use specified interface"]
    
    DefaultGate --> ExtIface["backend.ExternalInterface"]
    UseSpecified --> ExtIface
    
    ExtIface --> GetAddrs["GetInterfaceIP4Addrs / GetInterfaceIP6Addrs<br/>pkg/agent/flannel/flannel.go:152,161"]
    GetAddrs --> MTUCheck{"iface.MTU == 0?"}
    MTUCheck -->|Yes| Error["Return error"]
    MTUCheck -->|No| ReturnStruct["Return ExternalInterface struct"]
```

Sources: [pkg/agent/flannel/flannel.go:132-182]()

## Network Backends

### Backend Types and Configuration

K3s supports multiple Flannel backends configured via `--flannel-backend`:

| Backend | Type | Encapsulation | Encryption | L2 Adjacency Required | Windows |
|---------|------|---------------|------------|---------------------|---------|
| `vxlan` (default) | Overlay | VXLAN (UDP 8472) | No | No | Yes |
| `host-gw` | Native routing | None | No | Yes | Yes |
| `wireguard-native` | Overlay | WireGuard (UDP) | Yes | No | No |
| `tailscale` | Extension | Tailscale | Yes | No | No |
| `none` | Disabled | N/A | N/A | N/A | N/A |

Sources: [pkg/agent/flannel/flannel.go:43-51]()

### IPv6 and Dual-Stack Support

Flannel network modes and dual-stack subnet allocations are processed using `findNetMode` [pkg/agent/flannel/setup_test.go:159-189]() and recorded into subnet environment files via `WriteSubnetFile` [pkg/agent/flannel/flannel.go:188-190]().

Sources: [pkg/agent/flannel/flannel.go:188-190](), [pkg/agent/flannel/setup_test.go:159-189]()

## Service Networking

### Kube-Proxy Configuration

Kube-proxy implements Kubernetes Service networking using iptables or ipvs modes, controlled via agent configuration options and executed per node.

Sources: [pkg/agent/netpol/netpol.go:102-116]()

## Network Policy Controller

K3s includes an embedded network policy controller based on kube-router's implementation, initialized in `netpol.Run` [pkg/agent/netpol/netpol.go:47-180]().

```mermaid
graph TB
    StartNetwork["netpol.Run()<br/>pkg/agent/netpol/netpol.go:47"] --> CheckIPSet["utils.NewIPSet(false)<br/>Verify ipset availability"]
    
    CheckIPSet --> WaitNode["Wait for Node Ready &<br/>Remove External Cloud Taint<br/>pkg/agent/netpol/netpol.go:73"]
    
    WaitNode --> InitHandlers["Initialize iptables & ipset handlers<br/>pkg/agent/netpol/netpol.go:127"]
    
    InitHandlers --> StartHealth["healthcheck.NewHealthController()<br/>pkg/agent/netpol/netpol.go:159"]
    StartHealth --> StartMetrics["krmetrics.NewMetricsController()<br/>pkg/agent/netpol/netpol.go:165"]
    
    StartMetrics --> CreateNPC["netpol.NewNetworkPolicyController()<br/>pkg/agent/netpol/netpol.go:179"]
```

The network policy controller watches pods, namespaces, and network policies, configuring the corresponding iptables chains and ipsets for IPv4 and IPv6 families.

Sources: [pkg/agent/netpol/netpol.go:47-180]()

## Egress Selector and Tunnel System

### Egress Selector Modes

The egress selector controls how the API server routes connections to kubelets and other node components (`agent`, `cluster`, `pod`, `disabled`).

Sources: [pkg/agent/netpol/netpol.go:47-67]()

## ServiceLB (klipper-lb) Integration

K3s embeds `ServiceLB` (using `rancher/klipper-lb`), a lightweight load balancer controller that provisions a DaemonSet of load balancer pods for Services of type `LoadBalancer`.

```mermaid
graph TB
    ControllerStart["k3s.Register()<br/>pkg/cloudprovider/servicelb.go:61"] --> Watchers["Register Event Handlers<br/>nodes.OnChange()<br/>pods.OnChange()<br/>endpointslices.OnChange()"]
    
    Watchers --> NamespaceCheck["k.ensureServiceLBNamespace()<br/>Ensure lbNamespace exists"]
    NamespaceCheck --> SA["k.ensureServiceLBServiceAccount()<br/>Ensure 'svclb' SA exists"]
    
    SA --> Worker["go wait.Until(k.runWorker)<br/>pkg/cloudprovider/servicelb.go:78"]
    
    Worker --> Queue["Process Work Queue Items<br/>processSingleItem()"]
```

Instance metadata management and node address lookups are implemented under `InstancesV2` interface (`InstanceMetadata`) in [pkg/cloudprovider/instances.go:38-108]().

Sources: [pkg/cloudprovider/servicelb.go:61-81](), [pkg/cloudprovider/instances.go:38-108]()

---

# Page: Embedded Services & Controllers

# Embedded Services & Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/ccm.yaml](manifests/ccm.yaml)
- [manifests/coredns.yaml](manifests/coredns.yaml)
- [manifests/local-storage.yaml](manifests/local-storage.yaml)
- [manifests/metrics-server/aggregated-metrics-reader.yaml](manifests/metrics-server/aggregated-metrics-reader.yaml)
- [manifests/metrics-server/metrics-server-deployment.yaml](manifests/metrics-server/metrics-server-deployment.yaml)
- [manifests/metrics-server/metrics-server-service.yaml](manifests/metrics-server/metrics-server-service.yaml)
- [manifests/metrics-server/resource-reader.yaml](manifests/metrics-server/resource-reader.yaml)
- [manifests/traefik.yaml](manifests/traefik.yaml)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)
- [pkg/util/net.go](pkg/util/net.go)
- [scripts/airgap/image-list.txt](scripts/airgap/image-list.txt)
- [tests/integration/localstorage/testdata/localstorage_pod.yaml](tests/integration/localstorage/testdata/localstorage_pod.yaml)

</details>



K3s provides several built-in services and controllers that deliver essential Kubernetes functionality out of the box, eliminating the need for separate installation and configuration of common cluster components. These embedded systems include manifest deployment management, service load balancing, cloud provider integration, helm chart management, registry mirroring, and core cluster services like DNS and ingress.

This is a parent page providing a high-level overview of the embedded services and controllers architecture. For deep technical details, implementation specifics, and configuration guides, please refer to the respective child pages linked below.

For information about the overall K3s runtime architecture, see [Core Runtime Architecture](#3). For CLI commands used to manage operations, see [CLI Interface & Commands](#7).

```mermaid
graph TB
    subgraph "Embedded Services & Controllers"
        DEPLOY["`watcher
        pkg/deploy/controller.go`"]
        SERVICELB["`k3s struct
        pkg/cloudprovider/servicelb.go`"]
        COREDNS["`Corefile
        manifests/coredns.yaml`"]
        TRAEFIK["`HelmChart
        manifests/traefik.yaml`"]
        LOCALSTORAGE["`local-path
        manifests/local-storage.yaml`"]
        METRICS["`metrics-server
        manifests/metrics-server/`"]
    end
    
    DEPLOY --> COREDNS
    DEPLOY --> TRAEFIK
    DEPLOY --> LOCALSTORAGE
    DEPLOY --> METRICS
    SERVICELB --> TRAEFIK
    
    style DEPLOY fill:#e1f5fe
    style SERVICELB fill:#e8f5e8
    style COREDNS fill:#fff3e0
```

Sources: [pkg/deploy/controller.go:48-83](), [pkg/cloudprovider/servicelb.go:39-81](), [manifests/coredns.yaml:50-78]()

---

## 4.1 Core Kubernetes Services

K3s bundles critical cluster infrastructure services directly into the distribution, deploying them automatically via static manifests or Helm charts during cluster bootstrap. These services include **CoreDNS** for cluster name resolution, **Traefik** as the default Ingress controller, **Local Path Provisioner** for dynamic local storage provisioning, and **Metrics Server** for resource metrics collection.

Each service is pre-configured with appropriate security contexts, `system-cluster-critical` or `system-node-critical` priority classes, and control plane tolerations to ensure high availability and robust scheduling across nodes.

For detailed deployment parameters, Corefile options, storage configuration maps, and tuning instructions, see [Core Kubernetes Services](#4.1).

Sources: [manifests/coredns.yaml:50-224](), [manifests/traefik.yaml:1-44](), [manifests/local-storage.yaml:1-133](), [manifests/metrics-server/metrics-server-deployment.yaml:1-89]()

---

## 4.2 Manifest Deployment Controller

The manifest deployment controller (implemented via `watcher` in `pkg/deploy/controller.go`) monitors directories such as `/var/lib/rancher/k3s/server/manifests` for static YAML manifests and custom resources [pkg/deploy/controller.go:48-83](). It automatically applies these resources to the Kubernetes API server, handles checksum comparisons to avoid redundant updates, and supports `.skip` and disable mechanisms for lifecycle management.

```mermaid
graph LR
    subgraph "Code Entity Space"
        WATCHER["watcher struct\npkg/deploy/controller.go:71-83"]
        LISTFILES["listFilesIn()\npkg/deploy/controller.go:116-170"]
        DEPLOY["deploy()\npkg/deploy/controller.go:214-222"]
        ADDON["Addon CRD\nk3s.cattle.io/v1"]
    end
    
    WATCHER --> LISTFILES
    LISTFILES --> DEPLOY
    DEPLOY --> ADDON
    
    style WATCHER fill:#e1f5fe
    style ADDON fill:#e8f5e8
```

Sources: [pkg/deploy/controller.go:48-83](), [pkg/deploy/controller.go:116-170](), [pkg/deploy/controller.go:214-222]()

For complete details on recursive directory traversal, symlink handling, and `Addon` resource tracking, see [Manifest Deployment Controller](#4.2).

---

## 4.3 Helm Chart Management

K3s utilizes a custom `HelmChart` CRD (`helm.cattle.io/v1`) along with the embedded `klipper-helm` controller to manage Helm-based charts natively. This allows system components like Traefik—as well as user-defined charts placed in the manifests directory—to be declared, upgraded, rolled back, and reconciled declaratively without requiring an external Helm CLI binary [manifests/traefik.yaml:2-20]().

For deeper documentation on chart download workflows, `HelmChart` specification options, and value templating, see [Helm Chart Management](#4.3).

Sources: [manifests/traefik.yaml:2-20]()

---

## 4.4 Cloud Provider Integration & ServiceLB

K3s implements an integrated cloud provider (`pkg/cloudprovider/cloudprovider.go`) that manages node metadata, internal/external IP addresses, and hostname annotations. Additionally, it embeds **ServiceLB** (`klipper-lb`), which uses `DaemonSet` controllers to implement `LoadBalancer` services across agent nodes without requiring an external cloud provider infrastructure [pkg/cloudprovider/servicelb.go:39-81]().

```mermaid
graph TB
    subgraph "ServiceLB Controller Architecture"
        K3S_STRUCT["k3s struct\npkg/cloudprovider/servicelb.go:39-51"]
        WORKQUEUE["workqueue\nRateLimitingInterface"]
        POD_HANDLER["onChangePod()\npkg/cloudprovider/servicelb.go:120-141"]
        NODE_HANDLER["onChangeNode()\npkg/cloudprovider/servicelb.go:145-158"]
        EPS_HANDLER["onChangeEndpointSlice()\npkg/cloudprovider/servicelb.go:162-174"]
    end
    
    POD_HANDLER --> WORKQUEUE
    NODE_HANDLER --> WORKQUEUE
    EPS_HANDLER --> WORKQUEUE
    WORKQUEUE --> K3S_STRUCT
    
    style K3S_STRUCT fill:#e1f5fe
    style WORKQUEUE fill:#e8f5e8
```

Sources: [pkg/cloudprovider/cloudprovider.go:1-50](), [pkg/cloudprovider/servicelb.go:39-174]()

For comprehensive details on dual-stack IP processing, ServiceLB node selectors, and cloud provider metadata mapping, see [Cloud Provider Integration](#4.4).

---

## 4.5 Embedded Registry Mirror (Spegel)

K3s features an embedded distributed registry mirror built upon **Spegel**. This controller enables peer-to-peer container image discovery and pulling across cluster nodes directly through containerd, reducing external registry bandwidth and accelerating pod startup times in airgapped or bandwidth-constrained environments.

For information regarding Spegel bootstrap mechanics, peer discovery protocols, HTTPS endpoints, and metrics collection, see [Embedded Registry Mirror (Spegel)](#4.5).

Sources: [scripts/airgap/image-list.txt:1-8]()

---

# Page: Core Kubernetes Services

# Core Kubernetes Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/coredns.yaml](manifests/coredns.yaml)
- [manifests/gateway-api-crd.yaml](manifests/gateway-api-crd.yaml)
- [manifests/local-storage.yaml](manifests/local-storage.yaml)
- [manifests/metrics-server/aggregated-metrics-reader.yaml](manifests/metrics-server/aggregated-metrics-reader.yaml)
- [manifests/metrics-server/metrics-server-deployment.yaml](manifests/metrics-server/metrics-server-deployment.yaml)
- [manifests/metrics-server/metrics-server-service.yaml](manifests/metrics-server/metrics-server-service.yaml)
- [manifests/metrics-server/resource-reader.yaml](manifests/metrics-server/resource-reader.yaml)
- [manifests/traefik.yaml](manifests/traefik.yaml)
- [scripts/airgap/image-list.txt](scripts/airgap/image-list.txt)
- [tests/integration/localstorage/testdata/localstorage_pod.yaml](tests/integration/localstorage/testdata/localstorage_pod.yaml)
- [updatecli/updatecli.d/metrics-server.yaml](updatecli/updatecli.d/metrics-server.yaml)

</details>



## Purpose and Scope

This page documents the embedded Kubernetes services that K3s deploys automatically as part of cluster initialization. These services provide core cluster functionality including DNS resolution, ingress traffic routing, resource metrics collection, and dynamic storage provisioning. The deployment mechanism for these services is covered in [Manifest Deployment Controller](#4.2), and Helm-based deployment is detailed in [Helm Chart Management](#4.3).

Sources: [manifests/coredns.yaml](), [manifests/traefik.yaml](), [manifests/metrics-server/metrics-server-deployment.yaml](), [manifests/local-storage.yaml]()

## Embedded Services Overview

K3s bundles and automatically deploys primary services and supporting components to provide a fully functional cluster out of the box:

| Service | Purpose | Image | Deployment Method |
|---------|---------|-------|-------------------|
| CoreDNS | Cluster DNS resolution | `rancher/mirrored-coredns-coredns:1.14.7` | Static manifest (`manifests/coredns.yaml`) |
| Traefik | HTTP/HTTPS ingress controller | `rancher/mirrored-library-traefik:3.7.12` | HelmChart CRD (`manifests/traefik.yaml`) |
| Metrics Server | Resource metrics API | `rancher/mirrored-metrics-server:v0.9.0` | Static manifest (`manifests/metrics-server/metrics-server-deployment.yaml`) |
| Local Path Provisioner | Dynamic local storage | `rancher/local-path-provisioner:v0.0.37` | Static manifest (`manifests/local-storage.yaml`) |
| Klipper-LB | Service LoadBalancer implementation | `rancher/klipper-lb:v0.4.17` | On-demand pods |
| Klipper-Helm | HelmChart controller | `rancher/klipper-helm:v0.13.3-build20260727` | Deployed by server |

Sources: [scripts/airgap/image-list.txt:1-8](), [manifests/coredns.yaml](), [manifests/traefik.yaml](), [manifests/metrics-server/metrics-server-deployment.yaml](), [manifests/local-storage.yaml]()

### Diagram: Core Services Architecture and Manifest Mapping

```mermaid
graph TB
    subgraph "K3sServerProcess"
        ManifestController["ManifestController"]
        HelmController["HelmController"]
        APIServer["APIServer"]
    end
    
    subgraph "CoreDNSDeployment"
        CoreDNS["CoreDNSDeployment<br/>kube-system"]
        DNSService["DNSService<br/>kube-dns"]
        CoreDNS --> DNSService
    end
    
    subgraph "IngressDeployment"
        TraefikCRD["TraefikCRDHelmChart<br/>manifests/traefik.yaml"]
        TraefikChart["TraefikHelmChart<br/>manifests/traefik.yaml"]
        TraefikDeploy["TraefikDeployment<br/>kube-system"]
        TraefikSvc["LoadBalancerService"]
        
        TraefikCRD --> TraefikChart
        TraefikChart --> TraefikDeploy
        TraefikDeploy --> TraefikSvc
    end
    
    subgraph "MetricsDeployment"
        MetricsServer["MetricsServerDeployment<br/>manifests/metrics-server/metrics-server-deployment.yaml"]
        MetricsAPI["MetricsAPI<br/>/apis/metrics.k8s.io/"]
        MetricsServer --> MetricsAPI
    end
    
    subgraph "StorageDeployment"
        LocalPath["LocalPathProvisioner<br/>manifests/local-storage.yaml"]
        StorageClass["StorageClass<br/>local-path"]
        HelperPods["HelperPods<br/>busybox:1.37.0"]
        
        LocalPath --> HelperPods
        StorageClass -.references.-> LocalPath
    end
    
    ManifestController --> CoreDNS
    ManifestController --> MetricsServer
    ManifestController --> LocalPath
    
    HelmController --> TraefikChart
    
    APIServer --> ManifestController
    APIServer --> HelmController
    
    APIServer -.serves.-> MetricsAPI
    APIServer -.routes.-> DNSService
```

Sources: [manifests/coredns.yaml](), [manifests/traefik.yaml](), [manifests/metrics-server/metrics-server-deployment.yaml](), [manifests/local-storage.yaml](), [scripts/airgap/image-list.txt:1-8]()

## CoreDNS

CoreDNS provides cluster DNS resolution, enabling service discovery and pod-to-pod communication via DNS names. It is deployed as a `Deployment` in the `kube-system` namespace.

### CoreDNS Configuration

The CoreDNS configuration is defined in a `ConfigMap` (`manifests/coredns.yaml`) with the following key features:

**Corefile Configuration:**
- Listens on port 53 for DNS queries [manifests/coredns.yaml:58]()
- Resolves cluster domain queries (`%{CLUSTER_DOMAIN}%`) [manifests/coredns.yaml:62]()
- Uses `/etc/coredns/NodeHosts` for node hostname resolution with 60s TTL and 15s reload interval [manifests/coredns.yaml:66-70]()
- Forwards external queries to `/etc/resolv.conf` [manifests/coredns.yaml:77]()
- Exposes Prometheus metrics on port 9153 [manifests/coredns.yaml:71]()
- Supports custom configuration via `/etc/coredns/custom/*.override` and `/etc/coredns/custom/*.server` [manifests/coredns.yaml:76-79]()

Sources: [manifests/coredns.yaml:50-79]()

**Deployment Characteristics:**
- **Priority Class:** `system-cluster-critical` [manifests/coredns.yaml:103]()
- **Tolerations:** Runs on control plane nodes and tolerates `CriticalAddonsOnly` [manifests/coredns.yaml:105-110]()
- **Topology Spread:** Enforces maximum skew of 1 across hostnames and zones [manifests/coredns.yaml:113-125]()
- **Resource Limits:** 170Mi memory limit, 100m CPU / 70Mi memory requests [manifests/coredns.yaml:131-135]()
- **Container Image:** `rancher/mirrored-coredns-coredns:1.14.7` [manifests/coredns.yaml:128]()

Sources: [manifests/coredns.yaml:81-196]()

### Diagram: CoreDNS Pod Structure

```mermaid
graph LR
    subgraph "CoreDNSPod"
        CoreDNSContainer["corednsContainer<br/>Args: -conf /etc/coredns/Corefile"]
        ConfigVolume["ConfigMapVolume<br/>coredns"]
        CustomVolume["ConfigMapVolume<br/>coredns-custom"]
        
        ConfigVolume --> CoreDNSContainer
        CustomVolume --> CoreDNSContainer
    end
    
    subgraph "Service"
        KubeDNS["ServiceKubeDNS<br/>ClusterIP: CLUSTER_DNS"]
    end
    
    subgraph "ConfigMapData"
        Corefile["Corefile<br/>kubernetes plugin"]
        NodeHosts["NodeHosts<br/>populated by K3s"]
    end
    
    Corefile -.mounted at.-> CoreDNSContainer
    NodeHosts -.mounted at.-> CoreDNSContainer
    
    CoreDNSContainer --> KubeDNS
```

Sources: [manifests/coredns.yaml:50-224]()

### Template Variables

CoreDNS uses template variables substituted at deployment time:
- `%{CLUSTER_DOMAIN}%` - Cluster DNS domain [manifests/coredns.yaml:62]()
- `%{CLUSTER_DNS}%` - Primary cluster DNS IP [manifests/coredns.yaml:212]()
- `%{CLUSTER_DNS_LIST}%` - List of cluster DNS IPs for dual-stack [manifests/coredns.yaml:213]()
- `%{CLUSTER_DNS_IPFAMILYPOLICY}%` - IP family policy [manifests/coredns.yaml:224]()
- `%{SYSTEM_DEFAULT_REGISTRY}%` - Container image registry prefix [manifests/coredns.yaml:128]()

Sources: [manifests/coredns.yaml:62,128,212-224]()

## Traefik

Traefik serves as the default ingress controller, routing external HTTP/HTTPS traffic to cluster services. Unlike other core services, Traefik is deployed via HelmChart CRDs (`manifests/traefik.yaml`).

### HelmChart Deployment

Traefik is deployed in two stages via `manifests/traefik.yaml`:
1. **CRD Installation:** `traefik-crd` HelmChart installs CRDs (`traefik-crd-41.4.2+up41.4.0.tgz`) [manifests/traefik.yaml:2-10]()
2. **Application Deployment:** `traefik` HelmChart deploys the controller (`traefik-41.4.2+up41.4.0.tgz`) [manifests/traefik.yaml:12-20]()

Sources: [manifests/traefik.yaml:1-44]()

### Traefik Configuration

- **Priority Class:** `system-cluster-critical` [manifests/traefik.yaml:32]()
- **Tolerations:** Control plane nodes [manifests/traefik.yaml:36-41]()
- **Prometheus Annotations:** Port `8082` [manifests/traefik.yaml:26-27]()
- **Service IP Family Policy:** `PreferDualStack` [manifests/traefik.yaml:44]()
- **Image Repository & Tag:** `rancher/mirrored-library-traefik:3.7.12` [manifests/traefik.yaml:33-35]()

Sources: [manifests/traefik.yaml:21-44]()

## Metrics Server

Metrics Server provides the Metrics API (`metrics.k8s.io/v1beta1`), enabling `kubectl top` commands and Horizontal Pod Autoscaler functionality by collecting resource usage metrics from kubelets.

### Deployment Configuration

- **Image:** `rancher/mirrored-metrics-server:v0.9.0` [manifests/metrics-server/metrics-server-deployment.yaml:46]()
- **Arguments:** `--cert-dir=/tmp`, `--secure-port=10250`, `--kubelet-preferred-address-types=%{PREFERRED_ADDRESS_TYPES}%`, `--kubelet-use-node-status-port`, `--metric-resolution=15s` [manifests/metrics-server/metrics-server-deployment.yaml:47-52]()
- **Security Context:** `readOnlyRootFilesystem: true`, `runAsNonRoot: true`, `runAsUser: 1000` [manifests/metrics-server/metrics-server-deployment.yaml:82-86]()

Sources: [manifests/metrics-server/metrics-server-deployment.yaml:8-89]()

## Local Path Provisioner

Local Path Provisioner is a dynamic storage provisioner that creates persistent volumes on local node storage, providing a default storage class for the cluster (`manifests/local-storage.yaml`).

### StorageClass Configuration

- **StorageClass:** `local-path`, provisioner `rancher.io/local-path`, volume binding mode `WaitForFirstConsumer`, reclaim policy `Delete` [manifests/local-storage.yaml:89-98]()
- **Helper Pod Image:** `rancher/mirrored-library-busybox:1.37.0` [manifests/local-storage.yaml:132]()
- **Provisioner Image:** `rancher/local-path-provisioner:v0.0.37` [manifests/local-storage.yaml:69]()

Sources: [manifests/local-storage.yaml:1-133]()

## Supporting Services

- **Klipper LoadBalancer (`rancher/klipper-lb:v0.4.17`):** DaemonSet reverse proxies for LoadBalancer services [scripts/airgap/image-list.txt:2]()
- **Klipper Helm Controller (`rancher/klipper-helm:v0.13.3-build20260727`):** Processes `helm.cattle.io/v1` HelmChart resources [scripts/airgap/image-list.txt:1]()

Sources: [scripts/airgap/image-list.txt:1-2]()

---

# Page: Manifest Deployment Controller

# Manifest Deployment Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/cli/cmds/stage.go](pkg/cli/cmds/stage.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/deploy/stage.go](pkg/deploy/stage.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/static/stage.go](pkg/static/stage.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)

</details>



## Purpose and Scope

The Manifest Deployment Controller is responsible for deploying Kubernetes add-on services from manifests embedded in the k3s binary at build time. This controller handles two primary types of manifests:
1. **Static YAML manifests** - Standard Kubernetes resources requiring template variable substitution.
2. **HelmChart custom resources** - Declarative Helm chart deployments managed via the `helm.cattle.io/v1` API.

This page documents the manifest embedding, staging mechanics, runtime controller architecture (`pkg/deploy/controller.go`), and integration with the k3s server runtime context (`pkg/server/context.go`).

---

## Build-Time Staging & Manifest Embedding

K3s bundles add-on manifests directly into the binary using Go's `embed` package (`pkg/deploy/stage.go`). During initialization or packaging, static manifests and Helm chart archives are unpacked into the designated data directory.

```mermaid
graph TB
    subgraph "Code Entity Space: pkg/deploy/stage.go"
        EMBED["embedFS<br/>embed.FS [pkg/deploy/stage.go:17-18]"]
        BD["bd<br/>bindata.Bindata [pkg/deploy/stage.go:20]"]
        STAGE["Stage()<br/>Function [pkg/deploy/stage.go:22-54]"]
        
        EMBED --> BD
        BD --> STAGE
    end
    
    subgraph "Natural Language Space"
        MANIFESTS["Embedded YAML & Assets"] --> EMBED
        VARS["Template Variables substitution"] --> STAGE
        DISK["Write to dataDir/embed/"] --> STAGE
    end
```

**Sources:** [pkg/deploy/stage.go:1-54]()

The staging process iterates over all embedded assets (`bd.AssetNames()`), checks user-defined skip lists or file extensions, performs string replacement for template variables (such as registry prefixes and cluster IP domains), and writes the files to disk with strict file permissions (`0600`) [pkg/deploy/stage.go:22-50]().

---

## Controller Architecture & Implementation

The runtime reconciliation loop for deployed manifests is driven by the `watcher` struct implemented in `pkg/deploy/controller.go`. 

```mermaid
graph TB
    subgraph "Code Entity Space: pkg/deploy/controller.go"
        WF["WatchFiles()<br/>Function [pkg/deploy/startKey-68]"]
        W["watcher<br/>Struct [pkg/deploy/controller.go:71-83]"]
        START["watcher.start()<br/>Function [pkg/deploy/controller.go:91-106]"]
        LIST["watcher.listFiles()<br/>Function [pkg/deploy/controller.go:109-117]"]
        LISTIN["watcher.listFilesIn()<br/>Function [pkg/deploy/controller.go:119-170]"]
        DEPLOY["watcher.deploy()<br/>Function [pkg/deploy/controller.go:214-222]"]
        
        WF --> W
        WF --> START
        START --> LIST
        LIST --> LISTIN
        LISTIN --> DEPLOY
    end
    
    subgraph "Execution Flow"
        TRIGGER["Addon Controller Event"] --> WF
        BACKGROUND["Background Polling (15s)"] --> START
        WALK["Walk Directory & Check Skips/Disables"] --> LISTIN
        APPLY["Apply Addon Resource & Manifests"] --> DEPLOY
    end
```

**Sources:** [pkg/deploy/controller.go:48-222]()

### Key Functions and Components

- **`WatchFiles`**: Initializes the watcher structure, registers an `OnChange` handler on the `Addons` controller cache, and queues an initial `startKey` event to trigger background file monitoring [pkg/deploy/controller.go:48-68]().
- **`watcher.start`**: Sets up a controller event recorder and enters an infinite reconciliation loop, calling `listFiles` every 15 seconds or until the context is cancelled [pkg/deploy/controller.go:91-106]().
- **`watcher.listFilesIn`**: Recursively traverses file paths using `walkFiles`, evaluates `.skip` file rules, honors disable lists (actively deleting files if marked for removal), compares file modification timestamps against `w.modTime`, and invokes `deploy` for modified manifests [pkg/deploy/controller.go:119-170]().
- **`watcher.deploy`**: Loads YAML contents from disk, creates or updates an `Addon` custom resource to track application status, and applies resources using Wrangler's `apply` client [pkg/deploy/controller.go:214-222]().

**Sources:** [pkg/deploy/controller.go:48-222]()

---

## Server Context and CRD Registration

Manifest deployment relies heavily on Custom Resource Definitions (CRDs) such as `HelmChart` (`helm.cattle.io/v1`) and `Addon` (`k3s.cattle.io/v1`). These are registered during server context initialization (`pkg/server/context.go`).

```mermaid
graph LR
    subgraph "Code Entity Space: pkg/server/context.go"
        NC["NewContext()<br/>Function [pkg/server/context.go:54-95]"]
        CRD["registerCRDs()<br/>Function [pkg/server/context.go:99-117]"]
        BC["crd.BatchCreateCRDs()<br/>Function [pkg/server/context.go:115]"]
        START["Context.Start()<br/>Function [pkg/server/context.go:43-52]"]
        
        NC --> CRD
        CRD --> BC
        NC --> START
    end
```

**Sources:** [pkg/server/context.go:43-117]()

During server startup, `NewContext` initializes Kubernetes, API extension clients, and optional Helm controller factories [pkg/server/context.go:54-88](). `registerCRDs` aggregates core k3s CRDs (`k3scrds.List`) and helm controller CRDs (`helmcrds.List`), creating or updating them in batches with conflict retry logic [pkg/server/context.go:99-117]().

**Sources:** [pkg/server/context.go:43-117]()

---

## Template Variable System

Manifests include placeholder variables in the format `%{VARIABLE_NAME}%` that are resolved during asset staging. Common variables include:

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `%{CLUSTER_DOMAIN}%` | Kubernetes cluster domain | `cluster.local` |
| `%{CLUSTER_DNS}%` | Primary DNS service IP | `10.43.0.10` |
| `%{SYSTEM_DEFAULT_REGISTRY}%` | Container registry prefix | `registry.example.com/` |
| `%{KUBERNETES_API}%` | API server address endpoint | `https://10.43.0.1:443` |
| `%{DEFAULT_LOCAL_STORAGE_PATH}%` | Local storage path on host | `/var/lib/rancher/k3s/storage` |

**Sources:** [pkg/deploy/stage.go:42-44]()

---

## Disabling Manifests

K3s provides command-line flags to skip or disable bundled manifest deployment. The standard items that can be omitted via `--disable` include CoreDNS, Traefik, local storage provisioner, metrics server, and service load balancers.

```go
// Default item exclusions supported by k3s staging command
DisableItems = "coredns, servicelb, traefik, local-storage, metrics-server, runtimes"
```

**Sources:** [pkg/cli/cmds/stage.go:5-10]()

---

# Page: Helm Chart Management

# Helm Chart Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/updatecli_k8s.yaml](.github/workflows/updatecli_k8s.yaml)
- [manifests/coredns.yaml](manifests/coredns.yaml)
- [manifests/local-storage.yaml](manifests/local-storage.yaml)
- [manifests/metrics-server/aggregated-metrics-reader.yaml](manifests/metrics-server/aggregated-metrics-reader.yaml)
- [manifests/metrics-server/metrics-server-deployment.yaml](manifests/metrics-server/metrics-server-deployment.yaml)
- [manifests/metrics-server/metrics-server-service.yaml](manifests/metrics-server/metrics-server-service.yaml)
- [manifests/metrics-server/resource-reader.yaml](manifests/metrics-server/resource-reader.yaml)
- [manifests/traefik.yaml](manifests/traefik.yaml)
- [scripts/airgap/image-list.txt](scripts/airgap/image-list.txt)
- [tests/integration/localstorage/testdata/localstorage_pod.yaml](tests/integration/localstorage/testdata/localstorage_pod.yaml)
- [updatecli/manual.d/k3s-io-kubernetes.yaml](updatecli/manual.d/k3s-io-kubernetes.yaml)
- [updatecli/scripts/bump-staging-deps.sh](updatecli/scripts/bump-staging-deps.sh)
- [updatecli/scripts/check-staging-tags-ready.sh](updatecli/scripts/check-staging-tags-ready.sh)
- [updatecli/updatecli.d/coredns.yaml](updatecli/updatecli.d/coredns.yaml)
- [updatecli/updatecli.d/golang-alpine.yaml](updatecli/updatecli.d/golang-alpine.yaml)
- [updatecli/updatecli.d/klipper-helm-and-controller.yaml](updatecli/updatecli.d/klipper-helm-and-controller.yaml)
- [updatecli/updatecli.d/klipper-lb.yaml](updatecli/updatecli.d/klipper-lb.yaml)
- [updatecli/updatecli.d/local-path-provisioner.yaml](updatecli/updatecli.d/local-path-provisioner.yaml)
- [updatecli/values.yaml](updatecli/values.yaml)

</details>



## Purpose and Scope

This document describes how K3s manages Helm charts through the `HelmChart` Custom Resource Definition (`helm.cattle.io/v1`) [manifests/traefik.yaml:2-3](). K3s embeds a Helm chart controller that automatically deploys and manages Helm charts as native Kubernetes resources. This system enables K3s to bundle and deploy core services like Traefik using the standard Helm packaging format while maintaining K3s's lightweight operational model.

For information about how the `HelmChart` resources are watched and deployed, see [Manifest Deployment Controller](#4.2). For details on the specific services deployed via Helm charts, see [Core Kubernetes Services](#4.1).

Sources: [manifests/traefik.yaml:1-10]()

## HelmChart CRD Overview

K3s defines a custom resource type `HelmChart` with API version `helm.cattle.io/v1` [manifests/traefik.yaml:2-3]() that represents a Helm chart to be installed in the cluster. When a `HelmChart` resource is created, the embedded Helm controller detects it and performs the corresponding Helm installation or upgrade operation.

### HelmChart Resource Structure

The `HelmChart` CRD supports the following key specifications:

| Field | Description | Example |
|-------|-------------|---------|
| `spec.chart` | URL or path to the chart archive | `https://%{KUBERNETES_API}%/static/charts/traefik-41.4.2+up41.4.0.tgz` [manifests/traefik.yaml:20]() |
| `spec.repo` | Helm repository URL (alternative to chart URL) | `https://charts.example.com` |
| `spec.version` | Chart version to install | `41.4.0` |
| `spec.set` | Key-value pairs for chart values | `global.systemDefaultRegistry: "registry.example.com"` [manifests/traefik.yaml:21-22]() |
| `spec.valuesContent` | Inline YAML values | Multi-line YAML string [manifests/traefik.yaml:23-44]() |
| `spec.targetNamespace` | Namespace for chart installation | `kube-system` [manifests/traefik.yaml:6]() |

Sources: [manifests/traefik.yaml:1-44]()

### Example: Traefik HelmChart

K3s deploys Traefik as two separate `HelmChart` resources [manifests/traefik.yaml:1-20]():

```yaml
apiVersion: helm.cattle.io/v1
kind: HelmChart
metadata:
  name: traefik-crd
  namespace: kube-system
spec:
  forceConflicts: true
  failurePolicy: retry
  chart: https://%{KUBERNETES_API}%/static/charts/traefik-crd-41.4.2+up41.4.0.tgz
---
apiVersion: helm.cattle.io/v1
kind: HelmChart
metadata:
  name: traefik
  namespace: kube-system
spec:
  forceConflicts: true
  failurePolicy: retry
  chart: https://%{KUBERNETES_API}%/static/charts/traefik-41.4.2+up41.4.0.tgz
  set:
    global.systemDefaultRegistry: "%{SYSTEM_DEFAULT_REGISTRY_RAW}%"
  valuesContent: |-
    deployment:
      podAnnotations:
        prometheus.io/port: "8082"
        prometheus.io/scrape: "true"
```

Note the template variable placeholders (e.g., `%{KUBERNETES_API}%`, `%{SYSTEM_DEFAULT_REGISTRY_RAW}%`) which are substituted at runtime by K3s before the manifest is applied.

Sources: [manifests/traefik.yaml:1-44]()

## Chart Download and Packaging

### Build-Time Chart Collection

During the K3s build process, Helm charts are downloaded and bundled into the K3s binary as static assets.

```mermaid
flowchart TD
    ScriptsDownload["scripts/download"]
    ManifestsDir["manifests/ directory"]
    YqExtract["yq extraction"]
    ChartList["Chart file list"]
    DownloadLoop["Download loop"]
    ChartsURL["https://k3s.io/k3s-charts/assets"]
    ChartsDir["build/static/charts/"]
    EmbedProcess["Embedded in k3s binary"]
    
    ScriptsDownload --> ManifestsDir
    ManifestsDir --> YqExtract
    YqExtract --> ChartList
    ChartList --> DownloadLoop
    DownloadLoop --> ChartsURL
    ChartsURL --> ChartsDir
    ChartsDir --> EmbedProcess
    
    ScriptsDownload -.references.-> ChartsURL
```

**Diagram: Chart Download Process During Build**

The download process extracts chart references from manifests and fetches them:

1. **Chart Discovery** - Scans all files in `manifests/` that contain `HelmChart` resources
2. **Chart Name Extraction** - Uses `yq` to parse `.spec.chart` from each `HelmChart` and extracts the basename
3. **Chart Download** - Fetches each chart from `${CHARTS_URL}/${CHART_NAME}/${CHART_FILE}` where `CHARTS_URL=https://k3s.io/k3s-charts/assets`
4. **Storage** - Charts are stored in `build/static/charts/` and later embedded in the K3s binary

Sources: [manifests/traefik.yaml:1-44]()

### Chart URLs and Template Variables

Charts are referenced using templated URLs that are resolved at runtime:

- `%{KUBERNETES_API}%` - Expands to the Kubernetes API server address, allowing charts to be served from K3s's own static asset endpoint (`/static/charts/`)
- `%{SYSTEM_DEFAULT_REGISTRY_RAW}%` - Registry prefix for overriding default image registries

This allows charts to be served directly from the K3s server without external dependencies, supporting airgap installations.

Sources: [manifests/traefik.yaml:10-22]()

## Helm Controller Architecture

```mermaid
graph TB
    APIServer["kube-apiserver"]
    HelmChartCRD["HelmChart CRD helm.cattle.io/v1"]
    PkgControllersChart["pkg/controllers/chart/chart.go"]
    KlipperHelm["rancher/klipper-helm:v0.13.3-build20260727"]
    HelmClient["Helm client library"]
    ChartArchive["Chart archive .tgz"]
    Release["Helm release"]
    K8sResources["Kubernetes resources"]
    
    APIServer --> HelmChartCRD
    HelmChartCRD -.watched by.-> PkgControllersChart
    PkgControllersChart --> KlipperHelm
    KlipperHelm --> HelmClient
    HelmClient --> ChartArchive
    HelmClient --> Release
    Release --> K8sResources
    K8sResources --> APIServer
    
    PkgControllersChart -.reads spec.-> HelmChartCRD
    PkgControllersChart -.updates status.-> HelmChartCRD
```

**Diagram: Helm Chart Processing Architecture**

### Klipper-Helm Controller

K3s uses the `klipper-helm` controller (image: `rancher/klipper-helm:v0.13.3-build20260727`) defined and managed via `pkg/controllers/chart/chart.go` to process `HelmChart` resources. This controller runs as a Job in the cluster and:

1. **Watches** for `HelmChart` resources in the cluster
2. **Fetches** the chart from the specified URL or repository
3. **Renders** the chart templates with provided values
4. **Applies** the rendered Kubernetes resources to the cluster
5. **Updates** the `HelmChart` resource status to reflect installation state

The controller operates similar to how Helm 3 works, creating or updating Helm releases and storing release metadata as Secrets in the same namespace as the release.

Sources: [scripts/airgap/image-list.txt:1](), [updatecli/updatecli.d/klipper-helm-and-controller.yaml:92]()

## Chart Configuration Options

### Value Overrides via spec.set

The `spec.set` field allows individual chart values to be overridden using a key-value map:

```yaml
spec:
  set:
    global.systemDefaultRegistry: "%{SYSTEM_DEFAULT_REGISTRY_RAW}%"
```

This is equivalent to Helm's `--set` flag.

Sources: [manifests/traefik.yaml:21-22]()

### Value Overrides via spec.valuesContent

For more complex configurations, `spec.valuesContent` accepts a multi-line YAML string:

```yaml
spec:
  valuesContent: |-
    deployment:
      podAnnotations:
        prometheus.io/port: "8082"
        prometheus.io/scrape: "true"
    providers:
      kubernetesIngress:
        publishedService:
          enabled: true
    priorityClassName: "system-cluster-critical"
```

This is equivalent to Helm's `-f values.yaml` flag.

Sources: [manifests/traefik.yaml:23-44]()

### Precedence Order

When both `spec.set` and `spec.valuesContent` are provided:
1. Chart default values are applied first
2. `spec.valuesContent` overrides defaults
3. `spec.set` overrides both defaults and `valuesContent`

This follows Helm's standard value precedence.

Sources: [manifests/traefik.yaml:21-44]()

## Runtime Behavior

```mermaid
sequenceDiagram
    participant MS as Manifest Controller
    participant API as kube-apiserver
    participant KH as klipper-helm Job
    participant Helm as Helm Library
    participant K8s as Kubernetes Resources
    
    MS->>API: Apply HelmChart resource
    API->>API: Store HelmChart in etcd
    API-->>KH: Watch notification
    KH->>KH: Parse spec.chart URL
    KH->>API: Fetch chart from /static/charts/
    API-->>KH: Chart archive (.tgz)
    
    KH->>Helm: helm.Install() or helm.Upgrade()
    Helm->>Helm: Render templates with values
    Helm->>API: Apply rendered resources
    API->>K8s: Create/Update resources
    K8s-->>API: Resources created
    
    API-->>Helm: Success
    Helm-->>KH: Release created
    KH->>API: Update HelmChart status
    
    Note over KH,API: Job completes successfully
```

**Diagram: HelmChart Resource Processing Flow**

### Deployment Lifecycle

1. **Detection** - The Manifest Controller watches manifest files and detects `HelmChart` resources
2. **Application** - `HelmChart` resources are applied to the API server
3. **Controller Activation** - klipper-helm detects the new `HelmChart` via its watch
4. **Chart Retrieval** - The controller fetches the chart archive from the specified URL
5. **Template Rendering** - Helm renders the chart templates using provided values
6. **Resource Application** - Rendered Kubernetes resources are applied to the cluster
7. **Status Update** - The `HelmChart` resource status is updated to reflect installation state

Sources: [manifests/traefik.yaml:1-44]()

### Error Handling

If chart installation fails:
- The klipper-helm Job logs the error
- The `HelmChart` resource status reflects the failure
- The Job may be retried based on Kubernetes Job retry policy (`failurePolicy: retry`) [manifests/traefik.yaml:9]()
- Users can examine Job logs for troubleshooting

Sources: [manifests/traefik.yaml:9]()

### Upgrades and Rollbacks

When a `HelmChart` resource is modified:
- klipper-helm detects the change
- Performs a Helm upgrade operation
- Helm's three-way strategic merge is applied
- Previous release is preserved for rollback capability

Sources: [manifests/traefik.yaml:1-44]()

## Integration with K3s Services

### Static Chart Hosting

K3s serves chart archives from its API server at the `/static/charts/` endpoint. This is populated from the charts embedded during the build process in `build/static/charts/`.

The template variable `%{KUBERNETES_API}%` in chart URLs is expanded to the API server address, creating URLs like:
```
https://10.43.0.1:6443/static/charts/traefik-41.4.2+up41.4.0.tgz
```

This eliminates external dependencies and supports airgap installations where external chart repositories are unavailable.

Sources: [manifests/traefik.yaml:10]()

### Airgap Support

For airgap installations, the klipper-helm controller image (`docker.io/rancher/klipper-helm:v0.13.3-build20260727`) is included in the airgap image archive `scripts/airgap/image-list.txt`. The image is pre-pulled on agent nodes as part of the airgap setup, ensuring the controller can run without internet access.

Sources: [scripts/airgap/image-list.txt:1]()

### Registry Configuration

The `%{SYSTEM_DEFAULT_REGISTRY_RAW}%` template variable allows operators to override the default container registry for all images in Helm charts (such as `rancher/mirrored-library-traefik`) [manifests/traefik.yaml:22,34](). This is set via the `--system-default-registry` flag on K3s server startup and enables:

- Use of private registries
- Compliance with corporate image policies
- Airgap installations with local registries

Sources: [manifests/traefik.yaml:22,34]()

## Comparison with Standard Services

K3s deploys some core services using `HelmChart` resources (Traefik) while others use standard Kubernetes manifests:

| Service | Deployment Method | Manifest Location |
|---------|------------------|-------------------|
| Traefik | HelmChart CRD | [manifests/traefik.yaml:1-44]() |
| CoreDNS | Standard manifest | [manifests/coredns.yaml:1-224]() |
| Metrics Server | Standard manifest | [manifests/metrics-server/metrics-server-deployment.yaml:1-89]() |
| Local Path Provisioner | Standard manifest | [manifests/local-storage.yaml:1-133]() |

Services deployed via `HelmChart` benefit from:
- Chart version management
- Standardized upgrade process
- Community chart compatibility
- Template-based configuration

Services deployed via standard manifests are:
- Simpler to customize
- Faster to deploy (no Helm overhead)
- More transparent (no template rendering)

Sources: [manifests/traefik.yaml:1-44](), [manifests/coredns.yaml:1-224](), [manifests/local-storage.yaml:1-133](), [manifests/metrics-server/metrics-server-deployment.yaml:1-89]()

---

# Page: Cloud Provider Integration

# Cloud Provider Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [manifests/ccm.yaml](manifests/ccm.yaml)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/authenticator/hash/hash.go](pkg/authenticator/hash/hash.go)
- [pkg/authenticator/hash/scrypt.go](pkg/authenticator/hash/scrypt.go)
- [pkg/authenticator/hash/scrypt_test.go](pkg/authenticator/hash/scrypt_test.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/daemons/control/proxy/proxy.go](pkg/daemons/control/proxy/proxy.go)
- [pkg/nodeconfig/nodeconfig.go](pkg/nodeconfig/nodeconfig.go)
- [pkg/nodeconfig/nodeconfig_test.go](pkg/nodeconfig/nodeconfig_test.go)
- [pkg/passwd/passwd.go](pkg/passwd/passwd.go)
- [pkg/util/net.go](pkg/util/net.go)

</details>



## Purpose and Scope

This document details K3s's built-in cloud provider implementation located in `pkg/cloudprovider/`. K3s provides a lightweight, infrastructure-agnostic cloud provider module that satisfies Kubernetes cloud provider interface requirements without relying on external cloud APIs. It encompasses three core subsystems:
1. **Cloud Controller Manager (CCM) Integration**: Lifecycle management and registration of the K3s cloud provider plugin (`pkg/cloudprovider/cloudprovider.go`).
2. **Node Metadata Management**: Implementation of `cloudprovider.InstancesV2` to supply node topology, IP addresses, and identifiers from Kubernetes node annotations and labels (`pkg/cloudprovider/instances.go`).
3. **ServiceLB (`klipper-lb`)**: An embedded load-balancer controller that deploys `rancher/klipper-lb` DaemonSets to implement `LoadBalancer` type services cluster-wide (`pkg/cloudprovider/servicelb.go`).

---

## 1. Cloud Provider Initialization & CCM Architecture

K3s registers its cloud provider implementation during initialization, hooking into Kubernetes's cloud provider subsystem under the program name (`k3s`). 

### Initialization Flow

```mermaid
graph TB
    subgraph "Initialization [pkg/cloudprovider/cloudprovider.go]"
        Init["init()<br/>RegisterCloudProvider()"] --> Factory["Factory Reader<br/>Parses JSON Config"]
        Factory --> InterfaceCheck["Verify LBEnabled / NodeEnabled"]
    end
    
    subgraph "Controller Runtime [pkg/cloudprovider/cloudprovider.go]"
        InterfaceCheck --> InitializeMethod["Initialize(clientBuilder, stop)"]
        InitializeMethod --> BuildClient["Build kubernetes.Interface"]
        BuildClient --> CheckLB{"LBEnabled?"}
        CheckLB -->|Yes| SetupWrangler["Setup Wrangler Factories<br/>Core, Apps, Discovery"]
        CheckLB -->|No| DeleteDaemonSets["deleteAllDaemonsets()"]
        SetupWrangler --> RegisterHandlers["k3s.Register()<br/>Watch Nodes, Pods, EndpointSlices"]
    end

    Sources: [pkg/cloudprovider/cloudprovider.go:56-124]()
```

The `Config` struct unmarshals external options (such as load balancer enabled flags, images, and priorities), while the `k3s` struct implements `cloudprovider.Interface` [pkg/cloudprovider/cloudprovider.go:29-54](). RBAC permissions and ClusterRoles for the `k3s-cloud-controller-manager` are defined in `manifests/ccm.yaml` [manifests/ccm.yaml:1-118]().

Sources: [pkg/cloudprovider/cloudprovider.go:29-124](), [manifests/ccm.yaml:1-118]()

---

## 2. Node Metadata (`InstancesV2`)

The K3s cloud provider implements `cloudprovider.InstancesV2` via `pkg/cloudprovider/instances.go`. Instead of querying external cloud metadata services, it extracts instance metadata directly from node object annotations and labels.

### Metadata Extraction Architecture

```mermaid
graph TB
    subgraph "Kubernetes API Server"
        NodeObj["corev1.Node<br/>Spec, Annotations, Labels"]
    end

    subgraph "InstancesV2 Implementation [pkg/cloudprovider/instances.go]"
        InstanceMetadata["InstanceMetadata(ctx, node)"]
        InstanceExists["InstanceExists(ctx, node)<br/>Returns: true, nil"]
        InstanceShutdown["InstanceShutdown(ctx, node)<br/>Returns: false, nil"]
    end

    subgraph "Extracted Metadata fields"
        ProvID["ProviderID<br/>k3s://node-name"]
        InstType["InstanceType<br/>Label: node.kubernetes.io/instance-type"]
        Topology["Region & Zone<br/>Labels: topology.kubernetes.io/*"]
        Addresses["NodeAddresses<br/>Internal/External IP & DNS"]
    end

    NodeObj --> InstanceMetadata
    InstanceMetadata --> ProvID
    InstanceMetadata --> InstType
    InstanceMetadata --> Topology
    InstanceMetadata --> Addresses

    Sources: [pkg/cloudprovider/instances.go:25-108]()
```

### Precedence and Address Resolution
Node addresses are parsed following strict precedence rules where annotations take precedence over labels:
- **Internal IP**: Read from annotation `k3s.io/internal-ip` or fallback to label `k3s.io/internal-ip` [pkg/cloudprovider/instances.go:64-73]().
- **External IP**: Read from annotation or label `k3s.io/external-ip` [pkg/cloudprovider/instances.go:75-82]().
- **DNS Names**: Parsed from `k3s.io/internal-dns` and `k3s.io/external-dns` annotations [pkg/cloudprovider/instances.go:84-96]().
- **Hostname**: Resolved from `k3s.io/hostname` annotations or labels [pkg/cloudprovider/instances.go:98-105]().

Sources: [pkg/cloudprovider/instances.go:1-108]()

---

## 3. ServiceLB (`klipper-lb`) Load Balancer Controller

When `LBEnabled` is true, K3s runs an embedded service load balancer controller (`ServiceLB`) using the `rancher/klipper-lb` container image. This controller watches cluster services of type `LoadBalancer` and manages corresponding DaemonSets on target nodes.

### Controller Reconciliation Flow

```mermaid
graph TB
    subgraph "Event Sources [pkg/cloudprovider/servicelb.go]"
        NodeChange["nodes.OnChange()<br/>onChangeNode()"]
        PodChange["pods.OnChange()<br/>onChangePod()"]
        EPSChange["endpointslices.OnChange()<br/>onChangeEndpointSlice()"]
    end

    subgraph "Queue & Worker Loop"
        NodeChange --> WorkQueue["workqueue.RateLimitingInterface"]
        PodChange --> WorkQueue
        EPSChange --> WorkQueue
        WorkQueue --> Worker["runWorker() -> processSingleItem()"]
    end

    subgraph "DaemonSet Management"
        Worker --> FilterFamily["filterByIPFamily()"]
        FilterFamily --> PoolAffinity["nodePoolAffinity()"]
        PoolAffinity --> ApplyProcessor["processor.Apply()<br/>rancher/klipper-lb DaemonSet"]
    end

    Sources: [pkg/cloudprovider/servicelb.go:61-213]()
```

### Key Functions and Control Logic

- **`Register`**: Sets up change handlers for `Node`, `Pod`, and `EndpointSlice` controllers using Wrangler framework bindings, ensures the load balancer namespace (`kube-system` by default) and `svclb` service account exist, and starts worker routines [pkg/cloudprovider/servicelb.go:61-81]().
- **`onChangeNode`**: Detects node labeling changes (such as `svccontroller.k3s.cattle.io/enablelb` or `svccontroller.k3s.cattle.io/lbpool`) and triggers DaemonSet updates [pkg/cloudprovider/servicelb.go:146-159]().
- **`filterByIPFamily`**: Filters allocated load balancer IP addresses according to the service's requested `IPFamilies` (`IPv4Protocol`, `IPv6Protocol`, or dual-stack) [pkg/cloudprovider/servicelb_test.go:20-96]().
- **`nodePoolAffinity`**: Constructs node affinity rules allowing load balancer pods to target specific node pools via labels like `svccontroller.k3s.cattle.io/lbpool` [pkg/cloudprovider/servicelb_test.go:117-162]().
- **`generateName`**: Deterministically generates unique DaemonSet names (`svclb-<service-name>-<uid-prefix>`) conforming to Kubernetes naming constraints [pkg/cloudprovider/servicelb_test.go:164-209]().

Sources: [pkg/cloudprovider/servicelb.go:1-805](), [pkg/cloudprovider/servicelb_test.go:1-209]()

---

# Page: Embedded Registry Mirror (Spegel)

# Embedded Registry Mirror (Spegel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/https/https.go](pkg/agent/https/https.go)
- [pkg/etcd/snapshotmetrics/snapshotmetrics.go](pkg/etcd/snapshotmetrics/snapshotmetrics.go)
- [pkg/metrics/metrics.go](pkg/metrics/metrics.go)
- [pkg/profile/profile.go](pkg/profile/profile.go)
- [pkg/server/auth/auth.go](pkg/server/auth/auth.go)
- [pkg/server/handlers/router.go](pkg/server/handlers/router.go)
- [pkg/spegel/bootstrap.go](pkg/spegel/bootstrap.go)
- [pkg/spegel/spegel.go](pkg/spegel/spegel.go)
- [pkg/spegel/store.go](pkg/spegel/store.go)

</details>



The embedded registry mirror subsystem in K3s integrates [Spegel](https://github.com/spegel-org/spegel) to provide a decentralized, distributed OCI registry mirror. It allows nodes in a K3s cluster to discover and pull container images directly from each other using libp2p for peer-to-peer routing and local containerd instances as the underlying content store.

Sources: `[pkg/spegel/spegel.go:1-51]`, `[pkg/spegel/spegel.go:70-100]()`

---

## 1. Core Architecture and Initialization

The distributed registry is configured via the `Config` structure in `pkg/spegel/spegel.go`, which manages TLS certificates, registry ports, pre-shared keys (`PSK`), and the routing subsystem `[pkg/spegel/spegel.go:70-100]()`. 

The primary entry point to launch the distributed registry mirror service is `Config.Start()`. This method validates configured registry mirrors, sets up loggers, establishes an OCI client with mutual TLS options, and instantiates a deferred containerd OCI store `[pkg/spegel/spegel.go:116-205]()`.

### Deferred OCI Store Implementation
Because the containerd socket may not be immediately available when K3s initializes, Spegel utilizes a `DeferredStore` implementation (`deferredStore`). This wrapper delays connection to the containerd backend until `Start()` is explicitly invoked, returning `errStoreNotStarted` for all OCI operations prior to initialization `[pkg/spegel/store.go:13-100]()`.

```mermaid
graph TD
    StartCmd["Config.Start()"] --> CheckReg["Check NodeConfig.AgentConfig.Registry.Mirrors"]
    CheckReg --> InitClient["oci.NewClient()"]
    InitClient --> InitStore["NewDeferredContainerd()"]
    InitStore --> DeferredWrap["deferredStore.Start()"]
    DeferredWrap --> ContainerdBackend["oci.NewContainerd()"]

    sub-graph-code["Code Entities"]
    StartCmd -.-> C1["pkg/spegel/spegel.go:116"]
    InitClient -.-> C2["pkg/spegel/spegel.go:182"]
    InitStore -.-> C3["pkg/spegel/store.go:103"]
    ContainerdBackend -.-> C4["pkg/spegel/store.go:106"]
```
*Diagram 1: Component lifecycle mapping for Spegel initialization and deferred OCI store creation.*

Sources: `[pkg/spegel/spegel.go:116-205]`, `[pkg/spegel/store.go:13-109]()`

---

## 2. Bootstrap and Peer Discovery Mechanics

Spegel relies on concrete implementations of the `routing.Bootstrapper` interface to discover peer nodes in the P2P network. K3s provides specialized bootstrappers for different node roles.

### Bootstrapper Types
* **`selfBootstrapper`**: A stub bootstrapper that returns only its own local peer identifier `[pkg/spegel/bootstrap.go:34-53]()`.
* **`notSelfBootstrapper`**: Wraps another bootstrapper to filter out responses containing only the local node, preventing the router from entering a "Ready" state prematurely `[pkg/spegel/bootstrap.go:55-81]()`.
* **`agentBootstrapper`**: Runs on agent nodes. It validates join tokens via `clientaccess.ParseAndValidateToken`, updates the local Kubernetes `Node` object with P2P address annotations and labels via client patches, and polls the server's `/v1-k3s/p2p` endpoint to discover peers `[pkg/spegel/bootstrap.go:83-175]()`.
* **`serverBootstrapper`**: Runs on server nodes. It queries the local Kubernetes node cache using a label selector (`p2p.k3s.cattle.io/enabled=true`) to discover healthy peer nodes `[pkg/spegel/bootstrap.go:177-218]()`.

### Node Annotations and Labels
Agent nodes automatically annotate and label their Kubernetes node resource to publish their P2P reachability:
* `P2pAddressAnnotation` (`p2p.k3s.cattle.io/node-address`) `[pkg/spegel/spegel.go:54]()`
* `P2pMulAddrAnnotation` (`p2p.k3s.cattle.io/node-addresses`) `[pkg/spegel/spegel.go:55]()`
* `P2pEnabledLabel` (`p2p.k3s.cattle.io/enabled`) `[pkg/spegel/spegel.go:56]()`

```mermaid
graph TD
    AgentStart["agentBootstrapper.Run()"] --> ValidateToken["clientaccess.ParseAndValidateToken()"]
    ValidateToken --> KubeClient["util.GetClientSet()"]
    KubeClient --> PatchLoop["wait.PollUntilContextCancel()"]
    PatchLoop --> NodePatch["patcher.Patch()"]
    NodePatch --> AnnotateNode["Set P2pEnabledLabel & P2pMulAddrAnnotation"]

    ServerQuery["serverBootstrapper.Get()"] --> CacheCheck["controlConfig.Runtime.Core.Core().V1().Node()"]
    CacheCheck --> ListNodes["Cache.List(labelSelector)"]
    ListNodes --> FilterPeers["Filter Ready Nodes & Exclude Self"]

    sub-graph-code["Code Entities"]
    AgentStart -.-> B1["pkg/spegel/bootstrap.go:103"]
    NodePatch -.-> B2["pkg/spegel/bootstrap.go:137"]
    ServerQuery -.-> B3["pkg/spegel/bootstrap.go:192"]
    ListNodes -.-> B4["pkg/spegel/bootstrap.go:207"]
```
*Diagram 2: Peer discovery and node annotation flow across agent and server bootstrappers.*

Sources: `[pkg/spegel/spegel.go:54-58]`, `[pkg/spegel/bootstrap.go:27-218]()`

---

## 3. HTTPS Endpoints and Authentication Bypass

The Spegel registry mirror API exposes endpoints under `/v2/*` for OCI registry proxying and `/v1-k3s/p2p` for libp2p peer discovery. 

In `pkg/server/auth/auth.go`, delegated authentication and authorization options are configured via `auth.Delegated()`. To allow seamless peer discovery and mirror pulls without triggering strict RBAC SubjectAccessReview checks for every P2P interaction, Spegel paths are explicitly added to `AlwaysAllowPaths`:
* `/v1-k3s/p2p` (libp2p peer discovery)
* `/v2/*` (Spegel registry mirror)

```go
authz.AlwaysAllowPaths = []string{
    "/v1-" + version.Program + "/p2p",
    "/v2/*",
    "/debug/pprof/*",
}
```

Sources: `[pkg/server/auth/auth.go:93-130]()`

---

## 4. Metrics Integration

Spegel registers its internal telemetry and metrics collectors using Prometheus. To ensure that Spegel metrics do not use an isolated registry, `init()` in `pkg/spegel/spegel.go` overrides Spegel's default registerer and gatherer to point to Kubernetes' component-base legacy registry (`legacyregistry`) `[pkg/spegel/spegel.go:109-114]()`.

```go
func init() {
    metrics.DefaultRegisterer = legacyregistry.Registerer()
    metrics.DefaultGatherer = legacyregistry.DefaultGatherer
}
```

Sources: `[pkg/spegel/spegel.go:109-114]`, `[pkg/metrics/metrics.go:18-26]()`

---

# Page: Build System & Infrastructure

# Build System & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [.github/workflows/airgap.yaml](.github/workflows/airgap.yaml)
- [.github/workflows/build-k3s.yaml](.github/workflows/build-k3s.yaml)
- [.github/workflows/e2e.yaml](.github/workflows/e2e.yaml)
- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/nightly-install.yaml](.github/workflows/nightly-install.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unitcoverage.yaml](.github/workflows/unitcoverage.yaml)
- [.github/workflows/updatecli.yaml](.github/workflows/updatecli.yaml)
- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [scripts/build](scripts/build)
- [scripts/download](scripts/download)
- [scripts/package-cli](scripts/package-cli)
- [scripts/validate](scripts/validate)
- [scripts/version.sh](scripts/version.sh)

</details>



The build system and infrastructure of K3s are designed to manage complex upstream dependencies, perform cross-platform compilation, assemble a unified multicall binary, and automate testing and release orchestration via continuous integration pipelines. 

For detailed information, refer to the child pages covering [Dependency Architecture](#5.1), [Build Process & Binary Generation](#5.2), [Multicall Binary Architecture](#5.3), [CI/CD Pipeline](#5.4), and [Security Scanning & Validation](#5.5).

```mermaid
flowchart TD
    subgraph "Codebase & Configuration"
        GoMod["go.mod"]
        VersionSh["scripts/version.sh"]
        BuildScript["scripts/build"]
        DownloadScript["scripts/download"]
    end

    subgraph "Build & CI Infrastructure"
        BuildWorkflow[".github/workflows/build-k3s.yaml"]
        ReleaseWorkflow[".github/workflows/release.yml"]
        E2EWorkflow[".github/workflows/e2e.yaml"]
    end

    GoMod --> BuildScript
    VersionSh --> BuildScript
    DownloadScript --> BuildScript
    BuildScript --> BuildWorkflow
    BuildWorkflow --> ReleaseWorkflow
    BuildWorkflow --> E2EWorkflow
```
Sources: [go.mod:1-78](), [scripts/version.sh:1-15](), [scripts/build:1-180](), [.github/workflows/build-k3s.yaml:1-35]()

---

## 5.1 Dependency Architecture

K3s relies on an extensive set of upstream Kubernetes components, container runtimes, and networking layers. Because K3s modifies several upstream projects to ensure lightweight operation and embedded database support (such as `kine` or custom `etcd` configurations), it uses explicit Go module replacement directives and fork mappings.

For deep technical details on Go module replacements, k3s forks of upstream projects, version synchronization, and `updatecli` automation, see [Dependency Architecture](#5.1).

Sources: [go.mod:5-78](), [scripts/version.sh:8-60]()

---

## 5.2 Build Process & Binary Generation

The compilation pipeline is driven by shell scripts that download required third-party archives, resolve toolchain configurations, and inject build-time version metadata. The primary build sequence fetches assets via `[scripts/download:1-48]()`, computes platform-specific dependencies, and invokes `[scripts/build:1-180]()` with specific `LDFLAGS` and compilation tags (`[scripts/build:64-105]()`).

For a comprehensive explanation of `scripts/build`, `scripts/download`, version injection logic, and build-time artifact generation, see [Build Process & Binary Generation](#5.2).

Sources: [scripts/build:1-180](), [scripts/download:1-48](), [scripts/version.sh:84-93]()

---

## 5.3 Multicall Binary Architecture

To maintain a minimal footprint and simplify distribution, K3s packages control plane components, runtimes, and administrative utilities into a single executable using a multicall binary design. At runtime, the binary inspects its invocation name or symlinks (such as `kubectl`, `crictl`, `ctr`, or `k3s-server`) to dispatch execution to the appropriate subsystem.

For detailed documentation on the symlink system, `reexec` mechanisms, binary extraction routines, and multicall dispatch logic, see [Multicall Binary Architecture](#5.3).

Sources: [scripts/build:115-127](), [scripts/build:179-181]()

---

## 5.4 CI/CD Pipeline

Continuous integration and delivery are managed through GitHub Actions workflows that coordinate test matrices, parallel multi-architecture builds, artifact caching, and automated release publishing. Reusable workflows such as `[.github/workflows/build-k3s.yaml:1-35]()` handle containerized compilation across platforms, while release orchestration workflows (`[.github/workflows/release.yml:1-35]()`) push multi-arch images and assets to container registries.

For more information on GitHub Actions workflows, test matrices, parallel builds, and release automation, see [CI/CD Pipeline](#5.4).

Sources: [.github/workflows/build-k3s.yaml:1-35](), [.github/workflows/release.yml:1-35](), [.github/workflows/e2e.yaml:1-55]()

---

## 5.5 Security Scanning & Validation

K3s implements rigorous security checks and validation pipelines to prevent vulnerabilities and enforce code quality. These include automated container and binary vulnerability checks using Trivy, binary size constraints, OSSF Scorecard tracking, CodeQL analysis, `govulncheck`, and linting rules enforced across pull requests.

To learn more about the Trivy scanning workflow, binary size constraints, OSSF Scorecard integration, CodeQL, and lint validation, see [Security Scanning & Validation](#5.5).

Sources: [.github/workflows/unitcoverage.yaml:1-82](), [.github/workflows/e2e.yaml:1-55]()

---

# Page: Dependency Architecture

# Dependency Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/updatecli_k8s.yaml](.github/workflows/updatecli_k8s.yaml)
- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [updatecli/manual.d/k3s-io-kubernetes.yaml](updatecli/manual.d/k3s-io-kubernetes.yaml)
- [updatecli/scripts/bump-staging-deps.sh](updatecli/scripts/bump-staging-deps.sh)
- [updatecli/scripts/check-staging-tags-ready.sh](updatecli/scripts/check-staging-tags-ready.sh)
- [updatecli/updatecli.d/coredns.yaml](updatecli/updatecli.d/coredns.yaml)
- [updatecli/updatecli.d/golang-alpine.yaml](updatecli/updatecli.d/golang-alpine.yaml)
- [updatecli/updatecli.d/klipper-helm-and-controller.yaml](updatecli/updatecli.d/klipper-helm-and-controller.yaml)
- [updatecli/updatecli.d/klipper-lb.yaml](updatecli/updatecli.d/klipper-lb.yaml)
- [updatecli/updatecli.d/local-path-provisioner.yaml](updatecli/updatecli.d/local-path-provisioner.yaml)
- [updatecli/updatecli.d/updatek3sroot.yaml](updatecli/updatecli.d/updatek3sroot.yaml)
- [updatecli/values.yaml](updatecli/values.yaml)

</details>



## Purpose and Scope

This document describes K3s's dependency management strategy, including its fork-based approach for critical components, Go module replacement directives, version synchronization mechanisms, and automation workflows using Updatecli. It covers how K3s manages its relationship with upstream Kubernetes, etcd, containerd, and other core dependencies defined in `go.mod` [go.mod:1-551]() and managed through automation configurations under `updatecli/` [updatecli/values.yaml:1-27]().

For information about the actual build process that compiles these dependencies, see [Build Process & Binary Generation](#5.2). For details on how dependency versions are validated in CI, see [CI/CD Pipeline](#5.4).

Sources: [go.mod:1-551](), [updatecli/values.yaml:1-27]()

## Dependency Management Strategy

K3s employs a **fork-first dependency strategy** for its most critical components. Rather than consuming upstream Kubernetes, etcd, and containerd directly, K3s maintains its own forks with targeted patches applied. This approach provides:

- **Stability control**: Ability to freeze on specific upstream commits and backport fixes independently.
- **Patch integration**: K3s-specific modifications without waiting for upstream acceptance.
- **Version coordination**: Synchronized release cycles across all forked components via automated tooling.
- **Reduced bloat**: Removal of cloud provider code and other unused components from core infrastructure.

All dependency relationships are declared in `go.mod` [go.mod:5-78]() using Go module `replace` directives, which override default module resolution to point at K3s-maintained forks.

Sources: [go.mod:5-78]()

## Fork Naming Convention and Versioning

### Version Pattern

All K3s forks follow a consistent versioning scheme: `<upstream-version>-k3s<patch-number>`

```
Examples:
- k8s.io/kubernetes v1.37.0-k3s1
- go.etcd.io/etcd/server/v3 v3.7.1-k3s1  
- github.com/containerd/containerd/v2 v2.3.4-k3s1
```

This pattern preserves upstream version semantics while indicating K3s-specific patch levels. The `-k3s<N>` suffix increments when K3s applies additional patches on top of the upstream base version.

### Fork Repository Structure

```mermaid
graph LR
    Upstream["UpstreamProject<br/>(kubernetes/kubernetes)"]
    Fork["K3sForkRepository<br/>(github.com/k3s-io/kubernetes)"]
    GoMod["GoModReplaceDirective<br/>(go.mod)"]
    BuildTarget["K3sBuildSystem<br/>(scripts/build)"]
    
    Upstream -->|"periodic sync"| Fork
    Fork -->|"referenced by"| GoMod
    GoMod -->|"resolved during"| BuildTarget
    
    Fork -.->|"version: v1.37.0-k3s1"| GoMod
```

Sources: [go.mod:67-76]()

## Kubernetes Dependency Architecture

### Staging Repository Replacements

Kubernetes uses a **staging repository pattern** where core components are developed in subdirectories (`staging/src/k8s.io/*`) but published as separate modules. K3s replaces all staging repositories to maintain consistency with its main Kubernetes fork `github.com/k3s-io/kubernetes` [go.mod:38-75]().

```mermaid
graph TB
    subgraph "UpstreamKubernetes"
        KubeMain["kubernetes/kubernetes"]
        StagingAPI["staging/src/k8s.io/api"]
        StagingClient["staging/src/k8s.io/client-go"]
    end
    
    subgraph "K3sFork"
        K3sKube["github.com/k3s-io/kubernetes<br/>v1.37.0-k3s1"]
        K3sAPI["staging/src/k8s.io/api"]
        K3sClient["staging/src/k8s.io/client-go"]
    end
    
    subgraph "GoModReplacements"
        ReplaceKube["k8s.io/kubernetes => github.com/k3s-io/kubernetes"]
        ReplaceAPI["k8s.io/api => github.com/k3s-io/kubernetes/staging/src/k8s.io/api"]
        ReplaceClient["k8s.io/client-go => github.com/k3s-io/kubernetes/staging/src/k8s.io/client-go"]
    end
    
    KubeMain -.->|"synced"| K3sKube
    StagingAPI -.->|"mirrored"| K3sAPI
    StagingClient -.->|"mirrored"| K3sClient
    
    K3sKube --> ReplaceKube
    K3sAPI --> ReplaceAPI
    K3sClient --> ReplaceClient
```

The complete list of Kubernetes-related replacements in `go.mod` includes:

| Module | Fork Repository | Version |
|--------|----------------|---------|
| `k8s.io/kubernetes` | `github.com/k3s-io/kubernetes` | `v1.37.0-k3s1` [go.mod:67]() |
| `k8s.io/api` | `github.com/k3s-io/kubernetes/staging/src/k8s.io/api` | `v1.37.0-k3s1` [go.mod:38]() |
| `k8s.io/apimachinery` | `github.com/k3s-io/kubernetes/staging/src/k8s.io/apimachinery` | `v1.37.0-k3s1` [go.mod:40]() |
| `k8s.io/client-go` | `github.com/k3s-io/kubernetes/staging/src/k8s.io/client-go` | `v1.37.0-k3s1` [go.mod:43]() |
| `k8s.io/kubelet` | `github.com/k3s-io/kubernetes/staging/src/k8s.io/kubelet` | `v1.37.0-k3s1` [go.mod:66]() |

Sources: [go.mod:38-75]()

### Special Kubernetes Component Replacements

Beyond the main Kubernetes fork, K3s replaces specialized logging and client-tooling libraries:

```go
// Logging library used throughout Kubernetes
k8s.io/klog/v2 => github.com/k3s-io/klog/v2 v2.140.0-k3s1

// CRI tooling
sigs.k8s.io/cri-tools => github.com/k3s-io/cri-tools v1.37.0-k3s1
```

Sources: [go.mod:58](), [go.mod:76]()

## Core Component Forks

### etcd Fork Architecture

K3s maintains a fork of etcd and all its submodules (`github.com/k3s-io/etcd`) to enforce version synchronization and cluster stability [go.mod:26-31]().

```mermaid
graph TB
    subgraph "UpstreamEtcd"
        ETCDMain["go.etcd.io/etcd/server/v3"]
        ETCDClient["go.etcd.io/etcd/client/v3"]
        ETCDAPI["go.etcd.io/etcd/api/v3"]
    end
    
    subgraph "K3sEtcdFork"
        K3sETCDServer["github.com/k3s-io/etcd/server/v3<br/>v3.7.1-k3s1"]
        K3sETCDClient["github.com/k3s-io/etcd/client/v3<br/>v3.7.1-k3s1"]
        K3sETCDAPI["github.com/k3s-io/etcd/api/v3<br/>v3.7.1-k3s1"]
    end
    
    ETCDMain -.-> K3sETCDServer
    ETCDClient -.-> K3sETCDClient
    ETCDAPI -.-> K3sETCDAPI
```

Sources: [go.mod:26-31]()

### Containerd Fork Architecture

K3s uses a forked distribution of containerd v2 (`github.com/k3s-io/containerd/v2`) alongside related snapshotters and APIs [go.mod:10-12]().

```go
// Main containerd library replacement
github.com/containerd/containerd/v2 => github.com/k3s-io/containerd/v2 v2.3.4-k3s1

// Associated snapshotter and peer mirrors
github.com/spegel-org/spegel => github.com/k3s-io/spegel v0.7.2-k3s1
```

Sources: [go.mod:10-12](), [go.mod:22]()

## Go Module Resolution Flow

When K3s compiles, Go resolves dependencies using standard module logic overridden by the `replace` block in `go.mod` [go.mod:5-78]().

```mermaid
graph TD
    GoBuild["GoBuildCommand"] --> ReadMod["ReadGoModFile"]
    ReadMod --> CheckReplace{"HasReplaceDirective?"}
    CheckReplace -->|"Yes"| UseFork["FetchK3sFork<br/>(github.com/k3s-io/*)"]
    CheckReplace -->|"No"| UseUpstream["FetchUpstreamModule"]
    UseFork --> Compile["CompileArtifacts"]
    UseUpstream --> Compile
```

Sources: [go.mod:5-78]()

## Dependency Update Automation (Updatecli)

K3s automates tracking and bumping dependencies using **Updatecli** pipelines defined under `updatecli/updatecli.d/` and run via GitHub Actions workflows [updatecli/updatecli.d/golang-alpine.yaml:1-80](), [.github/workflows/updatecli_k8s.yaml:1-43]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        UpdateWorkflow[".github/workflows/updatecli_k8s.yaml"]
        AlpineConfig["updatecli/updatecli.d/golang-alpine.yaml"]
        KlipperConfig["updatecli/updatecli.d/klipper-lb.yaml"]
        ValuesFile["updatecli/values.yaml"]
    end
    
    subgraph "ExternalSources"
        DockerHub["DockerHubRegistries"]
        GitHubReleases["GitHubReleases"]
    end
    
    GitHubReleases -->|"monitored by"| AlpineConfig
    DockerHub -->|"checked by"| KlipperConfig
    UpdateWorkflow -->|"executes"| AlpineConfig
    ValuesFile -->|"provides parameters to"| KlipperConfig
```

Key Updatecli integrations:
- **Golang & Alpine Version Sync**: Automatically tracks Alpine and Go releases to update `Dockerfile.test` and `Dockerfile.manifest` [updatecli/updatecli.d/golang-alpine.yaml:70-80]().
- **Klipper Helm & Controller**: Bumps controller references and validates images in airgap manifests [updatecli/updatecli.d/klipper-helm-and-controller.yaml:72-115]().
- **Klipper LB**: Updates `pkg/cloudprovider/servicelb.go` and image lists when new Klipper LB versions are released [updatecli/updatecli.d/klipper-lb.yaml:61-72]().

Sources: [updatecli/updatecli.d/golang-alpine.yaml:1-80](), [.github/workflows/updatecli_k8s.yaml:1-43](), [updatecli/updatecli.d/klipper-lb.yaml:61-72]()

## Vendor Directory Management

K3s tracks exact dependency states to allow deterministic builds without internet access. Module metadata and checksums are validated via `go.sum` [go.sum:1-458]() and synchronized with container base images defined in `Dockerfile.test` [Dockerfile.test:1-14]().

Sources: [go.sum:1-458](), [Dockerfile.test:1-14]()

---

# Page: Build Process & Binary Generation

# Build Process & Binary Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [BUILDING.md](BUILDING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [package/Dockerfile](package/Dockerfile)
- [scripts/build](scripts/build)
- [scripts/download](scripts/download)
- [scripts/git_version.sh](scripts/git_version.sh)
- [scripts/image_scan.sh](scripts/image_scan.sh)
- [scripts/package-cli](scripts/package-cli)
- [scripts/package-image](scripts/package-image)
- [scripts/validate](scripts/validate)
- [scripts/version.sh](scripts/version.sh)

</details>



This document covers the K3s build system architecture, dependency resolution, version injection, build-time asset preparation, binary compilation, and zstandard archive packaging. The K3s build infrastructure relies on containerized multi-stage Docker builds via Buildx, replacing older Dapper workflows to provide fully reproducible cross-platform binary generation.

For information about dependency management and Go module replacements, see page 5.1. For CI/CD pipelines, see page 5.4.

## Build Environment & Docker Buildx Architecture

The build process is orchestrated through the `Makefile` and executed within containerized environments defined in `Dockerfile`. Docker Buildx handles multi-architecture compilation using `tonistiigi/xx` cross-compilation helpers for Alpine-based toolchains [Dockerfile:1-35]().

The build pipeline separates concerns into distinct target stages within `Dockerfile`:
- `infra`: Sets up base Go toolchain, cross-compilers (`gcc`, `musl-dev`, `mingw-w64-gcc`, `xx-apk`), and essential build dependencies [Dockerfile:6-34]().
- `manifests`: Downloads required upstream source trees and Helm assets using `./scripts/download` [Dockerfile:41-58]().
- `validate`: Runs static validation, linting, and go module verifications via `./scripts/validate` [Dockerfile:60-66]().
- `build`: Compiles the multicall `k3s` binary, CNI plugins, containerd components, and runc using `./scripts/build` and packages CLI tools via `./scripts/package-cli` [Dockerfile:69-84]().
- `result` / `multiarch-result`: Extracts compiled binaries, build outputs, and data tarballs back to the host filesystem [Dockerfile:86-99]().

```mermaid
graph TB
    subgraph "Host Environment"
        MAKE["make binary / make multiarch-binary"]
        DOCKER["docker buildx build"]
    end

    subgraph "Docker Buildx Stages [Dockerfile]"
        INFRA["infra stage<br/>golang:1.26.7-alpine<br/>tonistiigi/xx cross-compilers"]
        MANIFESTS["manifests stage<br/>scripts/download"]
        VALIDATE["validate stage<br/>scripts/validate"]
        BUILD_STAGE["build stage<br/>scripts/build<br/>scripts/package-cli"]
        RESULT["result stage<br/>Extracts dist/ & bin/"]
    end

    subgraph "Outputs"
        DIST["dist/artifacts/k3s"]
        BIN["bin/k3s-agent, bin/kubectl, etc."]
        OUT["build/out/data-${OS}-${ARCH}.tar.zst"]
    end

    MAKE --> DOCKER
    DOCKER --> INFRA
    INFRA --> MANIFESTS
    MANIFESTS --> VALIDATE
    VALIDATE --> BUILD_STAGE
    BUILD_STAGE --> RESULT
    RESULT --> DIST
    RESULT --> BIN
    RESULT --> OUT
```

Sources: [Dockerfile:1-99](), [Makefile:44-71](), [BUILDING.md:5-10]()

---

## Version Resolution & Linker Flag Injection

Version metadata is centrally managed by `scripts/version.sh`, which evaluates Go module dependencies using `go list` and queries git state through `scripts/git_version.sh` [scripts/version.sh:1-15]().

### Version Extraction and Assembly
The script inspects replacement directives and active module versions for core components like containerd (`github.com/containerd/containerd/v2`), Kubernetes (`k8s.io/kubernetes`), runc, flannel, and CRI tools [scripts/version.sh:16-62](). The final version string (`VERSION`) is structured either from `GIT_TAG` or derived dynamically from the Kubernetes upstream version combined with the commit hash and dirty flag [scripts/version.sh:84-92]().

```mermaid
flowchart TD
    GIT["scripts/git_version.sh<br/>COMMIT, TREE_STATE, GIT_TAG"] --> VSH["scripts/version.sh"]
    MOD["go.mod / go list"] --> VSH
    
    subgraph "Version Variables"
        VSH --> V_K8S["VERSION_K8S"]
        VSH --> V_CTRD["VERSION_CONTAINERD"]
        VSH --> V_RUNC["VERSION_RUNC"]
        VSH --> V_VERSION["VERSION = VERSION_K8S + k3s + COMMIT"]
    end

    V_VERSION --> BUILD_SCRIPT["scripts/build"]
    
    subgraph "Linker Flags (-X)"
        BUILD_SCRIPT --> LDFLAG_K3S["pkg/version.Version"]
        BUILD_SCRIPT --> LDFLAG_K8S["k8s.io/client-go/pkg/version.gitVersion"]
        BUILD_SCRIPT --> LDFLAG_CTRD["github.com/containerd/containerd/v2/version.Version"]
    end
```

### Linker Flag Injection (`VERSIONFLAGS`)
The `scripts/build` script compiles these version strings directly into binaries using Go's `-ldflags -X` mechanism [scripts/build:23-58](). This injects metadata into `pkg/version`, client-go, component-base, containerd, runc, and helm-controller packages [scripts/build:23-58]().

Sources: [scripts/version.sh:1-93](), [scripts/build:23-58]()

---

## Dependency Downloading & Asset Preparation

Before code compilation, `scripts/download` populates the `build/` directory structure with required source trees and external assets based on the target operating system [scripts/download:1-48]().

```mermaid
sequenceDiagram
    participant BUILD as "Dockerfile / build stage"
    participant SCRIPT as "scripts/download"
    participant VSH as "scripts/version.sh"
    participant GITHUB as "GitHub Releases / Repos"

    BUILD->>SCRIPT: Execute download flow
    SCRIPT->>VSH: Source version definitions
    
    alt Linux OS Target
        SCRIPT->>GITHUB: Clone opencontainers/runc (VERSION_RUNC)
        SCRIPT->>GITHUB: Download k3s-root-${ARCH}.tar (VERSION_ROOT)
        SCRIPT->>SCRIPT: Verify SHA256 checksum (K3S_ROOT_SHA256)
        SCRIPT->>SCRIPT: Extract k3s-root tarball
    else Windows OS Target
        SCRIPT->>GITHUB: Clone microsoft/hcsshim (VERSION_HCSSHIM)
    end
    
    SCRIPT->>GITHUB: Clone containerd/containerd (VERSION_CONTAINERD)
    SCRIPT->>GITHUB: Download Helm chart assets (k3s-charts/assets)
    SCRIPT->>BUILD: Assets ready in build/src/ and build/static/
```

Key artifact directories populated by `./scripts/download`:
- `build/static/charts/`: Downloaded Helm charts parsed from manifest definitions (`manifests/`) [scripts/download:45-48]().
- `build/src/github.com/opencontainers/runc`: Cloned `runc` source tree for compilation [scripts/download:27]() [scripts/build:195-198]().
- `build/src/github.com/containerd/containerd`: Cloned `containerd` source tree for shim compilation [scripts/download:43]() [scripts/build:187-191]().

Sources: [scripts/download:1-48](), [scripts/build:185-209]()

---

## Binary Compilation & Multicall Orchestration

The core compilation phase is driven by `scripts/build`. It builds the CNI plugins, the primary `k3s` multicall server/agent binary, containerd shims, and `runc` [scripts/build:158-199]().

### Build Targets and Tags
`scripts/build` defines standard build tags (`ctrd`, `netcgo`, `osusergo`, `providerless`, `urfave_cli_no_docs`, `sqlite_omit_load_extension`) along with platform-specific options (e.g., `apparmor`, `seccomp`, `selinux` for Linux) [scripts/build:66-84]().

```mermaid
graph TB
    subgraph "Compilation Steps [scripts/build]"
        CNI["Build CNI Plugins<br/>rancher/plugins & flannel-io/cni-plugin<br/>bin/cni"]
        EMBED["Embed Manifests & Static Assets<br/>cp manifests/* -> pkg/deploy/embed/<br/>cp build/static/* -> pkg/static/embed/"]
        K3S_BUILD["Build Main Server Binary<br/>go build ./cmd/server -> bin/k3s<br/>CGO_ENABLED=1, SQLite options"]
        SYMLINKS["Create Multicall Symlinks<br/>bin/k3s-agent, bin/kubectl, bin/crictl<br/>bin/containerd, bin/ctr"]
        RUNTIME["Build Runtime Components<br/>containerd-shim-runc-v2<br/>runc (via make)"]
    end

    CNI --> EMBED
    EMBED --> K3S_BUILD
    K3S_BUILD --> SYMLINKS
    SYMLINKS --> RUNTIME
```

The build process copies embedded manifests into `pkg/deploy/embed/` and static assets into `pkg/static/embed/` before compiling `bin/k3s` [scripts/build:174-177](). It then establishes symbolic links for all multicall sub-commands (`k3s-agent`, `k3s-server`, `k3s-token`, `k3s-etcd-snapshot`, `k3s-secrets-encrypt`, `k3s-certificate`, `k3s-completion`, `kubectl`, `containerd`, `crictl`, `ctr`) pointing to `bin/k3s` [scripts/build:115-127](), [scripts/build:179-181]().

Sources: [scripts/build:66-182]()

---

## Packaging and Zstandard Data Archives

Once binaries and supporting utilities are compiled under `bin/`, `scripts/package-cli` bundles them into a compressed, reproducible zstandard archive (`data-${OS}-${ARCH}.tar.zst`) [scripts/package-cli:40-63]().

### Reproducible Tarball Generation
To guarantee reproducible builds, `scripts/package-cli` normalizes file order and clamps file timestamps to epoch zero (`@0`) before compression [scripts/package-cli:57-60]().

```mermaid
sequenceDiagram
    participant BUILD as "scripts/package-cli"
    participant BIN as "bin/ directory"
    participant ZSTD as "zstd compressor"
    participant DIST as "dist/artifacts/k3s"

    BUILD->>BIN: Generate SHA256 sums (.sha256sums) and symlink maps (.links)
    BUILD->>BIN: Copy contrib/util/check-config.sh -> bin/check-config
    BUILD->>BIN: tar --sort=name --mtime=@0 -cvf build/out/data-${OS}.tar bin/ etc/
    BUILD->>ZSTD: zstd -T0 -16 --long=25 --rm data-${OS}.tar -> data-${OS}-${ARCH}.tar.zst
    ZSTD->>BUILD: Compute hash and copy to build/data/{HASH}.tar.zst
    
    BUILD->>BUILD: Copy build/data/* -> pkg/data/embed/
    BUILD->>DIST: Compile final wrapper binary ./cmd/k3s -> dist/artifacts/k3s
```

The resulting `.tar.zst` archive is hashed, embedded into the root `k3s` wrapper binary via `pkg/data/embed/`, and compiled into the final release executable (`dist/artifacts/k3s`) [scripts/package-cli:63-75]().

Sources: [scripts/package-cli:10-76](), [package/Dockerfile:1-36]()

---

# Page: Multicall Binary Architecture

# Multicall Binary Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/etcdsnapshot/main.go](cmd/etcdsnapshot/main.go)
- [cmd/k3s/main.go](cmd/k3s/main.go)
- [cmd/server/main.go](cmd/server/main.go)
- [main.go](main.go)
- [pkg/agent/containerd/command.go](pkg/agent/containerd/command.go)
- [pkg/agent/containerd/command_windows.go](pkg/agent/containerd/command_windows.go)
- [pkg/agent/netpol/netpol_windows.go](pkg/agent/netpol/netpol_windows.go)
- [pkg/agent/syssetup/setup_linux_test.go](pkg/agent/syssetup/setup_linux_test.go)
- [pkg/agent/syssetup/setup_windows.go](pkg/agent/syssetup/setup_windows.go)
- [pkg/cli/cmds/etcd_snapshot.go](pkg/cli/cmds/etcd_snapshot.go)
- [pkg/cli/etcdsnapshot/etcd_snapshot.go](pkg/cli/etcdsnapshot/etcd_snapshot.go)
- [pkg/rootless/rootless_windows.go](pkg/rootless/rootless_windows.go)
- [pkg/rootlessports/controller_windows.go](pkg/rootlessports/controller_windows.go)
- [pkg/util/file.go](pkg/util/file.go)
- [scripts/build](scripts/build)
- [scripts/download](scripts/download)
- [scripts/package-cli](scripts/package-cli)
- [scripts/validate](scripts/validate)
- [scripts/version.sh](scripts/version.sh)

</details>



## Purpose and Scope

This document describes k3s's multicall binary architecture, which packages all Kubernetes components and supporting utilities into a single executable. It covers the symlink-based command dispatch mechanism, the binary extraction system, the reexec mechanism for embedded components, and path management for bundled tools. For information about the build process that creates this binary, see [Build Process & Binary Generation](#5.2). For details on how dependencies are managed and embedded, see [Dependency Architecture](#5.1).

Sources: [cmd/k3s/main.go:34-99](), [cmd/server/main.go:30-43]()

## Overview

K3s uses a multicall binary architecture similar to BusyBox, where a single executable provides multiple commands based on how it is invoked. This design minimizes distribution size and simplifies deployment by embedding all required components—including the Kubernetes control plane, containerd runtime, CNI plugins, and CLI tools—into a single binary.

The multicall binary operates in two modes:

1. **Symlink invocation**: When executed via a symlink (e.g., `/usr/local/bin/kubectl` → `/usr/local/bin/k3s`), the binary dispatches to the appropriate embedded tool based on `argv[0]`
2. **Subcommand invocation**: When executed as `k3s <command>` (e.g., `k3s server`, `k3s kubectl`), the binary dispatches based on the first argument

Sources: [cmd/k3s/main.go:34-99](), [cmd/server/main.go:30-43]()

## Binary Structure

The k3s binary contains three layers:

| Layer | Description | Size Impact |
|-------|-------------|-------------|
| **Go Executable** | Compiled k3s code with dispatch logic | ~40 MB |
| **Embedded Tarball** | Compressed archive of binaries and manifests | ~30 MB |
| **Metadata** | SHA checksums, symlink definitions | <1 MB |

The embedded tarball (created by `scripts/package-cli`) contains:
- All k3s command binaries (`server`, `agent`, `token`, `etcd-snapshot`, etc.)
- External CLI tools (`kubectl`, `crictl`, `ctr`, `containerd`)
- CNI plugins (`bridge`, `flannel`, `host-local`, etc.)
- Container runtime binaries (`runc`, `containerd-shim`)
- Utility scripts (`check-config`)

Sources: [scripts/package-cli:1-79](), [scripts/build:116-150]()

## Symlink-Based Command Dispatch

### Symlink Creation During Packaging

During the packaging phase, `scripts/package-cli` creates symlinks for two categories of commands:

**K3s Commands** (linked to `k3s` binary):
- `k3s-agent` → `k3s`
- `k3s-server` → `k3s`
- `k3s-token` → `k3s`
- `k3s-etcd-snapshot` → `k3s`
- `k3s-secrets-encrypt` → `k3s`
- `k3s-certificate` → `k3s`
- `k3s-completion` → `k3s`
- `kubectl` → `k3s`
- `containerd` → `k3s`
- `crictl` → `k3s`
- `ctr` → `k3s`

**CNI Plugins** (linked to `cni` multicall binary):
- `bandwidth` → `cni`
- `bridge` → `cni`
- `firewall` → `cni`
- `flannel` → `cni`
- `host-local` → `cni`
- `loopback` → `cni`
- `portmap` → `cni`

Sources: [scripts/package-cli:10-36](), [scripts/build:116-143](), [scripts/build:180-182]()

### Runtime Symlink Detection

When the k3s binary is executed, it determines the invocation mode by examining the base name of `argv[0]`.

Diagram: Symlink Command Dispatch Flow (`main()`, `runCLIs()`, `externalCLI()`)

```mermaid
flowchart TD
    Start["main()"] --> CheckName["progName = filepath.Base(os.Args[0])"]
    CheckName --> IsExternal{"progName in externalCLIActions?"}
    IsExternal -->|Yes| RunExternal["externalCLI(progName, dataDir, os.Args[1:])"]
    IsExternal -->|No| SetupCLI["Setup CLI framework with subcommands"]
    RunExternal --> Extract["extract(dataDir)"]
    SetupCLI --> ParseSubcmd["Parse subcommand"]
    ParseSubcmd --> IsExternalCmd{"External command? (kubectl, crictl, ctr)"}
    ParseSubcmd --> IsInternalCmd{"Internal command? (server, agent, token)"}
    IsExternalCmd -->|Yes| Extract
    IsInternalCmd -->|Yes| Extract
    Extract --> SetPath["Setup PATH with extracted binaries"]
    SetPath --> Exec["exec.LookPath(cmd) / runExec(cmd, args)"]
```

Sources: [cmd/k3s/main.go:31-99](), [cmd/k3s/main.go:162-175]()

## Reexec Mechanism

### Registration of Embedded Components

K3s uses the `github.com/moby/sys/reexec` package to register entry points for components that need to run as separate processes [cmd/server/main.go:26-37]():

```go
func init() {
    reexec.Register("containerd", containerd.Main)
    reexec.Register("kubectl", kubectl2.Main)
    reexec.Register("crictl", crictl2.Main)
    reexec.Register("ctr", ctr2.Main)
}
```

### Reexec Check on Startup

At the start of `main()`, `cmd/server/main.go` checks if the binary should reexec into one of the registered components [cmd/server/main.go:50-55]():

```go
cmd := os.Args[0]
os.Args[0] = filepath.Base(os.Args[0])
if reexec.Init() {
    return
}
os.Args[0] = cmd
```

Sources: [cmd/server/main.go:26-57]()

## Binary Extraction System

### Extraction Flow

The `extract()` function in `cmd/k3s/main.go` implements an extraction system with version management and locking.

Diagram: Binary Extraction and Verification Flow (`extract()`, `dataverify.Verify()`)

```mermaid
flowchart TD
    ExtractStart["extract(dataDir)"] --> GetAsset["asset = data.AssetNames()[0] \ndir = dataDir/data/{hash}"]
    GetAsset --> CheckExists{"bin/k3s exists in dir?"}
    CheckExists -->|Yes| Return["Return dir"]
    CheckExists -->|No| CheckDefault{"dataDir != default?"}
    CheckDefault -->|Yes| CheckDefaultDir{"bin/k3s exists in default dir?"}
    CheckDefaultDir -->|Yes| ReturnDefault["Return default dir"]
    CheckDefaultDir -->|No| AcquireLock["Acquire flock on dataDir/data/.lock"]
    CheckDefault -->|No| AcquireLock
    AcquireLock --> CheckAgain{"Check dir exists again"}
    CheckAgain -->|Yes| Return
    CheckAgain -->|No| ExtractTemp["Extract archive to dir-tmp/"]
    ExtractTemp --> Verify["dataverify.Verify(dir-tmp/bin)"]
    Verify --> RotateSymlinks["Rotate symlinks: current -> previous, dir -> current"]
    RotateSymlinks --> Rename["Rename dir-tmp -> dir"]
    Rename --> SetupCNI["Setup CNI directory: create data/cni/, copy CNI symlinks"]
    SetupCNI --> ReleaseLock["Release lock"]
    ReleaseLock --> Return
```

Sources: [cmd/k3s/main.go:260-376]()

### Version Management with Symlinks

The extraction system maintains symlinks for version management in `${data-dir}/data/`:

| Symlink | Purpose |
|---------|---------|
| `current` | Points to the currently active version directory |
| `previous` | Points to the previous version directory |
| `{hash}/` | Extracted binaries for a specific version (hash from tarball) |

Sources: [cmd/k3s/main.go:313-328]()

## Command Execution Flow

### Path Setup

Before executing any command, `stageAndRun()` modifies the `PATH` environment variable based on `--prefer-bundled-bin` [cmd/k3s/main.go:144-160](), [cmd/k3s/main.go:211-248]().

Diagram: Complete Command Dispatch and Execution Sequence (`main()`, `runCLIs()`, `externalCLI()`, `extract()`, `stageAndRun()`)

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant RunCLIs as "runCLIs()"
    participant ExtCLI as "externalCLI()"
    participant Stage as "stageAndRun()"
    participant Extract as "extract()"
    participant RunExec as "runExec()"
    participant Child as "Child Process"

    User->>Main: "Execute k3s binary"
    Main->>Main: "findDebug(os.Args) / findDataDir(os.Args)"
    Main->>RunCLIs: "runCLIs(dataDir)"
    alt Symlink invocation
        RunCLIs->>ExtCLI: "externalCLI(progName, dataDir, args)"
        ExtCLI->>Stage: "stageAndRun(dataDir, cli, args)"
    else Subcommand invocation
        RunCLIs-->>Main: "false"
        Main->>Main: "Setup CLI framework & subcommands"
        Main->>User: "Parse subcommand"
        User->>Stage: "internalCLIAction() / externalCLIAction()"
        Stage->>Stage: "stageAndRun(dataDir, cmd, args)"
    end
    Stage->>Extract: "extract(dataDir)"
    Extract-->>Stage: "Return extraction dir"
    Stage->>Stage: "Setup PATH with extracted binaries"
    Stage->>RunExec: "runExec(cmd, args)"
    RunExec->>Child: "Execute process"
    Child-->>User: "Command output"
```

Sources: [cmd/k3s/main.go:34-99](), [cmd/k3s/main.go:177-248](), [cmd/k3s/main.go:260-376]()

## Crictl Configuration Discovery

The multicall binary handles `crictl` by automatically locating its configuration file via `findCriConfig(dataDir)` [cmd/k3s/main.go:186-192](), [cmd/k3s/main.go:386-407]().

Sources: [cmd/k3s/main.go:186-192](), [cmd/k3s/main.go:386-407]()

## Summary of Entry Points

| Entry Point | Purpose | Multicall Support | Reexec Support |
|-------------|---------|-------------------|----------------|
| `cmd/k3s/main.go` | Final distributed binary | Full (symlinks + subcommands) | No |
| `cmd/server/main.go` | Build-time server binary | Subcommands only | Yes |
| `main.go` | Alternative build target | Subcommands only | No |
| `cmd/agent/main.go` | Standalone agent binary | No (agent only) | No |
| `cmd/etcdsnapshot/main.go` | Standalone etcd-snapshot utility | No (etcd-snapshot only) | No |

Sources: [cmd/k3s/main.go:1-407](), [cmd/server/main.go:1-102](), [main.go:1-72](), [cmd/agent/main.go:1-25](), [cmd/etcdsnapshot/main.go:1-29]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-go/action.yaml](.github/actions/setup-go/action.yaml)
- [.github/actions/vagrant-setup/action.yaml](.github/actions/vagrant-setup/action.yaml)
- [.github/workflows/airgap.yaml](.github/workflows/airgap.yaml)
- [.github/workflows/build-k3s.yaml](.github/workflows/build-k3s.yaml)
- [.github/workflows/e2e.yaml](.github/workflows/e2e.yaml)
- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/nightly-install.yaml](.github/workflows/nightly-install.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unitcoverage.yaml](.github/workflows/unitcoverage.yaml)
- [.github/workflows/updatecli.yaml](.github/workflows/updatecli.yaml)
- [pkg/flock/flock_other.go](pkg/flock/flock_other.go)
- [pkg/flock/flock_unix.go](pkg/flock/flock_unix.go)
- [pkg/flock/flock_unix_test.go](pkg/flock/flock_unix_test.go)
- [scripts/binary_size_check.sh](scripts/binary_size_check.sh)
- [scripts/ci](scripts/ci)
- [scripts/manifest](scripts/manifest)

</details>



This section documents the Continuous Integration and Continuous Deployment (CI/CD) architecture of the K3s project. Powered by GitHub Actions, the pipeline handles everything from automated testing matrices and parallel binary builds to secure release orchestration, airgap packaging, and dependency maintenance.

Sources: [.github/workflows/build-k3s.yaml:1-24](), [.github/workflows/release.yml:1-15]()

---

## 1. Reusable Build Pipeline Architecture

The core of the K3s build and compilation pipeline is implemented as a reusable workflow located at [.github/workflows/build-k3s.yaml](). Other workflows invoke this file via `uses: ./.github/workflows/build-k3s.yaml` to compile binaries across different platforms without duplicating build logic.

```mermaid
flowchart TD
    A["Calling Workflow\n(.github/workflows/e2e.yaml\nor release.yml)"] -->| "workflow_call" | B["Build Job\n[.github/workflows/build-k3s.yaml:28-33]()"]
    B --> C["Determine Git Vars\n[.github/workflows/build-k3s.yaml:48-58]()"]
    C --> D["Docker Buildx\n[.github/workflows/build-k3s.yaml:85-103]()"]
    D --> E["Multiarch Result Target\n[Dockerfile]()"]
    E --> F["Checksum Calculation\n[.github/workflows/build-k3s.yaml:104-114]()"]
    F --> G["Upload Artifacts\n[.github/workflows/build-k3s.yaml:134-138]()"]

    subgraph "Code Entities"
        B
        C
        D
        E
        F
        G
    end

    Sources: [.github/workflows/build-k3s.yaml:1-138]()
```

### Key Build Mechanics
- **Platform Matrix & Artifact Naming**: The workflow evaluates input platforms and maps them to specific artifact names (e.g., `k3s-amd64`, `k3s-arm64`, `k3s-windows`) [.github/workflows/build-k3s.yaml:59-83]().
- **Version Injection**: Git metadata (`GIT_TAG`, `TREE_STATE`, `COMMIT`, `DIRTY`) is extracted via `scripts/git_version.sh` and passed into the Docker build arguments [.github/workflows/build-k3s.yaml:48-58]().
- **Docker Buildx Integration**: Compilation occurs inside a containerized environment using `docker/build-push-action` targeting `multiarch-result` with local output destinations [.github/workflows/build-k3s.yaml:85-103]().

Sources: [.github/workflows/build-k3s.yaml:1-138]()

---

## 2. Test Matrices & Parallel Execution Workflows

K3s executes comprehensive test suites across unit, integration, and end-to-end (E2E) levels using highly parallelized matrix jobs.

```mermaid
flowchart TD
    A["Trigger Event\n(push / PR)"] --> B["Unit Tests\n[.github/workflows/unitcoverage.yaml:29-72]()"]
    A --> C["Integration Tests\n[.github/workflows/integration.yaml:43-106]()"]
    A --> D["E2E Tests\n[.github/workflows/e2e.yaml:44-155]()"]
    A --> E["Install Smoke Tests\n[.github/workflows/install.yaml:43-106]()"]

    B --> F["Codecov Upload\n[.github/workflows/unitcoverage.yaml:44-50]()"]
    C --> G["Codecov Upload\n[.github/workflows/integration.yaml:100-106]()"]
    D --> H["Codecov Upload\n[.github/workflows/e2e.yaml:149-155]()"]

    subgraph "Workflows"
        B
        C
        D
        E
    end

    Sources: [.github/workflows/unitcoverage.yaml:1-72](), [.github/workflows/integration.yaml:1-106](), [.github/workflows/e2e.yaml:44-155]()
```

### Test Suite Distribution
- **Integration Tests**: Defined in [.github/workflows/integration.yaml](), the `itest` job runs a matrix of test components (`startup`, `etcdsnapshot`, `kubeflags`, `cacertrotation`, `longhorn`, `secretsencryption`, `certrotation`, `etcdrestore`, `localstorage`, `flannelnone`, `custometcdargs`) with a max parallelism of 5 [.github/workflows/integration.yaml:48-53](). Coverage data is aggregated via `GOCOVERDIR` and uploaded to Codecov [.github/workflows/integration.yaml:29-30, 98-106]().
- **E2E Tests**: Defined in [.github/workflows/e2e.yaml](), the `e2e` job spins up Vagrant and libvirt environments to test scenarios like `startup`, `s3`, `embeddedmirror`, `privateregistry`, `wasm`, `externalip`, `rootless`, `multus`, and `btrfs` [.github/workflows/e2e.yaml:49-54]().
- **Install Smoke Tests**: Validates `install.sh` behavior across multiple enterprise Linux distributions (`centos-9`, `alma-10`, `rocky-9`, `fedora`, `opensuse-leap`, `ubuntu-2404`) [.github/workflows/install.yaml:43-51]().

Sources: [.github/workflows/integration.yaml:43-106](), [.github/workflows/e2e.yaml:44-155](), [.github/workflows/install.yaml:43-51]()

---

## 3. Release Orchestration & Multi-Arch Publishing

Releases are triggered automatically upon pushing a Git tag matching `v*` [.github/workflows/release.yml:3-6](). The release orchestration workflow handles credential acquisition, container registry logins, metadata generation, and multi-architecture image publication.

```mermaid
flowchart TD
    A["Tag Push (v*) \n[.github/workflows/release.yml:3-6]()"] --> B["Build Binary (amd64)\n[.github/workflows/release.yml:14-20]()"]
    A --> C["Build Binary (arm64/arm/v7)\n[.github/workflows/release.yml:21-27]()"]
    B --> D["push-release-image Job\n[.github/workflows/release.yml:28-34]()"]
    C --> D
    D --> E["Read Vault Secrets\n[.github/workflows/release.yml:49-74]()"]
    E --> F["Login to Registries\n(DockerHub, GHCR, Staging/Prime)\n[.github/workflows/release.yml:75-112]()"]
    F --> G["Docker Metadata Generation\n[.github/workflows/release.yml:139-149]()"]
    G --> H["Build and Push Multi-Arch Image\n[.github/workflows/release.yml:163-171]()"]

    subgraph "Release Pipeline"
        D
        E
        F
        G
        H
    end

    Sources: [.github/workflows/release.yml:1-171]()
```

### Release Orchestration Steps
1. **Compilation Phase**: Runs `build-amd64` and `build-arm` jobs concurrently using the reusable build workflow [.github/workflows/release.yml:14-27]().
2. **Secret Management**: Fetches credentials securely from HashiCorp Vault via `rancher-eio/read-vault-secrets` for staging and prime registries when running within the `k3s-io` organization [.github/workflows/release.yml:49-74]().
3. **Multi-Registry Authentication**: Logs into DockerHub, GitHub Container Registry (`ghcr.io`), and internal SUSE staging/prime registries [.github/workflows/release.yml:75-112]().
4. **Metadata & Tagging**: Uses `docker/metadata-action` to format tags, transforming prerelease tags (e.g., `v1.32.4-rc1+k3s1` to `v1.32.4-rc1-k3s1`) and applying semantic versioning patterns for stable releases [.github/workflows/release.yml:113-149]().

Sources: [.github/workflows/release.yml:1-171]()

---

## 4. Specialized CI Pipelines

Beyond standard builds and tests, K3s maintains specialized workflows for airgap bundling, dependency updates, and code quality enforcement.

### Airgap Image Packaging
The airgap pipeline [.github/workflows/airgap.yaml]() executes `scripts/package-airgap` for `amd64`, `arm64`, and `arm` architectures [.github/workflows/airgap.yaml:14-44](). It pulls necessary system charts and dependencies from `scripts/airgap/image-list.txt` and compresses them into Zstandard tarballs (`k3s-airgap-images-*.tar.zst`) [.github/workflows/airgap.yaml:1-51]().

### Automated Dependency Management (Updatecli)
Scheduled daily at 06:00 PM UTC [,.github/workflows/updatecli.yaml:4-6](), Updatecli scans Go modules, Kubernetes upstream versions, and container base images across release branches (`main`, `release-1.37`, `release-1.36`, etc.) [,.github/workflows/updatecli.yaml:35-43](). It automatically opens pull requests and cleans up stale branch references [,.github/workflows/updatecli.yaml:20-26, 51-56]().

Sources: [.github/workflows/airgap.yaml:1-51](), [.github/workflows/updatecli.yaml:1-62]()

---

## 5. Binary Size Enforcement

To prevent performance degradation and excessive memory footprints, K3s enforces a strict binary size limit. The script `scripts/binary_size_check.sh` ensures that the compiled `k3s` binary does not exceed `80 MiB` (hard limit defined at `MAX_BINARY_MB=80`) [scripts/binary_size_check.sh:16-29](). If the binary size exceeds this threshold during CI, the build fails unless the `DEBUG` environment variable is explicitly set [scripts/binary_size_check.sh:10-28]().

Sources: [scripts/binary_size_check.sh:1-32]()

---

# Page: Security Scanning & Validation

# Security Scanning & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/actionlint.yaml](.github/workflows/actionlint.yaml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/govulncheck.yml](.github/workflows/govulncheck.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/trivy-scan.yml](.github/workflows/trivy-scan.yml)
- [.github/workflows/trivy-trigger.yml](.github/workflows/trivy-trigger.yml)
- [.github/workflows/validate.yaml](.github/workflows/validate.yaml)
- [.golangci.yml](.golangci.yml)
- [pkg/agent/loadbalancer/utility.go](pkg/agent/loadbalancer/utility.go)
- [pkg/kubeadm/utils.go](pkg/kubeadm/utils.go)
- [pkg/util/args.go](pkg/util/args.go)
- [pkg/util/bindata/embed.go](pkg/util/bindata/embed.go)
- [scripts/binary_size_check.sh](scripts/binary_size_check.sh)
- [scripts/ci](scripts/ci)
- [scripts/manifest](scripts/manifest)

</details>



## Purpose and Scope

This document details the security scanning, vulnerability assessment, binary size enforcement, static code analysis, and linting validation workflows used in the K3s codebase. These mechanisms run across pull requests, scheduled pipelines, and release gates to ensure supply-chain integrity, detect regressions in binary footprints, identify known vulnerabilities in Go dependencies and container images, and enforce strict code quality standards.

---

## 1. Trivy Container Image Scanning Workflow

K3s implements an on-demand, secure container image vulnerability scanning workflow utilizing Aquasecurity's Trivy scanner and Rancher's OpenVEX (Vulnerability Exploitability Exchange) reporting. Because building container images requires elevated privileges or specific docker environments, image scanning is isolated to a two-step, multi-workflow process triggered by pull request labeling.

```mermaid
flowchart TD
    A["User with write access<br/>Labels PR with 'scan-with-trivy'"] --> B["Trivy Scan Trigger Workflow<br/>.github/workflows/trivy-trigger.yml"]
    B --> C["Verify user membership in 'k3s-io'<br/>and repository write permission"]
    C --> D["Build K3s image locally<br/>make local-image / make tag-image-latest"]
    D --> E["Save image tarball<br/>docker save -o k3s.tar rancher/k3s:latest"]
    E --> F["Upload 'pr-context-for-scan' artifact<br/>(k3s.tar + pr_number)"]
    F --> G["Trivy Scan Result Workflow<br/>.github/workflows/trivy-scan.yml"]
    G --> H["Download 'pr-context-for-scan'<br/>and load docker image"]
    H --> I["Download Rancher OpenVEX report<br/>rancher.openvex.json"]
    I --> J["Run Trivy vulnerability scanner<br/>aquasecurity/trivy-action"]
    J --> K{High/Critical CVEs found?}
    K -->|Yes| L["Post report table as PR comment"]
    K -->|No| M["Post ':star2: No High or Critical CVEs Found'"]
    L --> N["Remove 'scan-with-trivy' label"]
    M --> N
```

### Triggering and Authorization
- **Trigger Event**: The workflow initiates when a pull request is labeled with `scan-with-trivy` [.github/workflows/trivy-trigger.yml:3-11]().
- **Authorization Check**: To prevent unauthorized execution or privilege escalation via PRs, a GitHub script verifies that the actor initiating the label is a public member of the `k3s-io` organization and possesses `write` or `admin` collaborator permissions on the repository [.github/workflows/trivy-trigger.yml:21-46]().

### Build and Scan Execution
1. **Image Build**: The trigger workflow compiles the local K3s image using `make local-image` and tags it via `make tag-image-latest`, saving the resulting artifact into `k3s.tar` [.github/workflows/trivy-trigger.yml:51-55]().
2. **Context Passing**: The PR number and `k3s.tar` are packaged into an artifact named `pr-context-for-scan` with a short retention window [.github/workflows/trivy-trigger.yml:57-70]().
3. **VEX Integration**: The downstream `trivy_scan` job loads the image, downloads Rancher's OpenVEX report (`rancher.openvex.json`), and executes Trivy with `TRIVY_VEX` pointing to the VEX report to suppress false positives or non-exploitable CVEs [.github/workflows/trivy-scan.yml:54-69]().
4. **Reporting**: The `report_results` job extracts the output report. If High or Critical vulnerabilities are discovered, the full table is posted as a pull request comment; otherwise, a success badge is posted [.github/workflows/trivy-scan.yml:87-113](). Finally, the `scan-with-trivy` label is automatically stripped from the PR [.github/workflows/trivy-scan.yml:115-129]().

Sources: [.github/workflows/trivy-scan.yml:1-129](), [.github/workflows/trivy-trigger.yml:1-70]()

---

## 2. Binary Size Enforcement

To maintain K3s's lightweight design philosophy as a single-binary Kubernetes distribution, build pipelines enforce strict limits on the compiled binary size.

```mermaid
flowchart TD
    A["CI Build Pipeline<br/>scripts/ci"] --> B["Build K3s Binary<br/>scripts/build"]
    B --> C["Execute Binary Size Check<br/>scripts/binary_size_check.sh"]
    C --> D["Read MAX_BINARY_MB = 80 MiB"]
    D --> E["Stat compiled binary<br/>dist/artifacts/k3s"]
    E --> F{"SIZE > MAX_BINARY_SIZE?"}
    F -->|Yes| G["Log error & exit 1<br/>Binary exceeds threshold"]
    F -->|No| H["Log success & exit 0<br/>Size within acceptable limits"]
```

### Implementation Details
- **Size Threshold**: The maximum allowable binary size is capped at **80 MiB** (`MAX_BINARY_MB=80`), reflecting the design constraint that keeps the distribution compact [scripts/binary_size_check.sh:16-17]().
- **Validation Script**: `scripts/binary_size_check.sh` inspects the target binary located at `dist/artifacts/k3s${BIN_SUFFIX}${BINARY_POSTFIX}` using `stat -c '%s'` [scripts/binary_size_check.sh:18-19]().
- **Failure Condition**: If the file size exceeds `80 * 1024 * 1024` bytes, the script outputs an error detailing the exact byte count and MiB size, then exits with code `1` [scripts/binary_size_check.sh:26-29](). Debug overrides can bypass this check if `DEBUG=1` is explicitly set [scripts/binary_size_check.sh:10-12, 21-24]().

Sources: [scripts/binary_size_check.sh:1-32](), [scripts/ci:1-14]()

---

## 3. Supply-Chain Security & Static Analysis

K3s incorporates automated supply-chain auditing and static analysis using OpenSSF Scorecard and GitHub CodeQL.

```mermaid
flowchart TD
    A["Scheduled cron / Push to main"] --> B["OSSF Scorecard Action<br/>.github/workflows/scorecard.yml"]
    B --> C["Analyze branch protection, vulnerabilities,<br/>tokens, and dependencies"]
    C --> D["Generate results.sarif"]
    D --> E["Upload to GitHub Code-Scanning Dashboard<br/>& upload artifact"]

    F["Weekly cron / Workflow Dispatch"] --> G["GitHub CodeQL Action<br/>.github/workflows/codeql.yml"]
    G --> H["Initialize CodeQL Analysis<br/>(actions language / Go)"]
    H --> I["Perform CodeQL Static Scan"]
    I --> J["Upload SARIF Security Events"]
```

### OSSF Scorecard
- **Workflow**: Defined in `.github/workflows/scorecard.yml`, running on a weekly cron schedule (`25 12 * * 5`) and on pushes to `main` [.github/workflows/scorecard.yml:12-15]().
- **Checks**: Evaluates security practices such as branch protection rules, outdated dependencies, token permissions, and signed commits using `ossf/scorecard-action` [.github/workflows/scorecard.yml:42]().
- **Output**: Publishes SARIF results directly to GitHub's security-events dashboard and retains artifact reports [.github/workflows/scorecard.yml:67-79]().

### CodeQL Static Analysis
- **Workflow**: Defined in `.github/workflows/codeql.yml`, executing weekly or via manual workflow dispatch [.github/workflows/codeql.yml:4-6]().
- **Scope**: Scans GitHub Actions workflow files and source code repositories for security vulnerabilities and logic flaws, leveraging GitHub's code scanning action infrastructure [.github/workflows/codeql.yml:22-49]().

Sources: [.github/workflows/scorecard.yml:1-79](), [.github/workflows/codeql.yml:1-49]()

---

## 4. Go Vulnerability Scanning & Lint Validation

Code quality and Go dependency vulnerabilities are continuously validated via `govulncheck`, `golangci-lint`, and `actionlint`.

```mermaid
flowchart TD
    A["Pull Request / Push to go.sum"] --> B["Govulncheck Workflow<br/>.github/workflows/govulncheck.yml"]
    B --> C["Install golang.org/x/vuln/cmd/govulncheck"]
    C --> D["Run govulncheck -format=text ./..."]

    E["Pull Request (Code Changes)"] --> F["Validate Workflow<br/>.github/workflows/validate.yaml"]
    F --> G["Setup Go Version (from scripts/version.sh)"]
    G --> H["Run golangci-lint<br/>golangci/golangci-lint-action"]
    H --> I["Run scripts/validate<br/>(Cross-platform validation)"]

    J["Pull Request (.github/workflows/*)"] --> K["Actionlint Workflow<br/>.github/workflows/actionlint.yaml"]
    K --> L["Lint GitHub Action Workflows"]
```

### Go Vulnerability Checks (`govulncheck`)
- **Execution**: Triggered on pushes modifying `go.sum`, scheduled daily, or manually dispatched [.github/workflows/govulncheck.yml:3-8]().
- **Tooling**: Installs `golang.org/x/vuln/cmd@v1.1.4` and executes `govulncheck -format=text ./...` to detect known vulnerabilities in imported Go packages [.github/workflows/govulncheck.yml:21-24]().

### Go Linter Validation (`golangci-lint`)
- **Configuration**: Governed by `.golangci.yml`, which enables linters such as `govet` and `revive` while tailoring specific rule exemptions (e.g., disabling overly restrictive style or cognitive complexity rules for legacy compatibility) [.golangci.yml:15-46]().
- **Workflow**: The `.github/workflows/validate.yaml` workflow runs `golangci-lint-action` against Linux and Windows target configurations (`GOOS="windows"`), evaluating new code against the merge base (`--new-from-merge-base`) [.github/workflows/validate.yaml:62-87]().

### Workflow Linting (`actionlint`)
- **Execution**: The `.github/workflows/actionlint.yaml` workflow validates all changes under `.github/workflows/*` using `raven-actions/actionlint` to catch syntax errors or misconfigurations in CI pipelines [.github/workflows/actionlint.yaml:1-23]().

Sources: [.github/workflows/govulncheck.yml:1-24](), [.github/workflows/validate.yaml:1-87](), [.golangci.yml:1-59](), [.github/workflows/actionlint.yaml:1-23]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/TESTING.md](tests/TESTING.md)
- [tests/e2e/dualstack/dualstack_test.go](tests/e2e/dualstack/dualstack_test.go)
- [tests/e2e/secretsencryption/secretsencryption_test.go](tests/e2e/secretsencryption/secretsencryption_test.go)
- [tests/e2e/secretsencryption_old/secretsencryption_test.go](tests/e2e/secretsencryption_old/secretsencryption_test.go)
- [tests/e2e/splitserver/splitserver_test.go](tests/e2e/splitserver/splitserver_test.go)
- [tests/e2e/testutils.go](tests/e2e/testutils.go)
- [tests/e2e/validatecluster/validatecluster_test.go](tests/e2e/validatecluster/validatecluster_test.go)
- [tests/install/alma-10/Vagrantfile](tests/install/alma-10/Vagrantfile)
- [tests/install/centos-9/Vagrantfile](tests/install/centos-9/Vagrantfile)
- [tests/install/fedora/Vagrantfile](tests/install/fedora/Vagrantfile)
- [tests/install/install_util.rb](tests/install/install_util.rb)
- [tests/install/opensuse-leap/Vagrantfile](tests/install/opensuse-leap/Vagrantfile)
- [tests/install/opensuse-microos/Vagrantfile](tests/install/opensuse-microos/Vagrantfile)
- [tests/install/rocky-8/Vagrantfile](tests/install/rocky-8/Vagrantfile)
- [tests/install/rocky-9/Vagrantfile](tests/install/rocky-9/Vagrantfile)
- [tests/integration/certrotation/certrotation_int_test.go](tests/integration/certrotation/certrotation_int_test.go)
- [tests/integration/custometcdargs/custometcdargs_int_test.go](tests/integration/custometcdargs/custometcdargs_int_test.go)
- [tests/integration/dualstack/dualstack_int_test.go](tests/integration/dualstack/dualstack_int_test.go)
- [tests/integration/etcdrestore/etcd_restore_int_test.go](tests/integration/etcdrestore/etcd_restore_int_test.go)
- [tests/integration/etcdsnapshot/etcdsnapshot_int_test.go](tests/integration/etcdsnapshot/etcdsnapshot_int_test.go)
- [tests/integration/integration.go](tests/integration/integration.go)
- [tests/integration/localstorage/localstorage_int_test.go](tests/integration/localstorage/localstorage_int_test.go)
- [tests/integration/secretsencryption/secretsencryption_int_test.go](tests/integration/secretsencryption/secretsencryption_int_test.go)
- [tests/integration/startup/startup_int_test.go](tests/integration/startup/startup_int_test.go)

</details>



This page provides a high-level overview of K3s's testing infrastructure, strategy, test types, and coverage reporting mechanisms. K3s employs a comprehensive testing framework spanning unit tests, integration tests, Docker-based tests, installation tests, and multi-node End-to-End (E2E) validations [tests/TESTING.md:1-10]().

For build processes and CI/CD orchestration, see [CI/CD Pipeline](#5.4).

## Testing Pyramid and Code Architecture

The following diagram illustrates how K3s's testing strategy maps across the codebase:

### Testing Pyramid and Code Architecture
```mermaid
graph TB
    subgraph "Testing Pyramid"
        UNIT["Unit Tests<br/>(pkg/.../*_test.go)"]
        INTEG["Integration Tests<br/>(tests/integration/*)"]
        DOCKER["Docker Tests<br/>(tests/docker/*)"]
        INSTALL["Install Tests<br/>(tests/install/*)"]
        E2E["E2E Tests<br/>(tests/e2e/*)"]
    end
    
    subgraph "Code Entity Space"
        GOTESTS["gotests / Table Driven"]
        K3SSERVER["testutil.K3sStartServer()"]
        VAGRANT_NODE["e2e.VagrantNode"]
        TEST_CONFIG["e2e.TestConfig"]
    end
    
    UNIT --> GOTESTS
    INTEG --> K3SSERVER
    E2E --> VAGRANT_NODE
    E2E --> TEST_CONFIG
```
Sources: [tests/TESTING.md:1-10](), [tests/e2e/testutils.go:21-61](), [tests/integration/integration.go:34-37]()

---

## 6.1 Testing Strategy Overview

K3s follows a structured testing pyramid, progressing from fast, localized unit tests up to rigorous multi-node conformance and E2E test suites [tests/TESTING.md:1-10](). Each layer is designed to catch specific categories of defects, ranging from internal package logic errors to cross-node network and lifecycle issues.

For details, see [Testing Strategy Overview](#6.1).

Sources: [tests/TESTING.md:1-10]()

---

## 6.2 Unit & Integration Tests

Unit tests perform white-box validation of individual packages utilizing Go table-driven test conventions [tests/TESTING.md:18-50](). Integration tests perform black-box validation across multiple packages or via CLI commands, leveraging helpers like `K3sStartServer()` and `K3sCmd()` to spin up transient server instances [tests/integration/integration.go:83-206]().

For details, see [Unit & Integration Tests](#6.2).

### Test Orchestration and Execution Flow
```mermaid
graph LR
    subgraph "Code Entity Space"
        TEST_SCRIPT["scripts/test"]
        K3S_CMD["integration.K3sCmd()"]
        START_SERVER["testutil.K3sStartServer()"]
    end
    
    subgraph "Test Suites"
        STARTUP_TEST["startup/startup_int_test.go"]
        ETCD_TEST["etcdsnapshot/etcdsnapshot_int_test.go"]
    end
    
    TEST_SCRIPT --> K3S_CMD
    TEST_SCRIPT --> START_SERVER
    START_SERVER --> STARTUP_TEST
    K3S_CMD --> ETCD_TEST
```
Sources: [tests/integration/integration.go:83-206](), [tests/integration/startup/startup_int_test.go:32-72]()

Sources: [tests/TESTING.md:18-59](), [tests/integration/integration.go:83-206]()

---

## 6.3 E2E Testing Infrastructure

End-to-end testing relies heavily on Vagrant-managed virtual machines, orchestrating multi-node topologies via the `VagrantNode` abstraction and `TestConfig` structures [tests/e2e/testutils.go:21-61](). These tests validate cluster lifecycle scenarios such as cluster creation, node addition, upgrades, and split-server deployments [tests/e2e/validatecluster/validatecluster_test.go:44-72]().

For details, see [E2E Testing Infrastructure](#6.3).

Sources: [tests/e2e/testutils.go:21-61](), [tests/e2e/validatecluster/validatecluster_test.go:44-72]()

---

## 6.4 Docker-based Testing

Docker-based tests run clusters of K3s nodes as containers, facilitating rapid testing of basic cluster features, custom certificate authorities, version skew, and upgrades within CI environments without the overhead of full virtual machines [tests/TESTING.md:63-66]().

For details, see [Docker-based Testing](#6.4).

Sources: [tests/TESTING.md:63-66]()

---

## 6.5 Conformance & Sonobuoy Testing

To guarantee upstream Kubernetes compatibility, K3s integrates Sonobuoy conformance testing harnesses. These suites execute both serial and parallel Kubernetes API conformance tests, validating that core primitives, networking policies, and storage drivers comply strictly with upstream specifications.

For details, see [Conformance & Sonobuoy Testing](#6.5).

Sources: [tests/TESTING.md:8-10]()

---

## 6.6 Test Coverage & Reporting

The testing framework incorporates coverage collection mechanisms (such as `E2E_GOCOVER` data generation) and integrates with Codecov and internal reporting tools to monitor code coverage trends across releases [tests/e2e/testutils.go:30-32]().

For details, see [Test Coverage & Reporting](#6.6).

Sources: [tests/e2e/testutils.go:30-32]()

---

# Page: Testing Strategy Overview

# Testing Strategy Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adrs/add-auto-import-containerd.md](docs/adrs/add-auto-import-containerd.md)
- [docs/adrs/flannel-options.md](docs/adrs/flannel-options.md)
- [docs/adrs/integrate-vpns.md](docs/adrs/integrate-vpns.md)
- [docs/adrs/multus.md](docs/adrs/multus.md)
- [docs/adrs/status-for-etcd-node.md](docs/adrs/status-for-etcd-node.md)
- [docs/adrs/testing-2024.md](docs/adrs/testing-2024.md)
- [tests/TESTING.md](tests/TESTING.md)
- [tests/install/alma-10/Vagrantfile](tests/install/alma-10/Vagrantfile)
- [tests/install/centos-9/Vagrantfile](tests/install/centos-9/Vagrantfile)
- [tests/install/fedora/Vagrantfile](tests/install/fedora/Vagrantfile)
- [tests/install/install_util.rb](tests/install/install_util.rb)
- [tests/install/opensuse-leap/Vagrantfile](tests/install/opensuse-leap/Vagrantfile)
- [tests/install/opensuse-microos/Vagrantfile](tests/install/opensuse-microos/Vagrantfile)
- [tests/install/rocky-8/Vagrantfile](tests/install/rocky-8/Vagrantfile)
- [tests/install/rocky-9/Vagrantfile](tests/install/rocky-9/Vagrantfile)

</details>



## Purpose and Scope

This document provides a comprehensive overview of K3s testing strategy, covering the multi-layered testing pyramid used to ensure code quality, functional correctness, and security. The testing framework spans unit tests, integration tests, end-to-end scenarios, Docker container tests, conformance validation, and install tests across multiple operating systems [tests/TESTING.md:3-10]().

For detailed information about specific test types:
- Unit and integration test execution: see [Unit & Integration Tests](#6.2)
- Vagrant-based E2E infrastructure: see [E2E Testing Infrastructure](#6.3)
- Docker test scenarios: see [Docker-based Testing](#6.4)
- Kubernetes conformance validation: see [Conformance & Sonobuoy Testing](#6.5)
- Coverage collection and reporting: see [Test Coverage & Reporting](#6.6)

Sources: [tests/TESTING.md:1-10](), [docs/adrs/testing-2024.md:1-29]()

## Multi-Layered Testing Architecture

The K3s testing pyramid employs five distinct test layers, validating the system from isolated components up to full operating system installations [tests/TESTING.md:3-10](), [docs/adrs/testing-2024.md:16-28]():

```mermaid
graph TB
    subgraph "Layer 1: Unit Testing"
        UnitLinux["UnitTestsLinux"]
        UnitWindows["UnitTestsWindows"]
    end
    
    subgraph "Layer 2: Integration Testing"
        IntMatrix["IntegrationTestMatrix"]
        IntSuites["certrotation cacertrotation etcdrestore localstorage startup custometcdargs etcdsnapshot kubeflags longhorn secretsencryption flannelnone"]
        IntMatrix -.-> IntSuites
    end
    
    subgraph "Layer 3: E2E Testing"
        E2EMatrix["E2ETestMatrix"]
        E2EScenarios["btrfs embeddedmirror externalip privateregistry rootless s3 startup wasm"]
        E2EMatrix -.-> E2EScenarios
    end
    
    subgraph "Layer 4: Docker Testing"
        DockerMatrix["DockerTestMatrix"]
        DockerTests["autoimport basics bootstraptoken cacerts dualstack etcd hardened lazypull skew secretsencryption snapshotrestore token upgrade"]
        DockerMatrix -.-> DockerTests
    end
    
    subgraph "Layer 5: Conformance & Install Testing"
        InstallMatrix["InstallTestMatrix"]
        SonobuoyTests["SonobuoyConformance"]
        InstallDists["centos-9 rocky-8 rocky-9 fedora opensuse-leap ubuntu-2404"]
        InstallMatrix -.-> InstallDists
    end
    
    UnitLinux --> IntMatrix
    UnitWindows --> IntMatrix
    IntMatrix --> E2EMatrix
    E2EMatrix --> DockerMatrix
    DockerMatrix --> InstallMatrix
    DockerMatrix --> SonobuoyTests
```

Sources: [.github/workflows/unitcoverage.yaml:1-82](), [.github/workflows/integration.yaml:1-137](), [.github/workflows/e2e.yaml:1-220](), [.github/workflows/install.yaml:1-106]()

## Test Categories and Execution Patterns

### Unit Tests

Unit tests validate individual package functionality in isolation and are used for white-box testing [tests/TESTING.md:18-21](). They run on both Linux and Windows platforms using table-driven test styles [tests/TESTING.md:25-47]().

| Platform | Workflow | Test Path | Coverage Flag |
|----------|----------|-----------|---------------|
| Linux | `unitcoverage.yaml` | `./pkg/...` | `unittests` |
| Windows | `unitcoverage.yaml` | `./pkg/...` | `unittests` |

**Execution Command:**
```bash
go test -coverpkg ./pkg/... -coverprofile coverage.out ./pkg/... -run Unit
```

Sources: [tests/TESTING.md:18-50](), [.github/workflows/unitcoverage.yaml:29-79]()

### Integration Tests

Integration tests validate specific functionality across multiple Go packages via exported function calls and CLI commands, providing black-box testing [tests/TESTING.md:54-57](). The test matrix spans 11 distinct test suites [tests/TESTING.md:54-60]().

| Test Suite | Purpose |
|------------|---------|
| `certrotation` | Certificate rotation lifecycle |
| `cacertrotation` | CA certificate rotation |
| `etcdrestore` | ETCD snapshot restoration |
| `localstorage` | Local storage provisioner |
| `startup` | Server startup sequence |
| `custometcdargs` | Custom ETCD arguments |
| `etcdsnapshot` | ETCD snapshot creation |
| `kubeflags` | Kubernetes flag handling |
| `longhorn` | Longhorn storage integration |
| `secretsencryption` | Secrets encryption at rest |
| `flannelnone` | Networking with Flannel disabled |

Sources: [tests/TESTING.md:54-60](), [.github/workflows/integration.yaml:40-89]()

### E2E Tests

End-to-end tests cover multi-node configuration and administration (bringup, update, teardown) across operating systems [tests/TESTING.md:139-143]().

| Test Scenario | Validation Focus |
|---------------|------------------|
| `btrfs` | Btrfs filesystem support |
| `embeddedmirror` | Embedded registry mirror |
| `externalip` | External IP configuration |
| `privateregistry` | Private registry integration |
| `rootless` | Rootless mode operation |
| `s3` | S3-based ETCD snapshots |
| `startup` | Basic cluster startup |
| `wasm` | WebAssembly runtime support |

Sources: [tests/TESTING.md:139-144](), [.github/workflows/e2e.yaml:46-117]()

### Docker-Based Tests

Docker tests run clusters of K3s nodes as containers to test basic and advanced functionality within CI pipelines [tests/TESTING.md:65-66]().

| Test Type | Key Validation |
|-----------|----------------|
| `autoimport` | Automatic image import |
| `basics` | Basic cluster operations |
| `bootstraptoken` | Bootstrap token authentication |
| `cacerts` | CA certificate management |
| `dualstack` | IPv4/IPv6 dual-stack networking |
| `etcd` | ETCD cluster formation |
| `hardened` | Hardened security configuration |
| `lazypull` | Lazy image pulling |
| `skew` | Version skew tolerance |
| `secretsencryption` | Runtime secrets encryption |
| `snapshotrestore` | Snapshot backup/restore |
| `svcpoliciesandfirewall` | Service policies and firewall |
| `token` | Token-based authentication |
| `upgrade` | Cluster upgrade scenarios |

Sources: [tests/TESTING.md:65-66](), [.github/workflows/e2e.yaml:159-220]()

### Install Tests

Install tests validate the installation and operation of K3s across a variety of operating systems using Vagrantfiles [tests/TESTING.md:69-79](), such as `tests/install/opensuse-leap/Vagrantfile` [tests/install/opensuse-leap/Vagrantfile:1-79]() and `tests/install/rocky-9/Vagrantfile` [tests/install/rocky-9/Vagrantfile:1-70]().

| Distribution | VM Configuration Path |
|-------------|-----------------------|
| `centos-9` | `tests/install/centos-9` [tests/TESTING.md:74]() |
| `rocky-8` | `tests/install/rocky-8` [tests/TESTING.md:75]() |
| `rocky-9` | `tests/install/rocky-9` [tests/TESTING.md:76]() |
| `fedora` | `tests/install/fedora` [tests/TESTING.md:77]() |
| `opensuse-leap` | `tests/install/opensuse-leap` [tests/TESTING.md:78]() |
| `ubuntu-2404` | `tests/install/ubuntu-2404` [tests/TESTING.md:79]() |

Sources: [tests/TESTING.md:69-84](), [tests/install/opensuse-leap/Vagrantfile:1-79](), [tests/install/rocky-9/Vagrantfile:1-70]()

## Coverage Dimensions

K3s testing covers orthogonal dimensions including platforms, database backends, network modes, and deployment configurations:

```mermaid
graph LR
    subgraph "PlatformCoverage"
        Linux["LinuxAMD64ARM64ARM"]
        Windows["WindowsAMD64"]
    end
    
    subgraph "DatabaseBackendCoverage"
        SQLite["SQLiteEmbedded"]
        ETCD["ETCDDistributed"]
        MySQL["MySQLExternal"]
        Postgres["PostgresExternal"]
    end
    
    subgraph "NetworkModeCoverage"
        IPv4["IPv4Only"]
        IPv6["IPv6Only"]
        DualStack["DualStack"]
    end
    
    subgraph "DeploymentModeCoverage"
        Rootful["RootfulMode"]
        Rootless["RootlessMode"]
        Airgap["AirgapMode"]
    end
    
    Linux --> SQLite & ETCD & MySQL & Postgres
    Windows --> SQLite
    
    SQLite --> IPv4 & IPv6 & DualStack
    ETCD --> IPv4 & IPv6 & DualStack
    
    IPv4 --> Rootful & Rootless & Airgap
```

Sources: [.github/workflows/e2e.yaml:46-220](), [.github/workflows/integration.yaml:40-89]()

## CI/CD Integration Architecture

The testing infrastructure integrates with GitHub Actions through workflow configurations:

```mermaid
graph TB
    subgraph "TriggerEvents"
        Push["push"]
        PR["pull_request"]
        Tag["release: published"]
        Schedule["schedule"]
    end
    
    subgraph "BuildStage"
        BuildK3s["build-k3s.yaml"]
        BuildGoTests["GoTestBuild"]
    end
    
    subgraph "TestExecutionStage"
        UnitFlow["unitcoverage.yaml"]
        IntFlow["integration.yaml"]
        E2EFlow["e2e.yaml"]
        InstallFlow["install.yaml"]
    end
    
    subgraph "CoverageCollection"
        Codecov["CodecovAction"]
    end
    
    subgraph "SecurityValidation"
        Trivy["trivy-scan.yml"]
        CodeQL["codeql.yml"]
        Govulncheck["govulncheck.yml"]
        Scorecard["scorecard.yml"]
    end
    
    Push --> BuildK3s & UnitFlow & IntFlow
    PR --> BuildK3s & UnitFlow & IntFlow & E2EFlow
    Tag --> BuildK3s & E2EFlow
    Schedule --> InstallFlow & CodeQL & Govulncheck & Scorecard
    
    BuildK3s --> IntFlow & E2EFlow & InstallFlow
    BuildGoTests --> E2EFlow
    
    UnitFlow --> Codecov
    IntFlow --> Codecov
    E2EFlow --> Codecov
    
    BuildK3s --> Trivy
```

Sources: [.github/workflows/integration.yaml:2-24](), [.github/workflows/e2e.yaml:2-26](), [.github/workflows/unitcoverage.yaml:2-24]()

## Security and Quality Validation

Security scans and static analysis run concurrently with functional testing:

- **Trivy Vulnerability Scanning**: Inspects container images for `HIGH,CRITICAL` vulnerabilities using `rancher.openvex.json` integration [.github/workflows/trivy-scan.yml:1-129]().
- **CodeQL Static Analysis**: Runs weekly to analyze workflow syntax [.github/workflows/codeql.yml:1-49]().
- **govulncheck**: Scans Go dependencies against vulnerability databases [.github/workflows/govulncheck.yml:1-24]().
- **OpenSSF Scorecard**: Evaluates supply chain security posture [.github/workflows/scorecard.yml:1-79]().

Sources: [.github/workflows/trivy-scan.yml:1-129](), [.github/workflows/codeql.yml:1-49](), [.github/workflows/govulncheck.yml:1-24](), [.github/workflows/scorecard.yml:1-79]()

## Test Execution Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHubActions
    participant Build as build-k3s.yaml
    participant Unit as unitcoverage.yaml
    participant Int as integration.yaml
    participant E2E as e2e.yaml
    participant Codecov as CodecovService
    
    Dev->>GH: PushCommitOrPR
    
    par Unit Tests
        GH->>Unit: TriggerWorkflow
        Unit->>Codecov: UploadCoverageUnittests
    end
    
    par Build & Integration
        GH->>Build: TriggerBuild
        Build->>Int: ProvideBinaryArtifact
        Int->>Int: RunIntegrationSuites
        Int->>Codecov: UploadCoverageInttests
    end
    
    par E2E Tests
        GH->>E2E: TriggerE2EWorkflow
        E2E->>E2E: RunE2EMatrixAndDocker
        E2E->>Codecov: UploadCoverageE2etests
    end
```

Sources: [.github/workflows/integration.yaml:1-137](), [.github/workflows/e2e.yaml:1-220](), [.github/workflows/unitcoverage.yaml:1-82]()

## Automated Maintenance

- **Updatecli Dependency Management**: Automatically checks and updates dependencies weekly via `./updatecli/updatecli.d/` [.github/workflows/updatecli.yaml:1-47]().
- **Nightly Install Tests**: Validates installation script against stable and latest release channels [.github/workflows/nightly-install.yaml:1-60]().

Sources: [.github/workflows/updatecli.yaml:1-47](), [.github/workflows/nightly-install.yaml:1-60]()

## Test Artifact Management

Test workflows retain binary and log artifacts for debugging:

| Artifact Type | Workflow | Retention | Purpose |
|--------------|----------|-----------|---------|
| `k3s-amd64` | `build-k3s.yaml` [build-k3s.yaml:122-126]() | 1 day | K3s binary for testing |
| `integration-{suite}-logs` | `integration.yaml` [integration.yaml:68-74]() | 30 days | Failure logs |
| `e2e-{test}-logs` | `e2e.yaml` [e2e.yaml:136-142]() | 30 days | E2E test logs |

Sources: [.github/workflows/build-k3s.yaml:122-126](), [.github/workflows/e2e.yaml:136-142](), [.github/workflows/integration.yaml:68-74]()

---

# Page: Unit & Integration Tests

# Unit & Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pkg/agent/cridockerd/cridockerd_test.go](pkg/agent/cridockerd/cridockerd_test.go)
- [pkg/agent/loadbalancer/config_test.go](pkg/agent/loadbalancer/config_test.go)
- [pkg/agent/loadbalancer/utility_test.go](pkg/agent/loadbalancer/utility_test.go)
- [pkg/etcd/resolver_test.go](pkg/etcd/resolver_test.go)
- [pkg/passwd/passwd_test.go](pkg/passwd/passwd_test.go)
- [pkg/util/token_test.go](pkg/util/token_test.go)
- [tests/client.go](tests/client.go)
- [tests/integration/Dockerfile.test](tests/integration/Dockerfile.test)
- [tests/integration/cacertrotation/cacertrotation_int_test.go](tests/integration/cacertrotation/cacertrotation_int_test.go)
- [tests/integration/certrotation/certrotation_int_test.go](tests/integration/certrotation/certrotation_int_test.go)
- [tests/integration/custometcdargs/custometcdargs_int_test.go](tests/integration/custometcdargs/custometcdargs_int_test.go)
- [tests/integration/dualstack/dualstack_int_test.go](tests/integration/dualstack/dualstack_int_test.go)
- [tests/integration/etcdrestore/etcd_restore_int_test.go](tests/integration/etcdrestore/etcd_restore_int_test.go)
- [tests/integration/etcdsnapshot/etcdsnapshot_int_test.go](tests/integration/etcdsnapshot/etcdsnapshot_int_test.go)
- [tests/integration/flannelipv6masq/flannelipv6masq_int_test.go](tests/integration/flannelipv6masq/flannelipv6masq_int_test.go)
- [tests/integration/flannelnone/flannelnone_int_test.go](tests/integration/flannelnone/flannelnone_int_test.go)
- [tests/integration/integration.go](tests/integration/integration.go)
- [tests/integration/kubeflags/kubeflags_test.go](tests/integration/kubeflags/kubeflags_test.go)
- [tests/integration/localstorage/localstorage_int_test.go](tests/integration/localstorage/localstorage_int_test.go)
- [tests/integration/longhorn/longhorn_int_test.go](tests/integration/longhorn/longhorn_int_test.go)
- [tests/integration/longhorn/testdata/longhorn.yaml](tests/integration/longhorn/testdata/longhorn.yaml)
- [tests/integration/secretsencryption/secretsencryption_int_test.go](tests/integration/secretsencryption/secretsencryption_int_test.go)
- [tests/integration/startup/startup_int_test.go](tests/integration/startup/startup_int_test.go)
- [tests/integration/test-runner.sh](tests/integration/test-runner.sh)

</details>



## Purpose and Scope

This page documents K3s's unit and integration testing infrastructure, focusing on the integration test framework [tests/integration/integration.go:1](), Ginkgo/Gomega testing patterns [tests/integration/startup/startup_int_test.go:11](), server lifecycle management utilities [tests/integration/integration.go:178](), and test execution flows. Unit tests validate individual package functionality across `pkg/`, while integration tests verify multi-component scenarios on a running K3s cluster. For E2E testing infrastructure using Vagrant VMs, see [E2E Testing Infrastructure](#6.3). For Docker-based multi-node testing, see [Docker-based Testing](#6.4). For test coverage reporting, see [Test Coverage & Reporting](#6.6).

Sources: [tests/integration/integration.go:1](), [tests/integration/startup/startup_int_test.go:11]()

## Test Architecture Overview

K3s employs a multi-layered testing approach with unit and integration test suites executed via GitHub Actions workflows. Integration tests rely on a shared test helper library (`tests/integration/integration.go`) that controls binary discovery, process groups, log piping, and cluster cleanup.

```mermaid
graph TB
    subgraph "Test Suites Code Space"
        Startup["startup_int_test.go<br/>\"startup tests\""]
        DualStack["dualstack_int_test.go<br/>\"dual stack\""]
        KubeFlags["kubeflags_test.go<br/>\"create a new cluster with kube-* flags\""]
        EtcdSnap["etcdsnapshot_int_test.go<br/>\"etcd snapshots\""]
        SecEnc["secretsencryption_int_test.go<br/>\"secrets encryption rotation\""]
        LocalStorage["localstorage_int_test.go<br/>\"local storage\""]
    end

    subgraph "Integration Helper Framework [tests/integration/integration.go]"
        FindBin["findK3sExecutable()"]
        StartSrv["K3sStartServer(inputArgs)"]
        CmdExec["K3sCmd(inputArgs)"]
        KillSrv["K3sKillServer(server)"]
        SearchLog["SearchK3sLog(server, target)"]
        LockTest["K3sTestLock()"]
    end

    subgraph "Kubernetes Client Utilities [tests/client.go]"
        CheckDep["CheckDefaultDeployments(kubeconfigFile)"]
        ParseNd["ParseNodes(kubeconfigFile)"]
        RunCmd["RunCommand(cmd)"]
    end

    Startup --> StartSrv
    DualStack --> StartSrv
    KubeFlags --> StartSrv
    EtcdSnap --> StartSrv
    SecEnc --> StartSrv
    LocalStorage --> StartSrv

    StartSrv --> FindBin
    StartSrv --> CmdExec
    Startup --> SearchLog
    Startup --> CheckDep
    DualStack --> RunCmd
    LocalStorage --> ParseNd
```

**Integration Test Architecture & Helper Flow**

Sources: [.github/workflows/integration.yaml:1-137](), [tests/integration/integration.go:39-241](), [tests/client.go:21-71]()

## Unit Testing System

### Test Structure & Execution

Unit tests reside in the `pkg/` directory tree, co-located with the code they test. Tests follow Go's standard naming convention with `_test.go` suffixes and are executed via `go test` filtering with `-run Unit`.

```mermaid
graph LR
    subgraph "Unit Test Execution"
        Checkout["Checkout Code"]
        SetupGo["Install Go (.github/actions/setup-go)"]
        RunUnit["go test -coverpkg ./pkg/...<br/>-coverprofile coverage.out<br/>./pkg/... -run Unit"]
        Cover["go tool cover -func coverage.out"]
        Upload["Upload to Codecov (flags: unittests)"]
    end
    
    Checkout --> SetupGo --> RunUnit --> Cover --> Upload
```

**Unit Test Workflow**

Sources: [.github/workflows/unitcoverage.yaml:29-55]()

### Module Validation Testing

The `test-mods` job validates that all Kubernetes dependency replacements in `go.mod` point to either `k8s.io/` or `github.com/k3s-io/` forks, ensuring proper fork management.

**Module Validation Logic**

```bash
# scripts/test-mods extracts k8s.io replacements
go mod edit --json | jq -r '.Replace[] | select(.Old.Path | contains("k8s.io/")) | .New.Path'
# Ensures all replacements point to k8s.io/ or github.com/k3s-io/
grep -vE '^(k8s.io/|github.com/k3s-io/)' | wc -l
```

Sources: [.github/workflows/unitcoverage.yaml:80-82](), [scripts/test-mods:1-10]()

Sources: [.github/workflows/unitcoverage.yaml:80-82](), [scripts/test-mods:1-10]()

## Integration Testing System

### Integration Test Framework & Helper Library (`tests/integration/integration.go`)

Integration tests are built around the test helper package `integration` (`tests/integration/integration.go`). This library provides primitives to locate binaries, manage server child processes, execute `k3s` subcommands, parse cluster state, and lock parallel test execution.

```mermaid
classDiagram
    class K3sServer {
        +exec.Cmd cmd
        +os.File log
    }

    class HelperFunctions {
        +findK3sExecutable() string
        +IsRoot() bool
        +IsExistingServer() bool
        +K3sCmd(inputArgs ...string) (string, error)
        +ServerArgsPresent(neededArgs []string) bool
        +K3sServerArgs() []string
        +SearchK3sLog(k3s *K3sServer, target string) (bool, error)
        +K3sTestLock() (int, error)
        +K3sStartServer(inputArgs ...string) (*K3sServer, error)
        +K3sStopServer(server *K3sServer) error
        +K3sKillServer(server *K3sServer) error
    }

    K3sServer <-- HelperFunctions : manages
```

**Integration Helper Classes and Functions**

Sources: [tests/integration/integration.go:34-241]()

### Key Functions and Server Lifecycle

- `findK3sExecutable()`: Locates the K3s binary by checking if an existing server is running or searching for `dist/artifacts/k3s` relative to the working directory [tests/integration/integration.go:39-62]().
- `K3sStartServer(inputArgs ...string)`: Acquires an exclusive file lock (`tests/integration/integration.go` `lockFile`), appends `server` to `inputArgs`, sets up a new process group via `syscall.SysProcAttr{Setpgid: true}`, redirects `Stdout` and `Stderr` to `k3s-log.txt`, and starts the process [tests/integration/integration.go:178-206]().
- `K3sCmd(inputArgs ...string)`: Runs arbitrary `k3s` subcommands (e.g. `etcd-snapshot`, `kubectl`) using `exec.Command` and returns combined output [tests/integration/integration.go:83-95]().
- `SearchK3sLog(k3s *K3sServer, target string)`: Opens the log file associated with `K3sServer` and scans lines for target strings [tests/integration/integration.go:156-171]().
- `K3sKillServer(server *K3sServer)`: Terminates the K3s server and its process group children (`k3s-killall.sh` equivalent) [tests/integration/integration.go:227-241]().

Sources: [tests/integration/integration.go:39-62](), [tests/integration/integration.go:83-95](), [tests/integration/integration.go:156-171](), [tests/integration/integration.go:178-206](), [tests/integration/integration.go:227-241]()

### Ginkgo & Gomega Test Suites

Integration tests use the Ginkgo BDD framework and Gomega matchers (`. "github.com/onsi/ginkgo/v2"` and `. "github.com/onsi/gomega"`). Suites define `BeforeSuite`, `Describe`, `When`, `It`, `BeforeEach`, `AfterEach`, and `AfterSuite` lifecycle hooks.

```mermaid
graph TB
    subgraph "Ginkgo Test Lifecycle"
        BS["BeforeSuite<br/>Acquire K3sTestLock()<br/>K3sStartServer(args...)"]
        Desc["Describe (\"suite name\", Ordered, func())"]
        BE["BeforeEach<br/>Validate existing server or skip"]
        WhenBlock["When (\"condition occurs\", func())"]
        ItBlock["It (\"asserts behavior\", func())<br/>Eventually(...).Should(Succeed())"]
        AE["AfterEach<br/>Check failed = CurrentSpecReport().Failed()"]
        AS["AfterSuite<br/>If failed: dump logs & resources<br/>K3sKillServer() & K3sCleanup()"]
    end

    BS --> Desc
    Desc --> BE
    BE --> WhenBlock
    WhenBlock --> ItBlock
    ItBlock --> AE
    AE --> AS
```

**Ginkgo Test Execution Lifecycle**

Sources: [tests/integration/startup/startup_int_test.go:23-72](), [tests/integration/dualstack/dualstack_int_test.go:23-70]()

### Representative Integration Test Suites

K3s includes a robust matrix of integration test suites covering critical control plane and storage operations:

| Suite Package | Description & Key Test Scenarios | Source Files |
|---------------|----------------------------------|--------------|
| **startup** | Validates default deployments, kine database setup (with/without TLS), cluster-init, invalid bootstrap tokens, and node IP flags. | [tests/integration/startup/startup_int_test.go:1-198]() |
| **dualstack** | Verifies IPv4/IPv6 dual-stack cluster-cidr and service-cidr setup, and pod dual-stack network assignment. | [tests/integration/dualstack/dualstack_int_test.go:1-75]() |
| **kubeflags** | Tests passthrough flags for `kube-apiserver`, `kube-controller-manager`, `kube-scheduler`, `kubelet`, `kube-proxy`, and component disabling. | [tests/integration/kubeflags/kubeflags_test.go:1-189]() |
| **etcdsnapshot** | Tests `etcd-snapshot save`, `ls`, `delete`, `prune`, custom snapshot names, compression, and permission validation. | [tests/integration/etcdsnapshot/etcdsnapshot_int_test.go:1-174]() |
| **secretsencryption** | Verifies secrets encryption enablement, key rotation stages (`prepare`, `rotate`, `reencrypt`), and disabling. | [tests/integration/secretsencryption/secretsencryption_int_test.go:1-168]() |
| **localstorage** | Tests local-path-provisioner PVC/PV creation, pod volume mounting, folder permissions (`0700` and `0777`), and non-root writes. | [tests/integration/localstorage/localstorage_int_test.go:1-119]() |
| **certrotation** | Validates `k3s certificate rotate` and `k3s certificate check`, verifying CA and serving certificate hash changes. | [tests/integration/certrotation/certrotation_int_test.go:1-114]() |
| **etcdrestore** | Tests creating workloads, saving snapshots, restoring via `--cluster-reset --cluster-reset-restore-path`, and validating restored state. | [tests/integration/etcdrestore/etcd_restore_int_test.go:1-136]() |
| **custometcdargs** | Verifies custom etcd arguments (e.g. `--etcd-arg=quota-backend-bytes=...`) render correctly in etcd config files. | [tests/integration/custometcdargs/custometcdargs_int_test.go:1-76]() |

Sources: [tests/integration/startup/startup_int_test.go:1-198](), [tests/integration/dualstack/dualstack_int_test.go:1-75](), [tests/integration/kubeflags/kubeflags_test.go:1-189](), [tests/integration/etcdsnapshot/etcdsnapshot_int_test.go:1-174](), [tests/integration/secretsencryption/secretsencryption_int_test.go:1-168](), [tests/integration/localstorage/localstorage_int_test.go:1-119](), [tests/integration/certrotation/certrotation_int_test.go:1-114](), [tests/integration/etcdrestore/etcd_restore_int_test.go:1-136](), [tests/integration/custometcdargs/custometcdargs_int_test.go:1-76]()

## Coverage Collection Mechanism

### Runtime Coverage Collection (`GOCOVERDIR`)

K3s leverages Go's native coverage instrumentation (`GOCOVERDIR`) during integration testing. Because integration tests run compiled K3s binaries as external processes, setting `GOCOVERDIR=/tmp/k3scov` allows the running binary to emit raw profile counters.

```mermaid
graph TB
    subgraph "Coverage Data Flow"
        SetEnv["export GOCOVERDIR=/tmp/k3scov"]
        RunSrv["K3sStartServer runs binary"]
        WriteCounters["Go runtime writes covcounters.* / covmeta.*"]
        Convert["go tool covdata textfmt -i /tmp/k3scov -o suite.out"]
        Upload["Upload to Codecov (flags: inttests)"]
    end

    SetEnv --> RunSrv --> WriteCounters --> Convert --> Upload
```

**Coverage Collection Flow**

Sources: [.github/workflows/integration.yaml:29](), [.github/workflows/integration.yaml:82-89]()

Sources: [.github/workflows/integration.yaml:29](), [.github/workflows/integration.yaml:82-89]()

## Test Failure Handling & Debugging

When tests fail in GitHub Actions:
- **Log Archiving**: Integration workflows upload server and pod logs (`tests/integration/${matrix.itest}/*log.txt`) on test failure [sources: .github/workflows/integration.yaml:68-74]().
- **Interactive Debugging**: Workflows integrate `upterm` to allow developers to attach to failing test runner runners for live inspection [sources: .github/workflows/integration.yaml:75-80]().

Sources: [.github/workflows/integration.yaml:68-80]()

---

# Page: E2E Testing Infrastructure

# E2E Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ADOPTERS.md](ADOPTERS.md)
- [scripts/build-upload](scripts/build-upload)
- [tests/e2e/README.md](tests/e2e/README.md)
- [tests/e2e/amd64_resource_files/dnsutils.yaml](tests/e2e/amd64_resource_files/dnsutils.yaml)
- [tests/e2e/amd64_resource_files/dualstack_clusterip.yaml](tests/e2e/amd64_resource_files/dualstack_clusterip.yaml)
- [tests/e2e/amd64_resource_files/dualstack_ingress.yaml](tests/e2e/amd64_resource_files/dualstack_ingress.yaml)
- [tests/e2e/amd64_resource_files/dualstack_nodeport.yaml](tests/e2e/amd64_resource_files/dualstack_nodeport.yaml)
- [tests/e2e/amd64_resource_files/local-path-provisioner.yaml](tests/e2e/amd64_resource_files/local-path-provisioner.yaml)
- [tests/e2e/amd64_resource_files/multus_test.yaml](tests/e2e/amd64_resource_files/multus_test.yaml)
- [tests/e2e/btrfs/btrfs_test.go](tests/e2e/btrfs/btrfs_test.go)
- [tests/e2e/dualstack/Vagrantfile](tests/e2e/dualstack/Vagrantfile)
- [tests/e2e/dualstack/dualstack_test.go](tests/e2e/dualstack/dualstack_test.go)
- [tests/e2e/embeddedmirror/Vagrantfile](tests/e2e/embeddedmirror/Vagrantfile)
- [tests/e2e/embeddedmirror/embeddedmirror_test.go](tests/e2e/embeddedmirror/embeddedmirror_test.go)
- [tests/e2e/externalip/Vagrantfile](tests/e2e/externalip/Vagrantfile)
- [tests/e2e/externalip/externalip_test.go](tests/e2e/externalip/externalip_test.go)
- [tests/e2e/multus/Vagrantfile](tests/e2e/multus/Vagrantfile)
- [tests/e2e/multus/multus-config.yaml](tests/e2e/multus/multus-config.yaml)
- [tests/e2e/multus/multus_test.go](tests/e2e/multus/multus_test.go)
- [tests/e2e/privateregistry/Vagrantfile](tests/e2e/privateregistry/Vagrantfile)
- [tests/e2e/privateregistry/privateregistry_test.go](tests/e2e/privateregistry/privateregistry_test.go)
- [tests/e2e/rootless/Vagrantfile](tests/e2e/rootless/Vagrantfile)
- [tests/e2e/rootless/rootless_test.go](tests/e2e/rootless/rootless_test.go)
- [tests/e2e/rotateca/Vagrantfile](tests/e2e/rotateca/Vagrantfile)
- [tests/e2e/rotateca/rotateca_test.go](tests/e2e/rotateca/rotateca_test.go)
- [tests/e2e/s3/Vagrantfile](tests/e2e/s3/Vagrantfile)
- [tests/e2e/s3/s3_test.go](tests/e2e/s3/s3_test.go)
- [tests/e2e/scripts/cleanup_vms.sh](tests/e2e/scripts/cleanup_vms.sh)
- [tests/e2e/scripts/init.sh](tests/e2e/scripts/init.sh)
- [tests/e2e/scripts/ipv6.sh](tests/e2e/scripts/ipv6.sh)
- [tests/e2e/scripts/latest_commit.sh](tests/e2e/scripts/latest_commit.sh)
- [tests/e2e/scripts/registry.sh](tests/e2e/scripts/registry.sh)
- [tests/e2e/scripts/run_tests.sh](tests/e2e/scripts/run_tests.sh)
- [tests/e2e/scripts/setup_rootless.sh](tests/e2e/scripts/setup_rootless.sh)
- [tests/e2e/secretsencryption/Vagrantfile](tests/e2e/secretsencryption/Vagrantfile)
- [tests/e2e/secretsencryption/secretsencryption_test.go](tests/e2e/secretsencryption/secretsencryption_test.go)
- [tests/e2e/secretsencryption_old/secretsencryption_test.go](tests/e2e/secretsencryption_old/secretsencryption_test.go)
- [tests/e2e/splitserver/Vagrantfile](tests/e2e/splitserver/Vagrantfile)
- [tests/e2e/splitserver/splitserver_test.go](tests/e2e/splitserver/splitserver_test.go)
- [tests/e2e/startup/Vagrantfile](tests/e2e/startup/Vagrantfile)
- [tests/e2e/startup/startup_test.go](tests/e2e/startup/startup_test.go)
- [tests/e2e/tailscale/Vagrantfile](tests/e2e/tailscale/Vagrantfile)
- [tests/e2e/tailscale/tailscale_test.go](tests/e2e/tailscale/tailscale_test.go)
- [tests/e2e/testutils.go](tests/e2e/testutils.go)
- [tests/e2e/vagrantdefaults.rb](tests/e2e/vagrantdefaults.rb)
- [tests/e2e/validatecluster/Vagrantfile](tests/e2e/validatecluster/Vagrantfile)
- [tests/e2e/validatecluster/validatecluster_test.go](tests/e2e/validatecluster/validatecluster_test.go)
- [tests/e2e/wasm/wasm_test.go](tests/e2e/wasm/wasm_test.go)

</details>



This document covers K3s's end-to-end (E2E) testing infrastructure, which provides comprehensive integration testing capabilities using Vagrant-managed virtual machines. The E2E framework validates full K3s cluster functionality across different operating systems and configurations.

For information about Docker-based integration testing, see [Docker-based Testing](#6.4). For test orchestration and CI integration, see [Conformance & Sonobuoy Testing](#6.5).

## Architecture Overview

The E2E testing infrastructure is built around Vagrant-managed virtual machines that provision real K3s clusters for testing. The framework uses the Ginkgo/Gomega BDD testing framework and supports both local development testing and CI/CD pipeline execution.

```mermaid
graph TB
    subgraph "Ginkgo Test Framework"
        DESCRIBE["Describe()"]
        CONTEXT["Context()"]
        IT["It()"]
        EVENTUALLY["Eventually()"]
    end
    
    subgraph "Code Entity Space: tests/e2e/testutils.go"
        TESTCONFIG["TestConfig struct"]
        VAGRANTNODE["VagrantNode struct"]
        NODEERROR["NodeError struct"]
    end
    
    subgraph "Cluster Management: tests/e2e/testutils.go"
        CREATECLUSTER["CreateCluster()"]
        CREATELOCALCLUSTER["CreateLocalCluster()"]
        DESTROYCLUSTER["DestroyCluster()"]
        GENNODEENVS["genNodeEnvs()"]
    end
    
    subgraph "VM Operations"
        VAGRANTUP["vagrant up"]
        VAGRANTPROVISION["vagrant provision"]
        VAGRANTSCP["vagrant scp"]
        VAGRANTSSH["vagrant ssh"]
    end
    
    subgraph "Node Operations"
        RUNCMDONNODE["RunCmdOnNode()"]
        FETCHNODEEXTERNALIP["FetchNodeExternalIP()"]
        GETJOURNALLOGS["GetJournalLogs()"]
        TAILPODLOGS["TailPodLogs()"]
    end
    
    DESCRIBE --> TESTCONFIG
    IT --> CREATECLUSTER
    IT --> CREATELOCALCLUSTER
    TESTCONFIG --> VAGRANTNODE
    CREATECLUSTER --> GENNODEENVS
    GENNODEENVS --> VAGRANTUP
    VAGRANTUP --> VAGRANTPROVISION
    CREATELOCALCLUSTER --> VAGRANTSCP
    VAGRANTNODE --> RUNCMDONNODE
    RUNCMDONNODE --> VAGRANTSSH
```

Sources: [tests/e2e/testutils.go:1-758](), [tests/e2e/validatecluster/validatecluster_test.go:1-361]()

## Core Testing Types and Structures

The E2E framework defines several key types that abstract cluster management and testing operations:

### VagrantNode Type

The `VagrantNode` type represents individual virtual machines in the test cluster. It provides methods for remote command execution via `vagrant ssh` [tests/e2e/testutils.go:21-42]():

```go
type VagrantNode struct {
	Name string
}
```

**Core Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `RunCmdOnNode()` | `func (v VagrantNode) RunCmdOnNode(cmd string) (string, error)` | Executes command via `vagrant ssh` with sudo and coverage injection [tests/e2e/testutils.go:27-42]() |
| `String()` | `func (n Node) String() string` | Returns string representation of node metadata [tests/e2e/testutils.go:81-83]() |

**Helper Functions:**

- `VagrantSlice(v []VagrantNode) []string`: Converts a slice of `VagrantNode` into a slice of node name strings [tests/e2e/testutils.go:44-50]().

Sources: [tests/e2e/testutils.go:21-50]()

### TestConfig Structure

The `TestConfig` struct manages cluster configuration, kubeconfig references, and node definitions [tests/e2e/testutils.go:52-61]():

```go
type TestConfig struct {
	Hardened       bool
	KubeconfigFile string
	Servers        []VagrantNode
	Agents         []VagrantNode
}
```

**Key Methods:**

- `AllNodes()`: Returns a combined slice of all server and agent `VagrantNode` instances [tests/e2e/testutils.go:59-61]().
- `Status()`: Returns a formatted summary string of the cluster configuration [tests/e2e/testutils.go:63-71]().

Sources: [tests/e2e/testutils.go:52-71]()

## Cluster Lifecycle Management

The framework provides primary cluster creation functions that handle the complete lifecycle from VM provisioning to K3s installation:

### Standard Cluster Creation

The `CreateCluster` function provisions clusters using released K3s versions or release channels specified via environment variables [tests/e2e/testutils.go:140-199]():

```mermaid
graph TD
    START["CreateCluster(nodeOS string, serverCount int, agentCount int)"]
    GENENVS["genNodeEnvs() - Generate VagrantNode structs and nodeEnvs"]
    ENVLOOP["Extract E2E_* environment variables"]
    VUP1["vagrant up serverNodes[0] with vagrant.log"]
    PARALLEL["errgroup.Go() - Parallel vagrant up for remaining servers and agents"]
    SLEEPNODE["Sleep between node provisioning (5s/30s)"]
    CHECKACTIVE["RunCmdOnNode: systemctl is-active k3s"]
    GENKUBECONFIG["GenKubeconfigFile(serverNodes[0].Name)"]
    RETURNTC["Return *TestConfig"]

    START --> GENENVS
    GENENVS --> ENVLOOP
    ENVLOOP --> VUP1
    VUP1 --> PARALLEL
    PARALLEL --> SLEEPNODE
    SLEEPNODE --> CHECKACTIVE
    CHECKACTIVE --> GENKUBECONFIG
    GENKUBECONFIG --> RETURNTC
```

Sources: [tests/e2e/testutils.go:118-199]()

### Local Development Cluster Creation

The `CreateLocalCluster` function provisions clusters using locally built K3s binaries from `../../../dist/artifacts/k3s` [tests/e2e/testutils.go:201-281]():

```mermaid
graph TD
    LOCALSTART["CreateLocalCluster(nodeOS string, serverCount int, agentCount int)"]
    GENENVS["genNodeEnvs()"]
    VUPNOPROV["vagrant up --no-provision for all nodes"]
    SCPBIN["scpK3sBinary() - vagrant scp dist/artifacts/k3s to /tmp/"]
    MVBIN["vagrant ssh - mv /tmp/k3s to /usr/local/bin/"]
    VPROV["vagrant provision in parallel with errgroup"]
    CHECKACTIVE["systemctl is-active k3s"]
    GENKUBECONFIG["GenKubeconfigFile()"]
    RETURNTC["Return *TestConfig"]

    LOCALSTART --> GENENVS
    GENENVS --> VUPNOPROV
    VUPNOPROV --> SCPBIN
    SCPBIN --> MVBIN
    MVBIN --> VPROV
    VPROV --> CHECKACTIVE
    CHECKACTIVE --> GENKUBECONFIG
    GENKUBECONFIG --> RETURNTC
```

Sources: [tests/e2e/testutils.go:201-281]()

## Test Suite Organization

The E2E testing framework includes specialized test suites under `tests/e2e/`:

| Test Suite Package | Test File | Primary Purpose |
|--------------------|-----------|-----------------|
| `validatecluster` | `validatecluster_test.go` | Core cluster startup, Node/Pod readiness, ClusterIP, NodePort, LoadBalancer, Ingress, DaemonSet [tests/e2e/validatecluster/validatecluster_test.go:33-178]() |
| `startup` | `startup_test.go` | Supervisor port configuration, SQLite-to-Etcd migration, container cleanup [tests/e2e/startup/startup_test.go:29-155]() |
| `s3` | `s3_test.go` | S3 mock integration, etcd-snapshot save/list/delete/prune via CLI and secrets [tests/e2e/s3/s3_test.go:28-152]() |
| `dualstack` | `dualstack_test.go` | IPv4/IPv6 dual-stack networking, ClusterIP/Ingress/NodePort, NetworkPolicies [tests/e2e/dualstack/dualstack_test.go:24-170]() |
| `secretsencryption` | `secretsencryption_test.go` | `secrets-encrypt rotate-keys`, enable/disable workflow [tests/e2e/secretsencryption/secretsencryption_test.go:27-199]() |
| `privateregistry` | `privateregistry_test.go` | Container registry deployment, image mirroring/pushing, deployment validation [tests/e2e/privateregistry/privateregistry_test.go:30-127]() |
| `embeddedmirror` | `embeddedmirror_test.go` | Spegel-based embedded registry mirror deployment and preloaded image tarballs [tests/e2e/embeddedmirror/embeddedmirror_test.go:28-134]() |
| `splitserver` | `splitserver_test.go` | Split topology with dedicated etcd nodes and control plane server nodes [tests/e2e/splitserver/splitserver_test.go:117-174]() |

Sources: [tests/e2e/validatecluster/validatecluster_test.go:1-361](), [tests/e2e/startup/startup_test.go:1-439](), [tests/e2e/s3/s3_test.go:1-171](), [tests/e2e/dualstack/dualstack_test.go:1-192](), [tests/e2e/secretsencryption/secretsencryption_test.go:1-216](), [tests/e2e/privateregistry/privateregistry_test.go:1-150](), [tests/e2e/embeddedmirror/embeddedmirror_test.go:1-207](), [tests/e2e/splitserver/splitserver_test.go:1-303]()

## Test Environment Provisioning

### Virtual Machine Configuration and Vagrantfiles

The framework uses Vagrant with providers like `libvirt` and `virtualbox` [tests/e2e/validatecluster/Vagrantfile:146-158](). The `tests/e2e/vagrantdefaults.rb` helper script provides OS configuration, install type resolution (`getInstallType`), hardened argument generation (`getHardenedArg`), database setup (`getDBType`), and Go coverage directory injection (`addCoverageDir`) [tests/e2e/vagrantdefaults.rb:1-136]().

Supported VM operating systems include `bento/ubuntu-24.04`, `opensuse/Leap-15.6.x86_64`, `bento/rockylinux-8`, and `bento/rockylinux-9` [tests/e2e/validatecluster/validatecluster_test.go:18-21]().

Sources: [tests/e2e/vagrantdefaults.rb:1-136](), [tests/e2e/validatecluster/Vagrantfile:1-173]()

## Utility Functions and Operations

### Log Collection and Debugging

When test specs fail (`AfterSuite` or `AfterEach` hooks), diagnostics are collected automatically, including journal logs, pod logs, network dumps, and kernel messages [tests/e2e/s3/s3_test.go:155-171](). When `E2E_GOCOVER` is enabled, coverage files from `/tmp/k3scov` are retrieved from nodes for coverage reporting [tests/e2e/testutils.go:28-32](), [tests/e2e/vagrantdefaults.rb:42-53]().

Sources: [tests/e2e/testutils.go:28-42](), [tests/e2e/vagrantdefaults.rb:42-53](), [tests/e2e/s3/s3_test.go:155-171]()

---

# Page: Docker-based Testing

# Docker-based Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/docker/autoimport/autoimport_test.go](tests/docker/autoimport/autoimport_test.go)
- [tests/docker/basics/basics_test.go](tests/docker/basics/basics_test.go)
- [tests/docker/bootstraptoken/bootstraptoken_test.go](tests/docker/bootstraptoken/bootstraptoken_test.go)
- [tests/docker/cacerts/cacerts_test.go](tests/docker/cacerts/cacerts_test.go)
- [tests/docker/conformance/conformance_test.go](tests/docker/conformance/conformance_test.go)
- [tests/docker/dualstack/dualstack_test.go](tests/docker/dualstack/dualstack_test.go)
- [tests/docker/etcd/etcd_test.go](tests/docker/etcd/etcd_test.go)
- [tests/docker/hardened/hardened_test.go](tests/docker/hardened/hardened_test.go)
- [tests/docker/lazypull/lazypull_test.go](tests/docker/lazypull/lazypull_test.go)
- [tests/docker/secretsencryption/secretsencryption_test.go](tests/docker/secretsencryption/secretsencryption_test.go)
- [tests/docker/skew/skew_test.go](tests/docker/skew/skew_test.go)
- [tests/docker/snapshotrestore/snapshotrestore_test.go](tests/docker/snapshotrestore/snapshotrestore_test.go)
- [tests/docker/test-helpers.go](tests/docker/test-helpers.go)
- [tests/docker/upgrade/upgrade_test.go](tests/docker/upgrade/upgrade_test.go)

</details>



## Purpose & Scope

This document covers the Docker-based end-to-end (E2E) testing infrastructure in K3s. These tests validate multi-node cluster scenarios, version upgrades, database backend compatibility, custom CA certificates, network policies, snapshots/restores, and Kubernetes conformance using containerized K3s instances orchestrated via Go and Ginkgo/Gomega.

Docker-based tests complement the Vagrant-based E2E tests (see [E2E Testing Infrastructure](#6.3)) by providing faster, more lightweight cluster provisioning inside Docker containers.

## Docker-in-Docker & Test Helper Architecture

The test suite relies heavily on helper functions and data structures defined in `tests/docker/test-helpers.go` to provision, configure, and teardown containerized test nodes.

### Core Structures: `TestConfig` and `DockerNode`

The primary configuration object is `TestConfig`, which embeds `testing.TB` and maintains the state of servers, agents, tokens, and temporary directories (`[tests/docker/test-helpers.go:22-36]()`). Each container instance is represented by a `DockerNode` struct (`[tests/docker/test-helpers.go:38-45]()`).

```mermaid
graph TD
    subgraph "Code Entity Space: tests/docker"
        TestConfigStruct["TestConfig<br/>- TB: testing.TB<br/>- TestDir: string<br/>- KubeconfigFile: string<br/>- Token: string<br/>- K3sImage: string<br/>- DBType: string<br/>- Servers: []DockerNode<br/>- Agents: []DockerNode<br/>- DualStack: bool"]
        DockerNodeStruct["DockerNode<br/>- TB: testing.TB<br/>- Name: string<br/>- IP: string<br/>- Port: int<br/>- URL: string"]
        NewTestConfigFn["NewTestConfig(tb, k3sImage)<br/>- Initializes temp dir<br/>- Generates random token"]
        ProvisionServersFn["ProvisionServers(numOfServers)<br/>- Allocates ports<br/>- Configures DB backends<br/>- Launches docker containers"]
        RunCmdOnNodeFn["RunCmdOnNode(cmd)<br/>- Executes docker exec on container"]
    end

    subgraph "Natural Language Space"
        ConfigCreation["Test Suite Initialization"]
        NodeProvisioning["Container Provisioning & Joining"]
        CommandExecution["Remote Command Execution"]
    end

    ConfigCreation --> NewTestConfigFn
    NewTestConfigFn --> TestConfigStruct
    NodeProvisioning --> ProvisionServersFn
    ProvisionServersFn --> DockerNodeStruct
    CommandExecution --> RunCmdOnNodeFn
    RunCmdOnNodeFn --> DockerNodeStruct
```
Sources: [tests/docker/test-helpers.go:22-88]()

## `systemd-node` Container Usage & Restarts

For test scenarios requiring system service management (such as server restarts, systemctl commands, upgrades, hard/soft reboots, or custom server configurations like `hardened`, `dualstack`, and `snapshotrestore`), K3s uses the `rancher/systemd-node` container image.

When `k3sImage == "rancher/systemd-node"`, the local K3s binary is bind-mounted directly into the container (`[tests/docker/test-helpers.go:179-196]()`):

```mermaid
sequenceDiagram
    participant Test as Ginkgo Test Suite
    participant Helper as TestConfig.ProvisionServers
    participant Docker as Docker Daemon
    participant Container as systemd-node Container

    Test->>Helper: NewTestConfig(tb, "rancher/systemd-node")
    Helper->>Docker: docker run -d --privileged --name server-0 ... rancher/systemd-node:v0.0.8 /usr/lib/systemd/systemd
    Docker-->>Container: Start systemd init system
    Helper->>Container: Bind mount dist/artifacts/k3s -> /usr/local/bin/k3s
    Helper->>Container: Exec mkdir -p /tmp/k3s-cov, /etc/rancher/k3s
    Helper->>Container: Write server configuration to /etc/rancher/k3s/config.yaml
    Container-->>Helper: Ready for service invocation (systemctl start k3s)
```
Sources: [tests/docker/test-helpers.go:58-62](), [tests/docker/test-helpers.go:179-214]()

## Test Matrix & Specialized Suites

K3s includes a rich catalog of Docker-based test suites under `tests/docker/`. Each suite exercises a distinct operational domain:

```mermaid
graph TB
    subgraph "Docker Test Suites (Natural Language Space)"
        Basics["basics_test.go<br/>Core functions, airgap images, binaries"]
        Skew["skew_test.go<br/>Version skew between server & agent"]
        Upgrade["upgrade_test.go<br/>In-place upgrade with persistent volumes"]
        CACerts["cacerts_test.go<br/>Custom CA certificates generation & mounting"]
        Etcd["etcd_test.go<br/>3-server HA cluster & split-role clusters"]
        LazyPull["lazypull_test.go<br/>Stargz snapshotter / lazy image pulling"]
        Hardened["hardened_test.go<br/>Security hardening profiles & network policies"]
        BootstrapToken["bootstraptoken_test.go<br/>Dynamic bootstrap token creation & joining"]
        Conformance["conformance_test.go<br/>Hydrophone Kubernetes E2E conformance"]
        DualStack["dualstack_test.go<br/>IPv4/IPv6 dual-stack networking"]
        SnapshotRestore["snapshotrestore_test.go<br/>Etcd snapshot, S3 backup, and cluster reset"]
    end

    subgraph "Execution Engine"
        Ginkgo["Ginkgo / Gomega Test Framework"]
    end

    Basics --> Ginkgo
    Skew --> Ginkgo
    Upgrade --> Ginkgo
    CACerts --> Ginkgo
    Etcd --> Ginkgo
    LazyPull --> Ginkgo
    Hardened --> Ginkgo
    BootstrapToken --> Ginkgo
    Conformance --> Ginkgo
    DualStack --> Ginkgo
    SnapshotRestore --> Ginkgo
```
Sources: [tests/docker/skew/skew_test.go:23-27](), [tests/docker/upgrade/upgrade_test.go:28-32](), [tests/docker/cacerts/cacerts_test.go:22-26](), [tests/docker/etcd/etcd_test.go:18-22](), [tests/docker/lazypull/lazypull_test.go:19-23](), [tests/docker/basics/basics_test.go:20-24](), [tests/docker/hardened/hardened_test.go:18-22](), [tests/docker/bootstraptoken/bootstraptoken_test.go:18-22](), [tests/docker/conformance/conformance_test.go:26-30](), [tests/docker/dualstack/dualstack_test.go:20-24](), [tests/docker/snapshotrestore/snapshotrestore_test.go:23-28]()

### Summary of Test Suites

| Suite Name | Directory / File | Description & Key Assertions |
|------------|------------------|------------------------------|
| **basics** | `tests/docker/basics/basics_test.go` | Provisions 1 server and 1 agent; validates `kubectl`, `ctr`, `crictl` binaries and verifies airgap image list parity (`[tests/docker/basics/basics_test.go:28-69]()`). |
| **skew** | `tests/docker/skew/skew_test.go` | Tests version skew compatibility between newer/older servers and agents (`[tests/docker/skew/skew_test.go:48-130]`). |
| **upgrade** | `tests/docker/upgrade/upgrade_test.go` | Tests in-place upgrade from latest stable release to current commit build, verifying ClusterIP, NodePort, LoadBalancer, and Ingress (`[tests/docker/upgrade/upgrade_test.go:34-166]()`). |
| **cacerts** | `tests/docker/cacerts/cacerts_test.go` | Tests custom CA certificates generation via `generate-custom-ca-certs.sh` and mounts them into server nodes (`[tests/docker/cacerts/cacerts_test.go:30-84]()`). |
| **etcd** | `tests/docker/etcd/etcd_test.go` | Validates 3-server HA clusters and split-role clusters (dedicated etcd vs control-plane nodes) (`[tests/docker/etcd/etcd_test.go:24-68]()`). |
| **lazypull** | `tests/docker/lazypull/lazypull_test.go` | Tests stargz snapshotter integration and lazy image pulling (`[tests/docker/lazypull/lazypull_test.go:25-67]()`). |
| **hardened** | `tests/docker/hardened/hardened_test.go` | Tests PSS admission control, audit logging, custom cipher suites, and network policies (`[tests/docker/hardened/hardened_test.go:24-115]()`). |
| **bootstraptoken** | `tests/docker/bootstraptoken/bootstraptoken_test.go` | Dynamically creates bootstrap tokens via `k3s token create` and joins agent nodes (`[tests/docker/bootstraptoken/bootstraptoken_test.go:24-57]()`). |
| **conformance** | `tests/docker/conformance/conformance_test.go` | Executes Kubernetes conformance tests using `hydrophone` across SQLite, etcd, MySQL, and Postgres backends (`[tests/docker/conformance/conformance_test.go:32-118]()`). |
| **dualstack** | `tests/docker/dualstack/dualstack_test.go` | Validates IPv4/IPv6 dual-stack networking, pod/node IPs, ClusterIP, NodePort, and Ingress (`[tests/docker/dualstack/dualstack_test.go:26-155]()`). |
| **snapshotrestore** | `tests/docker/snapshotrestore/snapshotrestore_test.go` | Exercises etcd snapshot creation, S3 mock upload, cluster reset restore (`k3s server --cluster-reset`), and node rejoin (`[tests/docker/snapshotrestore/snapshotrestore_test.go:36-178]()`). |

Sources: [tests/docker/basics/basics_test.go:28-69](), [tests/docker/skew/skew_test.go:48-130](), [tests/docker/upgrade/upgrade_test.go:34-166](), [tests/docker/cacerts/cacerts_test.go:30-84](), [tests/docker/etcd/etcd_test.go:24-68](), [tests/docker/lazypull/lazypull_test.go:25-67](), [tests/docker/hardened/hardened_test.go:24-115](), [tests/docker/bootstraptoken/bootstraptoken_test.go:24-57](), [tests/docker/conformance/conformance_test.go:32-118](), [tests/docker/dualstack/dualstack_test.go:26-155](), [tests/docker/snapshotrestore/snapshotrestore_test.go:36-178]()

Sources: [tests/docker/test-helpers.go:1-214](), [tests/docker/skew/skew_test.go:1-146](), [tests/docker/upgrade/upgrade_test.go:1-167](), [tests/docker/cacerts/cacerts_test.go:1-110](), [tests/docker/etcd/etcd_test.go:1-84](), [tests/docker/lazypull/lazypull_test.go:1-140](), [tests/docker/basics/basics_test.go:1-124](), [tests/docker/hardened/hardened_test.go:1-129](), [tests/docker/bootstraptoken/bootstraptoken_test.go:1-74](), [tests/docker/conformance/conformance_test.go:1-147](), [tests/docker/dualstack/dualstack_test.go:1-178](), [tests/docker/snapshotrestore/snapshotrestore_test.go:1-252]()

---

# Page: Conformance & Sonobuoy Testing

# Conformance & Sonobuoy Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build-tests-sonobuoy](scripts/build-tests-sonobuoy)
- [tests/integration/README.md](tests/integration/README.md)
- [tests/perf/Makefile](tests/perf/Makefile)
- [tests/perf/agents/files/pool_worker_userdata.tmpl](tests/perf/agents/files/pool_worker_userdata.tmpl)
- [tests/perf/agents/main.tf](tests/perf/agents/main.tf)
- [tests/perf/agents/variables.tf](tests/perf/agents/variables.tf)
- [tests/perf/scripts/config](tests/perf/scripts/config)
- [tests/perf/scripts/perf](tests/perf/scripts/perf)
- [tests/perf/scripts/test](tests/perf/scripts/test)
- [tests/perf/server/data.tf](tests/perf/server/data.tf)
- [tests/perf/server/files/server_userdata.tmpl](tests/perf/server/files/server_userdata.tmpl)
- [tests/perf/server/files/worker_userdata.tmpl](tests/perf/server/files/worker_userdata.tmpl)
- [tests/perf/server/main.tf](tests/perf/server/main.tf)
- [tests/perf/server/variables.tf](tests/perf/server/variables.tf)

</details>



## Purpose and Scope

This page documents K3s's Kubernetes conformance testing strategy, Sonobuoy plugin integration, and performance/scale test harnesses. Conformance testing validates that K3s adheres to the Kubernetes API specification and behaves correctly as a certified distribution. K3s uses the CNCF's Sonobuoy tool to execute integration and conformance test suites, alongside Terraform-based AWS performance test harnesses for load and density testing.

For general testing strategy, see [Testing Strategy Overview](#6.1). For other test types, see [Unit & Integration Tests](#6.2), [E2E Testing Infrastructure](#6.3), and [Docker-based Testing](#6.4).

Sources: [tests/integration/README.md:1-48](), [scripts/build-tests-sonobuoy:1-72]()

---

## Sonobuoy Plugin Integration & Custom Test Containers

K3s wraps integration and conformance test suites into custom container images that can be executed inside a live cluster using Sonobuoy. The build and packaging mechanics are defined in `scripts/build-tests-sonobuoy`.

### Sonobuoy Plugin Generation Flow

The script compiles all Ginkgo-based integration tests (`*_int_test.go`), builds a test container image (`k3s-int-tests`), and generates a Sonobuoy plugin manifest with custom host network settings and volume mounts for K3s configuration directories.

```mermaid
graph TB
    subgraph "Sonobuoy Plugin Build Pipeline"
        FindTests["Find *_int_test.go under /pkg and /tests"] --> CompileTests["go test -c -ldflags ... -o dist/artifacts/k3s-integration-*.test"]
        CompileTests --> BuildDocker["docker build -f ./tests/integration/Dockerfile.test -t k3s-int-tests ."]
        BuildDocker --> SaveDocker["docker save k3s-int-tests -o dist/artifacts/k3s-int-tests.tar"]
        SaveDocker --> ImportImage["Import tar into K3s containerd runtime<br/>(/var/lib/rancher/k3s/agent/images/)"]
        ImportImage --> GenPlugin["sonobuoy gen plugin --image k3s-int-tests ..."]
        GenPlugin --> InjectSpecs["Inject hostNetwork, hostPath volumes<br/>(/var/lib/rancher/k3s/ and /etc/rancher/k3s/)"]
        InjectSpecs --> FinalManifest["Output: dist/artifacts/k3s-int-tests.yaml"]
    end
```

### PodSpec and Volume Mount Modifications
The generated Sonobuoy plugin definition requires access to the host's K3s state and configuration files. The build script injects specific `hostPath` volumes and mount specifications:
- `/var/lib/rancher/k3s/`: Mounted to access runtime data and embedded container runtime sockets [scripts/build-tests-sonobuoy:43-58]()
- `/etc/rancher/k3s/`: Mounted to access `k3s.yaml` for administrative `KUBECONFIG` access [scripts/build-tests-sonobuoy:43-58]()

Sources: [scripts/build-tests-sonobuoy:1-72](), [tests/integration/README.md:38-48]()

---

## Conformance & Integration Execution via Sonobuoy

Once the Sonobuoy plugin manifest is generated, test operators deploy and retrieve results using standard Sonobuoy CLI workflows against an existing K3s cluster.

### Execution Commands

```bash
# Build the Sonobuoy plugin package
./scripts/build-tests-sonobuoy

# Run the Sonobuoy test plugin
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml sonobuoy run --plugin ./dist/artifacts/k3s-int-tests.yaml

# Check status, retrieve, and parse results
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml sonobuoy status
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml sonobuoy retrieve
sudo KUBECONFIG=/etc/rancher/k3s/k3s.yaml sonobuoy results <TAR_FILE>
```

Sources: [tests/integration/README.md:38-48]()

---

## Performance and Scale Test Harnesses

To validate K3s under high density and heavy workload pressure, K3s maintains an automated performance testing infrastructure located under `tests/perf/`. This test harness provisions fully configured AWS environments using Terraform and runs Kubernetes `clusterloader` benchmarks.

### Architecture of the Performance Test Harness

```mermaid
graph TB
    subgraph "Performance Test Infrastructure (tests/perf/)"
        Config["scripts/config<br/>Cluster name, DB engine, Node counts"] --> PerfScript["scripts/perf<br/>init, apply, destroy, info"]
        
        PerfScript --> ServerTF["server/main.tf<br/>AWS VPC, NLB, RDS/ETCD, K3s Servers"]
        PerfScript --> AgentsTF["agents/main.tf<br/>AWS Auto Scaling Group, K3s Agents"]
        
        ServerTF --> ServerUserData["server/files/server_userdata.tmpl<br/>Cloud-init: sysctl tuning, K3s bootstrap"]
        AgentsTF --> AgentUserData["agents/files/pool_worker_userdata.tmpl<br/>Cloud-init: file limits, K3s agent join"]
        
        ServerTF --> ClusterLoader["scripts/test<br/>Run clusterloader container with Prometheus"]
    end
```

### Provisioning Workflow (`tests/perf/scripts/perf`)
The orchestration script manages the Terraform lifecycle for servers and worker pools:
- **`init`**: Initializes Terraform working directories for both `server` and `agents` modules [tests/perf/scripts/perf:11-17]()
- **`config`**: Dynamically generates `variables.tfvars` containing cluster secrets, instance types, DB configurations, and FQDN settings [tests/perf/scripts/perf:49-95]()
- **`apply`**: Deploys the control plane stack first, pauses for initialization, then provisions the agent node pool [tests/perf/scripts/perf:19-35]()
- **`destroy`**: Tears down cloud infrastructure completely [tests/perf/scripts/perf:116-123]()

Sources: [tests/perf/scripts/perf:1-136](), [tests/perf/server/main.tf:1-186](), [tests/perf/agents/main.tf:1-83]()

### System Kernel Tuning for Scale

Cloud-init templates (`server_userdata.tmpl`, `worker_userdata.tmpl`, and `pool_worker_userdata.tmpl`) apply aggressive kernel and system tuning parameters to support high node counts and heavy socket pressure:
- Increases neighbor table garbage collection thresholds (`gc_thresh3 = 16384`, `gc_thresh2 = 8192`, `gc_thresh1 = 4096`) [tests/perf/server/files/server_userdata.tmpl:43-47]()
- Raises file descriptor limits (`fs.file-max = 12000500`, `fs.nr_open = 20000500`, `ulimit -n 20000000`) [tests/perf/server/files/server_userdata.tmpl:48-55]()
- Optimizes TCP memory and queue limits (`net.ipv4.tcp_mem`, `net.core.rmem_max`, `net.core.wmem_max`) [tests/perf/server/files/server_userdata.tmpl:50-54]()
- Disables systemd journal rate limiting to prevent log throttling during intensive testing [tests/perf/server/files/server_userdata.tmpl:63-65]()

Sources: [tests/perf/server/files/server_userdata.tmpl:42-75](), [tests/perf/server/files/worker_userdata.tmpl:8-26](), [tests/perf/agents/files/pool_worker_userdata.tmpl:8-30]()

### Clusterloader Execution (`tests/perf/scripts/test`)
Once infrastructure is online, `tests/perf/scripts/test` executes load and density tests via the `husseingalal/clusterloader` container:
- **`test_load()`**: Runs load test configurations against the cluster using an integrated Prometheus server for metrics scraping [tests/perf/scripts/test:3-21]()
- **`test_density()`**: Executes pod density benchmarks to measure scheduling throughput and node resource saturation [tests/perf/scripts/test:23-41]()

Sources: [tests/perf/scripts/test:1-52]()

---

# Page: Test Coverage & Reporting

# Test Coverage & Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codecov.yml](.github/.codecov.yml)
- [.github/workflows/airgap.yaml](.github/workflows/airgap.yaml)
- [.github/workflows/build-k3s.yaml](.github/workflows/build-k3s.yaml)
- [.github/workflows/e2e.yaml](.github/workflows/e2e.yaml)
- [.github/workflows/install.yaml](.github/workflows/install.yaml)
- [.github/workflows/integration.yaml](.github/workflows/integration.yaml)
- [.github/workflows/nightly-install.yaml](.github/workflows/nightly-install.yaml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/unitcoverage.yaml](.github/workflows/unitcoverage.yaml)
- [.github/workflows/updatecli.yaml](.github/workflows/updatecli.yaml)
- [scripts/build](scripts/build)
- [scripts/download](scripts/download)
- [scripts/package-cli](scripts/package-cli)
- [scripts/validate](scripts/validate)
- [scripts/version.sh](scripts/version.sh)

</details>



## Purpose and Scope

This document details K3s's test coverage collection mechanisms, report generation workflows, and integration with Codecov. It covers build-time binary instrumentation using Go's native coverage capabilities, collection processes across unit, integration, and end-to-end test execution pipelines, and aggregation into Codecov via GitHub Actions.

For related testing frameworks and execution details, see [Testing Strategy Overview](#6.1).

Sources: [.github/workflows/unitcoverage.yaml:1-50](), [.github/workflows/integration.yaml:1-107](), [.github/workflows/e2e.yaml:1-155]()

## Coverage Collection Architecture

K3s implements a multi-stage coverage collection strategy. Binaries are instrumented at build time when coverage collection is enabled, allowing execution environments (unit tests, integration test suites, and E2E vagrant clusters) to write raw execution profile data that is subsequently converted and uploaded.

```mermaid
graph TB
    subgraph "Build Phase"
        WorkflowCall["build-k3s.yaml workflow"]
        BuildScript["scripts/build with GOCOVER=1"]
        InstrumentedBinary["Instrumented k3s binary<br/>(-cover flag)"]
        
        WorkflowCall --> BuildScript
        BuildScript --> InstrumentedBinary
    end
    
    subgraph "Test Execution Phase"
        UnitJob["Unit Tests<br/>unitcoverage.yaml"]
        IntJob["Integration Tests<br/>integration.yaml"]
        E2EJob["E2E Tests<br/>e2e.yaml"]
        
        InstrumentedBinary --> IntJob
        InstrumentedBinary --> E2EJob
    end
    
    subgraph "Data Generation and Conversion"
        UnitCov["coverage.out<br/>(-coverprofile)"]
        IntCov["GOCOVERDIR=/tmp/k3scov<br/>covdata textfmt"]
        E2ECov["coverage.out<br/>(E2E_GOCOVER=true)"]
        
        UnitJob --> UnitCov
        IntJob --> IntCov
        E2EJob --> E2ECov
    end
    
    subgraph "Codecov Upload"
        CodecovAction["codecov/codecov-action@v5"]
        
        UnitCov --> CodecovAction
        IntCov --> CodecovAction
        E2ECov --> CodecovAction
    end
```

Sources: [.github/workflows/build-k3s.yaml:19-23](), [.github/workflows/unitcoverage.yaml:40-50](), [.github/workflows/integration.yaml:29-106](), [.github/workflows/e2e.yaml:136-155]()

## Build-Time Instrumentation (`scripts/build`)

To collect runtime coverage from binaries running as long-lived server or agent processes (such as in integration and E2E tests), K3s binaries must be compiled with Go coverage instrumentation enabled.

The build workflow `.github/workflows/build-k3s.yaml` accepts a `test-coverage` boolean input, which sets the `GOCOVER` environment variable during containerized compilation [.github/workflows/build-k3s.yaml:19-23](). Inside `scripts/build`, if `GOCOVER` is non-empty, Go compiler flags and build tags are modified [scripts/build:102-105]():

```bash
if [ -n "${GOCOVER}" ]; then
    BLDFLAGS="-cover"
    TAGS="cover $TAGS"
fi
```

This injects runtime code coverage tracking hooks into the compiled `bin/k3s` binary and associated multicall binaries.

```mermaid
graph LR
    subgraph "Code Entity Space"
        BuildK3sYaml[".github/workflows/build-k3s.yaml"]
        ScriptsBuild["scripts/build"]
        BinK3s["bin/k3s binary"]
    end
    
    subgraph "Build Parameters"
        InputCover["inputs.test-coverage = true"]
        GoCoverVar["GOCOVER=1"]
        BuildFlags["BLDFLAGS=-cover<br/>TAGS=cover"]
    end
    
    InputCover --> BuildK3sYaml
    BuildK3sYaml --> GoCoverVar
    GoCoverVar --> ScriptsBuild
    ScriptsBuild --> BuildFlags
    BuildFlags --> BinK3s
```

Sources: [.github/workflows/build-k3s.yaml:19-23](), [scripts/build:102-105]()

## Unit Test Coverage Collection

Unit tests validate individual packages using Go's native test coverage tooling without requiring binary instrumentation.

As defined in `.github/workflows/unitcoverage.yaml`, unit tests execute on Linux and Windows runners [.github/workflows/unitcoverage.yaml:29-50]():

```bash
go test -coverpkg ./pkg/... -coverprofile coverage.out ./pkg/... -run Unit
go tool cover -func coverage.out
```

- `-coverpkg ./pkg/...`: Measures coverage across all packages in `./pkg/...`.
- `-coverprofile coverage.out`: Outputs raw profiling data to `coverage.out`.
- `-run Unit`: Filters test execution to unit-level tests.

The resulting `coverage.out` file is uploaded to Codecov with the `unittests` flag.

```mermaid
graph TB
    subgraph "Code Entity Space"
        UnitWorkflow[".github/workflows/unitcoverage.yaml"]
        GoTest["go test -coverpkg ./pkg/..."]
        CoverProfile["coverage.out"]
        CodecovAction["codecov-action@v5"]
    end
    
    UnitWorkflow --> GoTest
    GoTest --> CoverProfile
    CoverProfile --> CodecovAction
```

Sources: [.github/workflows/unitcoverage.yaml:29-50]()

## Integration Test Coverage Collection

Integration tests execute against live K3s server and agent instances. Coverage collection is managed via the `GOCOVERDIR` environment variable pointing to `/tmp/k3scov`.

In `.github/workflows/integration.yaml`, integration test jobs define `GOCOVERDIR: /tmp/k3scov` and execute test suites via `go test` with `-ginkgo.v` [.github/workflows/integration.yaml:29-90]().

After test execution, raw binary coverage counters are converted into text format using `go tool covdata textfmt` [.github/workflows/integration.yaml:98-99]():

```bash
go tool covdata textfmt -i $GOCOVERDIR -o ${{ matrix.itest }}.out
```

The generated test-specific output file (`${{ matrix.itest }}.out`) is uploaded to Codecov with the `inttests` flag [.github/workflows/integration.yaml:100-106]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        IntWorkflow[".github/workflows/integration.yaml"]
        GoTestCmd["go test ./tests/integration/..."]
        GoCoverDir["GOCOVERDIR=/tmp/k3scov"]
        CovdataTool["go tool covdata textfmt"]
        TestOut["${{ matrix.itest }}.out"]
        CodecovAction["codecov-action@v5"]
    end
    
    IntWorkflow --> GoCoverDir
    GoCoverDir --> GoTestCmd
    GoTestCmd --> CovdataTool
    CovdataTool --> TestOut
    TestOut --> CodecovAction
```

Sources: [.github/workflows/integration.yaml:29-106]()

## End-to-End (E2E) Test Coverage Collection

E2E tests run across distributed environments (Vagrant virtual machines and Docker nodes). As configured in `.github/workflows/e2e.yaml`, E2E test execution sets `E2E_GOCOVER: "true"` and invokes Ginkgo test suites [.github/workflows/e2e.yaml:135-141]():

```bash
ginkgo run -v -timeout=45m ./tests/e2e/${{ matrix.etest }}/ -- -ci -local
```

During E2E test runs, nodes execute instrumented K3s binaries, accumulating coverage data in `/tmp/k3scov`. Upon completion, coverage data files (`coverage.out`) from each scenario matrix entry are uploaded to Codecov under the `e2etests` flag [.github/workflows/e2e.yaml:149-155]().

Sources: [.github/workflows/e2e.yaml:135-155]()

## Codecov Integration & Reporting

K3s uses `codecov/codecov-action@v5` across unit, integration, and E2E workflows to submit coverage reports. Codecov aggregates these submissions using distinct flags to separate metrics across test tiers.

| Workflow File | Test Flag | Target Artifacts | Purpose |
|---------------|-----------|------------------|---------|
| `.github/workflows/unitcoverage.yaml` | `unittests` | `./coverage.out` | Package-level unit test coverage |
| `.github/workflows/integration.yaml` | `inttests` | `./*.out` | Service-level integration test coverage |
| `.github/workflows/e2e.yaml` | `e2etests` | `tests/e2e/${{ matrix.etest }}/coverage.out` | Distributed cluster E2E test coverage |

```mermaid
graph TB
    subgraph "Codecov Reporting Pipeline"
        UnitWorkflow[".github/workflows/unitcoverage.yaml"]
        IntWorkflow[".github/workflows/integration.yaml"]
        E2EWorkflow[".github/workflows/e2e.yaml"]
        
        CodecovAction["codecov/codecov-action@v5<br/>token: CODECOV_TOKEN"]
        
        CodecovAPI["Codecov Platform<br/>(Merge & Report)"]
        
        UnitWorkflow -->|flags: unittests| CodecovAction
        IntWorkflow -->|flags: inttests| CodecovAction
        E2EWorkflow -->|flags: e2etests| CodecovAction
        
        CodecovAction --> CodecovAPI
    end
```

Sources: [.github/workflows/unitcoverage.yaml:44-50](), [.github/workflows/integration.yaml:100-106](), [.github/workflows/e2e.yaml:149-155]()

---

# Page: CLI Interface & Commands

# CLI Interface & Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/completion/main.go](cmd/completion/main.go)
- [cmd/etcdsnapshot/main.go](cmd/etcdsnapshot/main.go)
- [cmd/k3s/main.go](cmd/k3s/main.go)
- [cmd/server/main.go](cmd/server/main.go)
- [main.go](main.go)
- [pkg/cli/cmds/completion.go](pkg/cli/cmds/completion.go)
- [pkg/cli/cmds/config.go](pkg/cli/cmds/config.go)
- [pkg/cli/cmds/etcd_snapshot.go](pkg/cli/cmds/etcd_snapshot.go)
- [pkg/cli/cmds/log.go](pkg/cli/cmds/log.go)
- [pkg/cli/cmds/root.go](pkg/cli/cmds/root.go)
- [pkg/cli/completion/completion.go](pkg/cli/completion/completion.go)
- [pkg/cli/etcdsnapshot/etcd_snapshot.go](pkg/cli/etcdsnapshot/etcd_snapshot.go)

</details>



K3s provides a comprehensive command-line interface built on a multicall binary architecture. A single executable, `k3s`, implements all functionality including server operations, agent operations, and utility commands. The binary behavior changes based on how it is invoked—either through symlinks or subcommands [cmd/k3s/main.go:34-44](). This page provides a high-level overview of the CLI structure and available commands.

For detailed information, refer to the child pages:
- [Multicall Interface & Execution](#7.1) — Document how k3s dispatches to kubectl/crictl/ctr and internal commands via multicall
- [Server & Agent Commands](#7.2) — Document k3s server and k3s agent command-line flags, config file parsing, and logging options
- [ETCD Snapshot Commands](#7.3) — Document etcd-snapshot subcommands: save, delete, list, prune
- [Certificate, Token & Secrets Commands](#7.4) — Document certificate rotation, token management, and secrets encryption commands

## Multicall Binary Architecture & Execution

K3s implements a multicall binary pattern where a single executable contains all functionality but changes behavior based on its invocation name or the subcommand provided [cmd/k3s/main.go:34-44](). The multicall dispatch logic inspects `os.Args[0]` and routes execution either to external tools (`kubectl`, `crictl`, `ctr`) or internal command handlers (`k3s server`, `k3s agent`, `k3s etcd-snapshot`, etc.) [cmd/k3s/main.go:41-93]().

```mermaid
graph TB
    Main["main() / cmd/k3s/main.go"] --> CheckArgs["Check os.Args[0] & Subcommands"]
    CheckArgs -->|"Symlink Alias"| RunCLIs["runCLIs() / externalCLI()"]
    CheckArgs -->|"Subcommand"| App["cmds.NewApp()"]
    App --> Server["cmds.NewServerCommand()"]
    App --> Agent["cmds.NewAgentCommand()"]
    App --> Etcd["cmds.NewEtcdSnapshotCommands()"]
    App --> Token["cmds.NewTokenCommands()"]
    App --> Cert["cmds.NewCertCommands()"]
```

For a deep dive into binary extraction, symlink handling, and multicall dispatch mechanics, see [Multicall Interface & Execution](#7.1).

Sources: [cmd/k3s/main.go:34-93]()

## Server & Agent Commands

The core runtime commands for K3s are `k3s server` and `k3s agent`. These commands initialize the control plane or node agent respectively, parsing configuration flags, environment variables, and configuration files [pkg/cli/cmds/root.go:33-48](). Both commands support extensive flag definitions and integrate with the centralized configuration system [cmd/server/main.go:58-65]().

For detailed documentation on command-line flags, configuration file parsing (`/etc/rancher/k3s/config.yaml`), and logging options, see [Server & Agent Commands](#7.2).

Sources: [pkg/cli/cmds/root.go:33-48](), [cmd/server/main.go:58-65]()

## ETCD Snapshot Commands

For clusters using embedded etcd, K3s provides an `etcd-snapshot` subcommand group to manage database backups [pkg/cli/cmds/etcd_snapshot.go:167-201](). Operators can perform on-demand backups, list available snapshots in multiple formats (`json`, `yaml`, `table`), delete snapshots, and prune older snapshots according to retention policies [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-201]().

For detailed documentation on etcd snapshot subcommands (`save`, `delete`, `ls`/`list`, `prune`) and S3 integration, see [ETCD Snapshot Commands](#7.3).

Sources: [pkg/cli/cmds/etcd_snapshot.go:167-201](), [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-201]()

## Certificate, Token & Secrets Commands

K3s provides specialized management commands for security primitives, including certificate lifecycle operations (`k3s certificate`), cluster token management (`k3s token`), and encryption at rest for Kubernetes secrets (`k3s secrets-encrypt`) [cmd/server/main.go:66-92](). These subcommands allow administrators to rotate certificates, manage join tokens, and enable or re-encrypt secrets stored in the datastore.

For comprehensive details on certificate rotation, token generation/rotation, and secrets encryption workflows, see [Certificate, Token & Secrets Commands](#7.4).

Sources: [cmd/server/main.go:66-92]()

---

# Page: Multicall Interface & Execution

# Multicall Interface & Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/ctr/main.go](cmd/ctr/main.go)
- [cmd/etcdsnapshot/main.go](cmd/etcdsnapshot/main.go)
- [cmd/k3s/main.go](cmd/k3s/main.go)
- [cmd/server/main.go](cmd/server/main.go)
- [main.go](main.go)
- [pkg/cli/cmds/crictl.go](pkg/cli/cmds/crictl.go)
- [pkg/cli/cmds/ctr.go](pkg/cli/cmds/ctr.go)
- [pkg/cli/cmds/etcd_snapshot.go](pkg/cli/cmds/etcd_snapshot.go)
- [pkg/cli/crictl/crictl.go](pkg/cli/crictl/crictl.go)
- [pkg/cli/ctr/ctr.go](pkg/cli/ctr/ctr.go)
- [pkg/cli/etcdsnapshot/etcd_snapshot.go](pkg/cli/etcdsnapshot/etcd_snapshot.go)
- [pkg/configfilearg/convert.go](pkg/configfilearg/convert.go)
- [pkg/ctr/main.go](pkg/ctr/main.go)
- [pkg/proctitle/proctile.go](pkg/proctitle/proctile.go)
- [pkg/proctitle/proctile_windows.go](pkg/proctitle/proctile_windows.go)

</details>



## Purpose and Scope

This page documents K3s's multicall binary architecture, which allows a single executable to provide multiple command-line interfaces. The multicall pattern enables the `k3s` binary to be invoked as different programs through symlinks or subcommands. This page covers the dispatch mechanism, asset extraction system, and how embedded binaries are staged and executed.

For information about specific server and agent command-line arguments, see [Server & Agent Commands](#7.2). For details on the build process that creates the multicall binary, see [Multicall Binary Architecture](#5.3).

Sources: [cmd/k3s/main.go:1-196]()

## Overview

K3s implements a multicall binary pattern where a single executable (`k3s`) provides access to multiple commands and tools. This design reduces distribution size and simplifies deployment by embedding all necessary binaries and their dependencies into one file.

The multicall binary supports three invocation modes:
1. **Symlink invocation**: `/usr/local/bin/kubectl` → `k3s` (executes as kubectl)
2. **Subcommand invocation**: `k3s server`, `k3s kubectl` (executes specified subcommand)
3. **Direct execution**: `k3s` (shows help and available commands)

Sources: [cmd/k3s/main.go:32-98]()

## Multicall Binary Components

The K3s binary provides access to the following commands through the multicall interface:

| Command Name | Type | Purpose |
|--------------|------|---------|
| `k3s` | Main binary | Parent multicall executable |
| `k3s-server` | Internal | Starts K3s server/control plane |
| `k3s-agent` | Internal | Starts K3s agent/worker node |
| `kubectl` | External | Kubernetes command-line tool |
| `crictl` | External | CRI container runtime CLI |
| `ctr` | External | Containerd CLI |
| `check-config` | External | System configuration checker |
| `k3s-token` | Internal | Token management commands |
| `k3s-etcd-snapshot` | Internal | ETCD snapshot operations |
| `k3s-secrets-encrypt` | Internal | Secrets encryption management |
| `k3s-certificate` | Internal | Certificate rotation commands |
| `k3s-completion` | Internal | Shell completion generation |

**Internal commands** are Go functions compiled into the K3s binary that execute within the same process. **External commands** are separate binaries extracted from embedded assets and executed as child processes.

Sources: [cmd/k3s/main.go:32-98]()

## Entry Point and Dispatch Flow

Title: "Code Entity Dispatch Flow in main()"

```mermaid
flowchart TD
    Start["main() [cmd/k3s/main.go:34]"]
    FindDebug["findDebug(os.Args) [cmd/k3s/main.go:101]"]
    FindDataDir["findDataDir(os.Args) [cmd/k3s/main.go:121]"]
    RunCLIs{"runCLIs(dataDir) [cmd/k3s/main.go:165]"}
    
    GetProgName["progName = filepath.Base(os.Args[0]) [cmd/k3s/main.go:166]"]
    CheckExternal{"progName in externalCLIActions? [cmd/k3s/main.go:167]"}
    ExternalCLI["externalCLI(progName, dataDir, os.Args[1:]) [cmd/k3s/main.go:168]"]
    ReturnTrue["return true [cmd/k3s/main.go:171]"]
    
    SetupApp["app = cmds.NewApp() [cmd/k3s/main.go:52]"]
    AddCommands["Add server, agent, kubectl, etc. commands [cmd/k3s/main.go:55-93]"]
    RunApp["app.Run(os.Args) [cmd/k3s/main.go:95]"]
    
    Start --> FindDebug
    FindDebug --> FindDataDir
    FindDataDir --> RunCLIs
    
    RunCLIs -->|"true"| End1["Exit"]
    RunCLIs -->|"false"| SetupApp
    
    RunCLIs -.-> GetProgName
    GetProgName --> CheckExternal
    CheckExternal -->|"Yes (kubectl, crictl, ctr)"| ExternalCLI
    ExternalCLI --> ReturnTrue
    ReturnTrue --> End1
    CheckExternal -->|"No"| ReturnFalse["return false [cmd/k3s/main.go:173]"]
    
    SetupApp --> AddCommands
    AddCommands --> RunApp
    RunApp --> End2["Exit"]
```

**Entry Point Dispatch Process**

The main entry point at [cmd/k3s/main.go:34-98]() follows this sequence:

1. **Debug Configuration**: `findDebug()` checks `K3S_DEBUG` environment variable, CLI flags, and config file for debug settings [cmd/k3s/main.go:101-116]()

2. **Data Directory Resolution**: `findDataDir()` determines the data directory from environment (`K3S_DATA_DIR`), CLI flags, or config file [cmd/k3s/main.go:121-141]()

3. **Symlink Detection**: `runCLIs()` checks if invoked via symlink by examining `os.Args[0]` [cmd/k3s/main.go:165-174]()
   - If basename matches `externalCLIActions` (`crictl`, `ctr`, `kubectl`), execute that CLI directly
   - Otherwise, continue to subcommand processing

4. **Subcommand Setup**: Creates CLI app with all available commands using `cmds.NewApp()` [cmd/k3s/main.go:52-93]()
   - Registers internal commands (server, agent, token, etcd-snapshot, etc.)
   - Registers external CLI wrappers (kubectl, crictl, ctr)

Sources: [cmd/k3s/main.go:34-98](), [cmd/k3s/main.go:101-174]()

## Asset Extraction and Management

Title: "Asset Extraction Code Structure and Data Flow"

```mermaid
flowchart TD
    StageAndRun["stageAndRun(dataDir, cmd, args, calledAsInternal)"]
    Extract["extract(dataDir)"]
    GetAsset["getAssetAndDir(dataDir)"]
    
    CheckExists{"k3s binary exists in dir?"}
    CheckDefault{"Check default dir?"}
    
    AcquireLock["Acquire flock on .lock file"]
    CheckAgain{"dir exists?"}
    PrepareDir["Prepare temp dir"]
    ExtractAsset["data.Asset(asset)"]
    Untar["untar.Untar(buf, tempDest)"]
    Verify["dataverify.Verify()"]
    
    RotateSymlinks["Rotate current/previous symlinks"]
    Rename["Rename tempDest to dir"]
    SetupCNI["Setup stable CNI bin dir"]
    
    ReleaseLock["Release lock"]
    SetupPath["Setup PATH with bin dirs"]
    LookPath["exec.LookPath(cmd)"]
    RunExec["runExec(cmd, args, calledAsInternal)"]
    
    StageAndRun --> Extract
    Extract --> GetAsset
    GetAsset --> CheckExists
    CheckExists -->|"Yes"| Return1["Return dir"]
    CheckExists -->|"No"| CheckDefault
    CheckDefault -->|"dataDir != DefaultDataDir"| CheckDefaultExists{"Default dir has binary?"}
    CheckDefaultExists -->|"Yes"| Return2["Return defaultDir"]
    CheckDefaultExists -->|"No"| AcquireLock
    CheckDefault -->|"Equal"| AcquireLock
    
    AcquireLock --> CheckAgain
    CheckAgain -->|"Yes"| ReleaseLock
    CheckAgain -->|"No"| PrepareDir
    
    PrepareDir --> ExtractAsset
    ExtractAsset --> Untar
    Untar --> Verify
    Verify --> RotateSymlinks
    RotateSymlinks --> Rename
    Rename --> SetupCNI
    SetupCNI --> ReleaseLock
    
    ReleaseLock --> Return3["Return dir"]
    Return1 --> SetupPath
    Return2 --> SetupPath
    Return3 --> SetupPath
    
    SetupPath --> LookPath
    LookPath --> RunExec
    RunExec --> End["Execute binary"]
```

**Asset Extraction Process**

Embedded binary assets are managed during execution stages, ensuring required runtimes and companion CLIs are correctly staged into `{dataDir}/data/{HASH}` [cmd/k3s/main.go:212-248]().

1. **Asset Location**: Uses hash-based directory resolution to locate embedded zstd tarballs.
2. **Lock Acquisition**: Acquires an exclusive file lock to prevent concurrent extractions across multiple processes.
3. **Symlink Rotation**: Rotates `current` and `previous` symlinks upon successful verification of extracted assets.

Sources: [cmd/k3s/main.go:212-248](), [pkg/data/embed]()

## Path Setup and Binary Execution

The path configuration and binary execution setup prioritize bundled binaries or system binaries depending on flags and environment configurations.

### PATH Configuration

After extracting assets, the PATH is configured based on whether `--prefer-bundled-bin` is set [cmd/k3s/main.go:145-160]().

### crictl Configuration

For `crictl` invocations, the function sets `CRI_CONFIG_FILE` environment variable if not already set [cmd/k3s/main.go:186-192](). The configuration path is resolved via `findCriConfig()` [cmd/k3s/main.go:30-30]().

### Binary Execution

After PATH setup, the function:
1. Resolves command path: `exec.LookPath(cmd)`
2. Executes binary via `runExec()` (supporting internal Go function calls or external process replacement) [cmd/k3s/main.go:240-248]()

Sources: [cmd/k3s/main.go:145-160](), [cmd/k3s/main.go:186-192](), [cmd/k3s/main.go:240-248]()

## Internal vs External Command Dispatch

Title: "Command Dispatch Mapping between externalCLIAction and internalCLIAction"

```mermaid
flowchart LR
    subgraph "External Commands"
        ExtCLI["externalCLIAction(cmd, dataDir) [cmd/k3s/main.go:177]"]
        ExtExec["externalCLI(cmd, dataDir, args) [cmd/k3s/main.go:185]"]
        Stage["stageAndRun(dataDir, cmd, args, false) [cmd/k3s/main.go:191]"]
        Extract["Extract assets"]
        ExecBin["exec.LookPath() + runExec()"]
        
        ExtCLI --> ExtExec
        ExtExec --> Stage
        Stage --> Extract
        Extract --> ExecBin
    end
    
    subgraph "Internal Commands"
        IntCLI["internalCLIAction(cmd, dataDir, args) [cmd/k3s/main.go:195]"]
        IntStage["stageAndRunCLI(ctx, cmd, dataDir, args)"]
        IntRun["stageAndRun(dataDir, cmd, args, true)"]
        IntExtract["Extract assets"]
        IntExec["runExec() - calls Go function"]
        
        IntCLI --> IntStage
        IntStage --> IntRun
        IntRun --> IntExtract
        IntExtract --> IntExec
    end
```

**External Command Execution**

External commands (`kubectl`, `crictl`, `ctr`, `check-config`) are standalone binaries:
1. **Action Wrapper**: `externalCLIAction()` creates a CLI action function [cmd/k3s/main.go:177-181]()
2. **Execution**: `externalCLI()` handles special setup like `crictl` config [cmd/k3s/main.go:185-192]()
3. **Staging**: Calls `stageAndRun()` with `calledAsInternal=false`

**Internal Command Execution**

Internal commands (`k3s-server`, `k3s-agent`, `k3s-token`, etc.) are Go functions:
1. **Action Wrapper**: `internalCLIAction()` creates a CLI action function [cmd/k3s/main.go:195-198]()
2. **Context Preservation**: Maintains `cli.Context` for flag access
3. **Function Call**: Invokes the registered Go function handler via `runExec()`

Sources: [cmd/k3s/main.go:177-198](), [cmd/k3s/main.go:212-248]()

## Build Process and Symlink Creation

The build scripts package all binaries, create appropriate symlink structures, and compress them into self-extracting bundles.

**Symlink Creation for K3s Commands**
Symlinks are established for internal and external tools pointing back to the core multicall binary or specialized handlers (`containerd`, `crictl`, `kubectl`, `ctr`). Reexec handlers are registered during initialization in packages such as `cmd/server/main.go:32-37`.

Sources: [cmd/server/main.go:32-37]()

---

# Page: Server & Agent Commands

# Server & Agent Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/const_linux.go](pkg/cli/cmds/const_linux.go)
- [pkg/cli/cmds/const_windows.go](pkg/cli/cmds/const_windows.go)
- [pkg/cli/cmds/init_default.go](pkg/cli/cmds/init_default.go)
- [pkg/cli/cmds/init_linux.go](pkg/cli/cmds/init_linux.go)
- [pkg/cli/cmds/log_default.go](pkg/cli/cmds/log_default.go)
- [pkg/cli/cmds/log_linux.go](pkg/cli/cmds/log_linux.go)
- [pkg/cli/cmds/nostage.go](pkg/cli/cmds/nostage.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/configfilearg/defaultparser.go](pkg/configfilearg/defaultparser.go)
- [pkg/configfilearg/defaultparser_test.go](pkg/configfilearg/defaultparser_test.go)
- [pkg/configfilearg/parser.go](pkg/configfilearg/parser.go)
- [pkg/configfilearg/parser_test.go](pkg/configfilearg/parser_test.go)
- [pkg/configfilearg/testdata/data.yaml](pkg/configfilearg/testdata/data.yaml)
- [pkg/configfilearg/testdata/data.yaml.d/01-data.yml](pkg/configfilearg/testdata/data.yaml.d/01-data.yml)
- [pkg/configfilearg/testdata/data.yaml.d/02-data-ignore-this.txt](pkg/configfilearg/testdata/data.yaml.d/02-data-ignore-this.txt)
- [pkg/configfilearg/testdata/data.yaml.d/02-data.yaml](pkg/configfilearg/testdata/data.yaml.d/02-data.yaml)
- [pkg/configfilearg/testdata/defaultdata.yaml](pkg/configfilearg/testdata/defaultdata.yaml)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/signals/signals.go](pkg/signals/signals.go)
- [pkg/signals/signals_posix.go](pkg/signals/signals_posix.go)
- [pkg/signals/signals_windows.go](pkg/signals/signals_windows.go)
- [scripts/airgap/volume-test.yaml](scripts/airgap/volume-test.yaml)
- [tests/docker/resources/volume-test.yaml](tests/docker/resources/volume-test.yaml)

</details>



This document covers the command-line interfaces for `k3s server` and `k3s agent`, their configuration flags, and the startup sequences that transform CLI arguments into running Kubernetes components.

The `k3s server` command is implemented in [pkg/cli/server/server.go:51-173]() and starts control plane components (`kube-apiserver`, `kube-scheduler`, `kube-controller-manager`, `etcd`) plus an optional embedded agent. The `k3s agent` command is implemented in [pkg/cli/agent/agent.go:31-133]() and starts only worker node components (`kubelet`, `kube-proxy`, `containerd`).

Sources: [pkg/cli/server/server.go:51-57](), [pkg/cli/agent/agent.go:31-33]()

## CLI Command Structure

Both commands are defined using the `urfave/cli/v2` framework and share common initialization patterns but differ in their configuration structures and startup sequences.

### Command Entry Points and Structures

Title: Server and Agent Entry Point Architecture
```mermaid
graph TB
    CLI["k3s binary<br/>(multicall)"] --> ServerCommand["k3s server"]
    CLI --> AgentCommand["k3s agent"]
    
    ServerCommand --> ServerRun["server.Run(app *cli.Context)<br/>pkg/cli/server/server.go"]
    AgentCommand --> AgentRun["agent.Run(clx *cli.Context)<br/>pkg/cli/agent/agent.go"]
    
    ServerRun --> ServerConfigStruct["cmds.ServerConfig<br/>pkg/cli/cmds/server.go"]
    AgentRun --> AgentConfigStruct["cmds.AgentConfig<br/>pkg/cli/cmds/agent.go"]
    
    ServerConfigStruct --> ServerFlags["ServerFlags[]<br/>pkg/cli/cmds/server.go"]
    AgentConfigStruct --> AgentFlags["AgentFlags[]<br/>pkg/cli/cmds/agent.go"]
    
    ServerRun --> ServerImpl["server.run(app, &cmds.ServerConfig)<br/>pkg/cli/server/server.go"]
    AgentRun --> AgentImpl["agent.Run(ctx, wg, cfg)<br/>pkg/agent/run.go"]
```
Sources: [pkg/cli/server/server.go:51-59](), [pkg/cli/agent/agent.go:31-133](), [pkg/cli/cmds/server.go:121-189](), [pkg/cli/cmds/agent.go:66-68]()

### Configuration Data Structures

Both commands use global configuration structs populated by CLI flags:

| Structure | Definition | Fields | Destination |
|-----------|------------|--------|-------------|
| `cmds.Server` | [pkg/cli/cmds/server.go:26-119]() | 90+ fields covering cluster, network, components, ETCD | `cmds.ServerConfig` global |
| `cmds.Agent` | [pkg/cli/cmds/agent.go:11-60]() | 50+ fields covering node, runtime, network | `cmds.AgentConfig` global |

**Key Difference:** The server configuration includes all agent configuration fields (embedded) plus control plane specific settings. When `--disable-agent` is not set, server configuration is partially transformed into agent configuration within [pkg/cli/server/server.go:124-173]().

Sources: [pkg/cli/cmds/server.go:26-119](), [pkg/cli/cmds/agent.go:11-60](), [pkg/cli/server/server.go:124-173]()

## Server Command Flags

The server command provides approximately 100 configuration flags defined in [pkg/cli/cmds/server.go:191-675](). Flags are registered to populate fields in the `cmds.ServerConfig` global variable.

### Server Flag Organization

Title: Server Flag Categories
```mermaid
graph TB
    ServerFlags["ServerFlags slice<br/>[]cli.Flag"] --> Listener["Listener Flags"]
    ServerFlags --> Network["Network Flags"]
    ServerFlags --> Cluster["Cluster Flags"]
    ServerFlags --> Database["Database Flags"]
    ServerFlags --> Components["Component Flags"]
    ServerFlags --> Agent["Agent Flags<br/>(embedded)"]
    
    Listener --> HTTPSPort["--https-listen-port<br/>Default: 6443"]
    Listener --> SupervisorPort["--supervisor-port<br/>(internal)"]
    Listener --> AdvertiseAddr["--advertise-address<br/>--advertise-port"]
    Listener --> TLSSan["--tls-san<br/>--tls-san-security"]
    
    Network --> ClusterCIDR["--cluster-cidr<br/>Default: 10.42.0.0/16"]
    Network --> ServiceCIDR["--service-cidr<br/>Default: 10.43.0.0/16"]
    Network --> ClusterDNS["--cluster-dns<br/>Default: ServiceCIDR+10"]
    Network --> FlannelBackend["--flannel-backend<br/>Values: vxlan,host-gw,<br/>wireguard-native,none"]
    
    Cluster --> Token["--token<br/>--token-file"]
    Cluster --> AgentToken["--agent-token<br/>--agent-token-file"]
    Cluster --> ServerURL["--server"]
    Cluster --> ClusterInit["--cluster-init"]
    
    Database --> DatastoreEndpoint["--datastore-endpoint"]
    Database --> ETCDArgs["--etcd-arg"]
    Database --> SnapshotFlags["--etcd-snapshot-*<br/>(12 flags)"]
    
    Components --> Disable["--disable<br/>Values: coredns,traefik,<br/>servicelb,metrics-server,<br/>local-storage"]
    Components --> DisableFlags["--disable-scheduler<br/>--disable-cloud-controller<br/>--disable-kube-proxy"]
```
Sources: [pkg/cli/cmds/server.go:191-675]()

### Critical Server Flags

**Core Configuration Flags:**

| Flag | Type | Default | Destination Field | Purpose |
|------|------|---------|-------------------|---------|
| `--data-dir, -d` | string | `/var/lib/rancher/k3s` | `ServerConfig.DataDir` | Cluster state storage directory |
| `--token, -t` | string | (generated) | `ServerConfig.Token` | Shared secret for cluster joining |
| `--token-file` | string | - | `ServerConfig.TokenFile` | File containing cluster token |
| `--agent-token` | string | (uses token) | `ServerConfig.AgentToken` | Agent-only join token |
| `--server, -s` | string | - | `ServerConfig.ServerURL` | Server URL to join existing cluster |
| `--cluster-init` | bool | false | `ServerConfig.ClusterInit` | Initialize new cluster with embedded etcd |
| `--cluster-reset` | bool | false | `ServerConfig.ClusterReset` | Reset cluster to single node |

**Network Configuration Flags:**

| Flag | Type | Default | Destination Field | Purpose |
|------|------|---------|-------------------|---------|
| `--cluster-cidr` | stringSlice | `10.42.0.0/16` | `ServerConfig.ClusterCIDR` | IPv4/IPv6 network for pod IPs |
| `--service-cidr` | stringSlice | `10.43.0.0/16` | `ServerConfig.ServiceCIDR` | IPv4/IPv6 network for service IPs |
| `--cluster-dns` | stringSlice | ServiceCIDR+10 | `ServerConfig.ClusterDNS` | ClusterDNS service IP addresses |
| `--cluster-domain` | string | `cluster.local` | `ServerConfig.ClusterDomain` | Cluster DNS domain |
| `--flannel-backend` | string | `vxlan` | `ServerConfig.FlannelBackend` | Backend: vxlan, host-gw, wireguard-native, none |
| `--service-node-port-range` | string | `30000-32767` | `ServerConfig.ServiceNodePortRange` | Port range for NodePort services |

Sources: [pkg/cli/cmds/server.go:121-189]()

## Agent Command Flags

The agent command provides configuration flags defined in [pkg/cli/cmds/agent.go:66-248](). These flags configure worker node behavior and connectivity to the control plane.

### Agent Flag Organization

Title: Agent Flag Categories
```mermaid
graph TB
    AgentFlags["AgentFlags slice<br/>[]cli.Flag"] --> Connection["Connection Flags"]
    AgentFlags --> Node["Node Flags"]
    AgentFlags --> Runtime["Runtime Flags"]
    AgentFlags --> Network["Network Flags"]
    AgentFlags --> Labels["Metadata Flags"]
    AgentFlags --> Kubelet["Kubelet/Proxy Flags"]
    
    Connection --> ServerURL["--server, -s<br/>(required)"]
    Connection --> Token["--token, -t<br/>or --token-file"]
    Connection --> LBPort["--lb-server-port<br/>Default: 6444"]
    
    Node --> NodeName["--node-name"]
    Node --> NodeIP["--node-ip, -i"]
    Node --> NodeExternalIP["--node-external-ip"]
    Node --> WithNodeID["--with-node-id"]
    
    Runtime --> Docker["--docker"]
    Runtime --> CRIEndpoint["--container-runtime-endpoint"]
    Runtime --> PauseImage["--pause-image"]
    Runtime --> Snapshotter["--snapshotter"]
    
    Network --> FlannelIface["--flannel-iface"]
    Network --> ResolvConf["--resolv-conf"]
    Network --> VPNAuth["--vpn-auth"]
    
    Labels --> NodeLabel["--node-label"]
    Labels --> NodeTaint["--node-taint"]
    
    Kubelet --> KubeletArg["--kubelet-arg"]
    Kubelet --> KubeProxyArg["--kube-proxy-arg"]
    Kubelet --> ProtectKernel["--protect-kernel-defaults"]
```
Sources: [pkg/cli/cmds/agent.go:66-248]()

### Critical Agent Flags

| Flag | Type | Default | Destination Field | Purpose |
|------|------|---------|-------------------|---------|
| `--server, -s` | string | (required) | `AgentConfig.ServerURL` | Server URL to connect to |
| `--token, -t` | string | (required) | `AgentConfig.Token` | Token for authentication |
| `--token-file` | string | - | `AgentConfig.TokenFile` | File containing authentication token |
| `--data-dir, -d` | string | `/var/lib/rancher/k3s` | `AgentConfig.DataDir` | Agent data directory |
| `--lb-server-port` | int | 6444 | `AgentConfig.LBServerPort` | Local LB port for supervisor |
| `--node-name` | string | (hostname) | `AgentConfig.NodeName` | Kubernetes node name |
| `--node-ip, -i` | stringSlice | (auto-detected) | `AgentConfig.NodeIP` | IPv4/IPv6 addresses to advertise |

Sources: [pkg/cli/cmds/agent.go:69-181]()

## Server Startup Process

The server startup follows a multi-stage process implemented in [pkg/cli/server/server.go:51-173]() and [pkg/server/server.go:51-98](), transforming CLI flags into running Kubernetes control-plane components.

Title: Server Execution Flow (`server.run` to `StartServer`)
```mermaid
graph TB
    ServerRun["server.run()<br/>pkg/cli/server/server.go"] --> SetTitle["proctitle.SetProcTitle()"]
    SetTitle --> EvacuateCgroup["cmds.EvacuateCgroup2()<br/>(if !DisableAgent)"]
    EvacuateCgroup --> InitLog["cmds.InitLogging()"]
    
    InitLog --> BuildConfig["Build serverConfig<br/>from cmds.ServerConfig"]
    
    BuildConfig --> ControlPrepare["control.Prepare(ctx, wg, &config.Control)<br/>pkg/daemons/control/server.go"]
    ControlPrepare --> ControlServer["control.Server(ctx, wg, &config.Control)<br/>pkg/daemons/control/server.go"]
    
    ControlServer --> APIServerStart{"DisableAPIServer?"}
    APIServerStart -->|"No"| APIServer["apiServer(ctx, cfg)<br/>pkg/daemons/control/server.go"]
    APIServer --> SchedulerStart{"DisableScheduler?"}
    SchedulerStart -->|"No"| Scheduler["scheduler(ctx, cfg)<br/>pkg/daemons/control/server.go"]
    Scheduler --> ControllerStart{"DisableControllerManager?"}
    ControllerStart -->|"No"| Controller["controllerManager(ctx, cfg)<br/>pkg/daemons/control/server.go"]
    
    Controller --> StartServer["server.StartServer()<br/>pkg/server/server.go"]
    StartServer --> RunControllers["runControllers()<br/>pkg/server/server.go"]
```
Sources: [pkg/cli/server/server.go:51-173](), [pkg/daemons/control/server.go:40-106](), [pkg/server/server.go:51-98]()

## Agent Startup Process

The agent startup is implemented in [pkg/cli/agent/agent.go:31-133]() and [pkg/agent/run.go:55-178](), establishing connection to the server and starting worker node components.

Title: Agent Execution Flow (`agent.Run` to `agent.Agent`)
```mermaid
graph TB
    AgentRun["agent.Run()<br/>pkg/cli/agent/agent.go"] --> EvacuateCgroup["cmds.EvacuateCgroup2()"]
    EvacuateCgroup --> InitLog["cmds.InitLogging()"]
    InitLog --> CallAgentRun["agent.Run(ctx, wg, cfg)<br/>pkg/agent/run.go"]
    
    CallAgentRun --> ConfigGet["config.Get(ctx, cfg, proxy)<br/>pkg/agent/config/config.go"]
    ConfigGet --> Syssetup["syssetup.Configure()<br/>pkg/agent/syssetup"]
    
    Syssetup --> ExecutorBootstrap["executor.Bootstrap(ctx, nodeConfig, cfg)"]
    ExecutorBootstrap --> StartCRI["startCRI(ctx, nodeConfig)"]
    
    StartCRI --> SetupTunnel["setupTunnelAndRunAgent()<br/>pkg/agent/run.go"]
    SetupTunnel --> AgentAgent["agent.Agent(ctx, nodeConfig, proxy)<br/>pkg/daemons/agent/agent.go"]
    
    AgentAgent --> StartKubelet["startKubelet()<br/>pkg/daemons/agent/agent.go"]
    AgentAgent --> StartKubeProxy["startKubeProxy()<br/>pkg/daemons/agent/agent.go"]
```
Sources: [pkg/cli/agent/agent.go:31-133](), [pkg/agent/run.go:55-178](), [pkg/daemons/agent/agent.go:35-56]()

## Configuration Processing

Both server and agent commands process configuration through a pipeline that merges sources, validates settings, and transforms CLI inputs into runtime structures via [pkg/configfilearg/parser.go:38-62]().

Sources: [pkg/configfilearg/parser.go:38-62]()

## Component Arguments

Both server and agent construct command-line arguments for underlying Kubernetes binaries (`kube-apiserver`, `kube-scheduler`, `kube-controller-manager`, `kubelet`, `kube-proxy`) through dedicated helper functions in `pkg/daemons/control/server.go` and `pkg/daemons/agent/agent.go`.

Sources: [pkg/daemons/control/server.go:110-283](), [pkg/daemons/agent/agent.go:58-84]()

## Network Configuration

Network configuration handles parsing of `ClusterCIDR`, `ServiceCIDR`, and node IP addressing, supporting IPv4, IPv6, and dual-stack configurations across both server [pkg/cli/server/server.go:114-122]() and agent [pkg/agent/run.go:61-92]().

Sources: [pkg/cli/server/server.go:114-122](), [pkg/agent/run.go:61-92]()

## Component Disable Logic

The server supports selective disabling of components via the `--disable` flag and explicit disable arguments, handled during startup via internal skip and disable maps [pkg/cli/server/server.go:414-428]().

Sources: [pkg/cli/server/server.go:414-428]()

---

# Page: ETCD Snapshot Commands

# ETCD Snapshot Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/agent/main.go](cmd/agent/main.go)
- [cmd/etcdsnapshot/main.go](cmd/etcdsnapshot/main.go)
- [cmd/k3s/main.go](cmd/k3s/main.go)
- [cmd/server/main.go](cmd/server/main.go)
- [main.go](main.go)
- [pkg/cli/cmds/etcd_snapshot.go](pkg/cli/cmds/etcd_snapshot.go)
- [pkg/cli/etcdsnapshot/etcd_snapshot.go](pkg/cli/etcdsnapshot/etcd_snapshot.go)
- [pkg/datadir/datadir.go](pkg/datadir/datadir.go)
- [pkg/etcd/s3/config_secret.go](pkg/etcd/s3/config_secret.go)
- [pkg/etcd/s3/s3.go](pkg/etcd/s3/s3.go)
- [pkg/etcd/s3/s3_test.go](pkg/etcd/s3/s3_test.go)
- [pkg/etcd/snapshot.go](pkg/etcd/snapshot.go)
- [pkg/etcd/snapshot/types.go](pkg/etcd/snapshot/types.go)
- [pkg/etcd/snapshot_controller.go](pkg/etcd/snapshot_controller.go)
- [pkg/etcd/snapshot_handler.go](pkg/etcd/snapshot_handler.go)
- [pkg/kubectl/main.go](pkg/kubectl/main.go)
- [pkg/util/permissions/permissions_others.go](pkg/util/permissions/permissions_others.go)
- [pkg/util/permissions/permissions_windows.go](pkg/util/permissions/permissions_windows.go)

</details>



This document covers the K3s ETCD snapshot command-line interface, which provides functionality for creating, listing, deleting, and managing ETCD snapshots. These commands enable backup and restore operations for the cluster's ETCD database state.

For information about the broader ETCD cluster management system, see [ETCD Cluster Management](#3.4). For details about ETCD snapshots and backup operations from an operational perspective, see [Cluster Reset & Recovery](#8.2).

## Overview and Architecture

The ETCD snapshot commands provide a CLI interface for managing ETCD database snapshots through the `k3s etcd-snapshot` command and its subcommands. The system supports both local filesystem storage and S3-compatible remote storage, with automatic retention policies, compression, and metadata management.

### Command Dispatch & Code Entity Architecture

This diagram bridges natural language command names to concrete code entities in `pkg/cli/cmds/etcd_snapshot.go`, `pkg/cli/etcdsnapshot/etcd_snapshot.go`, and `pkg/etcd/snapshot_handler.go`.

```mermaid
graph TB
    CLI["k3s etcd-snapshot"]
    
    subgraph "CLI Layer [pkg/cli/cmds/etcd_snapshot.go]"
        SAVE_CMD["cmds.NewEtcdSnapshotCommands"]
        DELETE_CMD["delete subcommand"]
        LIST_CMD["ls subcommand"]
        PRUNE_CMD["prune subcommand"]
    end
    
    subgraph "Implementation Layer [pkg/cli/etcdsnapshot/etcd_snapshot.go]"
        SAVE_IMPL["etcdsnapshot.Save"]
        DELETE_IMPL["etcdsnapshot.Delete"]
        LIST_IMPL["etcdsnapshot.List"]
        PRUNE_IMPL["etcdsnapshot.Prune"]
        SETUP["etcdsnapshot.commandSetup"]
    end
    
    subgraph "HTTP Transport & Router [pkg/etcd/snapshot_handler.go]"
        HANDLER["ETCD.snapshotHandler"]
        POST_ROUTE["POST /db/snapshot"]
        REQ_STRUCT["etcd.SnapshotRequest"]
    end
    
    CLI --> SAVE_CMD
    CLI --> DELETE_CMD
    CLI --> LIST_CMD
    CLI --> PRUNE_CMD
    
    SAVE_CMD --> SAVE_IMPL
    DELETE_CMD --> DELETE_IMPL
    LIST_CMD --> LIST_IMPL
    PRUNE_CMD --> PRUNE_IMPL
    
    SAVE_IMPL --> SETUP
    DELETE_IMPL --> SETUP
    LIST_IMPL --> SETUP
    PRUNE_IMPL --> SETUP
    
    SETUP --> REQ_STRUCT
    REQ_STRUCT --> POST_ROUTE
    POST_ROUTE --> HANDLER
```

Sources: [pkg/cli/cmds/etcd_snapshot.go:167-210](), [pkg/cli/etcdsnapshot/etcd_snapshot.go:34-215](), [pkg/etcd/snapshot_handler.go:46-68]()

## CLI Commands and Subcommands

The `etcd-snapshot` command provides four main subcommands for snapshot management:

| Subcommand | Purpose | Key Function |
|------------|---------|--------------|
| `save` | Create an on-demand snapshot | `etcdsnapshot.Save` [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-109]() |
| `delete` | Delete specified snapshots | `etcdsnapshot.Delete` [pkg/cli/etcdsnapshot/etcd_snapshot.go:148-153]() |
| `ls`/`list` | List available snapshots | `etcdsnapshot.List` [pkg/cli/etcdsnapshot/etcd_snapshot.go:194-199]() |
| `prune` | Remove old snapshots per retention policy | `etcdsnapshot.Prune` |

### Command Structure

```mermaid
graph LR
    CMD["k3s etcd-snapshot"]
    
    subgraph "Subcommands"
        SAVE_CMD["save"]
        DELETE_CMD["delete snapshot1 snapshot2"]
        LIST_CMD["ls --output=table"]
        PRUNE_CMD["prune"]
    end
    
    subgraph "Common Flags"
        SERVER["--etcd-server"]
        TOKEN["--etcd-token"] 
        DIR["--dir"]
        S3_FLAGS["--s3 --s3-bucket --s3-endpoint"]
    end
    
    CMD --> SAVE_CMD
    CMD --> DELETE_CMD  
    CMD --> LIST_CMD
    CMD --> PRUNE_CMD
    
    SAVE_CMD --> SERVER
    SAVE_CMD --> TOKEN
    SAVE_CMD --> DIR
    SAVE_CMD --> S3_FLAGS
```

Sources: [pkg/cli/cmds/etcd_snapshot.go:12-210]()

### Command Setup and Authentication

All snapshot commands share a common setup process that handles authentication and configuration via `commandSetup`:

```mermaid
graph TB
    SETUP["etcdsnapshot.commandSetup"]
    
    subgraph "Configuration Steps"
        PROC_TITLE["proctitle.SetProcTitle"]
        SNAPSHOT_REQ["etcd.SnapshotRequest"]
        FLAGS["cmds.Server Flag Processing"]
        S3_CONFIG["config.EtcdS3 Configuration"]
        TOKEN_AUTH["clientaccess.ParseAndValidateToken"]
        CLIENT_ACCESS["clientaccess.Info"]
    end
    
    SETUP --> PROC_TITLE
    PROC_TITLE --> SNAPSHOT_REQ
    SNAPSHOT_REQ --> FLAGS
    FLAGS --> S3_CONFIG
    S3_CONFIG --> TOKEN_AUTH
    TOKEN_AUTH --> CLIENT_ACCESS
```

Sources: [pkg/cli/etcdsnapshot/etcd_snapshot.go:34-92]()

## Core Snapshot Operations

### Snapshot Creation Flow and Code Entity Mapping

This diagram maps the high-level snapshot lifecycle to the internal methods in `pkg/etcd/snapshot.go` and `pkg/etcd/s3/s3.go`.

```mermaid
graph TB
    CLI_SAVE["etcdsnapshot.Save"]
    
    subgraph "Request Processing"
        SETUP_REQ["etcdsnapshot.commandSetup"]
        CREATE_REQ["json.Marshal(SnapshotRequest)"]
        SET_OPERATION["SnapshotOperationSave"]
    end
    
    subgraph "Server Communication"  
        POST_REQ["clientaccess.Info.Post"]
        SERVER_PROC["etcd.SnapshotHandler"]
        SNAP_RESULT["managed.SnapshotResult"]
    end
    
    subgraph "Core Snapshot Logic [pkg/etcd/snapshot.go]"
        ETCD_SNAPSHOT["ETCD.Snapshot"]
        LOCAL_SAVE["ETCD.snapshot"]
        COMPRESS["ETCD.compressSnapshot"]
        S3_UPLOAD["s3.Controller.GetClient"]
        RETENTION["reconcileSnapshotData"]
    end
    
    CLI_SAVE --> SETUP_REQ
    SETUP_REQ --> CREATE_REQ
    CREATE_REQ --> SET_OPERATION
    SET_OPERATION --> POST_REQ
    POST_REQ --> SERVER_PROC
    SERVER_PROC --> ETCD_SNAPSHOT
    ETCD_SNAPSHOT --> LOCAL_SAVE
    LOCAL_SAVE --> COMPRESS
    COMPRESS --> S3_UPLOAD
    S3_UPLOAD --> RETENTION
    RETENTION --> SNAP_RESULT
```

Sources: [pkg/cli/etcdsnapshot/etcd_snapshot.go:104-146](), [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/snapshot_handler.go:87-102](), [pkg/etcd/s3/s3.go:124-165]()

### Snapshot Listing and Output Formats

The list command supports multiple output formats and provides comprehensive snapshot information:

```mermaid
graph LR
    LIST_CMD["etcdsnapshot.List"]
    
    subgraph "Data Collection"
        LOCAL_LIST["etcd.ETCD.ListSnapshots"]
        S3_LIST["s3.Client.ListSnapshots"] 
        MERGE["json.Unmarshal(r, sf)"]
    end
    
    subgraph "Output Formats"
        TABLE["Table format (default)"]
        JSON["JSON format"]
        YAML["YAML format"]
    end
    
    subgraph "Snapshot Info"
        NAME["Name"]
        LOCATION["Location"] 
        SIZE["Size"]
        CREATED["Creation Time"]
    end
    
    LIST_CMD --> LOCAL_LIST
    LIST_CMD --> S3_LIST
    LOCAL_LIST --> MERGE
    S3_LIST --> MERGE
    
    MERGE --> TABLE
    MERGE --> JSON
    MERGE --> YAML
    
    TABLE --> NAME
    TABLE --> LOCATION
    TABLE --> SIZE
    TABLE --> CREATED
```

Sources: [pkg/cli/etcdsnapshot/etcd_snapshot.go:194-267](), [pkg/etcd/snapshot_handler.go:70-85]()

## Storage Backend Architecture

### Local and S3 Storage Comparison

```mermaid
graph TB
    subgraph "Local Storage"
        LOCAL_DIR["etcd.snapshotDir"]
        LOCAL_FILE["Snapshot Files"]
        LOCAL_META["Metadata Files (.metadata/)"]
        LOCAL_COMPRESS["ETCD.compressSnapshot (.zip)"]
    end
    
    subgraph "S3 Storage"
        S3_CLIENT["s3.Client"]
        S3_BUCKET["minio.Client"]
        S3_OBJECTS["Snapshot Objects"]
        S3_META_DIR["Metadata Objects (/.metadata/)"]
    end
    
    subgraph "Common Operations"
        UPLOAD["ETCD.Snapshot"]
        DOWNLOAD["ETCD.decompressSnapshot"]
        DELETE_OP["ETCD.DeleteSnapshots"]
        LIST_OP["ETCD.ListSnapshots"]
        RETENTION_OP["ETCD.PruneSnapshots"]
    end
    
    LOCAL_DIR --> LOCAL_FILE
    LOCAL_FILE --> LOCAL_META
    LOCAL_FILE --> LOCAL_COMPRESS
    
    S3_CLIENT --> S3_BUCKET
    S3_BUCKET --> S3_OBJECTS
    S3_OBJECTS --> S3_META_DIR
    
    UPLOAD --> LOCAL_FILE
    UPLOAD --> S3_OBJECTS
    LIST_OP --> LOCAL_FILE
    LIST_OP --> S3_OBJECTS
```

Sources: [pkg/etcd/snapshot.go:72-102](), [pkg/etcd/snapshot.go:106-153](), [pkg/etcd/s3/s3.go:69-76]()

### S3 Configuration and Client Management

The S3 backend supports flexible configuration through CLI flags or Kubernetes secrets managed by `s3.Controller`:

```mermaid
graph TB
    subgraph "S3 Configuration Sources"
        CLI_FLAGS["cmds.Server Flags"]
        K8S_SECRET["s3.Controller.getConfigFromSecret"]
        ENV_VARS["Environment Variables"]
        DEFAULT_CONFIG["s3.defaultEtcdS3"]
    end
    
    subgraph "Configuration Resolution"
        CHECK_DEFAULT["reflect.DeepEqual"]
        LOAD_SECRET["getConfigFromSecret"]
        VALIDATE_CONFIG["GetClient Validation"]
        CREATE_CLIENT["minio.New"]
    end
    
    subgraph "Client Features"
        CACHING["util.Cache"]
        CREDENTIALS["credentials.NewStaticV4"]
        TLS_CONFIG["tls.Config"]
        PROXY_SUPPORT["url.Parse"]
    end
    
    CLI_FLAGS --> CHECK_DEFAULT
    K8S_SECRET --> LOAD_SECRET
    ENV_VARS --> CREDENTIALS
    DEFAULT_CONFIG --> CHECK_DEFAULT
    
    CHECK_DEFAULT --> LOAD_SECRET
    LOAD_SECRET --> VALIDATE_CONFIG
    VALIDATE_CONFIG --> CREATE_CLIENT
    
    CREATE_CLIENT --> CACHING
    CREATE_CLIENT --> CREDENTIALS
    CREATE_CLIENT --> TLS_CONFIG
    CREATE_CLIENT --> PROXY_SUPPORT
```

Sources: [pkg/etcd/s3/s3.go:124-261]()

## Configuration Flags and Options

### Common Configuration Flags

The snapshot commands share a comprehensive set of configuration flags defined in `cmds.EtcdSnapshotFlags`:

| Flag Category | Key Flags | Purpose |
|---------------|-----------|---------|
| **Connection** | `--etcd-server`, `--etcd-token` | Server connection and authentication [pkg/cli/cmds/etcd_snapshot.go:25-36]() |
| **Local Storage** | `--dir`, `--snapshot-compress`, `--snapshot-retention` | Local snapshot configuration [pkg/cli/cmds/etcd_snapshot.go:38-61]() |
| **S3 Basic** | `--s3`, `--s3-bucket`, `--s3-endpoint` | S3 storage enablement [pkg/cli/cmds/etcd_snapshot.go:63-74]() |
| **S3 Auth** | `--s3-access-key`, `--s3-secret-key`, `--s3-session-token` | S3 authentication [pkg/cli/cmds/etcd_snapshot.go:87-107]() |
| **S3 Advanced** | `--s3-region`, `--s3-folder`, `--s3-proxy`, `--s3-timeout` | S3 advanced options [pkg/cli/cmds/etcd_snapshot.go:121-164]() |
| **S3 Security** | `--s3-endpoint-ca`, `--s3-skip-ssl-verify`, `--s3-insecure` | S3 security configuration [pkg/cli/cmds/etcd_snapshot.go:76-86,152-157]() |

Sources: [pkg/cli/cmds/etcd_snapshot.go:12-165]()

### Configuration Processing Flow

```mermaid
graph TB
    FLAGS["cmds.EtcdSnapshotFlags"]
    
    subgraph "Flag Processing"
        PARSE["app.IsSet Checks"]
        VALIDATE["commandSetup Validation"]
        SET_DEFAULTS["Default Resolution"]
        CREATE_CONFIG["etcd.SnapshotRequest Creation"]
    end
    
    subgraph "Configuration Objects"
        SNAPSHOT_REQ["etcd.SnapshotRequest"]
        ETCD_S3["config.EtcdS3"]
        CLIENT_INFO["clientaccess.Info"]
    end
    
    subgraph "Special Handling"
        S3_SECRET["EtcdS3ConfigSecret lookup"]
        TOKEN_FILE["Read token from file"]
        DATA_DIR["server.ResolveDataDir"]
    end
    
    FLAGS --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> SET_DEFAULTS
    SET_DEFAULTS --> CREATE_CONFIG
    
    CREATE_CONFIG --> SNAPSHOT_REQ
    CREATE_CONFIG --> ETCD_S3
    CREATE_CONFIG --> CLIENT_INFO
    
    CREATE_CONFIG --> S3_SECRET
    CREATE_CONFIG --> TOKEN_FILE
    CREATE_CONFIG --> DATA_DIR
```

Sources: [pkg/cli/etcdsnapshot/etcd_snapshot.go:34-92]()

## Snapshot Metadata and Reconciliation

### Snapshot File Structure and Metadata

Each snapshot consists of multiple components with associated metadata tracked via `k3s.ETCDSnapshotFile`:

```mermaid
graph TB
    subgraph "Snapshot Components"
        SNAP_FILE["Snapshot File"]
        META_FILE["Metadata File"] 
        SNAP_RECORD["k3s.ETCDSnapshotFile"]
    end
    
    subgraph "File Locations"
        SNAP_DIR["data-dir/server/db/snapshots"]
        META_DIR[".metadata/"]
        K8S_API["Kubernetes CRD API"]
    end
    
    subgraph "Metadata Content"
        EXTRA_META["ConfigMap Extra Metadata"]
        TOKEN_HASH["Token Hash"]
        NODE_INFO["Node Name"]
        TIMESTAMP["Creation Timestamp"]
        SIZE_INFO["File Size"]
        STATUS["Success/Failure Status"]
    end
    
    SNAP_FILE --> SNAP_DIR
    META_FILE --> META_DIR
    SNAP_RECORD --> K8S_API
    
    META_FILE --> EXTRA_META
    SNAP_RECORD --> TOKEN_HASH
    SNAP_RECORD --> NODE_INFO
    SNAP_RECORD --> TIMESTAMP
    SNAP_RECORD --> SIZE_INFO
    SNAP_RECORD --> STATUS
```

Sources: [pkg/etcd/snapshot.go:72-102](), [pkg/etcd/snapshot_controller.go:56-80]()

### Snapshot Resource Reconciliation

The system maintains `ETCDSnapshotFile` Kubernetes resources and synchronizes them via `etcdSnapshotHandler`:

```mermaid
graph TB
    subgraph "Reconciliation Process [pkg/etcd/snapshot_controller.go]"
        TRIGGER["etcdSnapshotHandler.sync"]
        SCAN_LOCAL["ListLocalSnapshots"]
        SCAN_S3["ListS3Snapshots"]
        LIST_RESOURCES["ETCDSnapshotFileController.List"]
        COMPARE["etcdSnapshotHandler.reconcile"]
        CREATE_MISSING["ConfigMap Create/Update"]
        DELETE_ORPHANED["etcdSnapshotHandler.onRemove"]
    end
    
    subgraph "Data Sources"
        FILESYSTEM["Local Snapshot Directory"]
        S3_BUCKET["S3 Bucket Objects"]
        KUBE_API["Core ConfigMap API"]
    end
    
    TRIGGER --> SCAN_LOCAL
    TRIGGER --> SCAN_S3
    TRIGGER --> LIST_RESOURCES
    
    SCAN_LOCAL --> FILESYSTEM
    SCAN_S3 --> S3_BUCKET
    LIST_RESOURCES --> KUBE_API
    
    SCAN_LOCAL --> COMPARE
    SCAN_S3 --> COMPARE
    LIST_RESOURCES --> COMPARE
    
    COMPARE --> CREATE_MISSING
    COMPARE --> DELETE_ORPHANED
```

Sources: [pkg/etcd/snapshot_controller.go:56-171]()

Sources: [pkg/etcd/snapshot.go](), [pkg/cli/etcdsnapshot/etcd_snapshot.go](), [pkg/cli/cmds/etcd_snapshot.go](), [pkg/etcd/snapshot_handler.go](), [pkg/etcd/snapshot_controller.go](), [pkg/etcd/s3/s3.go]()

---

# Page: Certificate, Token & Secrets Commands

# Certificate, Token & Secrets Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cert/main.go](cmd/cert/main.go)
- [cmd/encrypt/main.go](cmd/encrypt/main.go)
- [cmd/token/main.go](cmd/token/main.go)
- [docs/adrs/cert-expiry-checks.md](docs/adrs/cert-expiry-checks.md)
- [pkg/cli/cert/cert.go](pkg/cli/cert/cert.go)
- [pkg/cli/cmds/certs.go](pkg/cli/cmds/certs.go)
- [pkg/cli/cmds/secrets_encrypt.go](pkg/cli/cmds/secrets_encrypt.go)
- [pkg/cli/cmds/token.go](pkg/cli/cmds/token.go)
- [pkg/cli/secretsencrypt/secrets_encrypt.go](pkg/cli/secretsencrypt/secrets_encrypt.go)
- [pkg/cli/token/token.go](pkg/cli/token/token.go)
- [pkg/kubeadm/token.go](pkg/kubeadm/token.go)
- [pkg/kubeadm/types.go](pkg/kubeadm/types.go)
- [pkg/secretsencrypt/config.go](pkg/secretsencrypt/config.go)
- [pkg/server/handlers/secrets-encrypt.go](pkg/server/handlers/secrets-encrypt.go)
- [pkg/util/services/services.go](pkg/util/services/services.go)
- [pkg/util/services/services_test.go](pkg/util/services/services_test.go)
- [tests/docker/token/token_test.go](tests/docker/token/token_test.go)

</details>



## Purpose and Scope

This document covers the K3s command-line interface for certificate management, token management, and secrets encryption operations. These commands enable operators to manage TLS certificates for cluster components, issue and rotate bootstrap/server tokens, and configure Kubernetes secrets encryption at rest.

Certificate commands handle rotation of cluster certificates and certificate authorities, token commands manage bootstrap tokens and server join tokens via `pkg/cli/token/token.go`, and secrets encryption commands manage the encryption configuration for Kubernetes secrets stored in etcd via `pkg/cli/secretsencrypt/secrets_encrypt.go`. For information about ETCD snapshot management, see [ETCD Snapshot Commands](#7.3). For details on the multicall binary architecture that underlies all K3s commands, see [Multicall Binary Architecture](#5.3).

Sources: [pkg/cli/cert/cert.go:1-222](), [pkg/cli/token/token.go:1-190](), [pkg/cli/secretsencrypt/secrets_encrypt.go:1-239]()

## Command Overview

K3s provides three command groups for operational security management:

| Command Group | Purpose | Subcommands |
|---------------|---------|-------------|
| `certificate` | TLS certificate management | `check`, `rotate`, `rotate-ca` |
| `token` | Token management | `create`, `delete`, `generate`, `list`, `rotate` |
| `secrets-encrypt` | Secrets encryption at rest | `status`, `enable`, `disable`, `prepare`, `rotate`, `reencrypt`, `rotate-keys` |

These commands are available through the k3s multicall binary and can be invoked either as subcommands (`k3s certificate ...`, `k3s token ...`, `k3s secrets-encrypt ...`) or via symlinks.

Sources: [pkg/cli/cmds/certs.go:55-89](), [pkg/cli/cmds/token.go:38-122](), [pkg/cli/cmds/secrets_encrypt.go:31-92]()

## Multicall Binary Integration

### Command Registration

Both certificate, token, and secrets encryption commands are registered as part of the K3s multicall binary architecture.

```mermaid
graph TB
    MainEntry["main()"]
    RegisterCert["cmds.NewCertCommands()"]
    RegisterToken["cmds.NewTokenCommands()"]
    RegisterSecrets["cmds.NewSecretsEncryptCommands()"]
    CliApp["cli.App.Commands"]
    
    MainEntry --> RegisterCert
    MainEntry --> RegisterToken
    MainEntry --> RegisterSecrets
    
    RegisterCert --> CliApp
    RegisterToken --> CliApp
    RegisterSecrets --> CliApp
    
    RegisterCert -.-> CertCheck["cert.Check"]
    RegisterCert -.-> CertRotate["cert.Rotate"]
    RegisterCert -.-> CertRotateCA["cert.RotateCA"]
    
    RegisterToken -.-> TokenCreate["token.Create"]
    RegisterToken -.-> TokenDelete["token.Delete"]
    RegisterToken -.-> TokenGenerate["token.Generate"]
    RegisterToken -.-> TokenList["token.List"]
    RegisterToken -.-> TokenRotate["token.Rotate"]
    
    RegisterSecrets -.-> SecStatus["secretsencrypt.Status"]
    RegisterSecrets -.-> SecEnable["secretsencrypt.Enable"]
    RegisterSecrets -.-> SecDisable["secretsencrypt.Disable"]
    RegisterSecrets -.-> SecPrepare["secretsencrypt.Prepare"]
    RegisterSecrets -.-> SecRotate["secretsencrypt.Rotate"]
    RegisterSecrets -.-> SecReencrypt["secretsencrypt.Reencrypt"]
    RegisterSecrets -.-> SecRotateKeys["secretsencrypt.RotateKeys"]
```

Sources: [cmd/cert/main.go:15-28](), [pkg/cli/cmds/certs.go:55-89](), [pkg/cli/cmds/token.go:38-122](), [pkg/cli/cmds/secrets_encrypt.go:31-92]()

## Certificate Commands

### Command Structure

Certificate management operations are exposed through three subcommands defined in [pkg/cli/cmds/certs.go:55-89]():

```mermaid
graph TB
    CertRoot["k3s certificate"]
    
    Check["check<br/>Verify certificate expiration dates"]
    Rotate["rotate<br/>Rotate cluster certificates"]
    RotateCA["rotate-ca<br/>Rotate certificate authority"]
    
    CertRoot --> Check
    CertRoot --> Rotate
    CertRoot --> RotateCA
    
    Check --> CheckImpl["cert.Check()<br/>pkg/cli/cert/cert.go:191"]
    Rotate --> RotateImpl["cert.Rotate()<br/>pkg/cli/cert/"]
    RotateCA --> RotateCAImpl["cert.RotateCA()<br/>pkg/cli/cert/"]
```

Sources: [pkg/cli/cmds/certs.go:55-89](), [pkg/cli/cert/cert.go:1-123]()

### Certificate Infrastructure and Services

K3s tracks service certificate paths using utility functions defined in [pkg/util/services/services.go:53-151](). Services managed include `admin`, `api-server`, `auth-proxy`, `cloud-controller`, `controller-manager`, `etcd`, `k3s-controller`, `kube-proxy`, `kubelet`, `scheduler`, and `supervisor`.

The `check` subcommand collects certificate info using `collectCertInfo` [pkg/cli/cert/cert.go:53-92]() and supports multiple output formatters (`TextFormatter`, `TableFormatter`, `JSONFormatter`, `YAMLFormatter`) [pkg/cli/cert/cert.go:99-166]().

Sources: [pkg/cli/cert/cert.go:35-166](), [pkg/util/services/services.go:53-151]()

## Token Commands

### Command Structure

Token management operations are exposed through five subcommands defined in [pkg/cli/cmds/token.go:38-122]():

```mermaid
graph TB
    TokenRoot["k3s token"]
    
    Create["create<br/>Create bootstrap tokens"]
    Delete["delete<br/>Delete bootstrap tokens"]
    Generate["generate<br/>Generate token string"]
    List["list<br/>List bootstrap tokens"]
    Rotate["rotate<br/>Rotate server join token"]
    
    TokenRoot --> Create
    TokenRoot --> Delete
    TokenRoot --> Generate
    TokenRoot --> List
    TokenRoot --> Rotate
    
    Create --> CreateImpl["token.Create()<br/>pkg/cli/token/token.go:33"]
    Delete --> DeleteImpl["token.Delete()<br/>pkg/cli/token/token.go:95"]
    Generate --> GenImpl["token.Generate()<br/>pkg/cli/token/token.go:132"]
    List --> ListImpl["token.List()<br/>pkg/cli/token/token.go:192"]
    Rotate --> RotateImpl["token.Rotate()<br/>pkg/cli/token/token.go:148"]
```

Sources: [pkg/cli/cmds/token.go:38-122](), [pkg/cli/token/token.go:33-235]()

### Token Implementation Details

- **`create`**: Uses `kubeadm.BootstrapTokenToSecret` to write bootstrap tokens into the `kube-system` namespace [pkg/cli/token/token.go:68-84]().
- **`delete`**: Deletes bootstrap token secrets by ID or full token string [pkg/cli/token/token.go:102-128]().
- **`generate`**: Generates a random bootstrap token string via `bootstraputil.GenerateBootstrapToken` [pkg/cli/token/token.go:139-145]().
- **`list`**: Lists bootstrap token secrets matching `SecretTypeBootstrapToken` [pkg/cli/token/token.go:210-233]().
- **`rotate`**: Communicates with the server API endpoint `/v1-k3s/token` to update the server join token [pkg/cli/token/token.go:148-170]().

Sources: [pkg/cli/token/token.go:33-235]()

## Secrets Encryption Commands

### Command Structure

Secrets encryption management provides seven subcommands defined in [pkg/cli/cmds/secrets_encrypt.go:31-92]():

```mermaid
graph TB
    SecretsRoot["k3s secrets-encrypt"]
    
    Status["status<br/>Check current encryption state"]
    Enable["enable<br/>Enable secrets encryption"]
    Disable["disable<br/>Disable secrets encryption"]
    Prepare["prepare<br/>Prepare for key rotation"]
    Rotate["rotate<br/>Perform key rotation"]
    Reencrypt["reencrypt<br/>Re-encrypt all secrets"]
    RotateKeys["rotate-keys<br/>Rotate encryption keys"]
    
    SecretsRoot --> Status
    SecretsRoot --> Enable
    SecretsRoot --> Disable
    SecretsRoot --> Prepare
    SecretsRoot --> Rotate
    SecretsRoot --> Reencrypt
    SecretsRoot --> RotateKeys
    
    Status --> StatusImpl["secretsencrypt.Status()"]
    Enable --> EnableImpl["secretsencrypt.Enable()"]
    Disable --> DisableImpl["secretsencrypt.Disable()"]
    Prepare --> PrepareImpl["secretsencrypt.Prepare()"]
    Rotate --> RotateImpl["secretsencrypt.Rotate()"]
    Reencrypt --> ReencryptImpl["secretsencrypt.Reencrypt()"]
    RotateKeys --> RotateKeysImpl["secretsencrypt.RotateKeys()"]
```

Sources: [pkg/cli/cmds/secrets_encrypt.go:31-92](), [pkg/cli/secretsencrypt/secrets_encrypt.go:50-239]()

### Encryption Configuration Management

Backend encryption configurations are handled via `secretsencrypt.WriteEncryptionConfig` and `secretsencrypt.WriteIdentityConfig` [pkg/secretsencrypt/config.go:103-208](). The server REST handlers in [pkg/server/handlers/secrets-encrypt.go:60-206]() process status requests, updates, and staging changes (such as `prepare`, `rotate`, `reencrypt_active`, and `rotate_keys`).

Sources: [pkg/secretsencrypt/config.go:103-208](), [pkg/server/handlers/secrets-encrypt.go:60-206]()

---

# Page: Operational Features

# Operational Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [contrib/util/check-config.sh](contrib/util/check-config.sh)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/datadir/datadir.go](pkg/datadir/datadir.go)
- [pkg/etcd/s3/config_secret.go](pkg/etcd/s3/config_secret.go)
- [pkg/etcd/s3/s3.go](pkg/etcd/s3/s3.go)
- [pkg/etcd/s3/s3_test.go](pkg/etcd/s3/s3_test.go)
- [pkg/etcd/snapshot.go](pkg/etcd/snapshot.go)
- [pkg/etcd/snapshot/types.go](pkg/etcd/snapshot/types.go)
- [pkg/etcd/snapshot_controller.go](pkg/etcd/snapshot_controller.go)
- [pkg/etcd/snapshot_handler.go](pkg/etcd/snapshot_handler.go)
- [pkg/kubectl/main.go](pkg/kubectl/main.go)
- [pkg/util/permissions/permissions_others.go](pkg/util/permissions/permissions_others.go)
- [pkg/util/permissions/permissions_windows.go](pkg/util/permissions/permissions_windows.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



This document provides a high-level overview of operational tasks in K3s, including backups, disaster recovery, system configuration validation, and rootless execution. K3s provides integrated utilities and command-line interfaces for managing cluster lifecycle operations, data protection, and maintenance.

For deep technical details on specific operational features, refer to the child pages:
- ETCD Snapshots & Backup — See [ETCD Snapshots & Backup](#8.1)
- Cluster Reset & Recovery — See [Cluster Reset & Recovery](#8.2)
- System Configuration & Validation — See [System Configuration & Validation](#8.3)
- Rootless Mode — See [Rootless Mode](#8.4)

## Overview

K3s groups operational tasks into data protection, cluster lifecycle management, system requirements validation, and non-privileged execution modes.

```mermaid
graph TB
    subgraph "Operational Management"
        SNAPSHOT["ETCD Snapshots<br/>pkg/etcd/snapshot.go"]
        RESET["Cluster Reset<br/>pkg/etcd/etcd.go"]
        SYSSETUP["System Setup<br/>pkg/agent/syssetup/setup.go"]
        ROOTLESS["Rootless Execution<br/>pkg/rootless"]
    end

    subgraph "Execution Interfaces"
        CLI["k3s etcd-snapshot / server"]
        SCRIPTS["install.sh / k3s-killall.sh"]
    end

    CLI --> SNAPSHOT
    CLI --> RESET
    SCRIPTS --> SYSSETUP
    CLI --> ROOTLESS

    Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/etcd.go:347-460](), [pkg/agent/syssetup/setup.go:32-55]()
```

## 8.1 ETCD Snapshots & Backup

K3s provides built-in ETCD snapshot capabilities for cluster backup and disaster recovery. Snapshots can be triggered on-demand via the CLI, scheduled using cron expressions, compressed to save storage, and automatically uploaded to S3-compatible object storage. Retention policies ensure that old local and remote snapshots are pruned automatically.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HANDLER["snapshotHandler()<br/>pkg/etcd/snapshot_handler.go"]
        SAVE["Snapshot()<br/>pkg/etcd/snapshot.go"]
        S3CLI["Controller.GetClient()<br/>pkg/etcd/s3/s3.go"]
        CTRL["etcdSnapshotHandler.sync()<br/>pkg/etcd/snapshot_controller.go"]
    end

    HANDLER -->|Calls| SAVE
    HANDLER -->|Initializes| S3CLI
    SAVE -->|Reconciles| CTRL

    Sources: [pkg/etcd/snapshot_handler.go:46-68](), [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/s3/s3.go:124-165](), [pkg/etcd/snapshot_controller.go:71-148]()
```

For snapshot creation mechanisms, S3 integration parameters, retention configurations, and step-by-step restore procedures, see [ETCD Snapshots & Backup](#8.1).

Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/snapshot_handler.go:46-68](), [pkg/etcd/s3/s3.go:124-165]()

## 8.2 Cluster Reset & Recovery

Disaster recovery and node decommissioning are managed through built-in cluster reset flags and host cleanup scripts. The server supports resetting an unhealthy etcd cluster back to a single-node state, optionally restoring state from a specific snapshot file. Additionally, cleanup utilities such as `k3s-killall.sh` and `k3s-uninstall.sh` ensure complete removal of network interfaces, mounts, and systemd services.

For detailed explanations of the cluster reset sequence, single-node recovery workflows, and cleanup script mechanics, see [Cluster Reset & Recovery](#8.2).

Sources: [pkg/etcd/etcd.go:347-460](), [package/rpm/install.sh:86-90]()

## 8.3 System Configuration & Validation

K3s requires a sane Linux kernel with specific cgroup controllers, sysctl parameters, and kernel modules enabled (such as `overlay`, `br_netfilter`, and `nf_conntrack`). Utilities like `check-config.sh` inspect host configurations to validate readiness, while system configuration files tune network forwarding and conntrack limits.

```mermaid
graph TB
    subgraph "System Validation & Tuning"
        CONFIG["Configure()<br/>pkg/agent/syssetup/setup.go"]
        CHECK["check_config.sh<br/>contrib/util/check-config.sh"]
        SYSCTL["kernelSysctls()<br/>pkg/agent/syssetup/setup.go"]
    end

    CHECK -->|Validates Kernel| CONFIG
    CONFIG -->|Applies| SYSCTL

    Sources: [pkg/agent/syssetup/setup.go:32-55](), [contrib/util/check-config.sh:110-128]()
```

For complete documentation on configuration validation checks, cgroup requirements, kernel modules, and system tuning scripts, see [System Configuration & Validation](#8.3).

Sources: [pkg/agent/syssetup/setup.go:32-95](), [contrib/util/check-config.sh:110-128]()

## 8.4 Rootless Mode

K3s supports running both server and agent components in rootless mode, allowing unprivileged users to manage lightweight Kubernetes clusters. Rootless execution leverages user namespaces, custom mount namespaces, user-space networking port drivers, and the `rootlessports` controller to forward traffic without requiring root permissions.

For architectural details on user namespace setup, storage mounts, port drivers, and rootless networking, see [Rootless Mode](#8.4).

Sources: [install.sh:1-1218]()

---

# Page: ETCD Snapshots & Backup

# ETCD Snapshots & Backup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/adrs/etcd-snapshot-cr.md](docs/adrs/etcd-snapshot-cr.md)
- [pkg/cluster/encrypt.go](pkg/cluster/encrypt.go)
- [pkg/datadir/datadir.go](pkg/datadir/datadir.go)
- [pkg/etcd/s3/config_secret.go](pkg/etcd/s3/config_secret.go)
- [pkg/etcd/s3/s3.go](pkg/etcd/s3/s3.go)
- [pkg/etcd/s3/s3_test.go](pkg/etcd/s3/s3_test.go)
- [pkg/etcd/snapshot.go](pkg/etcd/snapshot.go)
- [pkg/etcd/snapshot/types.go](pkg/etcd/snapshot/types.go)
- [pkg/etcd/snapshot_controller.go](pkg/etcd/snapshot_controller.go)
- [pkg/etcd/snapshot_handler.go](pkg/etcd/snapshot_handler.go)
- [pkg/kubectl/main.go](pkg/kubectl/main.go)
- [pkg/util/permissions/permissions_others.go](pkg/util/permissions/permissions_others.go)
- [pkg/util/permissions/permissions_windows.go](pkg/util/permissions/permissions_windows.go)
- [pkg/util/token.go](pkg/util/token.go)

</details>



This document covers K3s ETCD snapshot and backup functionality, including local snapshot management, S3 integration, retention policies, and automated scheduling. For general ETCD cluster management, see [ETCD Cluster Management](). For secrets encryption that may affect backup/restore procedures, see [Certificate, Token & Secrets Commands]().

## Overview

K3s provides comprehensive ETCD backup capabilities through an integrated snapshot system that supports both local storage and S3-compatible object storage. The system automatically handles snapshot creation, compression, metadata management, retention policies, and cross-storage reconciliation via Custom Resources (`ETCDSnapshotFile`) and legacy ConfigMap sync mechanisms [docs/adrs/etcd-snapshot-cr.md]().

**Snapshot System Architecture**

```mermaid
graph TB
    subgraph "SnapshotTriggers"
        CLI_CMDS["CLICommands"]
        CRON_SCHED["CronScheduler"]
        HTTP_API["HTTPAPIEndpoint"]
    end
    
    subgraph "CoreSnapshotEngine"
        ETCD_SNAP["ETCD.Snapshot()"]
        SNAP_IMPL["snapshot()"]
        ETCD_CLIENT["etcd.client.Save()"]
        SNAP_MUTEX["snapshotMu.TryLock()"]
    end
    
    subgraph "LocalStorage"
        SNAP_DIR["snapshotDir()"]
        COMPRESS["compressSnapshot()"]
        LOCAL_RET["snapshotRetention()"]
    end
    
    subgraph "S3Storage"
        S3_CTRL["s3.Controller.Start()"]
        S3_CLIENT["s3.Client.GetClient()"]
        S3_UPLOAD["s3.Upload()"]
    end
    
    subgraph "MetadataAndReconciliation"
        ESF_RESOURCES["ETCDSnapshotFileCRDs"]
        SNAP_CTRL["etcdSnapshotHandler.sync()"]
        CONFIGMAP["ConfigMapReconciliation"]
        RECONCILE["reconcileSnapshotData()"]
    end

    CLI_CMDS --> HTTP_API
    CRON_SCHED --> ETCD_SNAP
    HTTP_API --> ETCD_SNAP
    
    ETCD_SNAP --> SNAP_MUTEX
    SNAP_MUTEX --> SNAP_IMPL
    SNAP_IMPL --> ETCD_CLIENT
    
    ETCD_CLIENT --> SNAP_DIR
    SNAP_DIR --> COMPRESS
    SNAP_DIR --> LOCAL_RET
    
    SNAP_DIR --> S3_CTRL
    S3_CTRL --> S3_CLIENT
    S3_CLIENT --> S3_UPLOAD
    
    SNAP_DIR --> ESF_RESOURCES
    S3_UPLOAD --> ESF_RESOURCES
    ESF_RESOURCES --> SNAP_CTRL
    SNAP_CTRL --> CONFIGMAP
    ESF_RESOURCES --> RECONCILE
```

Sources: [pkg/etcd/snapshot.go:195-230](), [pkg/etcd/snapshot_controller.go:66-80](), [pkg/etcd/s3/s3.go:81-122]()

## Snapshot Creation Process

The snapshot creation process involves multiple stages from ETCD data extraction to storage and metadata management, controlled by `ETCD.Snapshot()` [pkg/etcd/snapshot.go:209-215]() and `ETCD.snapshot()` [pkg/etcd/snapshot.go:220-227]().

**Snapshot Creation Flow**

```mermaid
sequenceDiagram
    participant CRON as "CronScheduler"
    participant ETCD as "ETCD.Snapshot()"
    participant CLIENT as "etcd.Client"
    participant FS as "LocalFilesystem"
    participant S3 as "S3Client"
    participant K8S as "K8sAPIServer"
    
    CRON->>ETCD: "Scheduled snapshot trigger"
    ETCD->>ETCD: "snapshotMu.TryLock()"
    ETCD->>CLIENT: "client.Status() check learner"
    CLIENT-->>ETCD: "Leader status confirmed"
    
    ETCD->>ETCD: "Generate snapshot name"
    ETCD->>CLIENT: "snapshotv3.Save()"
    CLIENT->>FS: "Write snapshot data"
    
    alt "Compression enabled"
        ETCD->>ETCD: "compressSnapshot()"
        ETCD->>FS: "Remove uncompressed file"
    end
    
    ETCD->>ETCD: "snapshotRetention()"
    
    alt "S3 configured"
        ETCD->>S3: "s3client.Upload()"
        S3-->>ETCD: "S3 snapshot metadata"
        ETCD->>S3: "s3client.SnapshotRetention()"
    end
    
    ETCD->>K8S: "Create ETCDSnapshotFile"
    ETCD->>ETCD: "reconcileSnapshotData()"
```

Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/snapshot.go:106-153]()

### Core Snapshot Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `ETCD.Snapshot()` | [pkg/etcd/snapshot.go:209-215]() | Main snapshot orchestration wrapper |
| `snapshotv3.Save()` | [pkg/etcd/snapshot.go:263]() | ETCD data extraction via client v3 |
| `compressSnapshot()` | [pkg/etcd/snapshot.go:106-153]() | ZIP compression implementation |
| `snapshotRetention()` | [pkg/etcd/snapshot.go:912-960]() | Local retention enforcement |
| `etcdSnapshotHandler.sync()` | [pkg/etcd/snapshot_controller.go:71-148]() | Syncs snapshot CR to ConfigMap cache |

Sources: [pkg/etcd/snapshot.go:209-215](), [pkg/etcd/snapshot_controller.go:71-148]()

## Storage Locations and Management

K3s manages snapshots across multiple storage locations with automatic synchronization and reconciliation.

### Local Storage Structure

```
{DataDir}/db/
├── snapshots/                    # Main snapshot directory
│   ├── k3s-server-1234567890     # Uncompressed snapshot
│   ├── k3s-server-1234567890.zip # Compressed snapshot
│   └── k3s-server-1234567891.zip
```

The `snapshotDir()` function determines the snapshot directory, defaulting to `{DataDir}/db/snapshots` but allowing user configuration via `EtcdSnapshotDir`. Only the default directory is automatically created [pkg/etcd/snapshot.go:72-102]().

Sources: [pkg/etcd/snapshot.go:72-102]()

### S3 Integration

S3 storage is managed through the `s3.Controller` and `s3.Client` interfaces defined in `pkg/etcd/s3/s3.go` [pkg/etcd/s3/s3.go:58-75](). Credentials and settings can also be loaded dynamically from Kubernetes Secrets via `getConfigFromSecret()` [pkg/etcd/s3/config_secret.go:32-126]().

Sources: [pkg/etcd/s3/s3.go:58-75](), [pkg/etcd/s3/config_secret.go:32-126]()

## Metadata and Reconciliation System

As outlined in [docs/adrs/etcd-snapshot-cr.md](), K3s uses `ETCDSnapshotFile` Custom Resources to store snapshot metadata, avoiding legacy ConfigMap size limits [docs/adrs/etcd-snapshot-cr.md:11-23]().

**Metadata Reconciliation Architecture**

```mermaid
graph TB
    subgraph "MetadataSources"
        LOCAL_SNAP["LocalSnapshots"]
        S3_SNAP["S3Snapshots"]
    end
    
    subgraph "K8sResources"
        ESF["ETCDSnapshotFile<br/>CustomResources"]
        LEGACY_CM["LegacyConfigMap<br/>k3s-etcd-snapshots"]
    end
    
    subgraph "ReconciliationProcess"
        RECONCILE["reconcileSnapshotData()"]
        PAGER["pager.New() listing"]
        LABELS["LabelSelectors"]
    end

    LOCAL_SNAP --> RECONCILE
    S3_SNAP --> RECONCILE
    
    RECONCILE --> PAGER
    PAGER --> ESF
    ESF --> LEGACY_CM
    
    RECONCILE --> LABELS
```

Sources: [pkg/etcd/snapshot_controller.go:173-203](), [docs/adrs/etcd-snapshot-cr.md:40-56]()

### ETCDSnapshotFile Resources

Each snapshot is represented as a cluster-scoped K3s custom resource (`ETCDSnapshotFile`), translating fields via `File.ToETCDSnapshotFile` and `File.FromETCDSnapshotFile` [pkg/etcd/snapshot/types.go:117-204]().

Sources: [pkg/etcd/snapshot/types.go:117-204](), [docs/adrs/etcd-snapshot-cr.md:40-46]()

## Retention Policies and Cleanup

K3s implements retention policies at both local and S3 storage levels with configurable retention counts.

### Local Retention Implementation

The `snapshotRetention()` function scans the snapshot directory, sorts snapshots by creation time descending, and prunes files exceeding the configured retention limit [pkg/etcd/snapshot.go:912-960]().

Sources: [pkg/etcd/snapshot.go:912-960]()

### Configuration Parameters

| Parameter | CLI Flag | Environment Variable | Default | Purpose |
|-----------|----------|---------------------|---------|---------|
| `EtcdSnapshotRetention` | `--snapshot-retention` | `K3S_ETCD_SNAPSHOT_RETENTION` | 5 | Number of snapshots to retain |
| `EtcdSnapshotName` | `--name` | `K3S_ETCD_SNAPSHOT_NAME` | `on-demand` | Snapshot filename prefix |
| `EtcdSnapshotDir` | `--dir` | `K3S_ETCD_SNAPSHOT_DIR` | `{DataDir}/db/snapshots` | Storage directory |
| `EtcdSnapshotCompress` | `--snapshot-compress` | `K3S_ETCD_SNAPSHOT_COMPRESS` | `false` | Enable compression |
| `EtcdS3` | `--s3` | `K3S_ETCD_S3` | `false` | Enable S3 backup |

Sources: [pkg/etcd/snapshot.go:335-340]()

## Scheduled Snapshots

Automated snapshots are configured via cron expressions using `github.com/robfig/cron/v3`, wrapped with `cron.SkipIfStillRunning()` to prevent overlapping executions [pkg/etcd/snapshot.go:30-67]().

Sources: [pkg/etcd/snapshot.go:30-67]()

## CLI Operations and Server Interface

Snapshot operations are exposed via subcommands handled by `snapshotHandler()` which routes requests such as save, list, prune, and delete through the `/db/snapshot` HTTP endpoint [pkg/etcd/snapshot_handler.go:46-68]().

Sources: [pkg/etcd/snapshot_handler.go:46-68]()

## Error Handling and Recovery

Failed snapshots are recorded with error metadata in `ETCDSnapshotFile` objects with an `errorTTL` of 24 hours [pkg/etcd/snapshot.go:46-49](). Non-fatal errors are logged while ensuring that critical storage operations and rollbacks can proceed safely [pkg/etcd/snapshot_controller.go:118-140]().

Sources: [pkg/etcd/snapshot.go:45-49](), [pkg/etcd/snapshot_controller.go:118-140]()

---

# Page: Cluster Reset & Recovery

# Cluster Reset & Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [install.sh](install.sh)
- [install.sh.sha256sum](install.sh.sha256sum)
- [k3s.service](k3s.service)
- [package/rpm/install.sh](package/rpm/install.sh)
- [pkg/agent/syssetup/setup.go](pkg/agent/syssetup/setup.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)
- [tests/docker/selinux/selinux_test.go](tests/docker/selinux/selinux_test.go)
- [tests/install/ubuntu-2404/Vagrantfile](tests/install/ubuntu-2404/Vagrantfile)

</details>



## Purpose and Scope

This document describes K3s cluster reset and snapshot restoration procedures for embedded etcd clusters. It covers the mechanisms for resetting an etcd cluster to a single-node state, restoring cluster data from snapshots, and executing cleanup or uninstallation via bundled utility scripts. This page focuses on the technical implementation of reset and recovery operations within the codebase.

For information about creating and managing snapshots, see [ETCD Snapshots & Backup](#8.1). For general cluster initialization and bootstrap procedures, see [Bootstrap & Certificate System](#3.5).

Sources: [install.sh:773-959](), [pkg/etcd/etcd.go:348-456](), [pkg/cluster/bootstrap.go:245-370]()

## Overview

K3s provides cluster reset, recovery, and cleanup capabilities for operational maintenance. These operations allow administrators to recover from cluster failures, clean up failed installations, and rebuild clusters from known-good states. The reset process returns a multi-node etcd cluster to a single-node cluster, while the utility scripts enable complete cleanup and uninstallation.

**Key Components:**
- **Cluster Reset (`ETCD.Reset`)**: Converts a multi-node etcd cluster to a single-node cluster via `--cluster-reset` flag [pkg/etcd/etcd.go:348-456]()
- **Snapshot Restoration (`ETCD.Restore`)**: Rebuilds cluster state from an etcd snapshot using `--cluster-reset-restore-path` [pkg/etcd/etcd.go:412-433]()
- **Bootstrap Reconciliation (`ReconcileBootstrapData`)**: Synchronizes certificates and configuration between datastore and disk [pkg/cluster/bootstrap.go:245-370]()
- **k3s-killall.sh**: Terminates all K3s processes and cleans up runtime resources [install.sh:773-872]()
- **k3s-uninstall.sh**: Complete removal of K3s including files, services, and network configuration [install.sh:874-959]()

Sources: [install.sh:773-959](), [pkg/etcd/etcd.go:348-456](), [pkg/cluster/bootstrap.go:245-370]()

## Reset vs Restore Operations

| Operation | Purpose | Data Source | Final State | Code Function |
|-----------|---------|-------------|-------------|---------------+
| Cluster Reset | Remove all other etcd members, keeping current node | Local etcd data directory | Single-node cluster with existing data | `ETCD.Reset` [pkg/etcd/etcd.go:348-456]() |
| Cluster Reset + Restore | Replace cluster data with snapshot | Snapshot file (local or S3) | Single-node cluster with restored data | `ETCD.Restore` [pkg/etcd/etcd.go:412-433]() |
| Normal Startup | Join or start cluster normally | Existing data or bootstrap from other nodes | Multi-node cluster (if configured) | `Cluster.start` [pkg/cluster/managed.go:29-66]() |

The `--cluster-reset` flag controls reset behavior. When combined with `--cluster-reset-restore-path`, it performs both reset and restoration in a single operation.

Sources: [pkg/cluster/managed.go:42-56](), [pkg/etcd/etcd.go:348-456]()

## Cluster Reset Process

### Reset Trigger and Flag Management

The reset process is controlled by the `ClusterReset` configuration flag and a persistent reset-flag file on disk (`ETCD.ResetFile()`). This prevents accidental re-execution of destructive reset operations.

```mermaid
graph TD
    Start[k3sServerCmd] --> CheckResetFlag[ETCD.IsReset]
    CheckResetFlag --> ResetFlagExists{Reset flag exists?}
    
    ResetFlagExists -->|Yes, no restore path| Error[Return error: Reset already done]
    ResetFlagExists -->|Yes, with restore path| DoReset[ETCD.Reset]
    ResetFlagExists -->|No| DoReset
    
    DoReset --> RestorePath{Restore path set?}
    RestorePath -->|Yes| DownloadSnapshot[s3Controller.Download]
    RestorePath -->|No| GenerateName[ETCD.setName]
    
    DownloadSnapshot --> ValidateSnapshot[Validate snapshot file]
    ValidateSnapshot --> CallRestore[ETCD.Restore]
    CallRestore --> GenerateName
    
    GenerateName --> WriteResetFlag[ETCD.writeResetFlag]
    WriteResetFlag --> StartEtcd[ETCD.newCluster ForceNewCluster=true]
    
    StartEtcd --> WaitReady[ETCD.Test]
    WaitReady --> ResetAPIKey[Clear apiaddresses key]
    ResetAPIKey --> CheckMembers{Member list size == 1?}
    
    CheckMembers -->|No| UpdatePeerURL[Update peer URL to node IP]
    UpdatePeerURL --> WaitReady
    
    CheckMembers -->|Yes| Rebootstrap[storageBootstrap]
    Rebootstrap --> RegenDeps[GenServerDeps]
    RegenDeps --> Shutdown[signals.RequestShutdown]
```

Sources: [pkg/etcd/etcd.go:348-456](), [pkg/cluster/managed.go:29-66](), [pkg/etcd/etcd.go:299-328]()

### Reset Implementation Flow

The reset operation is implemented in the `ETCD.Reset()` method and consists of several stages:

**Stage 1: Snapshot Retrieval (if restoring)**
- If `ClusterResetRestorePath` is configured, download from S3 or validate local path [pkg/etcd/etcd.go:412-433]()
- S3 downloads use the `s3.Controller` to retrieve snapshots

**Stage 2: Name Generation**
- Force regeneration of member name via `setName(true)` [pkg/etcd/etcd.go:348-456]()
- Creates a new UUID-based name to avoid conflicts with previous cluster membership

**Stage 3: Reset Flag Management**
- Write reset-flag file to `${datadir}/db/reset-flag` via `writeResetFlag()` [pkg/etcd/etcd.go:299-328]()
- This flag prevents accidental re-runs of the reset operation

**Stage 4: Cluster Restart**
- Start etcd with `ForceNewCluster=true` flag via `newCluster(ctx, wg, true)` [pkg/etcd/etcd.go:910-928]()
- This etcd option removes all other members and reconfigures for single-node operation

**Stage 5: Validation and Cleanup**
- Poll etcd until single-node cluster is confirmed [pkg/etcd/etcd.go:382-386]()
- Clear the `apiaddresses` key to reset API server endpoint list
- Execute `rebootstrap()` callback to regenerate bootstrap data [pkg/cluster/managed.go:33-35]()
- Call `GenServerDeps()` to regenerate server dependencies
- Request shutdown with instructions for next steps

Sources: [pkg/etcd/etcd.go:348-456](), [pkg/etcd/etcd.go:910-928](), [pkg/cluster/managed.go:33-35]()

### URL Restrictions During Reset

During reset operations, etcd binds only to loopback addresses to prevent external connections mid-process:

```mermaid
graph LR
    subgraph "Normal Operation"
        ClientURL["listenClientURLs()\nnode-ip:2379"]
        PeerURL["listenPeerURLs()\nnode-ip:2380"]
    end
    
    subgraph "During Reset"
        ResetClient["listenClientURLs(reset=true)\n127.0.0.1:2379"]
        ResetPeer["listenPeerURLs(reset=true)\n127.0.0.1:2380"]
    end
    
    ClientURL -.-> ResetClient
    PeerURL -.-> ResetPeer
```

This is implemented in `listenClientURLs()`, `advertiseClientURLs()`, and `listenPeerURLs()` methods which evaluate the `reset` boolean parameter.

Sources: [pkg/etcd/etcd.go:986-1017]()

## Snapshot Restoration

### Snapshot Source Options

Snapshots can be restored from two sources:

| Source Type | Configuration Flag | Path Format |
|-------------|--------------------|-------------|
| Local File | `--cluster-reset-restore-path=/path/to/snapshot` | Absolute or relative file path |
| S3 Bucket | `--cluster-reset-restore-path=snapshot-name` + S3 config | Snapshot name (downloaded via `s3.Controller`) |

When S3 is configured via `--etcd-s3` flags, K3s attempts to download the snapshot using `s3.Controller.Download()` before restoration [pkg/etcd/etcd.go:412-433]().

Sources: [pkg/etcd/etcd.go:412-433]()

### Restoration Process

The snapshot restoration is handled by `ETCD.Restore()`. The restoration workflow:
1. Validates the snapshot file exists and is accessible [pkg/etcd/etcd.go:412-433]()
2. Stops etcd if currently running
3. Removes or backs up the existing etcd data directory
4. Extracts snapshot content to the etcd data directory using `snapshotv3` utilities [pkg/etcd/etcd.go:49]()
5. Reconfigures cluster metadata for single-node operation

Sources: [pkg/etcd/etcd.go:412-433](), [pkg/etcd/etcd.go:49]()

### S3 Integration Sequence

```mermaid
sequenceDiagram
    participant User
    participant ETCD as "ETCD.Reset()"
    participant S3 as "s3.Controller"
    participant FS as "File System"
    participant Restore as "ETCD.Restore()"
    
    User->>ETCD: --cluster-reset --cluster-reset-restore-path=snap1
    ETCD->>ETCD: Check config.EtcdS3
    alt S3 Configured
        ETCD->>S3: getS3Client(ctx)
        S3-->>ETCD: S3 client
        ETCD->>S3: Download(ctx, "snap1", snapshotDir)
        S3->>FS: Fetch from bucket
        S3-->>ETCD: Local file path
    end
    
    ETCD->>FS: Validate snapshot file
    FS-->>ETCD: File confirmed
    ETCD->>Restore: Restore(ctx)
    Restore->>FS: Extract to data dir
    Restore-->>ETCD: Complete
```

Sources: [pkg/etcd/etcd.go:412-433]()

## Bootstrap Data Reconciliation

### Certificate Backup During Reset

When cluster reset is performed, K3s creates a backup of the TLS certificate directory within `ReconcileBootstrapData()` before overwriting files:

```mermaid
graph TD
    ReconcileStart[ReconcileBootstrapData] --> CheckReset{config.ClusterReset set?}
    
    CheckReset -->|No| CompareFiles[Compare disk vs datastore timestamps]
    CheckReset -->|Yes| BackupCerts[Backup tls directory]
    
    BackupCerts --> BackupPath[Create backup dir tls-TIMESTAMP]
    BackupPath --> CopyTLS[Copy datadir/tls to backup]
    CopyTLS --> ForceUpdate[Set updateDisk = true]
    ForceUpdate --> WriteFiles[WriteToDiskFromStorage]
    
    CompareFiles --> NewerCheck{Files newer on disk?}
    NewerCheck -->|Yes| FatalError[logrus.Fatal cluster outage risk]
    NewerCheck -->|No| NeedUpdate{Datastore files newer?}
    
    NeedUpdate -->|Yes| WriteFiles
    NeedUpdate -->|No| NoAction[No action needed]
```

Sources: [pkg/cluster/bootstrap.go:245-370]()

### Bootstrap Data Synchronization

Bootstrap data synchronization ensures consistency between the etcd datastore and on-disk certificates/keys. The reconciliation function `ReconcileBootstrapData()` reads encrypted bootstrap blocks, decrypts them via `util.NormalizeToken()`, and writes them to disk [pkg/cluster/bootstrap.go:245-370]().

Sources: [pkg/cluster/bootstrap.go:245-370]()

## Post-Reset Procedures

### Rebootstrap and Dependency Regeneration

After reset completes successfully, K3s executes:
1. **`storageBootstrap()`**: Regenerates and saves bootstrap data to the datastore with correct encryption [pkg/cluster/storage.go:149-204]()
2. **`GenServerDeps()`**: Regenerates server dependencies including kubeconfigs and certificates [pkg/etcd/etcd.go:370-381]()

Sources: [pkg/cluster/storage.go:149-204](), [pkg/etcd/etcd.go:370-381]()

### Node Password Secret Cleanup

When a cluster is reset, K3s registers a control task to delete the node password secret (`deleteNodePasswdSecret`), ensuring disk and datastore password synchronization [pkg/cluster/managed.go:58-62]():

```mermaid
sequenceDiagram
    participant Start as "Cluster.start()"
    participant Flag as "ETCD.IsReset()"
    participant Controller as "deleteNodePasswdSecret()"
    participant K8s as "Kubernetes API"
    
    Start->>Flag: Check reset status
    Flag-->>Start: true
    Start->>Controller: Register in ClusterControllerStarts
    Note over Controller: Wait for API server readiness
    Controller->>K8s: nodepassword.Delete(nodeName)
    K8s-->>Controller: Deleted or NotFound
```

Sources: [pkg/cluster/managed.go:58-62](), [pkg/cluster/managed.go:133-143]()

## Cleanup and Uninstall Utilities

### Utility Script Generation

The installation scripts (`install.sh`, `package/rpm/install.sh`) generate maintenance utilities in `${BIN_DIR}` (default `/usr/local/bin`):
- **`k3s-killall.sh`**: Terminates all K3s-related processes and cleans up runtime mounts and network namespaces [install.sh:773-872]()
- **`k3s-uninstall.sh`**: Complete removal of binaries, configuration, and systemd services [install.sh:874-959]()

Sources: [install.sh:773-959](), [package/rpm/install.sh:86-90]()

### k3s-killall.sh Execution Flow

```mermaid
graph TD
    Start[k3s-killall.sh] --> StopService[Stop systemd or openrc services]
    StopService --> KillShims[killtree containerd-shim processes]
    KillShims --> UnmountPaths[Unmount run/k3s and kubelet pods]
    UnmountPaths --> DeleteCNI[ip netns delete cni-*]
    DeleteCNI --> RemoveInterfaces[Delete cni0, flannel.1, kube-ipvs0]
    RemoveInterfaces --> ClearRules[Clean iptables/ip6tables KUBE rules]
    ClearRules --> End[Complete]
```

Sources: [install.sh:773-872]()

### k3s-uninstall.sh Execution Flow

```mermaid
graph TD
    Start[k3s-uninstall.sh] --> RunKillall[Execute k3s-killall.sh]
    RunKillall --> DisableSvc[Disable systemd/openrc service]
    DisableSvc --> RemoveFiles[Remove unit and env files]
    RemoveFiles --> CheckOther{Other services exist?}
    CheckOther -->|Yes| SkipBin[Keep binaries and exit]
    CheckOther -->|No| CleanDirs[clean_mounted_directory data dir]
    CleanDirs --> RemoveBins[Remove k3s, kubectl, crictl, ctr]
    RemoveBins --> RemoveSELinux[Remove k3s-selinux package]
    RemoveBins --> End[Complete]
```

Sources: [install.sh:874-959]()

## Single-Node Recovery Scenarios

### Recovery After etcd Quorum Loss

When an etcd cluster loses quorum, single-node recovery requires resetting the cluster:
1. Stop K3s on all nodes
2. On the surviving node, execute: `k3s server --cluster-reset` [pkg/etcd/etcd.go:348-456]()
3. Remove the reset flag: `rm /var/lib/rancher/k3s/db/reset-flag` [pkg/etcd/etcd.go:322-328]()
4. Restart K3s normally: `systemctl start k3s`
5. On other nodes, clear data: `rm -rf /var/lib/rancher/k3s/server/db`
6. Rejoin other nodes using `--server` and `--token`

Sources: [pkg/etcd/etcd.go:348-456](), [pkg/cluster/bootstrap.go:347-370]()

### Recovery After Full Cluster Failure

```mermaid
graph TD
    Start[Full Cluster Outage] --> ChooseNode[Select recovery node]
    ChooseNode --> CleanData[rm -rf /var/lib/rancher/k3s/server/db]
    CleanData --> RestoreCmd[k3s server --cluster-reset --cluster-reset-restore-path=SNAPSHOT]
    RestoreCmd --> ExtractData[ETCD.Restore extracts snapshot]
    ExtractData --> SingleNodeStart[Start single-node cluster]
    SingleNodeStart --> ShutdownReq[Shutdown requested]
    ShutdownReq --> RmFlag[rm /var/lib/rancher/k3s/db/reset-flag]
    RmFlag --> NormalStart[systemctl start k3s]
    NormalStart --> RejoinOthers[Rejoin secondary worker/server nodes]
```

Sources: [pkg/etcd/etcd.go:412-450]()

## Implementation Reference

### Key Code Paths

- **Reset Entry Point**: [pkg/cluster/managed.go:29-66]() (`Cluster.start`), [pkg/etcd/etcd.go:348-456]() (`ETCD.Reset`)
- **Reset Flag Validation**: [pkg/etcd/etcd.go:299-328]() (`clearReset`, `IsReset`, `ResetFile`)
- **Bootstrap Reconciliation**: [pkg/cluster/bootstrap.go:245-370]() (`ReconcileBootstrapData`)
- **Storage Bootstrapping**: [pkg/cluster/storage.go:149-204]() (`storageBootstrap`)

### Configuration Flags

| Flag / Field | Type | Purpose |
|--------------|------|---------|
| `ClusterReset` | `bool` | Triggers single-node etcd reset |
| `ClusterResetRestorePath` | `string` | File path or snapshot name for restoration |
| `EtcdS3` | `*s3.Config` | S3 parameters for downloading snapshots |

Sources: [pkg/cluster/managed.go:42-50](), [pkg/etcd/etcd.go:412-413]()

Sources: [install.sh:773-959](), [pkg/etcd/etcd.go:348-456](), [pkg/cluster/bootstrap.go:245-370]()

---

# Page: System Configuration & Validation

# System Configuration & Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/ansible/README.md](contrib/ansible/README.md)
- [contrib/util/check-config.sh](contrib/util/check-config.sh)
- [contrib/util/generate-custom-ca-certs.sh](contrib/util/generate-custom-ca-certs.sh)
- [contrib/util/rotate-default-ca-certs.sh](contrib/util/rotate-default-ca-certs.sh)
- [pkg/agent/loadbalancer/utility_windows.go](pkg/agent/loadbalancer/utility_windows.go)
- [pkg/agent/run_linux.go](pkg/agent/run_linux.go)
- [pkg/agent/run_windows.go](pkg/agent/run_windows.go)
- [pkg/cgroups/cgroups_linux.go](pkg/cgroups/cgroups_linux.go)
- [pkg/cgroups/cgroups_windows.go](pkg/cgroups/cgroups_windows.go)
- [tests/perf/README.md](tests/perf/README.md)

</details>



## Purpose and Scope

This page documents the system configuration requirements, validation mechanisms, and automatic setup procedures that K3s performs to ensure proper operation. It covers kernel configuration checks, programmatic cgroup validation (`pkg/cgroups/cgroups_linux.go`), kernel module requirements, sysctl tuning, resource limits, and contrib utility scripts (`contrib/util/check-config.sh`).

For installation script mechanics, see [Install Script Mechanics](#2.1). For ETCD snapshot operations and recovery procedures, see [ETCD Snapshots & Backup](#8.1) and [Cluster Reset & Recovery](#8.2).

---

## 1. System Validation & Configuration Flow

K3s performs validation and configuration in multiple phases during installation, service initialization, and runtime. The system orchestration bridges shell-level checks with Go runtime initialization functions.

```mermaid
flowchart TD
    subgraph ShellSpace["Shell Validation (install.sh / check-config.sh)"]
        Start["Installation Start"] --> VerifySystem["verify_system()"]
        VerifySystem --> CheckConfig["contrib/util/check-config.sh"]
        CheckConfig --> VerifyArch["setup_verify_arch()"]
    end

    subgraph GoRuntimeSpace["Go Runtime Initialization (pkg/agent/syssetup & pkg/cgroups)"]
        VerifyArch --> RuntimeSetup["syssetup.Configure()"]
        RuntimeSetup --> LoadModules["loadKernelModule()"]
        LoadModules --> SetSysctls["Set Sysctl Values"]
        SetSysctls --> ValidateCgroup["cgroups.Validate()"]
    end

    ValidateCgroup --> Ready["System Ready"]

    style Start fill:none
    style Ready fill:none
```

**Sources:** [install.sh:119-129](), [contrib/util/check-config.sh:1-49](), [pkg/agent/syssetup/setup.go:31-80](), [pkg/cgroups/cgroups_linux.go:20-29]()

---

## 2. Kernel Configuration Validation (`check-config.sh`)

K3s provides and utilizes host configuration validation tools adapted from container runtimes to verify that the host kernel has all required flags, storage drivers, and cgroup options enabled.

### Validation Script Mechanics

The `contrib/util/check-config.sh` script inspects compressed or uncompressed kernel configuration files (`/proc/config.gz`, `/boot/config-*`) and evaluates flags against container runtime expectations:

* **Flag Verification**: `is_set()`, `is_set_in_kernel()`, and `is_set_as_module()` parse `CONFIG_*` definitions [contrib/util/check-config.sh:47-55]().
* **User Namespace Checks**: `check_distro_userns()` detects RHEL/CentOS 7 distributions and verifies whether `user_namespace.enable=1` is present in `/proc/cmdline` [contrib/util/check-config.sh:154-165]().
* **Binary & Link Auditing**: Verifies local `.sha256sums` and symbolic links in utility packages [contrib/util/check-config.sh:175-208]().

**Sources:** [contrib/util/check-config.sh:1-261]()

---

## 3. Programmatic Cgroup Validation & Inspection

K3s implements robust programmatic validation of Linux control groups (cgroups) for both v1 and v2 hierarchies via `pkg/cgroups/cgroups_linux.go`.

### Code Entity Architecture: Cgroup Validation

The following diagram maps the natural language validation concepts directly to functions and managers inside `pkg/cgroups/cgroups_linux.go`.

```mermaid
flowchart TD
    subgraph CodeSpace["pkg/cgroups/cgroups_linux.go"]
        Validate["cgroups.Validate()"] --> ModeCheck{{"cgroups.Mode()"}}
        ModeCheck -->|Unified / v2| ValV2["cgroups_linux.go:validateCgroupsV2()"]
        ModeCheck -->|Legacy / Hybrid| ValV1["cgroups_linux.go:validateCgroupsV1()"]

        ValV2 --> NewMgr["cgroupsv2.NewManager()"]
        NewMgr --> RootControllers["manager.RootControllers()"]

        ValV1 --> DefaultV1["cgroupsv1.Default()"]

        CheckCgroups["cgroups.CheckCgroups()"] --> ParseProc["Open /proc/self/cgroup"]
        ParseProc --> DetectControllers["Detect cpu, cpuset, memory"]
    end

    style Validate fill:none
    style ValV2 fill:none
    style ValV1 fill:none
    style CheckCgroups fill:none
```

### Cgroup Validation Logic

* **`Validate()`**: Determines the cgroup mode (`cgroups.Unified`, `cgroups.Legacy`, or `cgroups.Hybrid`) and dispatches to version-specific validators [pkg/cgroups/cgroups_linux.go:20-29]().
* **`validateCgroupsV1()`**: Inspects default v1 controllers and logs warnings or errors if `cpuset` or `memory` controllers are missing [pkg/cgroups/cgroups_linux.go:31-53]().
* **`validateCgroupsV2()`**: Instantiates a `cgroupsv2` manager on `/sys/fs/cgroup` and verifies availability of `cpu`, `cpuset`, and `memory` controllers [pkg/cgroups/cgroups_linux.go:55-74]().
* **`CheckCgroups()`**: Parses `/proc/self/cgroup` and `/proc/1/cgroup` to establish `kubeletRoot` and `runtimeRoot` paths and active controllers [pkg/cgroups/cgroups_linux.go:76-177]().

**Sources:** [pkg/cgroups/cgroups_linux.go:1-177]()

---

## 4. Kernel Module & Sysctl Requirements

### Kernel Module Loading

K3s requires specific kernel modules for networking, container operations, and traffic filtering. These are loaded via systemd `ExecStartPre` hooks and runtime initializers.

| Module Name | Purpose | IPv6 Only |
|-------------|---------|-----------|
| `overlay` | OverlayFS for container layers | No |
| `nf_conntrack` | Connection tracking | No |
| `br_netfilter` | Bridge netfilter support | No |
| `iptable_nat` | IPv4 NAT table | No |
| `iptable_filter` | IPv4 filter table | No |

**Sources:** [install.sh:1007-1008](), [pkg/agent/syssetup/setup.go:18-43]()

### Core Sysctl Settings

K3s configures kernel parameters via sysctl to enable proper networking and connection tracking behavior during `syssetup.Configure()`:

| Sysctl Path | Value | Purpose |
|-------------|-------|---------|
| `net/ipv4/conf/all/forwarding` | `1` | Enable IPv4 packet forwarding |
| `net/bridge/bridge-nf-call-iptables` | `1` | Enable iptables processing for bridge traffic |
| `net/ipv6/conf/all/forwarding` | `1` (if IPv6) | Enable IPv6 packet forwarding |
| `net/bridge/bridge-nf-call-ip6tables` | `1` (if IPv6) | Enable ip6tables processing for bridge traffic |

**Sources:** [pkg/agent/syssetup/setup.go:48-80]()

---

## 5. System Resource Limits & Service Configuration

K3s configures systemd service limits to prevent resource accounting overhead and ensure containers scale properly.

| Limit Name | Value | Purpose |
|------------|-------|---------|
| `LimitNOFILE` | `1048576` | Maximum open file descriptors (1M) |
| `LimitNPROC` | `infinity` | Maximum number of processes |
| `LimitCORE` | `infinity` | Maximum core dump size |
| `TasksMax` | `infinity` | Maximum number of tasks |

**Sources:** [install.sh:998-1003](), [package/rpm/install.sh:684-690]()

---

## 6. Contrib Utility Scripts & Certificate Tools

K3s bundles operational helper scripts under `contrib/util/` for custom certificate authorities and certificate rotation:

* **`generate-custom-ca-certs.sh`**: Bootstraps custom root, intermediate, and leaf CAs under `/var/lib/rancher/k3s/server/tls` prior to initial startup [contrib/util/generate-custom-ca-certs.sh:1-161]().
* **`rotate-default-ca-certs.sh`**: Generates new self-signed root CAs, cross-signs them with existing root CAs, and generates updated leaf CAs to allow zero-downtime CA rotation [contrib/util/rotate-default-ca-certs.sh:1-134]().

**Sources:** [contrib/util/generate-custom-ca-certs.sh:1-161](), [contrib/util/rotate-default-ca-certs.sh:1-134]()

---

# Page: Rootless Mode

# Rootless Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/rootless/mounts.go](pkg/rootless/mounts.go)
- [pkg/rootless/portdriver.go](pkg/rootless/portdriver.go)
- [pkg/rootless/rootless.go](pkg/rootless/rootless.go)
- [pkg/rootlessports/controller.go](pkg/rootlessports/controller.go)
- [tests/e2e/embeddedmirror/Vagrantfile](tests/e2e/embeddedmirror/Vagrantfile)
- [tests/e2e/privateregistry/Vagrantfile](tests/e2e/privateregistry/Vagrantfile)
- [tests/e2e/rootless/Vagrantfile](tests/e2e/rootless/Vagrantfile)
- [tests/e2e/rootless/rootless_test.go](tests/e2e/rootless/rootless_test.go)
- [tests/e2e/s3/Vagrantfile](tests/e2e/s3/Vagrantfile)
- [tests/e2e/scripts/setup_rootless.sh](tests/e2e/scripts/setup_rootless.sh)
- [tests/e2e/startup/Vagrantfile](tests/e2e/startup/Vagrantfile)

</details>



## Purpose and Scope

K3s supports running in **Rootless Mode**, enabling unprivileged users to execute K3s server or agent components without requiring root (UID 0) privileges on the host system. This execution model utilizes Linux user namespaces, mount namespaces, cgroups v2, network namespaces managed by `slirp4netns`, and `RootlessKit` to isolate the container runtime, storage, and networking layers.

This document details the internal architecture of K3s rootless execution, covering the process lifecycle, sysctl validation, mount namespace overlay setup, port driver abstractions, and the `rootlessports` Kubernetes controller that maps container/service ports to the host namespace.

Sources: `[pkg/rootless/rootless.go:1-87]()`

---

## 1. Rootless Execution Lifecycle & Process Model

When K3s is invoked in rootless mode, it follows a multi-stage re-execution pattern mediated by `RootlessKit`. The parent process validates system capabilities, configures namespaces, and spawns a child process inside isolated user, mount, PID, IPC, UTS, and cgroup namespaces.

### Process States and Environment Variables

The orchestration engine relies on internal environment variables to distinguish between execution stages:
* `_K3S_ROOTLESS_FD`: File descriptor passing environment for child processes (`[pkg/rootless/rootless.go:25]()`).
* `_K3S_ROOTLESS_SOCK`: Path to the RootlessKit API UNIX socket exposed to internal controllers (`[pkg/rootless/rootless.go:26]()`).
* `K3S_ROOTLESS_PORT_DRIVER`: Selects either the `builtin` or `slirp4netns` port driver (`[pkg/rootless/rootless.go:33]()`).

```mermaid
graph TD
  Start["K3s Rootless Entry"] --> CheckEnv{{"Check Environment"}}
  CheckEnv -->|"hasFD (Child)"| ChildExec["child.Child() [pkg/rootless/rootless.go:55]"]
  CheckEnv -->|"hasChildEnv"| MountSetup["setupMounts() [pkg/rootless/rootless.go:63]"]
  CheckEnv -->|"Parent (Default)"| ValidateSys["validateSysctl() [pkg/rootless/rootless.go:67]"]
  ValidateSys --> ParentOpt["createParentOpt() [pkg/rootless/rootless.go:70]"]
  ParentOpt --> ParentExec["parent.Parent() [pkg/rootless/rootless.go:79]"]
  ParentExec --> Exit["os.Exit(0) [pkg/rootless/rootless.go:84]"]

  sub5["Code Entities"]
  style sub5 fill:none,stroke:none
  click ChildExec "[pkg/rootless/rootless.go:55]"
  click MountSetup "[pkg/rootless/mounts.go:18]"
  click ValidateSys "[pkg/rootless/rootless.go:89]"
  click ParentOpt "[pkg/rootless/rootless.go:133]"
```

Sources: `[pkg/rootless/rootless.go:24-87]()`

---

## 2. System Validation & Prerequisites

Before initializing namespaces, the parent process invokes `validateSysctl()` to ensure the host kernel is correctly configured for unprivileged user namespaces and packet forwarding (`[pkg/rootless/rootless.go:89-108]()`).

### Required Sysctls and Configurations
1. `kernel.unprivileged_userns_clone`: Must be set to `1` on distributions requiring explicit enabling.
2. `net.ipv4.ip_forward`: Required to be `1` for container networking and routing.
3. **Cgroup v2 & Delegation**: Cgroup v2 unified hierarchy is highly recommended. K3s attempts to evacuate processes into a dedicated cgroup (`k3s_evac`) if writable (`[pkg/rootless/rootless.go:148-161]()`).
4. **UID/GID Mapping**: Systems must have `newuidmap` and `newgidmap` installed, with entries in `/etc/subuid` and `/etc/subgid` for the executing user.

Sources: `[pkg/rootless/rootless.go:89-108]()`, `[pkg/rootless/rootless.go:133-161]()`

---

## 3. Mount Namespace & Overlay Setup

Because rootless users cannot mount arbitrary filesystems on host paths, K3s sets up a private mount namespace inside the child process. The `setupMounts()` function replaces restricted system directories with private `tmpfs` mounts and bind-mounts state directories into them (`[pkg/rootless/mounts.go:18-61]()`).

### Mount Mapping Table

| Target Path (Host/Namespace) | Backing State Directory | Description |
| :--- | :--- | :--- |
| `/var/log` | `<stateDir>/logs` | System and component logs |
| `/var/lib/cni` | `<stateDir>/cni` | CNI plugin state and IPAM |
| `/var/lib/kubelet` | `<stateDir>/kubelet` | Kubelet volumes and plugin state |
| `/etc/rancher` | `<stateDir>/etc/rancher` | Configuration files |
| `/run/k3s/containerd` | `<runDir>/k3s/containerd` | Containerd runtime sockets and state |

Additionally, if `kernel.dmesg_restrict` prevents reading `/dev/kmsg`, K3s bind-mounts `/dev/null` onto `/dev/kmsg` to satisfy Kubelet startup checks (`[pkg/rootless/mounts.go:48-58]()`).

```mermaid
graph TD
  SetupMounts["setupMounts() [pkg/rootless/mounts.go:18"] --> CleanLinks["Remove Rootful Symlinks [pkg/rootless/mounts.go:20]"]
  CleanLinks --> ResolveRun["resolveRunDir() [pkg/rootless/mounts.go:102]"]
  ResolveRun --> LoopMounts["Iterate mountMap [pkg/rootless/mounts.go:42]"]
  LoopMounts --> SetupTmpfs["setupMount() tmpfs & bind [pkg/rootless/mounts.go:63]"]
  SetupTmpfs --> CheckDmesg["Check /dev/kmsg [pkg/rootless/mounts.go:48]"]

  sub6["Code Entities"]
  style sub6 fill:none,stroke:none
  click SetupMounts "[pkg/rootless/mounts.go:18]"
  click CleanLinks "[pkg/rootless/mounts.go:20]"
  click ResolveRun "[pkg/rootless/mounts.go:102]"
  click SetupTmpfs "[pkg/rootless/mounts.go:63]"
  click CheckDmesg "[pkg/rootless/mounts.go:48]"
```

Sources: `[pkg/rootless/mounts.go:18-112]()`

---

## 4. Network and Port Drivers

Network isolation is provided by `slirp4netns`, creating a user-space networking stack connected via a TAP device (`tap0`) inside the child namespace (`[pkg/rootless/rootless.go:198-205]()`).

### Port Driver Abstraction
Port forwarding from the host network namespace into the rootless child namespace is managed via the `portDriver` interface (`[pkg/rootless/portdriver.go:25-31]()`):

* **`builtinDriver`**: Uses RootlessKit's built-in userspace port proxy (`[pkg/rootless/portdriver.go:33-56]()`).
* **`slirp4netnsDriver`**: Leverages `slirp4netns` socket API for port forwarding (`[pkg/rootless/portdriver.go:58-84]()`).

```mermaid
classDiagram
  class portDriver {
    <<interface>>
    +NewParentDriver() (port.ParentDriver, error)
    +NewChildDriver() port.ChildDriver
    +LogWriter() io.Writer
    +SetStateDir(string)
    +APISocketPath() string
  }
  class builtinDriver {
    -logWriter io.Writer
    -stateDir string
    +NewParentDriver()
    +NewChildDriver()
  }
  class slirp4netnsDriver {
    -logWriter io.Writer
    -stateDir string
    +NewParentDriver()
    +NewChildDriver()
    +APISocketPath() string
  }
  portDriver <|-- builtinDriver : implements
  portDriver <|-- slirp4netnsDriver : implements

  click portDriver "[pkg/rootless/portdriver.go:25]"
  click builtinDriver "[pkg/rootless/portdriver.go:33]"
  click slirp4netnsDriver "[pkg/rootless/portdriver.go:58]"
```

Sources: `[pkg/rootless/rootless.go:198-210]`, `[pkg/rootless/portdriver.go:1-98]()`

---

## 5. Rootlessports Controller

Because unprivileged users cannot bind to privileged ports (< 1024) directly on the host, K3s runs the `rootlessports` controller (`[pkg/rootlessports/controller.go:23-58]`). This controller watches Kubernetes `Service` objects and dynamically registers port forwarding rules with the RootlessKit API socket (`[pkg/rootless/rootless.go:26]()`).

### Controller Reconciliation Workflow
1. **Socket Connection**: The controller connects to the RootlessKit API socket (`rootless.Sock`), retrying for up to 30 seconds (`[pkg/rootlessports/controller.go:29-44]()`).
2. **Service Watch**: Registers an event handler (`corev1.ServiceController.OnChange`) to monitor Kubernetes services (`[pkg/rootlessports/controller.go:54]()`).
3. **Port Mapping**:
   * Inspects LoadBalancer ingress IPs and service ports (`[pkg/rootlessports/controller.go:143-167]()`).
   * Ports $\le 1024$ are mapped with an offset (e.g., `10000 + port`) or forwarded via RootlessKit port manager (`[pkg/rootlessports/controller.go:160-164]()`).
   * Calls `rootlessClient.PortManager().AddPort()` and `RemovePort()` to synchronize active bindings (`[pkg/rootlessports/controller.go:101-123]()`).

```mermaid
sequenceDiagram
  participant SC as "ServiceController [pkg/rootlessports/controller.go:54]"
  print HC as "handler.serviceChanged [pkg/rootlessports/controller.go:69]"
  participant RC as "rootlessClient.PortManager [pkg/rootlessports/controller.go:75]"

  SC->>HC: Service event / Enqueue all
  HC->>RC: ListPorts(ctx)
  RC-->>HC: Return bound ports
  HC->>HC: toBindPorts() evaluation
  loop For each port delta
    HC->>RC: AddPort() / RemovePort()
  end

  rect rgb(240, 240, 240)
    note right of SC: Code Entities: [pkg/rootlessports/controller.go:23-126]
  end
```

Sources: `[pkg/rootlessports/controller.go:23-171]()`

---

# Page: Development & Contributing

# Development & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/cut_release.md](.github/ISSUE_TEMPLATE/cut_release.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/os_validation.md](.github/ISSUE_TEMPLATE/os_validation.md)
- [.github/workflows/issue-filter.yaml](.github/workflows/issue-filter.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS](MAINTAINERS)
- [docs/contrib/code_conventions.md](docs/contrib/code_conventions.md)
- [docs/contrib/continuous_integration.md](docs/contrib/continuous_integration.md)
- [docs/contrib/development.md](docs/contrib/development.md)
- [docs/contrib/git_workflow.md](docs/contrib/git_workflow.md)

</details>



This page serves as the high-level guide for developers contributing to k3s, outlining the contribution guidelines, code structure, local development workflows, and architectural decision records. K3s relies on a community-driven development model governed by DCO requirements, rigorous continuous integration pipelines, and containerized build environments [CONTRIBUTING.md:1-70](), [docs/contrib/continuous_integration.md:1-50]().

As a parent page, this document provides a high-level overview of the development ecosystem. For detailed technical specifications, code conventions, and step-by-step instructions, please refer to the child sections below:
- For contribution workflows, DCO requirements, issue templates, and maintainer guidelines, see [Contributing Guidelines](#9.1).
- For repository layout, package organization, and architectural design patterns, see [Code Structure & Organization](#9.2).
- For local environment setup, build procedures, and test execution, see [Local Development Setup](#9.3).
- For design decisions (ADRs) and release documentation, see [Architecture Decision Records & Release Docs](#9.4).

Sources: [CONTRIBUTING.md:1-70](), [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:1-50]()

---

## 9.1. Contributing Guidelines

Contributing code, documentation, and issues to k3s follows a structured open-source workflow. All code contributions must adhere to Go and POSIX shell coding standards defined in `docs/contrib/code_conventions.md`, respect the project branching model in `docs/contrib/git_workflow.md`, and carry a Developer Certificate of Origin (DCO) sign-off (`git commit -s`) [CONTRIBUTING.md:42-56](), [docs/contrib/code_conventions.md:1-37](), [docs/contrib/git_workflow.md:1-102](). Pull requests require review and approval from project maintainers listed in `MAINTAINERS` [MAINTAINERS:1-23](), [CONTRIBUTING.md:57-68]().

Issues and bug reports must utilize the standard templates provided under `.github/ISSUE_TEMPLATE/` (such as `bug_report.md` and `feature_request.md`) to ensure environmental reproducibility and proper categorization [CONTRIBUTING.md:17-20](), [.github/ISSUE_TEMPLATE/bug_report.md:1-37]().

For detailed documentation on DCO rules, PR lifecycle management, code conventions, and maintainer workflows, see [Contributing Guidelines](#9.1).

Sources: [CONTRIBUTING.md:1-100](), [MAINTAINERS:1-23](), [.github/ISSUE_TEMPLATE/bug_report.md:1-37](), [docs/contrib/code_conventions.md:1-37](), [docs/contrib/git_workflow.md:1-102]()

---

## 9.2. Code Structure & Organization

The k3s repository is structured to cleanly separate server control plane orchestration, agent runtime setup, embedded databases (`kine`, `etcd`), and integration controllers. Go modules leverage extensive `replace` directives in `go.mod` to pin upstream Kubernetes components (`k8s.io/*`) and specialized forks (such as `k3s-io/containerd` and `k3s-io/etcd`) [go.mod:1-76](), [docs/contrib/development.md:74-76]().

```mermaid
graph TB
    subgraph "Code Structure Space"
        CMD["cmd/<br/>server, agent, etcd-snapshot"]
        PKG["pkg/<br/>daemons, controllers, cluster, version"]
        TESTS["tests/<br/>integration, e2e, docker"]
        SCRIPTS["scripts/<br/>build, download, validate, package"]
        MANIFESTS["manifests/<br/>Embedded Kubernetes Addons"]
    end

    subgraph "Core Package Entity Space"
        DAEMONS["pkg/daemons/<br/>config, control, agent"]
        CONTROLLER["pkg/controller/<br/>manifest, helm"]
        ETCD["pkg/etcd/<br/>member management, snapshots"]
        TUNNEL["pkg/remotedialer/<br/>WebSocket tunnel system"]
    end

    CMD --> PKG
    PKG --> DAEMONS
    PKG --> CONTROLLER
    PKG --> ETCD
    PKG --> TUNNEL
    SCRIPTS --> CMD
    MANIFESTS --> CONTROLLER
```

For detailed explanations of repository directories, package hierarchies, and architectural patterns, see [Code Structure & Organization](#9.2).

Sources: [go.mod:1-76](), [docs/contrib/development.md:74-76](), [docs/contrib/code_conventions.md:28-34]()

---

## 9.3. Local Development Setup

Building and testing k3s locally can be performed directly using Go toolchains or via the containerized Dapper build environment defined in `Dockerfile.dapper` [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:35-50](). Dapper ensures a reproducible GNU Linux toolchain with static linking capabilities (`musl-dev`, `libseccomp`, `sqlite-static`) across diverse host operating systems [Dockerfile.dapper:1-60](), [docs/contrib/development.md:15-48]().

```mermaid
graph LR
    subgraph "Build Execution Flow"
        DEV["Developer Workstation<br/>macOS / Linux / Windows WSL2"]
        DAPPER["Dockerfile.dapper<br/>Containerized Environment"]
        SCRIPTS["scripts/build<br/>& scripts/validate"]
        BIN["bin/k3s<br/>Static Binary Artifact"]
    end

    DEV -->|make / dapper| DAPPER
    DAPPER --> SCRIPTS
    SCRIPTS --> BIN
```

For comprehensive instructions on setting up your local environment, invoking build scripts, and executing unit/integration test suites, see [Local Development Setup](#9.3).

Sources: [Dockerfile.dapper:1-60](), [docs/contrib/development.md:1-76](), [docs/contrib/continuous_integration.md:1-50]()

---

## 9.4. Architecture Decision Records & Release Docs

Key architectural decisions—such as standalone containerd integration, dual-stack network policies, token rotation mechanisms, and etcd snapshot custom resources—are documented across design specifications and release guidelines [.github/ISSUE_TEMPLATE/os_validation.md:1-27](), [.github/ISSUE_TEMPLATE/cut_release.md:1-38](). Release automation is governed by release checklists and release captain workflows [.github/ISSUE_TEMPLATE/cut_release.md:1-38]().

For detailed surveys of architectural decision records, design rationale, and formal release processes, see [Architecture Decision Records & Release Docs](#9.4).

Sources: [.github/ISSUE_TEMPLATE/os_validation.md:1-27](), [.github/ISSUE_TEMPLATE/cut_release.md:1-38]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/cut_release.md](.github/ISSUE_TEMPLATE/cut_release.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/os_validation.md](.github/ISSUE_TEMPLATE/os_validation.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/issue-filter.yaml](.github/workflows/issue-filter.yaml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [MAINTAINERS](MAINTAINERS)
- [docs/contrib/code_conventions.md](docs/contrib/code_conventions.md)
- [docs/contrib/continuous_integration.md](docs/contrib/continuous_integration.md)
- [docs/contrib/development.md](docs/contrib/development.md)
- [docs/contrib/git_workflow.md](docs/contrib/git_workflow.md)

</details>



This document describes the contribution process for k3s, including Developer Certificate of Origin (DCO) requirements, pull request workflow, code conventions, and maintainer approval process. For information about running tests for your contributions, see [Testing Strategy Overview](#6.1) and [Local Development Setup](#9.3). For understanding the codebase structure, see [Code Structure & Organization](#9.2).

## Overview

K3s follows a structured contribution process that requires DCO sign-off for all commits, maintainer review for pull requests, and adherence to code formatting standards. The project accepts multiple types of contributions including code changes, documentation, test additions, and issue reports [CONTRIBUTING.md:1-9]().

Sources: [CONTRIBUTING.md:1-9]()

## Developer Certificate of Origin

All contributions to k3s require agreement to the Developer Certificate of Origin (DCO) for each commit. The DCO certifies that contributors have the legal right to make their contributions [CONTRIBUTING.md:55]().

### Sign-off Mechanism

Each git commit must include a `Signed-off-by` line in the commit message:

```txt
Signed-off-by: Jane Smith <jane.smith@example.com>
```

The sign-off can be added automatically using the `-s` flag with git commit [CONTRIBUTING.md:94-99]():

```bash
git commit -s -m "Your commit message"
```

Contributors must use their real name and a reachable email address [CONTRIBUTING.md:55](). The DCO sign-off is mandatory and enforced through CI checks.

Sources: [CONTRIBUTING.md:54-56](), [CONTRIBUTING.md:94-99]()

## Contribution Types and Paths

```mermaid
graph TB
    subgraph "Contribution Entry Points"
        CODE["Code Change"]
        DOCS["Documentation"]
        TESTS["New Tests"]
        ISSUE["Issue Report"]
        FEEDBACK["Feedback/Discussion"]
    end
    
    subgraph "Submission Paths"
        PR["Pull Request<br/>github.com/k3s-io/k3s"]
        DOC_PR["Doc PR<br/>github.com/k3s-io/docs"]
        GH_ISSUE["GitHub Issue<br/>k3s-io/k3s/issues"]
        SLACK["Slack Discussion<br/>rancher-users.slack.com"]
    end
    
    subgraph "Review Process"
        MAINT_REVIEW["Maintainer Review"]
        TWO_APPROVE["2 Maintainer Approvals"]
        ONE_APPROVE["1 Maintainer Approval<br/>(vendor updates)"]
    end
    
    subgraph "Merge Strategy"
        REBASE["Rebase and merge<br/>(single logical commit)"]
        MERGE["Create merge commit<br/>(multiple logical commits)"]
        SQUASH["Squash and merge<br/>(feedback commits)"]
    end
    
    CODE --> PR
    TESTS --> PR
    DOCS --> DOC_PR
    ISSUE --> GH_ISSUE
    FEEDBACK --> SLACK
    FEEDBACK --> GH_ISSUE
    
    PR --> MAINT_REVIEW
    MAINT_REVIEW --> TWO_APPROVE
    MAINT_REVIEW --> ONE_APPROVE
    
    TWO_APPROVE --> REBASE
    TWO_APPROVE --> MERGE
    TWO_APPROVE --> SQUASH
    
    ONE_APPROVE --> REBASE
```

**Diagram: Contribution Flow by Type**

The contribution process varies by type:
- **Code changes**: Submit PR to `k3s-io/k3s` repository [CONTRIBUTING.md:9-10]()
- **Documentation**: Issues tracked in `k3s-io/k3s` with `kind/documentation` label, PRs submitted to `k3s-io/docs` repository [CONTRIBUTING.md:11-13]()
- **Tests**: Follow guidance in `tests/TESTING.md` and submit PR with test additions [CONTRIBUTING.md:15]()
- **Issues/Feedback**: Create GitHub issues or discuss on Slack [CONTRIBUTING.md:7]()

Sources: [CONTRIBUTING.md:1-15]()

## Project Maintainers

K3s is maintained by the following individuals who have approval authority for pull requests [MAINTAINERS:1-23]():

| GitHub ID | Name | Email |
|-----------|------|-------|
| brandond | Brad Davidson | brad.davidson@suse.com [MAINTAINERS:4]() |
| briandowns | Brian Downs | brian.downs@suse.com [MAINTAINERS:5]() |
| brooksn | Brooks Newberry | brooks.newberry@suse.com [MAINTAINERS:6]() |
| caroline-suse-rancher | Caroline Davis | caroline.davis@suse.com [MAINTAINERS:7]() |
| cwayne18 | Chris Wayne | chris.wayne@suse.com [MAINTAINERS:8]() |
| dereknola | Derek Nola | derek.nola@suse.com [MAINTAINERS:9]() |
| galal-hussein | Hussein Galal | hussein.galalabdelazizahmed@suse.com [MAINTAINERS:10]() |
| manuelbuil | Manuel Buil | mbuil@suse.com [MAINTAINERS:11]() |
| matttrach | Matt Trachier | matt.trachier@suse.com [MAINTAINERS:12]() |
| mdrahman-suse | MD Rahman | md.rahman@suse.com [MAINTAINERS:13]() |
| Oats87 | Chris Kim | chris.kim@suse.com [MAINTAINERS:14]() |
| rancher-max | Max Ross | max.ross@suse.com [MAINTAINERS:15]() |
| rbrtbnfgl | Roberto Bonafiglia | roberto.bonafiglia@suse.com [MAINTAINERS:16]() |
| ShylajaDevadiga | Shylaja Devadiga | shylaja.devadiga@suse.com [MAINTAINERS:17]() |
| thomasferrandiz | Thomas Ferrandiz | thomas.ferrandiz@suse.com [MAINTAINERS:18]() |
| VestigeJ | Justin Janes | justin.janes@suse.com [MAINTAINERS:19]() |

**Community Management:**
- OrlinVasilev, Orlin Vasilev, orlin@orlix.org / orlin.vasilev@sap.com [MAINTAINERS:22]()
- robertsirc, Robert Sirchia, robert.sirchia@suse.com [MAINTAINERS:23]()

Sources: [MAINTAINERS:1-23]()

## Pull Request Workflow

```mermaid
graph TB
    subgraph "PR Preparation"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        COMMIT["Make Changes<br/>git commit -s"]
        PUSH["Push to Fork"]
    end
    
    subgraph "PR Submission"
        OPEN_PR["Open Pull Request"]
        TEMPLATE["Fill PR Template<br/>.github/PULL_REQUEST_TEMPLATE.md"]
        LINK_ISSUE["Link Related Issues<br/>(no auto-close keywords)"]
    end
    
    subgraph "Automated Checks"
        DCO_CHECK["DCO Sign-off Check"]
        FORMAT_CHECK["goimports Formatting"]
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        BUILD["Build Artifacts"]
    end
    
    subgraph "Review Cycle"
        MAINTAINER_1["First Maintainer Review"]
        FEEDBACK["Address Feedback<br/>(new commits ok)"]
        MAINTAINER_2["Second Maintainer Review"]
        APPROVE["Approval Decision"]
    end
    
    subgraph "Merge Execution"
        SINGLE_COMMIT{"Single<br/>Logical<br/>Commit?"}
        VENDOR_UPDATE{"Vendor<br/>Update<br/>Only?"}
        FEEDBACK_COMMITS{"Feedback<br/>Commits?"}
        
        REBASE_MERGE["Rebase and merge"]
        MERGE_COMMIT["Create merge commit"]
        SQUASH_MERGE["Squash and merge"]
    end
    
    FORK --> BRANCH
    BRANCH --> COMMIT
    COMMIT --> PUSH
    PUSH --> OPEN_PR
    OPEN_PR --> TEMPLATE
    TEMPLATE --> LINK_ISSUE
    
    LINK_ISSUE --> DCO_CHECK
    DCO_CHECK --> FORMAT_CHECK
    FORMAT_CHECK --> UNIT
    UNIT --> INTEGRATION
    INTEGRATION --> BUILD
    
    BUILD --> MAINTAINER_1
    MAINTAINER_1 --> FEEDBACK
    FEEDBACK --> MAINTAINER_1
    MAINTAINER_1 --> MAINTAINER_2
    
    MAINTAINER_2 --> APPROVE
    APPROVE --> VENDOR_UPDATE
    
    VENDOR_UPDATE -->|Yes| REBASE_MERGE
    VENDOR_UPDATE -->|No| SINGLE_COMMIT
    
    SINGLE_COMMIT -->|Yes| REBASE_MERGE
    SINGLE_COMMIT -->|No| FEEDBACK_COMMITS
    
    FEEDBACK_COMMITS -->|Yes| SQUASH_MERGE
    FEEDBACK_COMMITS -->|No| MERGE_COMMIT
```

**Diagram: Complete PR Workflow**

Sources: [CONTRIBUTING.md:42-68](), [.github/PULL_REQUEST_TEMPLATE.md:1-36]()

### PR Organization

Pull requests should follow these organizational rules as defined in [CONTRIBUTING.md:43-55]():

1. **Scope**: Each PR should address only one issue. Multiple bugs require multiple PRs to keep scope small and enable faster review [CONTRIBUTING.md:43]().

2. **Template Completion**: Fill out the PR template at [.github/PULL_REQUEST_TEMPLATE.md:1-36]() with:
   - Proposed changes and motivation [.github/PULL_REQUEST_TEMPLATE.md:4-6]()
   - Types of changes [.github/PULL_REQUEST_TEMPLATE.md:8-10]()
   - Verification steps [.github/PULL_REQUEST_TEMPLATE.md:12-14]()
   - Testing coverage [.github/PULL_REQUEST_TEMPLATE.md:16-19]()
   - Linked issues (without auto-close keywords) [.github/PULL_REQUEST_TEMPLATE.md:21-23]()
   - User-facing changes for release notes [.github/PULL_REQUEST_TEMPLATE.md:25-32]()

3. **Issue Linking**: Reference related issues but **do not use keywords** like "Fixes" or "Closes". GitHub's auto-close feature is intentionally avoided to allow independent verification by testers [CONTRIBUTING.md:47]().

### Commit Structure

Commits must follow these conventions per [CONTRIBUTING.md:49-55]():

- **Single Logical Commit**: PRs should generally consist of one logical commit, unless it's a large feature needing a breakdown [CONTRIBUTING.md:49]().

- **Vendoring Separation**: Changes to vendored dependencies or generated code must be in separate commits to facilitate review [CONTRIBUTING.md:51]().

- **Commit Messages**: Messages are typically empty since the PR contains all information. The title should summarize the change [CONTRIBUTING.md:53]().

- **DCO Sign-off**: Every commit must include the `Signed-off-by` line [CONTRIBUTING.md:55]().

### Review and Feedback Process

The review process as outlined in [CONTRIBUTING.md:57-68]():

1. **Two Approvals Required**: Most PRs require approval from two maintainers before merging [CONTRIBUTING.md:58]().

2. **Vendor Update Exception**: Pull-through updates of Rancher-managed vendor packages or minor third-party vendor updates require only one approval [CONTRIBUTING.md:58]().

3. **Addressing Feedback**: When addressing review comments, create new commits rather than amending so reviewers can see the delta [CONTRIBUTING.md:60]().

4. **Merge Strategies** [CONTRIBUTING.md:62-67]():
   - **Rebase and merge**: Use for single logical commit PRs to maintain clean git history [CONTRIBUTING.md:63]()
   - **Create merge commit**: Use for PRs with multiple logical commits [CONTRIBUTING.md:64]()
   - **Squash and merge**: Use when PR has feedback commits that should be consolidated [CONTRIBUTING.md:66]()

Sources: [CONTRIBUTING.md:42-68]()

## Code Conventions and Formatting

### Formatting Requirements

Contributors must adhere to Go and POSIX shell conventions:

1. **Go Conventions**: Follow `Effective Go`, Go Code Review Comments, and avoid Go landmines [docs/contrib/code_conventions.md:12-16](). Command-line flags should use dashes, not underscores [docs/contrib/code_conventions.md:20](). Package names should match directory names and avoid uppercase, underscores, or dashes [docs/contrib/code_conventions.md:23-25]().
2. **POSIX Shell**: Follow the Google Shell Style Guide [docs/contrib/code_conventions.md:8-10]().

### Code Convention Documentation

Detailed code conventions are maintained in [docs/contrib/code_conventions.md:1-37]() [CONTRIBUTING.md:38-40]().

Sources: [CONTRIBUTING.md:38-40](), [docs/contrib/code_conventions.md:1-37]()

## Issue Templates & Automated Filtering

The repository uses automated GitHub Actions to enforce issue hygiene. Issues lacking a template type or exceeding 2,000 characters without maintainer privileges are automatically closed [.github/workflows/issue-filter.yaml:16-38](). 

Available issue templates include:
- **Bug Report** (`.github/ISSUE_TEMPLATE/bug_report.md`): Captures environment info, K3s version, OS, reproduction steps, and logs [.github/ISSUE_TEMPLATE/bug_report.md:1-37]().
- **Feature Request** (`.github/ISSUE_TEMPLATE/feature_request.md`): Captures problem statements, requested solutions, and alternatives [.github/ISSUE_TEMPLATE/feature_request.md:1-24]().
- **OS Validation** (`.github/ISSUE_TEMPLATE/os_validation.md`): Used for requesting and tracking operating system validation tasks [.github/ISSUE_TEMPLATE/os_validation.md:1-27]().
- **Cut Release** (`.github/ISSUE_TEMPLATE/cut_release.md`): Internal template for managing release checklists [.github/ISSUE_TEMPLATE/cut_release.md:1-38]().

Sources: [.github/workflows/issue-filter.yaml:1-38](), [.github/ISSUE_TEMPLATE/bug_report.md:1-37](), [.github/ISSUE_TEMPLATE/feature_request.md:1-24](), [.github/ISSUE_TEMPLATE/os_validation.md:1-27](), [.github/ISSUE_TEMPLATE/cut_release.md:1-38]()

## Code of Conduct

All contributors and maintainers must observe the CNCF Community Code of Conduct referenced in [CODE_OF_CONDUCT.md:1-2]().

Sources: [CODE_OF_CONDUCT.md:1-2]()

---

# Page: Code Structure & Organization

# Code Structure & Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/completion/main.go](cmd/completion/main.go)
- [pkg/agent/containerd/command.go](pkg/agent/containerd/command.go)
- [pkg/agent/containerd/command_windows.go](pkg/agent/containerd/command_windows.go)
- [pkg/agent/netpol/netpol_windows.go](pkg/agent/netpol/netpol_windows.go)
- [pkg/agent/syssetup/setup_linux_test.go](pkg/agent/syssetup/setup_linux_test.go)
- [pkg/agent/syssetup/setup_windows.go](pkg/agent/syssetup/setup_windows.go)
- [pkg/cli/cmds/completion.go](pkg/cli/cmds/completion.go)
- [pkg/cli/cmds/config.go](pkg/cli/cmds/config.go)
- [pkg/cli/cmds/log.go](pkg/cli/cmds/log.go)
- [pkg/cli/cmds/root.go](pkg/cli/cmds/root.go)
- [pkg/cli/completion/completion.go](pkg/cli/completion/completion.go)
- [pkg/daemons/control/deps/deps_test.go](pkg/daemons/control/deps/deps_test.go)
- [pkg/rootless/rootless_windows.go](pkg/rootless/rootless_windows.go)
- [pkg/rootlessports/controller_windows.go](pkg/rootlessports/controller_windows.go)
- [pkg/util/client.go](pkg/util/client.go)
- [pkg/util/client_test.go](pkg/util/client_test.go)
- [pkg/util/file.go](pkg/util/file.go)
- [pkg/util/logger/logger.go](pkg/util/logger/logger.go)
- [pkg/util/patch.go](pkg/util/patch.go)

</details>



This document describes the repository structure, package organization, and architectural patterns used in the k3s codebase. For information about the build process and binary generation, see [Build Process & Binary Generation](#5.2). For details on the multicall binary mechanism, see [Multicall Binary Architecture](#5.3).

## Purpose and Scope

This page provides a technical overview of how the k3s codebase is organized, including:
- Top-level directory structure and purpose
- Package organization patterns and naming conventions
- Code flow from CLI entry points to component execution
- Architectural patterns (server/agent split, multicall binary, dependency injection)
- Module dependency management strategy

## Top-Level Directory Structure

### Diagram: Top-Level Directory Layout
```mermaid
graph TB
    subgraph "Source Code"
        CMD["cmd_k3s[cmd/]"]
        PKG["pkg_core[pkg/]"]
        SCRIPTS["scripts_dir[scripts/]"]
        CONTRIB["contrib_dir[contrib/]"]
    end
    
    subgraph "Build Configuration"
        GOMOD["gomod_file[go.mod / go.sum]"]
        DAPPER["dapper_file[Dockerfile.dapper]"]
        DOCKERFILES["docker_files[Dockerfile.*]"]
        MAKEFILE["makefile[Makefile]"]
    end
    
    subgraph "Testing"
        TESTS["tests_dir[tests/]"]
        PKG_TESTS["pkg_tests[pkg/*_test.go]"]
    end
    
    subgraph "Static Assets"
        MANIFESTS["manifests_dir[manifests/]"]
        CHARTS["charts_dir[charts/]"]
    end
    
    CMD --> PKG
    SCRIPTS --> GOMOD
    DAPPER --> SCRIPTS
```
**Sources:** [go.mod:1-520](), [Dockerfile.dapper:1-60](), [cmd/k3s/main.go:1-407]()

### Directory Purposes

| Directory | Purpose | Key Contents |
|-----------|---------|--------------|
| `cmd/k3s/` | Main entry point and multicall dispatcher | `main.go` - binary entry point with command routing |
| `pkg/cli/` | CLI command definitions and handlers | `cmds/` - flag definitions, `server/`, `agent/` - execution handlers |
| `pkg/daemons/` | Core Kubernetes component orchestration | `control/` - control plane, `agent/` - worker node, `config/` - shared configuration |
| `pkg/agent/` | Agent-specific functionality | `config/`, `tunnel/`, `flannel/`, `netpol/` - agent subsystems |
| `pkg/server/` | Server orchestration and controllers | `server.go` - startup, controllers, manifest deployment |
| `pkg/util/` | Shared utilities | Common helpers used across packages |
| `scripts/` | Build and release automation | `build`, `version.sh`, `package-*` scripts |
| `tests/` | End-to-end testing | Vagrant-based E2E tests, Docker tests |
| `manifests/` | Embedded Kubernetes resources | CoreDNS, Traefik, ServiceLB manifests |

**Sources:** [pkg/cli/server/server.go:1-500](), [pkg/daemons/control/server.go:1-460](), [pkg/agent/run.go:1-500](), [scripts/version.sh:1-85]()

## Package Organization Patterns

### Core Package Structure

### Diagram: Package Relationship Architecture
```mermaid
graph TB
    subgraph "Entry Point Layer"
        MAIN["cmd_main[cmd/k3s/main.go]"]
    end
    
    subgraph "CLI Layer"
        CLI_CMDS["pkg_cli_cmds[pkg/cli/cmds/]"]
        CLI_SERVER["pkg_cli_server[pkg/cli/server/server.go]"]
        CLI_AGENT["pkg_cli_agent[pkg/cli/agent/agent.go]"]
    end
    
    subgraph "Configuration Layer"
        CONFIG["pkg_daemons_config[pkg/daemons/config/types.go]"]
        AGENTCFG["pkg_agent_config[pkg/agent/config/config.go]"]
    end
    
    subgraph "Execution Layer"
        EXEC["pkg_daemons_executor[pkg/daemons/executor/]"]
        CONTROL["pkg_daemons_control[pkg/daemons/control/server.go]"]
        AGENTDAEMON["pkg_daemons_agent[pkg/daemons/agent/agent.go]"]
    end
    
    subgraph "Component Layer"
        SERVER["pkg_server[pkg/server/server.go]"]
        AGENT["pkg_agent[pkg/agent/run.go]"]
    end
    
    MAIN --> CLI_CMDS
    CLI_CMDS --> CLI_SERVER
    CLI_CMDS --> CLI_AGENT
    CLI_SERVER --> CONFIG
    CLI_AGENT --> CONFIG
    CONFIG --> AGENTCFG
    CLI_SERVER --> SERVER
    SERVER --> CONTROL
    CONTROL --> EXEC
    CLI_AGENT --> AGENT
    AGENT --> AGENTDAEMON
    AGENTDAEMON --> EXEC
```
**Sources:** [cmd/k3s/main.go:31-407](), [pkg/cli/server/server.go:46-54](), [pkg/cli/agent/agent.go:1-100](), [pkg/daemons/config/types.go:1-400](), [pkg/agent/config/config.go:52-78]()

### Package Naming Conventions

k3s follows consistent naming patterns:

1. **`pkg/cli/`** - CLI layer packages:
   - `cmds/` - Command and flag definitions
   - `server/`, `agent/` - Command execution handlers
   - Pattern: Config structs in `cmds/`, execution in separate packages

2. **`pkg/daemons/`** - Core daemon logic:
   - `config/` - Configuration types shared across components [pkg/daemons/config/types.go:1-400]()
   - `control/` - Control plane orchestration [pkg/daemons/control/server.go:1-460]()
   - `agent/` - Worker node orchestration [pkg/daemons/agent/agent.go:1-263]()
   - `executor/` - Abstraction for starting Kubernetes components

3. **`pkg/agent/`** - Agent subsystems:
   - Each subdirectory represents a logical subsystem
   - Examples: `tunnel/`, `flannel/`, `netpol/`, `proxy/`
   - Pattern: `setup.go` for initialization, `<name>.go` for main logic

4. **`pkg/server/`** - Server-side controllers and orchestration:
   - `server.go` - Main server lifecycle [pkg/server/server.go:1-500]()
   - `handlers/` - HTTP request handlers for supervisor endpoints

**Sources:** [pkg/cli/server/server.go:1-100](), [pkg/daemons/control/server.go:40-108](), [pkg/agent/run.go:59-150]()

## CLI Command Flow

### Command Registration and Dispatch

### Diagram: Multicall Command Dispatch Routing
```mermaid
graph LR
    subgraph "main.go Entry"
        MAIN_START["mainFunc[main()]"]
        DISPATCH["switchArgs[Switch on os.Args[0]]"]
    end
    
    subgraph "Multicall Binaries"
        K3S["k3sApp[app.Run()]"]
        KUBECTL["kubectlMain[kubectl.Main()]"]
        CRICTL["crictlMain[crictl.Main()]"]
        CTR["ctrMain[ctr.Main()]"]
    end
    
    subgraph "k3s Subcommands"
        SERVER["serverCmd[cli/server.Run()]"]
        AGENT["agentCmd[cli/agent.Run()]"]
        KUBECTL_SUB["kubectlSub[kubectl.Main()]"]
        ETCD["etcdSnapshot[etcdsnapshot.Run()]"]
        CERT["certCmd[certificate.Run()]"]
    end
    
    MAIN_START --> DISPATCH
    DISPATCH --> K3S
    DISPATCH --> KUBECTL
    DISPATCH --> CRICTL
    DISPATCH --> CTR
    K3S --> SERVER
    K3S --> AGENT
    K3S --> KUBECTL_SUB
    K3S --> ETCD
    K3S --> CERT
```
**Sources:** [cmd/k3s/main.go:31-200]()

The multicall binary dispatch mechanism works as follows:

1. **Binary Name Detection** [cmd/k3s/main.go:31-100]():
   - Checks `os.Args[0]` basename
   - Routes to appropriate main function
   - Examples: `kubectl`, `crictl`, `ctr` call their respective main functions

2. **Subcommand Registration** [cmd/k3s/main.go:200-407]():
   - Uses `urfave/cli/v2` framework (`github.com/urfave/cli/v2`) [pkg/cli/cmds/root.go:9]()
   - Commands defined in `pkg/cli/cmds/`
   - Action handlers in `pkg/cli/<command>/`

3. **Config File Processing** [cmd/k3s/main.go:100-200]():
   - `pkg/configfilearg` preprocesses config files
   - Merges YAML config with CLI flags
   - Environment variables override flags

**Sources:** [cmd/k3s/main.go:31-407]()

## Server vs Agent Code Organization

### Architectural Split

### Diagram: Server vs Agent Code Separation
```mermaid
graph TB
    subgraph "Server Components (Control Plane Node)"
        SERVER_CLI["serverCli[pkg/cli/server/server.go]"]
        SERVER_PREP["serverPrep[PrepareServer()]"]
        SERVER_START["serverStart[StartServer()]"]
        CONTROL["controlServer[pkg/daemons/control/server.go]"]
        
        SERVER_CLI --> SERVER_PREP
        SERVER_PREP --> SERVER_START
        SERVER_START --> CONTROL
    end
    
    subgraph "Server-Only Subsystems"
        APISERVER["apiServer[executor.APIServer()]"]
        SCHEDULER["scheduler[executor.Scheduler()]"]
        CM["controllerManager[executor.ControllerManager()]"]
        CCM["ccm[executor.CloudControllerManager()]"]
        ETCD["etcdCluster[Cluster.Start()]"]
        
        CONTROL --> APISERVER
        CONTROL --> SCHEDULER
        CONTROL --> CM
        CONTROL --> CCM
        CONTROL --> ETCD
    end
    
    subgraph "Agent Components (Worker Node)"
        AGENT_CLI["agentCli[pkg/cli/agent/agent.go]"]
        AGENT_RUN["agentRun[pkg/agent/run.go]"]
        AGENT_DAEMON["agentDaemon[pkg/daemons/agent/agent.go]"]
        
        AGENT_CLI --> AGENT_RUN
        AGENT_RUN --> AGENT_DAEMON
    end
    
    subgraph "Agent-Only Subsystems"
        KUBELET["kubelet[executor.Kubelet()]"]
        KUBEPROXY["kubeProxy[executor.KubeProxy()]"]
        CONTAINERD["containerdRun[containerd.Run()]"]
        FLANNEL["flannelRun[flannel.Run()]"]
        
        AGENT_DAEMON --> KUBELET
        AGENT_DAEMON --> KUBEPROXY
        AGENT_RUN --> CONTAINERD
        AGENT_RUN --> FLANNEL
    end
    
    subgraph "Shared Subsystems"
        TUNNEL["tunnelSetup[tunnel.Setup()]"]
        PROXY["proxyLoadBalancer[proxy.Proxy]"]
        
        SERVER_START -.-> TUNNEL
        AGENT_RUN --> TUNNEL
        AGENT_RUN --> PROXY
    end
```
**Sources:** [pkg/cli/server/server.go:46-92](), [pkg/server/server.go:51-95](), [pkg/daemons/control/server.go:71-108](), [pkg/cli/agent/agent.go:1-100](), [pkg/agent/run.go:59-150](), [pkg/daemons/agent/agent.go:36-200]()

### Server-Specific Packages

| Package | Purpose | Key Files |
|---------|---------|-----------|
| `pkg/server/` | Server lifecycle and controllers | `server.go` - PrepareServer, StartServer, runControllers |
| `pkg/daemons/control/` | Control plane component orchestration | `server.go` - apiServer, scheduler, controllerManager |
| `pkg/etcd/` | Embedded etcd management | etcd cluster operations, snapshot management |
| `pkg/cluster/` | Cluster bootstrapping | Bootstrap data, certificate management |
| `pkg/server/handlers/` | HTTP handlers for supervisor | Agent registration, config endpoints |

**Sources:** [pkg/server/server.go:1-500](), [pkg/daemons/control/server.go:1-460]()

### Agent-Specific Packages

| Package | Purpose | Key Files |
|---------|---------|-----------|
| `pkg/agent/` | Agent lifecycle | `run.go` - main agent setup and execution |
| `pkg/daemons/agent/` | Agent component orchestration | `agent.go` - kubelet and kube-proxy startup |
| `pkg/agent/tunnel/` | Tunnel client | `tunnel.go` - WebSocket connection to server |
| `pkg/agent/flannel/` | Flannel networking | `setup.go`, `flannel.go` - CNI setup |
| `pkg/agent/netpol/` | Network policy | Network policy controller |
| `pkg/agent/containerd/` | Containerd management | Container runtime lifecycle |

**Sources:** [pkg/agent/run.go:1-500](), [pkg/daemons/agent/agent.go:1-263](), [pkg/agent/tunnel/tunnel.go:1-500]()

### Shared Packages

Both server and agent use:
- `pkg/daemons/config/` - Configuration types [pkg/daemons/config/types.go:1-400]()
- `pkg/clientaccess/` - Server authentication and communication
- `pkg/util/` - Common utilities
- `pkg/version/` - Version information

## Configuration Management

### Configuration Type Hierarchy

### Diagram: Configuration Struct Flow
```mermaid
graph TB
    subgraph "CLI Flags to Structs"
        SERVER_FLAGS["cmdsServer[cmds.Server]"]
        AGENT_FLAGS["cmdsAgent[cmds.Agent]"]
    end
    
    subgraph "Runtime Configuration Types"
        CONTROL["configControl[config.Control]"]
        NODE["configNode[config.Node]"]
        AGENT_CFG["configAgent[config.Agent]"]
        
        CONTROL_RUNTIME["configRuntime[config.ControlRuntime]"]
    end
    
    subgraph "Server Flow"
        SERVER_FLAGS --> CONTROL
        CONTROL --> CONTROL_RUNTIME
    end
    
    subgraph "Agent Flow"
        AGENT_FLAGS --> NODE
        NODE --> AGENT_CFG
    end
    
    CONTROL -.Embedded.-> AGENT_CFG
```
**Sources:** [pkg/cli/cmds/server.go:26-117](), [pkg/cli/cmds/agent.go:11-100](), [pkg/daemons/config/types.go:39-264]()

### Configuration Struct Purposes

1. **`cmds.Server`** [pkg/cli/cmds/server.go:26-117]():
   - Stores CLI flags from server command
   - Includes all server flags: HTTPSPort, DataDir, ClusterCIDR, etc.
   - Converted to `config.Control` during startup

2. **`cmds.Agent`** [pkg/cli/cmds/agent.go:11-100]():
   - Stores CLI flags from agent command
   - Includes agent flags: NodeName, NodeIP, ServerURL, etc.
   - Used to fetch `config.Node` from server

3. **`config.Control`** [pkg/daemons/config/types.go:195-264]():
   - Complete control plane configuration
   - Embeds `CriticalControlArgs` for HA validation
   - Contains `Runtime *ControlRuntime` for runtime state

4. **`config.Node`** [pkg/daemons/config/types.go:39-63]():
   - Node-level configuration (server or agent)
   - Contains `AgentConfig Agent` for agent settings
   - Contains runtime flags: Docker, SELinux, EmbeddedRegistry

5. **`config.Agent`** [pkg/daemons/config/types.go:107-169]():
   - Agent-specific configuration
   - Network settings, kubelet config, CNI settings
   - Used by both server (with embedded agent) and agent-only nodes

6. **`config.ControlRuntime`** [pkg/daemons/config/types.go:300-400]():
   - Runtime state populated during startup
   - Kubernetes client interfaces
   - Certificate paths, authentication, tunnel connections

**Sources:** [pkg/daemons/config/types.go:39-400]()

## Dependency Injection Pattern

### Executor Interface

k3s uses an executor pattern to abstract Kubernetes component execution:

### Diagram: Executor Interface Abstraction
```mermaid
graph TB
    subgraph "Executor Interface"
        IFACE["executorIface[Executor]"]
        DEFAULT["defaultExecutor[DefaultExecutor]"]
        EMBEDDED["embeddedExecutor[Embedded]"]
    end
    
    subgraph "Component Execution Methods"
        API["apiServerExec[APIServer()]"]
        SCHED["schedulerExec[Scheduler()]"]
        CM["cmExec[ControllerManager()]"]
        KUBELET["kubeletExec[Kubelet()]"]
        KPROXY["kproxyExec[KubeProxy()]"]
    end
    
    IFACE --> DEFAULT
    IFACE --> EMBEDDED
    DEFAULT --> API
    DEFAULT --> SCHED
    DEFAULT --> CM
    DEFAULT --> KUBELET
    DEFAULT --> KPROXY
```
**Sources:** [pkg/daemons/control/server.go:155-284]()

The executor pattern enables:
1. **Component Abstraction** - Kubernetes components are started via interface
2. **Testing** - Embedded executor allows running components in-process for tests
3. **Flexibility** - Can swap execution strategies without changing call sites

Called from:
- Control plane: [pkg/daemons/control/server.go:155-284]() - APIServer, Scheduler, ControllerManager
- Agent: [pkg/daemons/agent/agent.go:36-263]() - Kubelet, KubeProxy

## Module Dependency Management

### Replace Directive Strategy

k3s uses extensive `replace` directives in `go.mod` to use forked versions:

### Diagram: Go Module Replacement Mapping
```mermaid
graph LR
    subgraph "Upstream Modules"
        K8S["upstreamK8s[k8s.io/kubernetes]"]
        ETCD["upstreamEtcd[go.etcd.io/etcd]"]
        CONTAINERD["upstreamContainerd[github.com/containerd/containerd]"]
        KLOG["upstreamKlog[k8s.io/klog]"]
    end
    
    subgraph "k3s Forks"
        K8S_FORK["k3sK8s[github.com/k3s-io/kubernetes]"]
        ETCD_FORK["k3sEtcd[github.com/k3s-io/etcd]"]
        CONTAINERD_FORK["k3sContainerd[github.com/k3s-io/containerd]"]
        KLOG_FORK["k3sKlog[github.com/k3s-io/klog]"]
    end
    
    K8S -.->|replace| K8S_FORK
    ETCD -.->|replace| ETCD_FORK
    CONTAINERD -.->|replace| CONTAINERD_FORK
    KLOG -.->|replace| KLOG_FORK
```
**Sources:** [go.mod:5-76]()

### Key Replace Directives

| Upstream Module | k3s Fork | Purpose |
|----------------|----------|---------|
| `k8s.io/kubernetes` | `github.com/k3s-io/kubernetes` | Main Kubernetes fork with k3s-specific patches |
| `go.etcd.io/etcd/*` | `github.com/k3s-io/etcd/*` | etcd fork with k3s customizations |
| `github.com/containerd/containerd` | `github.com/k3s-io/containerd` | Containerd with k3s-specific changes |
| `github.com/cloudnativelabs/kube-router` | `github.com/k3s-io/kube-router` | Network policy controller fork |
| `sigs.k8s.io/cri-tools` | `github.com/k3s-io/cri-tools` | crictl with k3s changes |

**Sources:** [go.mod:39-74]()

### Version Management Strategy

Versions are tracked in [scripts/version.sh:1-85]():

1. **Component Versions** [scripts/version.sh:12-63]():
   - Extracted from `go.mod` using `go list -m -f`
   - Examples: `VERSION_CONTAINERD`, `VERSION_CRICTL`, `VERSION_K8S`
   - Used in build flags and embedded into binary

2. **Version Injection** [scripts/build:22-56]():
   - VERSIONFLAGS string with `-X` linker flags
   - Injects versions into multiple packages
   - Sets GitCommit, BuildDate, component versions

3. **Tag Validation** [scripts/version.sh:70-78]():
   - Git tags must match Kubernetes version
   - Format: `v1.XX.Y+k3s*`
   - Development versions use commit hash

**Sources:** [scripts/version.sh:1-85](), [scripts/build:20-56]()

## Build System Architecture

### Build Script Organization

### Diagram: Build Pipeline Execution
```mermaid
graph TB
    subgraph "Entry Points"
        MAKE["makeTarget[Makefile]"]
        ENTRY["entryScript[scripts/entry.sh]"]
    end
    
    subgraph "Automation Scripts"
        VERSION["versionScript[scripts/version.sh]"]
        DOWNLOAD["downloadScript[scripts/download]"]
        BUILD["buildScript[scripts/build]"]
        PACKAGE_CLI["pkgCli[scripts/package-cli]"]
        PACKAGE_IMAGE["pkgImage[scripts/package-image]"]
        PACKAGE_AIRGAP["pkgAirgap[scripts/package-airgap]"]
    end
    
    subgraph "Artifact Outputs"
        BINARY["k3sBinary[bin/k3s]"]
        IMAGE["containerImage[Container Image]"]
        AIRGAP["airgapTar[k3s-airgap-images.tar]"]
    end
    
    MAKE --> ENTRY
    ENTRY --> VERSION
    VERSION --> DOWNLOAD
    DOWNLOAD --> BUILD
    BUILD --> BINARY
    BUILD --> PACKAGE_CLI
    PACKAGE_CLI --> PACKAGE_IMAGE
    PACKAGE_CLI --> PACKAGE_AIRGAP
    PACKAGE_IMAGE --> IMAGE
    PACKAGE_AIRGAP --> AIRGAP
```
**Sources:** [scripts/build:1-200](), [scripts/version.sh:1-85](), [scripts/package-cli:1-79]()

### Build Process

1. **Version Calculation** [scripts/version.sh:1-85]():
   - Extracts component versions from `go.mod`
   - Determines k3s version from git tag or commit
   - Sets environment variables for other scripts

2. **Binary Compilation** [scripts/build:1-200]():
   - Sets build tags based on OS/architecture
   - Injects version strings via `-ldflags`
   - Produces single `k3s` binary with embedded assets

3. **Asset Bundling** [scripts/package-cli:1-79]():
   - Extracts embedded binaries: containerd, crictl, kubectl
   - Creates symlinks for multicall dispatch
   - Packages into tarball with checksums

4. **Container Image** (referenced in [scripts/package-image]()):
   - Creates multi-stage Docker image
   - Includes k3s binary and dependencies
   - Supports multi-architecture manifests

**Sources:** [scripts/build:1-200](), [scripts/version.sh:1-85](), [scripts/package-cli:1-79]()

## Code Flow Examples

### Server Startup Flow

### Diagram: Server Startup Sequence
```mermaid
sequenceDiagram
    participant Main as cmd/k3s/main.go
    participant CLI as pkg/cli/server/server.go
    participant Server as pkg/server/server.go
    participant Control as pkg/daemons/control/server.go
    participant Executor as pkg/daemons/executor
    
    Main->>CLI: Run(app)
    CLI->>CLI: setupDataDirAndChdir()
    CLI->>Server: PrepareServer(ctx, config)
    Server->>Control: Prepare(ctx, config)
    Control->>Control: prepare() - Setup certificates
    Control->>Control: setupTunnel() - Start tunnel server
    Server-->>CLI: Return prepared config
    CLI->>Server: StartServer(ctx, config)
    Server->>Control: Server(ctx, config)
    Control->>Control: Cluster.Start() - Start etcd
    Control->>Executor: APIServer(ctx, args)
    Control->>Executor: Scheduler(ctx, args)
    Control->>Executor: ControllerManager(ctx, args)
    Server->>Server: runControllers() - Start k3s controllers
```
**Sources:** [cmd/k3s/main.go:200-300](), [pkg/cli/server/server.go:46-92](), [pkg/server/server.go:51-95](), [pkg/daemons/control/server.go:40-108]()

### Agent Startup Flow

### Diagram: Agent Startup Sequence
```mermaid
sequenceDiagram
    participant Main as cmd/k3s/main.go
    participant CLI as pkg/cli/agent/agent.go
    participant AgentRun as pkg/agent/run.go
    participant AgentCfg as pkg/agent/config/config.go
    participant AgentDaemon as pkg/daemons/agent/agent.go
    participant Executor as pkg/daemons/executor
    
    Main->>CLI: Run(app)
    CLI->>CLI: setupDataDir()
    CLI->>AgentRun: run(ctx, cfg, proxy)
    AgentRun->>AgentCfg: Get(ctx, cfg, proxy)
    AgentCfg->>AgentCfg: Fetch config from server
    AgentCfg-->>AgentRun: Return nodeConfig
    AgentRun->>AgentRun: executor.Bootstrap() - Start containerd
    AgentRun->>AgentRun: flannel.Prepare() - Setup networking
    AgentRun->>AgentRun: tunnel.Setup() - Connect to server
    AgentRun->>AgentDaemon: Agent(ctx, nodeConfig)
    AgentDaemon->>Executor: Kubelet(ctx, args)
    AgentDaemon->>Executor: KubeProxy(ctx, args)
```
**Sources:** [cmd/k3s/main.go:200-300](), [pkg/cli/agent/agent.go:1-100](), [pkg/agent/run.go:59-150](), [pkg/agent/config/config.go:52-78](), [pkg/daemons/agent/agent.go:36-200]()

## Architectural Patterns

### Pattern: Embedded vs External Components

k3s embeds components differently based on their role:

| Component | Embedding Strategy | Location |
|-----------|-------------------|----------|
| Kubernetes | Imported as library | Calls k8s package functions directly |
| Containerd | Separate binary embedded | Extracted and executed as subprocess |
| etcd | Imported as library | Calls etcd package functions directly |
| kubectl/crictl/ctr | Separate binaries embedded | Multicall dispatch to their main() |

**Sources:** [cmd/k3s/main.go:31-200](), [pkg/daemons/control/server.go:71-108]()

### Pattern: Context Cancellation

k3s uses context cancellation for graceful shutdown:

1. **Signal Handling** (referenced in [pkg/cli/server/server.go:78-92]()):
   - `signals.SetupSignalContext()` creates context cancelled on SIGTERM/SIGINT
   - WaitGroups track active goroutines

2. **Delayed Cancellation** [pkg/server/server.go:136]():
   - `util.DelayCancel()` creates delayed context
   - Allows etcd to shut down before wrangler controllers exit

3. **Component Lifecycle**:
   - All long-running components receive context
   - Goroutines exit when context is cancelled
   - WaitGroups ensure clean shutdown

**Sources:** [pkg/cli/server/server.go:78-92](), [pkg/server/server.go:136]()

### Pattern: Interface-Based Subsystems

Many subsystems expose Setup/Run pattern:

```go
// Example pattern seen in flannel, tunnel, etc.
func Setup(ctx context.Context, config *config.Node) error {
    // Prepare resources, create files
}

func Run(ctx context.Context, wg *sync.WaitGroup, config *config.Node) error {
    // Start long-running process
    // Add to WaitGroup
}
```

Examples:
- `pkg/agent/tunnel/` - [pkg/agent/tunnel/tunnel.go:77-150]()
- `pkg/agent/flannel/` - [pkg/agent/flannel/setup.go:69-150]()
- `pkg/agent/containerd/` - Referenced in [pkg/agent/run.go:110-122]()

**Sources:** [pkg/agent/tunnel/tunnel.go:77-150](), [pkg/agent/flannel/setup.go:69-150](), [pkg/agent/run.go:110-122]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [BUILDING.md](BUILDING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [docs/contrib/code_conventions.md](docs/contrib/code_conventions.md)
- [docs/contrib/continuous_integration.md](docs/contrib/continuous_integration.md)
- [docs/contrib/development.md](docs/contrib/development.md)
- [docs/contrib/git_workflow.md](docs/contrib/git_workflow.md)
- [package/Dockerfile](package/Dockerfile)
- [scripts/git_version.sh](scripts/git_version.sh)
- [scripts/image_scan.sh](scripts/image_scan.sh)
- [scripts/package-image](scripts/package-image)
- [scripts/test-mods](scripts/test-mods)

</details>



## Purpose and Scope

This document provides a practical guide for setting up a local development environment to build and test k3s. It covers development prerequisites, build procedures using the `Dockerfile` and `Makefile`, local test execution, and common development workflows. For information about the overall build system architecture and CI/CD infrastructure, see [Build System & Infrastructure](#5). For comprehensive testing strategy and framework architecture, see [Testing Framework](#6).

Sources: [BUILDING.md:1-34](), [docs/contrib/development.md:1-19]()

---

## Development Environment Options

K3s supports native development on Linux/container-enabled hosts as well as containerized builds using Docker Buildx and the root `Dockerfile`. Containerized builds ensure a consistent, reproducible environment matching the CI pipeline.

### Comparison of Development Approaches

| Aspect | Native Development | Containerized Build (Docker Buildx) |
|--------|-------------------|--------------------------------------|
| Setup Complexity | Manual toolchain installation | Automatic via Docker container |
| Build Speed | Faster (no container overhead) | Slower initial build, cached afterwards |
| Environment Consistency | Varies by host OS/packages | Identical to CI environment |
| Disk Space | Less (no container images) | More (Docker images + build caches) |
| Recommended For | Quick iteration, debugging | Final validation, multiarch builds |

Sources: [BUILDING.md:3-11](), [docs/contrib/development.md:15-22]()

---

## Prerequisites

### Native Development Requirements

For native development, your environment must meet the following software requirements:

* **make**: The build system uses a Makefile to orchestrate the build process [BUILDING.md:7]().
* **Docker**: Required for building images and running containerized validation steps [BUILDING.md:8](), [docs/contrib/development.md:55-58]().
* **BuildKit & Buildx**: The build process requires the `docker-buildx-plugin` [BUILDING.md:9]().
* **Go**: Installed locally matching the project requirements specified in `go.mod` [go.mod:1-4](), [docs/contrib/development.md:51-54]().

### Non-Linux Environment Notes

For macOS and Windows environments, shell scripts rely on GNU utilities or containerized workflows. On macOS, GNU utils (such as `gnu-sed`, `coreutils`, `make`) should be installed via Homebrew and added to `$PATH` [docs/contrib/development.md:27-47](). Alternatively, Windows Subsystem for Linux (WSL2) is recommended for Windows development [docs/contrib/development.md:23-26]().

Sources: [BUILDING.md:3-11](), [docs/contrib/development.md:15-47]()

---

## Building K3s Locally

### Directory Structure and Build Artifacts

The build process generates assets and binaries in specific directories:

```
k3s/
├── bin/              # Built binaries and symlinks
├── build/
│   ├── out/         # Intermediate build outputs (data-linux-*.tar.zst)
│   └── static/      # Static files
├── dist/
│   └── artifacts/   # Final distribution artifacts
├── pkg/
│   ├── deploy/      # Embedded manifests
│   └── static/      # Embedded static files
```

Sources: [Dockerfile:86-93](), [Makefile:17-18]()

### Building with Docker Buildx

```mermaid
flowchart TB
    subgraph "Build Orchestration"
        MAKE["make binary"]
        GIT_VER["scripts/git_version.sh<br/>Extract git metadata"]
    end
    
    subgraph "Docker Buildx Stages"
        INFRA["Dockerfile: infra stage<br/>Go + alpine dependencies"]
        MANIFESTS["Dockerfile: manifests stage<br/>scripts/download dependencies"]
        BUILD["Dockerfile: build stage<br/>scripts/build & scripts/package-cli"]
        RESULT["Dockerfile: result stage<br/>Export dist/ and build/out/"]
    end
    
    subgraph "Outputs"
        BIN["bin/k3s"]
        DIST["dist/artifacts/"]
        OUT["build/out/data-linux*.tar.zst"]
    end
    
    MAKE --> GIT_VER
    GIT_VER --> INFRA
    INFRA --> MANIFESTS
    MANIFESTS --> BUILD
    BUILD --> RESULT
    RESULT --> BIN
    RESULT --> DIST
    RESULT --> OUT
    
    style BUILD fill:#e8f4f8
    style RESULT fill:#e8f4f8
```

To build the full release binary for your local platform, run:

```bash
make binary
```

To build for all supported release platforms using Docker Buildx:

```bash
make multiarch-binary
```

To build binaries using `make` without running linting or validation checks (useful when you have uncommitted changes):

```bash
SKIP_VALIDATE=true make
```

If you make any changes to `go.mod`, run `go mod tidy` before building:

```bash
make deps
```

Sources: [Makefile:9-56](), [BUILDING.md:12-34](), [Dockerfile:1-99]()

### Build Script and Version Injection

The build process invokes `scripts/git_version.sh` to extract git tags, commit hashes, and tree state (clean or dirty), which are injected into the binaries at compile time via Docker build arguments [Makefile:47-52](), [scripts/git_version.sh:1-26]():

```bash
. ./scripts/git_version.sh && \
docker buildx build \
    --build-arg "GIT_TAG=$$GIT_TAG" \
    --build-arg "TREE_STATE=$$TREE_STATE" \
    --build-arg "COMMIT=$$COMMIT" \
    --build-arg "DIRTY=$$DIRTY" \
    -f Dockerfile --target=result --output=. .
```

Sources: [Makefile:47-56](), [scripts/git_version.sh:1-26]()

---

## Running Tests Locally

### Validation and Linting

K3s uses a validation stage in the Dockerfile (`validate`) to run code formatting, linting, and module consistency checks [Dockerfile:60-66](). You can trigger validation locally via:

```bash
make validate
```

Additionally, `scripts/test-mods` verifies that Kubernetes fork replacements in `go.mod` are correct:

```bash
./scripts/test-mods
```

Sources: [Dockerfile:60-66](), [Makefile:36-42](), [scripts/test-mods:1-10]()

### Binary Size and Vulnerability Scanning

To check that built binaries adhere to size constraints and scan container images for vulnerabilities:

```bash
# Check binary size (max limit enforced)
make binary-size-check

# Run container image vulnerability scan using Trivy and OpenVEX reports
make image-scan IMAGE=rancher/k3s:dev
```

Sources: [Makefile:20-27](), [scripts/image_scan.sh:1-41]()

---

## Development Workflow

### Typical Development Iteration Cycle

```mermaid
flowchart LR
    subgraph "Iteration Cycle"
        EDIT["Edit source code"]
        TIDY["go mod tidy (if go.mod changed)"]
        BUILD["SKIP_VALIDATE=true make binary"]
        VALIDATE["make validate"]
        PACKAGE["make image"]
    end
    
    EDIT --> TIDY
    TIDY --> BUILD
    BUILD --> VALIDATE
    VALIDATE --> PACKAGE
    
    style BUILD fill:#e8f4f8
    style VALIDATE fill:#e8f4f8
```

1. **Make code changes** in your local clone.
2. **Sync dependencies** if `go.mod` was updated:
   ```bash
   make deps
   ```
3. **Build binaries locally** skipping validation for speed:
   ```bash
   SKIP_VALIDATE=true make binary
   ```
4. **Run full validation** before submitting changes:
   ```bash
   make validate
   ```
5. **Package local container image**:
   ```bash
   make image
   ```

Sources: [Makefile:9-83](), [BUILDING.md:12-34](), [docs/contrib/git_workflow.md:67-85]()

### Git Branching and Workflow Conventions

K3s follows GitHub flow, where contributions originate from personal forks [docs/contrib/git_workflow.md:14-17](). 
* Create a feature branch from `main`:
  ```bash
  git fetch upstream
  git checkout main
  git rebase upstream/main
  git checkout -b myfeature
  ```
* Adhere to Go code conventions (lowercase package names, descriptive names over generic `util` packages, etc.) [docs/contrib/code_conventions.md:1-37]().

Sources: [docs/contrib/git_workflow.md:1-102](), [docs/contrib/code_conventions.md:1-37]()

---

## Quick Reference: Common Commands

```bash
# Dependency management
make deps                         # Run go mod tidy

# Building
make binary                       # Build k3s binary and assets for local platform
make multiarch-binary             # Build multi-architecture binaries via Buildx
SKIP_VALIDATE=true make           # Fast build skipping linter validation

# Validation & Testing
make validate                     # Run Docker-based validation stage
make binary-size-check            # Run binary size checks
make image                        # Build local docker image and run trivy scan
make airgap                       # Build airgap tarball bundles
```

Sources: [Makefile:9-83](), [BUILDING.md:12-34]()

---

# Page: Architecture Decision Records & Release Docs

# Architecture Decision Records & Release Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GOVERNANCE.md](GOVERNANCE.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/adrs/add-auto-import-containerd.md](docs/adrs/add-auto-import-containerd.md)
- [docs/adrs/add-dual-stack-support-to-netpol-agent.md](docs/adrs/add-dual-stack-support-to-netpol-agent.md)
- [docs/adrs/agent-join-token.md](docs/adrs/agent-join-token.md)
- [docs/adrs/deprecating-and-removing-flags.md](docs/adrs/deprecating-and-removing-flags.md)
- [docs/adrs/flannel-options.md](docs/adrs/flannel-options.md)
- [docs/adrs/gh-branch-strategy.md](docs/adrs/gh-branch-strategy.md)
- [docs/adrs/integrate-vpns.md](docs/adrs/integrate-vpns.md)
- [docs/adrs/multus.md](docs/adrs/multus.md)
- [docs/adrs/record-architecture-decisions.md](docs/adrs/record-architecture-decisions.md)
- [docs/adrs/server-token-rotation.md](docs/adrs/server-token-rotation.md)
- [docs/adrs/standalone-containerd.md](docs/adrs/standalone-containerd.md)
- [docs/adrs/status-for-etcd-node.md](docs/adrs/status-for-etcd-node.md)
- [docs/adrs/testing-2024.md](docs/adrs/testing-2024.md)
- [docs/release/expanded/cut_release.md](docs/release/expanded/cut_release.md)
- [docs/release/expanded/release_images.md](docs/release/expanded/release_images.md)
- [docs/release/expanded/setup_k3s_repos.md](docs/release/expanded/setup_k3s_repos.md)
- [docs/release/expanded/setup_k8s_repos.md](docs/release/expanded/setup_k8s_repos.md)
- [docs/release/expanded/setup_rc.md](docs/release/expanded/setup_rc.md)
- [docs/release/expanded/update_kdm.md](docs/release/expanded/update_kdm.md)
- [docs/release/kubernetes-upgrade.md](docs/release/kubernetes-upgrade.md)
- [docs/release/release.md](docs/release/release.md)

</details>



## Purpose and Scope
This document surveys the core Architecture Decision Records (ADRs) stored in `docs/adrs/` and the release process documentation in `docs/release/` for K3s. It details critical design choices—such as token rotation, bootstrap token secrets, automated containerd image imports, etcd node status visibility, and the rigorous patch release and upgrade pipeline synchronized with upstream Kubernetes.

Sources: `docs/adrs/server-token-rotation.md:1-15`, `docs/release/kubernetes-upgrade.md:1-10`

---

## 1. Key Architecture Decision Records (ADRs)

### Token Rotation and Bootstrap Tokens
K3s supports two primary token mechanisms for cluster membership: the primary `--token` (used for server join and deriving cluster bootstrap encryption keys via PBKDF2) and `--agent-token` (used for agent joins) [docs/adrs/agent-join-token.md:11-22]. 

To minimize security risks associated with compromised or long-lived tokens, K3s incorporates:
* **Server Token Rotation**: Added via the `k3s token rotate` subcommand, which decrypts cluster bootstrap data using the old token and re-encrypts it with the new token [docs/adrs/server-token-rotation.md:44-58].
* **`kubeadm`-Style Bootstrap Token Secrets**: Allows joining agents using short-lived or single-use secrets of type `bootstrap.kubernetes.io/token`, leveraging `k8s.io/cluster-bootstrap` and enabling the `tokencleaner` controller for automated TTL cleanup [docs/adrs/agent-join-token.md:38-55].

Sources: `docs/adrs/server-token-rotation.md:1-95`, `docs/adrs/agent-join-token.md:1-65`

### Auto-Import Containerd Images
To streamline image management in edge environments without requiring manual `ctr` commands, K3s implements an automated watcher on the default images directory (`agent/images`) [docs/adrs/add-auto-import-containerd.md:11-15].
* **State Management**: Maintains an in-memory map tracking file paths to `fs.FileInfo` states (`map[string]fs.FileInfo`) to detect modifications, renames, and size changes [docs/adrs/add-auto-import-containerd.md:17-25].
* **Event Monitoring**: Utilizes `fsnotify` to listen for `CREATE`, `WRITE`, `RENAME`, and `REMOVE` events, automatically importing new or modified archives directly into the embedded containerd image store [docs/adrs/add-auto-import-containerd.md:27-41].

Sources: `docs/adrs/add-auto-import-containerd.md:1-55`

### ETCD Node Status Visibility
To prevent cluster failures caused by rapid, unmonitored scaling or node provisioning changes (such as transitions from learner to voter states), K3s includes status flags and conditions directly managed by the embedded etcd controller [docs/adrs/status-for-etcd-node.md:9-22]. This provides operators with real-time insight into cluster membership health.

Sources: `docs/adrs/status-for-etcd-node.md:1-25`

---

## 2. Token Rotation and Bootstrap Architecture

```mermaid
graph TD
    UserCLI["k3s token rotate"] --> ServerAPI["Server Decryption & Re-encryption Engine"]
    ServerAPI --> BootstrapData["/var/lib/rancher/k3s/server/token"]
    AgentJoin["K3s Agent Join"] --> BootstrapSecret["bootstrap.kubernetes.io/token Secrets"]
    BootstrapSecret --> TokenCleaner["tokencleaner Controller"]
    
    subclass UserCLI,ServerAPI,BootstrapData,AgentJoin,BootstrapSecret,TokenCleaner default
```
*Figure 1: Token Management and Rotation Flow.*

Sources: `docs/adrs/server-token-rotation.md:44-58`, `docs/adrs/agent-join-token.md:38-55`

---

## 3. Release Process & Documentation

### Release Cadence and Branching Strategy
K3s moves in cadence with upstream Kubernetes, targeting new minor releases within 30 days of upstream `.0` releases [ROADMAP.md:1-5]. Active development occurs on `main`, and changes are backported to active release lines (`release-[N]`, `release-[N-1]`, `release-[N-2]`) [ROADMAP.md:7].

Sources: `ROADMAP.md:1-7`

### Patch Release Mechanics and Rebasing
Patch releases involve re-tagging and rebasing upstream Kubernetes modules within the `k3s-io/kubernetes` fork [docs/release/kubernetes-upgrade.md:1-35]:
1. **Rebasing Customizations**: Rebase K3s custom patches onto the new upstream Kubernetes tag using `git rebase --onto` [docs/release/kubernetes-upgrade.md:56-60].
2. **Generating Tags**: Execute `tag.sh` inside a dedicated Alpine-based Golang container to output all staging module tags [docs/release/kubernetes-upgrade.md:62-93].
3. **Updating K3s Dependencies**: Update `go.mod` in the main `k3s` repository to point to the newly generated Kubernetes module tags, followed by `go mod tidy` [docs/release/kubernetes-upgrade.md:138-155].
4. **Go Version Alignment**: Synchronize the Go version across `Dockerfile`, `.github/workflows/integration.yaml`, and `.github/workflows/unitcoverage.yaml` [docs/release/kubernetes-upgrade.md:157-162].

Sources: `docs/release/kubernetes-upgrade.md:1-163`

### Release Candidates, Images, and GA Finalization
Once pull requests merging the updated dependencies pass CI, the release pipeline proceeds as follows:
* **Cutting Release Candidates (RCs)**: Create a GitHub release targeting the release branch with a version tag such as `v1.25.0-rc1+k3s1` [docs/release/expanded/cut_release.md:1-10].
* **Release Images**: Automatically dispatch and verify downstream image repositories including `rancher/system-agent-installer-k3s` and `rancher/k3s-upgrade` [docs/release/expanded/release_images.md:1-40].
* **Finalization**: Update the channel server, announce general availability (GA), remove the pre-release designation after 24 hours, and flag the release as latest [docs/release/release.md:45-55].

Sources: `docs/release/release.md:1-55`, `docs/release/expanded/cut_release.md:1-96`, `docs/release/expanded/release_images.md:1-44`

---

## 4. Release and Tagging Pipeline Architecture

```mermaid
graph TD
    UpstreamK8s["kubernetes/kubernetes"] --> RebaseStep["git rebase --onto"]
    RebaseStep --> TagScript["tag.sh Script"]
    TagScript --> PushScript["push.sh Output"]
    PushScript --> K3sGoMod["k3s go.mod Dependency Update"]
    K3sGoMod --> WorkflowYAML[".github/workflows/ Integration Checks"]
    WorkflowYAML --> CutRelease["GitHub Release & RC Generation"]
    CutRelease --> ReleaseImages["rancher/k3s-upgrade & system-agent-installer-k3s"]

    subclass UpstreamK8s,RebaseStep,TagScript,PushScript,K3sGoMod,WorkflowYAML,CutRelease,ReleaseImages default
```
*Figure 2: K3s Upstream Rebase and Release Pipeline.*

Sources: `docs/release/kubernetes-upgrade.md:56-155`, `docs/release/release.md:20-30`, `docs/release/expanded/release_images.md:1-30`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.manifest](Dockerfile.manifest)
- [Dockerfile.test](Dockerfile.test)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [manifests/ccm.yaml](manifests/ccm.yaml)
- [pkg/agent/config/config.go](pkg/agent/config/config.go)
- [pkg/agent/flannel/flannel.go](pkg/agent/flannel/flannel.go)
- [pkg/agent/flannel/setup.go](pkg/agent/flannel/setup.go)
- [pkg/agent/https/https.go](pkg/agent/https/https.go)
- [pkg/agent/run.go](pkg/agent/run.go)
- [pkg/agent/tunnel/tunnel.go](pkg/agent/tunnel/tunnel.go)
- [pkg/bootstrap/bootstrap.go](pkg/bootstrap/bootstrap.go)
- [pkg/bootstrap/bootstrap_test.go](pkg/bootstrap/bootstrap_test.go)
- [pkg/certmonitor/certmonitor.go](pkg/certmonitor/certmonitor.go)
- [pkg/cli/agent/agent.go](pkg/cli/agent/agent.go)
- [pkg/cli/cmds/agent.go](pkg/cli/cmds/agent.go)
- [pkg/cli/cmds/server.go](pkg/cli/cmds/server.go)
- [pkg/cli/server/server.go](pkg/cli/server/server.go)
- [pkg/clientaccess/kubeconfig.go](pkg/clientaccess/kubeconfig.go)
- [pkg/cloudprovider/cloudprovider.go](pkg/cloudprovider/cloudprovider.go)
- [pkg/cloudprovider/instances.go](pkg/cloudprovider/instances.go)
- [pkg/cloudprovider/loadbalancer.go](pkg/cloudprovider/loadbalancer.go)
- [pkg/cloudprovider/servicelb.go](pkg/cloudprovider/servicelb.go)
- [pkg/cloudprovider/servicelb_test.go](pkg/cloudprovider/servicelb_test.go)
- [pkg/cluster/bootstrap.go](pkg/cluster/bootstrap.go)
- [pkg/cluster/cluster.go](pkg/cluster/cluster.go)
- [pkg/cluster/https.go](pkg/cluster/https.go)
- [pkg/cluster/managed.go](pkg/cluster/managed.go)
- [pkg/cluster/managed/drivers.go](pkg/cluster/managed/drivers.go)
- [pkg/cluster/storage.go](pkg/cluster/storage.go)
- [pkg/daemons/agent/agent.go](pkg/daemons/agent/agent.go)
- [pkg/daemons/config/types.go](pkg/daemons/config/types.go)
- [pkg/daemons/control/deps/deps.go](pkg/daemons/control/deps/deps.go)
- [pkg/daemons/control/server.go](pkg/daemons/control/server.go)
- [pkg/daemons/control/tunnel.go](pkg/daemons/control/tunnel.go)
- [pkg/deploy/controller.go](pkg/deploy/controller.go)
- [pkg/etcd/etcd.go](pkg/etcd/etcd.go)
- [pkg/etcd/snapshotmetrics/snapshotmetrics.go](pkg/etcd/snapshotmetrics/snapshotmetrics.go)
- [pkg/metrics/metrics.go](pkg/metrics/metrics.go)
- [pkg/profile/profile.go](pkg/profile/profile.go)
- [pkg/server/auth/auth.go](pkg/server/auth/auth.go)
- [pkg/server/context.go](pkg/server/context.go)
- [pkg/server/handlers/router.go](pkg/server/handlers/router.go)
- [pkg/server/server.go](pkg/server/server.go)
- [pkg/server/types.go](pkg/server/types.go)
- [pkg/spegel/bootstrap.go](pkg/spegel/bootstrap.go)
- [pkg/spegel/spegel.go](pkg/spegel/spegel.go)
- [pkg/spegel/store.go](pkg/spegel/store.go)
- [pkg/util/api.go](pkg/util/api.go)
- [pkg/util/apierrors.go](pkg/util/apierrors.go)
- [pkg/util/condition.go](pkg/util/condition.go)
- [pkg/util/net.go](pkg/util/net.go)
- [pkg/util/reflect.go](pkg/util/reflect.go)

</details>



## Purpose and Scope
This section defines k3s-specific terms, architectural jargon, abbreviations, and domain-specific concepts. Each entry bridges high-level domain concepts to their underlying code implementations, classes, functions, and file paths within the codebase.

---

## Term Definitions

### Multicall
* **Definition**: An architectural pattern where a single executable (`k3s`) inspects `os.Args[0]` or its symlinks to dispatch execution to different tools (such as `kubectl`, `crictl`, `ctr`, `server`, or `agent`). This minimizes binary size and simplifies distribution.
* **Code Implementation**: Dispatched via command-line entry points managed under `pkg/cli/` and auxiliary tool mappings.

Sources:
- `pkg/cli/server/server.go:51-65` [pkg/cli/server/server.go:51-65]()

---

### Supervisor
* **Definition**: A lightweight HTTP service running alongside the Kubernetes API server on control-plane nodes. It handles specialized k3s endpoints such as node registration, bootstrapping, dynamic certificate issuance (`/v1-k3s/serving-kubelet.crt`), and WebSocket tunnel coordination.
* **Code Implementation**: Initialized in `pkg/server/handlers/` and controlled via `pkg/daemons/control/`.

Sources:
- `pkg/server/server.go:51-70` [pkg/server/server.go:51-70]()
- `pkg/daemons/control/server.go:40-65` [pkg/daemons/control/server.go:40-65]()

---

### Kine
* **Definition**: A database shim (`github.com/k3s-io/kine`) that translates etcd v3 API requests from the Kubernetes API server into standard SQL database operations. This allows k3s to use lightweight relational databases (SQLite, MySQL, PostgreSQL) as a backend instead of running a full etcd cluster in single-node configurations.
* **Code Implementation**: Referenced and configured as the default datastore endpoint driver in `pkg/etcd/etcd.go`.

Sources:
- `pkg/etcd/etcd.go:35-37` [pkg/etcd/etcd.go:35-37]()
- `pkg/etcd/etcd.go:142-156` [pkg/etcd/etcd.go:142-156]()

---

### Remotedialer
* **Definition**: A bi-directional WebSocket tunneling library (`github.com/rancher/remotedialer`) used by k3s to establish secure connectivity between the server and agent nodes. It allows the control plane to initiate connections (such as `kubectl exec`, logs, or webhook calls) to agents running behind NAT or restrictive firewalls.
* **Code Implementation**: Setup and configured in `pkg/daemons/control/tunnel.go` and client-side agent runners `pkg/agent/tunnel/tunnel.go`.

Sources:
- `pkg/daemons/control/server.go:46-51` [pkg/daemons/control/server.go:46-51]()
- `pkg/agent/run.go:157-159` [pkg/agent/run.go:157-159]()

---

### Spegel
* **Definition**: An embedded distributed container image registry mirror (`github.com/spegel-org/spegel` via `github.com/k3s-io/spegel`) that turns cluster nodes into a peer-to-peer (P2P) registry cache. When enabled, nodes can pull container images directly from sibling nodes rather than fetching them from external container registries.
* **Code Implementation**: Managed and started via `pkg/spegel/spegel.go` and integrated into both server and agent run loops.

Sources:
- `pkg/cli/server/server.go:28-28` [pkg/cli/server/server.go:28-28]()
- `pkg/agent/run.go:117-125` [pkg/agent/run.go:117-125]()

---

### Klipper-LB (ServiceLB)
* **Definition**: The built-in service load balancer controller for k3s (`pkg/cloudprovider/servicelb.go`). Since k3s does not ship with a cloud provider controller by default, ServiceLB dynamically provisions lightweight DaemonSet-backed load balancer pods with host port bindings to allocate `LoadBalancer` IPs for Kubernetes Services.
* **Code Implementation**: Implemented under `pkg/cloudprovider/servicelb.go`.

Sources:
- `pkg/daemons/control/server.go:99-103` [pkg/daemons/control/server.go:99-103]()

---

### Addon
* **Definition**: Static manifests, Helm charts, or resource templates placed in predefined directories (e.g., `/var/lib/rancher/k3s/server/manifests/`) that are automatically deployed into the cluster during startup by k3s manifest deployment controllers.
* **Code Implementation**: Managed via controllers in `pkg/deploy/controller.go`.

Sources:
- `pkg/server/server.go:120-123` [pkg/server/server.go:120-123]()

---

### Tombstone
* **Definition**: A state tracking marker or cleanup pattern used across controllers to record deletion events, node cleanups, or token revocations before physical resource purging.

Sources:
- `pkg/etcd/etcd.go:80-118` [pkg/etcd/etcd.go:80-118]()

---

### LbPool
* **Definition**: A pool configuration mechanism utilized within load-balancing and networking components to allocate service ports and IP addresses across available nodes.

Sources:
- `pkg/cloudprovider/servicelb.go:1-50` [pkg/cloudprovider/servicelb.go:1-50]()

---

## Architecture to Code Mapping Diagrams

### Control Plane and Tunneling Architecture
The following diagram maps natural language control plane components to their underlying Go packages and code structures.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Multicall Dispatch"]
        B["Supervisor API"]
        C["Remote Dialer Tunnel"]
    end

    subgraph "CodeEntitySpace"
        D["pkg/cli/server/server.go:Run()"]
        E["pkg/server/handlers/router.go:NewHandler()"]
        F["pkg/daemons/control/tunnel.go:setupTunnel()"]
        G["pkg/agent/tunnel/tunnel.go"]
    end

    A --> D
    B --> E
    C --> F
    C --> G
```
Sources:
- `pkg/cli/server/server.go:51-65` [pkg/cli/server/server.go:51-65]()
- `pkg/server/server.go:67-67` [pkg/server/server.go:67-67]()
- `pkg/daemons/control/tunnel.go:1-50` [pkg/daemons/control/tunnel.go:1-50]()
- `pkg/agent/run.go:157-159` [pkg/agent/run.go:157-159]()

---

### Storage, Datastore, and Registry Architecture
The following diagram maps storage layers, shims, and distributed mirrors to their corresponding source entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["Kine Datastore Shim"]
        I["Embedded Etcd"]
        J["Spegel P2P Registry"]
    end

    subgraph "CodeEntitySpace"
        K["github.com/k3s-io/kine/pkg/endpoint"]
        L["pkg/etcd/etcd.go:ETCD struct"]
        M["pkg/spegel/spegel.go:DefaultRegistry"]
    end

    H --> K
    I --> L
    J --> M
```
Sources:
- `pkg/etcd/etcd.go:35-37` [pkg/etcd/etcd.go:35-37]()
- `pkg/etcd/etcd.go:110-118` [pkg/etcd/etcd.go:110-118]()
- `pkg/agent/run.go:122-124` [pkg/agent/run.go:122-124]()