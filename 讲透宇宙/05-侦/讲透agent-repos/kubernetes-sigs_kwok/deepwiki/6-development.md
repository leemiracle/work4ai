<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kwok · page 6 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dependencies.yaml](.dependencies.yaml)
- [.github/workflows/benchmark.yaml](.github/workflows/benchmark.yaml)
- [.github/workflows/golangci-lint.yaml](.github/workflows/golangci-lint.yaml)
- [.github/workflows/releases.yaml](.github/workflows/releases.yaml)
- [.github/workflows/test.yaml](.github/workflows/test.yaml)
- [.gitignore](.gitignore)
- [.golangci.yaml](.golangci.yaml)
- [Makefile](Makefile)
- [cloudbuild.yaml](cloudbuild.yaml)
- [demo/exec.demo](demo/exec.demo)
- [demo/port-forward.demo](demo/port-forward.demo)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/get-version.sh](hack/get-version.sh)
- [hack/manifests.sh](hack/manifests.sh)
- [hack/releases.sh](hack/releases.sh)
- [hack/requirements.sh](hack/requirements.sh)
- [images/cluster/build.sh](images/cluster/build.sh)
- [images/kwok/build.sh](images/kwok/build.sh)
- [test/release/build.test.sh](test/release/build.test.sh)
- [test/release/cases.txt](test/release/cases.txt)

</details>



This page provides guidance for developers contributing to the KWOK project. It covers setting up a development environment, understanding the build system, running tests, and navigating the CI/CD pipeline. For information about using KWOK, see the [Usage Guide](#4).

## Development Environment Setup

### Prerequisites

To start developing KWOK, you need to set up your environment with the following tools:

- Go (version 1.24.0 or higher)
- Container runtime (Docker, Podman, or Nerdctl)
- Git
- Development tools (kubectl, kind, etc.)

### Development Environment Structure

```mermaid
graph TD
    subgraph "Development Environment"
        go["Go 1.24.0+"]
        docker["Container Runtime (Docker/Podman/Nerdctl)"]
        tools["Development Tools"]
        
        kubectl["kubectl"]
        kind["kind"]
        buildx["buildx"]
        kustomize["kustomize"]
        gsutil["gsutil"]
        
        tools --> kubectl
        tools --> kind
        tools --> buildx
        tools --> kustomize
        tools --> gsutil
    end
    
    subgraph "Project Structure"
        cmd["cmd/ (Main Packages)"]
        pkg["pkg/ (Library Code)"]
        hack["hack/ (Scripts)"]
        images["images/ (Dockerfiles)"]
        test["test/ (Test Code)"]
        
        kwok_cmd["cmd/kwok/"]
        kwokctl_cmd["cmd/kwokctl/"]
        
        cmd --> kwok_cmd
        cmd --> kwokctl_cmd
    end
    
    subgraph "Development Scripts"
        requirements_sh["hack/requirements.sh"]
        releases_sh["hack/releases.sh"]
        manifests_sh["hack/manifests.sh"]
        e2e_test_sh["hack/e2e-test.sh"]
        
        requirements_sh --> tools
    end
```

The `hack/requirements.sh` script installs necessary development tools based on version constants defined in the script:

```bash
# Install all development dependencies
./hack/requirements.sh

# Or install specific tools
./hack/requirements.sh kubectl kind buildx kustomize gsutil
```

Version constants are maintained in `hack/requirements.sh`:
- `KIND_VERSION=0.27.0`
- `KUBE_VERSION=1.33.0`
- `BUILDX_VERSION=0.9.1`
- `KUSTOMIZE_VERSION=5.3.0`
- `GO_VERSION=1.24.0`

Sources: [hack/requirements.sh:26-36](), [.github/workflows/test.yaml:28-29]()

## Development Workflow

The typical workflow for contributing to KWOK follows these steps:

```mermaid
flowchart TD
    setup["Development Environment Setup"]
    code["Code Changes"]
    build["Local Build (Makefile)"]
    test["Run Tests (unit-test, e2e-test)"]
    pr["Submit Pull Request"]
    ci["CI/CD Pipeline (.github/workflows)"]
    review["Code Review"]
    merge["Merge Changes"]
    release["Release (hack/releases.sh)"]
    
    setup --> code
    code --> build
    build --> test
    test --> pr
    pr --> ci
    ci --> review
    review --> merge
    merge --> release
```

Sources: [.github/workflows/test.yaml](), [.github/workflows/releases.yaml]()

## Build System

KWOK uses a Makefile-based build system that provides targets for various development tasks. The build system generates binaries, container images, and deployment manifests.

### Build System Architecture

```mermaid
graph TD
    subgraph "Build System (Makefile)"
        make_build["build target"]
        make_image["image target"]
        make_cluster["cluster-image target"]
        make_manifests["manifests target"]
        make_cross_build["cross-build target"]
        make_cross_image["cross-image target"]
        
        make_build --> releases_sh["hack/releases.sh"]
        make_image --> kwok_build_sh["images/kwok/build.sh"]
        make_cluster --> cluster_build_sh["images/cluster/build.sh"]
        make_manifests --> manifests_sh["hack/manifests.sh"]
        make_cross_build --> releases_sh
        make_cross_image --> kwok_build_sh
    end
    
    subgraph "Build Scripts"
        releases_sh --> go_build["go build with ldflags"]
        kwok_build_sh --> docker_buildx["docker buildx build"]
        kwok_build_sh --> nerdctl_build["nerdctl build"]
        kwok_build_sh --> podman_build["podman build"]
        cluster_build_sh --> docker_buildx
        manifests_sh --> kustomize_build["kustomize build"]
    end
    
    subgraph "Outputs"
        bin_dir["./bin/{platform}/{binary}"]
        images_kwok["kwok:version images"]
        images_cluster["cluster:version-k8s.X.Y.Z images"]
        artifacts_dir["./artifacts/{manifest}.yaml"]
        
        go_build --> bin_dir
        docker_buildx --> images_kwok
        docker_buildx --> images_cluster
        kustomize_build --> artifacts_dir
    end
    
    subgraph "Distribution"
        gh_release["GitHub Releases (gh CLI)"]
        ghcr_io["ghcr.io registry"]
        registry_k8s["registry.k8s.io"]
        gsutil_bucket["gsutil bucket upload"]
        
        bin_dir --> gh_release
        bin_dir --> gsutil_bucket
        images_kwok --> ghcr_io
        images_kwok --> registry_k8s
        images_cluster --> ghcr_io
        artifacts_dir --> gh_release
    end
```

Sources: [Makefile:102-229](), [hack/releases.sh:146-216](), [images/kwok/build.sh:127-186](), [images/cluster/build.sh:133-196](), [hack/manifests.sh:105-128]()

### Key Makefile Targets

| Target | Description |
|--------|-------------|
| `build` | Build KWOK binaries |
| `image` | Build KWOK container image |
| `cluster-image` | Build KWOK cluster image |
| `cross-build` | Build binaries for all platforms |
| `cross-image` | Build container images for all platforms |
| `manifests` | Generate deployment manifests |
| `unit-test` | Run unit tests |
| `e2e-test` | Run end-to-end tests |
| `verify` | Verify code quality |
| `update` | Update generated code |

Sources: [Makefile:84-255]()

### Building and Packaging

The build process supports multiple platforms and distribution channels:

```bash
# Build local binaries
make build

# Build container image
make image

# Build for all platforms
make cross-build

# Build and push for release
make release
```

The binaries are built with specific version information and configuration via ldflags in `hack/releases.sh`, which injects constants into `sigs.k8s.io/kwok/pkg/consts`:

| Constant | Source Variable | Purpose |
|----------|----------------|---------|
| `Version` | `${VERSION}` | KWOK version |
| `KubeVersion` | `${KUBE_VERSION}` | Default Kubernetes version |
| `ImagePrefix` | `${IMAGE_PREFIX}` | Container image prefix |
| `BinaryPrefix` | `${BINARY_PREFIX}` | Binary download URL prefix |
| `BinaryName` | `${BINARY_NAME}` | Custom binary name |
| `PreRelease` | `${PRE_RELEASE}` | Release type (GA, alpha, beta) |

The build process supports multiple container builders through runtime detection:
- `BUILDER=docker` uses `docker buildx build`
- `BUILDER=nerdctl` uses `nerdctl build`
- `BUILDER=podman` uses `podman build`

Sources: [hack/releases.sh:154-175](), [Makefile:102-119](), [images/kwok/build.sh:164-185]()

## Testing Framework

KWOK has a comprehensive testing framework with unit tests, end-to-end tests, and build verification tests.

### Testing Architecture

```mermaid
graph TD
    subgraph "Testing Framework"
        unit_test["unit-test (Makefile)"]
        e2e_test["e2e-test (Makefile)"]
        release_test["Build Verification Tests"]
        
        go_test_cmd["go test ./pkg/..."]
        e2e_test_sh["hack/e2e-test.sh"]
        build_test_sh["test/release/build.test.sh"]
        
        unit_test --> go_test_cmd
        e2e_test --> e2e_test_sh
        release_test --> build_test_sh
    end
    
    subgraph "E2E Test Categories"
        kwok_e2e["e2e/kwok/default, e2e/kwok/single"]
        kwokctl_e2e["e2e/kwokctl/{runtime}"]
        benchmark_e2e["e2e/kwokctl/benchmark"]
        
        e2e_test_sh --> kwok_e2e
        e2e_test_sh --> kwokctl_e2e
        e2e_test_sh --> benchmark_e2e
    end
    
    subgraph "Runtime Test Matrix"
        binary_runtime["kwokctl_binary"]
        docker_runtime["kwokctl_docker"]
        podman_runtime["kwokctl_podman"]
        kind_runtime["kwokctl_kind"]
        nerdctl_runtime["kwokctl_nerdctl"]
        
        kwokctl_e2e --> binary_runtime
        kwokctl_e2e --> docker_runtime
        kwokctl_e2e --> podman_runtime
        kwokctl_e2e --> kind_runtime
        kwokctl_e2e --> nerdctl_runtime
    end
    
    subgraph "CI Workflows"
        test_build_job["test-build"]
        test_kwok_job["test-kwok-e2e"]
        test_kwokctl_job["test-kwokctl"]
        benchmark_job["benchmark"]
        
        test_build_job --> build_test_sh
        test_kwok_job --> kwok_e2e
        test_kwokctl_job --> kwokctl_e2e
        benchmark_job --> benchmark_e2e
    end
```

The test system validates both the KWOK controller and kwokctl cluster management across different platforms and container runtimes. Test cases are defined in `test/release/cases.txt` and executed through GitHub Actions matrix builds.

Sources: [.github/workflows/test.yaml:35-218](), [.github/workflows/benchmark.yaml:28-46](), [Makefile:87-90](), [Makefile:236-244](), [test/release/build.test.sh:54-102](), [test/release/cases.txt]()

### Running Tests

```bash
# Run unit tests
make unit-test

# Run e2e tests
make e2e-test

# Run build tests
./test/release/build.test.sh
```

The CI system runs tests on multiple platforms and configurations defined in the GitHub Actions matrix:

| Operating System | Runtimes Tested | Notes |
|------------------|----------------|-------|
| `ubuntu-latest` | binary, docker, podman, kind, kind-podman | Full runtime coverage |
| `ubuntu-22.04` | nerdctl | Requires containerd setup |
| `macos-13` (amd64) | binary | Container runtimes not supported |
| `macos-14` (arm64) | binary | Container runtimes not supported |
| `windows-latest` | binary | Linux containers not supported |

Special test configurations:
- `LAST_RELEASE_SIZE=18` for ubuntu-latest binary/docker tests
- Nerdctl installation via `containerd-rootless-setuptool.sh`
- CoreUtils installation for macOS compatibility

Sources: [.github/workflows/test.yaml:125-155](), [.github/workflows/test.yaml:165-177](), [.github/workflows/test.yaml:198-201]()

## CI/CD Pipeline

KWOK uses GitHub Actions for CI/CD. The pipeline is configured in the `.github/workflows/` directory.

### CI/CD Architecture

```mermaid
graph TD
    subgraph "CI/CD Pipeline"
        pr["Pull Request"]
        push["Push to Main"]
        tag["Tag Release (vX.Y.Z)"]
        
        test_workflow[".github/workflows/test.yaml"]
        lint_workflow[".github/workflows/golangci-lint.yaml"]
        release_workflow[".github/workflows/releases.yaml"]
        
        pr --> test_workflow
        pr --> lint_workflow
        push --> test_workflow
        tag --> release_workflow
    end
    
    subgraph "Release Tasks"
        build_bin["Build Binaries (hack/releases.sh)"]
        build_img["Build Images (images/*/build.sh)"]
        gen_manifests["Generate Manifests (hack/manifests.sh)"]
    end
    
    release_workflow --> build_bin
    release_workflow --> build_img
    release_workflow --> gen_manifests
    
    subgraph "Artifacts"
        binaries["Binary Artifacts (kwok, kwokctl)"]
        images["Container Images (kwok, cluster)"]
        manifests["YAML Manifests"]
    end
    
    build_bin --> binaries
    build_img --> images
    gen_manifests --> manifests
```

Sources: [.github/workflows/test.yaml](), [.github/workflows/golangci-lint.yaml](), [.github/workflows/releases.yaml]()

### CI Workflows

| Workflow | Purpose |
|----------|---------|
| `test.yaml` | Runs tests on pull requests and pushes to main |
| `golangci-lint.yaml` | Runs the linter to check code quality |
| `releases.yaml` | Builds and publishes releases on tags |

The release workflow is triggered when a tag with the format `v*` is pushed. It builds binaries for all supported platforms, creates container images, and generates manifests, then publishes these artifacts to GitHub Releases and container registries.

Sources: [.github/workflows/releases.yaml:1-7](), [.github/workflows/test.yaml:3-23](), [.github/workflows/golangci-lint.yaml:2-6]()

## Code Quality

KWOK maintains high code quality through linting, code generation, and verification.

### Linting

KWOK uses golangci-lint configured in `.golangci.yaml`. The CI runs linting on pull requests:

```bash
golangci-lint run --config=.golangci.yaml
```

The linter configuration enables numerous linters to catch issues like:
- Import ordering
- Missing error checks
- Security issues
- Code style

Sources: [.golangci.yaml:1-196](), [.github/workflows/golangci-lint.yaml:28-32]()

### Code Verification

The `make verify` target runs various verification checks to ensure code quality:

```bash
make verify
```

Additionally, `make update` updates generated code:

```bash
make update
```

Sources: [Makefile:93-100]()

## Cross-Platform Support

KWOK supports multiple platforms, including:

| Operating System | Architectures |
|------------------|---------------|
| Linux | amd64, arm64 |
| macOS | amd64, arm64 |
| Windows | amd64, arm64 |

The build system automatically handles cross-platform builds:

```bash
make cross-build
```

Sources: [Makefile:75-77](), [Makefile:147-163]()

## Release Process

When a new version is ready for release:

1. Tag the repository with a version (e.g., `v0.1.0`)
2. The CI/CD pipeline will automatically:
   - Build binaries for all platforms
   - Create container images
   - Generate deployment manifests
   - Publish artifacts to GitHub Releases
   - Push container images to registries

Version information is managed by `hack/get-version.sh` which extracts the version from Git tags.

Sources: [hack/get-version.sh](), [.github/workflows/releases.yaml](), [Makefile:246-251]()

## Contributing Guidelines

When contributing to KWOK:

1. Fork the repository
2. Create a feature branch
3. Make changes
4. Run tests locally (`make unit-test`, `make e2e-test`)
5. Verify code quality (`make verify`)
6. Submit a pull request

Pull requests trigger CI workflows that run tests on multiple platforms, check code quality, and verify build artifacts.

For more detailed contribution guidance, see [Contributing Guidelines](#6.3).

Sources: [.github/workflows/test.yaml](), [.github/workflows/golangci-lint.yaml]()

---

