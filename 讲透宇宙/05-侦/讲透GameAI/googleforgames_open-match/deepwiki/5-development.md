<!-- source: DeepWiki mcp.deepwiki.com · repo googleforgames/open-match · page 5 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .gcloudignore
- .gitignore
- Dockerfile.ci
- Makefile
- README.md
- cloudbuild.yaml
- docs/development.md
- install/helm/open-match/Chart.yaml

</details>



## Purpose and Scope

This document covers the development process, tools, and workflows for contributing to Open Match. It focuses on setting up a development environment, building and testing the codebase, and understanding the development workflow. For information about deploying Open Match to various environments, see [Deployment](#4).

## Development Environment Setup

To contribute to Open Match, you need to set up a development environment with required tools and dependencies.

### Prerequisites

The following tools are required to build and develop Open Match:

| Tool | Purpose | Minimum Version |
|------|---------|-----------------|
| Git | Version control | Latest |
| Go | Programming language | 1.21+ |
| Make | Build automation | Latest |
| Docker | Container platform | Latest |
| Kubernetes | Container orchestration | v1.27+ |

Optional tools that can help with development:

| Tool | Purpose |
|------|---------|
| Visual Studio Code | IDE with Go support |
| VirtualBox | For Minikube deployment |
| Google Cloud SDK | For GKE deployment |

Sources: [docs/development.md:6-22](), [Makefile:65-70]()

### Getting the Code

```bash
# Create a directory for the project
mkdir -p $HOME/workspace
cd $HOME/workspace
# Download the source code
git clone https://github.com/googleforgames/open-match.git
cd open-match
# Print the help for the Makefile commands
make
```

For contributing, it's recommended to create a fork and use that for development.

Sources: [docs/development.md:34-50](), [README.md:18-25]()

## Build System

Open Match uses a comprehensive Makefile-based build system for building, testing, and deploying the project. This section explains the structure and key components of the build system.

```mermaid
graph TD
    subgraph "Open Match Build System"
        Make["Makefile"]
        Make --> BuildTargets["Build Targets"]
        Make --> TestTargets["Test Targets"]
        Make --> ImageTargets["Image Targets"]
        Make --> DeployTargets["Deployment Targets"]
        Make --> ToolchainTargets["Toolchain Targets"]
        
        BuildTargets --> BuildProtos["all-protos"]
        BuildTargets --> BuildGo["build"]
        BuildTargets --> BuildAssets["assets"]
        
        TestTargets --> UnitTests["test"]
        TestTargets --> Presubmit["presubmit"]
        TestTargets --> Lint["lint"]
        
        ImageTargets --> BuildImages["build-images"]
        ImageTargets --> PushImages["push-images"]
        ImageTargets --> CleanImages["clean-images"]
        
        DeployTargets --> InstallChart["install-chart"]
        DeployTargets --> DeleteChart["delete-chart"]
        DeployTargets --> CreateCluster["create-gke-cluster/
        create-mini-cluster/
        create-kind-cluster"]
        
        ToolchainTargets --> InstallToolchain["install-toolchain"]
        ToolchainTargets --> InstallProtoc["install-protoc-tools"]
        ToolchainTargets --> InstallK8s["install-kubernetes-tools"]
    end
```

Sources: [Makefile:197-213](), [Makefile:474-490](), [Makefile:226-294]()

### Key Makefile Targets

The build system provides numerous targets for various development tasks:

| Target | Description |
|--------|-------------|
| `make build` | Build all Go code and assets |
| `make test` | Run Go tests |
| `make lint` | Run linters to check code quality |
| `make presubmit` | Run all checks needed for PR submission |
| `make build-images` | Build all Docker images |
| `make push-images` | Push images to container registry |
| `make clean` | Reset workspace |
| `make all-protos` | Generate code from Protocol Buffer definitions |
| `make install-chart` | Install Open Match in Kubernetes |
| `make install-toolchain` | Install all required development tools |

Sources: [Makefile:714-723](), [Makefile:745-748](), [Makefile:197-213](), [Makefile:226-267]()

### Building Code and Images

To build Open Match and create Docker images:

```bash
# Reset workspace
make clean
# Run tests
make test
# Build all the images
make build-images -j$(nproc)
# Push images to gcr.io (requires Google Cloud SDK installed)
make push-images -j$(nproc)
# Push images to Docker Hub
make REGISTRY=mydockerusername push-images -j$(nproc)
# Generate Kubernetes installation YAML files
make install/yaml/
```

The `-j$(nproc)` flag tells make to parallelize commands based on the number of CPUs on your machine.

Sources: [docs/development.md:52-70](), [Makefile:226-294]()

## Development Workflow

This section describes the typical development workflow when working with Open Match.

### Local Development Workflow

```mermaid
graph TD
    subgraph "Open Match Development Flow"
        GetCode["Get Code/Create Branch"] --> MakeChanges["Make Code Changes"]
        MakeChanges --> RunTests["make test"]
        RunTests --> BuildImages["make build-images"]
        BuildImages --> PushImages["make push-images"]
        PushImages --> DeployToK8s["make install-chart"]
        DeployToK8s --> VerifyChanges["Verify Changes (Logs/UI)"]
        VerifyChanges --> MoreChanges{"More Changes?"}
        MoreChanges -- Yes --> MakeChanges
        MoreChanges -- No --> RunPresubmit["make presubmit"]
        RunPresubmit --> SubmitPR["Submit Pull Request"]
    end
```

Sources: [docs/development.md:100-109](), [docs/development.md:155-162]()

### Code Build Process

The following diagram illustrates how code is compiled and built in Open Match:

```mermaid
graph TD
    subgraph "Code Build Process"
        GoCode["Go Source Code"] --> Protoc["protoc"]
        ProtoFiles["Protocol Buffer Definitions"] --> Protoc
        
        Protoc --> GoProtos["Generated Go Files
        pkg/pb/*.pb.go
        pkg/pb/*.pb.gw.go
        internal/ipb/*.pb.go"]
        
        Protoc --> SwaggerDocs["API Documentation
        api/*.swagger.json"]
        
        GoCode --> GoBuild["go build"]
        GoProtos --> GoBuild
        
        GoBuild --> Binaries["Service Binaries
        frontend
        backend
        query
        synchronizer
        mmf-*"]
        
        Binaries --> DockerBuild["docker build"]
        DockerBuild --> Images["Docker Images
        openmatch-frontend
        openmatch-backend
        openmatch-query
        openmatch-synchronizer
        openmatch-mmf-*"]
    end
```

Sources: [Makefile:190-197](), [Makefile:663-686](), [Makefile:226-267]()

### Continuous Integration

Open Match uses Google Cloud Build for continuous integration. The CI process is defined in `cloudbuild.yaml`.

```mermaid
graph TD
    subgraph "Open Match CI Pipeline"
        PR["Pull Request Created"] --> CloudBuild["Cloud Build Triggered"]
        CloudBuild --> BuildBase["Build open-match-build Image"]
        BuildBase --> Clean["Clean Environment"]
        Clean --> TestMarkdown["Test Markdown"]
        Clean --> CleanDeps["Clean Go Dependencies"]
        CleanDeps --> InitToolchain["Initialize Toolchain"]
        InitToolchain --> CompileProtos["Compile Protos"]
        CompileProtos --> DownloadDeps["Download Go Dependencies"]
        DownloadDeps --> BuildConfig["Build Deployment Configs"]
        DownloadDeps --> TestTerraform["Test Terraform Configuration"]
        BuildConfig --> BuildAssets["Build Assets"]
        BuildAssets --> BuildBinaries["Build Binaries"]
        BuildAssets --> RunTests["Run Tests"]
        BuildAssets --> BuildDockerImages["Build Docker Images"]
        BuildAssets --> Lint["Lint: Format, Vet, Charts"]
        BuildDockerImages --> DeployOpenMatch["Deploy Open Match to Test Cluster"]
        DeployOpenMatch --> RunE2ETests["Run End-to-End Tests"]
        RunE2ETests --> CleanupTest["Delete Test Deployment"]
        RunTests --> DeployArtifacts["Deploy Artifacts"]
        Lint --> DeployArtifacts
        DeployOpenMatch --> DeployArtifacts
    end
```

Sources: [cloudbuild.yaml:46-175]()

## Accessing Logs and APIs

After deploying Open Match, you can access logs and APIs for development and debugging purposes.

### Accessing Logs

```bash
# Replace open-match-frontend with the service name that you want to access
kubectl logs -n open-match svc/open-match-frontend
```

Sources: [docs/development.md:111-116]()

### API References

You can access the Swagger UI for Open Match APIs after deployment:

```bash
make proxy-ui
# Then visit http://localhost:51500
```

Available API documentation endpoints:
- api/frontend.swagger.json
- api/backend.swagger.json
- api/query.swagger.json
- api/evaluator.swagger.json

Sources: [docs/development.md:118-132]()

## Code Organization

Open Match is organized as a collection of Go modules with services that communicate over gRPC.

```mermaid
graph TD
    subgraph "Open Match Code Organization"
        Root["Repository Root"] --> CMD["cmd/"]
        Root --> PKG["pkg/"]
        Root --> Internal["internal/"]
        Root --> Examples["examples/"]
        Root --> Install["install/"]
        Root --> Test["test/"]
        
        CMD --> Frontend["frontend/"]
        CMD --> Backend["backend/"]
        CMD --> Query["query/"]
        CMD --> Synchronizer["synchronizer/"]
        CMD --> SwaggerUI["swaggerui/"]
        
        PKG --> PB["pb/ (Protocol Buffers)"]
        PKG --> MatchFunction["matchfunction/"]
        PKG --> Statestore["statestore/"]
        
        Internal --> App["app/"]
        Internal --> Config["config/"]
        Internal --> Telemetry["telemetry/"]
        Internal --> Rpc["rpc/"]
        Internal --> IPB["ipb/ (Internal Protocol Buffers)"]
        
        Install --> Helm["helm/"]
        Install --> Yaml["yaml/"]
        
        Examples --> Functions["functions/"]
        Examples --> Demo["demo/"]
        
        Test --> E2E["e2e/"]
        Test --> Mmf["matchfunction/"]
        Test --> Evaluator["evaluator/"]
    end
```

Sources: [.gitignore:113-124]()

## Pull Request Process

When submitting code changes to Open Match:

1. Make your changes in a fork or branch
2. Run `make presubmit` to catch common issues
3. Submit a pull request
4. Continuous integration will run against your PR
5. Address any feedback from reviewers

To see build results, you'll need to become a member of [open-match-discuss@googlegroups.com](https://groups.google.com/forum/#!forum/open-match-discuss).

Sources: [docs/development.md:155-162]()

---

