<!-- source: DeepWiki mcp.deepwiki.com · repo argoproj/argo-workflows · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/builder/Dockerfile](.devcontainer/builder/Dockerfile)
- [.devcontainer/builder/devcontainer-lock.json](.devcontainer/builder/devcontainer-lock.json)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/pre-build.sh](.devcontainer/pre-build.sh)
- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/regression.yaml](.github/ISSUE_TEMPLATE/regression.yaml)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.windows](Dockerfile.windows)
- [Makefile](Makefile)
- [community/README.md](community/README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/releasing.md](docs/releasing.md)
- [docs/running-locally.md](docs/running-locally.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [gomod2nix.toml](gomod2nix.toml)
- [hack/cherry-pick.sh](hack/cherry-pick.sh)
- [hack/release-notes.md](hack/release-notes.md)
- [server/auth/webhook/bitbucket.go](server/auth/webhook/bitbucket.go)
- [server/auth/webhook/bitbucketserver.go](server/auth/webhook/bitbucketserver.go)
- [server/auth/webhook/gitlab.go](server/auth/webhook/gitlab.go)

</details>



This guide helps developers build, test, and contribute to the Argo Workflows codebase. It covers the build system, development environment setup, code generation pipeline, and testing infrastructure. This page provides an overview; see child pages for detailed information on specific topics.

For information on contributing PRs and community participation, see [Contributing](#5.7). For hands-on setup instructions, see [Development Environment](#5.2) and [Building from Source](#5.1).

---

## Project Structure Overview

The Argo Workflows repository is organized into several key areas, each serving a specific purpose in the build and runtime system.

```mermaid
graph TB
    subgraph "Source Code"
        cmd["cmd/<br/>workflow-controller/<br/>argo/<br/>argoexec/"]
        pkg["pkg/<br/>Core Libraries"]
        api["api/<br/>Protobuf Definitions"]
        ui_src["ui/<br/>React TypeScript"]
    end
    
    subgraph "Build System"
        Makefile["Makefile<br/>Build Orchestration"]
        Dockerfile["Dockerfile<br/>Multi-stage Builds"]
        go_mod["go.mod<br/>Go Dependencies"]
    end
    
    subgraph "Generated Artifacts"
        dist["dist/<br/>Compiled Binaries"]
        ui_dist["ui/dist/app/<br/>Built UI Assets"]
        manifests["manifests/<br/>K8s YAMLs"]
        swagger["pkg/apiclient/*.swagger.json"]
    end
    
    subgraph "Testing Infrastructure"
        test_e2e["test/e2e/<br/>E2E Test Suites"]
        test_unit["*_test.go<br/>Unit Tests"]
        ci_workflows[".github/workflows/"]
    end
    
    cmd --> dist
    ui_src --> ui_dist
    pkg --> dist
    api --> swagger
    
    Makefile --> dist
    Makefile --> ui_dist
    Makefile --> manifests
    
    Dockerfile --> dist
    
    ci_workflows --> test_e2e
    ci_workflows --> test_unit
```

**Sources:** [Makefile:1-100](), [Dockerfile:1-131](), [go.mod:1-5]()

---

## Build System Architecture

The build system is centered around a comprehensive `Makefile` that orchestrates compilation, code generation, testing, and image building. The build process produces multiple artifacts for different deployment targets.

### Core Build Targets

The following diagram maps `make` targets to their output artifacts and source dependencies:

```mermaid
graph LR
    subgraph "Make Targets"
        make_controller["make dist/workflow-controller"]
        make_cli["make dist/argo"]
        make_argoexec["make dist/argoexec"]
        make_ui["make argo-ui"]
        make_codegen["make codegen"]
    end
    
    subgraph "Binaries"
        controller_bin["dist/workflow-controller"]
        cli_bin["dist/argo"]
        argoexec_bin["dist/argoexec"]
    end
    
    subgraph "UI Artifacts"
        ui_bundle["ui/dist/app/index.html"]
    end
    
    subgraph "Generated Code"
        deepcopy["zz_generated.deepcopy.go"]
        openapi["openapi_generated.go"]
        proto["generated.proto"]
        swagger_files["*.swagger.json"]
    end
    
    subgraph "Source Files"
        controller_src["cmd/workflow-controller/"]
        cli_src["cmd/argo/"]
        argoexec_src["cmd/argoexec/"]
        ui_src["ui/src/"]
        types["pkg/apis/workflow/v1alpha1/"]
    end
    
    make_controller --> controller_bin
    make_cli --> cli_bin
    make_argoexec --> argoexec_bin
    make_ui --> ui_bundle
    make_codegen --> deepcopy
    make_codegen --> openapi
    make_codegen --> proto
    
    controller_src --> controller_bin
    cli_src --> cli_bin
    argoexec_src --> argoexec_bin
    ui_src --> ui_bundle
    types --> deepcopy
    types --> openapi
    types --> proto
```

**Key Makefile Targets:**

| Target | Purpose | Output |
|--------|---------|--------|
| `dist/workflow-controller` | Build workflow controller binary | `dist/workflow-controller` |
| `dist/argo` | Build Argo CLI (includes UI) | `dist/argo` |
| `dist/argoexec` | Build workflow executor binary | `dist/argoexec` |
| `codegen` | Generate code from types | Multiple generated files |
| `test` | Run unit tests | Test reports |
| `start` | Start controller/server locally | Running processes via Tilt |

**Sources:** [Makefile:64-89](), [Makefile:92-96](), [Dockerfile:48-80]()

### Build Metadata Injection

Build metadata is injected at compile time via linker flags (`LDFLAGS`). This allows binaries to report version information:

```mermaid
graph LR
    subgraph "Git Information"
        git_commit["GIT_COMMIT<br/>git rev-parse HEAD"]
        git_tag["GIT_TAG<br/>git describe --tags"]
        git_tree_state["GIT_TREE_STATE<br/>clean/dirty"]
        build_date["BUILD_DATE<br/>ISO 8601 timestamp"]
    end
    
    subgraph "Linker Flags"
        ldflags["LDFLAGS<br/>-X github.com/argoproj/argo-workflows/v4.version=<br/>-X github.com/argoproj/argo-workflows/v4.buildDate=<br/>-X github.com/argoproj/argo-workflows/v4.gitCommit="]
    end
    
    subgraph "Binary Output"
        binary["dist/argo<br/>dist/workflow-controller<br/>dist/argoexec"]
        version_cmd["argo version"]
    end
    
    git_commit --> ldflags
    git_tag --> ldflags
    git_tree_state --> ldflags
    build_date --> ldflags
    
    ldflags --> binary
    binary --> version_cmd
```

**Sources:** [Makefile:33-50](), [Dockerfile:2-4](), [go.mod:1]()

---

## Code Generation Pipeline

Argo Workflows uses extensive code generation to maintain consistency between API definitions, Kubernetes CRDs, OpenAPI schemas, and client SDKs. The `make codegen` target orchestrates this pipeline using tools like `controller-gen`, `openapi-gen`, and `protoc`. For details, see [Code Generation](#5.4).

**Sources:** [Makefile:92-93](), [Makefile:150-160]()

---

## Multi-Stage Docker Builds

The `Dockerfile` uses Docker's multi-stage build feature to create optimized images for different components. This approach allows for efficient layer caching and minimal final image sizes.

### Docker Build Stages

```mermaid
graph TB
    subgraph "Base Images"
        golang_base["golang:1.26.5-alpine3.23<br/>builder stage"]
        node_base["node:20-alpine<br/>argo-ui stage"]
        distroless["gcr.io/distroless/static-debian13<br/>Final runtime"]
    end
    
    subgraph "Build Stages"
        argoexec_build["argoexec-build<br/>FROM builder<br/>make dist/argoexec"]
        controller_build["workflow-controller-build<br/>FROM builder<br/>make dist/workflow-controller"]
        argocli_build["argocli-build<br/>FROM builder<br/>make dist/argo"]
        ui_build["argo-ui<br/>FROM node<br/>yarn build"]
    end
    
    subgraph "Final Images"
        argoexec_image["argoexec<br/>FROM distroless<br/>COPY argoexec"]
        controller_image["workflow-controller<br/>FROM distroless<br/>COPY workflow-controller"]
        argocli_image["argocli<br/>FROM distroless<br/>COPY argo"]
        crd_installer["argo-workflows-crdinstaller<br/>FROM kubectl<br/>COPY manifests"]
    end
    
    golang_base --> argoexec_build
    golang_base --> controller_build
    golang_base --> argocli_build
    node_base --> ui_build
    
    argoexec_build --> argoexec_image
    controller_build --> controller_image
    argocli_build --> argocli_image
    ui_build --> argocli_build
    
    distroless --> argoexec_image
    distroless --> controller_image
    distroless --> argocli_image
```

**Build Arguments:**

The Dockerfile accepts build arguments for version metadata:

- `GIT_COMMIT`: Git commit hash [Dockerfile:2]()
- `GIT_TAG`: Git tag [Dockerfile:3]()
- `GIT_TREE_STATE`: Git tree state [Dockerfile:4]()

**Sources:** [Dockerfile:1-155](), [go.mod:3]()

---

## Testing Infrastructure

Argo Workflows has a comprehensive testing strategy spanning unit tests and E2E tests. The project uses `gotestsum` for running tests and generating reports. For details, see [Testing Framework](#5.3).

**Sources:** [Makefile:78-87](), [Makefile:88-90]()

---

## Development Environment

Local development is facilitated through several methods, primarily leveraging `Tilt` for rapid iteration.

### Local Development Workflow

```mermaid
graph TB
    subgraph "Local Processes"
        controller_local["workflow-controller<br/>dist/workflow-controller"]
        server_local["argo-server<br/>dist/argo server"]
    end
    
    subgraph "Kubernetes Cluster"
        k3s_local["K3S cluster<br/>k3d-default"]
        workflow_pods["Workflow pods"]
    end
    
    controller_local --> k3s_local
    server_local --> k3s_local
    k3s_local --> workflow_pods
```

**Development Options:**
1. **Dev Container:** Prebuilt images containing all tools for `amd64` and `arm64` [docs/running-locally.md:15-22]().
2. **Tilt:** Orchestrates building images and running them in-cluster with hot-reload [docs/running-locally.md:70-84]().
3. **K3D:** Fast local Kubernetes cluster setup via `make k3d-up` [docs/running-locally.md:51-59]().

**Sources:** [Makefile:56](), [docs/running-locally.md:3-10](), [.devcontainer/devcontainer.json:1-8]()

---

## Summary

This developer guide provides an overview of the Argo Workflows development infrastructure:

- **Build System:** Comprehensive Makefile orchestrating compilation and image building [Makefile:1-100]().
- **Docker:** Multi-stage Dockerfile for optimized images, including a new CRD installer stage [Dockerfile:1-155]().
- **Environment:** Automated setup via Dev Containers and K3D [docs/running-locally.md:1-60]().
- **Dependencies:** Managed via `go.mod` and `gomod2nix.toml` for Nix environments [go.mod:1-100](), [gomod2nix.toml:1-50]().

For detailed information on specific topics, see the child pages:
- [Building from Source](#5.1)
- [Development Environment](#5.2)
- [Testing Framework](#5.3)
- [Code Generation](#5.4)
- [UI Development](#5.5)
- [Extending Argo Workflows](#5.6)
- [Contributing](#5.7)

---

