<!-- source: DeepWiki mcp.deepwiki.com · repo influxdata/influxdb · page 7 Deployment Options · fetched 2026-11-19 -->

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/scripts/docker_build_release.bash](.circleci/scripts/docker_build_release.bash)
- [.circleci/scripts/fetch-python-standalone.bash](.circleci/scripts/fetch-python-standalone.bash)
- [.circleci/scripts/publish.bash](.circleci/scripts/publish.bash)
- [.circleci/scripts/validate](.circleci/scripts/validate)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.dockerignore](Dockerfile.dockerignore)
- [README_processing_engine.md](README_processing_engine.md)
- [RELEASE.md](RELEASE.md)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.ci.dockerignore](docker/Dockerfile.ci.dockerignore)
- [docker/entrypoint.sh](docker/entrypoint.sh)
- [influxdb3_processing_engine/src/environment.rs](influxdb3_processing_engine/src/environment.rs)
- [influxdb3_processing_engine/src/virtualenv.rs](influxdb3_processing_engine/src/virtualenv.rs)
- [install_influxdb.sh](install_influxdb.sh)
- [rust-toolchain.toml](rust-toolchain.toml)
- [rustfmt.toml](rustfmt.toml)

</details>



This document provides an overview of the available deployment methods for InfluxDB 3 Core, including containerized deployment, package-based installation, and cloud-native patterns. It covers the build artifacts, distribution channels, and platform-specific considerations for each deployment option.

For detailed information about the build system that creates these deployment artifacts, see [Build System](#6.1). For specific CI/CD pipeline details, see [CI/CD Pipeline](#6.2).

## Available Deployment Methods

InfluxDB 3 Core supports multiple deployment methods to accommodate different infrastructure requirements. The deployment options are built through a comprehensive CI/CD pipeline that produces cross-platform artifacts.

### Deployment Options Overview

```mermaid
graph TB
    subgraph "Source Code"
        REPO["influxdb Repository<br/>Rust Workspace"]
    end
    
    subgraph "Build Pipeline"
        CI_BUILD["CI Build Pipeline<br/>.circleci/config.yml"]
        FETCH_PYTHON["fetch-python.bash<br/>Python Build Standalone"]
        BUILD_DOCKER["Dockerfile<br/>Multi-arch containers"]
        BUILD_PACKAGES["build-packages Job<br/>DEB/RPM/TAR creation"]
    end
    
    subgraph "Distribution Channels"
        S3_RELEASES["S3: dl.influxdata.com<br/>releases/"]
        QUAY_REGISTRY["Quay.io Registry<br/>quay.io/influxdb/influxdb3"]
        INSTALL_SCRIPT["install_influxdb.sh<br/>Automated installer"]
    end
    
    subgraph "Deployment Targets"
        DOCKER_DEPLOY["Docker Deployment<br/>7.1 Docker Deployment"]
        PACKAGE_DEPLOY["Package Deployment<br/>7.2 Package-based Deployment"]
        CLOUD_DEPLOY["Cloud Deployment<br/>7.3 Cloud Deployment"]
    end
    
    REPO --> CI_BUILD
    CI_BUILD --> FETCH_PYTHON
    CI_BUILD --> BUILD_DOCKER
    CI_BUILD --> BUILD_PACKAGES
    
    BUILD_PACKAGES --> S3_RELEASES
    BUILD_DOCKER --> QUAY_REGISTRY
    S3_RELEASES --> INSTALL_SCRIPT
    
    QUAY_REGISTRY --> DOCKER_DEPLOY
    S3_RELEASES --> PACKAGE_DEPLOY
    INSTALL_SCRIPT --> PACKAGE_DEPLOY
    S3_RELEASES --> CLOUD_DEPLOY
```

Sources: [.circleci/config.yml:1-11](), [Dockerfile:1-41](), [install_influxdb.sh:12-24]()

### Platform Support Matrix

InfluxDB 3 Core provides cross-platform deployment artifacts for multiple architectures:

| Platform | Architecture | Docker | DEB | RPM | TAR | 
|----------|-------------|--------|-----|-----|-----|
| Linux | x86_64 | ✓ | ✓ | ✓ | ✓ |
| Linux | ARM64 | ✓ | ✓ | ✓ | ✓ |
| macOS | ARM64 | - | - | - | ✓ |
| Windows | x86_64 | - | - | - | ✓ |

Sources: [.circleci/scripts/fetch-python-standalone.bash:34-40](), [install_influxdb.sh:55-58]()

## Docker Deployment

Docker containers provide the most flexible deployment option, supporting both development and production environments. The official images are based on `debian:bookworm-slim` and include an embedded Python runtime for the processing engine.

For details, see [Docker Deployment](#7.1).

### Container Entity Mapping

```mermaid
graph LR
    subgraph "Code Entities"
        DOCKERFILE["Dockerfile"]
        ENTRYPOINT["docker/entrypoint.sh"]
        PBS["python-build-standalone"]
    end
    
    subgraph "Runtime Entities"
        IMAGE["quay.io/influxdb/influxdb3"]
        BIN["/usr/bin/influxdb3"]
        PY_LIB["/usr/lib/influxdb3/python"]
    end
    
    DOCKERFILE -- "builds" --> IMAGE
    ENTRYPOINT -- "wraps" --> BIN
    PBS -- "provides" --> PY_LIB
    BIN -- "links RPATH to" --> PY_LIB
```

Sources: [Dockerfile:64-97](), [Dockerfile:59-60](), [docker/entrypoint.sh:1-10]()

## Package-Based Deployment

System packages (DEB and RPM) provide native integration with Linux package managers. InfluxDB also provides an automated installation script, `install_influxdb.sh`, which can handle binary downloads or Docker Compose setups.

For details, see [Package-based Deployment](#7.2).

### Installation Script Logic

The `install_influxdb.sh` script provides two primary paths:
1.  **Docker Compose**: Deploys a complete stack including the InfluxDB 3 binary and the Explorer UI.
2.  **Binary Installation**: Downloads precompiled binaries directly to `~/.influxdb/`.

Sources: [install_influxdb.sh:12-24](), [install_influxdb.sh:160-165]()

## Cloud Deployment

Cloud deployment involves running InfluxDB 3 in managed environments, often utilizing object storage backends like AWS S3, Google Cloud Storage (GCS), or Azure Blob Storage for long-term data persistence.

For details, see [Cloud Deployment](#7.3).

### Object Store Configuration

Cloud-native deployments are configured using the `influxdb3_clap_blocks` crate, which provides standardized CLI options for storage backends.

```mermaid
graph TD
    subgraph "Storage Configuration"
        S3["AWS S3 Backend"]
        GCS["GCS Backend"]
        AZURE["Azure Backend"]
        FILE["Local File Backend"]
    end
    
    subgraph "Application Logic"
        SERVER["influxdb3 server"]
        PERSISTER["Persister"]
    end
    
    SERVER --> PERSISTER
    PERSISTER -- "writes Parquet to" --> S3
    PERSISTER -- "writes Parquet to" --> GCS
    PERSISTER -- "writes Parquet to" --> AZURE
    PERSISTER -- "writes Parquet to" --> FILE
```

Sources: [install_influxdb.sh:82-83](), [Dockerfile:18-18]()

## Release Management

The release process is governed by git tags and CircleCI workflows. Official releases are triggered by semver-compliant tags (e.g., `v3.8.3`), which initiate the full build, package signing, and publication to S3 and Quay.io.

Sources: [.circleci/config.yml:94-96](), [RELEASE.md:31-37](), [RELEASE.md:72-74]()

---

