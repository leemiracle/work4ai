<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 7 Project Development · fetched 2026-11-19 -->

# Project Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/integration-linux.yml](.github/workflows/integration-linux.yml)
- [.github/workflows/linters-checks.yml](.github/workflows/linters-checks.yml)
- [.github/workflows/scorecards.yml](.github/workflows/scorecards.yml)
- [.github/workflows/unit-tests-darwin.yml](.github/workflows/unit-tests-darwin.yml)
- [.github/workflows/unit-tests-linux.yml](.github/workflows/unit-tests-linux.yml)
- [.github/workflows/unit-tests-windows.yml](.github/workflows/unit-tests-windows.yml)
- [.github/workflows/verify-examples.yml](.github/workflows/verify-examples.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [Makefile.diag](Makefile.diag)
- [deploy/cloudbuild-release-lts.yaml](deploy/cloudbuild-release-lts.yaml)
- [deploy/cloudbuild-release.yaml](deploy/cloudbuild-release.yaml)
- [deploy/cloudbuild.yaml](deploy/cloudbuild.yaml)
- [deploy/cross/Dockerfile](deploy/cross/Dockerfile)
- [deploy/setup-secret.sh](deploy/setup-secret.sh)
- [deploy/skaffold/Dockerfile](deploy/skaffold/Dockerfile)
- [deploy/skaffold/Dockerfile.deps](deploy/skaffold/Dockerfile.deps)
- [deploy/skaffold/Dockerfile.lts](deploy/skaffold/Dockerfile.lts)
- [deploy/skaffold/Dockerfile.skaffold](deploy/skaffold/Dockerfile.skaffold)
- [deploy/webhook/Dockerfile](deploy/webhook/Dockerfile)
- [hack/build.bat](hack/build.bat)
- [hack/checks.sh](hack/checks.sh)
- [hack/gotest.sh](hack/gotest.sh)
- [hack/skaffold-deps-sha1.sh](hack/skaffold-deps-sha1.sh)
- [hack/tests/main.go](hack/tests/main.go)
- [pkg/diag/version/version.go](pkg/diag/version/version.go)
- [pkg/diag/version/version_test.go](pkg/diag/version/version_test.go)

</details>



This page documents the Skaffold project's development infrastructure, including the build system, testing framework, and CI/CD pipeline. This is targeted at developers contributing to Skaffold itself.

## Development Environment

Contributing to Skaffold requires the following tools:

| Tool | Version | Purpose |
|------|---------|---------|
| `go` | >= 1.25.4 | Compilation and testing |
| `git` | Latest | Source control |
| `make` | Latest | Build orchestration |
| `docker` | Latest | Container builds and integration tests |

The build process uses Go modules (`vendor` mode) and requires CGO for certain builds. Platform-specific build tags are applied automatically based on `GOOS`.

Sources: [DEVELOPMENT.md:7-15](), [Makefile:14-17](), [.github/workflows/integration-linux.yml:36-39]()
</thinking>

## Repository Setup

Fork and clone the repository:

```shell
git clone git@github.com:${YOUR_GITHUB_USERNAME}/skaffold.git
cd skaffold
git remote add upstream git@github.com:GoogleContainerTools/skaffold.git
git remote set-url --push upstream no_push
```

Sources: [DEVELOPMENT.md:33-47]()

## Getting Started

Setting up your local development environment involves:

1. Create a GitHub account and fork the Skaffold repository
2. Set up SSH access to GitHub
3. Clone your fork and set up the upstream remote:

```shell
git clone git@github.com:${YOUR_GITHUB_USERNAME}/skaffold.git
cd skaffold
git remote add upstream git@github.com:GoogleContainerTools/skaffold.git
git remote set-url --push upstream no_push
```

Sources: [DEVELOPMENT.md:16-47]()

## Build System

### Build Architecture

The Skaffold build system centers on the `Makefile`, which orchestrates compilation, cross-platform builds, and release processes.

**Build System Component Diagram**

```mermaid
graph TB
    Makefile["Makefile<br/>Build orchestration"]
    
    subgraph "Build Targets"
        LocalBuild["$(BUILD_DIR)/$(PROJECT)<br/>Local binary"]
        CrossBuild["$(BUILD_DIR)/$(PROJECT)-PLATFORM<br/>Cross-compiled binaries"]
        Install["install<br/>Copy to $GOBIN"]
    end
    
    subgraph "Build Inputs"
        GoFiles["$(GO_FILES)<br/>Source .go files"]
        EmbeddedFiles["$(EMBEDDED_FILES_CHECK)<br/>fs/assets/check.txt"]
        BuildDir["$(BUILD_DIR)<br/>./out directory"]
    end
    
    subgraph "Build Configuration"
        LDFlags["GO_LDFLAGS<br/>Version, commit, date"]
        BuildTags["GO_BUILD_TAGS<br/>Platform-specific tags"]
        CGOEnabled["CGO_ENABLED=1<br/>Native extensions"]
    end
    
    Makefile --> LocalBuild
    Makefile --> CrossBuild
    Makefile --> Install
    
    GoFiles --> LocalBuild
    EmbeddedFiles --> LocalBuild
    BuildDir --> LocalBuild
    
    LDFlags --> LocalBuild
    BuildTags --> LocalBuild
    CGOEnabled --> LocalBuild
    
    GoFiles --> CrossBuild
    EmbeddedFiles --> CrossBuild
    BuildDir --> CrossBuild
```

Sources: [Makefile:14-103]()

### Build Targets

| Target | Command | Output | Purpose |
|--------|---------|--------|---------|
| Default | `make` | `./out/skaffold` | Build for local `GOOS`/`GOARCH` |
| Install | `make install` | `$GOBIN/skaffold` | Build and install to Go bin |
| Cross-compile | `make cross` | `./out/skaffold-*` | Build for all `SUPPORTED_PLATFORMS` |
| Clean | `make clean` | - | Remove `BUILD_DIR` and generated files |

The default build target is defined at [Makefile:76-83](). It compiles `BUILD_PACKAGE` (set to `github.com/GoogleContainerTools/skaffold/v2/cmd/skaffold`) with debugging symbols and platform-specific build tags.

Sources: [Makefile:38](), [Makefile:76-89](), [Makefile:91-103]()

### Build Configuration

**Version Information Injection**

The build embeds version metadata via Go linker flags:

```makefile
GO_LDFLAGS = -X $(VERSION_PACKAGE).version=$(VERSION)
GO_LDFLAGS += -X $(VERSION_PACKAGE).buildDate=$(BUILD_DATE)
GO_LDFLAGS += -X $(VERSION_PACKAGE).gitCommit=$(COMMIT)
GO_LDFLAGS += -s -w
```

- `VERSION_PACKAGE`: `github.com/GoogleContainerTools/skaffold/v2/pkg/skaffold/version`
- `VERSION`: Derived from `git describe --always --tags --dirty`
- `BUILD_DATE`: RFC3339 timestamp
- `COMMIT`: Current Git commit SHA

Sources: [Makefile:43-60]()

**Platform-Specific Build Tags**

Different platforms require different build tags:

| Platform | Tags | Link Flags |
|----------|------|------------|
| `linux` | `timetzdata osusergo netgo static_build release` | `-static` |
| `windows` | `timetzdata release` | - |
| `darwin` | `timetzdata release` | - |

The base tag `timetzdata` embeds timezone data directly into the binary, eliminating runtime dependencies on system timezone databases.

Sources: [Makefile:62-69](), [Makefile:77-78]()

### Cross-Platform Compilation

Cross-compilation targets are defined by `SUPPORTED_PLATFORMS`:

```makefile
SUPPORTED_PLATFORMS = linux-amd64 darwin-amd64 windows-amd64.exe linux-arm64 darwin-arm64
```

The `make cross` target builds all platforms in parallel and generates SHA256 checksums for each binary.

**Cross-Compilation Build Flow**

```mermaid
graph LR
    Cross["make cross"] --> ParsePlatform["Parse PLATFORM<br/>Extract os/arch"]
    ParsePlatform --> SetEnv["Set GOOS/GOARCH<br/>CGO_ENABLED=1"]
    SetEnv --> Build["go build<br/>-tags -ldflags"]
    Build --> Checksum["shasum -a 256<br/>Generate .sha256"]
    Checksum --> Output["$(BUILD_DIR)/skaffold-PLATFORM"]
```

Sources: [Makefile:37](), [Makefile:93-103]()

### Embedded Assets

Certain files must be embedded in the binary before compilation:

- **Schema files**: JSON schemas from `docs-v*/content/en/schemas/*`
- **License check file**: `fs/assets/check.txt`

The `$(EMBEDDED_FILES_CHECK)` target triggers asset generation:

```makefile
$(EMBEDDED_FILES_CHECK): go.mod docs-v1/content/en/schemas/* docs-v2/content/en/schemas/*
	hack/generate-embedded-files.sh
```

This dependency ensures schema changes are embedded before compilation. Set `LOCAL=true` to skip this check during local development.

Sources: [Makefile:71-73](), [Makefile:354-355]()

## Testing Framework

### Test Execution Architecture

Skaffold's test infrastructure uses a custom test harness that wraps Go's testing framework with enhanced output formatting and failure tracking.

**Test Execution Flow**

```mermaid
graph TB
    MakeTarget["make test/unit-tests/integration"] --> GoTestScript["./hack/gotest.sh"]
    GoTestScript --> MainGo["hack/tests/main.go"]
    
    MainGo --> GoTestJSON["go test -json"]
    
    subgraph "Test Harness Processing"
        GoTestJSON --> ParseJSON["Parse JSON output<br/>LogLine structs"]
        ParseJSON --> TrackFailures["Track failed tests<br/>failedTests map"]
        ParseJSON --> CollectLogs["Collect test logs<br/>allLogs slice"]
        TrackFailures --> PrintRealtime["Print failures in RED"]
        CollectLogs --> RecapFailures["Recap failures at end"]
        CollectLogs --> TopSlowest["List 20 slowest tests"]
    end
    
    RecapFailures --> ExitCode["Exit with test result"]
```

Sources: [hack/gotest.sh:1-27](), [hack/tests/main.go:1-188]()

### Unit Tests

**Test Packages**

Unit tests cover the following packages:

```makefile
SKAFFOLD_TEST_PACKAGES = ./pkg/skaffold/... ./cmd/... ./hack/... ./pkg/webhook/...
```

**Test Execution Targets**

| Target | Command | Options |
|--------|---------|---------|
| `test` | `make test` | Runs unit tests, checks, and linters |
| `unit-tests` | `make unit-tests` | Runs only unit tests with race detection |
| `quicktest` | `make quicktest` | Fast unit tests (short mode, 60s timeout) |
| `coverage` | `make coverage` | Unit tests with coverage reporting to Codecov |

All unit test targets use `-race` flag to detect race conditions and `-short` to skip long-running tests.

**Test Execution Example**

```shell
# Unit tests with race detection and 90s timeout
./hack/gotest.sh -count=1 -race -short -timeout=90s $(SKAFFOLD_TEST_PACKAGES)
```

Sources: [Makefile:40](), [Makefile:112-126](), [Makefile:136-138]()

### Integration Tests

Integration tests validate Skaffold against real Kubernetes clusters and container registries. They require external dependencies like Docker, kubectl, and Kubernetes clusters.

**Integration Test Environments**

| Target | Environment | Description |
|--------|-------------|-------------|
| `integration` | Local cluster | Requires local setup (Minikube/Docker) |
| `integration-in-kind` | Kind cluster | Runs in Kind (Kubernetes in Docker) |
| `integration-in-k3d` | K3d cluster | Runs in K3d (lightweight Kubernetes) |
| `integration-in-docker` | Docker container | Fully containerized test environment |

**Integration Test Execution Flow**

```mermaid
graph TB
    IntegrationTarget["make integration-in-kind/k3d"] --> BuildImage["docker build<br/>skaffold-builder"]
    
    BuildImage --> StartCluster["Create cluster<br/>kind create cluster"]
    
    StartCluster --> MountVolumes["Mount volumes<br/>Docker socket, caches"]
    
    MountVolumes --> RunContainer["docker run<br/>gcr.io/.../skaffold-builder"]
    
    RunContainer --> InstallSkaffold["make install<br/>Build Skaffold binary"]
    
    InstallSkaffold --> RunTests["make integration-tests<br/>Execute test suite"]
    
    RunTests --> Cleanup["Cleanup<br/>kind delete cluster"]
```

Sources: [Makefile:226-277](), [DEVELOPMENT.md:226-243]()

**Test Partitioning**

Integration tests can be partitioned for parallel execution:

```shell
IT_PARTITION=0 make integration-tests  # Run partition 0
IT_PARTITION=1 make integration-tests  # Run partition 1
```

This is used in CI to distribute tests across multiple runners. GitHub Actions runs 4 partitions in parallel (0-3).

Sources: [.github/workflows/integration-linux.yml:27]()

**GCP-Only Integration Tests**

Some integration tests require Google Cloud Platform access:

```shell
GCP_ONLY=true GKE_CLUSTER_NAME=integration-tests make integration-tests
```

These tests connect to a GKE cluster and push to GCR registries.

Sources: [Makefile:142-149](), [Makefile:32-35]()

### Test Output Processing

The custom test harness at `hack/tests/main.go` processes `go test -json` output:

**LogLine Structure**

```go
type LogLine struct {
    Action  string   // "run", "output", "pass", "fail"
    Test    string   // Test function name
    Package string   // Package path
    Output  string   // Test output line
    Elapsed float32  // Execution time
}
```

**Test Result Processing**

1. Parse JSON output into `LogLine` structs
2. Track failures in `failedTests` map
3. Print failures in red during execution
4. Print detailed failure recap at end
5. Print 20 slowest tests

Sources: [hack/tests/main.go:32-188]()

## Code Quality and Validation

### Validation Pipeline

Skaffold enforces code quality through automated checks run via `make test`:

**Validation Check Execution**

```mermaid
graph TB
    MakeTest["make test"] --> UnitTests["./hack/gotest.sh<br/>Unit tests"]
    MakeTest --> Checks["./hack/checks.sh<br/>Validation scripts"]
    MakeTest --> Linters["./hack/linters.sh<br/>Code linters"]
    
    subgraph "Check Scripts"
        Checks --> SchemaCheck["hack/check-schema-changes.sh<br/>Schema validation"]
        Checks --> SamplesCheck["hack/check-samples.sh<br/>Example verification"]
        Checks --> DocsCheck["hack/check-docs.sh<br/>Documentation checks"]
        Checks --> LicensesCheck["hack/check-licenses.sh<br/>License headers"]
        Checks --> ProtoCheck["hack/test-generated-proto.sh<br/>Protobuf generation"]
    end
    
    Linters --> GolangciLint["golangci-lint run<br/>Code quality"]
```

Sources: [Makefile:112-116](), [hack/checks.sh:22-28]()

### Linters

The `make linters` target runs `golangci-lint` with project-specific configuration:

```shell
./hack/linters.sh
```

Linters must pass before PR merge. If you encounter linter installation issues, run:

```shell
./hack/install-golint.sh
```

Sources: [Makefile:132-134](), [DEVELOPMENT.md:214-222]()

### Validation Checks

The `hack/checks.sh` script runs multiple validation checks in sequence:

| Check Script | Purpose |
|--------------|---------|
| `check-schema-changes.sh` | Validates schema modifications follow versioning rules |
| `check-samples.sh` | Ensures example code is valid and up-to-date |
| `check-docs.sh` | Verifies documentation consistency |
| `check-licenses.sh` | Checks Apache 2.0 license headers |
| `test-generated-proto.sh` | Validates protobuf code generation |

Each check runs independently. The script reports `PASSED` (green) or `FAILED` (red) with execution time.

Sources: [hack/checks.sh:22-44]()

## Contributing Changes

### Pull Request Requirements

Each pull request must:

1. Follow [conventional commits](https://www.conventionalcommits.org/) style
2. Include unit tests (coverage must not decrease)
3. Include integration tests if adding new features
4. Pass all CI checks (unit tests, integration tests, linters)
5. Receive maintainer approval

Sources: [DEVELOPMENT.md:49-67]()

### Configuration Schema Changes

Skaffold's configuration schema is versioned. Changes require careful handling:

**Schema Versioning Process**

```mermaid
graph TB
    CheckVersion["Check pkg/skaffold/schema/latest/config.go:28<br/>Is config released?"]
    
    CheckVersion -->|"Not released"| ModifyLatest["Modify structs in<br/>pkg/skaffold/schema/latest/"]
    CheckVersion -->|"Released"| NewVersion["./hack/new-version.sh<br/>Create new version"]
    
    NewVersion --> CopySchema["Copy latest/ to vX/"]
    CopySchema --> UpdateLatest["Modify latest/ structs"]
    UpdateLatest --> UpdateUpgrade["Update vX/upgrade.go<br/>Upgrade() method"]
    
    ModifyLatest --> UpdateDocs["Update upgrade.go<br/>Document changes"]
    UpdateUpgrade --> UpdateDocs
    
    UpdateDocs --> MakeTest["make test<br/>Regenerate JSON schemas"]
    MakeTest --> Commit["Commit generated changes"]
```

**Key Files**

- **Latest schema**: `pkg/skaffold/schema/latest/config.go`
- **Upgrade logic**: `pkg/skaffold/schema/vX/upgrade.go`
- **Generated schemas**: `fs/assets/schemas_generated/`

The `Upgrade()` method is called automatically by Skaffold for older configs, and manually via `skaffold fix`.

Sources: [DEVELOPMENT.md:69-101]()

### API Changes

Skaffold's RPC API is defined using Protocol Buffers:

**API Modification Workflow**

```mermaid
graph LR
    ModifyProto["Edit proto files<br/>proto/v2/skaffold.proto<br/>proto/enums/enums.proto"] --> Generate["./hack/generate-proto.sh<br/>Generate Go code"]
    Generate --> UpdatedFiles["Generated files:<br/>*.pb.go<br/>*.pb.gw.go<br/>skaffold.swagger.json"]
    UpdatedFiles --> Commit["Commit generated code"]
```

**Generated Artifacts**

- `proto/v2/skaffold.pb.go` - gRPC server/client code
- `proto/v2/skaffold.pb.gw.go` - HTTP reverse proxy gateway
- `docs-v1/content/en/api/skaffold.swagger.json` - OpenAPI spec
- `docs-v1/content/en/docs/references/api/grpc.md` - API documentation

Sources: [DEVELOPMENT.md:103-106]()

### Actionable Error Messages

Skaffold uses a structured error framework (`pkg/skaffold/errors`) with error codes for telemetry and user guidance:

**Error Definition Process**

1. Add error codes to `proto/enums/enums.proto`:
   ```protobuf
   // Phase-specific error codes
   RENDER_KPTFILE_INIT_ERR = 1501;        // Init phase
   BUILD_DOCKER_DAEMON_ERR = 2001;         // Build phase
   DEPLOY_KUBECTL_CONNECTION_ERR = 3001;   // Deploy phase
   ```

2. Generate code:
   ```shell
   ./hack/generate-proto.sh
   ```

3. Use in code via `sErrors.NewErrorWithStatusCode`:
   ```go
   err := sErrors.NewErrorWithStatusCode(
       proto.ActionableErr{
           Message: "build failed",
           ErrCode: proto.StatusCode_BUILD_DOCKER_DAEMON_ERR,
           Suggestions: []*proto.Suggestion{{
               Action: "check docker daemon is running",
           }},
       })
   ```

The error framework provides:
- Structured error codes for telemetry collection
- Actionable suggestions for users
- Phase categorization (INIT, BUILD, DEPLOY, STATUSCHECK)

Sources: [DEVELOPMENT.md:107-159]()

## Release Process

Skaffold releases are built using Google Cloud Build, which compiles binaries, creates container images, and publishes artifacts to GCS and GCR.

### Release Types

| Release Type | Trigger | Config File | Image Tags |
|--------------|---------|-------------|------------|
| Edge | Push to `main` | `deploy/cloudbuild.yaml` | `edge`, `$COMMIT_SHA` |
| Stable | Git tag | `deploy/cloudbuild-release.yaml` | `latest`, `$TAG_NAME` |
| LTS | Git tag | `deploy/cloudbuild-release-lts.yaml` | `lts`, `$TAG_NAME-lts` |

Sources: [Makefile:154-191](), [deploy/cloudbuild.yaml:1-67](), [deploy/cloudbuild-release.yaml:1-55]()

### Release Build Architecture

**Cloud Build Release Pipeline**

```mermaid
graph TB
    Trigger["Git Tag or Push"] --> CloudBuild["Google Cloud Build<br/>deploy/cloudbuild-*.yaml"]
    
    CloudBuild --> BuildDeps["Build build_deps image<br/>gcr.io/k8s-skaffold/build_deps"]
    BuildDeps --> BuilderImage["Build skaffold-builder<br/>deploy/skaffold/Dockerfile"]
    
    BuilderImage --> SecretSetup["deploy/setup-secret.sh<br/>Fetch metrics credentials"]
    
    SecretSetup --> MakeRelease["make release/release-build<br/>Cross-compile for all platforms"]
    
    subgraph "Cross-Compilation"
        MakeRelease --> Linux["linux-amd64<br/>linux-arm64"]
        MakeRelease --> Darwin["darwin-amd64<br/>darwin-arm64"]
        MakeRelease --> Windows["windows-amd64.exe"]
    end
    
    Linux --> SHA256["Generate SHA256 checksums"]
    Darwin --> SHA256
    Windows --> SHA256
    
    SHA256 --> UploadGCS["Upload to GCS<br/>gs://skaffold/releases/"]
    
    BuilderImage --> DockerRelease["Docker image build<br/>gcr.io/k8s-skaffold/skaffold"]
    DockerRelease --> PushImages["Push images<br/>GCR registry"]
```

Sources: [deploy/cloudbuild-release.yaml:1-55](), [Makefile:154-191]()

### Build Dependencies Image

The `build_deps` image contains all tools needed for building and testing Skaffold:

**Dependencies in build_deps**

| Tool | Version | Purpose |
|------|---------|---------|
| `kubectl` | v1.33.0 | Kubernetes CLI |
| `helm` | v3.17.3 | Helm package manager |
| `kustomize` | 5.6.0 | Kustomize tool |
| `kpt` | 1.0.0-beta.57 | KPT tool |
| `kompose` | 1.35.0 | Kompose converter |
| `container-structure-test` | 1.19.3 | Container testing |
| `bazel` | 8.2.1 | Bazel build system |
| `gcloud` | 520.0.0 | Google Cloud SDK |
| `kind` | v0.27.0 | Kubernetes in Docker |
| `k3d` | v5.8.3 | K3s in Docker |
| `docker` | 28.1.1 | Docker CLI |
| `docker-buildx` | 0.23.0 | Buildx plugin |
| `golang` | 1.25.4 | Go compiler |

The image is built from `deploy/skaffold/Dockerfile.deps` and cached at `gcr.io/k8s-skaffold/build_deps:latest`.

Sources: [deploy/skaffold/Dockerfile.deps:1-168]()

### Local Release Testing

Test the release process locally without Cloud Build:

```shell
# Build release images locally
make release GCP_PROJECT=<your-project> VERSION=<test-version>

# Build just the builder image
make skaffold-builder

# Submit to Cloud Build for testing
gcloud builds submit --config deploy/cloudbuild-release.yaml \
  --substitutions=TAG_NAME=<version> \
  --project <project>
```

Sources: [DEVELOPMENT.md:284-310]()

### Release Artifact Locations

**Edge Builds (main branch)**

- Binaries: `gs://skaffold/builds/$COMMIT_SHA/`
- Images: `gcr.io/k8s-skaffold/skaffold:edge`
- Latest: `gs://skaffold/builds/latest/`

**Stable Releases (tags)**

- Binaries: `gs://skaffold/releases/$VERSION/`
- Images: `gcr.io/k8s-skaffold/skaffold:$VERSION`, `gcr.io/k8s-skaffold/skaffold:latest`
- Latest: `gs://skaffold/releases/latest/`

**LTS Releases**

- Binaries: `gs://skaffold/lts/releases/$VERSION/`
- Images: `gcr.io/k8s-skaffold/skaffold:$VERSION-lts`, `gcr.io/k8s-skaffold/skaffold:lts`

Sources: [Makefile:22-30]()

## CI/CD Pipeline

Skaffold uses GitHub Actions for continuous integration:

| Workflow | Purpose |
| -------- | ------- |
| Unit Tests | Run tests on Linux, macOS, and Windows |
| Integration Tests | Run integration with Minikube/Docker |
| Linters & Checks | Verify code quality and documentation |
| CodeQL | Analyze code for security issues |
| Scorecards | Check supply-chain security |

Each pull request must pass CI checks and receive approval from maintainers before merging.

Sources: [.github/workflows/unit-tests-linux.yml:1-46](), [.github/workflows/unit-tests-darwin.yml:1-63](), [.github/workflows/unit-tests-windows.yml:1-55](), [.github/workflows/integration-linux.yml:1-150](), [.github/workflows/linters-checks.yml:1-39](), [.github/workflows/codeql-analysis.yml:1-69](), [.github/workflows/scorecards.yml:1-57]()

## Project Structure

The Skaffold repository is organized into several key directories:

| Directory | Purpose |
| --------- | ------- |
| `cmd/` | Command-line entry points |
| `pkg/` | Core functionality packages |
| `hack/` | Development scripts and tools |
| `deploy/` | Deployment and release configurations |
| `integration/` | Integration tests |
| `docs-v1/`, `docs-v2/` | Documentation sources |
| `examples/` | Example projects |
| `proto/` | Protobuf API definitions |

Sources: [Makefile:38-41](), [DEVELOPMENT.md:226-234]()

---

