<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [cmd/skaffold/app/cmd/build.go](cmd/skaffold/app/cmd/build.go)
- [cmd/skaffold/app/cmd/build_test.go](cmd/skaffold/app/cmd/build_test.go)
- [cmd/skaffold/app/cmd/cmd.go](cmd/skaffold/app/cmd/cmd.go)
- [cmd/skaffold/app/cmd/debug.go](cmd/skaffold/app/cmd/debug.go)
- [cmd/skaffold/app/cmd/delete.go](cmd/skaffold/app/cmd/delete.go)
- [cmd/skaffold/app/cmd/deploy.go](cmd/skaffold/app/cmd/deploy.go)
- [cmd/skaffold/app/cmd/dev.go](cmd/skaffold/app/cmd/dev.go)
- [cmd/skaffold/app/cmd/diagnose.go](cmd/skaffold/app/cmd/diagnose.go)
- [cmd/skaffold/app/cmd/fix.go](cmd/skaffold/app/cmd/fix.go)
- [cmd/skaffold/app/cmd/fix_test.go](cmd/skaffold/app/cmd/fix_test.go)
- [cmd/skaffold/app/cmd/flags.go](cmd/skaffold/app/cmd/flags.go)
- [cmd/skaffold/app/cmd/flags_test.go](cmd/skaffold/app/cmd/flags_test.go)
- [cmd/skaffold/app/cmd/run.go](cmd/skaffold/app/cmd/run.go)
- [cmd/skaffold/app/cmd/runner.go](cmd/skaffold/app/cmd/runner.go)
- [examples/bazel/skaffold.yaml](examples/bazel/skaffold.yaml)
- [examples/getting-started/skaffold.yaml](examples/getting-started/skaffold.yaml)
- [examples/helm-deployment/skaffold.yaml](examples/helm-deployment/skaffold.yaml)
- [examples/hot-reload/skaffold.yaml](examples/hot-reload/skaffold.yaml)
- [examples/jib/skaffold.yaml](examples/jib/skaffold.yaml)
- [examples/kaniko/skaffold.yaml](examples/kaniko/skaffold.yaml)
- [examples/kustomize/skaffold.yaml](examples/kustomize/skaffold.yaml)
- [examples/microservices/skaffold.yaml](examples/microservices/skaffold.yaml)
- [examples/nodejs/skaffold.yaml](examples/nodejs/skaffold.yaml)
- [examples/structure-tests/skaffold.yaml](examples/structure-tests/skaffold.yaml)
- [examples/tagging-with-environment-variables/skaffold.yaml](examples/tagging-with-environment-variables/skaffold.yaml)
- [integration/examples/microservices/leeroy-web/kubernetes/deployment.yaml](integration/examples/microservices/leeroy-web/kubernetes/deployment.yaml)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



Skaffold is a command-line tool that facilitates continuous development for Kubernetes applications. It handles the workflow for building, pushing, and deploying applications, allowing developers to focus more on application code rather than the deployment process.

This page provides a high-level overview of Skaffold's architecture, core components, and how they interact. For specific details about configuration options, see [Configuration System](#2), build processes, see [Build System](#3), or deployment mechanisms, see [Deployment System](#4).

## Core Architecture

Skaffold follows a modular, pipeline-based architecture that enables flexibility and extensibility while maintaining a simple user experience.

### Diagram: Skaffold Core Architecture

```mermaid
flowchart TD
    CLI["CLI Commands"] --> Runner
    
    subgraph "Core System"
        Runner["SkaffoldRunner"] --> Builder
        Runner --> Deployer
        Runner --> Tester
        Runner --> StatusChecker
        Runner --> Syncer
        
        Builder --> LocalBuilder["Local Docker"]
        Builder --> GCBBuilder["Google Cloud Build"]
        Builder --> ClusterBuilder["Cluster/Kaniko"]
        Builder --> OtherBuilders["Other Builders\n(Jib, Bazel, Buildpacks)"]
        
        Deployer --> KubectlDeployer
        Deployer --> HelmDeployer
        Deployer --> KustomizeDeployer
        
        StatusChecker --> ResourceMonitor["Resource Health Monitor"]
    end
    
    subgraph "Configuration"
        SkaffoldConfig["skaffold.yaml"] --> BuildConfig
        SkaffoldConfig --> DeployConfig
        SkaffoldConfig --> Profiles
        Runner --- SkaffoldConfig
    end
    
    subgraph "Event System"
        Runner --> EventHandler
        EventHandler --> gRPCServer["API Server (gRPC/HTTP)"]
    end
```

Sources: [pkg/skaffold/runner/runner.go:40-96](https://github.com/GoogleContainerTools/skaffold/blob/main/pkg/skaffold/runner/runner.go), [cmd/skaffold/app/cmd/cmd.go:66-204](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/cmd.go)

### Core Components

The Skaffold architecture consists of several key components:

1. **SkaffoldRunner**: The central orchestrator that manages the build, test, deploy, and monitoring processes. It implements the `Runner` interface defined in [pkg/skaffold/runner/runner.go:44-64](), which includes methods like `Build()`, `Deploy()`, `Dev()`, `Test()`, and more.

2. **Builder**: Responsible for building container images using different technologies:
   - Local Docker daemon
   - Google Cloud Build
   - Kaniko (in-cluster building)
   - Jib (for Java applications)
   - Bazel
   - Cloud Native Buildpacks

3. **Deployer**: Handles deployment to Kubernetes using:
   - kubectl
   - Helm
   - Kustomize

4. **Tester**: Runs tests against built images.

5. **StatusChecker**: Verifies the health of deployed resources.

6. **Configuration System**: Parses and processes the `skaffold.yaml` file.

7. **Event System**: Provides real-time updates about the pipeline process.

Sources: [pkg/skaffold/runner/runner.go:66-96](https://github.com/GoogleContainerTools/skaffold/blob/main/pkg/skaffold/runner/runner.go), [pkg/skaffold/config/options.go:33-112](https://github.com/GoogleContainerTools/skaffold/blob/main/pkg/skaffold/config/options.go)

## Command Line Interface

Skaffold provides several commands for different development workflows. The main commands are organized into groups:

### Diagram: Skaffold Command Structure

```mermaid
flowchart TD
    Skaffold["skaffold"]
    
    subgraph "End-to-End Pipelines"
        Run["run\nFull pipeline execution"]
        Dev["dev\nContinuous development"]
        Debug["debug\nDebugging applications"]
    end
    
    subgraph "Pipeline Building Blocks"
        Build["build\nBuild artifacts"]
        Test["test\nTest artifacts"]
        Deploy["deploy\nDeploy artifacts"]
        Render["render\nGenerate manifests"]
        Apply["apply\nApply manifests"]
        Delete["delete\nRemove deployments"]
        Verify["verify\nVerify deployments"]
    end
    
    subgraph "Project Setup"
        Init["init\nNew project setup"]
        Config["config\nManage configuration"]
    end
    
    Skaffold --> Run
    Skaffold --> Dev
    Skaffold --> Debug
    
    Skaffold --> Build
    Skaffold --> Test
    Skaffold --> Deploy
    Skaffold --> Render
    Skaffold --> Apply
    Skaffold --> Delete
    Skaffold --> Verify
    
    Skaffold --> Init
    Skaffold --> Config
```

Sources: [cmd/skaffold/app/cmd/cmd.go:156-204](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/cmd.go)

### Key Commands

1. **End-to-End Pipelines**:
   - `skaffold run`: Run the entire pipeline once (build, test, deploy)
   - `skaffold dev`: Continuous development with file watching and rebuilding
   - `skaffold debug`: Similar to dev but with debugging enabled

2. **Pipeline Building Blocks**:
   - `skaffold build`: Build and tag artifacts
   - `skaffold test`: Test built artifacts
   - `skaffold deploy`: Deploy pre-built artifacts
   - `skaffold render`: Generate Kubernetes manifests
   - `skaffold apply`: Apply manifests to a cluster
   - `skaffold delete`: Remove deployed resources

3. **Other Commands**:
   - `skaffold init`: Initialize a Skaffold project
   - `skaffold diagnose`: Troubleshoot configuration issues
   - `skaffold config`: Manage global configuration

Each command has various flags for customization, defined in [cmd/skaffold/app/cmd/flags.go:72-741](). Common flags include:
- `--filename, -f`: Path to Skaffold config file
- `--profile, -p`: Activate specific profiles
- `--namespace, -n`: Kubernetes namespace
- `--default-repo, -d`: Default image repository

Sources: [cmd/skaffold/app/cmd/cmd.go:72-204](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/cmd.go), [cmd/skaffold/app/cmd/flags.go:72-741](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/flags.go)

## Development Workflow

Skaffold supports various development workflows, with the most common being the continuous development loop using `skaffold dev`.

### Diagram: Skaffold Development Loop

```mermaid
flowchart TD
    Start["skaffold dev"] --> InitialBuild["Initial Build"]
    InitialBuild --> InitialDeploy["Initial Deploy"]
    InitialDeploy --> Watch["Watch for Changes"]
    
    Watch --> FileChange["File Change Detected"]
    FileChange --> ChangeEvaluation["Evaluate Change Type"]
    
    ChangeEvaluation -->|"Small Change\n(Sync eligible)"| FileSync["Sync Files Directly to Pod"]
    ChangeEvaluation -->|"Build Required"| IncrementalBuild["Rebuild Artifact"]
    
    FileSync --> Watch
    
    IncrementalBuild --> IncrementalDeploy["Update Deployment"]
    IncrementalDeploy --> Watch
    
    subgraph "Monitoring"
        Watch --> LogStreaming["Stream Container Logs"]
        Watch --> PortForwarding["Port Forwarding"]
        Watch --> StatusChecking["Resource Status Monitoring"]
    end
```

Sources: [cmd/skaffold/app/cmd/dev.go:44-99](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/dev.go), [pkg/skaffold/runner/runner_test.go:273-284](https://github.com/GoogleContainerTools/skaffold/blob/main/pkg/skaffold/runner/runner_test.go)

### Key Development Features

1. **File Watching**: Skaffold monitors your workspace for file changes using either polling or filesystem notifications (controlled by `--trigger` flag).

2. **Intelligent Rebuilds**: Only rebuilds affected artifacts when source files change.

3. **Fast File Synchronization**: For certain types of changes, Skaffold can sync files directly to containers without rebuilding.

4. **Live Updates**: Continuous redeployment, log streaming, and port forwarding.

5. **Event Notifications**: Real-time updates about the status of builds, deployments, and more.

The development workflow can be customized using flags like:
- `--auto-build`: Control whether builds happen automatically (default: true)
- `--auto-deploy`: Control whether deployments happen automatically (default: true)
- `--auto-sync`: Control whether file syncing happens automatically (default: true)

Sources: [cmd/skaffold/app/cmd/flags.go:454-488](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/flags.go), [cmd/skaffold/app/cmd/dev.go:44-99](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/dev.go)

## Configuration System

Skaffold uses a YAML configuration file (typically `skaffold.yaml`) to define the build, test, and deployment process.

### Example Configurations

Here are simple examples of Skaffold configurations for different scenarios:

**Basic configuration with Docker build and kubectl deploy**:
```yaml
apiVersion: skaffold/v4beta13
kind: Config
build:
  artifacts:
  - image: skaffold-example
manifests:
  rawYaml:
  - k8s-pod.yaml
```

Sources: [examples/getting-started/skaffold.yaml:1-9](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/getting-started/skaffold.yaml)

**Helm-based deployment**:
```yaml
apiVersion: skaffold/v4beta13
kind: Config
build:
  artifacts:
  - image: skaffold-helm
deploy:
  helm:
    releases:
    - name: skaffold-helm
      chartPath: charts
```

Sources: [examples/helm-deployment/skaffold.yaml:1-11](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/helm-deployment/skaffold.yaml)

**Kaniko in-cluster building**:
```yaml
apiVersion: skaffold/v4beta13
kind: Config
build:
  artifacts:
    - image: skaffold-example
      kaniko:
        cache: {}
  cluster:
    pullSecretName: e2esecret
manifests:
  rawYaml:
  - k8s-*
```

Sources: [examples/kaniko/skaffold.yaml:1-13](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/kaniko/skaffold.yaml)

### Configuration Components

1. **Build**: Defines how to build artifacts (Docker, Jib, Bazel, etc.)
2. **Test**: Configures testing of built artifacts
3. **Deploy**: Specifies how to deploy (kubectl, Helm, Kustomize)
4. **Profiles**: Define environment-specific overrides
5. **Port Forwarding**: Configure port forwarding for local access
6. **File Synchronization**: Define sync rules for fast development

Sources: [examples/microservices/skaffold.yaml:1-34](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/microservices/skaffold.yaml), [examples/hot-reload/skaffold.yaml:1-39](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/hot-reload/skaffold.yaml)

## Build Pipeline

The build pipeline is responsible for building container images for your application.

### Diagram: Skaffold Build Pipeline

```mermaid
flowchart TD
    BuildCommand["skaffold build"] --> Runner
    
    Runner --> |"Creates"| BuildConfig
    BuildConfig --> |"Configures"| Builder
    
    Builder --> |"Executes"| BuilderImplementation
    
    subgraph "Builders"
        BuilderImplementation --> Docker["Local Docker"]
        BuilderImplementation --> GCB["Google Cloud Build"]
        BuilderImplementation --> Kaniko["Cluster/Kaniko"]
        BuilderImplementation --> Jib["Jib (Java)"]
        BuilderImplementation --> Bazel["Bazel"]
        BuilderImplementation --> Buildpacks["Cloud Native Buildpacks"]
        BuilderImplementation --> Custom["Custom Script"]
    end
    
    Builder --> |"Creates"| Artifacts["Built Artifacts"]
    Artifacts --> |"Pushed to"| Registry["Container Registry"]
    
    Runner --> |"Uses"| Tagger
    Tagger --> |"Generates"| ImageTags
    
    subgraph "Taggers"
        ImageTags --> GitCommit["Git Commit"]
        ImageTags --> DateTimeTagger["Date & Time"]
        ImageTags --> SHA256["SHA256"]
        ImageTags --> EnvTemplate["Environment Template"]
    end
```

Sources: [cmd/skaffold/app/cmd/build.go:42-108](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/build.go), [examples/tagging-with-environment-variables/skaffold.yaml:1-12](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/tagging-with-environment-variables/skaffold.yaml)

### Key Build Features

1. **Multiple Builder Types**:
   - Docker: Uses local Docker daemon
   - Google Cloud Build: Remote building in Google Cloud
   - Kaniko: In-cluster building without Docker daemon
   - Jib: Optimized for Java applications
   - Bazel: Uses Bazel build system
   - Cloud Native Buildpacks: OCI-compliant container images

2. **Flexible Tagging Strategies**:
   - Git tags
   - SHA256 hashes
   - Date/time-based tags
   - Environment variable templates

3. **Build Caching**: Optimizes builds by reusing cached layers

4. **Build Artifacts**: Output of the build process that can be passed to deployment

5. **Cross-Platform Building**: Support for multi-architecture builds

Sources: [examples/jib/skaffold.yaml:1-13](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/jib/skaffold.yaml), [examples/bazel/skaffold.yaml:1-22](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/bazel/skaffold.yaml)

## Deployment Pipeline

The deployment pipeline takes built artifacts and deploys them to Kubernetes clusters.

### Diagram: Skaffold Deployment Pipeline

```mermaid
flowchart TD
    DeployCommand["skaffold deploy"] --> Runner
    
    Runner --> |"Renders"| Manifests
    
    Runner --> |"Creates"| DeployConfig
    DeployConfig --> |"Configures"| Deployer
    
    Deployer --> |"Executes"| DeployerImplementation
    
    subgraph "Deployers"
        DeployerImplementation --> Kubectl["kubectl"]
        DeployerImplementation --> Helm["Helm"]
        DeployerImplementation --> Kustomize["Kustomize"]
    end
    
    Kubectl --> |"Applies"| KubernetesManifests["Kubernetes Manifests"]
    Helm --> |"Renders & Applies"| HelmCharts["Helm Charts"]
    Kustomize --> |"Builds & Applies"| KustomizeBase["Kustomize Base"]
    
    KubernetesManifests --> K8sAPI["Kubernetes API"]
    HelmCharts --> K8sAPI
    KustomizeBase --> K8sAPI
    
    Runner --> |"Uses"| StatusChecker
    StatusChecker --> |"Verifies"| DeployedResources["Deployed Resources"]
```

Sources: [cmd/skaffold/app/cmd/deploy.go:33-63](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/deploy.go), [examples/kustomize/skaffold.yaml:1-7](https://github.com/GoogleContainerTools/skaffold/blob/main/examples/kustomize/skaffold.yaml)

### Key Deployment Features

1. **Multiple Deployer Types**:
   - kubectl: Direct application of Kubernetes manifests
   - Helm: Deployment using Helm charts
   - Kustomize: Customized deployment using Kustomize

2. **Manifest Generation**: Skaffold can generate Kubernetes manifests from various sources

3. **Resource Health Checking**: Validates that deployed resources reach a healthy state

4. **Deployment Options**:
   - Namespace selection
   - Custom labels
   - Force recreate
   - Status check timeout configuration

5. **Cleanup**: Ability to remove deployed resources

Sources: [cmd/skaffold/app/cmd/delete.go:34-62](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/delete.go), [cmd/skaffold/app/cmd/deploy.go:33-63](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/deploy.go)

## End-to-End Workflow

The `skaffold run` command provides an end-to-end workflow that builds, tests, and deploys your application in a single step.

### Diagram: Skaffold Run Workflow

```mermaid
flowchart LR
    RunCommand["skaffold run"] --> Build["Build Artifacts"]
    Build --> Test["Test Artifacts"]
    Test --> Render["Render Manifests"]
    Render --> Deploy["Deploy to Cluster"]
    Deploy --> StatusCheck["Check Resource Status"]
```

Sources: [cmd/skaffold/app/cmd/run.go:33-76](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/run.go)

The `run` command executes each phase in sequence:
1. Build artifacts using the configured builder
2. Test the built artifacts (if tests are configured)
3. Render Kubernetes manifests
4. Deploy the manifests to the target cluster
5. Check the status of deployed resources

This provides a simple way to execute the entire pipeline in CI/CD environments or for one-off deployments.

## Integration with CI/CD

Skaffold can be integrated into CI/CD pipelines in several ways:

1. **Using `skaffold run`**: Simple integration that executes the entire pipeline

2. **Using individual commands**:
   - `skaffold build --file-output=build.json`: Build and capture artifact metadata
   - `skaffold deploy --build-artifacts=build.json`: Deploy using pre-built artifacts
   - `skaffold render | kubectl apply -f -`: Render and apply in separate steps

3. **GitOps workflow**:
   - `skaffold render --output=manifests.yaml`: Generate hydrated manifests
   - Commit manifests to a Git repository
   - `skaffold apply manifests.yaml`: Apply the manifests in the target environment

This separation of concerns allows for flexible CI/CD pipeline construction with proper artifact promotion and versioning.

Sources: [docs-v2/content/en/docs/workflows/ci-cd.md:1-135](https://github.com/GoogleContainerTools/skaffold/blob/main/docs-v2/content/en/docs/workflows/ci-cd.md)

## Diagnostic Tools

Skaffold provides several diagnostic tools to help troubleshoot issues and understand the configuration:

1. **skaffold diagnose**: Analyze the configuration and print detailed information
2. **skaffold config**: Manage and view global configuration
3. **skaffold version**: Display version information

These tools help diagnose issues and provide insights into how Skaffold is processing your configuration.

Sources: [cmd/skaffold/app/cmd/diagnose.go:51-131](https://github.com/GoogleContainerTools/skaffold/blob/main/cmd/skaffold/app/cmd/diagnose.go)

---

