<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 8 Dependencies and Tooling · fetched 2026-11-19 -->

# Dependencies and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [vendor/cloud.google.com/go/internal/version/version.go](vendor/cloud.google.com/go/internal/version/version.go)
- [vendor/cloud.google.com/go/storage/bucket.go](vendor/cloud.google.com/go/storage/bucket.go)
- [vendor/github.com/go-viper/mapstructure/v2/.editorconfig](vendor/github.com/go-viper/mapstructure/v2/.editorconfig)
- [vendor/github.com/go-viper/mapstructure/v2/.golangci.yaml](vendor/github.com/go-viper/mapstructure/v2/.golangci.yaml)
- [vendor/github.com/go-viper/mapstructure/v2/README.md](vendor/github.com/go-viper/mapstructure/v2/README.md)
- [vendor/github.com/go-viper/mapstructure/v2/decode_hooks.go](vendor/github.com/go-viper/mapstructure/v2/decode_hooks.go)
- [vendor/github.com/go-viper/mapstructure/v2/errors.go](vendor/github.com/go-viper/mapstructure/v2/errors.go)
- [vendor/github.com/go-viper/mapstructure/v2/flake.lock](vendor/github.com/go-viper/mapstructure/v2/flake.lock)
- [vendor/github.com/go-viper/mapstructure/v2/flake.nix](vendor/github.com/go-viper/mapstructure/v2/flake.nix)
- [vendor/github.com/go-viper/mapstructure/v2/mapstructure.go](vendor/github.com/go-viper/mapstructure/v2/mapstructure.go)
- [vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-api.json](vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-api.json)
- [vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-gen.go](vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-gen.go)
- [vendor/google.golang.org/api/internal/version.go](vendor/google.golang.org/api/internal/version.go)
- [vendor/google.golang.org/api/option/option.go](vendor/google.golang.org/api/option/option.go)
- [vendor/google.golang.org/api/run/v1/run-api.json](vendor/google.golang.org/api/run/v1/run-api.json)
- [vendor/google.golang.org/api/run/v1/run-gen.go](vendor/google.golang.org/api/run/v1/run-gen.go)
- [vendor/google.golang.org/api/storage/v1/storage-gen.go](vendor/google.golang.org/api/storage/v1/storage-gen.go)
- [vendor/modules.txt](vendor/modules.txt)

</details>



## Purpose and Scope

This document describes Skaffold's external dependencies, Go module management strategy, and integration with external tooling and APIs. It covers dependency versioning, vendoring approach, and the major categories of third-party libraries used throughout the codebase.

For information about building Skaffold from source, see [Building Skaffold](#7.1). For details on the testing framework, see [Testing Framework](#7.2).

---

## Go Modules and Dependency Management

### Module Configuration

Skaffold uses Go modules for dependency management, with the module path `github.com/GoogleContainerTools/skaffold/v2`. The project requires Go 1.25.4 as specified in [go.mod:3]().

**Sources**: [go.mod:1-3]()

### Replace Directives

The project employs several `replace` directives in `go.mod` to manage specific dependency versions and compatibility issues:

| Package | Replacement | Reason |
|---------|-------------|---------|
| `github.com/karrick/godirwalk` | Excluded v1.17.0 | Broken on Windows ([go.mod:5-6]()) |
| `github.com/buildpacks/lifecycle` | v0.20.5 | v0.20.6 broken on Windows ([go.mod:12-13]()) |
| `github.com/dprotaso/go-yit` | Specific commit | Ko dependency compatibility ([go.mod:16]()) |
| `k8s.io/apimachinery` | v0.33.4 | Ko API compatibility ([go.mod:21]()) |
| `k8s.io/api` | v0.33.4 | Kubernetes version alignment ([go.mod:23]()) |
| `k8s.io/client-go` | v0.33.4 | Kubernetes version alignment ([go.mod:25]()) |
| `k8s.io/kubectl` | v0.33.4 | Kubernetes version alignment ([go.mod:27]()) |

These replacements ensure cross-platform compatibility and maintain consistent versions across related packages, particularly for Ko and Kubernetes dependencies.

**Sources**: [go.mod:5-29]()

### Vendoring Strategy

Skaffold vendors all dependencies in the `vendor/` directory. The [vendor/modules.txt:1-377]() file tracks all vendored modules with their versions and Go version requirements. This approach:

- Ensures reproducible builds across environments
- Provides offline build capability
- Makes dependency versions explicit in the repository
- Simplifies audit and security scanning

The vendored dependencies total over 300 packages, as evidenced by the extensive module list in [vendor/modules.txt]().

**Sources**: [vendor/modules.txt:1-377]()

---

## Major Dependency Categories

```mermaid
graph TB
    Skaffold["Skaffold Core"]
    
    subgraph "Google Cloud Platform"
        GCB["cloud.google.com/go/cloudbuild<br/>v1.23.1"]
        GCS["cloud.google.com/go/storage<br/>v1.57.1"]
        GCM["cloud.google.com/go/monitoring<br/>v1.24.3"]
        GCP["cloud.google.com/go/profiler<br/>v0.4.3"]
        GAPI["google.golang.org/api<br/>v0.255.0"]
    end
    
    subgraph "Kubernetes Ecosystem"
        K8sAPI["k8s.io/api<br/>v0.34.1"]
        K8sClient["k8s.io/client-go<br/>v1.5.2"]
        K8sApimachinery["k8s.io/apimachinery<br/>v0.34.1"]
        Kubectl["k8s.io/kubectl<br/>v0.34.1"]
        Kustomize["sigs.k8s.io/kustomize/api<br/>v0.21.0"]
    end
    
    subgraph "Container/Docker"
        Docker["github.com/docker/docker<br/>v28.5.2+incompatible"]
        DockerCLI["github.com/docker/cli<br/>v28.5.2+incompatible"]
        Containerd["github.com/containerd/containerd<br/>v1.7.29"]
        GoContainerRegistry["github.com/google/go-containerregistry<br/>v0.20.6"]
        DistRef["github.com/distribution/reference<br/>v0.6.0"]
    end
    
    subgraph "Build Systems"
        Buildpacks["github.com/buildpacks/pack<br/>v0.38.2"]
        Lifecycle["github.com/buildpacks/lifecycle<br/>v0.20.14"]
        Ko["github.com/google/ko<br/>v0.18.0"]
        Buildkit["github.com/moby/buildkit<br/>v0.25.2"]
    end
    
    subgraph "CLI & Configuration"
        Cobra["github.com/spf13/cobra<br/>v1.10.1"]
        Pflag["github.com/spf13/pflag<br/>v1.0.10"]
        YAMLv2["gopkg.in/yaml.v2<br/>v2.4.0"]
        YAMLv3["gopkg.in/yaml.v3<br/>v3.0.1"]
        Mapstructure["github.com/go-viper/mapstructure/v2<br/>v2.4.0"]
    end
    
    subgraph "Observability"
        OTel["go.opentelemetry.io/otel<br/>v1.38.0"]
        OTelMetric["go.opentelemetry.io/otel/metric<br/>v1.38.0"]
        GCPExporter["GoogleCloudPlatform/opentelemetry-operations-go"]
        Logrus["github.com/sirupsen/logrus<br/>v1.9.3"]
    end
    
    Skaffold --> GCB
    Skaffold --> GCS
    Skaffold --> GCM
    Skaffold --> GCP
    Skaffold --> GAPI
    
    Skaffold --> K8sAPI
    Skaffold --> K8sClient
    Skaffold --> K8sApimachinery
    Skaffold --> Kubectl
    Skaffold --> Kustomize
    
    Skaffold --> Docker
    Skaffold --> DockerCLI
    Skaffold --> Containerd
    Skaffold --> GoContainerRegistry
    
    Skaffold --> Buildpacks
    Skaffold --> Lifecycle
    Skaffold --> Ko
    Skaffold --> Buildkit
    
    Skaffold --> Cobra
    Skaffold --> YAMLv3
    Skaffold --> Mapstructure
    
    Skaffold --> OTel
    Skaffold --> GCPExporter
    Skaffold --> Logrus
```

**Dependency Category Overview**

**Sources**: [go.mod:31-130](), [vendor/modules.txt:1-377]()

### Google Cloud Platform Dependencies

Skaffold integrates deeply with Google Cloud Platform services through official Go client libraries:

#### Cloud Build Integration
- **Package**: `cloud.google.com/go/cloudbuild` v1.23.1
- **Purpose**: Enables remote builds on Google Cloud Build (GCB)
- **API Version**: v2 client ([vendor/modules.txt:46-50]())
- **Key Components**: BuildServiceClient for triggering and monitoring cloud builds

#### Cloud Storage Integration
- **Package**: `cloud.google.com/go/storage` v1.57.1
- **Purpose**: Artifact storage and retrieval for build contexts and results
- **Features**: Bucket operations, object streaming, ACL management ([vendor/cloud.google.com/go/storage/bucket.go:1-93]())

#### Monitoring and Profiling
- **Monitoring**: `cloud.google.com/go/monitoring` v1.24.3 for metrics collection
- **Profiling**: `cloud.google.com/go/profiler` v0.4.3 for production profiling
- **OpenTelemetry**: `github.com/GoogleCloudPlatform/opentelemetry-operations-go` for trace/metric export

#### Google API Client
- **Package**: `google.golang.org/api` v0.255.0
- **Version**: [vendor/google.golang.org/api/internal/version.go:8]()
- **Services Used**:
  - Cloud Run API ([vendor/google.golang.org/api/run/v1/run-gen.go:1-128]())
  - Cloud Build API ([vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-gen.go:1-130]())
  - Cloud Storage JSON API ([vendor/google.golang.org/api/storage/v1/storage-gen.go:1-106]())

**Sources**: [go.mod:33-36](), [go.mod:39-40](), [go.mod:114](), [vendor/modules.txt:13-93]()

### Kubernetes Client Libraries

The project maintains synchronized versions of core Kubernetes libraries:

```mermaid
graph LR
    subgraph "Kubernetes v0.34.1/v0.33.4"
        API["k8s.io/api<br/>Resource definitions"]
        Apimachinery["k8s.io/apimachinery<br/>Meta types, runtime"]
        ClientGo["k8s.io/client-go<br/>Kubernetes client"]
        Kubectl["k8s.io/kubectl<br/>CLI utilities"]
    end
    
    subgraph "Kustomize"
        KustomizeAPI["sigs.k8s.io/kustomize/api<br/>v0.21.0"]
        KustomizeKyaml["sigs.k8s.io/kustomize/kyaml<br/>v0.21.0"]
    end
    
    subgraph "CLI Utils"
        CLIUtils["sigs.k8s.io/cli-utils<br/>v0.37.2"]
    end
    
    API --> Apimachinery
    ClientGo --> Apimachinery
    ClientGo --> API
    Kubectl --> ClientGo
    
    KustomizeAPI --> KustomizeKyaml
```

**Version Alignment**:
- Core libraries pinned to v0.33.4 via replace directives ([go.mod:21-27]())
- API and client-go use v0.34.1 as direct dependencies ([go.mod:121-123]())
- This alignment ensures API compatibility across the Kubernetes ecosystem

**Key Clients**:
- `k8s.io/client-go`: Primary Kubernetes API client for cluster operations
- `k8s.io/kubectl`: Provides `kubectl apply`, manifest diffing, and resource management
- `sigs.k8s.io/kustomize`: Kustomize deployer implementation

**Sources**: [go.mod:21-27](), [go.mod:121-128](), [vendor/modules.txt:1191-1254]()

### Container and Image Management

Skaffold relies on multiple container ecosystem libraries:

#### Docker Integration
- **docker/docker** v28.5.2: Docker Engine API client
- **docker/cli** v28.5.2: Docker CLI libraries for compose file parsing, config management
- **docker/go-connections**: Network connection utilities
- **containerd/containerd** v1.7.29: Low-level container runtime integration

#### Image Registry Operations
- **google/go-containerregistry** v0.20.6: Primary library for OCI image operations
  - Image pulling, pushing, and manipulation
  - Registry authentication
  - Layer-level access
- **distribution/reference** v0.6.0: Docker image reference parsing and validation

#### OCI Standards
- **opencontainers/image-spec** v1.1.1: OCI image format specifications
- **opencontainers/go-digest** v1.0.0: Content-addressable digests

**Sources**: [go.mod:50-54](), [go.mod:64](), [go.mod:82-83](), [vendor/modules.txt:459-558]()

### Build System Dependencies

```mermaid
graph TB
    subgraph "Cloud Native Buildpacks"
        Pack["github.com/buildpacks/pack<br/>v0.38.2<br/>BuildPack orchestration"]
        Lifecycle["github.com/buildpacks/lifecycle<br/>v0.20.5 (pinned)<br/>Build execution"]
        Imgutil["github.com/buildpacks/imgutil<br/>Image utilities"]
    end
    
    subgraph "Go Builds"
        Ko["github.com/google/ko<br/>v0.18.0<br/>Go container builder"]
    end
    
    subgraph "Container Build"
        Buildkit["github.com/moby/buildkit<br/>v0.25.2<br/>Dockerfile execution"]
    end
    
    subgraph "Java Builds"
        Jib["Referenced via Pack<br/>Jib integration"]
    end
    
    Pack --> Lifecycle
    Pack --> Imgutil
    Lifecycle --> Imgutil
```

**Cloud Native Buildpacks**:
- **buildpacks/pack** v0.38.2: High-level buildpack API ([vendor/modules.txt:386-416]())
- **buildpacks/lifecycle** v0.20.5: Build/export/rebase operations (pinned for Windows compatibility)
- **buildpacks/imgutil**: Image layer manipulation

**Ko Builder**:
- **google/ko** v0.18.0: Optimized Go application containerization
- Pinned dependencies: `go-yit`, `k8s.io/apimachinery` for API compatibility ([go.mod:15-21]())

**BuildKit**:
- **moby/buildkit** v0.25.2: Advanced Dockerfile builder with caching and parallelization

**Sources**: [go.mod:46-48](), [go.mod:66](), [go.mod:79](), [vendor/modules.txt:355-416]()

### CLI and Configuration Libraries

#### Command Line Interface
- **spf13/cobra** v1.10.1: CLI command framework ([vendor/modules.txt:1033-1035]())
  - Powers `skaffold dev`, `skaffold run`, `skaffold build`, etc.
  - Subcommand architecture and help generation
- **spf13/pflag** v1.0.10: POSIX/GNU-style flag parsing ([vendor/modules.txt:1037]())
- **AlecAivazis/survey/v2** v2.3.7: Interactive terminal prompts

#### Configuration Processing
- **go-viper/mapstructure/v2**: Decodes `map[string]interface{}` to Go structs
  - Used for YAML configuration unmarshaling
  - Provides decode hooks for type conversions ([vendor/github.com/go-viper/mapstructure/v2/decode_hooks.go:1-62]())
  - Custom error handling ([vendor/github.com/go-viper/mapstructure/v2/errors.go:1-50]())

#### YAML Processing
- **gopkg.in/yaml.v2** v2.4.0: YAML v2 parser
- **gopkg.in/yaml.v3** v3.0.1: YAML v3 parser (primary)
- **sigs.k8s.io/yaml** v1.6.0: Kubernetes-compatible YAML library

#### File Operations
- **spf13/afero** v1.15.0: Filesystem abstraction (enables testing)
- **karrick/godirwalk** v1.16.2: Fast directory traversal (v1.17.0 excluded for Windows)

**Sources**: [go.mod:38](), [go.mod:91-93](), [go.mod:119-120](), [vendor/modules.txt:103-107]()

### Observability and Instrumentation

#### OpenTelemetry
- **go.opentelemetry.io/otel** v1.38.0: Tracing and metrics SDK
- **go.opentelemetry.io/otel/metric** v1.38.0: Metrics API
- **go.opentelemetry.io/otel/trace** v1.38.0: Tracing API
- **go.opentelemetry.io/otel/sdk** v1.38.0: SDK implementation

#### Exporters
- **GoogleCloudPlatform/opentelemetry-operations-go/exporter/metric** v0.54.0
- **GoogleCloudPlatform/opentelemetry-operations-go/exporter/trace** v1.30.0
- **go.opentelemetry.io/otel/exporters/jaeger** v1.17.0: Jaeger trace export
- **go.opentelemetry.io/otel/exporters/stdout**: Console exporters for debugging

#### Logging
- **sirupsen/logrus** v1.9.3: Structured logging library
- **golang/glog** v1.2.5: Google logging library

**Sources**: [go.mod:100-107](), [vendor/modules.txt:1128-1176]()

---

## Version Constraints and Compatibility

### Platform-Specific Constraints

Several dependencies are excluded or pinned to specific versions for cross-platform compatibility:

```mermaid
graph TD
    A["Platform Issues"]
    
    A --> B["Windows Compatibility"]
    A --> C["Ko Dependencies"]
    A --> D["Kubernetes Alignment"]
    
    B --> B1["godirwalk v1.17.0<br/>EXCLUDED"]
    B --> B2["buildpacks/lifecycle<br/>v0.20.5 (not v0.20.6)"]
    
    C --> C1["go-yit<br/>Specific commit"]
    C --> C2["k8s.io/apimachinery<br/>v0.33.4"]
    
    D --> D1["k8s.io/api<br/>v0.33.4"]
    D --> D2["k8s.io/client-go<br/>v0.33.4"]
    D --> D3["k8s.io/kubectl<br/>v0.33.4"]
```

**Windows Issues**:
- `github.com/karrick/godirwalk` v1.17.0 is broken on Windows ([go.mod:5-6]())
- `github.com/buildpacks/lifecycle` v0.20.6 has Windows-specific bugs ([go.mod:12-13]())

**Ko Compatibility**:
- Ko depends on specific `go-yit` commit for YAML v3 compatibility ([go.mod:15-16]())
- Newer versions use YAML v4 which breaks compilation
- Kubernetes libraries pinned to v0.33.4 to match Ko's API expectations ([go.mod:18-29]())

**Sources**: [go.mod:5-29]()

### Security and Dependency Updates

The project uses replace directives to enforce security patches:

- **alessio/shellescape** → v1.4.2: Security fix
- **imdario/mergo** → v0.3.16: Merge functionality improvements

**Sources**: [go.mod:8-10]()

---

## Key External Tool Integrations

### Authentication and Credentials

#### OAuth2 and Google Auth
- **golang.org/x/oauth2** v0.33.0: OAuth2 client implementation
- **cloud.google.com/go/auth** v0.17.0: New Google auth library
- **cloud.google.com/go/auth/oauth2adapt** v0.2.8: OAuth2 adapter

#### Cloud Provider Credentials
- **AWS SDK**: 
  - `aws/aws-sdk-go-v2` v1.39.2
  - `awslabs/amazon-ecr-credential-helper` v0.10.1
- **Azure**:
  - `Azure/go-autorest/autorest/azure/auth` v0.5.13
  - `chrismellard/docker-credential-acr-env`

**Sources**: [go.mod:109](), [vendor/modules.txt:23-45](), [vendor/modules.txt:229-267]()

### gRPC and Protocol Buffers

- **google.golang.org/grpc** v1.76.0: gRPC framework
- **google.golang.org/protobuf** v1.36.10: Protocol Buffers v2
- **grpc-ecosystem/grpc-gateway/v2** v2.27.3: gRPC-HTTP gateway
- **cncf/xds/go**: Envoy xDS protocol support

**Sources**: [go.mod:117-118](), [vendor/modules.txt:449-458]()

### Testing Dependencies

- **stretchr/testify** v1.11.1: Testing assertions and mocks
- **google/go-cmp** v0.7.0: Deep comparison for tests
- **onsi/ginkgo** v1.16.5: BDD testing framework (transitive)

**Sources**: [go.mod:94](), [go.mod:63]()

---

## Dependency Graph: API Integration Points

```mermaid
graph TB
    subgraph "Skaffold Core"
        BuildPipeline["Build Pipeline"]
        DeployPipeline["Deploy Pipeline"]
        StatusMonitor["Status Monitor"]
    end
    
    subgraph "GCP API Clients"
        GCBClient["cloudbuild.BuildServiceClient"]
        GCSClient["storage.Client"]
        MonitoringClient["monitoring.MetricServiceClient"]
    end
    
    subgraph "Kubernetes API Clients"
        K8sClientset["kubernetes.Clientset"]
        DynamicClient["dynamic.Interface"]
        KubectlApply["kubectl apply implementation"]
    end
    
    subgraph "Container Registry APIs"
        RegistryClient["containerregistry.Registry"]
        DockerClient["docker.Client"]
        CredHelper["credHelper implementations"]
    end
    
    subgraph "Build Tool APIs"
        PackClient["pack.Client"]
        KoPublish["ko.Publish"]
        BuildkitClient["buildkit.Client"]
    end
    
    BuildPipeline --> GCBClient
    BuildPipeline --> PackClient
    BuildPipeline --> KoPublish
    BuildPipeline --> BuildkitClient
    BuildPipeline --> DockerClient
    
    BuildPipeline --> RegistryClient
    RegistryClient --> CredHelper
    
    DeployPipeline --> K8sClientset
    DeployPipeline --> DynamicClient
    DeployPipeline --> KubectlApply
    
    StatusMonitor --> K8sClientset
    
    BuildPipeline --> GCSClient
    
    MonitoringClient -.->|metrics| BuildPipeline
    MonitoringClient -.->|metrics| DeployPipeline
```

**Integration Patterns**:
1. **GCP Builders** use `cloudbuild.BuildServiceClient` to trigger remote builds
2. **Local Builders** use `docker.Client` for Docker daemon operations
3. **All Builders** push images via `containerregistry.Registry` with credential helpers
4. **Deployers** use `kubernetes.Clientset` for resource creation/updates
5. **Status Monitoring** queries Kubernetes API for pod/deployment health

**Sources**: [vendor/google.golang.org/api/cloudbuild/v1/cloudbuild-gen.go:106-127](), [vendor/google.golang.org/api/option/option.go:1-24](), [vendor/cloud.google.com/go/storage/bucket.go:40-79]()

---

## Summary

Skaffold's dependency management strategy balances several concerns:

1. **Stability**: Pinned versions and replace directives ensure reproducible builds
2. **Compatibility**: Kubernetes library alignment and platform-specific exclusions
3. **Integration**: Direct use of official GCP, Kubernetes, and Docker client libraries
4. **Vendoring**: All dependencies vendored for offline builds and audit trails
5. **Ecosystem Participation**: Support for multiple build tools (buildpacks, Ko, Jib, Bazel)

The project maintains ~300 direct and transitive dependencies, with careful version management to support cross-platform operation (Linux, macOS, Windows) and integration with major cloud platforms (GCP, AWS, Azure).

**Sources**: [go.mod:1-377](), [vendor/modules.txt:1-377]()