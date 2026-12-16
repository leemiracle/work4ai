<!-- source: DeepWiki mcp.deepwiki.com · repo pathwaycom/pathway · page 7 Deployment and Configuration · fetched 2026-11-19 -->

# Deployment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/mac_test.yml](.github/workflows/mac_test.yml)
- [.github/workflows/package_test.yml](.github/workflows/package_test.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/ubuntu_test.yml](.github/workflows/ubuntu_test.yml)
- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [integration_tests/webserver/example_text.md](integration_tests/webserver/example_text.md)

</details>



This document covers the deployment options, configuration management, and CI/CD workflows for the Pathway framework. It details how Pathway applications can be packaged, distributed, and deployed across different environments, from local development to production deployments.

For information about the core processing engine and runtime configuration, see [Dataflow Engine](#2.1). For persistence and state management configuration, see [Persistence and Monitoring](#2.4).

## Installation and Package Management

### Local Installation

Pathway can be installed locally using pip with Python 3.10 or above:

```bash
pip install -U pathway
```

The framework supports multithreaded execution through the `pathway spawn` command:

```bash
pathway spawn python main.py
pathway spawn --threads 3 python main.py
```

Alternative execution methods include direct Python execution:

```bash
python main.py
```

**Sources:** [README.md:105-180]()

### Package Structure and Building

Pathway uses a hybrid Python-Rust architecture where the Python frontend interfaces with a Rust engine through PyO3 bindings. The package building process leverages `maturin` for creating Python wheels from the Rust codebase.

#### Deployment Options Architecture

```mermaid
graph TB
    subgraph "Installation Methods"
        PIP["pip install pathway"]
        DOCKER["Docker Container"]
        SOURCE["Source Build"]
    end
    
    subgraph "Package Distribution"
        PYPI["PyPI Repository"]
        S3["S3 Artifact Storage"]
        WHEELS["Python Wheels<br/>(.whl files)"]
    end
    
    subgraph "Runtime Environments"
        LOCAL["Local Development<br/>python main.py"]
        SPAWN["Pathway CLI<br/>pathway spawn"]
        CONTAINER["Docker Runtime"]
        K8S["Kubernetes Pods"]
    end
    
    subgraph "Platform Support"
        LINUX_X86["Linux x86_64<br/>manylinux2014"]
        LINUX_ARM["Linux AArch64<br/>manylinux_2_28"]
        MACOS_ARM["macOS Apple Silicon<br/>aarch64-apple-darwin"]
        MACOS_X86["macOS Intel<br/>x86_64-apple-darwin"]
    end
    
    PIP --> PYPI
    DOCKER --> CONTAINER
    SOURCE --> WHEELS
    
    PYPI --> WHEELS
    S3 --> WHEELS
    
    WHEELS --> LOCAL
    WHEELS --> SPAWN
    WHEELS --> CONTAINER
    CONTAINER --> K8S
    
    WHEELS --> LINUX_X86
    WHEELS --> LINUX_ARM
    WHEELS --> MACOS_ARM
    WHEELS --> MACOS_X86
```

**Sources:** [README.md:105-244](), [.github/workflows/release.yml:88-135]()

## CI/CD Pipeline Architecture

The CI/CD system implements a comprehensive build, test, and deployment pipeline using GitHub Actions with multi-platform support.

### Release Workflow Structure

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["Tag Push<br/>v*.*.*"]
        DISPATCH["Workflow Dispatch"]
        SCHEDULE["Scheduled Build<br/>0 2 * * *"]
    end
    
    subgraph "Infrastructure Setup"
        START_RUNNER["start-runner<br/>EC2 Instance"]
        AWS_CONFIG["AWS Credentials<br/>configure-aws-credentials"]
    end
    
    subgraph "Build Matrix"
        BUILD_UBUNTU["Build_packages<br/>ubuntu-22.04"]
        BUILD_MACOS["Build_packages<br/>selfhosted-macOS"]
        BUILD_ARM["Build_packages<br/>EC2 AArch64"]
    end
    
    subgraph "Package Building"
        MATURIN_X86["maturin-action<br/>x86_64 Linux"]
        MATURIN_ARM64["maturin-action<br/>aarch64 Linux"]
        MATURIN_MACOS_ARM["maturin-action<br/>aarch64-apple-darwin"]
        MATURIN_MACOS_X86["maturin-action<br/>x86_64-apple-darwin"]
    end
    
    subgraph "Verification"
        VERIFY_LINUX["Verify_Linux<br/>Python 3.10, 3.11"]
        VERIFY_ARM["Verify_ARM_ARCH<br/>macOS + Linux ARM"]
    end
    
    subgraph "Publishing"
        PUBLISH["Publish<br/>PyPI + S3"]
        UPDATE_INDEX["Update_pip_index<br/>S3 HTML Index"]
        GITHUB_RELEASE["GitHub Release<br/>Draft with artifacts"]
    end
    
    TAG --> START_RUNNER
    DISPATCH --> START_RUNNER
    SCHEDULE --> START_RUNNER
    
    START_RUNNER --> AWS_CONFIG
    AWS_CONFIG --> BUILD_UBUNTU
    AWS_CONFIG --> BUILD_MACOS
    AWS_CONFIG --> BUILD_ARM
    
    BUILD_UBUNTU --> MATURIN_X86
    BUILD_MACOS --> MATURIN_MACOS_ARM
    BUILD_MACOS --> MATURIN_MACOS_X86
    BUILD_ARM --> MATURIN_ARM64
    
    MATURIN_X86 --> VERIFY_LINUX
    MATURIN_ARM64 --> VERIFY_ARM
    MATURIN_MACOS_ARM --> VERIFY_ARM
    MATURIN_MACOS_X86 --> VERIFY_ARM
    
    VERIFY_LINUX --> PUBLISH
    VERIFY_ARM --> PUBLISH
    
    PUBLISH --> UPDATE_INDEX
    PUBLISH --> GITHUB_RELEASE
```

**Sources:** [.github/workflows/release.yml:11-397]()

### Version Management

The CI/CD pipeline handles two versioning strategies:

- **Release versions**: Extracted from `Cargo.toml` and applied to tagged releases
- **Development versions**: Generated using build numbers for nightly builds

Version configuration occurs through `sed` commands that modify both `Cargo.toml` and `python/pathway/internals/version.py`:

```bash
# Development version pattern
NEXT_PATCH_VERSION=$(echo "${PACKAGE_VERSION}" | awk -F. -v OFS=. '{$NF += 1 ; print}')
DEV_VERSION="\"${NEXT_PATCH_VERSION}-dev${BUILD_NUMBER}\""
```

**Sources:** [.github/workflows/release.yml:67-86]()

## Docker Deployment

### Official Docker Images

Pathway provides official Docker images through `pathwaycom/pathway:latest` that include the complete runtime environment.

#### Dockerfile Patterns

Two primary deployment patterns are supported:

**Application Container Pattern:**
```dockerfile
FROM pathwaycom/pathway:latest
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD [ "python", "./your-script.py" ]
```

**Standard Python Image Pattern:**
```dockerfile
FROM --platform=linux/x86_64 python:3.10
RUN pip install -U pathway
COPY ./pathway-script.py pathway-script.py
CMD ["python", "-u", "pathway-script.py"]
```

#### Direct Script Execution

Single-file projects can be executed directly:
```bash
docker run -it --rm --name my-pathway-app -v "$PWD":/app pathwaycom/pathway:latest python my-pathway-app.py
```

**Sources:** [README.md:185-234]()

## Platform Support and Cross-compilation

### Multi-Platform Build Matrix

The build system supports four primary target platforms through specialized build configurations:

| Platform | Target | Container | Build Args |
|----------|--------|-----------|------------|
| Linux x86_64 | `manylinux2014_x86_64` | `quay.io/pypa/manylinux2014_x86_64:2025.03.23-1` | `--release --strip` |
| Linux AArch64 | `manylinux_2_28_aarch64` | `quay.io/pypa/manylinux_2_28_aarch64:2025.03.23-1` | `--release --strip` |
| macOS Apple Silicon | `aarch64-apple-darwin` | Native | `--release --strip --target aarch64-apple-darwin` |
| macOS Intel | `x86_64-apple-darwin` | Native | `--release --strip --target x86_64-apple-darwin` |

### Cross-compilation Configuration

macOS builds require specific environment variables:
```bash
MACOSX_DEPLOYMENT_TARGET: "10.15"
DEVELOPER_DIR: /Library/Developer/CommandLineTools
SDKROOT: /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk
```

**Sources:** [.github/workflows/release.yml:88-134]()

## Configuration Management

### Environment Variables

Key configuration variables used in deployment:

| Variable | Purpose | Usage Context |
|----------|---------|---------------|
| `PATHWAY_LICENSE_KEY` | License validation | Runtime and testing |
| `PATHWAY_MONITORING_HTTP_PORT` | Monitoring dashboard port | Development (default: 20099) |
| `LLAMA_READER_PORT` | LLM integration port | Testing (default: 8799) |
| `PYTEST_ADDOPTS` | Test execution options | CI/CD testing |
| `PYTEST_XDIST_AUTO_NUM_WORKERS` | Parallel test workers | Platform-specific testing |

### Build Configuration

The build process references several configuration files:

- `Cargo.toml`: Core package version and Rust dependencies
- `python/pathway/internals/version.py`: Python package version
- `library_licenses/*`: Third-party license files

License files are automatically processed during builds:
```bash
for filename in library_licenses/*; do 
    cp "$filename" "LICENSE_$(basename "${filename}")"; 
done
```

**Sources:** [.github/workflows/release.yml:62-66](), [.github/workflows/package_test.yml:34-51]()

### Testing Configuration

The testing infrastructure uses `pytest` with distributed execution:

```bash
export PYTEST_ADDOPTS="--dist worksteal -n auto"
python -m pytest -v --confcutdir "${ENV_NAME}" --doctest-modules --pyargs pathway
```

Platform-specific worker limits apply:
- macOS: `PYTEST_XDIST_AUTO_NUM_WORKERS=2` (release) or `4` (package test)
- Linux: Auto-detection based on available cores

**Sources:** [.github/workflows/release.yml:198-257](), [.github/workflows/package_test.yml:115-119]()

## Kubernetes and Cloud Deployment

### Container Orchestration

Docker containers integrate with Kubernetes for production deployments. The framework supports:

- **Distributed computing**: Enterprise version with Kubernetes cluster deployment
- **External persistence**: Integration with cloud storage backends
- **Service mesh integration**: Through standard container networking

### Cloud Platform Integration

Pathway applications can be deployed on various cloud platforms:

- **Render**: Direct deployment service integration
- **AWS**: Through EC2, EKS, and S3 integration
- **Generic Kubernetes**: Any Kubernetes-compatible platform

**Sources:** [README.md:236-245]()

### Artifact Distribution

```mermaid
graph LR
    subgraph "Build Artifacts"
        WHEELS_X86["wheels/<br/>pathway-*-x86_64.whl"]
        WHEELS_ARM["wheels/<br/>pathway-*-aarch64.whl"]
        WHEELS_MACOS["wheels/<br/>pathway-*-arm64.whl"]
        CHANGELOG["CHANGELOG.md"]
    end
    
    subgraph "Distribution Channels"
        PYPI_PUBLISH["PyPI<br/>pypa/gh-action-pypi-publish"]
        S3_UPLOAD["S3 Bucket<br/>prewk/s3-cp-action"]
        GITHUB_RELEASE["GitHub Releases<br/>ncipollo/release-action"]
        PIP_INDEX["S3 PIP Index<br/>index.html generation"]
    end
    
    subgraph "Access Methods"
        PIP_INSTALL["pip install pathway"]
        DIRECT_DOWNLOAD["Direct wheel download"]
        GITHUB_DOWNLOAD["GitHub release assets"]
    end
    
    WHEELS_X86 --> PYPI_PUBLISH
    WHEELS_ARM --> PYPI_PUBLISH
    WHEELS_MACOS --> PYPI_PUBLISH
    
    WHEELS_X86 --> S3_UPLOAD
    WHEELS_ARM --> S3_UPLOAD
    WHEELS_MACOS --> S3_UPLOAD
    
    WHEELS_X86 --> GITHUB_RELEASE
    WHEELS_ARM --> GITHUB_RELEASE
    WHEELS_MACOS --> GITHUB_RELEASE
    CHANGELOG --> GITHUB_RELEASE
    
    S3_UPLOAD --> PIP_INDEX
    
    PYPI_PUBLISH --> PIP_INSTALL
    S3_UPLOAD --> DIRECT_DOWNLOAD
    GITHUB_RELEASE --> GITHUB_DOWNLOAD
```

**Sources:** [.github/workflows/release.yml:321-372]()