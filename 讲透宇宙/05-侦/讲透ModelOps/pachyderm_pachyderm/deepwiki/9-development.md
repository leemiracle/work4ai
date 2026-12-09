<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 9 Development · fetched 2026-11-28 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/main.yml](.circleci/main.yml)
- [Dockerfile.go-rabbitmq-spout](Dockerfile.go-rabbitmq-spout)
- [MODULE.bazel](MODULE.bazel)
- [MODULE.bazel.lock](MODULE.bazel.lock)
- [Makefile](Makefile)
- [etc/kube/push-to-minikube.sh](etc/kube/push-to-minikube.sh)
- [etc/kube/start-minikube-vm.sh](etc/kube/start-minikube-vm.sh)
- [etc/kubernetes-prometheus/manifests-all.yaml](etc/kubernetes-prometheus/manifests-all.yaml)
- [etc/reset.py](etc/reset.py)
- [etc/testing/circle/build.sh](etc/testing/circle/build.sh)
- [etc/testing/circle/deploy_test.sh](etc/testing/circle/deploy_test.sh)
- [etc/testing/circle/helm-values.yaml](etc/testing/circle/helm-values.yaml)
- [etc/testing/circle/install.sh](etc/testing/circle/install.sh)
- [etc/testing/circle/kube_debug.sh](etc/testing/circle/kube_debug.sh)
- [etc/testing/circle/rootless_test.sh](etc/testing/circle/rootless_test.sh)
- [etc/testing/circle/start-minikube.sh](etc/testing/circle/start-minikube.sh)
- [etc/testing/circle/upload_stats.sh](etc/testing/circle/upload_stats.sh)
- [etc/testing/examples.sh](etc/testing/examples.sh)
- [etc/testing/gatekeeper.yaml](etc/testing/gatekeeper.yaml)
- [etc/testing/lint.sh](etc/testing/lint.sh)
- [examples/spouts/go-rabbitmq-spout/Dockerfile](examples/spouts/go-rabbitmq-spout/Dockerfile)
- [examples/spouts/go-rabbitmq-spout/Makefile](examples/spouts/go-rabbitmq-spout/Makefile)
- [examples/spouts/go-rabbitmq-spout/README.md](examples/spouts/go-rabbitmq-spout/README.md)
- [examples/spouts/go-rabbitmq-spout/source/go.mod](examples/spouts/go-rabbitmq-spout/source/go.mod)
- [examples/spouts/go-rabbitmq-spout/source/go.sum](examples/spouts/go-rabbitmq-spout/source/go.sum)
- [examples/spouts/go-rabbitmq-spout/source/main.go](examples/spouts/go-rabbitmq-spout/source/main.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [private/apt/apt.lock.json](private/apt/apt.lock.json)
- [src/auth/BUILD.bazel](src/auth/BUILD.bazel)
- [src/server/auth/server/BUILD.bazel](src/server/auth/server/BUILD.bazel)
- [src/testing/cmds/go-test-results/Dockerfile](src/testing/cmds/go-test-results/Dockerfile)

</details>



This page provides a comprehensive guide for developers working on or extending the Pachyderm codebase. It covers the development environment setup, build system, testing infrastructure, deployment options, and contribution workflow. For information about using Pachyderm as a data platform, see [Pachyderm Overview](#1).

## Development Environment Setup

Setting up a proper development environment is the first step to contributing to Pachyderm. The codebase requires several tools and dependencies to build and test effectively.

```mermaid
flowchart TD
    subgraph "Required Tools"
        Go["Go 1.23.1+"]
        Docker["Docker"]
        Kubectl["kubectl"]
        Minikube["Minikube"]
        Helm["Helm"]
        Make["Make"]
        Protobuf["Protobuf Compiler"]
        Bazel["Bazel"]
    end

    subgraph "Development Workflow"
        Clone["Clone Repository"] --> Install["Install Dependencies"]
        Install --> Build["Build Components"]
        Build --> Deploy["Deploy to Local Cluster"]
        Deploy --> Test["Run Tests"]
        Test --> Modify["Make Changes"]
        Modify --> Build
    end

    Go --> Build
    Docker --> Build
    Make --> Build
    Protobuf --> Build
    Bazel --> Build
    Kubectl --> Deploy
    Minikube --> Deploy
    Helm --> Deploy
```

Sources: [go.mod:1-386](). [Makefile:1-470](). [etc/testing/circle/install.sh:1-71]().

### Prerequisites

The following tools are required for Pachyderm development:

| Tool | Version | Purpose |
|------|---------|---------|
| Go | 1.23.1+ | Programming language |
| Docker | Latest | Container runtime |
| kubectl | v1.29.2+ | Kubernetes CLI |
| Minikube | v1.32.0+ | Local Kubernetes |
| Helm | v3.14+ | Package manager |
| Make | Latest | Build automation |
| Bazel | Latest | Build system |
| Protobuf | Latest | Protocol buffers |

Sources: [go.mod:3](). [etc/testing/circle/install.sh:30-45](). [Makefile:394]().

### Environment Setup Steps

1. **Clone the repository**:
   ```bash
   git clone https://github.com/pachyderm/pachyderm.git
   cd pachyderm
   ```

2. **Install Go dependencies**:
   The project uses Go modules for dependency management. Dependencies are defined in `go.mod` and will be downloaded automatically when building.

3. **Install system dependencies**:
   The following packages are required for development:
   ```bash
   sudo apt-get install -y pkg-config fuse conntrack pv shellcheck moreutils
   ```

4. **Install development tools**:
   - `kubectl`: For interacting with Kubernetes clusters
   - `minikube`: For local Kubernetes development
   - Various scripts are available in `etc/testing/circle/install.sh` to help with tool installation

Sources: [etc/testing/circle/install.sh:10-26](). [etc/testing/circle/install.sh:29-45]().

## Build System

Pachyderm uses both Make and Bazel as build systems. Make provides a simpler interface for common tasks, while Bazel offers more precise control and reproducibility.

```mermaid
flowchart TD
    subgraph "Build System Components"
        Make["Makefile"]
        Bazel["Bazel Build"]
        Go["Go Build"]
        Docker["Docker Build"]
    end

    subgraph "Build Artifacts"
        PachctlBin["pachctl Binary"]
        PachdImage["pachd Docker Image"]
        WorkerImage["worker Docker Image"]
        ProtoGen["Generated Proto Code"]
    end

    Make -->|"make install"| PachctlBin
    Make -->|"make docker-build"| PachdImage
    Make -->|"make docker-build"| WorkerImage
    Make -->|"make proto"| ProtoGen
    
    Bazel -->|"bazel build //..."| PachctlBin
    Bazel -->|"bazel run //:make_proto"| ProtoGen
    
    Go --> PachctlBin
    Docker --> PachdImage
    Docker --> WorkerImage
```

Sources: [Makefile:41-48](). [Makefile:93-100](). [Makefile:220-222](). [MODULE.bazel:1-30]().

### Make Targets

The Makefile contains numerous targets for different purposes:

| Target | Description |
|--------|-------------|
| `install` | Builds and installs the pachctl CLI |
| `install-clean` | Removes existing pachctl binary and reinstalls |
| `docker-build` | Builds Docker images for pachd and worker |
| `docker-build-amd` | Builds Docker images for AMD architecture |
| `docker-build-arm` | Builds Docker images for ARM architecture |
| `proto` | Generates code from protobuf definitions |
| `launch-dev` | Deploys Pachyderm to local Kubernetes |
| `launch-dev-vm` | Sets up a Minikube VM and deploys Pachyderm |
| `clean-launch` | Removes Pachyderm deployment |
| `release` | Creates a release of Pachyderm |

Sources: [Makefile:41-61](). [Makefile:93-106](). [Makefile:149-185](). [Makefile:220-222]().

### Building with Make

The most common build tasks are:

1. **Building pachctl**:
   ```bash
   make install
   ```
   This compiles the pachctl binary and installs it in your GOPATH/bin.

2. **Building Docker images**:
   ```bash
   make docker-build
   ```
   This builds the Docker images for pachd and worker with the tag `local`.

3. **Generating protobuf code**:
   ```bash
   make proto
   ```
   This generates Go code from protobuf definitions.

Sources: [Makefile:41-48](). [Makefile:93-100](). [Makefile:220-222]().

### Building with Bazel

Bazel is used for more precise and reproducible builds. The `MODULE.bazel` file defines the Bazel module and its dependencies.

1. **Building all targets**:
   ```bash
   bazel build //...
   ```

2. **Running tests**:
   ```bash
   bazel test //...
   ```

3. **Generating protobuf code**:
   ```bash
   bazel run //:make_proto
   ```

Sources: [MODULE.bazel:1-30](). [MODULE.bazel:24-30]().

## Testing Infrastructure

Pachyderm has a comprehensive testing infrastructure that includes unit tests, integration tests, and end-to-end tests.

```mermaid
flowchart TD
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        EndToEndTests["End-to-End Tests"]
        CISystem["CI System (CircleCI)"]
        NightlyTests["Nightly Tests"]
    end

    subgraph "Testing Commands"
        TestCmd["make test"]
        TestPPSCmd["make test-pps"]
        TestAuthCmd["make test-auth"]
        TestLintCmd["make lint"]
    end

    UnitTests --> TestCmd
    IntegrationTests --> TestCmd
    TestCmd --> CISystem
    TestPPSCmd --> CISystem
    TestAuthCmd --> CISystem
    TestLintCmd --> CISystem
    CISystem --> NightlyTests
```

Sources: [Makefile:224-302](). [.circleci/config.yml:190-244](). [.circleci/main.yml:90-288]().

### Test Categories

Pachyderm's tests are organized into several categories:

| Category | Description | Command |
|----------|-------------|---------|
| Unit Tests | Tests for individual components | `go test ./src/...` |
| Integration Tests | Tests across components | `make test-pps`, etc. |
| End-to-End Tests | Full system tests | `make test` |
| Linting | Code quality checks | `make lint` |

Sources: [Makefile:224-302](). [etc/testing/lint.sh:1-28]().

### Running Tests

1. **Running all tests**:
   ```bash
   make test
   ```
   This runs all the tests, including integration tests that require a running Kubernetes cluster.

2. **Running specific test categories**:
   ```bash
   make test-pps      # Tests the pipeline system
   make test-auth     # Tests the authentication system
   make test-worker   # Tests the worker component
   ```

3. **Running linters**:
   ```bash
   make lint
   ```
   This runs code linters to check for style issues and potential bugs.

Sources: [Makefile:224-302](). [etc/testing/lint.sh:1-28]().

### CI/CD Pipeline

Pachyderm uses CircleCI for continuous integration and delivery. The pipeline is defined in `.circleci/config.yml` and `.circleci/main.yml`.

The CI pipeline includes:
- Building and testing on multiple platforms
- Linting and static code analysis
- Integration testing with Kubernetes
- Artifact publishing (for releases)
- Nightly builds and tests

Sources: [.circleci/config.yml:190-244](). [.circleci/main.yml:90-288]().

## Deployment for Development

Pachyderm offers several options for deploying a development environment, with Minikube being the most common for local development.

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Minikube["Minikube Development"]
        DockerDesktop["Docker Desktop K8s"]
        GCP["GCP Development"]
        Base["Base Deployment"]
    end

    subgraph "Deployment Process"
        BuildImages["Build Images"]
        PushImages["Push Images"]
        DeployHelm["Deploy with Helm"]
        PortForward["Port Forwarding"]
        ConfigPachctl["Configure pachctl"]
    end

    Minikube --> BuildImages
    DockerDesktop --> BuildImages
    GCP --> BuildImages
    Base --> BuildImages
    
    BuildImages --> PushImages
    PushImages --> DeployHelm
    DeployHelm --> PortForward
    PortForward --> ConfigPachctl
```

Sources: [etc/reset.py:36-261](). [etc/kube/start-minikube-vm.sh:1-123](). [Makefile:149-185]().

### Local Development with Minikube

Minikube is the recommended environment for local development:

1. **Starting Minikube**:
   ```bash
   make launch-dev-vm
   ```
   This starts a Minikube VM and sets up the necessary resources.

2. **Deploying Pachyderm**:
   ```bash
   make launch-dev
   ```
   This deploys Pachyderm to the Minikube cluster.

3. **Resetting the environment**:
   ```bash
   python etc/reset.py --target minikube
   ```
   This script resets the Minikube environment and redeploys Pachyderm.

Sources: [etc/kube/start-minikube-vm.sh:1-123](). [Makefile:149-185](). [etc/reset.py:64-96]().

### Other Deployment Options

The `etc/reset.py` script supports different deployment targets:

1. **Base deployment**:
   ```bash
   python etc/reset.py --target base
   ```
   For Docker Desktop Kubernetes or other local Kubernetes setups.

2. **GCP deployment**:
   ```bash
   python etc/reset.py --target gcp
   ```
   For deploying to Google Cloud Platform.

Sources: [etc/reset.py:36-261](). [etc/reset.py:97-139](). [etc/reset.py:246-261]().

### Pushing Images to Minikube

When developing with Minikube, you need to push your Docker images to the Minikube VM:

```bash
./etc/kube/push-to-minikube.sh pachyderm/pachd:local
./etc/kube/push-to-minikube.sh pachyderm/worker:local
```

This script tunnels the Docker images into Minikube's Docker daemon.

Sources: [etc/kube/push-to-minikube.sh:1-35](). [etc/kube/start-minikube-vm.sh:80-90]().

## Contribution Workflow

The typical development workflow for contributing to Pachyderm involves several steps:

```mermaid
flowchart LR
    subgraph "Contribution Workflow"
        Fork["Fork Repository"]
        Clone["Clone Repository"]
        Branch["Create Branch"]
        Develop["Make Changes"]
        Test["Run Tests"]
        Push["Push Changes"]
        PR["Create Pull Request"]
        Review["Code Review"]
        Merge["Merge"]
    end

    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Test
    Test -->|"Failed"| Develop
    Test -->|"Passed"| Push
    Push --> PR
    PR --> Review
    Review -->|"Changes Requested"| Develop
    Review -->|"Approved"| Merge
```

### Development Lifecycle

1. **Fork and clone the repository**:
   Fork the Pachyderm repository on GitHub and clone your fork.

2. **Create a feature branch**:
   Create a new branch for your feature or bugfix.

3. **Make changes**:
   Implement your changes, following the coding style and practices.

4. **Build and test**:
   Use the build system to compile your changes and run tests:
   ```bash
   make install
   make test
   ```

5. **Push changes and create a pull request**:
   Push your changes to your fork and create a pull request on GitHub.

6. **Code review**:
   Address feedback from code reviews and make necessary changes.

7. **Merge**:
   Once approved, your changes will be merged into the main codebase.

### Best Practices

- Follow Go coding standards and Pachyderm's code style
- Write comprehensive tests for your changes
- Keep commits focused and provide clear commit messages
- Update documentation to reflect your changes
- Run linters to ensure code quality

## Release Process

Pachyderm has a structured release process for creating and publishing new versions.

```mermaid
flowchart TD
    subgraph "Release Types"
        CustomRelease["Custom Release"]
        ReleaseCandidate["Release Candidate"]
        PointRelease["Point Release"]
    end

    subgraph "Release Process"
        PrepChangelog["Prepare Changelog"]
        TagRelease["Tag Release"]
        BuildArtifacts["Build Artifacts"]
        PublishImages["Publish Docker Images"]
        PublishPachctl["Publish pachctl Binaries"]
        PublishHelm["Publish Helm Charts"]
    end

    CustomRelease --> TagRelease
    ReleaseCandidate --> TagRelease
    PointRelease --> PrepChangelog
    PrepChangelog --> TagRelease
    
    TagRelease --> BuildArtifacts
    BuildArtifacts --> PublishImages
    BuildArtifacts --> PublishPachctl
    BuildArtifacts --> PublishHelm
```

Sources: [Makefile:62-92](). [.circleci/config.yml:85-189](). [.circleci/main.yml:301-400]().

### Release Commands

The Makefile provides targets for creating different types of releases:

| Target | Description |
|--------|-------------|
| `point-release` | Creates a point release (e.g., 2.5.1) |
| `release-candidate` | Creates a release candidate (e.g., 2.6.0-rc1) |
| `custom-release` | Creates a custom release with a specified version |

Sources: [Makefile:62-75](). [.circleci/config.yml:85-130]().

### Release Process Steps

1. **Prepare the changelog**:
   For point releases, update the changelog with the changes since the last release.

2. **Create the release**:
   ```bash
   make point-release  # or release-candidate, custom-release
   ```
   This creates a git tag, builds the artifacts, and publishes them.

3. **Build and release artifacts**:
   The release process builds Docker images, pachctl binaries, and Helm charts.

4. **Publish artifacts**:
   The artifacts are published to their respective repositories:
   - Docker images to Docker Hub
   - pachctl binaries to GitHub Releases
   - Helm charts to the Helm repository

Sources: [Makefile:76-91](). [.circleci/main.yml:301-400]().

## Conclusion

This guide covers the essential aspects of the Pachyderm development process, including environment setup, building, testing, deployment, and contribution workflow. By following these guidelines, developers can efficiently contribute to the Pachyderm codebase and extend its functionality.

For more detailed information on specific components, refer to the specific wiki pages:
- [Build System](#9.1)
- [Testing](#9.2)
- [Development Environment](#9.3)

---

