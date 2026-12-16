<!-- source: DeepWiki mcp.deepwiki.com · repo gitpod-io/gitpod · page 5 DevOps and Infrastructure · fetched 2026-11-19 -->

# DevOps and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/delete-preview/Dockerfile](.github/actions/delete-preview/Dockerfile)
- [.github/actions/deploy-gitpod/Dockerfile](.github/actions/deploy-gitpod/Dockerfile)
- [.github/actions/deploy-monitoring-satellite/Dockerfile](.github/actions/deploy-monitoring-satellite/Dockerfile)
- [.github/actions/preview-create/Dockerfile](.github/actions/preview-create/Dockerfile)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/code-nightly.yml](.github/workflows/code-nightly.yml)
- [.github/workflows/ide-integration-tests.yml](.github/workflows/ide-integration-tests.yml)
- [.github/workflows/jetbrains-auto-update-template.yml](.github/workflows/jetbrains-auto-update-template.yml)
- [.github/workflows/jetbrains-integration-test.yml](.github/workflows/jetbrains-integration-test.yml)
- [.github/workflows/preview-env-check-regressions.yml](.github/workflows/preview-env-check-regressions.yml)
- [.github/workflows/preview-env-gc.yml](.github/workflows/preview-env-gc.yml)
- [.github/workflows/workspace-integration-tests.yml](.github/workflows/workspace-integration-tests.yml)
- [.werft/jobs/build/public-api/personal-access-token-signing-key.yaml](.werft/jobs/build/public-api/personal-access-token-signing-key.yaml)
- [dev/preview/workflow/preview/deploy-gitpod.sh](dev/preview/workflow/preview/deploy-gitpod.sh)

</details>



This document covers the build, deployment, and infrastructure management systems that power the Gitpod platform. This includes CI/CD pipelines, preview environment provisioning, container image building, and development tooling automation.

For information about workspace orchestration and runtime components, see [Workspace Management](#3). For details about the installer and deployment configuration, see [Installer System](#5.3).

## CI/CD Pipeline Overview

The Gitpod project uses GitHub Actions as its primary CI/CD system, orchestrated through a comprehensive build pipeline that handles testing, building, security scanning, and deployment.

### Main Build Workflow

The core build process is defined in `.github/workflows/build.yml` and consists of several coordinated jobs:

```mermaid
graph TB
    subgraph "Build Pipeline Jobs"
        CreateRunner["create-runner<br/>GCE VM Provisioning"]
        Config["configuration<br/>Job Parameters"]
        BuildPreview["build-previewctl<br/>Preview Tool Build"]
        Infrastructure["infrastructure<br/>Preview Environment"]
        BuildGitpod["build-gitpod<br/>Main Build & Test"]
        Install["install<br/>Gitpod Deployment"]
        IntegrationTest["integration-test<br/>End-to-End Testing"]
        InstallApp["install-app<br/>Production Deploy"]
    end
    
    subgraph "Parallel Workflows"
        WorkspaceTests["workspace-integration-tests-main"]
        IDECode["ide-code-updates"]
        IDEJB["ide-jb-updates"]
    end
    
    CreateRunner --> Config
    Config --> BuildPreview
    Config --> BuildGitpod
    BuildPreview --> Infrastructure
    BuildGitpod --> Install
    Infrastructure --> Install
    Install --> IntegrationTest
    BuildGitpod --> InstallApp
    BuildGitpod --> WorkspaceTests
    BuildGitpod --> IDECode
    BuildGitpod --> IDEJB
```

**Sources:** [.github/workflows/build.yml:31-621]()

### Build Configuration and Feature Flags

The build system supports extensive configuration through PR body checkboxes and environment variables:

| Configuration | Purpose | Code Reference |
|---------------|---------|----------------|
| `preview_enable` | Enable preview environment creation | [.github/workflows/build.yml:52]() |
| `with_integration_tests` | Run specific integration test suites | [.github/workflows/build.yml:65]() |
| `build_no_cache` | Force rebuild without Leeway cache | [.github/workflows/build.yml:54]() |
| `with_large_vm` | Use larger VM for builds | [.github/workflows/build.yml:56]() |
| `publish_to_npm` | Publish packages to NPM registry | [.github/workflows/build.yml:57]() |

**Sources:** [.github/workflows/build.yml:52-68]()

### Leeway Build System Integration

The pipeline integrates with Leeway, Gitpod's custom build system, for efficient caching and dependency management:

```mermaid
graph LR
    subgraph "Leeway Build Process"
        LeewayVet["leeway vet<br/>Validation"]
        DevBuild["leeway build dev:all<br/>Development Images"] 
        MainBuild["leeway build<br/>Production Components"]
        VulnScan["leeway sbom scan<br/>Security Scanning"]
    end
    
    subgraph "Caching Strategy"
        RemoteCache["Remote Cache Buckets<br/>leeway-cache-main-c514a01<br/>leeway-cache-dev-3ac8ef5"]
        ImageRepo["Container Registry<br/>eu.gcr.io/gitpod-core-dev<br/>eu.gcr.io/gitpod-dev-artifact"]
    end
    
    LeewayVet --> DevBuild
    DevBuild --> MainBuild
    MainBuild --> VulnScan
    MainBuild --> ImageRepo
    RemoteCache --> DevBuild
    RemoteCache --> MainBuild
```

**Sources:** [.github/workflows/build.yml:205-316](), [.github/workflows/build.yml:255-316]()

## Preview Environment System

Preview environments provide isolated, ephemeral instances of Gitpod for testing and development. The system automatically provisions infrastructure, deploys Gitpod, and runs integration tests.

### Preview Environment Lifecycle

```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant GHA as "GitHub Actions"
    participant Previewctl as "previewctl"
    participant GCP as "Google Cloud"
    participant K8s as "Kubernetes Cluster"
    participant Gitpod as "Gitpod Instance"
    
    PR->>GHA: "Trigger with [x] /werft with-preview"
    GHA->>Previewctl: "leeway build dev/preview/previewctl:cli"
    GHA->>GCP: "Create VM infrastructure"
    GCP->>K8s: "Provision K3s cluster"
    GHA->>Gitpod: "Deploy using installer"
    Gitpod->>GHA: "Health check and integration tests"
    GHA->>PR: "Comment with preview URL"
```

**Sources:** [.github/workflows/build.yml:109-166](), [dev/preview/workflow/preview/deploy-gitpod.sh:1-581]()

### Preview Infrastructure Provisioning

The preview system creates isolated GCE VMs with K3s clusters:

```mermaid
graph TB
    subgraph "Preview Infrastructure Components"
        PreviewName["PREVIEW_NAME<br/>Branch-based naming"]
        GCEInstance["GCE VM Instance<br/>K3s Kubernetes"]
        Certificate["TLS Certificate<br/>certificate-{PREVIEW_NAME}"]
        Domain["preview.gitpod-dev.com<br/>DNS Resolution"]
    end
    
    subgraph "Configuration Management"
        InstallerConfig["installer config<br/>INSTALLER_CONFIG_PATH"]
        WorkspaceClasses["Workspace Classes<br/>g1-standard, g1-small, g1-large"]
        AuthProviders["Auth Provider Secrets<br/>GitHub, GitLab, etc."]
        Analytics["Analytics Configuration<br/>Segment integration"]
    end
    
    PreviewName --> GCEInstance
    Certificate --> Domain
    InstallerConfig --> WorkspaceClasses
    InstallerConfig --> AuthProviders
    InstallerConfig --> Analytics
```

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:14-27](), [dev/preview/workflow/preview/deploy-gitpod.sh:195-217]()

### Deployment Configuration Generation

The deployment script generates comprehensive Gitpod configuration:

**Domain Configuration:**
```bash
DOMAIN="${PREVIEW_NAME}.preview.gitpod-dev.com"
yq w -i "${INSTALLER_CONFIG_PATH}" domain "${DOMAIN}"
```

**Workspace Classes:**
- `g1-standard`: 10GB disk, default class
- `g1-small`: 5GB disk, cost-optimized  
- `g1-large`: 50GB disk, high-performance

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:181-235]()

## Container Registry and Image Management

The system manages container images across multiple registries with environment-specific targeting:

### Registry Strategy

```mermaid
graph TB
    subgraph "Image Repositories"
        CoreDev["eu.gcr.io/gitpod-core-dev<br/>Main Branch Images"]
        DevArtifact["eu.gcr.io/gitpod-dev-artifact<br/>PR/Development Images"]
        GHCR["ghcr.io<br/>GitHub Container Registry"]
    end
    
    subgraph "Image Types"
        DevEnv["dev-environment:main-gha.33389<br/>Build Container"]
        Components["Component Images<br/>server, ws-manager, etc."]
        Versions["versions:VERSION<br/>Version Metadata"]
    end
    
    subgraph "Build Process"
        MainBranch["Main Branch"] --> CoreDev
        PRBranch["PR Branch"] --> DevArtifact
        Components --> CoreDev
        Components --> DevArtifact
        DevEnv --> GHCR
    end
```

**Sources:** [.github/workflows/build.yml:105-107](), [.github/workflows/build.yml:224](), [.github/workflows/build.yml:270]()

### Version Management

The system tracks component versions through a centralized `versions.yaml` file:

**Version Resolution:**
1. Check for existing `/tmp/versions.yaml`
2. Pull from container image: `eu.gcr.io/gitpod-dev-artifact/build/versions:$VERSION`
3. Build from source using Leeway: `components:all-docker`

**Sources:** [dev/preview/workflow/preview/deploy-gitpod.sh:47-59]()

## Security and Vulnerability Management

The CI/CD pipeline includes comprehensive security scanning and vulnerability management:

### SBOM Generation and Scanning

```mermaid
graph LR
    subgraph "Security Pipeline"
        SBOMExport["leeway sbom export<br/>Software Bill of Materials"]
        VulnScan["leeway sbom scan<br/>Vulnerability Detection"]
        CriticalCheck["Critical Vulnerability Check<br/>vulnerability-stats.json"]
        SlackAlert["Slack Notification<br/>Security Alerts"]
    end
    
    subgraph "Scheduled Security"
        DailyScan["Daily Cron: 0 0 * * *<br/>Vulnerability Monitoring"]
        FailureNotify["notify-scheduled-failure<br/>Alert on Critical Issues"]
    end
    
    SBOMExport --> VulnScan
    VulnScan --> CriticalCheck
    CriticalCheck --> SlackAlert
    DailyScan --> SBOMExport
    CriticalCheck --> FailureNotify
```

**Sources:** [.github/workflows/build.yml:24-29](), [.github/workflows/build.yml:342-390](), [.github/workflows/build.yml:591-601]()

### Security Artifact Management

The pipeline generates and uploads security artifacts:

- **SBOMs**: Software Bill of Materials for all components
- **Vulnerability Reports**: Detailed security scan results
- **Critical Alert System**: Automated notifications for high-severity issues

**Sources:** [.github/workflows/build.yml:391-400]()

## Integration Testing Framework

The system includes multiple specialized integration testing workflows:

### Test Suite Organization

```mermaid
graph TB
    subgraph "Integration Test Types"
        WorkspaceTests["workspace-integration-tests.yml<br/>Core Workspace Functionality"]
        IDETests["ide-integration-tests.yml<br/>IDE Feature Testing"]
        SmokeTests["preview-env-check-regressions.yml<br/>Basic Functionality"]
        JetBrainsTests["jetbrains-integration-test.yml<br/>JB IDE Validation"]
    end
    
    subgraph "Test Infrastructure"
        TestEnv["Test Environment<br/>preview.gitpod-dev.com"]
        TestData["Integration Test Secrets<br/>WORKSPACE_INTEGRATION_TEST_*"]
        TestRunner["GCE Runner VMs<br/>Dedicated Test Execution"]
    end
    
    WorkspaceTests --> TestEnv
    IDETests --> TestEnv
    SmokeTests --> TestEnv
    JetBrainsTests --> TestData
    TestEnv --> TestRunner
```

**Sources:** [.github/workflows/workspace-integration-tests.yml:1-218](), [.github/workflows/ide-integration-tests.yml:1-249](), [.github/workflows/preview-env-check-regressions.yml:1-205]()

### Test Execution Environment

Integration tests run in containerized environments with specific tooling:

**Container Image:** `eu.gcr.io/gitpod-core-dev/dev/dev-environment:main-gha.33389`

**Test Tools:**
- `go-junit-report`: Test result formatting
- `previewctl`: Preview environment management
- `kubectl`: Kubernetes cluster interaction

**Sources:** [.github/workflows/ide-integration-tests.yml:134](), [.github/workflows/workspace-integration-tests.yml:169]()

## Development Environment Automation

The project includes several automated workflows for maintaining development dependencies:

### IDE Update Automation

```mermaid
graph TB
    subgraph "IDE Update Workflows"
        CodeNightly["code-nightly.yml<br/>VS Code Updates"]
        CodeUpdates["code-updates.yml<br/>Stable Release Updates"]
        JBUpdates["jetbrains-updates.yml<br/>JetBrains IDE Updates"]
        JBTemplate["jetbrains-auto-update-template.yml<br/>Reusable JB Workflow"]
    end
    
    subgraph "Update Process"
        NightlyCheck["Check for New Versions<br/>GitHub API Integration"]
        BuildUpdate["leeway build<br/>Updated IDE Images"]
        PublishImage["Container Registry<br/>Updated Images"]
        SlackNotify["Slack Notifications<br/>Update Status"]
    end
    
    CodeNightly --> NightlyCheck
    JBUpdates --> NightlyCheck
    NightlyCheck --> BuildUpdate
    BuildUpdate --> PublishImage
    BuildUpdate --> SlackNotify
```

**Sources:** [.github/workflows/code-nightly.yml:1-71](), [.github/workflows/jetbrains-auto-update-template.yml:1-93]()

This infrastructure provides a comprehensive DevOps foundation that enables rapid development, testing, and deployment of the Gitpod platform while maintaining security and reliability standards.

---

