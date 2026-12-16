<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 3 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/README.md
- build/build-image/Dockerfile
- build/build-sdk-images/go/Dockerfile
- build/build-sdk-images/node/Dockerfile
- build/build-sdk-images/restapi/Dockerfile
- build/e2e-image/Dockerfile
- build/includes/google-cloud.mk
- build/terraform/gke/module.tf
- examples/autoscaler-webhook/Dockerfile
- examples/crd-client/Dockerfile
- examples/simple-game-server/Dockerfile
- install/terraform/modules/eks/eks.tf
- install/terraform/modules/gke/cluster.tf
- install/terraform/modules/gke/variables.tf

</details>



This guide provides comprehensive information for developers contributing to Agones. It covers the development environment, build system architecture, testing workflows, and infrastructure provisioning. The Agones development environment uses Docker containers to encapsulate all dependencies, with Make as the primary orchestration tool, ensuring consistent builds across different platforms.

For detailed setup instructions, see [Development Environment Setup](#3.1). For build system internals, see [Build System](#3.2). For cluster provisioning, see [Infrastructure as Code](#3.4).

## Development Philosophy

Agones development follows a containerized approach where all build tools, compilers, and dependencies are packaged inside Docker images. This eliminates the need to install language-specific toolchains, Kubernetes tools, or cloud SDKs on your local machine. The only requirements are:

- **Docker** - For running build containers
- **Make** - For orchestrating build tasks

All other dependencies (Go compiler, kubectl, Helm, gcloud, Terraform, protobuf compilers, language SDKs) are provided by build images defined in [build/build-image/Dockerfile:1-144]() and related SDK build images.

**Sources:** [build/README.md:1-60]()

## Development Workflow Overview

The following diagram illustrates the complete developer workflow from writing code to deploying and testing on Kubernetes clusters:

```mermaid
graph TB
    subgraph "Developer Workstation"
        SourceCode["Source Code<br/>(Go, YAML, Proto)"]
        MakeCommand["make commands<br/>(build-images, test-go, lint)"]
        LocalDocker["Local Docker Engine"]
    end
    
    subgraph "Build Container Execution"
        BuildImage["agones-build:latest<br/>(build/build-image/Dockerfile)"]
        GoCompiler["Go 1.25.0<br/>golangci-lint<br/>goimports"]
        K8sTools["kubectl 1.33.5<br/>Helm 3.18.4<br/>gcloud CLI"]
        CodeGen["Code Generators<br/>protoc, k8s codegen"]
    end
    
    subgraph "Build Artifacts"
        ControllerImage["agones-controller<br/>Docker Image"]
        AllocatorImage["agones-allocator<br/>Docker Image"]
        SDKServerImage["agones-sdk<br/>Docker Image"]
        HelmChart["Helm Chart<br/>install/helm/agones"]
        SDKPackages["SDK Packages<br/>(npm, NuGet, crates.io)"]
    end
    
    subgraph "Test Clusters"
        Minikube["Minikube Cluster<br/>(make minikube-test-cluster)"]
        Kind["Kind Cluster<br/>(make kind-test-cluster)"]
        GKE["GKE Cluster<br/>(make gcloud-test-cluster)"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>(make test-go)"]
        E2ETests["E2E Tests<br/>(make minikube-test-e2e)"]
        PerformanceTests["Performance Tests<br/>(make perf-test)"]
    end
    
    SourceCode --> MakeCommand
    MakeCommand --> LocalDocker
    LocalDocker --> BuildImage
    
    BuildImage --> GoCompiler
    BuildImage --> K8sTools
    BuildImage --> CodeGen
    
    GoCompiler --> ControllerImage
    GoCompiler --> AllocatorImage
    GoCompiler --> SDKServerImage
    CodeGen --> SDKPackages
    K8sTools --> HelmChart
    
    ControllerImage --> Minikube
    ControllerImage --> Kind
    ControllerImage --> GKE
    AllocatorImage --> Minikube
    AllocatorImage --> Kind
    AllocatorImage --> GKE
    SDKServerImage --> Minikube
    SDKServerImage --> Kind
    SDKServerImage --> GKE
    HelmChart --> Minikube
    HelmChart --> Kind
    HelmChart --> GKE
    
    MakeCommand --> UnitTests
    Minikube --> E2ETests
    GKE --> PerformanceTests
```

**Sources:** [build/README.md:10-49]()

## Build System Architecture

The Agones build system consists of multiple specialized Docker images, each serving a specific purpose in the build pipeline:

```mermaid
graph TB
    subgraph "Primary Build Image"
        BuildImage["agones-build<br/>build/build-image/Dockerfile"]
        BuildTools["Go 1.25.0<br/>kubectl 1.33.5<br/>Helm 3.18.4<br/>Terraform 1.5.4<br/>gcloud CLI<br/>Hugo 0.152.2"]
        BuildLinters["golangci-lint 1.64.8<br/>yamllint<br/>htmltest 0.17.0"]
        BuildCodeGen["k8s code-generator<br/>gen-crd-api-reference-docs"]
    end
    
    subgraph "SDK Build Images"
        SDKBase["agones-build-sdk-base<br/>(base layer)"]
        GoSDK["agones-build-sdk-go<br/>build/build-sdk-images/go/Dockerfile<br/>Go 1.25.0<br/>protoc-gen-go<br/>protoc-gen-go-grpc"]
        NodeSDK["agones-build-sdk-node<br/>build/build-sdk-images/node/Dockerfile<br/>Node.js 20<br/>grpc-tools"]
        RestSDK["agones-build-sdk-restapi<br/>build/build-sdk-images/restapi/Dockerfile<br/>Go 1.25.0<br/>OpenJDK 21"]
        CSharpSDK["agones-build-sdk-csharp<br/>.NET SDK"]
        RustSDK["agones-build-sdk-rust<br/>Rust toolchain"]
    end
    
    subgraph "Testing Images"
        E2EImage["agones-build-e2e<br/>build/e2e-image/Dockerfile<br/>Go 1.25.0<br/>kubectl 1.33.5<br/>Helm 3.18.4<br/>gotestsum"]
    end
    
    subgraph "Makefile Orchestration"
        MainMake["build/Makefile<br/>(main orchestrator)"]
        GoogleCloudMk["build/includes/google-cloud.mk<br/>(GKE cluster management)"]
        ReleaseMk["build/includes/release.mk<br/>(release process)"]
        WebsiteMk["build/includes/website.mk<br/>(documentation)"]
    end
    
    BuildImage --> BuildTools
    BuildImage --> BuildLinters
    BuildImage --> BuildCodeGen
    
    SDKBase --> GoSDK
    SDKBase --> NodeSDK
    SDKBase --> RestSDK
    SDKBase --> CSharpSDK
    SDKBase --> RustSDK
    
    MainMake --> BuildImage
    MainMake --> E2EImage
    MainMake --> GoSDK
    MainMake --> NodeSDK
    MainMake --> RestSDK
    
    GoogleCloudMk --> BuildImage
    ReleaseMk --> BuildImage
    WebsiteMk --> BuildImage
```

**Sources:** [build/build-image/Dockerfile:1-144](), [build/e2e-image/Dockerfile:1-50](), [build/build-sdk-images/go/Dockerfile:1-40](), [build/build-sdk-images/node/Dockerfile:1-40](), [build/build-sdk-images/restapi/Dockerfile:1-38]()

## Common Development Workflows

### Local Development and Testing

| Workflow | Command | Description |
|----------|---------|-------------|
| **Build all images** | `make build-images` | Compiles Go code and builds all Agones Docker images (controller, allocator, extensions, ping, sdk-server) |
| **Run unit tests** | `make test-go` | Executes Go unit tests with race detection |
| **Run linters** | `make lint` | Runs golangci-lint and yamllint on the codebase |
| **Format code** | `make fmt` | Formats Go code with goimports |
| **Generate code** | `make gen-all` | Regenerates protobuf, CRD client code, and API documentation |
| **Build SDKs** | `make build-sdks` | Compiles all language-specific SDK packages |

### Cluster Setup and Installation

| Workflow | Command | Description |
|----------|---------|-------------|
| **Create Minikube cluster** | `make minikube-test-cluster` | Creates a local Minikube cluster with appropriate configuration |
| **Install on Minikube** | `make minikube-install` | Pushes images to Minikube and installs Agones via Helm |
| **Create GKE cluster** | `make gcloud-test-cluster` | Provisions a GKE cluster using Terraform |
| **Install on GKE** | `make gcloud-terraform-install` | Creates GKE cluster and installs Agones in one step |
| **Create Kind cluster** | `make kind-test-cluster` | Creates a local Kind (Kubernetes in Docker) cluster |

### End-to-End Testing

| Workflow | Command | Description |
|----------|---------|-------------|
| **Run E2E tests** | `make minikube-test-e2e` | Executes full end-to-end test suite against Minikube cluster |
| **Run specific test** | `make minikube-test-e2e ARGS='-run TestGameServerAllocation'` | Runs a specific E2E test by name |
| **Run with feature gates** | `make minikube-test-e2e FEATURE_GATES="Example=true"` | Runs E2E tests with specific feature gates enabled |

**Sources:** [build/README.md:30-59]()

## Build Image Tool Versions

The build images maintain specific versions of tools to ensure reproducible builds across development environments and CI/CD pipelines:

| Tool | Version | Purpose | Source |
|------|---------|---------|--------|
| **Go** | 1.25.0 | Compile Agones control plane and SDKs | [build/build-image/Dockerfile:31]() |
| **kubectl** | 1.33.5 | Kubernetes cluster interaction | [build/build-image/Dockerfile:55]() |
| **Helm** | 3.18.4 | Package management and installation | [build/build-image/Dockerfile:68]() |
| **Terraform** | 1.5.4 | Infrastructure provisioning | [build/build-image/Dockerfile:137]() |
| **Hugo** | 0.152.2 | Documentation website generation | [build/build-image/Dockerfile:99]() |
| **Node.js** | 24 (build), 20 (SDK) | Website and Node.js SDK | [build/build-image/Dockerfile:113](), [build/build-sdk-images/node/Dockerfile:29]() |
| **golangci-lint** | 1.64.8 | Go code linting | [build/build-image/Dockerfile:78]() |
| **Kubernetes** | 1.33.5 | Code generator compatibility | [build/build-image/Dockerfile:65]() |

These versions are synchronized across:
- Main build image ([build/build-image/Dockerfile:1-144]())
- E2E test image ([build/e2e-image/Dockerfile:1-50]())
- SDK build images ([build/build-sdk-images/go/Dockerfile:23](), [build/build-sdk-images/node/Dockerfile:29](), [build/build-sdk-images/restapi/Dockerfile:23]())
- Example Dockerfiles ([examples/simple-game-server/Dockerfile:16](), [examples/autoscaler-webhook/Dockerfile:16](), [examples/crd-client/Dockerfile:16]())

**Sources:** [build/build-image/Dockerfile:31-137](), [build/e2e-image/Dockerfile:16-32]()

## Infrastructure Provisioning

Agones provides Terraform modules for provisioning Kubernetes clusters on both Google Cloud Platform (GKE) and Amazon Web Services (EKS):

### GKE Cluster Architecture

```mermaid
graph TB
    subgraph "Terraform Module"
        GKEModule["install/terraform/modules/gke/cluster.tf"]
        Variables["install/terraform/modules/gke/variables.tf"]
    end
    
    subgraph "GKE Cluster Components"
        ControlPlane["GKE Control Plane<br/>Kubernetes 1.33"]
        
        subgraph "Node Pools"
            DefaultPool["default node pool<br/>e2-standard-4<br/>4 nodes (configurable)<br/>game-server tag"]
            SystemPool["agones-system node pool<br/>e2-standard-4<br/>1 node<br/>taint: agones.dev/agones-system=true:NoExecute"]
            MetricsPool["agones-metrics node pool<br/>e2-standard-4<br/>1 node (optional)<br/>taint: agones.dev/agones-metrics=true:NoExecute"]
            WindowsPool["windows node pool<br/>WINDOWS_LTSC_CONTAINERD<br/>0 nodes (configurable)<br/>game-server tag"]
        end
        
        Firewall["Firewall Rule<br/>UDP ports 7000-8000<br/>target: game-server tag"]
    end
    
    GKEModule --> Variables
    Variables --> ControlPlane
    
    ControlPlane --> DefaultPool
    ControlPlane --> SystemPool
    ControlPlane --> MetricsPool
    ControlPlane --> WindowsPool
    
    GKEModule --> Firewall
    Firewall --> DefaultPool
    Firewall --> WindowsPool
```

**Key Configuration Options** ([install/terraform/modules/gke/variables.tf:18-41]()):

- `machineType`: Instance type for game server nodes (default: `e2-standard-4`)
- `initialNodeCount`: Number of game server nodes (default: `4`)
- `kubernetesVersion`: Kubernetes version prefix (default: `1.33`)
- `autoscale`: Enable node pool autoscaling (default: `false`)
- `minNodeCount`/`maxNodeCount`: Autoscaling bounds (default: `1`/`5`)
- `windowsInitialNodeCount`: Number of Windows nodes (default: `0`)
- `enableImageStreaming`: Enable GKE image streaming (default: `true`)

The GKE module creates specialized node pools with taints to ensure Agones system components run on dedicated nodes, preventing interference from game server workloads.

**Sources:** [install/terraform/modules/gke/cluster.tf:1-294](), [install/terraform/modules/gke/variables.tf:1-71]()

### EKS Cluster Architecture

The EKS Terraform module ([install/terraform/modules/eks/eks.tf:1-132]()) provisions:

- VPC with public subnets across availability zones
- EKS cluster running Kubernetes 1.34
- Three worker groups via launch templates:
  - `default`: Game server nodes with configurable instance type and count
  - `agones-system`: Single node with taint `agones.dev/agones-system=true:NoExecute`
  - `agones-metrics`: Single node with taint `agones.dev/agones-metrics=true:NoExecute`
- Security group allowing UDP traffic on ports 7000-8000

**Sources:** [install/terraform/modules/eks/eks.tf:98-131]()

## Make Target Quick Reference

### Build Targets

| Target | Description | Output |
|--------|-------------|--------|
| `build-images` | Build all Agones Docker images | Images tagged with current version |
| `build-controller-image` | Build only agones-controller | `agones-controller` image |
| `build-allocator-image` | Build only agones-allocator | `agones-allocator` image |
| `build-sdk-server-image` | Build only SDK server | `agones-sdk` image |
| `build-sdks` | Build all language SDKs | SDK packages in `sdks/` directories |
| `build-example-cpp-simple` | Build C++ example | `cpp-simple-server` image |

### Test Targets

| Target | Description | Notes |
|--------|-------------|-------|
| `test-go` | Run Go unit tests | Uses `gotestsum` test runner |
| `lint` | Run all linters | golangci-lint, yamllint |
| `minikube-test-e2e` | Run E2E tests on Minikube | Requires `minikube-install` first |
| `gcloud-e2e-test` | Run E2E tests on GKE | Used by CI/CD |
| `test-gen-api-docs` | Validate API documentation | Checks generated CRD docs |

### Cluster Management Targets

| Target | Description | Makefile |
|--------|-------------|----------|
| `minikube-test-cluster` | Create Minikube cluster | [build/Makefile]() |
| `kind-test-cluster` | Create Kind cluster | [build/Makefile]() |
| `gcloud-test-cluster` | Create GKE cluster via Terraform | [build/includes/google-cloud.mk:27-48]() |
| `gcloud-terraform-install` | Create GKE and install Agones | [build/includes/google-cloud.mk:157-193]() |
| `gcloud-auth-cluster` | Configure kubectl for GKE | [build/includes/google-cloud.mk:55-56]() |

**Sources:** [build/README.md:30-49](), [build/includes/google-cloud.mk:27-199]()

## Development Container Execution Model

When you run a `make` command, the following execution model is used:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant Docker as Docker Engine
    participant Container as Build Container
    participant Host as Host Filesystem
    
    Dev->>Make: make build-images
    Make->>Make: Ensure build image exists<br/>(ensure-build-image)
    
    alt Build image missing
        Make->>Docker: docker build -f build/build-image/Dockerfile
        Docker->>Docker: Build agones-build:latest
    end
    
    Make->>Docker: docker run --rm -it<br/>-v $(pwd):/go/src/agones.dev/agones<br/>-v ~/.config/gcloud:/root/.config/gcloud<br/>agones-build:latest
    Docker->>Container: Start container
    
    Container->>Host: Mount source code at /go/src/agones.dev/agones
    Container->>Host: Mount gcloud config at /root/.config/gcloud
    
    Container->>Container: Execute build commands<br/>(go build, docker build, etc.)
    
    Container->>Host: Write build artifacts<br/>(binaries, images, generated code)
    
    Container-->>Docker: Exit (cleanup with --rm)
    Docker-->>Make: Return exit code
    Make-->>Dev: Display build results
```

**Key Mount Points:**

- **Source code**: `$(pwd)` → `/go/src/agones.dev/agones` - Bidirectional sync for generated code
- **gcloud config**: `~/.config/gcloud` → `/root/.config/gcloud` - Persists GCP authentication
- **kubeconfig**: `~/.kube` → `/root/.kube` - Persists Kubernetes cluster access
- **Docker socket**: `/var/run/docker.sock` → `/var/run/docker.sock` - Enables Docker-in-Docker for image builds

All commands run inside the container with a consistent environment, regardless of the host operating system.

**Sources:** [build/README.md:1-9]()

## Quick Start Example

Complete workflow to set up a development environment and test changes:

```bash
# 1. Clone the repository
git clone https://github.com/agones-dev/agones.git
cd agones

# 2. Build all images locally
make build-images

# 3. Set up a Minikube cluster (requires Docker and Minikube installed)
make minikube-test-cluster MINIKUBE_NODES=2

# 4. Push images to Minikube and install Agones
make minikube-push minikube-install

# 5. Verify installation
kubectl get pods -n agones-system

# 6. Create a simple game server
kubectl apply -f examples/simple-game-server/gameserver.yaml

# 7. Run unit tests
make test-go

# 8. Run E2E tests (takes 30-60 minutes)
make minikube-test-e2e ARGS='-run TestGameServerBasic'

# 9. Make code changes and rebuild specific component
# (example: modify controller code)
make build-controller-image minikube-push minikube-install

# 10. Clean up
kubectl delete gs --all
make minikube-delete-cluster
```

**Sources:** [build/README.md:30-49]()

## Next Steps

- **[Development Environment Setup](#3.1)** - Detailed instructions for setting up Minikube, Kind, or GKE clusters
- **[Build System](#3.2)** - Deep dive into Makefile structure, targets, and build orchestration
- **[Build Images and Containers](#3.3)** - Comprehensive documentation of all Dockerfiles and their purposes
- **[Infrastructure as Code](#3.4)** - Terraform module configuration and cluster provisioning details
- **[CI/CD and Testing](#4)** - Cloud Build pipeline configuration and testing strategies
- **[Release Process](#8)** - How to create and publish Agones releases

---

