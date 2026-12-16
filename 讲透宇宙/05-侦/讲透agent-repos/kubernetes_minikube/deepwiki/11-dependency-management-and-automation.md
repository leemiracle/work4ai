<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 11 Dependency Management and Automation · fetched 2026-11-19 -->

# Dependency Management and Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/kubernetes_version.go](cmd/minikube/cmd/config/kubernetes_version.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/go.mod](hack/go.mod)
- [hack/go.sum](hack/go.sum)
- [hack/preload-images/kubernetes.go](hack/preload-images/kubernetes.go)
- [hack/update/github.go](hack/update/github.go)
- [hack/update/ingress_version/ingress_version.go](hack/update/ingress_version/ingress_version.go)
- [hack/update/kubeadm_constants/kubeadm_constants.go](hack/update/kubeadm_constants/kubeadm_constants.go)
- [hack/update/kubernetes_versions_list/kubernetes_versions_list.go](hack/update/kubernetes_versions_list/kubernetes_versions_list.go)
- [hack/update/site_node_version/site_node_version.go](hack/update/site_node_version/site_node_version.go)
- [pkg/perf/monitor/github.go](pkg/perf/monitor/github.go)

</details>



## Purpose and Scope

This document describes minikube's dependency management infrastructure and automated update system. It covers the dual Go module structure, GitHub API integration for tracking upstream releases, automated version update scripts, and the workflow for creating automated pull requests to keep dependencies current.

For information about the build system that uses these dependencies, see [Build and Release System](#8). For information about CI/CD infrastructure that validates dependency updates, see [CI/CD Pipeline](#10).

---

## Go Module Structure

Minikube uses a dual-module approach to separate production dependencies from development tool dependencies.

### Module Organization

```mermaid
graph TB
    subgraph "Main Module"
        MainGoMod["go.mod<br/>k8s.io/minikube"]
        MainDeps["~100 Production Dependencies<br/>- k8s.io/client-go<br/>- github.com/docker/docker<br/>- cloud.google.com/go"]
    end
    
    subgraph "Hack Module"
        HackGoMod["hack/go.mod<br/>k8s.io/minikube/hack"]
        HackDeps["Development Tools<br/>- github.com/GoogleCloudPlatform/cloudsql-proxy<br/>- gonum.org/v1/plot"]
        HackReplace["replace k8s.io/minikube => ../"]
    end
    
    MainGoMod --> MainDeps
    HackGoMod --> HackDeps
    HackGoMod --> HackReplace
    HackReplace -.-> MainGoMod
    
    BuildTools["Build/Update Scripts<br/>hack/update/*"] --> HackGoMod
    CoreApp["minikube Binary"] --> MainGoMod
```

**Sources:** [go.mod:1-3](), [hack/go.mod:1-3](), [hack/go.mod:248]()

### Main Module Dependencies

The main module at [go.mod:1-87]() defines production dependencies required by the minikube binary:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Kubernetes** | `k8s.io/client-go`, `k8s.io/apimachinery`, `k8s.io/kubectl` | Kubernetes API interaction |
| **Container Runtimes** | `github.com/docker/docker`, `github.com/containerd/errdefs` | Docker and containerd integration |
| **Cloud/Storage** | `cloud.google.com/go/storage`, `google.golang.org/api` | GCP integration and storage |
| **Driver Support** | `github.com/docker/machine`, `libvirt.org/go/libvirt` | VM and container drivers |
| **GitHub Integration** | `github.com/google/go-github/v74`, `github.com/google/go-github/v80` | Release tracking |

The module uses Go 1.25.0 as specified in [go.mod:3]() and includes custom `replace` directives at [go.mod:259-263]() for minikube-specific forks of machine drivers.

**Sources:** [go.mod:1-87](), [go.mod:259-263]()

### Hack Module for Development Tools

The hack module at [hack/go.mod:1-27]() isolates development and maintenance tools to avoid polluting the main binary with unused dependencies:

```mermaid
graph LR
    HackModule["hack/go.mod"]
    
    CloudSQLProxy["cloudsql-proxy<br/>Database testing"]
    GoPlot["gonum.org/v1/plot<br/>Performance graphs"]
    GHClient["go-github<br/>Update automation"]
    UpdateScripts["Update Scripts<br/>hack/update/*"]
    
    HackModule --> CloudSQLProxy
    HackModule --> GoPlot
    HackModule --> GHClient
    
    UpdateScripts --> HackModule
```

The hack module maintains a reference to the main module via `replace k8s.io/minikube => ../` at [hack/go.mod:248](), allowing update scripts to import main module packages while keeping tool dependencies separate.

**Sources:** [hack/go.mod:1-27](), [hack/go.mod:248]()

---

## GitHub API Integration

Minikube uses the GitHub API to track upstream releases and determine when updates are needed. The integration handles authentication, rate limiting, and release information extraction.

### GitHub Client Initialization

The `GHClient` function provides a centralized GitHub client with optional authentication:

```mermaid
graph TB
    GHClientFunc["GHClient()<br/>hack/update/github.go:113-119"]
    CheckToken{"GITHUB_TOKEN<br/>environment variable?"}
    UnauthClient["github.NewClient(nil)<br/>60 requests/hour"]
    AuthClient["github.NewClient(nil).WithAuthToken()<br/>5000 requests/hour"]
    
    GHClientFunc --> CheckToken
    CheckToken -->|Not Set| UnauthClient
    CheckToken -->|Set| AuthClient
```

**Sources:** [hack/update/github.go:112-119]()

### Release Fetching Functions

#### GHReleases Function

The `GHReleases` function at [hack/update/github.go:46-102]() retrieves stable, latest, and edge releases from a GitHub repository:

```mermaid
graph TD
    GHReleases["GHReleases(ctx, owner, repo)<br/>Returns: stable, latest, edge"]
    ListTags["ghc.Repositories.ListTags()<br/>100 items per page"]
    ParseVersion["semver.IsValid(ver)<br/>semver.Prerelease(ver)"]
    ClassifyRelease{"Version Type?"}
    
    StableRelease["No prerelease<br/>stable.Tag = ver"]
    RCBetaRelease["-rc or -beta prefix<br/>latest.Tag = ver"]
    AlphaRelease["-alpha prefix<br/>edge.Tag = ver"]
    
    CompareVersions["Ensure:<br/>latest >= stable<br/>edge >= latest"]
    
    GHReleases --> ListTags
    ListTags --> ParseVersion
    ParseVersion --> ClassifyRelease
    
    ClassifyRelease -->|"stable"| StableRelease
    ClassifyRelease -->|"prerelease"| RCBetaRelease
    ClassifyRelease -->|"alpha"| AlphaRelease
    
    StableRelease --> CompareVersions
    RCBetaRelease --> CompareVersions
    AlphaRelease --> CompareVersions
```

The function implements pagination with limits defined by constants:
- `ghListPerPage = 100` - Maximum items per page [hack/update/github.go:33]()
- `ghSearchLimit = 300` - Total items to search (3 pages) [hack/update/github.go:36]()

**Sources:** [hack/update/github.go:30-37](), [hack/update/github.go:46-102]()

#### StableVersion Function

The `StableVersion` function at [hack/update/github.go:104-110]() provides a simplified interface for obtaining only the stable release version:

```go
func StableVersion(ctx context.Context, owner, repo string) (string, error) {
    stable, _, _, err := GHReleases(ctx, owner, repo)
    if err != nil || !semver.IsValid(stable.Tag) {
        return "", err
    }
    return stable.Tag, nil
}
```

**Sources:** [hack/update/github.go:104-110]()

### Rate Limiting Strategy

The implementation uses several strategies to avoid GitHub API rate limits:

1. **Pagination Configuration**: Using `PerPage: 100` at [hack/update/github.go:33]() maximizes data retrieved per request
2. **Search Limits**: Limiting total searches to 300 items at [hack/update/github.go:36]() prevents excessive API calls
3. **Token Authentication**: When `GITHUB_TOKEN` is set, rate limit increases from 60 to 5000 requests/hour [hack/update/github.go:114-117]()

**Sources:** [hack/update/github.go:30-37](), [hack/update/github.go:112-119]()

---

## Version Tracking System

Minikube maintains several version tracking mechanisms to ensure compatibility and up-to-date dependencies.

### Kubernetes Version Tracking

The system tracks Kubernetes versions in multiple locations and formats:

```mermaid
graph TB
    subgraph "Constants Package"
        OldestK8s["OldestKubernetesVersion<br/>constants package"]
        NewestK8s["NewestKubernetesVersion<br/>constants package"]
        ValidK8s["ValidKubernetesVersions[]<br/>List of all supported versions"]
    end
    
    subgraph "Update Scripts"
        K8sListUpdater["kubernetes_versions_list.go<br/>Updates ValidKubernetesVersions"]
        KubeadmUpdater["kubeadm_constants.go<br/>Updates KubeadmImages map"]
    end
    
    subgraph "GitHub Sources"
        K8sReleases["kubernetes/kubernetes<br/>Releases API"]
    end
    
    K8sReleases --> K8sListUpdater
    K8sReleases --> KubeadmUpdater
    K8sListUpdater --> ValidK8s
    KubeadmUpdater -.-> OldestK8s
```

#### Kubernetes Versions List Updater

The script at [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-86]() maintains the comprehensive list of valid Kubernetes versions:

1. **Fetch all releases** from kubernetes/kubernetes repository [kubernetes_versions_list.go:58-74]()
2. **Validate semantic versioning** using `semver.IsValid()` [kubernetes_versions_list.go:64-67]()
3. **Sort in descending order** [kubernetes_versions_list.go:76]()
4. **Update constants file** using template at [kubernetes_versions_list.go:34-36]()

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-86]()

#### Kubeadm Constants Updater

The kubeadm constants updater at [hack/update/kubeadm_constants/kubeadm_constants.go:60-114]() maintains a mapping of Kubernetes versions to their required container images:

```mermaid
graph LR
    FetchRelease["Fetch K8s release tags<br/>lines 66-88"]
    DownloadKubeadm["Download kubeadm binary<br/>kubeadmReleaseURL<br/>lines 116-123"]
    ExtractImages["Execute kubeadm config images list<br/>lines 125-131"]
    FormatMap["Format image map<br/>KubeadmImages[version][image]<br/>lines 140-170"]
    UpdateFile["Update constants_kubeadm_images.go<br/>lines 100-113"]
    
    FetchRelease --> DownloadKubeadm
    DownloadKubeadm --> ExtractImages
    ExtractImages --> FormatMap
    FormatMap --> UpdateFile
```

**Sources:** [hack/update/kubeadm_constants/kubeadm_constants.go:60-114](), [hack/update/kubeadm_constants/kubeadm_constants.go:116-170]()

### Configuration Validation

The `supportedKubernetesVersions` function at [cmd/minikube/cmd/config/kubernetes_version.go:29-40]() filters versions based on the supported range:

```go
func supportedKubernetesVersions() (releases []string) {
    minver := constants.OldestKubernetesVersion
    maxver := constants.NewestKubernetesVersion
    
    for _, ver := range constants.ValidKubernetesVersions {
        if (minver != "" && semver.Compare(minver, ver) == 1) || 
           (maxver != "" && semver.Compare(ver, maxver) == 1) {
            continue
        }
        releases = append(releases, ver)
    }
    return releases
}
```

The `IsInGitHubKubernetesVersions` function at [kubernetes_version.go:43-54]() validates whether a specific version exists in GitHub releases.

**Sources:** [cmd/minikube/cmd/config/kubernetes_version.go:29-54]()

### Component Version Tracking

Additional version tracking is implemented for various components:

| Component | Updater Script | Update Target |
|-----------|---------------|---------------|
| **Ingress NGINX** | [hack/update/ingress_version/ingress_version.go]() | Controller and webhook certgen images |
| **Node.js** | [hack/update/site_node_version/site_node_version.go]() | Documentation site build version |

**Sources:** [hack/update/ingress_version/ingress_version.go:1-124](), [hack/update/site_node_version/site_node_version.go:1-96]()

---

## Automated Update Scripts

Minikube uses a collection of automated scripts to keep dependencies and versions current. All update scripts share a common pattern using the `update.Apply()` function.

### Update Mechanism Architecture

```mermaid
graph TB
    subgraph "Update Script Pattern"
        Script["Individual Update Script<br/>e.g., ingress_version.go"]
        Schema["Schema Definition<br/>map[string]update.Item"]
        FetchData["Fetch Current Version<br/>GitHub API / HTTP"]
        Data["Template Data<br/>struct with version info"]
        Apply["update.Apply(schema, data)"]
        FileUpdate["File Update via Regex Replace"]
    end
    
    Script --> Schema
    Script --> FetchData
    FetchData --> Data
    Schema --> Apply
    Data --> Apply
    Apply --> FileUpdate
    
    subgraph "Common Utilities"
        GHClient["GHClient()<br/>hack/update/github.go"]
        GHReleases["GHReleases()<br/>hack/update/github.go"]
    end
    
    FetchData --> GHClient
    FetchData --> GHReleases
```

**Sources:** [hack/update/ingress_version/ingress_version.go:46-53](), [hack/update/site_node_version/site_node_version.go:41-47]()

### Schema-Based File Updates

Each update script defines a schema mapping file paths to replacement patterns. Example from ingress version updater at [hack/update/ingress_version/ingress_version.go:46-53]():

```go
var schema = map[string]update.Item{
    "pkg/minikube/assets/addons.go": {
        Replace: map[string]string{
            `ingress-nginx/controller:.*`:          `{{.Controller}}",`,
            `ingress-nginx/kube-webhook-certgen.*`: `{{.Webhook}}",`,
        },
    },
}
```

The schema uses Go template syntax in the replacement values, which gets populated with data from the `Data` struct.

**Sources:** [hack/update/ingress_version/ingress_version.go:46-53]()

### Ingress NGINX Version Updater

The ingress version updater at [hack/update/ingress_version/ingress_version.go:60-87]() performs the following steps:

```mermaid
graph TD
    Start["main()"]
    FetchTag["LatestControllerTag(ctx)<br/>Fetch latest controller-X.Y.Z tag"]
    FetchManifest["HTTP GET deploy.yaml<br/>from kubernetes/ingress-nginx"]
    ExtractImages["Regex extraction:<br/>ingress-nginx/controller.*<br/>ingress-nginx/kube-webhook-certgen.*"]
    BuildData["Data struct:<br/>Controller, Webhook"]
    ApplyUpdate["update.Apply(schema, data)"]
    
    Start --> FetchTag
    FetchTag --> FetchManifest
    FetchManifest --> ExtractImages
    ExtractImages --> BuildData
    BuildData --> ApplyUpdate
```

The `LatestControllerTag` function at [ingress_version.go:89-124]() searches through releases using pagination and filters for valid `controller-*` tags using regex and semver comparison.

**Sources:** [hack/update/ingress_version/ingress_version.go:60-124]()

### Node.js Version Updater

The site Node.js version updater at [hack/update/site_node_version/site_node_version.go:53-68]() updates the Node.js version used for building documentation:

```mermaid
graph TD
    Main["main()"]
    GetLatest["latestNodeVersionByMajor(ctx, 'v20')"]
    SearchTags["Search nodejs/node tags<br/>Filter by major version"]
    StripPrefix["strings.TrimPrefix(version, 'v')"]
    UpdateNetlify["Update netlify.toml<br/>NODE_VERSION = X.Y.Z"]
    
    Main --> GetLatest
    GetLatest --> SearchTags
    SearchTags --> StripPrefix
    StripPrefix --> UpdateNetlify
```

**Sources:** [hack/update/site_node_version/site_node_version.go:53-96]()

### Kubernetes Version List Updater

The Kubernetes versions list updater at [hack/update/kubernetes_versions_list/kubernetes_versions_list.go]() maintains the comprehensive list of all Kubernetes releases:

1. **Fetch all releases** from kubernetes/kubernetes via ListReleases API [kubernetes_versions_list.go:56-74]()
2. **Validate semver** for each release tag [kubernetes_versions_list.go:64-67]()
3. **Sort in descending order** using `semver.Compare` [kubernetes_versions_list.go:76]()
4. **Format as Go slice** using template [kubernetes_versions_list.go:88-101]()
5. **Update constants file** at `pkg/minikube/constants/constants_kubernetes_versions.go` [kubernetes_versions_list.go:40-45]()

**Sources:** [hack/update/kubernetes_versions_list/kubernetes_versions_list.go:52-102]()

---

## GitHub Workflows for Automation

The automated update system integrates with GitHub Actions to create pull requests when dependency updates are available. Based on the high-level architecture diagram, these workflows run on scheduled intervals.

### Update Workflow Schedule

From the architecture diagrams, the update workflows run on the following schedule:

| Workflow | Schedule | Purpose |
|----------|----------|---------|
| **Kubernetes Version** | Weekly Monday 8am | Update K8s versions and kubeadm constants |
| **Go Version** | Weekly Monday 9am | Update Go compiler version |
| **Tool Versions** | Weekly Saturday 8am | Update development tools and dependencies |
| **Kubeadm Constants** | Weekly Monday 6am | Update kubeadm image references |

### Automated PR Creation Process

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions Workflow
    participant Script as Update Script
    participant GHAPI as GitHub API
    participant Bot as minikube-bot
    participant Repo as minikube Repository
    
    GHA->>Script: Execute update script (e.g., update-kubernetes-version)
    Script->>GHAPI: Fetch latest release information
    GHAPI-->>Script: Return version data
    Script->>Script: update.Apply(schema, data)
    Script->>Repo: Modify local files
    Script->>Bot: Create branch and commit
    Bot->>Repo: Push branch
    Bot->>Repo: Create Pull Request
    Repo->>GHA: Trigger CI workflows
    GHA->>GHA: Build validation
    GHA->>GHA: Integration tests
```

The automated PRs are created by the `minikube-bot` account and include:
- Branch with updated dependency versions
- Descriptive commit message indicating what was updated
- Pull request with update details
- Automatic triggering of CI/CD pipelines for validation

**Sources:** Based on high-level architecture diagrams showing GitHub Actions workflows and PR creation flow

---

## Validation and Testing

When automated updates create pull requests, the CI/CD system validates the changes before merging.

### Validation Pipeline

```mermaid
graph TD
    PR["Automated PR Created"]
    GHABuild["GitHub Actions Build<br/>Cross-compile for all platforms"]
    GHALint["Linting Checks"]
    GHAUnit["Unit Tests"]
    JenkinsInt["Jenkins Integration Tests<br/>Multiple driver/runtime combinations"]
    CompatCheck["Compatibility Checks<br/>Verify version ranges"]
    
    PR --> GHABuild
    PR --> GHALint
    PR --> GHAUnit
    GHABuild --> JenkinsInt
    GHAUnit --> JenkinsInt
    JenkinsInt --> CompatCheck
```

The validation process includes:

1. **Build Validation**: Cross-compilation for all supported platforms [high-level diagram reference]
2. **Linting**: Code quality and style checks
3. **Unit Tests**: Fast-running tests for individual components
4. **Integration Tests**: Full cluster startup tests across driver/runtime matrix
5. **Compatibility Verification**: Ensuring new versions work within supported ranges

For detailed information on the testing infrastructure, see [Testing Framework](#9) and [CI/CD Pipeline](#10).

**Sources:** Based on high-level architecture Diagram 3 (Build, Test, and Release Pipeline)

---

## Summary

Minikube's dependency management and automation system provides:

- **Dual Module Structure**: Separation of production dependencies ([go.mod]()) from development tools ([hack/go.mod]())
- **GitHub API Integration**: Centralized client ([hack/update/github.go:112-119]()) for tracking upstream releases
- **Automated Version Tracking**: Scripts for Kubernetes versions, ingress controllers, Node.js, and other components
- **Schema-Based Updates**: Template-driven file updates with regex replacement
- **Scheduled Automation**: Weekly GitHub Actions workflows creating automated PRs
- **Comprehensive Validation**: Multi-stage testing before dependency updates are merged

This infrastructure ensures minikube stays current with upstream dependencies while maintaining stability through automated testing.

---

