<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 7 Deployment and Distribution · fetched 2026-11-16 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-build-publish.yaml](.github/workflows/docker-build-publish.yaml)
- [Dockerfile](Dockerfile)

</details>



This document covers how ghidriff is packaged, distributed, and deployed to end users. It explains the Docker containerization process, automated publishing workflows, and the multi-platform distribution strategy that makes ghidriff accessible through both PyPI and GitHub Container Registry.

For information about the development environment setup, see [Development Environment](#5). For details about the testing infrastructure that validates releases, see [Testing Framework](#6).

## Distribution Channels

ghidriff is distributed through two primary channels: PyPI for Python package installation and GitHub Container Registry (GHCR) for containerized deployments.

### PyPI Distribution

The core ghidriff package is published to PyPI as `ghidriff`, allowing users to install it via pip. The Docker build process relies on this PyPI distribution as the source of truth for version information and package installation.

### Container Distribution

Docker images are built and published to `ghcr.io/clearbluejar/ghidriff`, providing a complete runtime environment with Ghidra, Python, and ghidriff pre-configured.

**Distribution Architecture**

```mermaid
graph TB
    subgraph "Source"
        PYPI["PyPI Package<br/>ghidriff"]
        BASE["Base Image<br/>ghcr.io/clearbluejar/ghidra-python"]
    end
    
    subgraph "Build Process"
        DOCKER_BUILD["Docker Build<br/>Dockerfile"]
        VERSION_CHECK["Version Detection<br/>get-ver job"]
    end
    
    subgraph "Registry"
        GHCR["GitHub Container Registry<br/>ghcr.io/clearbluejar/ghidriff"]
        TAGS["Image Tags<br/>latest, version"]
    end
    
    subgraph "Platforms"
        AMD64["linux/amd64"]
        ARM64["linux/arm64"]
    end
    
    PYPI --> VERSION_CHECK
    BASE --> DOCKER_BUILD
    VERSION_CHECK --> DOCKER_BUILD
    DOCKER_BUILD --> GHCR
    GHCR --> TAGS
    TAGS --> AMD64
    TAGS --> ARM64
```

Sources: [.github/workflows/docker-build-publish.yaml:1-116](), [Dockerfile:1-18]()

## Docker Image Architecture

The ghidriff Docker image is built on top of the `ghidra-python` base image, which provides a complete Ghidra installation with Python integration.

### Image Layers

The Docker image consists of several key layers:

| Layer | Purpose | Source |
|-------|---------|--------|
| Base OS | Debian Bookworm | `ghcr.io/clearbluejar/ghidra-python` |
| Ghidra | Reverse engineering platform | `ghcr.io/clearbluejar/ghidra-python` |
| Python | Python 3.12 runtime | `ghcr.io/clearbluejar/ghidra-python` |
| ghidriff | Binary diffing tool | PyPI package |

### Container Configuration

The container is configured with specific environment variables and file system layout:

- `GHIDRA_INSTALL_DIR=/ghidra` - Points to Ghidra installation
- Working directory: `/home/vscode/`
- User: `vscode` (non-root)
- Entrypoint: `/home/vscode/.local/bin/ghidriff`

**Docker Image Structure**

```mermaid
graph TD
    subgraph "ghidriff Container"
        ENTRYPOINT["/home/vscode/.local/bin/ghidriff<br/>Container Entry Point"]
        SYMLINK["/ghidriffs -> /home/vscode/<br/>Volume Mount Support"]
        WORKDIR["/home/vscode/<br/>Working Directory"]
    end
    
    subgraph "Base Image ghidra-python"
        GHIDRA_DIR["/ghidra<br/>GHIDRA_INSTALL_DIR"]
        PYTHON_ENV["Python 3.12<br/>vscode user"]
        DEBIAN["Debian Bookworm<br/>Base OS"]
    end
    
    subgraph "Installed Package"
        PIP_INSTALL["pip install ghidriff<br/>Latest from PyPI"]
        LOCAL_BIN[".local/bin/ghidriff<br/>Executable"]
    end
    
    DEBIAN --> PYTHON_ENV
    PYTHON_ENV --> GHIDRA_DIR
    GHIDRA_DIR --> PIP_INSTALL
    PIP_INSTALL --> LOCAL_BIN
    LOCAL_BIN --> ENTRYPOINT
    WORKDIR --> SYMLINK
```

Sources: [Dockerfile:2-16]()

## Automated Deployment Pipeline

The deployment process is fully automated through GitHub Actions, triggered weekly and on-demand to ensure the Docker image stays current with PyPI releases.

### Pipeline Stages

The deployment pipeline consists of several coordinated jobs:

1. **Version Detection** - Determines the latest ghidriff version from PyPI
2. **Multi-platform Build** - Creates images for AMD64 and ARM64 architectures  
3. **Registry Push** - Publishes images to GitHub Container Registry
4. **Image Signing** - Signs images with cosign for security verification

### Version Synchronization

The pipeline automatically synchronizes Docker image versions with PyPI releases:

```bash
VERSION=`python -m pip install --upgrade ghidriff== 2>&1 | grep "from versions:" | sed "s/^.*from versions: \(.*\))/\1/" | awk -F ", " '{print $NF}'`
```

This ensures Docker images always reflect the latest published package version.

**Deployment Workflow**

```mermaid
graph TB
    subgraph "Triggers"
        SCHEDULE["Weekly Cron<br/>31 19 * * 0"]
        MANUAL["Manual Dispatch<br/>workflow_dispatch"]
    end
    
    subgraph "Version Detection Job"
        GET_VER["get-ver<br/>ubuntu-latest"]
        PIP_CHECK["pip install ghidriff==<br/>Parse Error Output"]
        VERSION_OUT["version output<br/>Job Output"]
    end
    
    subgraph "Build Job"
        BUILD_SETUP["Build Setup<br/>ubuntu-latest"]
        CHECKOUT["Checkout Code<br/>actions/checkout@v3"]
        COSIGN["Install cosign<br/>sigstore/cosign-installer"]
        BUILDX["Setup Docker Buildx<br/>Multi-platform Support"]
        LOGIN["Registry Login<br/>GITHUB_TOKEN"]
    end
    
    subgraph "Docker Operations"
        METADATA["Extract Metadata<br/>Tags and Labels"]
        BUILD_PUSH["Build and Push<br/>linux/amd64,linux/arm64"]
        SIGN["Sign Images<br/>cosign --yes"]
    end
    
    SCHEDULE --> GET_VER
    MANUAL --> GET_VER
    GET_VER --> PIP_CHECK 
    PIP_CHECK --> VERSION_OUT
    VERSION_OUT --> BUILD_SETUP
    BUILD_SETUP --> CHECKOUT
    CHECKOUT --> COSIGN
    COSIGN --> BUILDX
    BUILDX --> LOGIN
    LOGIN --> METADATA
    METADATA --> BUILD_PUSH
    BUILD_PUSH --> SIGN
```

Sources: [.github/workflows/docker-build-publish.yaml:11-115]()

## Multi-platform Support

The deployment system builds images for multiple CPU architectures to support diverse deployment environments.

### Supported Platforms

- **linux/amd64** - Standard x86-64 architecture for most cloud and desktop environments  
- **linux/arm64** - ARM64 architecture for Apple Silicon Macs and ARM-based cloud instances

### Build Configuration

Multi-platform builds are enabled through Docker Buildx:

```yaml
platforms: linux/amd64,linux/arm64
```

The build process uses GitHub Actions cache to optimize build times across platforms while maintaining separate image manifests for each architecture.

**Platform Build Matrix**

```mermaid
graph TB
    subgraph "Docker Buildx"
        BUILDX_SETUP["docker/setup-buildx-action<br/>Multi-platform Builder"]
        BUILD_CONTEXT["Build Context<br/>Repository Root"]
    end
    
    subgraph "Target Platforms"
        AMD64["linux/amd64<br/>x86-64 Architecture"]
        ARM64["linux/arm64<br/>ARM64 Architecture"]
    end
    
    subgraph "Registry Output"
        MANIFEST["Multi-arch Manifest<br/>Platform-specific Images"]
        LATEST_TAG["latest<br/>Multi-platform Tag"]
        VERSION_TAG["version<br/>Multi-platform Tag"]
    end
    
    BUILDX_SETUP --> BUILD_CONTEXT
    BUILD_CONTEXT --> AMD64
    BUILD_CONTEXT --> ARM64
    AMD64 --> MANIFEST
    ARM64 --> MANIFEST
    MANIFEST --> LATEST_TAG
    MANIFEST --> VERSION_TAG
```

Sources: [.github/workflows/docker-build-publish.yaml:64-100]()

## Security and Signing

The deployment pipeline implements security best practices through image signing and verification.

### Cosign Integration

Images are signed using cosign, a tool for signing and verifying container images:

- **Keyless Signing** - Uses ephemeral certificates from Sigstore Fulcio
- **Transparency Log** - Records signatures in public Rekor transparency log  
- **OIDC Authentication** - Leverages GitHub's OIDC token for identity verification

### Security Workflow

The signing process runs only for non-PR builds and uses GitHub's identity token for authentication:

```bash
echo "${TAGS}" | xargs -I {} cosign sign --yes {}@${DIGEST}
```

This ensures all published images have cryptographic signatures that can be verified by end users.

**Security Architecture**

```mermaid
graph TB
    subgraph "Identity Provider"
        GITHUB_OIDC["GitHub OIDC<br/>id-token: write"]
        FULCIO["Sigstore Fulcio<br/>Certificate Authority"]
    end
    
    subgraph "Signing Process"
        COSIGN_INSTALL["cosign v2.2.4<br/>Signing Tool"]
        EPHEMERAL_CERT["Ephemeral Certificate<br/>Short-lived Identity"]
        SIGN_IMAGES["Sign Published Images<br/>cosign sign --yes"]
    end
    
    subgraph "Transparency"
        REKOR["Public Rekor Log<br/>Transparency Record"]
        VERIFICATION["Image Verification<br/>cosign verify"]
    end
    
    GITHUB_OIDC --> FULCIO
    FULCIO --> EPHEMERAL_CERT
    EPHEMERAL_CERT --> COSIGN_INSTALL
    COSIGN_INSTALL --> SIGN_IMAGES
    SIGN_IMAGES --> REKOR
    REKOR --> VERIFICATION
```

Sources: [.github/workflows/docker-build-publish.yaml:52-115]()

## Container Usage Patterns

The Docker image supports flexible usage patterns through volume mounting and configuration options.

### Volume Mounting

The container supports absolute path mapping for output directories:

```bash
docker run --rm -it -v ${PWD}/ghidriffs:/ghidriffs ghidriff /bin/cat1 /bin/cat2
```

The symbolic link `/ghidriffs -> /home/vscode/` enables this pattern by mapping the container-internal path to the user's working directory.

### Entrypoint Configuration

The container entrypoint is configured to directly execute ghidriff commands:

- **Entrypoint**: `/home/vscode/.local/bin/ghidriff`
- **User Context**: `vscode` (non-root)
- **Working Directory**: `/home/vscode/`

This configuration allows users to run ghidriff commands directly by passing arguments to the container.

Sources: [Dockerfile:13-16]()

---

