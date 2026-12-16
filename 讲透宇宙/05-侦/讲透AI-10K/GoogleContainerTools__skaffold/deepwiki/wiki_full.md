# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)
- [testutil/util.go](testutil/util.go)

</details>



This page describes Skaffold's overall system architecture, focusing on how `SkaffoldRunner` orchestrates the major subsystems and how they interact during pipeline execution.

## Overview

Skaffold is organized as a client-side tool with no server-side components. The architecture centers on the `SkaffoldRunner` struct, which orchestrates all pipeline operations. The system follows a layered design with clear separation between:

1. **User Interface Layer**: CLI commands, RPC API, and IDE integrations
2. **Core Orchestration Layer**: `SkaffoldRunner` and pipeline coordination
3. **Build System**: Multiple builders (local, GCB, cluster) and artifact types
4. **Deploy System**: Multiple deployers (kubectl, Helm, Kustomize)
5. **Support Systems**: Caching, file syncing, monitoring, and logging

The design is interface-driven, allowing pluggable implementations for builders, deployers, and other components.

## High-Level System Architecture

### System Components and Relationships

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Cobra Commands<br/>cmd/skaffold/app/cmd"]
        RPC["gRPC Server<br/>pkg/skaffold/server"]
    end
    
    subgraph "Core Orchestration"
        Runner["SkaffoldRunner<br/>pkg/skaffold/runner"]
        RunContext["runcontext.RunContext<br/>Configuration + Options"]
        Intents["Intents<br/>Build/Sync/Deploy flags"]
    end
    
    subgraph "Build Subsystem"
        BuilderMux["build.BuilderMux"]
        LocalBuild["LocalBuild<br/>Docker daemon"]
        GCBBuild["GoogleCloudBuild<br/>Remote GCB"]
        ClusterBuild["ClusterDetails<br/>Kaniko in-cluster"]
        Cache["cache.Cache<br/>Artifact caching"]
    end
    
    subgraph "Deploy Subsystem"
        Renderer["renderer.Renderer<br/>Manifest generation"]
        Deployer["deploy.Deployer<br/>Deployment"]
        StatusMonitor["status.Monitor<br/>Health checks"]
    end
    
    subgraph "Support Subsystem"
        Syncer["sync.Syncer<br/>File sync"]
        Tester["test.Tester<br/>Test execution"]
        Monitor["filemon.Monitor<br/>File watching"]
        Logger["log.Logger<br/>Log aggregation"]
    end
    
    CLI --> Runner
    RPC --> Runner
    Runner --> RunContext
    Runner --> Intents
    Runner --> BuilderMux
    Runner --> Renderer
    Runner --> Deployer
    Runner --> StatusMonitor
    Runner --> Syncer
    Runner --> Tester
    Runner --> Monitor
    Runner --> Logger
    
    BuilderMux --> LocalBuild
    BuilderMux --> GCBBuild
    BuilderMux --> ClusterBuild
    BuilderMux --> Cache
```

**Key Architecture Principles:**
- **Client-side only**: No server-side components required
- **Interface-based design**: `Builder`, `Deployer`, `Renderer` interfaces enable pluggability
- **Configuration-driven**: `SkaffoldConfig` from `skaffold.yaml` drives all behavior
- **Event-driven**: RPC server streams events for IDE/UI integration

Sources: [pkg/skaffold/runner/runner.go:67-91](), [pkg/skaffold/runner/new.go:45-191](), [cmd/skaffold/app/cmd/cmd.go:65-202]()

## SkaffoldRunner: Central Orchestrator

The `SkaffoldRunner` struct is the core orchestration component that coordinates all subsystems.

### SkaffoldRunner Structure

```mermaid
classDiagram
    class SkaffoldRunner {
        +Builder builder
        +Pruner pruner
        +test.Tester tester
        +renderer.Renderer renderer
        +deploy.Deployer deployer
        +verify.Verifier verifier
        +filemon.Monitor monitor
        +cache.Cache cache
        +runcontext.RunContext runCtx
        +Intents intents
        +build.ArtifactStore artifactStore
        +Build() []graph.Artifact
        +Deploy() error
        +Dev() error
        +Render() ManifestListByConfig
        +Test() error
    }
    
    class Builder {
        <<interface>>
        +Build(artifacts) []graph.Artifact
    }
    
    class Deployer {
        <<interface>>
        +Deploy(artifacts, manifests) error
    }
    
    class Renderer {
        <<interface>>
        +Render(artifacts) ManifestListByConfig
    }
    
    SkaffoldRunner --> Builder
    SkaffoldRunner --> Deployer
    SkaffoldRunner --> Renderer
```

**SkaffoldRunner Responsibilities:**
- Initializes all pipeline components based on configuration
- Manages build artifacts through `ArtifactStore`
- Coordinates execution flow for different commands (run, dev, build, deploy)
- Tracks user intents for interactive dev mode
- Manages file monitoring and change detection
- Handles cleanup and pruning operations

Sources: [pkg/skaffold/runner/runner.go:67-91](), [pkg/skaffold/runner/new.go:172-190]()

## Major Subsystems

### 1. User Interface Layer

The user interface layer provides three ways to interact with Skaffold:

**CLI Commands** (`cmd/skaffold/app/cmd`):
- Primary interface using Cobra command framework
- Commands: `run`, `dev`, `build`, `deploy`, `debug`, `render`, `delete`
- Each command calls `withRunner()` which creates `SkaffoldRunner`
- Processes flags and environment variables (`SkaffoldOptions`)

**RPC API** (`pkg/skaffold/server`):
- gRPC and HTTP endpoints for programmatic control
- Streams real-time events (build, deploy, sync status)
- Supports manual triggers for build/sync/deploy in dev mode
- Used by IDE integrations (VS Code, IntelliJ)

```mermaid
graph LR
    subgraph "CLI Entry Points"
        NewCmdRun["NewCmdRun()"]
        NewCmdDev["NewCmdDev()"]
        NewCmdBuild["NewCmdBuild()"]
        NewCmdDeploy["NewCmdDeploy()"]
    end
    
    NewCmdRun --> withRunner["withRunner()"]
    NewCmdDev --> withRunner
    NewCmdBuild --> withRunner
    NewCmdDeploy --> withRunner
    
    withRunner --> createNewRunner["createNewRunner()"]
    createNewRunner --> NewForConfig["runner.NewForConfig()"]
    NewForConfig --> SkaffoldRunner["SkaffoldRunner"]
    
    subgraph "RPC Interface"
        Initialize["server.Initialize()"]
        SetBuildCallback["server.SetBuildCallback()"]
        EventStream["Event Stream API"]
    end
    
    Initialize --> SkaffoldRunner
```

Sources: [cmd/skaffold/app/cmd/cmd.go:65-202](), [cmd/skaffold/app/cmd/runner.go:48-78](), [cmd/skaffold/app/cmd/run.go:33-75](), [cmd/skaffold/app/cmd/dev.go:36-99]()

### 2. Configuration System

The configuration system processes `skaffold.yaml` files through multiple stages:

**Configuration Loading Flow:**
1. Parse YAML using `parser.GetConfigSet()`
2. Detect and upgrade schema version if needed
3. Apply profile overlays based on activation criteria
4. Set default values for missing fields
5. Validate final configuration

**Key Configuration Structures:**

| Struct | Purpose | Location |
|--------|---------|----------|
| `SkaffoldConfig` | Root configuration object | [pkg/skaffold/schema/latest/config.go:37-55]() |
| `Pipeline` | Build/Test/Deploy/Render phases | [pkg/skaffold/schema/latest/config.go:71-95]() |
| `BuildConfig` | Artifact definitions and tag policy | [pkg/skaffold/schema/latest/config.go:218-244]() |
| `DeployConfig` | Deployment configuration | [pkg/skaffold/schema/latest/config.go:733-889]() |
| `Profile` | Environment-specific overrides | [pkg/skaffold/schema/latest/config.go:891-919]() |

```mermaid
graph TD
    skaffoldYAML["skaffold.yaml"] --> ParseConfigSet["parser.GetConfigSet()"]
    ParseConfigSet --> SchemaVersion["Detect apiVersion"]
    SchemaVersion --> Upgrade["schema.Upgrade()"]
    Upgrade --> ApplyProfiles["schema.ApplyProfiles()"]
    ApplyProfiles --> SetDefaults["defaults.Set()"]
    SetDefaults --> Validate["validation.Process()"]
    Validate --> RunContext["runcontext.RunContext"]
```

**Profile Activation:**
Profiles can be activated by:
- Command match (e.g., `command: dev`)
- Environment variables (e.g., `env: ENV=production`)
- Kubernetes context (e.g., `kubeContext: prod-cluster`)
- Manual selection via `--profile` flag

Sources: [pkg/skaffold/schema/latest/config.go:37-55](), [pkg/skaffold/schema/defaults/defaults.go:45-119](), [pkg/skaffold/schema/profiles.go:44-68](), [cmd/skaffold/app/cmd/runner.go:80-105]()

### 3. Build System

The build system creates container images from source code. It's organized as a three-layer architecture:

**Build Pipeline Selection** (`BuildType`):
- **LocalBuild**: Uses local Docker daemon
- **GoogleCloudBuild**: Remote builds on Google Cloud Build
- **Cluster**: In-cluster builds using Kaniko

**Artifact Builders** (artifact-specific build logic):
- `DockerArtifact`: Dockerfile-based builds
- `JibArtifact`: Java builds using Jib (Maven/Gradle)
- `BuildpackArtifact`: Cloud Native Buildpacks
- `KanikoArtifact`: Dockerfile builds in Kubernetes
- `BazelArtifact`: Bazel-based builds
- `CustomArtifact`: User-defined build scripts
- `KoArtifact`: Go builds using ko

**Build Orchestration:**

```mermaid
graph TB
    BuilderMux["build.BuilderMux<br/>Artifact routing"] --> PipelineBuilder["build.PipelineBuilder<br/>Per-pipeline builder"]
    
    PipelineBuilder --> LocalBuilder["LocalBuilder<br/>pkg/skaffold/build/local"]
    PipelineBuilder --> GCBBuilder["GoogleCloudBuilder<br/>pkg/skaffold/build/gcb"]
    PipelineBuilder --> ClusterBuilder["ClusterBuilder<br/>pkg/skaffold/build/cluster"]
    
    LocalBuilder --> DockerAPI["Docker API"]
    GCBBuilder --> CloudBuildAPI["Cloud Build API"]
    ClusterBuilder --> KanikoPod["Kaniko Pod"]
    
    subgraph "Shared Components"
        Tagger["tag.Tagger<br/>Image tagging"]
        Cache["cache.Cache<br/>Build cache"]
        SourceDeps["graph.SourceDependenciesCache<br/>Dependency tracking"]
    end
    
    PipelineBuilder --> Tagger
    PipelineBuilder --> Cache
    PipelineBuilder --> SourceDeps
```

**Build Process Flow:**
1. Compute artifact hash (dependencies + configuration)
2. Check cache for existing image
3. Build missing artifacts in dependency order
4. Apply tagging policy (gitCommit, sha256, etc.)
5. Push to registry (if needed)
6. Store in `ArtifactStore` for deployment

Sources: [pkg/skaffold/runner/new.go:146-156](), [pkg/skaffold/schema/latest/config.go:218-244](), [pkg/skaffold/schema/latest/config.go:345-488](), [pkg/skaffold/build/cluster/kaniko.go:50-128]()

### 4. Deploy System

The deploy system handles manifest rendering and deployment to Kubernetes.

**Two-Stage Process:**
1. **Render**: Generate/transform Kubernetes manifests
2. **Deploy**: Apply manifests to cluster and monitor status

**Renderer Implementations:**
- `kubectl.Renderer`: Raw YAML manifests with image replacement
- `helm.Renderer`: Helm chart rendering with `helm template`
- `kustomize.Renderer`: Kustomize overlay application

**Deployer Implementations:**
- `kubectl.Deployer`: Direct `kubectl apply` with diffing
- `helm.Deployer`: Helm install/upgrade operations (legacy)
- `kustomize.Deployer`: Renders with Kustomize then deploys with kubectl
- `kpt.Deployer`: kpt-based deployment

```mermaid
graph TB
    Renderer["renderer.Renderer"] --> Generate["Generate Manifests"]
    Generate --> Transform["Transform<br/>- Image replacement<br/>- Label addition<br/>- Platform affinity"]
    Transform --> Validate["Validate<br/>- YAML syntax<br/>- K8s schema"]
    Validate --> ManifestList["manifest.ManifestListByConfig"]
    
    ManifestList --> Deployer["deploy.Deployer"]
    Deployer --> Apply["Apply to Cluster"]
    Apply --> WaitDeletions["Wait for Deletions"]
    WaitDeletions --> StatusCheck["status.Monitor<br/>Health checks"]
    
    StatusCheck --> ResourceStatus["Check Pod/Deployment status"]
    ResourceStatus --> Complete["Deployment Complete"]
```

**Status Monitoring:**
The `status.Monitor` watches deployed resources until they reach steady state:
- Pods: Running/Ready status
- Deployments: Available replicas
- StatefulSets: Ready replicas
- Jobs: Completion status

Sources: [pkg/skaffold/runner/new.go:82-92](), [pkg/skaffold/schema/latest/config.go:745-889](), [pkg/skaffold/runner/runner.go:51-53]()

### 5. Support Systems

**File Synchronization** (`pkg/skaffold/sync`):
- Syncs changed files directly to running containers
- Avoids full image rebuilds for source code changes
- Three strategies: manual (user-defined), inferred (from Dockerfile), auto (Jib/Buildpacks)

**File Monitoring** (`pkg/skaffold/filemon`):
- Watches filesystem for changes using fsnotify (Linux/Mac) or polling (Windows)
- Triggers rebuild/sync/redeploy based on changed files
- Integrated with dev mode for continuous development

**Caching** (`pkg/skaffold/build/cache`):
- Computes artifact hashes from dependencies and configuration
- Stores build results to avoid unnecessary rebuilds
- Supports local cache file and remote registry lookup

**Event System** (`pkg/skaffold/event`):
- Publishes events for all pipeline stages
- Consumed by RPC API, log files, and terminal output
- Event types: Build, Deploy, Test, StatusCheck, PortForward, FileSync

Sources: [pkg/skaffold/runner/runner.go:67-91](), [pkg/skaffold/build/cache/retrieve.go:40-128]()

## Component Interactions

### Runner Initialization and Component Creation

When a Skaffold command executes, `NewForConfig()` creates the `SkaffoldRunner` and initializes all subsystems:

```mermaid
graph TB
    NewForConfig["runner.NewForConfig()"] --> CreateTagger["tag.NewTaggerMux()"]
    NewForConfig --> CreateCache["cache.NewCache()"]
    NewForConfig --> CreateRenderer["GetRenderer()"]
    NewForConfig --> CreateDeployer["GetDeployer()"]
    NewForConfig --> CreateBuilder["build.NewBuilderMux()"]
    NewForConfig --> CreateVerifier["GetVerifier()"]
    NewForConfig --> CreateTester["getTester()"]
    NewForConfig --> CreateMonitor["filemon.NewMonitor()"]
    
    CreateBuilder --> LocalBuild["Local Builder"]
    CreateBuilder --> GCBBuild["GCB Builder"]
    CreateBuilder --> ClusterBuild["Cluster Builder"]
    
    CreateDeployer --> KubectlDep["kubectl.Deployer"]
    CreateDeployer --> HelmDep["helm.Deployer"]
    CreateDeployer --> KustomizeDep["kustomize.Deployer"]
    
    subgraph "SkaffoldRunner"
        AllComponents["All initialized components"]
    end
    
    CreateTagger --> AllComponents
    CreateCache --> AllComponents
    CreateRenderer --> AllComponents
    CreateDeployer --> AllComponents
    CreateBuilder --> AllComponents
    CreateVerifier --> AllComponents
    CreateTester --> AllComponents
    CreateMonitor --> AllComponents
```

**Initialization Order Matters:**
1. Tagger created first (needed for artifact naming)
2. Cache and dependency tracking
3. Renderer (manifest generation)
4. Deployer (deployment logic)
5. Builder created last (may depend on deployment target to determine push behavior)

Sources: [pkg/skaffold/runner/new.go:45-191]()

## Pipeline Execution Flows

### Run Command: Build-Test-Deploy Pipeline

The `skaffold run` command executes a one-time build-test-deploy pipeline:

```mermaid
sequenceDiagram
    participant CLI as NewCmdRun
    participant Runner as SkaffoldRunner
    participant Builder as builder.Build
    participant Tester as tester.Test
    participant Renderer as renderer.Render
    participant Deployer as deployer.Deploy
    participant Status as status.Monitor
    
    CLI->>Runner: withRunner()
    Note over Runner: NewForConfig() creates runner
    
    CLI->>Runner: Build(ctx, out, artifacts)
    Runner->>Builder: Build(ctx, tags, artifacts)
    Note over Builder: Check cache, build missing
    Builder-->>Runner: []graph.Artifact
    
    Runner->>Tester: Test(ctx, artifacts)
    Tester-->>Runner: error or nil
    
    CLI->>Runner: Render(ctx, out, artifacts)
    Runner->>Renderer: Render(ctx, out, artifacts)
    Note over Renderer: Generate manifests, replace images
    Renderer-->>Runner: ManifestListByConfig
    
    CLI->>Runner: DeployAndLog(ctx, out, artifacts, manifests)
    Runner->>Deployer: Deploy(ctx, out, artifacts, manifests)
    Note over Deployer: kubectl apply / helm install
    Deployer-->>Runner: error or nil
    
    Runner->>Status: Check(ctx, out)
    Note over Status: Wait for pods/deployments ready
    Status-->>Runner: error or nil
```

Sources: [cmd/skaffold/app/cmd/run.go:45-75]()

### Dev Command: Continuous Development Loop

The `skaffold dev` command starts a continuous loop with file watching:

```mermaid
graph TB
    DevCmd["NewCmdDev.runDev()"] --> InitialDeploy["Initial Build + Deploy"]
    InitialDeploy --> StartMonitor["Start File Monitor"]
    
    StartMonitor --> WatchLoop["WatchForChanges()"]
    
    WatchLoop --> FileChange["Detect File Change"]
    FileChange --> Classify["Classify Change"]
    
    Classify --> |"Syncable"| SyncPath["File Sync Path"]
    Classify --> |"Build"| BuildPath["Rebuild Path"]
    Classify --> |"Config"| ReloadPath["Config Reload"]
    
    SyncPath --> SyncExec["syncer.Sync()"]
    SyncExec --> |"kubectl cp / exec"| Pod["Running Pods"]
    Pod --> WatchLoop
    
    BuildPath --> RebuildArtifacts["builder.Build()"]
    RebuildArtifacts --> Redeploy["deployer.Deploy()"]
    Redeploy --> StatusCheck["status.Monitor"]
    StatusCheck --> WatchLoop
    
    ReloadPath --> ErrorConfigChanged["Return ErrorConfigurationChanged"]
    ErrorConfigChanged --> RecreateRunner["Recreate Runner with new config"]
    RecreateRunner --> InitialDeploy
    
    subgraph "Intent Control"
        Intents["Intents<br/>autoBuild/autoSync/autoDeploy"]
        RPCCallbacks["RPC Callbacks<br/>Manual triggers"]
    end
    
    Intents -.-> BuildPath
    Intents -.-> SyncPath
    Intents -.-> Redeploy
    RPCCallbacks -.-> Intents
```

**Dev Mode Features:**
- **File Sync**: Fast updates without rebuild (for source code changes)
- **Incremental Builds**: Only rebuild changed artifacts
- **Port Forwarding**: Automatic local access to services
- **Log Streaming**: Aggregate logs from all containers
- **Manual Triggers**: RPC API allows manual build/sync/deploy via IDE

Sources: [cmd/skaffold/app/cmd/dev.go:44-99](), [pkg/skaffold/runner/new.go:193-227]()

## Key Interfaces and Abstractions

Skaffold's pluggability comes from interface-based design. The main interfaces are:

### Core Pipeline Interfaces

| Interface | Location | Implementations | Purpose |
|-----------|----------|-----------------|---------|
| `runner.Runner` | [pkg/skaffold/runner/runner.go:44-64]() | `SkaffoldRunner` | Orchestrates full pipeline |
| `build.Builder` | pkg/skaffold/build | `LocalBuilder`, `GoogleCloudBuilder`, `ClusterBuilder` | Builds container images |
| `build.PipelineBuilder` | pkg/skaffold/build | Per-pipeline builder | Per-config build execution |
| `deploy.Deployer` | pkg/skaffold/deploy | `kubectl.Deployer`, `helm.Deployer`, `kustomize.Deployer` | Deploys to Kubernetes |
| `renderer.Renderer` | pkg/skaffold/render/renderer | `kubectl.Renderer`, `helm.Renderer` | Generates manifests |
| `test.Tester` | pkg/skaffold/test | `FullTester` | Runs tests on images |
| `tag.Tagger` | pkg/skaffold/tag | `GitTagger`, `ShaTagger`, etc. | Tags images |
| `cache.Cache` | pkg/skaffold/build/cache | `cache` implementation | Caches build artifacts |

### Supporting Interfaces

| Interface | Purpose |
|-----------|---------|
| `sync.Syncer` | Syncs files to running containers |
| `filemon.Monitor` | Watches files for changes |
| `status.Monitor` | Monitors deployment health |
| `log.Logger` | Aggregates container logs |
| `graph.ArtifactGraph` | Tracks artifact dependencies |

**Design Principles:**
- Interfaces enable testing with mocks (see `runner_test.go`)
- Each component can be swapped without affecting others
- Configuration determines which implementations are used

Sources: [pkg/skaffold/runner/runner.go:44-64](), [pkg/skaffold/runner/runner.go:67-91](), [pkg/skaffold/runner/runner_test.go:117-127]()

## Interfaces and Extension Points

Skaffold's architecture is designed to be extensible through interfaces. The main interfaces that enable plugging in different implementations include:

| Interface | Purpose | Implementations |
|-----------|---------|-----------------|
| `runner.Runner` | Orchestrates the pipeline | `SkaffoldRunner` |
| `build.Builder` | Builds container images | `LocalBuilder`, `GoogleCloudBuilder`, `ClusterBuilder` |
| `deploy.Deployer` | Deploys to Kubernetes | `KubectlDeployer`, `HelmDeployer`, `KustomizeDeployer` |
| `test.Tester` | Tests artifacts | `TestRunner` |
| `sync.Syncer` | Syncs files to containers | `Syncer` |
| `filemon.Monitor` | Watches for file changes | `fsNotifyMonitor` |

Sources: [pkg/skaffold/runner/runner.go:44-64](), [pkg/skaffold/runner/runner_test.go:63-82](), [pkg/skaffold/runner/runner_test.go:124-127]()

## Lifecycle Phases and Constants

Skaffold defines distinct phases in its execution lifecycle:

```mermaid
graph LR
    Init["Init"] --> Build["Build"]
    Build --> Test["Test"]
    Test --> Render["Render"]
    Render --> Deploy["Deploy"]
    Deploy --> StatusCheck["StatusCheck"]
    StatusCheck --> PortForward["PortForward"]
    
    subgraph "Dev Loop"
        DevInit["DevInit"] --> Sync["Sync"]
        Sync --> DevLoop["DevLoop"]
        DevLoop --> Build
    end
    
    subgraph "Cleanup"
        Cleanup["Cleanup"] --> End["End"]
    end
```

Sources: [pkg/skaffold/constants/constants.go:23-37]()

## Configuration Model

The core of Skaffold's configuration is represented by the `SkaffoldConfig` struct:

```mermaid
classDiagram
    class SkaffoldConfig {
        +String APIVersion
        +String Kind
        +Metadata Metadata
        +Pipeline Pipeline
        +Profile[] Profiles
    }
    
    class Pipeline {
        +BuildConfig Build
        +TestCase[] Test
        +RenderConfig Render
        +DeployConfig Deploy
        +PortForwardResource[] PortForward
    }
    
    class BuildConfig {
        +Artifact[] Artifacts
        +TagPolicy TagPolicy
        +BuildType BuildType
    }
    
    class DeployConfig {
        +DeployType DeployType
        +StatusCheckDeadlineSeconds int
    }
    
    SkaffoldConfig -- Pipeline
    Pipeline -- BuildConfig
    Pipeline -- DeployConfig
```

Sources: [pkg/skaffold/schema/latest/config.go:37-55](), [pkg/skaffold/schema/latest/config.go:71-95]()

## Execution Flow

The diagram below illustrates how the execution flows through Skaffold's architecture during a typical operation:

```mermaid
flowchart TD
    CLI["CLI Command\nEntry Point"] --> Config["Parse Config"]
    Config --> RunContext["Create RunContext"]
    RunContext --> Runner["Create Runner"]
    
    Runner --> Command["Execute Command\n(build/test/deploy/dev)"]
    
    Command --> |"If build"| Build["Builder.Build()"]
    Command --> |"If test"| Test["Tester.Test()"]
    Command --> |"If deploy"| Render["Renderer.Render()"]
    Render --> Deploy["Deployer.Deploy()"]
    
    Build --> |"Artifacts"| Tag["Apply Tag Policy"]
    Tag --> |"Tagged Artifacts"| Test
    Test --> |"Tested Artifacts"| Render
    
    Deploy --> |"Deployed Resources"| StatusCheck["StatusChecker.Check()"]
    StatusCheck --> |"If enabled"| PortForward["PortForwarder.Start()"]
    
    subgraph "Dev Loop Process"
        DevMode["Dev Mode"] --> InitialBuild["Initial Build/Deploy"]
        InitialBuild --> WatchFiles["Watch Files"]
        WatchFiles --> |"Changes"| HandleChanges["Handle Changes"]
        HandleChanges --> |"Rebuild/Sync/Redeploy"| WatchFiles
    end
```

Sources: [cmd/skaffold/app/cmd/run.go:45-75](), [cmd/skaffold/app/cmd/dev.go:44-99](), [pkg/skaffold/runner/runner_test.go:254-262]()

## Conclusion

Skaffold's architecture is built around a modular, pipeline-based approach that supports various build, test, and deployment methods. The central `SkaffoldRunner` orchestrates the workflow, while each component is defined through interfaces that allow for various implementations. This design enables Skaffold to be flexible and extensible, supporting a wide range of Kubernetes development workflows.

The event system provides real-time updates, making Skaffold suitable for integration with IDEs and CI/CD systems. The development loop provides a seamless experience for continuous development by automatically rebuilding and redeploying applications based on file changes.

---

# Page: Workflow and Execution

# Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)
- [testutil/util.go](testutil/util.go)

</details>



This page explains the typical development workflows with Skaffold, including how the build, deploy, dev, and debug modes operate. It provides an overview of how Skaffold's command pipeline model works in practice and how the different commands relate to each other. For information about how to configure Skaffold, see [Configuration System](#2).

## Core Workflow Commands

Skaffold supports several workflow commands that form the foundation of how developers interact with the tool:

| Command | Description | Common Use Case |
|---------|-------------|-----------------|
| `skaffold run` | Runs the entire pipeline once (build, test, deploy) | Continuous integration pipelines, one-off deployments |
| `skaffold dev` | Continuous development loop with file watching | Local development, iterative coding |
| `skaffold debug` | Like dev mode but configured for debugging | Troubleshooting and debugging application code |
| `skaffold build` | Only builds and tags artifacts | Building images without deployment |
| `skaffold deploy` | Deploy pre-built artifacts | Deploying to different environments |
| `skaffold render` | Generate Kubernetes manifests | GitOps workflows, reviews of manifests |
| `skaffold delete` | Remove deployed resources | Cleanup resources |

Sources:
- [cmd/skaffold/app/cmd/cmd.go:154-204](cmd/skaffold/app/cmd/cmd.go:154-204)
- [cmd/skaffold/app/cmd/build.go:42-64](cmd/skaffold/app/cmd/build.go:42-64)
- [cmd/skaffold/app/cmd/dev.go:34-42](cmd/skaffold/app/cmd/dev.go:34-42)
- [cmd/skaffold/app/cmd/run.go:32-42](cmd/skaffold/app/cmd/run.go:32-42)
- [cmd/skaffold/app/cmd/deploy.go:32-42](cmd/skaffold/app/cmd/deploy.go:32-42)

## Command Flow Diagram

```mermaid
flowchart TD
    subgraph "Command Entry Points"
        run["skaffold run"]
        dev["skaffold dev"]
        debug["skaffold debug"]
        build["skaffold build"]
        deploy["skaffold deploy"]
        render["skaffold render"]
        delete["skaffold delete"]
    end

    subgraph "Pipeline Stages"
        buildStage["Build Stage"]
        testStage["Test Stage"]
        renderStage["Render Stage"]
        deployStage["Deploy Stage"]
        statusCheckStage["Status Check Stage"]
    end

    run --> buildStage
    run --> testStage
    run --> renderStage
    run --> deployStage
    run --> statusCheckStage

    dev --> |"Initial Run"| buildStage
    dev --> |"Initial Run"| testStage
    dev --> |"Initial Run"| renderStage
    dev --> |"Initial Run"| deployStage
    dev --> |"Initial Run"| statusCheckStage
    dev --> |"Then"| devLoop["Dev Loop"]

    debug --> dev

    build --> buildStage
    build --> testStage

    deploy --> |"Uses Pre-built Artifacts"| renderStage
    deploy --> deployStage
    deploy --> statusCheckStage

    render --> |"Optional Build"| buildStage
    render --> renderStage

    delete --> |"Render to find resources"| renderStage
    delete --> cleanup["Cleanup Resources"]
```

Sources:
- [cmd/skaffold/app/cmd/run.go:44-76](cmd/skaffold/app/cmd/run.go:44-76)
- [cmd/skaffold/app/cmd/dev.go:44-99](cmd/skaffold/app/cmd/dev.go:44-99)
- [cmd/skaffold/app/cmd/debug.go:51-57](cmd/skaffold/app/cmd/debug.go:51-57)
- [cmd/skaffold/app/cmd/deploy.go:44-62](cmd/skaffold/app/cmd/deploy.go:44-62)
- [cmd/skaffold/app/cmd/render.go:53-84](cmd/skaffold/app/cmd/render.go:53-84)

## Runner Implementation

All Skaffold commands use the `SkaffoldRunner` which implements the `Runner` interface. This component orchestrates the entire workflow by delegating to specialized components for building, testing, rendering, and deploying.

```mermaid
classDiagram
    class Runner {
        <<interface>>
        +Build()
        +Test()
        +Deploy()
        +DeployAndLog()
        +Render()
        +Dev()
        +Cleanup()
        +Prune()
    }

    class SkaffoldRunner {
        -Builder
        -Pruner
        -tester
        -renderer
        -deployer
        -verifier
        -monitor
        -listener
        -changeSet
        -runCtx
        +Dev()
        +Build()
        +Test()
        +Deploy()
        +DeployAndLog()
        +Render()
    }

    Runner <|.. SkaffoldRunner
```

Sources:
- [pkg/skaffold/runner/runner.go:43-64](pkg/skaffold/runner/runner.go:43-64)
- [pkg/skaffold/runner/runner.go:66-91](pkg/skaffold/runner/runner.go:66-91)

## Build-Deploy Pipeline

The fundamental workflow in Skaffold is the build-deploy pipeline, which is executed in full during `skaffold run`. This pipeline consists of several stages:

```mermaid
flowchart TD
    subgraph "Build Phase"
        buildArtifacts["Build Artifacts"]
        tagImages["Tag Images"]
        pushImages["Push Images (optional)"]
    end

    subgraph "Test Phase"
        runTests["Run Tests"]
    end

    subgraph "Render Phase"
        renderManifests["Render Kubernetes Manifests"]
    end

    subgraph "Deploy Phase"
        deployToCluster["Deploy to Cluster"]
        portForward["Port Forward (optional)"]
        streamLogs["Stream Logs (optional)"]
    end

    subgraph "Status Check Phase"
        waitForReadiness["Wait for Resource Readiness"]
    end

    buildArtifacts --> tagImages --> pushImages
    pushImages --> runTests
    runTests --> renderManifests
    renderManifests --> deployToCluster
    deployToCluster --> portForward
    deployToCluster --> streamLogs
    deployToCluster --> waitForReadiness
```

Sources:
- [cmd/skaffold/app/cmd/run.go:44-76](cmd/skaffold/app/cmd/run.go:44-76)
- [pkg/skaffold/runner/render.go:36-73](pkg/skaffold/runner/render.go:36-73)

## Development Loop

The development loop is the most distinctive workflow in Skaffold, implemented by the `skaffold dev` command. It sets up a continuous development environment that watches for file changes and automatically rebuilds, tests, and deploys as needed.

```mermaid
flowchart TD
    startDev["skaffold dev"]
    initialBuild["Initial Build"]
    initialTest["Initial Test"]
    initialRender["Initial Render"]
    initialDeploy["Initial Deploy"]
    
    watchFiles["Watch Files for Changes"]
    fileChanged["File Changed"]
    
    evaluateChange["Evaluate Change"]
    needsSync{"Can Sync?"}
    needsRebuild{"Needs Rebuild?"}
    needsRedeploy{"Needs Redeploy?"}
    
    syncFiles["Sync Files Directly to Pods"]
    rebuild["Rebuild Affected Artifact"]
    retest["Retest Affected Artifact"]
    rerender["Re-render Manifests"]
    redeploy["Redeploy to Cluster"]
    
    startDev --> initialBuild --> initialTest --> initialRender --> initialDeploy --> watchFiles
    
    watchFiles --> fileChanged --> evaluateChange
    
    evaluateChange --> needsSync
    needsSync -->|"Yes"| syncFiles --> watchFiles
    needsSync -->|"No"| needsRebuild
    
    needsRebuild -->|"Yes"| rebuild --> retest --> needsRedeploy
    needsRebuild -->|"No"| needsRedeploy
    
    needsRedeploy -->|"Yes"| rerender --> redeploy --> watchFiles
    needsRedeploy -->|"No"| watchFiles
```

Sources:
- [pkg/skaffold/runner/dev.go:237-457](pkg/skaffold/runner/dev.go:237-457)
- [pkg/skaffold/runner/dev.go:50-233](pkg/skaffold/runner/dev.go:50-233)

## File Synchronization

One of Skaffold's key features for fast iteration is file synchronization. When a file change is detected, Skaffold determines if it can update the file directly in the running container rather than rebuilding the image and redeploying.

```mermaid
flowchart TD
    subgraph "File Sync Detection"
        fileChange["File Change Detected"]
        determineAction["Determine Action"]
        canSync{"Can Sync?"}
    end

    subgraph "Sync Process"
        createItem["Create Sync Item"]
        syncChange["Sync Change to Container"]
        copyFile["Copy File to Container"]
        deleteFile["Delete File from Container"]
    end

    fileChange --> determineAction --> canSync
    canSync -->|"Yes"| createItem
    canSync -->|"No"| rebuild["Trigger Rebuild"]
    
    createItem --> syncChange
    syncChange --> |"Added/Modified"| copyFile
    syncChange --> |"Deleted"| deleteFile
```

Sources:
- [pkg/skaffold/sync/sync.go:55-187](pkg/skaffold/sync/sync.go:55-187)
- [pkg/skaffold/sync/sync.go:276-303](pkg/skaffold/sync/sync.go:276-303)
- [pkg/skaffold/sync/types.go:28-63](pkg/skaffold/sync/types.go:28-63)

## Change Management

The `ChangeSet` struct is a crucial part of the development loop. It tracks what artifacts need to be rebuilt, resynced, retested, or redeployed based on file changes.

```mermaid
classDiagram
    class ChangeSet {
        -needsRebuild []*latest.Artifact
        -rebuildTracker map[string]*latest.Artifact
        -needsResync []*sync.Item
        -resyncTracker map[string]*sync.Item
        -needsRetest map[string]bool
        -needsRedeploy bool
        -needsReload bool
        +NeedsRebuild() []*latest.Artifact
        +NeedsResync() []*sync.Item
        +NeedsRedeploy() bool
        +NeedsRetest() map[string]bool
        +NeedsReload() bool
        +AddRebuild(*latest.Artifact)
        +AddResync(*sync.Item)
        +AddRetest(*latest.Artifact)
        +Redeploy()
        +ResetBuild()
        +ResetSync()
        +ResetDeploy()
        +ResetTest()
    }
```

Sources:
- [pkg/skaffold/runner/changeset.go:24-114](pkg/skaffold/runner/changeset.go:24-114)

## Command Line Behavior

Skaffold's workflow is heavily influenced by command-line flags. Here's an overview of some important flags that affect workflow behavior:

| Flag | Command(s) | Description | Default |
|------|------------|-------------|---------|
| `--cache-artifacts` | dev, build, run, debug, render | Enable caching of artifacts | true |
| `--no-prune` | dev, run, debug | Skip removing built images | false |
| `--cleanup` | dev, run, debug | Delete deployments after dev or debug mode is interrupted | true |
| `--tail` | dev, run, debug, deploy, apply | Stream logs from deployed objects | true (dev, debug), false (others) |
| `--port-forward` | dev, run, deploy, debug, verify, exec | Enable port forwarding | off, user (dev), debug (debug) |
| `--trigger` | dev, debug | How change detection is triggered | notify |
| `--auto-build` | dev, debug | Automatically build on changes | true (dev), false (debug) |
| `--auto-sync` | dev, debug | Automatically sync on changes | true (dev), false (debug) |
| `--auto-deploy` | dev, debug | Automatically deploy on changes | true (dev), false (debug) |

Sources:
- [cmd/skaffold/app/cmd/flags.go:127-149](cmd/skaffold/app/cmd/flags.go:127-149)
- [cmd/skaffold/app/cmd/flags.go:245-266](cmd/skaffold/app/cmd/flags.go:245-266)
- [cmd/skaffold/app/cmd/flags.go:275-301](cmd/skaffold/app/cmd/flags.go:275-301)
- [cmd/skaffold/app/cmd/flags.go:455-501](cmd/skaffold/app/cmd/flags.go:455-501)

## Debug Workflow

The `skaffold debug` command is similar to `skaffold dev` but is optimized for debugging. It sets default values for the auto-triggers to `false` to avoid disrupting debug sessions.

```mermaid
flowchart TD
    startDebug["skaffold debug"]
    applyTransforms["Apply Debugging Transforms"]
    runDev["Run Dev Mode"]
    
    startDebug --> applyTransforms
    applyTransforms --> runDev
```

The main differences between debug and dev modes:

1. Debug mode sets `--auto-build`, `--auto-sync`, and `--auto-deploy` to `false` by default
2. Debug mode applies special transformations to Kubernetes manifests to enable debugging
3. Debug mode configures port forwarding for debugging protocols

Sources:
- [cmd/skaffold/app/cmd/debug.go:32-57](cmd/skaffold/app/cmd/debug.go:32-57)
- [cmd/skaffold/app/cmd/flags.go:464-501](cmd/skaffold/app/cmd/flags.go:464-501)

## Custom Resource Testing Workflow

Skaffold implements testing and verification of deployed applications through the `Test` and `Verify` phases:

```mermaid
flowchart LR
    subgraph "Test Phase"
        testArtifact["Test Built Artifacts"]
        runTests["Run Test Cases"]
    end
    
    subgraph "Verify Phase"
        verifyDeployment["Verify Deployed Resources"]
        waitForReadiness["Wait for Resource Readiness"]
        customTests["Run Custom Verification Tests"]
    end
    
    buildComplete["Build Complete"] --> testArtifact --> runTests
    deployComplete["Deploy Complete"] --> verifyDeployment --> waitForReadiness --> customTests
```

Sources:
- [pkg/skaffold/runner/runner.go:58-60](pkg/skaffold/runner/runner.go:58-60)

## Artifacts and Dependency Management

Skaffold manages artifacts and their dependencies through the development workflow:

```mermaid
flowchart LR
    subgraph "Artifact Build Graph"
        a1["Artifact A"] --> a2["Artifact B"]
        a1 --> a3["Artifact C"]
        a2 --> a4["Artifact D"]
    end
    
    subgraph "Change Detection"
        fileChange["File Change"]
        detectAffected["Detect Affected Artifacts"]
        buildOrder["Determine Build Order"]
    end
    
    fileChange --> detectAffected --> buildOrder
    buildOrder --> a1
```

During the development loop, Skaffold constructs a dependency graph of artifacts to ensure they are built in the correct order when changes are detected.

Sources:
- [pkg/skaffold/runner/dev.go:459-471](pkg/skaffold/runner/dev.go:459-471)

## CI/CD Integration

Skaffold commands can be combined to create flexible CI/CD pipelines:

```mermaid
flowchart TD
    subgraph "CI Pipeline"
        buildStage["skaffold build --file-output=build.json"]
        testStage["skaffold test --build-artifacts=build.json"]
    end
    
    subgraph "CD Pipeline"
        renderStage["skaffold render --build-artifacts=build.json"]
        reviewStage["Review Rendered Manifests"]
        deployStage["skaffold deploy --build-artifacts=build.json"]
    end
    
    buildStage --> testStage
    testStage --> renderStage
    renderStage --> reviewStage
    reviewStage --> deployStage
```

Sources:
- [cmd/skaffold/app/cmd/build.go:47-53](cmd/skaffold/app/cmd/build.go:47-53)
- [cmd/skaffold/app/cmd/deploy.go:35-38](cmd/skaffold/app/cmd/deploy.go:35-38)
- [docs-v2/content/en/docs/workflows/ci-cd.md:27-36](docs-v2/content/en/docs/workflows/ci-cd.md:27-36)

## Continuous Development Workflow

The continuous development workflow implemented by `skaffold dev` is the core strength of Skaffold. Here's a detailed look at how the development loop handles file changes:

```mermaid
flowchart TD
    subgraph "Initialization"
        startDev["skaffold dev"]
        initialPhases["Run Initial Build, Test, Deploy"]
        setupMonitor["Set Up File Monitor"]
        registerDeps["Register Dependencies to Watch"]
    end

    subgraph "Change Detection"
        fileChange["File Change Detected"]
        evalChange["Evaluate Change Type"]
        buildDep{"Build Dependency?"}
        syncableChange{"Syncable?"}
        testDep{"Test Dependency?"}
        deployDep{"Deploy Dependency?"}
        configChange{"Config File Change?"}
    end

    subgraph "Action"
        addRebuild["Add to Rebuild Set"]
        addResync["Add to Resync Set"]
        addRetest["Add to Retest Set"]
        markRedeploy["Mark for Redeploy"]
        markReload["Mark for Reload"]
        doChangeSet["Process Change Set"]
    end

    startDev --> initialPhases --> setupMonitor --> registerDeps
    registerDeps --> fileChange

    fileChange --> evalChange
    evalChange --> buildDep
    buildDep -->|"Yes"| syncableChange
    syncableChange -->|"Yes"| addResync
    syncableChange -->|"No"| addRebuild
    buildDep -->|"No"| testDep
    testDep -->|"Yes"| addRetest
    testDep -->|"No"| deployDep
    deployDep -->|"Yes"| markRedeploy
    deployDep -->|"No"| configChange
    configChange -->|"Yes"| markReload

    addRebuild --> doChangeSet
    addResync --> doChangeSet
    addRetest --> doChangeSet
    markRedeploy --> doChangeSet
    markReload --> doChangeSet
```

Sources:
- [pkg/skaffold/runner/dev.go:237-457](pkg/skaffold/runner/dev.go:237-457)
- [pkg/skaffold/runner/dev.go:50-233](pkg/skaffold/runner/dev.go:50-233)

## Intents System

Skaffold's development loop also uses an "intents" system that allows controlling which actions should be performed. The intents system is particularly useful for integrating with IDEs or other tools that want to trigger specific actions.

```mermaid
classDiagram
    class Intents {
        -buildIntents bool
        -syncIntents bool
        -deployIntents bool
        +GetIntents() (bool, bool, bool)
        +GetIntentsAttrs() (bool, bool, bool)
        +SetBuildIntent(bool)
        +SetSyncIntent(bool)
        +SetDeployIntent(bool)
        +ResetBuild()
        +ResetSync()
        +ResetDeploy()
        +Reset()
    }
```

The intents system is controlled through command line flags like `--auto-build`, `--auto-sync`, and `--auto-deploy`, which determine whether each action happens automatically or requires explicit triggering.

Sources:
- [pkg/skaffold/runner/runner_test.go:584-676](pkg/skaffold/runner/runner_test.go:584-676)
- [cmd/skaffold/app/cmd/flags.go:462-501](cmd/skaffold/app/cmd/flags.go:462-501)

## Summary

Skaffold's workflow model provides a flexible foundation for different development and deployment scenarios:

1. **One-off deployments** via `skaffold run` - builds, tests, and deploys in one step
2. **Continuous development** via `skaffold dev` - watches for changes and updates automatically
3. **Debugging** via `skaffold debug` - like dev mode but configured for debugging
4. **CI/CD pipelines** via individual commands like `build`, `test`, `render`, and `deploy`

The development loop in `skaffold dev` is particularly powerful, offering:

- Fast file synchronization for quick iterations
- Intelligent rebuild detection for changed dependencies
- Automatic deployment upon successful builds
- Log streaming and port forwarding for easy access to applications

Skaffold's flexible workflow enables developers to work efficiently in both local development and production deployment scenarios.

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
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
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)

</details>



The Skaffold Configuration System manages how Skaffold is configured via its YAML configuration files, supporting versioning, defaults, and environment-specific profiles. This document explains how Skaffold loads, validates, and processes configurations to drive the build, test, deploy, and development workflows.

## Configuration File Structure

Skaffold uses a YAML-based configuration file (typically named `skaffold.yaml`) with a versioned schema. The current schema version is defined in [pkg/skaffold/schema/latest/config.go:29]() as `skaffold/v4beta13`. Each configuration file must specify an `apiVersion` and `kind`, followed by configuration sections for different pipeline phases.

### Basic Configuration Example

```yaml
apiVersion: skaffold/v4beta13
kind: Config
metadata:
  name: example-app
build:
  artifacts:
  - image: my-app
    context: .
deploy:
  kubectl: {}
manifests:
  rawYaml:
  - k8s/*.yaml
profiles:
- name: prod
  build:
    artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile.prod
```

### SkaffoldConfig Structure

**Diagram: SkaffoldConfig Schema Hierarchy**
```mermaid
classDiagram
    class SkaffoldConfig {
        +string APIVersion
        +string Kind
        +Metadata Metadata
        +ConfigDependency[] Dependencies
        +Pipeline Pipeline
        +Profile[] Profiles
    }
    
    class Pipeline {
        +BuildConfig Build
        +TestCase[] Test
        +RenderConfig Render
        +DeployConfig Deploy
        +PortForwardResource[] PortForward
        +ResourceSelectorConfig ResourceSelector
        +VerifyTestCase[] Verify
        +Action[] CustomActions
    }
    
    class Profile {
        +string Name
        +Pipeline Pipeline
        +JSONPatch[] Patches
        +Activation[] Activation
        +bool RequiresAllActivations
    }
    
    class Metadata {
        +string Name
        +map~string,string~ Labels
        +map~string,string~ Annotations
    }
    
    SkaffoldConfig --> Pipeline
    SkaffoldConfig --> Profile
    SkaffoldConfig --> Metadata
```

The `SkaffoldConfig` type is defined in [pkg/skaffold/schema/latest/config.go:37-55]() and serves as the root configuration object. The embedded `Pipeline` field [pkg/skaffold/schema/latest/config.go:70-95]() contains the core build, test, render, and deploy configuration.

Sources: [pkg/skaffold/schema/latest/config.go:29-55](), [pkg/skaffold/schema/latest/config.go:70-95]()

## Configuration Processing Pipeline

Skaffold processes configuration files through a multi-stage pipeline before executing commands. The entry point is `ParseConfig()` in [pkg/skaffold/schema/versions.go](), which orchestrates the entire process.

**Diagram: Configuration Processing Pipeline**
```mermaid
flowchart TD
    A["ParseConfig()"] --> B["parseYAML()"]
    B --> C["detectVersion()"]
    C --> D{"Version\nRecognized?"}
    D -->|No| E["Return Error"]
    D -->|Yes| F["Unmarshal to version-specific struct"]
    F --> G["UpgradeToLatest()"]
    G --> H["defaults.Set()"]
    H --> I["Schema Validation"]
    I --> J["ApplyProfiles()"]
    J --> K["defaults.SetDefaultRenderer()"]
    K --> L["defaults.SetDefaultDeployer()"]
    L --> M["SkaffoldConfig ready"]
    
    style A fill:#e1f5ff
    style M fill:#e1ffe1
```

### Processing Stages

1. **YAML Parsing**: `parseYAML()` reads the multi-document YAML file and extracts individual configurations.

2. **Version Detection**: The `apiVersion` field is examined to determine the schema version. The version must match one of the entries in `AllVersions` [pkg/skaffold/schema/versions.go:109]().

3. **Schema Upgrade**: If the configuration uses an older schema version, `UpgradeToLatest()` automatically upgrades it through a chain of upgrade functions. Each version defines an `Upgrade()` function that transforms the configuration to the next version.

4. **Default Values**: The `defaults.Set()` function [pkg/skaffold/schema/defaults/defaults.go:46]() walks through the configuration and applies defaults:
   - `defaultToLocalBuild()` sets local builder if no builder specified
   - `setDefaultTagger()` sets Git tagger if no tag policy specified
   - `setDefaultLogsConfig()` sets log prefix to "container"
   - Per-artifact defaults for workspace, sync, and builder-specific settings

5. **Profile Application**: `ApplyProfiles()` [pkg/skaffold/schema/profiles.go:44]() selects and applies profiles based on activation criteria and CLI flags.

6. **Deployer/Renderer Defaults**: If no deployer is specified, `SetDefaultDeployer()` adds a kubectl deployer. If no renderer is specified, `SetDefaultRenderer()` adds raw YAML with default paths.

Sources: [pkg/skaffold/schema/versions.go:202-236](), [pkg/skaffold/schema/defaults/defaults.go:45-118](), [pkg/skaffold/schema/profiles.go:42-67]()

## Version Management

Skaffold maintains backward compatibility through automatic schema upgrades. The system supports all schema versions from `v1alpha1` through `v4beta13` (the current latest version).

**Diagram: Schema Version Upgrade Chain**
```mermaid
flowchart LR
    A["v1alpha1"] --> B["v1alpha2"]
    B --> C["..."]
    C --> D["v2beta29"]
    D --> E["v3alpha1"]
    E --> F["v3"]
    F --> G["v4beta1"]
    G --> H["..."]
    H --> I["v4beta13\n(latest.Version)"]
    
    style I fill:#e1ffe1
```

### Version Detection and Upgrade

When a configuration is parsed:

1. **Version Extraction**: The `APIVersion` struct [pkg/skaffold/schema/versions.go:114-116]() extracts the version string from the YAML.

2. **Version Registry**: The `AllVersions` variable [pkg/skaffold/schema/versions.go:109]() contains all supported schema versions, combining `SchemaVersionsV1` (skaffold v1.x executables, API versions v1alpha* through v2beta29) and `SchemaVersionsV2` (skaffold v2.x executables, API versions v3* through v4beta*).

3. **Upgrade Path**: Each schema version implements an `Upgrade()` function that transforms the configuration to the next version. The `UpgradeToLatest()` function [pkg/skaffold/schema/versions.go]() chains these upgrades together.

4. **Validation**: Version strings are validated using regex patterns:
   - `V1Pattern`: `skaffold/v[12]((alpha|beta)\d+)?` [pkg/skaffold/schema/versions.go:110]()
   - `V2Pattern`: `skaffold/v[34]((alpha|beta)\d+)?` [pkg/skaffold/schema/versions.go:111]()

### Example Version Upgrade

```yaml
# Old configuration
apiVersion: skaffold/v2beta8
kind: Config
deploy:
  kubectl:
    manifests:
    - k8s/*.yaml
```

After parsing and upgrade:
```yaml
# Upgraded to v4beta13
apiVersion: skaffold/v4beta13
kind: Config
manifests:
  rawYaml:
  - k8s/*.yaml
deploy:
  kubectl: {}
```

Note the structural change: older versions combined manifest specification with the deployer, while newer versions separate `manifests` (rendering) from `deploy` (deployment).

Sources: [pkg/skaffold/schema/versions.go:108-196](), [pkg/skaffold/schema/versions.go:202-236]()

## Default Configuration Values

The `defaults.Set()` function [pkg/skaffold/schema/defaults/defaults.go:46]() applies sensible defaults to minimize required configuration. This function is called after schema upgrades but before profile application.

**Diagram: Default Value Application Flow**
```mermaid
flowchart TD
    A["defaults.Set()"] --> B["defaultToLocalBuild()"]
    A --> C["setDefaultTagger()"]
    A --> D["setDefaultLogsConfig()"]
    A --> E["setHelmDefaults()"]
    
    A --> F["For each artifact in Build.Artifacts"]
    F --> G["setDefaultWorkspace()"]
    F --> H["setDefaultSync()"]
    F --> I{"Build.Cluster\n!= nil?"}
    I -->|Yes| J["defaultToKanikoArtifact()"]
    I -->|No| K["defaultToDockerArtifact()"]
    
    J & K --> L["setDockerArtifactDefaults()\nor setKanikoArtifactDefaults()\netc."]
    
    A --> M["withCloudBuildConfig()"]
    M --> N["setDefaultCloudBuildDockerImage()"]
    M --> O["setDefaultCloudBuildMavenImage()"]
    M --> P["setDefaultCloudBuildKanikoImage()"]
    
    A --> Q["withClusterConfig()"]
    Q --> R["setDefaultClusterNamespace()"]
    Q --> S["setDefaultClusterTimeout()"]
    Q --> T["setDefaultClusterPullSecret()"]
```

### Build Configuration Defaults

| Default | Value | Condition |
|---------|-------|-----------|
| Build Type | `LocalBuild` | No build type specified |
| Tag Policy | `GitTagger` | No tag policy specified |
| Concurrency | `1` | Local build with artifacts |
| Logs Prefix | `"container"` | Always applied |

### Artifact-Specific Defaults

| Artifact Type | Defaults Applied |
|--------------|------------------|
| **Docker** | `DockerfilePath`: `"Dockerfile"` [pkg/skaffold/schema/defaults/defaults.go:283]() |
| **Kaniko** | `Image`: `kaniko.DefaultImage`<br/>`DockerfilePath`: `"Dockerfile"`<br/>`InitImage`: `constants.DefaultBusyboxImage`<br/>`DigestFile`: `/dev/termination-log`<br/>`CopyMaxRetries`: `3`<br/>`CopyTimeout`: `"5m"`<br/>`BuildContextCompressionLevel`: `1` |
| **Custom** | `Dependencies.Paths`: `["."]` [pkg/skaffold/schema/defaults/defaults.go:260-264]() |
| **Buildpacks** | `ProjectDescriptor`: `"project.toml"`<br/>`Dependencies.Paths`: `["."]`<br/>`Builder`: `"gcr.io/buildpacks/builder:v1"` (if no builder or buildpacks specified)<br/>`TrustBuilder`: `true`<br/>`Sync.Auto`: `true` [pkg/skaffold/schema/defaults/defaults.go:267-280]() |

### Cluster Build Defaults

When using cluster builds (`build.cluster`), several Kubernetes-related defaults are set:

- **Namespace**: Determined from current Kubernetes context via `currentNamespace()` [pkg/skaffold/schema/defaults/defaults.go:319-326]()
- **Timeout**: `"20m"` (kaniko.DefaultTimeout)
- **Pull Secret Mount Path**: `"/secret"` (kaniko.DefaultSecretMountPath) [pkg/skaffold/schema/defaults/defaults.go:335]()
- **Artifact Type**: Automatically converts Docker artifacts to Kaniko artifacts [pkg/skaffold/schema/defaults/defaults.go:59-63]()

### Google Cloud Build Defaults

| Image Type | Default Image |
|-----------|---------------|
| Docker | `"gcr.io/cloud-builders/docker"` |
| Maven | `"gcr.io/cloud-builders/mvn"` |
| Gradle | `"gcr.io/cloud-builders/gradle"` |
| Kaniko | `kaniko.DefaultImage` |
| Pack | `"gcr.io/k8s-skaffold/pack"` |
| Ko | `"gcr.io/k8s-skaffold/skaffold"` |

### Sync Defaults

If `sync` is specified but empty:
- **Jib/Buildpacks**: `Sync.Auto` set to `true`
- **Other builders**: `Sync.Infer` set to `["**/*"]` [pkg/skaffold/schema/defaults/defaults.go:290-303]()

Sources: [pkg/skaffold/schema/defaults/defaults.go:45-462](), [pkg/skaffold/constants/constants.go:39-93](), [pkg/skaffold/build/kaniko/types.go:19-59]()

## Profile System

Profiles enable environment-specific configuration overrides without duplicating the entire configuration. The profile system is implemented in [pkg/skaffold/schema/profiles.go]().

### Profile Structure

```yaml
profiles:
- name: production
  activation:
  - kubeContext: prod-.*
  - env: ENVIRONMENT=prod
  requiresAllActivations: false  # default: OR logic
  build:
    artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile.prod
  patches:
  - op: replace
    path: /build/artifacts/0/docker/buildArgs/OPTIMIZE
    value: "true"
```

### Profile Activation

**Diagram: Profile Activation Logic**
```mermaid
flowchart TD
    A["ApplyProfiles()"] --> B["profilesByName()"]
    B --> C{"opts.ProfileAutoActivation?"}
    C -->|true| D["activatedProfiles()"]
    C -->|false| E["Skip auto-activation"]
    
    D --> F["For each profile in Profiles[]"]
    F --> G{"profile.RequiresAllActivations?"}
    
    G -->|true| H["isAllActivationsTriggered()"]
    G -->|false| I["isAnyActivationTriggered()"]
    
    H --> J{"All Activation[]\nconditions true?"}
    I --> K{"Any Activation[]\ncondition true?"}
    
    J -->|Yes| L["Add to activated"]
    K -->|Yes| L
    J -->|No| M["Skip profile"]
    K -->|No| M
    
    E --> N["Add namedProfiles from CLI"]
    L --> N
    
    N --> O{"Profile name\nstarts with '-'?"}
    O -->|Yes| P["Remove from activated"]
    O -->|No| Q["Add to activated"]
    
    P --> R["For each activated profile"]
    Q --> R
    
    R --> S["applyProfile()"]
    S --> T["overlayProfileField()"]
    S --> U["Apply JSONPatches"]
```

### Activation Conditions

Each `Activation` entry [pkg/skaffold/schema/latest/config.go]() can specify:

| Condition | Match Logic | Example |
|-----------|-------------|---------|
| `command` | Regex match against CLI command | `command: dev` matches `skaffold dev` |
| `env` | Regex match against environment variable | `env: ENV=prod` requires `$ENV` matches `prod` |
| `kubeContext` | Regex match against Kubernetes context | `kubeContext: gke_.*` matches GKE clusters |

The matching logic is handled by:
- `isCommand()` [pkg/skaffold/schema/profiles.go:226-232]()
- `isEnv()` [pkg/skaffold/schema/profiles.go:202-224]()
- `isKubeContext()` [pkg/skaffold/schema/profiles.go:234-250]()

### Profile Application Methods

**1. Field Overlay**

The `overlayProfileField()` function [pkg/skaffold/schema/profiles.go:400-467]() uses reflection to merge profile fields into the base configuration:

```yaml
# Base configuration
build:
  artifacts:
  - image: app

# Profile
profiles:
- name: dev
  build:
    tagPolicy:
      sha256: {}
```

Result: Profile's `tagPolicy` replaces base's tag policy.

**2. JSON Patches**

Profiles can apply RFC 6902 JSON Patches for surgical modifications:

```yaml
profiles:
- name: optimize
  patches:
  - op: add
    path: /build/artifacts/0/docker/buildArgs/OPTIMIZE
    value: "true"
  - op: replace
    path: /deploy/statusCheckDeadlineSeconds
    value: 300
  - op: remove
    path: /deploy/logs
```

Supported operations: `add`, `remove`, `replace`, `copy`, `move`, `test` [pkg/skaffold/schema/profiles.go:278-295]()

### Profile Selection CLI

Profiles can be:
- **Auto-activated**: Based on activation conditions (when `--profile-auto-activation=true`, which is the default)
- **Explicitly activated**: `skaffold dev --profile=dev,testing`
- **Explicitly deactivated**: `skaffold dev --profile=-unwanted` [pkg/skaffold/schema/profiles.go:118-124]()

### Activation Logic Modes

The `RequiresAllActivations` field controls whether activation conditions use AND or OR logic:

| Value | Logic | Behavior |
|-------|-------|----------|
| `false` (default) | OR | Profile activates if **any** condition matches |
| `true` | AND | Profile activates only if **all** conditions match |

Implementation: `isAnyActivationTriggered()` vs `isAllActivationsTriggered()` [pkg/skaffold/schema/profiles.go:148-185]()

Sources: [pkg/skaffold/schema/profiles.go:42-467](), [pkg/skaffold/schema/latest/config.go]()

## Kubernetes Context Integration

Skaffold integrates with Kubernetes contexts for context-aware configuration and profile activation.

### Context Resolution

**Diagram: Kubernetes Context Resolution**
```mermaid
flowchart TD
    A["isKubeContext() check"] --> B{"opts.KubeContext\n!= empty?"}
    B -->|Yes| C["Use CLI --kube-context flag"]
    B -->|No| D["kubectx.CurrentConfig()"]
    D --> E["Read kubeconfig file"]
    E --> F["Extract CurrentContext"]
    
    C --> G["Regex match against\nactivation.KubeContext"]
    F --> G
    
    G --> H{"Match?"}
    H -->|Yes| I["Activate profile"]
    H -->|No| J["Skip profile"]
```

### Context-Based Defaults

The Kubernetes context affects several default behaviors:

**Namespace Resolution** [pkg/skaffold/schema/defaults/defaults.go:318-333]():
```go
func setDefaultClusterNamespace(cluster *latest.ClusterDetails) error {
    if cluster.Namespace == "" {
        ns, err := currentNamespace()  // reads from kubeconfig
        if err != nil {
            return err
        }
        cluster.Namespace = ns
    }
    return nil
}
```

**Image Push Behavior**:
- Local contexts (minikube, docker-desktop, kind): Images not pushed by default
- Remote contexts (GKE, EKS, AKS): Images pushed to registry by default

### Context Consistency Checking

The `checkKubeContextConsistency()` function [pkg/skaffold/schema/profiles.go:70-88]() validates that context-specific profiles match the effective context:

```yaml
# If a profile is activated by kubeContext: prod-.*
# But deploy.kubeContext is set to "staging"
# This creates an inconsistency that will be reported
```

Error conditions:
- Profile activated by context A
- Effective deployment context is B
- CLI `--kube-context` not set (would override)

This prevents accidentally deploying with the wrong configuration due to profile mismatches.

Sources: [pkg/skaffold/schema/profiles.go:70-88](), [pkg/skaffold/schema/profiles.go:234-250](), [pkg/skaffold/schema/defaults/defaults.go:318-333]()

## Configuration Dependencies

Skaffold supports modular multi-config applications through the `requires` field, allowing configurations to depend on other configurations from local paths, Git repositories, or Google Cloud Storage.

### ConfigDependency Structure

**Diagram: ConfigDependency Schema**
```mermaid
classDiagram
    class ConfigDependency {
        +string[] Names
        +string Path
        +GitInfo GitRepo
        +GoogleCloudStorageInfo GoogleCloudStorage
        +GoogleCloudBuildRepoV2Info GoogleCloudBuildRepoV2
        +ProfileDependency[] ActiveProfiles
    }
    
    class GitInfo {
        +string Repo
        +string Path
        +string Ref
        +bool Sync
    }
    
    class GoogleCloudStorageInfo {
        +string Source
        +string Path
        +bool Sync
    }
    
    class GoogleCloudBuildRepoV2Info {
        +string ProjectID
        +string Region
        +string Connection
        +string Repo
        +string Path
        +string Ref
        +bool Sync
    }
    
    class ProfileDependency {
        +string Name
        +string[] ActivatedBy
    }
    
    ConfigDependency --> GitInfo
    ConfigDependency --> GoogleCloudStorageInfo
    ConfigDependency --> GoogleCloudBuildRepoV2Info
    ConfigDependency --> ProfileDependency
```

### Dependency Sources

The `ConfigDependency` type [pkg/skaffold/schema/latest/config.go:149-167]() supports multiple source types (oneOf constraint):

| Source Type | Field | Example |
|-------------|-------|---------|
| **Local** | `path` | `path: ../shared/skaffold.yaml` |
| **Git** | `git` | `git: {repo: "https://github.com/org/repo.git", path: "configs/skaffold.yaml", ref: "main"}` |
| **GCS** | `googleCloudStorage` | `googleCloudStorage: {source: "gs://bucket/configs/*", path: "skaffold.yaml"}` |
| **GCB Repo v2** | `googleCloudBuildRepoV2` | `googleCloudBuildRepoV2: {projectID: "my-project", region: "us-central1", connection: "my-conn", repo: "my-repo"}` |

### Profile Dependencies

The `ProfileDependency` mechanism [pkg/skaffold/schema/latest/config.go:171-177]() allows parent configs to activate profiles in dependent configs:

```yaml
# parent-skaffold.yaml
requires:
- path: ./base-config/skaffold.yaml
  configs: ["base"]  # optional: specific named configs only
  activeProfiles:
  - name: production     # activate "production" profile in dependency
    activatedBy:         # conditional: only when these profiles active here
    - prod
    - staging
  - name: monitoring     # always activate "monitoring" profile
```

**Activation Logic**:
- If `activatedBy` is empty: profile always activated in dependency
- If `activatedBy` has values: profile activated only when one of those profiles is active in the parent

### Configuration Loading Flow

**Diagram: Multi-Config Loading Process**
```mermaid
flowchart TD
    A["Load main skaffold.yaml"] --> B{"Has Dependencies\nfield?"}
    B -->|No| C["Single config mode"]
    B -->|Yes| D["For each ConfigDependency"]
    
    D --> E{"Source\ntype?"}
    E -->|path| F["Load local file"]
    E -->|git| G["Clone/sync Git repo"]
    E -->|googleCloudStorage| H["Download from GCS"]
    E -->|googleCloudBuildRepoV2| I["Clone from GCB v2 repo"]
    
    F & G & H & I --> J["Parse dependent config"]
    J --> K{"Names field\nspecified?"}
    K -->|Yes| L["Load only specified named configs"]
    K -->|No| M["Load all configs from file"]
    
    L & M --> N["Apply ActiveProfiles to dependency"]
    N --> O["Process dependency's dependencies\n(recursive)"]
    O --> P["Add to config set"]
    
    P --> Q{"More\ndependencies?"}
    Q -->|Yes| D
    Q -->|No| R["All configs loaded"]
```

### Git Repository Dependencies

For Git sources, the `GitInfo` struct [pkg/skaffold/schema/latest/config.go:98-110]() supports:
- **Repo**: Git repository URL (required)
- **Path**: Relative path to skaffold.yaml in repo
- **Ref**: Branch, tag, or commit SHA (defaults to default branch)
- **Sync**: If true, always fetch latest; if false, use cached copy

### Example: Shared Base Configuration

```yaml
# apps/frontend/skaffold.yaml
apiVersion: skaffold/v4beta13
kind: Config
metadata:
  name: frontend
requires:
- path: ../../base/skaffold.yaml
  configs: ["base-monitoring"]
  activeProfiles:
  - name: production
    activatedBy: [prod]
build:
  artifacts:
  - image: frontend-app
```

This pattern allows sharing common infrastructure configs (monitoring, logging) across multiple services while maintaining service-specific configurations.

Sources: [pkg/skaffold/schema/latest/config.go:48](), [pkg/skaffold/schema/latest/config.go:148-177](), [pkg/skaffold/schema/latest/config.go:98-146]()

## Environment Variables

Skaffold integrates environment variables throughout the configuration system for dynamic behavior.

### Profile Activation via Environment Variables

Profiles can auto-activate based on environment variable patterns using regex matching [pkg/skaffold/schema/profiles.go:202-224]():

```yaml
profiles:
- name: production
  activation:
  - env: ENVIRONMENT=prod    # exact match
- name: ci-builds
  activation:
  - env: CI=.*              # regex: any CI environment
- name: custom
  activation:
  - env: CUSTOM_FLAG        # check if variable exists (empty value)
```

The `isEnv()` function validates environment variable conditions:
1. Parse `KEY=VALUE` format
2. Read `$KEY` from environment
3. Apply regex match between configured value and actual value
4. Special case: empty value means check if variable exists

### EnvTemplateTagger for Image Tags

The `EnvTemplateTagger` [pkg/skaffold/schema/latest/config.go:291-298]() uses Go `text/template` syntax to build image tags from environment variables:

```yaml
build:
  tagPolicy:
    envTemplate:
      template: "{{.BRANCH}}-{{.BUILD_NUMBER}}"
```

Example with environment:
```bash
export BRANCH=main
export BUILD_NUMBER=123
# Results in tag: main-123
```

The template has access to all environment variables as fields on the template context.

### Template Expansion in Configuration Fields

Fields marked with `skaffold:"template"` tag support environment variable expansion:

```yaml
build:
  artifacts:
  - image: myapp
    docker:
      buildArgs:
        VERSION: "{{.VERSION}}"  # expanded at runtime
manifests:
  rawYaml:
  - "k8s/{{.ENVIRONMENT}}/*.yaml"
```

### Environment Variable Sources

Skaffold reads environment variables from:
1. System environment variables
2. `skaffold.env` file in the working directory [pkg/skaffold/constants/constants.go:61-62]()

The `skaffold.env` file format:
```bash
KEY=value
ANOTHER_KEY=another value
```

Sources: [pkg/skaffold/schema/profiles.go:202-224](), [pkg/skaffold/schema/latest/config.go:290-298](), [pkg/skaffold/constants/constants.go:61-62]()

## Configuration Validation

Skaffold validates configurations at multiple stages to catch errors early and provide helpful error messages.

### Validation Stages

**Diagram: Validation Pipeline**
```mermaid
flowchart TD
    A["Configuration loaded"] --> B["Schema validation"]
    B --> C{"Valid YAML\nstructure?"}
    C -->|No| D["YAML parse error"]
    C -->|Yes| E["Field validation"]
    
    E --> F{"Required fields\npresent?"}
    F -->|No| G["Missing field error"]
    F -->|Yes| H["yamltags validation"]
    
    H --> I{"oneOf constraints\nsatisfied?"}
    I -->|No| J["Conflicting fields error"]
    I -->|Yes| K{"skipTrim,\nrequired tags\nok?"}
    
    K -->|No| L["Validation error"]
    K -->|Yes| M["Semantic validation"]
    
    M --> N["Validate image names"]
    M --> O["Check for duplicates"]
    M --> P["Validate builder compatibility"]
    
    N & O & P --> Q{"All checks\npass?"}
    Q -->|Yes| R["Configuration valid"]
    Q -->|No| S["Return validation errors"]
```

### YAML Tag Validation

The `yamltags` package enforces schema constraints via struct tags:

| Tag | Purpose | Example |
|-----|---------|---------|
| `yamltags:"required"` | Field must be present | `APIVersion string 'yaml:"apiVersion" yamltags:"required"'` |
| `yamltags:"oneOf=tag"` | Only one field in group can be set | Tag policy: only one of gitCommit, sha256, envTemplate, etc. |
| `yamltags:"skipTrim"` | Don't trim whitespace | For fields where whitespace is significant |

The oneOf validation prevents conflicting configurations like:
```yaml
# INVALID: multiple tag policies
build:
  tagPolicy:
    gitCommit: {}
    sha256: {}      # ERROR: only one tag policy allowed
```

### Semantic Validation

Beyond schema validation, Skaffold checks semantic correctness:

**Image Name Validation**: Ensures image names are valid container registry references
**Duplicate Detection**: Prevents multiple artifacts with the same image name
**Builder Compatibility**: Validates that builder type matches artifact type (e.g., Kaniko artifacts with cluster builder)

### Helm-Specific Validation

For Helm deployments, `helm.NewDependencyGraph()` [pkg/skaffold/schema/defaults/defaults.go:132-136]() validates:
- Release dependency graph has no cycles
- All `dependsOn` references exist
- Release names are unique

### Common Validation Errors

**Status Check Deadline**: Must be valid integer
```yaml
deploy:
  statusCheckDeadlineSeconds: s  # INVALID
```

**Empty Port Forward Resource**:
```yaml
portForward:
  - null  # INVALID: empty resource
```

**Invalid Profile Patch Path**:
```yaml
profiles:
- name: test
  patches:
  - path: /build/artifacts/0/image/  # INVALID: trailing slash
```

Sources: [pkg/skaffold/schema/versions_test.go:163-178](), [pkg/skaffold/schema/defaults/defaults.go:110-118](), [pkg/skaffold/schema/profiles_test.go:90-113]()

## Summary

Skaffold's Configuration System provides a flexible way to define how applications are built, tested, and deployed across different environments. Through versioned schemas, default values, and profile-based customization, Skaffold configurations can be both concise for simple cases and powerful for complex deployment scenarios.

The system integrates with Kubernetes contexts and environment variables to enable context-aware configuration, making it easier to use the same configuration file across different environments by activating different profiles automatically.

---

# Page: Configuration Schema

# Configuration Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)

</details>



The Configuration Schema defines the structure and available options for Skaffold's configuration file (`skaffold.yaml`). This document provides a detailed reference of all configuration fields, their purpose, default values, and relationships. For information about how to use profiles to customize behavior for different environments, see [Profiles and Environment](#2.2).

## File Format and Structure

Skaffold uses YAML as its configuration format. Each configuration file must specify an API version and kind:

```yaml
apiVersion: skaffold/v4beta13
kind: Config
metadata:
  name: my-app
```

The current API version is `skaffold/v4beta13` as defined in [pkg/skaffold/schema/latest/config.go:29](). The file structure follows a hierarchy with the main pipeline definition containing build, test, render, and deploy sections.

Sources: [pkg/skaffold/schema/latest/config.go:37-95]()

## Schema Structure

### SkaffoldConfig Type Hierarchy

The schema is defined as a set of nested Go structs in [pkg/skaffold/schema/latest/config.go](). The root type is `SkaffoldConfig`:

```mermaid
graph TD
    subgraph "SkaffoldConfig struct"
        A["APIVersion string"] 
        B["Kind string"]
        C["Metadata Metadata"]
        D["Dependencies []ConfigDependency"]
        E["Pipeline Pipeline"]
        F["Profiles []Profile"]
    end

    subgraph "Pipeline struct"
        P1["Build BuildConfig"]
        P2["Test []*TestCase"]
        P3["Render RenderConfig"]
        P4["Deploy DeployConfig"]
        P5["PortForward []*PortForwardResource"]
        P6["Verify []*VerifyTestCase"]
        P7["CustomActions []Action"]
        P8["ResourceSelector ResourceSelectorConfig"]
    end
    
    subgraph "BuildConfig struct"
        B1["Artifacts []*Artifact"]
        B2["TagPolicy TagPolicy"]
        B3["BuildType BuildType"]
        B4["InsecureRegistries []string"]
        B5["Platforms []string"]
        B6["Hooks BuildHooks"]
    end
    
    subgraph "BuildType struct (oneOf)"
        BT1["LocalBuild *LocalBuild"]
        BT2["GoogleCloudBuild *GoogleCloudBuild"]
        BT3["Cluster *ClusterDetails"]
    end
    
    subgraph "DeployConfig struct"
        D1["DeployType DeployType"]
        D2["StatusCheckDeadlineSeconds int"]
        D3["Logs LogsConfig"]
        D4["KubeContext string"]
    end
    
    subgraph "DeployType struct (oneOf)"
        DT1["KubectlDeploy *KubectlDeploy"]
        DT2["LegacyHelmDeploy *LegacyHelmDeploy"]
        DT3["KustomizeDeploy *KustomizeDeploy"]
    end

    E --> P1
    E --> P2
    E --> P3
    E --> P4
    E --> P5
    E --> P6
    E --> P7
    E --> P8
    
    P1 --> B1
    P1 --> B2
    P1 --> B3
    P1 --> B4
    
    B3 --> BT1
    B3 --> BT2
    B3 --> BT3
    
    P4 --> D1
    P4 --> D2
    
    D1 --> DT1
    D1 --> DT2
    D1 --> DT3
```

**Note**: Fields marked with `oneOf` (like `BuildType` and `DeployType`) use Go struct embedding where only one of the child fields can be set at a time. This is enforced through YAML tags with `yamltags:"oneOf=..."`.

Sources: [pkg/skaffold/schema/latest/config.go:37-55](), [pkg/skaffold/schema/latest/config.go:70-95](), [pkg/skaffold/schema/latest/config.go:217-244](), [pkg/skaffold/schema/latest/config.go:344-357]()

## Top-Level Configuration

The top-level configuration fields define metadata about your application and reference the main pipeline components:

```yaml
apiVersion: skaffold/v4beta13  # Required: API version of Skaffold config
kind: Config                   # Required: Always "Config"
metadata:                      # Optional: Project metadata
  name: my-application         # Optional: Project name
  labels:                      # Optional: Key-value labels 
    env: production
  annotations:                 # Optional: Additional metadata
    docs: "https://example.com/docs"
```

### Metadata

The `Metadata` struct provides optional information about the project:

```yaml
metadata:
  name: example-app  # string: An identifier for the project
  labels:            # map[string]string: Labels identifying the project
    environment: production
    team: backend
  annotations:       # map[string]string: Additional metadata annotations
    description: "Backend service for example app"
```

**Type Definition**: The `Metadata` type is defined with three fields:
- `Name string` - Project identifier
- `Labels map[string]string` - Key-value labels for categorization
- `Annotations map[string]string` - Additional metadata for documentation or tooling

Sources: [pkg/skaffold/schema/latest/config.go:58-68]()

### Dependencies (ConfigDependency)

The `requires` field accepts a list of `ConfigDependency` objects that reference other Skaffold configurations. This enables configuration composition and reuse.

#### ConfigDependency Fields

```yaml
requires:
  - path: ./base/skaffold.yaml     # string: Path to local file (oneOf with git/gcs)
    configs: [base-config]         # []string: Named configs to include
    activeProfiles:                # []ProfileDependency: Profile activation rules
      - name: production           # string: Profile name in dependency
        activatedBy: [prod]        # []string: Profiles that trigger activation
```

#### Remote Configuration Sources

**Git Repository**:
```yaml
requires:
  - git:
      repo: https://github.com/GoogleContainerTools/skaffold.git  # required
      path: getting-started/skaffold.yaml                         # optional
      ref: main                                                   # optional
      sync: true                                                  # optional
```

**Google Cloud Storage**:
```yaml
requires:
  - googleCloudStorage:
      source: gs://my-bucket/dir/*                                # optional
      path: configs/skaffold.yaml                                 # optional
      sync: true                                                  # optional
```

**Google Cloud Build Repository (2nd gen)**:
```yaml
requires:
  - googleCloudBuildRepoV2:
      projectID: my-project                                       # required
      region: us-central1                                         # required
      connection: my-connection                                   # required
      repo: my-repo                                               # required
      path: skaffold.yaml                                         # optional
      ref: main                                                   # optional
```

**Note**: The `path`, `git`, `googleCloudStorage`, and `googleCloudBuildRepoV2` fields are mutually exclusive (enforced by `yamltags:"oneOf=paths"`).

Sources: [pkg/skaffold/schema/latest/config.go:48](), [pkg/skaffold/schema/latest/config.go:148-177](), [pkg/skaffold/schema/latest/config.go:98-146]()

## Pipeline Configuration

The pipeline section defines the core build, test, render, and deploy phases of Skaffold.

### Configuration Processing Flow

```mermaid
flowchart TD
    A["skaffold.yaml"] --> B["Parse Config"]
    B --> C["Determine API Version"]
    C --> D["Upgrade if needed"]
    D --> E["Set Default Values"]
    E --> F["Apply Profile Overrides"]
    F --> G["Final Configuration"]
    
    subgraph "Defaults"
        E1["Build Defaults"]
        E2["Deploy Defaults"]
        E3["Test Defaults"]
    end
    
    E --> E1
    E --> E2
    E --> E3
    
    subgraph "Profile Selection"
        F1["Command Line Flags"]
        F2["Env Variables"]
        F3["Kubernetes Context"]
    end
    
    F1 --> F
    F2 --> F
    F3 --> F
```

Sources: [pkg/skaffold/schema/defaults/defaults.go:46-119](), [pkg/skaffold/schema/versions.go:225-251]()

## Build Configuration (BuildConfig)

The `BuildConfig` struct defines how Skaffold builds container images. It includes artifact definitions, tagging policies, and build execution strategy.

### BuildConfig Structure

```mermaid
graph TD
    BC["BuildConfig"]
    BC --> Hooks["Hooks BuildHooks"]
    BC --> Arts["Artifacts []*Artifact"]
    BC --> IR["InsecureRegistries []string"]
    BC --> TP["TagPolicy TagPolicy"]
    BC --> Plat["Platforms []string"]
    BC --> BT["BuildType (inline)"]
    
    BT --> LB["LocalBuild *LocalBuild"]
    BT --> GCB["GoogleCloudBuild *GoogleCloudBuild"]
    BT --> CB["Cluster *ClusterDetails"]
    
    Arts --> Art1["Artifact"]
    Art1 --> ImgName["ImageName string"]
    Art1 --> Workspace["Workspace string"]
    Art1 --> ArtType["ArtifactType (inline)"]
    
    ArtType --> Docker["DockerArtifact *DockerArtifact"]
    ArtType --> Kaniko["KanikoArtifact *KanikoArtifact"]
    ArtType --> Jib["JibArtifact *JibArtifact"]
    ArtType --> Buildpack["BuildpackArtifact *BuildpackArtifact"]
    ArtType --> Custom["CustomArtifact *CustomArtifact"]
    ArtType --> Ko["KoArtifact *KoArtifact"]
    ArtType --> Bazel["BazelArtifact *BazelArtifact"]
```

### Basic BuildConfig Example

```yaml
build:
  hooks:                             # BuildHooks: Pre/post build lifecycle hooks
    before:
      - command: ["./pre-build.sh"]
    after:
      - command: ["./post-build.sh"]
  artifacts:                         # []*Artifact: List of artifacts to build
    - image: my-image                # string (required): Image name
      context: ./                    # string: Build context (default: ".")
      docker:                        # *DockerArtifact: Docker-specific options
        dockerfile: Dockerfile       # string: Dockerfile path (default: "Dockerfile")
        buildArgs:                   # map[string]*string: Docker build args
          ARG1: value1
  tagPolicy:                         # TagPolicy: How to tag images
    gitCommit: {}                    # *GitTagger: Default git commit tags
  insecureRegistries:                # []string: Registries to connect via HTTP
    - localhost:5000
  platforms:                         # []string: Target platforms for all artifacts
    - linux/amd64
    - linux/arm64
```

Sources: [pkg/skaffold/schema/latest/config.go:217-244](), [pkg/skaffold/schema/latest/config.go:246-265]()

### Artifact Structure

Each `Artifact` in the `Artifacts` slice defines a single container image to build. The `Artifact` struct embeds an `ArtifactType` which uses the oneOf pattern to specify the build method.

#### Artifact Type Mapping

```mermaid
graph TD
    subgraph "Artifact struct"
        A1["ImageName string (required)"]
        A2["Workspace string"]
        A3["ArtifactType (inline, oneOf)"]
        A4["Sync *Sync"]
        A5["Dependencies []*ArtifactDependency"]
        A6["Platforms []string"]
    end
    
    subgraph "ArtifactType struct (oneOf)"
        AT1["DockerArtifact *DockerArtifact"]
        AT2["KanikoArtifact *KanikoArtifact"]
        AT3["BazelArtifact *BazelArtifact"]
        AT4["JibArtifact *JibArtifact"]
        AT5["BuildpackArtifact *BuildpackArtifact"]
        AT6["KoArtifact *KoArtifact"]
        AT7["CustomArtifact *CustomArtifact"]
    end
    
    AT1 --> D1["DockerfilePath string"]
    AT1 --> D2["BuildArgs map[string]*string"]
    AT1 --> D3["Target string"]
    
    AT2 --> K1["DockerfilePath string"]
    AT2 --> K2["InitImage string"]
    AT2 --> K3["Image string"]
    AT2 --> K4["Cache *KanikoCache"]
    
    AT4 --> J1["Project string"]
    AT4 --> J2["Type string"]
    
    AT5 --> B1["Builder string"]
    AT5 --> B2["Buildpacks []string"]
    AT5 --> B3["ProjectDescriptor string"]
```

#### Default Values Applied

The defaults system (see [pkg/skaffold/schema/defaults/defaults.go:46-119]()) sets:
- `Workspace`: Defaults to `.` if not specified
- `DockerArtifact.DockerfilePath`: Defaults to `Dockerfile` 
- `KanikoArtifact.InitImage`: Defaults to `gcr.io/k8s-skaffold/skaffold-helpers/busybox`
- `KanikoArtifact.Image`: Defaults to `gcr.io/kaniko-project/executor:latest`
- `BuildpackArtifact.ProjectDescriptor`: Defaults to `project.toml`
- For cluster builds: Automatically converts `DockerArtifact` to `KanikoArtifact`

Sources: [pkg/skaffold/schema/latest/config.go:900-1022](), [pkg/skaffold/schema/defaults/defaults.go:251-303](), [pkg/skaffold/constants/constants.go:39-52]()

### Build Types (BuildType)

The `BuildType` struct is embedded in `BuildConfig` and uses the oneOf pattern to specify where builds execute. Only one of these fields can be set.

#### LocalBuild Configuration

```yaml
build:
  local:
    push: false                      # *bool: Push images to registry (default: auto-detect)
    tryImportMissing: false          # bool: Import from registry if not cached
    useDockerCLI: false              # bool: Use docker CLI instead of Docker API
    useBuildkit: true                # *bool: Use Docker BuildKit
    concurrency: 1                   # *int: Parallel build limit (default: 1)
```

**Default Behavior**: If no build type is specified, Skaffold defaults to `LocalBuild` (see [pkg/skaffold/schema/defaults/defaults.go:182-189]()).

#### GoogleCloudBuild Configuration

```yaml
build:
  googleCloudBuild:
    projectId: my-project            # string: GCP project ID
    diskSizeGb: 200                  # int64: Build VM disk size
    machineType: N1_HIGHCPU_8        # string: Build VM machine type
    timeout: 20m                     # string: Build timeout
    logging: GCS_ONLY                # string: Logging mode
    logStreamingOption: STREAM_ON    # string: Log streaming behavior
    workerPool: my-pool              # string: Private worker pool
    region: us-central1              # string: Build region
    serviceAccount: sa@project.iam   # string: Service account
    # Builder images (with defaults)
    dockerImage: gcr.io/cloud-builders/docker         # default
    kanikoImage: gcr.io/kaniko-project/executor       # default
    mavenImage: gcr.io/cloud-builders/mvn             # default
    gradleImage: gcr.io/cloud-builders/gradle         # default
    packImage: gcr.io/k8s-skaffold/pack               # default
    koImage: gcr.io/k8s-skaffold/skaffold             # default
```

**Default Images**: Builder images default to Google Cloud's standard builder images (see [pkg/skaffold/schema/defaults/defaults.go:205-235]()).

#### Cluster (Kaniko) Configuration

```yaml
build:
  cluster:
    pullSecretName: kaniko-secret    # string: K8s secret for registry auth
    pullSecretPath: /secret.json     # string: Path to service account JSON
    pullSecretMountPath: /secret     # string: Mount path in pod (default: /secret)
    namespace: build-ns              # string: Namespace for build pods (default: current)
    timeout: 20m                     # string: Build timeout (default: 20m)
    dockerConfig:                    # *DockerConfig: Docker config secret
      path: ~/.docker/config.json    # string: Path to docker config
      secretName: docker-cfg         # string: K8s secret name
    serviceAccount: builder          # string: Service account name
    tolerations: []                  # []v1.Toleration: Pod tolerations
    nodeSelector:                    # map[string]string: Node selection
      disktype: ssd
    annotations:                     # map[string]string: Pod annotations
      key: value
    labels:                          # map[string]string: Pod labels
      app: builder
    runAsUser: 1000                  # *int64: Pod security context UID
    randomPullSecret: false          # bool: Append UUID to secret name
    randomDockerConfigSecret: false  # bool: Append UUID to docker config secret
    resources:                       # *ResourceRequirements: Pod resource limits
      requests:
        cpu: 500m
        memory: 1Gi
      limits:
        cpu: 2
        memory: 4Gi
    volumes: []                      # []v1.Volume: Additional volumes
```

**Default Values for Cluster Builds**:
- `Namespace`: Defaults to current Kubernetes namespace
- `Timeout`: Defaults to `20m`
- `PullSecretMountPath`: Defaults to `/secret`
- Artifacts are automatically converted from `DockerArtifact` to `KanikoArtifact` when cluster build is used

Sources: [pkg/skaffold/schema/latest/config.go:344-357](), [pkg/skaffold/schema/latest/config.go:359-380](), [pkg/skaffold/schema/latest/config.go:382-477](), [pkg/skaffold/schema/latest/config.go:506-611](), [pkg/skaffold/schema/defaults/defaults.go:182-203](), [pkg/skaffold/schema/defaults/defaults.go:305-377]()

### Tag Policy (TagPolicy)

The `TagPolicy` struct determines how Skaffold generates image tags. It uses the oneOf pattern - only one tagger can be specified.

#### TagPolicy Structure

```mermaid
graph TD
    TP["TagPolicy struct (oneOf)"]
    TP --> GT["GitTagger *GitTagger"]
    TP --> ST["ShaTagger *ShaTagger"]
    TP --> ET["EnvTemplateTagger *EnvTemplateTagger"]
    TP --> DT["DateTimeTagger *DateTimeTagger"]
    TP --> CT["CustomTemplateTagger *CustomTemplateTagger"]
    TP --> ID["InputDigest *InputDigest"]
    
    GT --> GT1["Variant string"]
    GT --> GT2["Prefix string"]
    GT --> GT3["IgnoreChanges bool"]
    
    ET --> ET1["Template string"]
    
    DT --> DT1["Format string"]
    DT --> DT2["TimeZone string"]
    
    CT --> CT1["Template string"]
    CT --> CT2["Components []TaggerComponent"]
```

#### Tag Policy Options

**GitTagger** (default):
```yaml
build:
  tagPolicy:
    gitCommit:
      variant: Tags                  # string: Tags, CommitSha, AbbrevCommitSha, TreeSha, AbbrevTreeSha
      prefix: v                      # string: Optional prefix
      ignoreChanges: false           # bool: Skip -dirty suffix for uncommitted changes
```

**ShaTagger**:
```yaml
build:
  tagPolicy:
    sha256: {}                       # Tags with image sha256 digest
```

**InputDigest**:
```yaml
build:
  tagPolicy:
    inputDigest: {}                  # Tags with content hash
```

**DateTimeTagger**:
```yaml
build:
  tagPolicy:
    dateTime:
      format: "2006-01-02_15-04-05"  # string: Go time format (default shown)
      timezone: UTC                  # string: Timezone (default: local)
```

**EnvTemplateTagger**:
```yaml
build:
  tagPolicy:
    envTemplate:
      template: "{{.IMAGE_NAME}}:{{.VERSION}}"  # string: Template with env vars
```

**CustomTemplateTagger**:
```yaml
build:
  tagPolicy:
    customTemplate:
      template: "{{.FOO}}-{{.BAR}}"  # string: Template string
      components:                    # []TaggerComponent: Sub-taggers
        - name: FOO
          gitCommit: {}
        - name: BAR
          dateTime:
            format: "20060102"
```

**Default**: If no `tagPolicy` is specified, Skaffold defaults to `GitTagger` with variant `Tags` (see [pkg/skaffold/schema/defaults/defaults.go:237-243]()).

Sources: [pkg/skaffold/schema/latest/config.go:246-332](), [pkg/skaffold/schema/defaults/defaults.go:237-243]()

## Render Configuration (RenderConfig)

The `RenderConfig` struct (exposed as `manifests` in YAML) defines how Kubernetes manifests are generated, transformed, and validated before deployment.

### RenderConfig Structure

```yaml
manifests:
  # Generate section - manifest sources (Generate struct)
  rawYaml:                           # []string: Raw Kubernetes YAML files
    - k8s/*.yaml
  kustomize:                         # *Kustomize: Kustomize configurations
    paths: [./kustomize]             # []string: Paths to kustomization files
    buildArgs: []                    # []string: Additional kustomize build args
  helm:                              # *Helm: Helm chart references
    flags:                           # HelmDeployFlags: Global helm flags
      kubeContext: my-context
    releases:                        # []HelmRelease: Helm releases to render
      - name: my-release             # string (required): Release name
        chartPath: ./charts/my-chart # string: Path to local chart
        valuesFiles: [values.yaml]   # []string: Values files
        setValues:                   # map[string]string: Override values
          key: value
  kpt:                               # []string: Kpt package paths
    - ./kpt-pkg
  remoteManifests:                   # []RemoteManifest: Manifests from remote clusters
    - manifest: my-configmap         # string: Manifest name
      kubeContext: remote-cluster    # string: Source cluster context
  
  # Transform section - manifest transformations
  transform:                         # *[]Transformer: Transformation pipeline
    - name: kpt                      # string (required): Transformer name
      configMap: []                  # []string: ConfigMap arguments
  
  # Validate section - manifest validation
  validate:                          # *[]Validator: Validation pipeline
    - name: kubeval                  # string (required): Validator name
      configMap: []                  # []string: ConfigMap arguments
  
  # Output directory
  output: .skaffold-render           # string: Hydrated manifest output directory
  
  # Lifecycle hooks
  hooks:                             # RenderHooks: Pre/post render hooks
    before:
      - host:
          command: ["./pre-render.sh"]
    after:
      - host:
          command: ["./post-render.sh"]
```

**Default Manifest Source**: If no manifest sources are specified, Skaffold defaults to `rawYaml: ["k8s/*.yaml"]` (see [pkg/skaffold/schema/defaults/defaults.go:141-170]()).

Sources: [pkg/skaffold/schema/latest/config.go:745-783](), [pkg/skaffold/schema/latest/config.go:760-783](), [pkg/skaffold/schema/latest/config.go:797-814](), [pkg/skaffold/schema/latest/config.go:817-1116](), [pkg/skaffold/schema/defaults/defaults.go:141-170]()

## Deploy Configuration (DeployConfig)

The `DeployConfig` struct defines how Skaffold deploys applications to Kubernetes. It embeds a `DeployType` struct that uses the oneOf pattern for the deployment method.

### DeployConfig Structure

```mermaid
graph TD
    DC["DeployConfig"]
    DC --> Hooks["Hooks DeployHooks"]
    DC --> DT["DeployType (inline, oneOf)"]
    DC --> KC["KubeContext string"]
    DC --> SC["StatusCheck *StatusCheckConfig"]
    DC --> SCD["StatusCheckDeadlineSeconds int"]
    DC --> Logs["Logs LogsConfig"]
    DC --> To["Tolerations []Toleration"]
    DC --> KF["Kubectl KubectlFlags"]
    DC --> KD["KubeContext string"]
    
    DT --> Kub["KubectlDeploy *KubectlDeploy"]
    DT --> Helm["LegacyHelmDeploy *LegacyHelmDeploy"]
    DT --> Kust["KustomizeDeploy *KustomizeDeploy"]
    DT --> DD["DockerDeploy *DockerDeploy"]
    DT --> CR["CloudRunDeploy *CloudRunDeploy"]
    
    Kub --> KF1["Flags KubectlFlags"]
    Kub --> DR["DefaultNamespace *string"]
    
    Helm --> HR["Releases []HelmRelease"]
    Helm --> HF["Flags HelmDeployFlags"]
    
    Kust --> KP["Paths []string"]
    Kust --> BA["BuildArgs []string"]
```

### Deploy Type Examples

#### KubectlDeploy

```yaml
deploy:
  kubectl:
    flags:                           # KubectlFlags: kubectl command flags
      global: ["--v=9"]              # []string: Global flags for all commands
      apply: ["--force"]             # []string: Flags for apply command
      delete: ["--grace-period=30"]  # []string: Flags for delete command
    defaultNamespace: default        # *string: Default namespace override
    hooks:                           # DeployHooks: Pre/post deploy hooks
      before:
        - host:
            command: ["./pre-deploy.sh"]
      after:
        - host:
            command: ["./post-deploy.sh"]
```

#### LegacyHelmDeploy

```yaml
deploy:
  legacyHelmDeploy:
    releases:                        # []HelmRelease (required): Helm releases
      - name: my-release             # string (required): Release name
        chartPath: ./charts/my-app   # string: Path to chart
        valuesFiles:                 # []string: Values files
          - values.yaml
        setValues:                   # map[string]string: Value overrides
          replicaCount: "3"
        setValueTemplates:           # map[string]string: Templated values
          image.tag: "{{.IMAGE_TAG}}"
        namespace: default           # string: Release namespace
        version: 1.2.3              # string: Chart version
        createNamespace: true        # *bool: Create namespace if missing
        wait: true                   # bool: Wait for resources to be ready
        recreatePods: false          # bool: Recreate pods on upgrade
        skipBuildDependencies: false # bool: Skip helm dependency build
        upgradeOnChange: true        # *bool: Upgrade on chart/values changes
        remote: false                # bool: Chart is remote
        repo: https://charts.example # string: Chart repository URL
    flags:                           # HelmDeployFlags: Global helm flags
      install: ["--timeout=600s"]    # []string: helm install flags
      upgrade: ["--force"]           # []string: helm upgrade flags
      kubeContext: my-context        # string: Kubernetes context
    concurrency: 1                   # *int: Concurrent helm operations (default: 1)
```

#### KustomizeDeploy

```yaml
deploy:
  kustomize:
    paths: [./kustomize/base]        # []string: Paths to kustomization.yaml
    buildArgs: ["--load-restrictor=LoadRestrictionsNone"]  # []string: kustomize build flags
    defaultNamespace: production     # *string: Default namespace
```

### Common Deploy Configuration

```yaml
deploy:
  statusCheckDeadlineSeconds: 600    # int: Max time to wait for resources (default: 600)
  kubeContext: my-cluster            # string: Override kubectl context
  logs:                              # LogsConfig: Log streaming configuration
    prefix: container                # string: Log prefix format (default: "container")
  tolerateFailuresUntilDeadline: true  # bool: Continue checking until deadline
```

**Default Deployer**: If no deployer is specified, Skaffold defaults to `KubectlDeploy` (see [pkg/skaffold/schema/defaults/defaults.go:172-180]()).

Sources: [pkg/skaffold/schema/latest/config.go:1267-1352](), [pkg/skaffold/schema/latest/config.go:1355-1375](), [pkg/skaffold/schema/defaults/defaults.go:172-180](), [pkg/skaffold/schema/defaults/defaults.go:245-249]()

## Test Configuration (TestCase)

The `Test` field in `Pipeline` is a slice of `TestCase` structs that define tests to run on built artifacts.

### TestCase Structure

```yaml
test:
  - image: my-image                  # string (required): Artifact image to test
    context: ./                      # string: Test workspace (default: ".")
    
    # Container Structure Tests
    structureTests:                  # []string: Structure test file patterns
      - ./test/structure/*.yaml
    structureTestsArgs:              # []string: Additional args to container-structure-test
      - --driver=tar
      - --no-color
    
    # Custom Tests
    custom:                          # []CustomTest: Custom test commands
      - command: ./test.sh           # string (required): Test command
        timeoutSeconds: 60           # int: Test timeout
        dependencies:                # *CustomDependencies: Files that trigger re-test
          paths: ["src/**", "test/**"]
          ignore: ["**/*.md"]
```

**Default Workspace**: If not specified, `context` defaults to `.` (see [pkg/skaffold/schema/defaults/defaults.go:455-462]()).

Sources: [pkg/skaffold/schema/latest/config.go:613-634](), [pkg/skaffold/schema/latest/config.go:1879-1918](), [pkg/skaffold/schema/defaults/defaults.go:455-462]()

## Verify Configuration (VerifyTestCase)

The `Verify` field in `Pipeline` is a slice of `VerifyTestCase` structs that define verification tests to run after deployment.

### VerifyTestCase Structure

```yaml
verify:
  - name: integration-test           # string (required): Test name
    timeout: 300                     # *int: Max time in seconds
    container:                       # VerifyContainer (required): Container spec
      name: integration              # string (required): Container name
      image: test-runner:latest      # string (required): Container image
      command: ["./test.sh"]         # []string: Container entrypoint override
      args: ["--verbose"]            # []string: Container args
      env:                           # []VerifyEnvVar: Environment variables
        - name: ENV_VAR
          value: value
    executionMode:                   # VerifyExecutionModeConfig: Where to run
      local:                         # *LocalVerifier: Run locally with docker
        useLocalImages: false        # bool: Check for local images first
      # Or
      kubernetesCluster:             # *KubernetesClusterVerifier: Run in k8s
        overrides: '{"spec":{}}'     # string: JSON override for Job spec
        jobManifestPath: job.yaml    # string: Custom Job manifest
```

**Execution Modes**:
- `local`: Uses Docker CLI to run containers on the host (default)
- `kubernetesCluster`: Creates Kubernetes Jobs to run containers in-cluster

Sources: [pkg/skaffold/schema/latest/config.go:702-743](), [pkg/skaffold/schema/latest/config.go:665-700]()

## Port Forward Configuration (PortForwardResource)

The `PortForward` field in `Pipeline` is a slice of `PortForwardResource` structs that define port forwarding rules.

### PortForwardResource Structure

```yaml
portForward:
  - resourceType: Service            # ResourceType: K8s resource type
                                     # Valid: Service, Pod, Deployment, ReplicaSet,
                                     #        StatefulSet, DaemonSet, Job, CronJob
                                     #        Or "Container" for Docker
    resourceName: myapp              # string: Resource name (supports templating)
    namespace: default               # string: Resource namespace (supports templating)
    port: 8080                       # util.IntOrString: Resource port to forward
    localPort: 9000                  # int: Local port (default: same as port)
    address: 127.0.0.1               # string: Local bind address (default: 127.0.0.1)
```

**Defaults**:
- `localPort`: If not specified, defaults to the value of `port` (see [pkg/skaffold/schema/defaults/defaults.go:435-441]())
- `address`: Defaults to `127.0.0.1` (see [pkg/skaffold/schema/defaults/defaults.go:443-447]())

**Templating**: The `resourceName` and `namespace` fields support Go template syntax for dynamic values.

Sources: [pkg/skaffold/schema/latest/config.go:186-207](), [pkg/skaffold/schema/defaults/defaults.go:435-447](), [pkg/skaffold/constants/constants.go:64]()

## Profiles

Profiles allow overriding parts of the configuration for different environments:

```yaml
profiles:
  - name: dev
    build:
      local:
        push: false
  - name: prod
    build:
      googleCloudBuild:
        projectId: my-project
```

Sources: [pkg/skaffold/schema/latest/config.go:54-54]()

## Configuration Defaults

Skaffold sets sensible defaults for many configuration options to minimize required configuration:

```mermaid
flowchart TD
    A["Parse Configuration"] --> B["Set Default Values"]
    B --> C1["Default Build Type: local"]
    B --> C2["Default Tag Policy: gitCommit"]
    B --> C3["Default Docker Path: Dockerfile"]
    B --> C4["Default Workspace: ."]
    B --> C5["Default Deployer: kubectl"]
    B --> C6["Default Manifests: k8s/*.yaml"]
    B --> C7["Default Port Forward: 127.0.0.1"]
```

Default values include:
- Default Docker context: `.`
- Default Dockerfile: `Dockerfile`
- Default tagger: Git commit
- Default deployer: kubectl
- Default local concurrency: 1

Sources: [pkg/skaffold/schema/defaults/defaults.go:46-462](), [pkg/skaffold/constants/constants.go:39-52](), [pkg/skaffold/build/kaniko/types.go:90-119]()

## Configuration Validation

Skaffold validates the configuration to ensure it's valid before execution. Some validation examples:

- Only one build type can be specified (local, googleCloudBuild, or cluster)
- Only one tag policy can be specified
- Required fields like image names must be provided

Sources: [pkg/skaffold/schema/versions_test.go:42-164]()

## Schema Versioning

Skaffold supports multiple configuration schema versions for backward compatibility:

```mermaid
flowchart TD
    subgraph "API Versions"
        V1["v1alpha*"]
        V2["v1beta*"]
        V3["v2*"]
        V4["v3*"]
        V5["v4beta*"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    
    V5 --> Latest["Latest: v4beta13"]
```

When a configuration file with an older version is detected, Skaffold automatically upgrades it to the latest version.

Sources: [pkg/skaffold/schema/versions.go:108-196](), [pkg/skaffold/schema/versions.go:225-251]()

## Common Configuration Patterns

### Building with Kaniko in Cluster

When using cluster builds, Skaffold creates Kaniko pods in your Kubernetes cluster. The `KanikoArtifact` struct provides extensive configuration options.

```yaml
build:
  artifacts:
  - image: gcr.io/my-project/image1
    context: ./app
    kaniko:
      # Basic Kaniko settings
      dockerfile: Dockerfile           # string: Dockerfile path (default: "Dockerfile")
      target: production               # string: Multi-stage build target
      buildArgs:                       # map[string]*string: Build arguments
        VERSION: "1.0.0"
      env:                             # []v1.EnvVar: Environment variables for build
        - name: CUSTOM_VAR
          value: custom-value
      
      # Caching configuration
      cache:                           # *KanikoCache: Enable layer caching
        repo: gcr.io/my-project/cache  # string: Cache repository
        ttl: 24h                       # string: Cache TTL
        cacheCopyLayers: true          # bool: Cache COPY layers
        cacheRunLayers: true           # *bool: Cache RUN layers (default: true)
      
      # Image and initialization
      image: gcr.io/kaniko-project/executor:latest  # string: Kaniko executor image
      initImage: gcr.io/k8s-skaffold/skaffold-helpers/busybox  # string: Init container
      imagePullSecret: registry-secret # string: Secret for pulling base images
      
      # Advanced options
      reproducible: true               # bool: Strip timestamps for reproducibility
      cleanup: true                    # bool: Clean up after build
      insecure: false                  # bool: Allow insecure registry
      insecurePull: false              # bool: Allow insecure pulls
      insecureRegistry: []             # []string: Specific insecure registries
      skipTLS: false                   # bool: Skip TLS verification
      skipTLSVerifyRegistry: []        # []string: Registries to skip TLS for
      skipUnusedStages: true           # bool: Skip unused build stages
      
      # Volume mounts for secrets/configs
      volumeMounts:                    # []v1.VolumeMount: Additional volumes
        - name: docker-config
          mountPath: /kaniko/.docker
          readOnly: true
      
      # Build context settings
      contextSubPath: subdir           # string: Subdirectory in context
      
      # Copy retry configuration (for tarring context to pod)
      copyMaxRetries: 3                # *int: Max retries for copy (default: 3)
      copyTimeout: 5m                  # string: Timeout per copy attempt (default: 5m)
      buildContextCompressionLevel: 1  # *int: gzip level 0-9 (default: 1)

  cluster:
    # Cluster build configuration
    namespace: build-namespace         # string: Namespace for build pods
    pullSecretName: kaniko-secret      # string: Secret with registry credentials
    pullSecretPath: kaniko-secret      # string: Key name within secret (default: kaniko-secret)
    pullSecretMountPath: /secret       # string: Mount path (default: /secret)
    timeout: 20m                       # string: Build timeout (default: 20m)
    
    # Docker config for pulling images
    dockerConfig:                      # *DockerConfig: Docker config.json
      path: ~/.docker/config.json      # string: Local path to config
      secretName: docker-cfg           # string: K8s secret name (default: docker-cfg)
    
    # Pod customization
    serviceAccount: kaniko-builder     # string: Service account
    runAsUser: 1000                    # *int64: Run as specific UID
    tolerations:                       # []v1.Toleration: Node tolerations
      - key: builds
        operator: Equal
        value: "true"
    nodeSelector:                      # map[string]string: Node selector
      workload: builds
    annotations:                       # map[string]string: Pod annotations
      sidecar.istio.io/inject: "false"
    labels:                            # map[string]string: Pod labels
      app: builder
    
    # Resource limits
    resources:                         # *ResourceRequirements: CPU/memory
      requests:
        cpu: 1
        memory: 2Gi
      limits:
        cpu: 4
        memory: 8Gi
    
    # Additional volumes (for the examples above with volumeMounts)
    volumes:                           # []v1.Volume: Additional volumes
      - name: docker-config
        configMap:
          name: docker-config
```

**Implementation Details**:
- Kaniko builds execute in a two-container pod: an init container receives the build context via `tar`, and the main container runs the Kaniko executor
- The build context is streamed to the init container using `kubectl exec` with gzip compression (level configurable)
- The digest is retrieved from the Kaniko pod's termination log when using `digestFile: /dev/termination-log`

Sources: [pkg/skaffold/schema/latest/config.go:1024-1204](), [pkg/skaffold/build/cluster/kaniko.go:50-128](), [pkg/skaffold/build/cluster/pod.go:41-162](), [pkg/skaffold/build/cluster/kaniko.go:130-231](), [pkg/skaffold/build/kaniko/types.go:19-119]()

### Cloud Build Configuration

```yaml
build:
  googleCloudBuild:
    projectId: my-project
    diskSizeGb: 200
    machineType: N1_HIGHCPU_8
    timeout: 20m
    dockerImage: gcr.io/cloud-builders/docker
```

Sources: [pkg/skaffold/schema/latest/config.go:387-468]()

### Helm Deployment

```yaml
deploy:
  legacyHelmDeploy:
    releases:
      - name: my-app
        chartPath: ./charts/my-app
        values:
          file: ./values.yaml
        setValues:
          key: value
```

Sources: [pkg/skaffold/schema/defaults/defaults.go:121-139]()

## Implementation Notes

The configuration schema is implemented using Go structs with YAML tags for serialization and deserialization. Default values are set in the `defaults.go` file. The validation happens during parsing and through YAML tags that enforce constraints like "oneOf" to ensure only one option is selected from a group.

Sources: [pkg/skaffold/schema/defaults/defaults.go:46-119](), [pkg/skaffold/schema/versions.go:225-251]()

---

# Page: Profiles and Activation

# Profiles and Activation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)

</details>



Skaffold profiles enable environment-specific configurations through conditional activation and field overlay. A profile can override any part of the base `SkaffoldConfig` pipeline based on activation criteria such as environment variables, Skaffold commands, or Kubernetes contexts.

This page documents the profile activation system, including activation criteria matching, field overlay mechanisms, and YAML patch operations.

## Profile Structure

The `Profile` struct in [pkg/skaffold/schema/latest/config.go:1431-1454]() defines a profile:

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `string` | Profile identifier (required) |
| `Activation` | `[]Activation` | List of activation criteria |
| `RequiresAllActivations` | `bool` | If true, all activation criteria must match (AND logic); if false, any match activates (OR logic, default) |
| `Pipeline` | `Pipeline` | Pipeline configuration overrides (build, test, deploy, etc.) |
| `Patches` | `[]JSONPatch` | YAML patch operations for surgical modifications |

The `Activation` struct in [pkg/skaffold/schema/latest/config.go:1456-1467]() specifies activation criteria:

| Field | Type | Description |
|-------|------|-------------|
| `Env` | `string` | Environment variable pattern (format: `KEY=value` or `KEY=regex`) |
| `KubeContext` | `string` | Kubernetes context pattern (regex supported) |
| `Command` | `string` | Skaffold command pattern (e.g., `dev`, `run`, `build`) |

Example profile configuration:

```yaml
profiles:
- name: dev
  activation:
  - command: dev
  - env: ENVIRONMENT=development
  build:
    artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile.dev

- name: prod
  activation:
  - kubeContext: prod-.*
  requiresAllActivations: true
  build:
    artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile.prod
```

Sources: [pkg/skaffold/schema/latest/config.go:1431-1467]()

## Profile Activation

The `ApplyProfiles` function in [pkg/skaffold/schema/profiles.go:42-68]() orchestrates profile activation and application:

1. **Manual activation**: Profiles specified via `--profile` CLI flag or `opts.Profiles` slice
2. **Auto-activation**: Profiles with `activation` criteria that match current context (if `opts.ProfileAutoActivation` is true)
3. **Deactivation**: Profiles prefixed with `-` (e.g., `--profile=-dev`) are removed from the activation list

The following diagram shows the activation flow:

```mermaid
flowchart TD
    Start["ApplyProfiles()"] --> BuildNameMap["profilesByName()"]
    BuildNameMap --> Activate["activatedProfiles()"]
    
    Activate --> CheckAutoActivation{"opts.ProfileAutoActivation?"}
    CheckAutoActivation -->|"true"| AutoActivate["Loop through profiles"]
    CheckAutoActivation -->|"false"| SkipAuto["Skip auto-activation"]
    
    AutoActivate --> CheckProfile["isProfileActivated(profile, opts)"]
    CheckProfile --> RequiresAll{"profile.RequiresAllActivations?"}
    
    RequiresAll -->|"true"| AllActivations["isAllActivationsTriggered()"]
    RequiresAll -->|"false"| AnyActivation["isAnyActivationTriggered()"]
    
    AllActivations --> AddActivated["Add to activated list"]
    AnyActivation --> AddActivated
    
    SkipAuto --> ProcessCLI["Process CLI profiles"]
    AddActivated --> ProcessCLI
    
    ProcessCLI --> RemoveDeactivated["removeValue() for '-' prefixed"]
    RemoveDeactivated --> ApplyLoop["Loop through activated profiles"]
    
    ApplyLoop --> ApplyOne["applyProfile(config, profile)"]
    ApplyOne --> End["Return activated profiles"]
```

Sources: [pkg/skaffold/schema/profiles.go:42-68](), [pkg/skaffold/schema/profiles.go:90-127](), [pkg/skaffold/schema/profiles.go:141-185]()

### Activation Criteria

The `isActivationTriggered` function in [pkg/skaffold/schema/profiles.go:187-200]() evaluates each `Activation` criterion:

**Environment Variable Matching** (`isEnv` in [pkg/skaffold/schema/profiles.go:202-224]()):
- Format: `KEY=value` or `KEY=regex_pattern`
- Empty value (`KEY=`) matches only if the environment variable is undefined or empty
- Non-empty values use `util.RegexEqual()` for regex matching
- Example: `env: "ENVIRONMENT=dev"` or `env: "CLUSTER=prod-.*"`

**Command Matching** (`isCommand` in [pkg/skaffold/schema/profiles.go:226-232]()):
- Matches against `opts.Command` (e.g., `dev`, `run`, `build`, `deploy`)
- Uses `util.RegexEqual()` for regex matching
- Example: `command: "dev"` or `command: "dev|debug"`

**Kubernetes Context Matching** (`isKubeContext` in [pkg/skaffold/schema/profiles.go:234-250]()):
- CLI `--kube-context` flag takes precedence over current context
- Uses `kubectx.CurrentConfig()` to get the active context from kubeconfig
- Uses `util.RegexEqual()` for regex matching
- Example: `kubeContext: "minikube"` or `kubeContext: "prod-.*"`

All criteria within an `Activation` must match for that activation to trigger (AND logic). For profiles with multiple `Activation` entries, the behavior depends on `requiresAllActivations`:

| `requiresAllActivations` | Logic | Function |
|--------------------------|-------|----------|
| `false` (default) | Any `Activation` matches → profile activated | `isAnyActivationTriggered()` [pkg/skaffold/schema/profiles.go:148-162]() |
| `true` | All `Activation` entries must match → profile activated | `isAllActivationsTriggered()` [pkg/skaffold/schema/profiles.go:164-185]() |

Sources: [pkg/skaffold/schema/profiles.go:187-250](), [pkg/skaffold/kubernetes/context/context.go:34-72]()

## Field Overlay Mechanism

The `applyProfile` function in [pkg/skaffold/schema/profiles.go:252-323]() applies a profile by:

1. **Field-by-field overlay**: Using reflection to merge `profile.Pipeline` into `config.Pipeline`
2. **YAML patch operations**: Applying JSON patch operations from `profile.Patches`

The following diagram shows the overlay process:

```mermaid
flowchart TD
    Start["applyProfile(config, profile)"] --> Reflect["reflect.ValueOf(config.Pipeline)"]
    Reflect --> LoopFields["Loop through profile.Pipeline fields"]
    
    LoopFields --> CallOverlay["overlayProfileField(name, config, profile)"]
    
    CallOverlay --> CheckKind{"field.Kind()?"}
    
    CheckKind -->|"Struct"| CheckOneOf{"util.IsOneOfField()?"}
    CheckOneOf -->|"true"| OverlayOneOf["overlayOneOfField()"]
    CheckOneOf -->|"false"| OverlayStruct["overlayStructField()"]
    
    CheckKind -->|"Slice"| CheckEmpty{"profile value empty?"}
    CheckKind -->|"Ptr"| CheckEmpty
    CheckKind -->|"Primitive"| CheckZero{"profile value zero?"}
    
    CheckEmpty -->|"yes"| UseConfig["Use config value"]
    CheckEmpty -->|"no"| UseProfile["Use profile value"]
    CheckZero -->|"yes"| UseConfig
    CheckZero -->|"no"| UseProfile
    
    OverlayOneOf --> SetField["Set merged value"]
    OverlayStruct --> SetField
    UseConfig --> SetField
    UseProfile --> SetField
    
    SetField --> CheckPatches{"profile.Patches exists?"}
    CheckPatches -->|"yes"| ApplyPatches["Apply YAML patches"]
    CheckPatches -->|"no"| Done["Return merged config"]
    
    ApplyPatches --> Done
```

### OneOf Field Overlay

The `overlayOneOfField` function in [pkg/skaffold/schema/profiles.go:349-371]() handles union types (fields with `yamltags:"oneOf=..."`):

- Scans profile struct fields to find the first non-nil field
- Replaces the entire union type with the profile's field
- Example: `BuildType` has `LocalBuild`, `GoogleCloudBuild`, or `Cluster` (only one can be set)

### Struct Field Overlay

The `overlayStructField` function in [pkg/skaffold/schema/profiles.go:373-396]() recursively merges structs:

- Iterates through each field of the struct
- Recursively calls `overlayProfileField` for each field
- Builds a new struct with merged values

### Primitive and Collection Overlay

For non-struct types in [pkg/skaffold/schema/profiles.go:400-467]():

| Type | Behavior |
|------|----------|
| `Slice` | If profile slice is non-empty, replace entire slice; otherwise keep config slice |
| `Ptr` | If profile pointer is non-nil, replace; otherwise keep config pointer |
| `Int` / `Bool` / `String` | If profile value is non-zero, replace; otherwise keep config value |

Sources: [pkg/skaffold/schema/profiles.go:252-467]()

## YAML Patch Operations

Profiles support JSON Patch operations (RFC 6902) for surgical modifications. The `JSONPatch` struct in [pkg/skaffold/schema/latest/config.go:1469-1482]() defines:

| Field | Type | Description |
|-------|------|-------------|
| `Op` | `string` | Operation: `add`, `remove`, `replace`, `move`, `copy`, `test` (default: `replace`) |
| `Path` | `string` | JSON pointer to target field (e.g., `/build/artifacts/0/image`) |
| `From` | `string` | Source path for `move` or `copy` operations |
| `Value` | `*util.YamlpatchNode` | Value for `add`, `replace`, or `test` operations |

The patch application in [pkg/skaffold/schema/profiles.go:268-323]() uses the `yamlpatch` library:

1. Marshal the config to YAML
2. Apply each patch operation sequentially
3. Unmarshal back to `SkaffoldConfig`

Example patches:

```yaml
profiles:
- name: patch-example
  patches:
  # Replace operation (default)
  - path: /build/artifacts/0/docker/dockerfile
    value: Dockerfile.patched
  
  # Add operation
  - op: add
    path: /build/artifacts/-
    value:
      image: new-artifact
      docker:
        dockerfile: Dockerfile.new
  
  # Remove operation
  - op: remove
    path: /deploy/kubectl/flags
  
  # Copy operation
  - op: copy
    from: /build/artifacts/0
    path: /build/artifacts/-
```

The `tryPatch` function in [pkg/skaffold/schema/profiles.go:328-337]() validates each patch before applying to prevent panics.

Sources: [pkg/skaffold/schema/latest/config.go:1469-1482](), [pkg/skaffold/schema/profiles.go:268-337]()

## Context Consistency Check

The `checkKubeContextConsistency` function in [pkg/skaffold/schema/profiles.go:70-88]() validates that context-specific profiles are consistent with the effective deployment context:

```mermaid
flowchart TD
    Start["checkKubeContextConsistency()"] --> CheckCLI{"opts.KubeContext != ''?"}
    
    CheckCLI -->|"yes"| Success["CLI flag takes precedence, no check needed"]
    CheckCLI -->|"no"| GetCurrent["kubectx.CurrentConfig()"]
    
    GetCurrent --> CheckEffective{"effectiveContext != '' &&\neffectiveContext != currentContext &&\nlen(contextSpecificProfiles) > 0?"}
    
    CheckEffective -->|"yes"| Error["Error: profiles activated by context X\nbut effective context is Y"]
    CheckEffective -->|"no"| Success
```

This prevents situations where:
- A profile is activated by matching `kubeContext: prod-cluster`
- But `deploy.kubeContext: staging` overrides the deployment target
- Leading to unexpected configuration applied to wrong cluster

Sources: [pkg/skaffold/schema/profiles.go:70-88]()

## Configuration Examples

### Profile with Auto-Activation

```yaml
profiles:
- name: dev
  activation:
  - command: dev
  - env: ENVIRONMENT=dev
  build:
    local:
      push: false
      concurrency: 2
    artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile.dev
```

Activated when running `skaffold dev` OR when `ENVIRONMENT=dev`.

### Profile with AND Logic

```yaml
profiles:
- name: prod-gcp
  requiresAllActivations: true
  activation:
  - kubeContext: gke_.*_prod
  - env: DEPLOY_ENV=production
  build:
    googleCloudBuild:
      projectId: my-prod-project
```

Activated only when BOTH kubernetes context matches `gke_.*_prod` AND `DEPLOY_ENV=production`.

### Profile with YAML Patches

```yaml
profiles:
- name: custom-namespace
  patches:
  - op: replace
    path: /deploy/kubectl/defaultNamespace
    value: custom-ns
  - op: add
    path: /build/artifacts/0/docker/buildArgs/ENVIRONMENT
    value: staging
```

Applies surgical modifications without redefining entire sections.

### Profile Deactivation

```bash
# Activate 'dev' and 'debug' profiles, but deactivate 'fast'
skaffold dev --profile=dev --profile=debug --profile=-fast
```

Sources: [pkg/skaffold/schema/profiles_test.go:115-505]()

## Kubernetes Context Integration

Skaffold integrates with Kubernetes contexts to make environment-specific configurations easy. The Kubernetes context can be used to:

1. **Activate profiles automatically**
2. **Override the default Kubernetes context**
3. **Configure environment-specific deployment options**

```mermaid
flowchart TD
    Start["Kubernetes Context\nIntegration"] --> Source{"Source of\nKubernetes Context"}
    
    Source --> |"CLI Flag"| CliContext["--kube-context flag"]
    Source --> |"Environment"| KubeConfig["KUBECONFIG\nEnvironment Variable"]
    Source --> |"Profile Override"| ProfileContext["kubeContext in\nProfile or Pipeline"]
    
    CliContext --> Priority["Priority Order:\n1. CLI Flag\n2. Profile Override\n3. Current Context"]
    KubeConfig --> CurrentContext["Current Context\nin kubeconfig"]
    CurrentContext --> Priority
    ProfileContext --> Priority
    
    Priority --> UseContext["Use Context for\nKubernetes Operations"]
    
    UseContext --> CheckConsistency["Check for Context\nConsistency"]
    CheckConsistency --> |"Context Mismatch"| Error["Error: Context Mismatch"]
    CheckConsistency --> |"Context Consistent"| Continue["Proceed with\nDeployment"]
```

Skaffold performs consistency checks to ensure that profiles activated by a Kubernetes context don't conflict with the actual context used for deployment.

Sources: [pkg/skaffold/schema/profiles.go:70-88](), [pkg/skaffold/kubernetes/context/context.go:34-129]()

## Best Practices for Profiles

1. **Use meaningful profile names** that reflect their purpose or environment
2. **Use auto-activation** to simplify workflows
3. **Combine activation conditions** when needed
4. **Use JSON patches** for complex changes
5. **Test profiles independently** to ensure they work as expected
6. **Document profiles** in your project documentation

## Environment Variables File

Skaffold can load environment variables from a `.env` file called `skaffold.env` in the project directory. This is useful for storing environment-specific variables that should be used for profile activation or build configuration.

Example `skaffold.env` file:
```
ENVIRONMENT=development
DEBUG_MODE=true
```

These environment variables can then be used to activate profiles or in build configurations.

Sources: [pkg/skaffold/constants/constants.go:61-62]()

## Conclusion

Profiles in Skaffold provide a powerful way to customize your application's configuration based on different environments, commands, or contextual settings. By understanding how profiles work and how they interact with environment variables and Kubernetes contexts, you can create a flexible and maintainable configuration for your Skaffold projects.

---

# Page: Configuration Processing

# Configuration Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)
- [testutil/util.go](testutil/util.go)

</details>



## Purpose and Scope

This page describes how Skaffold processes configuration from multiple sources into a unified execution context. Configuration processing encompasses YAML parsing, schema version upgrades, profile activation and merging, and defaults application. This occurs before any pipeline execution begins.

For information about the structure of the configuration schema itself, see [Configuration Schema](#2.1). For details on how profiles are defined and their activation criteria, see [Profiles and Activation](#2.2).

---

## Overview of Configuration Processing

Configuration processing transforms user-defined configuration files and command-line options into a validated `RunContext` object that drives pipeline execution. The process follows a strict sequence to ensure consistency and backward compatibility.

```mermaid
graph TB
    Start["Configuration Processing Start"]
    
    subgraph "Phase 1: Loading"
        ReadYAML["Read skaffold.yaml<br/>ParseConfig()"]
        DetectVersion["Detect API Version<br/>Check apiVersion field"]
        CheckUpgrade{"Schema Upgrade<br/>Needed?"}
        UpgradeSchema["Upgrade Schema<br/>GetConfigForVersion()"]
        ValidateSchema["Validate Schema<br/>validation.Process()"]
    end
    
    subgraph "Phase 2: Profile Processing"
        IdentifyProfiles["Identify Profiles<br/>activatedProfiles()"]
        CheckActivation{"Profile<br/>Activation?"}
        ApplyFieldOverlay["Apply Field Overlay<br/>overlayProfileField()"]
        ApplyPatches["Apply YAML Patches<br/>yamlpatch.Operations"]
    end
    
    subgraph "Phase 3: Defaults"
        SetBuildDefaults["Set Build Defaults<br/>defaultToLocalBuild()"]
        SetTagDefaults["Set Tag Policy Defaults<br/>setDefaultTagger()"]
        SetArtifactDefaults["Set Artifact Defaults<br/>setDefaultWorkspace()"]
        SetDeployDefaults["Set Deploy Defaults<br/>setDefaultLogsConfig()"]
    end
    
    subgraph "Phase 4: Context Creation"
        MergeOptions["Merge with CLI Options<br/>SkaffoldOptions"]
        CreateRunContext["Create RunContext<br/>runcontext.GetRunContext()"]
        ValidateRunContext["Validate with Context<br/>validation.ProcessWithRunContext()"]
    end
    
    Output["RunContext Ready<br/>Pipeline Execution"]
    
    Start --> ReadYAML
    ReadYAML --> DetectVersion
    DetectVersion --> CheckUpgrade
    CheckUpgrade -->|"Old Version"| UpgradeSchema
    CheckUpgrade -->|"Latest Version"| ValidateSchema
    UpgradeSchema --> ValidateSchema
    
    ValidateSchema --> IdentifyProfiles
    IdentifyProfiles --> CheckActivation
    CheckActivation -->|"Profile Active"| ApplyFieldOverlay
    CheckActivation -->|"No Profiles"| SetBuildDefaults
    ApplyFieldOverlay --> ApplyPatches
    ApplyPatches --> CheckActivation
    
    CheckActivation -->|"All Applied"| SetBuildDefaults
    SetBuildDefaults --> SetTagDefaults
    SetTagDefaults --> SetArtifactDefaults
    SetArtifactDefaults --> SetDeployDefaults
    
    SetDeployDefaults --> MergeOptions
    MergeOptions --> CreateRunContext
    CreateRunContext --> ValidateRunContext
    ValidateRunContext --> Output
```

**Sources:** [cmd/skaffold/app/cmd/runner.go:80-105](), [pkg/skaffold/schema/versions.go:149-201](), [pkg/skaffold/schema/profiles.go:42-68](), [pkg/skaffold/schema/defaults/defaults.go:45-119]()

---

## Configuration Loading and Parsing

### Entry Point

The configuration loading process begins in `runContext()` which calls `parser.GetConfigSet()` to load and parse configuration files.

```mermaid
graph LR
    CLI["CLI Command Entry<br/>cmd/cmd.go:NewSkaffoldCommand()"]
    WithRunner["withRunner()<br/>runner.go:48"]
    CreateRunner["createNewRunner()<br/>runner.go:60"]
    RunContext["runContext()<br/>runner.go:80"]
    GetConfigSet["parser.GetConfigSet()<br/>parser package"]
    WithFallback["withFallbackConfig()<br/>runner.go:108"]
    
    CLI --> WithRunner
    WithRunner --> CreateRunner
    CreateRunner --> RunContext
    RunContext --> WithFallback
    WithFallback --> GetConfigSet
```

**Sources:** [cmd/skaffold/app/cmd/runner.go:48-105]()

### YAML Parsing

The `ParseConfig()` function in [pkg/skaffold/schema/versions.go:149-201]() handles multi-document YAML parsing and creates versioned configuration objects.

| Step | Function | Purpose |
|------|----------|---------|
| 1 | `ParseConfig(filename)` | Entry point for parsing |
| 2 | `ParseConfigAndUpgrade(contents)` | Parse bytes and upgrade |
| 3 | `getVersionFromBytes(contents)` | Extract `apiVersion` field |
| 4 | `GetConfigForVersion(contents, version)` | Get appropriate parser |
| 5 | `yaml.Unmarshal()` | Unmarshal into versioned struct |

```mermaid
graph TB
    ParseConfig["ParseConfig(filename)<br/>versions.go:149"]
    ReadFile["Read File Contents"]
    SplitDocs["Split YAML Documents<br/>Multiple configs per file"]
    
    subgraph "Per Document"
        ParseAndUpgrade["ParseConfigAndUpgrade()<br/>versions.go:214"]
        GetVersion["getVersionFromBytes()<br/>Extract apiVersion"]
        CheckVersion{"Is Latest<br/>Version?"}
        GetParser["GetConfigForVersion()<br/>versions.go:270"]
        Unmarshal["yaml.Unmarshal()<br/>Into versioned struct"]
        Upgrade["Upgrade to Latest<br/>version.Upgrade()"]
    end
    
    AppendResult["Append to Config List"]
    Return["Return []util.VersionedConfig"]
    
    ParseConfig --> ReadFile
    ReadFile --> SplitDocs
    SplitDocs --> ParseAndUpgrade
    
    ParseAndUpgrade --> GetVersion
    GetVersion --> CheckVersion
    CheckVersion -->|"Yes"| Unmarshal
    CheckVersion -->|"No"| GetParser
    GetParser --> Unmarshal
    Unmarshal --> Upgrade
    Upgrade --> AppendResult
    
    AppendResult --> SplitDocs
    SplitDocs --> Return
```

**Sources:** [pkg/skaffold/schema/versions.go:149-201](), [pkg/skaffold/schema/versions.go:214-268]()

### Schema Version Detection

Skaffold detects the schema version from the `apiVersion` field in the YAML file. The version string follows the format `skaffold/v{version}`.

```go
// Example API versions
"skaffold/v1alpha1"  // Oldest supported
"skaffold/v2beta29"  // Latest v2 schema
"skaffold/v4beta13"  // Latest schema (latest.Version)
```

The `getVersionFromBytes()` function [pkg/skaffold/schema/versions.go:279-305]() extracts this version string by unmarshaling only the `apiVersion` field.

**Sources:** [pkg/skaffold/schema/versions.go:279-305](), [pkg/skaffold/schema/latest/config.go:28-29]()

### Schema Upgrade Path

Skaffold maintains backward compatibility by upgrading older configurations to the latest schema version. The upgrade path is defined in [pkg/skaffold/schema/versions.go:33-101]() with a mapping from old versions to new versions.

```mermaid
graph TB
    V1Alpha1["v1alpha1<br/>(Oldest)"]
    V1Alpha2["v1alpha2"]
    V1Alpha3["v1alpha3"]
    V1Beta1["v1beta1"]
    V2Alpha1["v2alpha1"]
    V2Beta1["v2beta1"]
    V2Beta29["v2beta29<br/>(Latest v2)"]
    V4Beta13["v4beta13<br/>(Latest)"]
    
    V1Alpha1 -->|"Upgrade()"| V1Alpha2
    V1Alpha2 -->|"Upgrade()"| V1Alpha3
    V1Alpha3 -->|"Upgrade()"| V1Beta1
    V1Beta1 -->|"..."| V2Alpha1
    V2Alpha1 -->|"..."| V2Beta1
    V2Beta1 -->|"..."| V2Beta29
    V2Beta29 -->|"Upgrade()"| V4Beta13
```

Each version struct implements the `util.VersionedConfig` interface with an `Upgrade()` method that transforms the configuration to the next version.

**Sources:** [pkg/skaffold/schema/versions.go:33-101](), [pkg/skaffold/schema/versions.go:307-328]()

### Configuration Validation

Validation occurs in two phases:

1. **Schema Validation** - Before profile application [pkg/skaffold/runner/runcontext/runcontext.go]()
2. **Context Validation** - After RunContext creation [cmd/skaffold/app/cmd/runner.go:100-102]()

The validation checks required fields, field types, and logical constraints (e.g., only one deployer type can be specified).

**Sources:** [cmd/skaffold/app/cmd/runner.go:87-102]()

---

## Profile Processing

### Profile Activation

Profiles are activated based on multiple criteria defined in their `activation` section. The `ApplyProfiles()` function [pkg/skaffold/schema/profiles.go:42-68]() determines which profiles should be activated.

```mermaid
graph TB
    ApplyProfiles["ApplyProfiles()<br/>profiles.go:42"]
    CheckAutoActivation{"ProfileAutoActivation<br/>enabled?"}
    
    subgraph "Profile Activation Loop"
        CheckProfile["For each Profile"]
        EvalActivation["isProfileActivated()<br/>profiles.go:141"]
        CheckMode{"RequiresAll<br/>Activations?"}
        
        subgraph "Activation Checks"
            CheckCommand["isCommand()<br/>Match command name"]
            CheckEnv["isEnv()<br/>Match env variable"]
            CheckKubeContext["isKubeContext()<br/>Match kube context"]
        end
        
        AnyTrue{"Any<br/>True?"}
        AllTrue{"All<br/>True?"}
    end
    
    ManualProfiles["Process Manual Profiles<br/>--profile flag"]
    RemoveDisabled["Remove Disabled Profiles<br/>-profile syntax"]
    
    ApplyProfiles --> CheckAutoActivation
    CheckAutoActivation -->|"Yes"| CheckProfile
    CheckAutoActivation -->|"No"| ManualProfiles
    
    CheckProfile --> EvalActivation
    EvalActivation --> CheckMode
    
    CheckMode -->|"RequiresAllActivations"| CheckCommand
    CheckMode -->|"Default (Any)"| CheckCommand
    
    CheckCommand --> CheckEnv
    CheckEnv --> CheckKubeContext
    
    CheckKubeContext --> AllTrue
    CheckKubeContext --> AnyTrue
    
    AllTrue -->|"Activated"| CheckProfile
    AnyTrue -->|"Activated"| CheckProfile
    CheckProfile --> ManualProfiles
    
    ManualProfiles --> RemoveDisabled
```

**Activation Criteria Table:**

| Criterion | Function | Logic |
|-----------|----------|-------|
| Command | `isCommand()` [profiles.go:226-232]() | Regex match against `opts.Command` |
| Environment Variable | `isEnv()` [profiles.go:202-224]() | Format: `KEY=VALUE`, regex match against `os.Getenv(KEY)` |
| Kube Context | `isKubeContext()` [profiles.go:234-250]() | Regex match against current or CLI-specified context |

**Sources:** [pkg/skaffold/schema/profiles.go:90-127](), [pkg/skaffold/schema/profiles.go:141-200]()

### Profile Application Strategies

Skaffold supports two strategies for applying profiles:

#### 1. Field Overlay Strategy

The `overlayProfileField()` function [pkg/skaffold/schema/profiles.go:330-377]() uses reflection to perform deep merges of profile fields onto the base configuration.

```mermaid
graph TB
    ApplyProfile["applyProfile()<br/>profiles.go:252"]
    IterateFields["Iterate Pipeline Fields<br/>Build, Deploy, Test, etc."]
    
    subgraph "Field Overlay Logic"
        OverlayField["overlayProfileField()<br/>profiles.go:330"]
        CheckNil{"Profile Field<br/>Nil?"}
        CheckZero{"Profile Field<br/>Zero Value?"}
        IsStruct{"Field Type<br/>Struct?"}
        IsSlice{"Field Type<br/>Slice?"}
        IsPointer{"Field Type<br/>Pointer?"}
        
        RecurseMerge["Recursively Merge<br/>Struct Fields"]
        AppendSlice["Append Slice<br/>Elements"]
        ReplaceValue["Replace Value"]
    end
    
    RecordOverride["Record Override<br/>fieldsOverrodeByProfile"]
    
    ApplyProfile --> IterateFields
    IterateFields --> OverlayField
    
    OverlayField --> CheckNil
    CheckNil -->|"Yes"| IterateFields
    CheckNil -->|"No"| CheckZero
    CheckZero -->|"Yes"| IterateFields
    CheckZero -->|"No"| IsStruct
    
    IsStruct -->|"Yes"| RecurseMerge
    IsStruct -->|"No"| IsSlice
    IsSlice -->|"Yes"| AppendSlice
    IsSlice -->|"No"| IsPointer
    IsPointer --> ReplaceValue
    
    RecurseMerge --> RecordOverride
    AppendSlice --> RecordOverride
    ReplaceValue --> RecordOverride
    RecordOverride --> IterateFields
```

**Example Field Overlay:**

```yaml
# Base config
build:
  artifacts:
  - image: app
    
# Profile
profiles:
- name: gcb
  build:
    googleCloudBuild:
      projectId: my-project

# Result after overlay: build.googleCloudBuild is merged in
```

**Sources:** [pkg/skaffold/schema/profiles.go:252-266](), [pkg/skaffold/schema/profiles.go:330-377]()

#### 2. YAML Patch Strategy

The patch strategy [pkg/skaffold/schema/profiles.go:268-327]() uses RFC 6902-style JSON/YAML patches for surgical modifications.

**Supported Patch Operations:**

| Operation | Description | Example |
|-----------|-------------|---------|
| `replace` | Replace a value at path | `op: replace, path: /build/artifacts/0/image` |
| `add` | Add a value at path | `op: add, path: /build/artifacts/-` |
| `remove` | Remove a value at path | `op: remove, path: /manifests` |
| `copy` | Copy value from one path to another | `op: copy, from: /a, path: /b` |
| `move` | Move value from one path to another | `op: move, from: /a, path: /b` |
| `test` | Test that a value exists | `op: test, path: /a, value: x` |

**Sources:** [pkg/skaffold/schema/profiles.go:268-327]()

---

## Defaults Application

The `Set()` function [pkg/skaffold/schema/defaults/defaults.go:45-119]() applies defaults to ensure all required fields have sensible values. Defaults are applied in a specific order to handle dependencies between fields.

### Defaults Application Order

```mermaid
graph TB
    SetDefaults["Set()<br/>defaults.go:45"]
    
    subgraph "Build Defaults"
        DefaultBuildType["defaultToLocalBuild()<br/>defaults.go:182"]
        DefaultTagger["setDefaultTagger()<br/>defaults.go:237"]
        DefaultConcurrency["setDefaultConcurrency()<br/>defaults.go:199"]
    end
    
    subgraph "Artifact Defaults"
        IterateArtifacts["For Each Artifact"]
        DefaultWorkspace["setDefaultWorkspace()<br/>defaults.go:286"]
        DefaultSync["setDefaultSync()<br/>defaults.go:290"]
        DefaultArtifactType["defaultToDockerArtifact()<br/>defaults.go:251"]
        
        subgraph "Artifact Type Specific"
            DockerDefaults["setDockerArtifactDefaults()<br/>defaults.go:282"]
            KanikoDefaults["setKanikoArtifactDefaults()<br/>defaults.go:385"]
            CustomDefaults["setCustomArtifactDefaults()<br/>defaults.go:259"]
            BuildpackDefaults["setBuildpackArtifactDefaults()<br/>defaults.go:267"]
        end
    end
    
    subgraph "Deploy Defaults"
        DefaultLogs["setDefaultLogsConfig()<br/>defaults.go:245"]
        DefaultRenderer["SetDefaultRenderer()<br/>defaults.go:142"]
        DefaultDeployer["SetDefaultDeployer()<br/>defaults.go:173"]
    end
    
    subgraph "Cluster Builder Defaults"
        ClusterNamespace["setDefaultClusterNamespace()<br/>defaults.go:318"]
        ClusterTimeout["setDefaultClusterTimeout()<br/>defaults.go:329"]
        ClusterSecrets["setDefaultClusterPullSecret()<br/>defaults.go:334"]
    end
    
    SetDefaults --> DefaultBuildType
    DefaultBuildType --> DefaultTagger
    DefaultTagger --> DefaultConcurrency
    
    DefaultConcurrency --> IterateArtifacts
    IterateArtifacts --> DefaultWorkspace
    DefaultWorkspace --> DefaultSync
    DefaultSync --> DefaultArtifactType
    
    DefaultArtifactType --> DockerDefaults
    DefaultArtifactType --> KanikoDefaults
    DefaultArtifactType --> CustomDefaults
    DefaultArtifactType --> BuildpackDefaults
    
    DockerDefaults --> IterateArtifacts
    IterateArtifacts --> DefaultLogs
    
    DefaultLogs --> DefaultRenderer
    DefaultRenderer --> DefaultDeployer
    DefaultDeployer --> ClusterNamespace
    ClusterNamespace --> ClusterTimeout
    ClusterTimeout --> ClusterSecrets
```

**Sources:** [pkg/skaffold/schema/defaults/defaults.go:45-119]()

### Key Default Values

| Field | Default Value | Function |
|-------|---------------|----------|
| `build.buildType` | `LocalBuild{}` | `defaultToLocalBuild()` [defaults.go:182-189]() |
| `build.tagPolicy` | `GitTagger{}` | `setDefaultTagger()` [defaults.go:237-243]() |
| `build.local.concurrency` | `1` | `setDefaultConcurrency()` [defaults.go:199-203]() |
| `artifact.workspace` | `"."` | `setDefaultWorkspace()` [defaults.go:286-288]() |
| `artifact.dockerArtifact.dockerfilePath` | `"Dockerfile"` | `setDockerArtifactDefaults()` [defaults.go:282-284]() |
| `deploy.logs.prefix` | `"container"` | `setDefaultLogsConfig()` [defaults.go:245-249]() |
| `render.generate.rawK8s` | `["k8s/*.yaml"]` | `SetDefaultRenderer()` [defaults.go:142-170]() |
| `deploy.deployType` | `KubectlDeploy{}` | `SetDefaultDeployer()` [defaults.go:173-180]() |

**Special Cases:**

- **Cluster Builder Artifacts:** If `build.cluster` is specified, artifacts default to `KanikoArtifact` instead of `DockerArtifact` [defaults.go:59-63]()
- **Buildpack Sync:** Buildpack artifacts default to `sync.auto = true` if no sync is specified [defaults.go:300-302]()
- **Jib Sync:** Jib artifacts default to `sync.auto = true` if an empty sync object is specified [defaults.go:294-296]()

**Sources:** [pkg/skaffold/schema/defaults/defaults.go:45-463](), [pkg/skaffold/constants/constants.go:150]()

---

## RunContext Construction

The `RunContext` struct combines the processed configuration with command-line options to create a unified execution context.

```mermaid
graph TB
    RunContextFunc["runContext()<br/>runner.go:80"]
    GetConfigSet["parser.GetConfigSet()<br/>Parse all configs"]
    SetDefaultsRendDep["setDefaultRendererAndDeployer()<br/>runner.go:153"]
    ValidateConfigs["validation.Process()<br/>Validate schema"]
    
    subgraph "RunContext Creation"
        GetRunContext["runcontext.GetRunContext()<br/>Create RunContext"]
        MergePipelines["Merge Multiple Configs<br/>runcontext.NewPipelines()"]
        MergeOptions["Merge CLI Options<br/>SkaffoldOptions"]
        SetKubeContext["Set Kubernetes Context<br/>From --kube-context or kubeconfig"]
        SetWorkingDir["Set Working Directory<br/>Current directory or --config path"]
    end
    
    ValidateWithContext["validation.ProcessWithRunContext()<br/>Context-aware validation"]
    ReturnContext["Return RunContext"]
    
    RunContextFunc --> GetConfigSet
    GetConfigSet --> SetDefaultsRendDep
    SetDefaultsRendDep --> ValidateConfigs
    
    ValidateConfigs --> GetRunContext
    GetRunContext --> MergePipelines
    MergePipelines --> MergeOptions
    MergeOptions --> SetKubeContext
    SetKubeContext --> SetWorkingDir
    
    SetWorkingDir --> ValidateWithContext
    ValidateWithContext --> ReturnContext
```

**RunContext Key Components:**

| Field | Type | Purpose |
|-------|------|---------|
| `Pipelines` | `runcontext.Pipelines` | Merged pipeline configurations from all configs |
| `Opts` | `config.SkaffoldOptions` | CLI flags and environment variables |
| `WorkingDir` | `string` | Base directory for relative paths |
| `KubeContext` | `string` | Target Kubernetes context |
| `Namespaces` | `[]string` | Target Kubernetes namespaces |

**Sources:** [cmd/skaffold/app/cmd/runner.go:80-105]()

### Multi-Config Handling

Skaffold supports multi-config projects where multiple `skaffold.yaml` files or multiple configs in a single file are merged into a single pipeline.

```mermaid
graph LR
    Config1["Config 1<br/>name: frontend"]
    Config2["Config 2<br/>name: backend"]
    Config3["Config 3<br/>name: database"]
    
    Merge["runcontext.NewPipelines()<br/>Merge by Name"]
    
    Pipeline["Unified Pipeline<br/>All Artifacts<br/>All Deployers<br/>All Test Cases"]
    
    Config1 --> Merge
    Config2 --> Merge
    Config3 --> Merge
    Merge --> Pipeline
```

When multiple configs are present:
- Artifacts from all configs are built together
- Deployers from all configs are executed in sequence
- Test cases from all configs are run together

**Sources:** [cmd/skaffold/app/cmd/runner.go:153-161]()

---

## Configuration Dependencies

Skaffold supports referencing other configuration files as dependencies using the `requires` field [pkg/skaffold/schema/latest/config.go:47-167]().

### Dependency Sources

| Source Type | Field | Description |
|-------------|-------|-------------|
| Local Path | `path` | Relative or absolute path to another `skaffold.yaml` |
| Git Repository | `git` | Clone from a git repository |
| Google Cloud Storage | `googleCloudStorage` | Download from GCS bucket |
| Google Cloud Build Repo v2 | `googleCloudBuildRepoV2` | Clone from Cloud Build 2nd gen repository |

### Dependency Processing Flow

```mermaid
graph TB
    ParseMain["Parse Main Config"]
    CheckDeps{"Has Dependencies<br/>in requires field?"}
    
    subgraph "Dependency Resolution"
        FetchDep["Fetch Dependency<br/>Clone/Download to cache"]
        ParseDepConfig["Parse Dependency Config"]
        CheckProfileMap{"Active Profiles<br/>in Mapping?"}
        ActivateDepProfiles["Activate Mapped Profiles<br/>in Dependency"]
        ApplyDepProfiles["Apply Profiles to Dependency"]
        MergeIntoMain["Merge Dependency into Main"]
    end
    
    CheckMoreDeps{"More<br/>Dependencies?"}
    Continue["Continue Processing<br/>Main Config"]
    
    ParseMain --> CheckDeps
    CheckDeps -->|"Yes"| FetchDep
    CheckDeps -->|"No"| Continue
    
    FetchDep --> ParseDepConfig
    ParseDepConfig --> CheckProfileMap
    CheckProfileMap -->|"Yes"| ActivateDepProfiles
    CheckProfileMap -->|"No"| ApplyDepProfiles
    ActivateDepProfiles --> ApplyDepProfiles
    ApplyDepProfiles --> MergeIntoMain
    MergeIntoMain --> CheckMoreDeps
    
    CheckMoreDeps -->|"Yes"| FetchDep
    CheckMoreDeps -->|"No"| Continue
```

**Profile Propagation:**

The `ProfileDependency` struct [pkg/skaffold/schema/latest/config.go:169-177]() controls how profiles are activated in dependencies:

```yaml
requires:
- path: ./backend/skaffold.yaml
  activeProfiles:
  - name: production       # Profile in dependency
    activatedBy:          # When these profiles are active in main config
    - prod
    - staging
```

**Sources:** [pkg/skaffold/schema/latest/config.go:148-167](), [pkg/skaffold/schema/latest/config.go:169-177]()

---

## Configuration Caching

Skaffold caches remote configuration dependencies (Git, GCS, Cloud Build Repo v2) to avoid re-fetching them on every run. The cache location is controlled by the `--remote-cache-dir` flag [cmd/skaffold/app/cmd/flags.go:145-150]().

**Cache Sync Modes:**

| Mode | Behavior | When to Use |
|------|----------|-------------|
| `always` (default) | Always sync to latest on access | Development with frequently changing dependencies |
| `missing` | Only clone if not present locally | CI/CD to avoid unnecessary fetches |
| `never` | User manages cache manually | Offline development or when using vendored dependencies |

**Sources:** [cmd/skaffold/app/cmd/flags.go:153-164]()

---

## Command-Line Options Integration

CLI flags and environment variables are merged with the parsed configuration to create the final `SkaffoldOptions` struct [pkg/skaffold/config/options.go:33-116]().

### Flag Precedence

Flags override configuration file values:

1. **CLI Flags** (highest priority)
2. **Environment Variables** (`SKAFFOLD_*`)
3. **Configuration File**
4. **Defaults** (lowest priority)

### Environment Variable Mapping

Each CLI flag has a corresponding environment variable. The mapping is defined in [cmd/skaffold/app/cmd/cmd.go:229-252]():

```
--namespace       → SKAFFOLD_NAMESPACE
--default-repo    → SKAFFOLD_DEFAULT_REPO
--profile         → SKAFFOLD_PROFILE
--cache-artifacts → SKAFFOLD_CACHE_ARTIFACTS
```

**Sources:** [cmd/skaffold/app/cmd/cmd.go:229-252](), [cmd/skaffold/app/cmd/flags.go:65-773](), [pkg/skaffold/config/options.go:33-116]()

---

## Auto-Configuration Fallback

If no `skaffold.yaml` file is found and `--auto-create-config` or `--auto` flags are set, Skaffold attempts to automatically generate a configuration [cmd/skaffold/app/cmd/runner.go:108-140]().

```mermaid
graph TB
    GetConfigSet["parser.GetConfigSet()"]
    CheckError{"Config File<br/>Not Found?"}
    CheckAutoFlags{"--auto-create-config<br/>or --auto?"}
    
    subgraph "Auto-Init Flow"
        RunInitializer["initializer.Transparent()<br/>Auto-detect project"]
        DetectBuilders["Detect Builders<br/>Dockerfiles, build.gradle, etc."]
        DetectDeployers["Detect Deployers<br/>k8s/*.yaml, helm charts, etc."]
        GenerateConfig["Generate skaffold.yaml<br/>In memory"]
        ApplyDefaults["defaults.Set()<br/>Apply defaults"]
    end
    
    ReturnGenerated["Return Generated Config"]
    ReturnError["Return Error"]
    ReturnLoaded["Return Loaded Config"]
    
    GetConfigSet --> CheckError
    CheckError -->|"Yes"| CheckAutoFlags
    CheckError -->|"No"| ReturnLoaded
    
    CheckAutoFlags -->|"Yes"| RunInitializer
    CheckAutoFlags -->|"No"| ReturnError
    
    RunInitializer --> DetectBuilders
    DetectBuilders --> DetectDeployers
    DetectDeployers --> GenerateConfig
    GenerateConfig --> ApplyDefaults
    ApplyDefaults --> ReturnGenerated
```

**Supported Auto-Detection:**

- **Builders:** Docker (Dockerfile), Jib (pom.xml/build.gradle), Buildpacks (auto-detect)
- **Deployers:** kubectl (k8s/*.yaml), Helm (Chart.yaml), Kustomize (kustomization.yaml)

**Sources:** [cmd/skaffold/app/cmd/runner.go:108-140]()

---

## Summary

Configuration processing in Skaffold is a multi-phase pipeline that:

1. **Loads and parses** YAML files, supporting multi-document configurations
2. **Detects and upgrades** schema versions for backward compatibility
3. **Activates and applies** profiles based on command, environment, and Kubernetes context
4. **Applies defaults** to ensure all fields have sensible values
5. **Creates a RunContext** by merging configuration with CLI options
6. **Validates** the final configuration before pipeline execution

This architecture enables flexible, environment-specific configurations while maintaining backward compatibility across schema versions. The separation of profiles, defaults, and CLI options provides multiple extension points for customizing Skaffold behavior without modifying core configuration files.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/build.go](pkg/skaffold/build/build.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/build/cluster/cluster.go](pkg/skaffold/build/cluster/cluster.go)
- [pkg/skaffold/build/cluster/types.go](pkg/skaffold/build/cluster/types.go)
- [pkg/skaffold/build/gcb/cloud_build.go](pkg/skaffold/build/gcb/cloud_build.go)
- [pkg/skaffold/build/gcb/types.go](pkg/skaffold/build/gcb/types.go)
- [pkg/skaffold/build/local/local.go](pkg/skaffold/build/local/local.go)
- [pkg/skaffold/build/local/local_test.go](pkg/skaffold/build/local/local_test.go)
- [pkg/skaffold/build/local/types.go](pkg/skaffold/build/local/types.go)
- [pkg/skaffold/docker/image.go](pkg/skaffold/docker/image.go)
- [pkg/skaffold/docker/image_test.go](pkg/skaffold/docker/image_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)
- [testutil/fake_image_api.go](testutil/fake_image_api.go)

</details>



## Purpose and Scope

The Build System is responsible for building container images from source code and making them accessible to the deployment target. It provides a pluggable architecture supporting three build strategies (local Docker daemon, Google Cloud Build, and in-cluster Kaniko) and six artifact types (Docker, Jib, Buildpacks, Ko, Bazel, Custom). This page covers the build pipeline orchestration, builder implementations, artifact-specific builders, and the caching optimization layer.

For information about configuration schema and profiles, see [Configuration System](#2). For deployment of built artifacts, see [Deployment System](#4). For the development loop that triggers builds on file changes, see [Development Loop](#5).

---

## Core Build Interfaces

The build system is organized around three key interface layers that enable pluggability and separation of concerns.

### Interface Hierarchy

```mermaid
graph TB
    Builder["Builder Interface<br/>(build.Builder)"]
    PipelineBuilder["PipelineBuilder Interface<br/>(build.PipelineBuilder)"]
    ArtifactBuilder["ArtifactBuilder Function<br/>(build.ArtifactBuilder)"]
    
    Builder -->|"creates"| PipelineBuilder
    PipelineBuilder -->|"returns"| ArtifactBuilder
    
    Builder -->|"Build(tags, artifacts)"| BuildResult["[]graph.Artifact"]
    PipelineBuilder -->|"Build(artifact)"| ArtifactBuilder
    ArtifactBuilder -->|"build(tag, platforms)"| TaggedImage["string (tagged image)"]
    
    subgraph "Top Level"
        Builder
    end
    
    subgraph "Pipeline Level"
        PipelineBuilder
        Local["local.Builder"]
        GCB["gcb.Builder"]
        Cluster["cluster.Builder"]
        
        PipelineBuilder -.->|"implements"| Local
        PipelineBuilder -.->|"implements"| GCB
        PipelineBuilder -.->|"implements"| Cluster
    end
    
    subgraph "Artifact Level"
        ArtifactBuilder
        Docker["dockerbuilder.Builder"]
        Jib["jib.Builder"]
        Buildpacks["buildpacks.Builder"]
        Ko["ko.Builder"]
        Bazel["bazel.Builder"]
        Custom["custom.Builder"]
        
        ArtifactBuilder -.->|"returns"| Docker
        ArtifactBuilder -.->|"returns"| Jib
        ArtifactBuilder -.->|"returns"| Buildpacks
        ArtifactBuilder -.->|"returns"| Ko
        ArtifactBuilder -.->|"returns"| Bazel
        ArtifactBuilder -.->|"returns"| Custom
    end
```

**Sources:** [pkg/skaffold/build/build.go:29-64](), [pkg/skaffold/build/local/types.go:126-130]()

### Builder Interface

The `Builder` interface is the top-level abstraction exposed to the Skaffold runner. It coordinates builds across multiple pipelines and handles artifact caching.

| Method | Description |
|--------|-------------|
| `Build(ctx, out, tags, platforms, artifacts)` | Builds specified artifacts and returns tagged images |
| `Prune(ctx, out)` | Removes images built by Skaffold |

The main implementation is `BuilderMux` which delegates to multiple `PipelineBuilder` instances based on artifact configuration.

**Sources:** [pkg/skaffold/build/build.go:29-38]()

### PipelineBuilder Interface

The `PipelineBuilder` interface represents a specific build strategy (local, GCB, or cluster). Each implementation determines where and how builds execute.

| Method | Description |
|--------|-------------|
| `PreBuild(ctx, out)` | One-time setup before any builds start |
| `Build(ctx, out, artifact)` | Returns an `ArtifactBuilder` for the given artifact |
| `PostBuild(ctx, out)` | Cleanup after all builds complete |
| `Concurrency()` | Maximum concurrent builds (0 = unlimited) |
| `PushImages()` | Whether images must be pushed to a registry |
| `SupportedPlatforms()` | Platforms this builder can target |
| `Prune(ctx, out)` | Remove images built by this pipeline |

**Sources:** [pkg/skaffold/build/build.go:42-64]()

### ArtifactBuilder Function

`ArtifactBuilder` is a function type that builds a single artifact with the specified tag and platforms. It is returned by `PipelineBuilder.Build()` and executed by the build orchestrator.

```go
type ArtifactBuilder func(ctx context.Context, out io.Writer, 
    artifact *latest.Artifact, tag string, 
    platforms platform.Matcher) (string, error)
```

The function returns the final tagged image reference (with digest or imageID).

**Sources:** [pkg/skaffold/build/local/local.go:33-39]()

---

## Pipeline Builder Implementations

Each `PipelineBuilder` implementation provides a different execution environment for building container images.

### Local Builder

```mermaid
graph TB
    LocalBuilder["local.Builder"]
    LocalDaemon["docker.LocalDaemon<br/>(Docker API client)"]
    PerArtifact["Per-Artifact Builders"]
    
    LocalBuilder -->|"uses"| LocalDaemon
    LocalBuilder -->|"delegates to"| PerArtifact
    
    subgraph "local.Builder Fields"
        local["local: latest.LocalBuild"]
        localDocker["localDocker: docker.LocalDaemon"]
        pushImages["pushImages: bool"]
        prune["prune: bool"]
        artifactStore["artifactStore: build.ArtifactStore"]
    end
    
    subgraph "Build Workflow"
        Build["Build(artifact)"]
        Build --> CheckDocker["Check Docker daemon available"]
        CheckDocker --> SelectBuilder["newPerArtifactBuilder(artifact)"]
        SelectBuilder --> ExecuteBuild["builder.Build(tag, platforms)"]
        ExecuteBuild --> TagOrPush{"pushImages?"}
        TagOrPush -->|"false"| TagWithID["TagWithImageID(imageID)"]
        TagOrPush -->|"true"| Push["Push to registry"]
        Push --> TagWithDigest["TagWithDigest(digest)"]
    end
    
    LocalBuilder -.-> local
    LocalBuilder -.-> localDocker
    LocalBuilder -.-> pushImages
    LocalBuilder -.-> prune
    LocalBuilder -.-> artifactStore
```

**Sources:** [pkg/skaffold/build/local/types.go:42-61](), [pkg/skaffold/build/local/local.go:83-130]()

The `local.Builder` builds images using the local Docker daemon. Key characteristics:

- **Location:** Builds execute on the developer's machine
- **Docker Daemon:** Requires a running Docker daemon (local or remote via `DOCKER_HOST`)
- **Push Decision:** Controlled by `local.push` config or `--push` flag
- **Concurrency:** Configurable via `local.concurrency` (default: 1)
- **Image Tagging:** 
  - Local builds: Tagged with imageID (e.g., `image:sha256:abc123`)
  - Remote builds: Tagged with digest (e.g., `image:tag@sha256:def456`)

**Builder Instantiation:**

[pkg/skaffold/build/local/types.go:83-124]() shows the `NewBuilder` function which:
1. Connects to Docker daemon via `docker.NewAPIClient()`
2. Determines `pushImages` based on flags, config, and cluster settings
3. Initializes pruning and caching components
4. Returns configured `local.Builder` instance

**Build Execution Flow:**

[pkg/skaffold/build/local/local.go:83-130]() implements `buildArtifact`:
1. Check if Docker daemon is available (fail fast)
2. Create per-artifact builder via `newPerArtifactBuilder()`
3. Execute build with target platforms
4. If `pushImages=true`: Push to registry and return digest
5. If `pushImages=false`: Tag with imageID for local use
6. In dev mode: Asynchronously prune previous image versions

### Google Cloud Build (GCB)

```mermaid
graph TB
    GCBBuilder["gcb.Builder"]
    CloudBuild["cloudbuild.Service<br/>(GCP API)"]
    CloudStorage["cstorage.Client<br/>(GCS API)"]
    
    GCBBuilder -->|"uses"| CloudBuild
    GCBBuilder -->|"uses"| CloudStorage
    
    subgraph "gcb.Builder Fields"
        gcbConfig["*latest.GoogleCloudBuild"]
        ProjectID["ProjectID: string"]
        Bucket["Bucket: string"]
        Region["Region: string"]
        WorkerPool["WorkerPool: string"]
    end
    
    subgraph "Build Workflow"
        Start["buildArtifactWithCloudBuild()"]
        Start --> CreateBucket["Create GCS bucket if needed"]
        CreateBucket --> GetDeps["sourceDependencies.SingleArtifactDependencies()"]
        GetDeps --> Upload["Upload source archive to GCS"]
        Upload --> GenBuildSpec["Generate cloudbuild.Build spec"]
        GenBuildSpec --> Submit["Submit build to Cloud Build API"]
        Submit --> Poll["Poll build status<br/>(with exponential backoff)"]
        Poll --> Stream["Stream logs from GCS"]
        Stream --> Complete{"Status?"}
        Complete -->|"SUCCESS"| GetDigest["Extract digest from results"]
        Complete -->|"FAILURE/TIMEOUT/etc"| Error["Return error"]
        GetDigest --> Cleanup["Delete source archive from GCS"]
    end
    
    GCBBuilder -.-> gcbConfig
    GCBBuilder -.-> ProjectID
    GCBBuilder -.-> Bucket
    GCBBuilder -.-> Region
    GCBBuilder -.-> WorkerPool
```

**Sources:** [pkg/skaffold/build/gcb/types.go:81-90](), [pkg/skaffold/build/gcb/cloud_build.go:73-282]()

The `gcb.Builder` executes builds on Google Cloud Build infrastructure. Key characteristics:

- **Location:** Builds execute on GCP infrastructure
- **Source Upload:** Entire workspace uploaded to GCS as tar.gz
- **Build Spec:** Generates `cloudbuild.Build` YAML with steps for each artifact type
- **Concurrency:** Configurable via `googleCloudBuild.concurrency`
- **Regional Builds:** Supports `region` and `workerPool` for private worker pools
- **Always Pushes:** Images are always pushed to a registry (returns digest)

**Build Execution Workflow:**

[pkg/skaffold/build/gcb/cloud_build.go:73-282]() implements `buildArtifactWithCloudBuild`:

1. **Initialize Clients:** Create Cloud Build and Cloud Storage API clients
2. **Project/Bucket Setup:**
   - Extract or determine GCP project ID
   - Create GCS bucket if it doesn't exist (format: `{projectID}_cloudbuild`)
3. **Dependency Collection:** Get all source files via `sourceDependencies`
4. **Source Upload:** Package and upload workspace to `gs://{bucket}/source/{uuid}.tar.gz`
5. **Build Spec Generation:** Create `cloudbuild.Build` with artifact-specific steps
6. **Build Submission:** Call `Projects.Builds.Create` (global) or `Projects.Locations.Builds.Create` (regional)
7. **Status Polling:** Poll build status every 1 second with exponential backoff
8. **Log Streaming:** Stream build logs from GCS object `log-{buildID}.txt`
9. **Result Extraction:** Get image digest from `Build.Results.Images[0].Digest`
10. **Cleanup:** Delete source archive from GCS

**Error Handling:**

[pkg/skaffold/build/gcb/cloud_build.go:234-270]() handles various build states:
- `QUEUED`, `WORKING`, `UNKNOWN`: Continue polling
- `SUCCESS`: Extract digest and complete
- `FAILURE`, `INTERNAL_ERROR`, `TIMEOUT`, `CANCELLED`: Return actionable error

### Cluster Builder

```mermaid
graph TB
    ClusterBuilder["cluster.Builder"]
    Kaniko["Kaniko Pod<br/>(in-cluster executor)"]
    Kubectl["kubectl.CLI"]
    
    ClusterBuilder -->|"creates"| Kaniko
    ClusterBuilder -->|"uses"| Kubectl
    
    subgraph "cluster.Builder Fields"
        clusterDetails["*latest.ClusterDetails"]
        Namespace["Namespace: string"]
        PullSecret["PullSecretName: string"]
        DockerConfig["DockerConfig: *latest.DockerConfig"]
        Timeout["Timeout: time.Duration"]
    end
    
    subgraph "Build Workflow"
        PreBuild["PreBuild()"]
        PreBuild --> SetupPullSecret["setupPullSecret()"]
        SetupPullSecret --> SetupDockerConfig["setupDockerConfigSecret()"]
        
        Build["Build(artifact)"]
        Build --> CheckType{"Artifact<br/>Type?"}
        CheckType -->|"Kaniko"| BuildKaniko["buildWithKaniko()"]
        CheckType -->|"Custom"| BuildCustom["custom.NewArtifactBuilder()"]
        
        BuildKaniko --> CreatePod["Create Kaniko pod spec"]
        CreatePod --> ApplyPod["kubectl apply -f pod.yaml"]
        ApplyPod --> WaitComplete["Wait for pod completion"]
        WaitComplete --> StreamLogs["kubectl logs -f"]
        StreamLogs --> GetDigest["Extract digest from logs"]
        
        PostBuild["PostBuild()"]
        PostBuild --> Teardown["Execute teardownFunc[]<br/>(delete secrets)"]
    end
    
    ClusterBuilder -.-> clusterDetails
    ClusterBuilder -.-> Namespace
    ClusterBuilder -.-> PullSecret
    ClusterBuilder -.-> DockerConfig
    ClusterBuilder -.-> Timeout
```

**Sources:** [pkg/skaffold/build/cluster/types.go:34-44](), [pkg/skaffold/build/cluster/cluster.go:35-96]()

The `cluster.Builder` executes builds inside a Kubernetes cluster using Kaniko or custom builders. Key characteristics:

- **Location:** Builds execute as Kubernetes pods in the target cluster
- **Kaniko:** Uses Google's Kaniko image to build without Docker daemon
- **Secrets Management:** Automatically creates pull secrets and Docker config secrets
- **Namespace:** Builds run in specified namespace (default: `default`)
- **Timeout:** Configurable build timeout (default: 20 minutes)
- **Always Pushes:** Images are pushed to registry (returns digest)

**Secrets Setup:**

[pkg/skaffold/build/cluster/cluster.go:41-56]() in `PreBuild()`:
1. `setupPullSecret()`: Creates secret for pulling base images
2. `setupDockerConfigSecret()`: Creates secret for pushing built images
3. Both are added to `teardownFunc` for cleanup in `PostBuild()`

**Kaniko Build Process:**

The cluster builder primarily supports Kaniko artifacts, which execute builds without requiring a Docker daemon:

1. **Pod Specification:** Generate Kaniko pod YAML with:
   - Init container to copy source files
   - Kaniko container with build arguments
   - Volume mounts for source and secrets
2. **Pod Execution:** Apply pod via kubectl and wait for completion
3. **Log Streaming:** Stream logs from Kaniko container
4. **Digest Extraction:** Parse digest from Kaniko output logs

---

## Per-Artifact Builders

Each artifact type has a specialized builder that understands how to build that specific artifact format. The `PipelineBuilder` delegates to these based on the artifact's configuration.

### Artifact Builder Selection

```mermaid
graph TB
    Artifact["latest.Artifact"]
    
    Artifact --> Type{"Artifact<br/>Type?"}
    
    Type -->|"DockerArtifact"| Docker["dockerbuilder.Builder<br/>Builds from Dockerfile"]
    Type -->|"JibArtifact"| Jib["jib.Builder<br/>Builds Java without Docker"]
    Type -->|"BuildpackArtifact"| Buildpacks["buildpacks.Builder<br/>Cloud Native Buildpacks"]
    Type -->|"KoArtifact"| Ko["ko.Builder<br/>Builds Go apps"]
    Type -->|"BazelArtifact"| Bazel["bazel.Builder<br/>Bazel build system"]
    Type -->|"CustomArtifact"| Custom["custom.Builder<br/>Arbitrary build command"]
    
    subgraph "Docker Builder"
        Docker --> DockerAPI["Uses docker.LocalDaemon"]
        Docker --> Dockerfile["Parses Dockerfile"]
        Docker --> BuildArgs["Evaluates build args"]
        Docker --> BuildContext["Creates tar context"]
    end
    
    subgraph "Jib Builder"
        Jib --> Maven["Maven/Gradle wrapper"]
        Jib --> NoDocker["No Docker daemon needed"]
        Jib --> Registry["Pushes layers directly"]
    end
    
    subgraph "Buildpacks Builder"
        Buildpacks --> Pack["pack CLI"]
        Buildpacks --> Builder["Builder image"]
        Buildpacks --> AutoDetect["Auto-detects app type"]
    end
```

**Sources:** [pkg/skaffold/build/local/types.go:132-158]()

The `newPerArtifactBuilder()` function in [pkg/skaffold/build/local/types.go:132-158]() demonstrates the selection logic:

```go
switch {
case a.DockerArtifact != nil:
    return dockerbuilder.NewArtifactBuilder(...)
case a.BazelArtifact != nil:
    return bazel.NewArtifactBuilder(...)
case a.JibArtifact != nil:
    return jib.NewArtifactBuilder(...)
case a.CustomArtifact != nil:
    return custom.NewArtifactBuilder(...)
case a.BuildpackArtifact != nil:
    return buildpacks.NewArtifactBuilder(...)
case a.KoArtifact != nil:
    return ko.NewArtifactBuilder(...)
}
```

### Docker Artifact Builder

The Docker artifact builder is the most common, building images from a Dockerfile using the Docker daemon.

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `docker.LocalDaemon` | Interface to Docker API ([pkg/skaffold/docker/image.go:82-114]()) |
| `CreateDockerTarContext` | Packages workspace into tar for Docker API |
| `EvalBuildArgsWithEnv` | Expands build args with environment variables |
| `dockerbuilder.Builder` | Orchestrates Docker build process |

**Build Process:**

[pkg/skaffold/docker/image.go:319-403]() implements `LocalDaemon.Build()`:

1. **Validate Compatibility:** Check BuildKit requirements for secrets/ssh
2. **Evaluate Build Args:** Expand template variables in build arguments
3. **Get Auth Configs:** Fetch Docker registry credentials
4. **Create Build Context:** Package source files into tar stream
5. **Execute Build:** Call `ImageBuild` API with options:
   - Tags, Dockerfile path, build args
   - Cache-from images, target stage
   - Network mode, extra hosts
   - NoCache, PullParent flags
6. **Stream Output:** Display build progress and capture imageID
7. **Return Result:** Return imageID for local builds

**Build Options:**

[pkg/skaffold/docker/image.go:116-121]() defines `BuildOptions`:
```go
type BuildOptions struct {
    Tag            string                 // Final image tag
    Mode           config.RunMode         // dev/debug/build/run
    ExtraBuildArgs map[string]*string     // Additional build args
}
```

### Jib Artifact Builder

Jib builds Java applications without Docker, pushing layers directly to registries. This provides faster builds by skipping Docker daemon interaction and optimizing layer caching.

**Advantages:**
- No Docker daemon required
- Better layer caching (separates dependencies from application code)
- Faster incremental builds
- Works with Maven and Gradle

**Build Types:**
- **JVM:** Standard Java application
- **Native:** GraalVM native image

### Buildpacks Artifact Builder

Cloud Native Buildpacks auto-detect application type and build appropriate images using builder images that contain buildpack implementations.

**Key Features:**
- Auto-detection of language/framework
- Standard builder images (e.g., `gcr.io/buildpacks/builder:v1`)
- No Dockerfile required
- Reproducible builds with BOM (Bill of Materials)

### Custom Artifact Builder

The custom artifact builder executes arbitrary shell commands to build images. This provides maximum flexibility for custom build processes.

**Use Cases:**
- Legacy build systems
- Multi-stage builds with external tools
- Complex build orchestration
- Non-containerized build tools

---

## LocalDaemon Interface

The `LocalDaemon` interface provides a comprehensive abstraction over the Docker API, used by local and cluster builders.

### Interface Methods

```mermaid
graph TB
    LocalDaemon["docker.LocalDaemon Interface"]
    
    subgraph "Image Operations"
        Build["Build(workspace, artifact, opts)<br/>Build image from Dockerfile"]
        Push["Push(ref)<br/>Push to registry"]
        Pull["Pull(ref, platform)<br/>Pull from registry"]
        Load["Load(input, ref)<br/>Load from tar"]
        Tag["Tag(image, ref)<br/>Tag existing image"]
        TagWithImageID["TagWithImageID(ref, imageID)<br/>Create unique tag"]
    end
    
    subgraph "Image Inspection"
        ImageID["ImageID(ref)<br/>Get image ID for tag"]
        ImageExists["ImageExists(ref)<br/>Check if image exists"]
        ImageInspect["ImageInspectWithRaw(image)<br/>Get full image details"]
        ConfigFile["ConfigFile(image)<br/>Get image config (cached)"]
    end
    
    subgraph "Container Operations"
        Run["Run(opts)<br/>Create and start container"]
        ContainerLogs["ContainerLogs(id)<br/>Stream container logs"]
        Delete["Delete(id)<br/>Stop and remove container"]
        Stop["Stop(id, timeout)<br/>Stop container"]
    end
    
    subgraph "Maintenance"
        Prune["Prune(images, pruneChildren)<br/>Remove specified images"]
        ImageRemove["ImageRemove(image, opts)<br/>Remove single image"]
        DiskUsage["DiskUsage()<br/>Get layer storage size"]
    end
    
    LocalDaemon --> Build
    LocalDaemon --> Push
    LocalDaemon --> Pull
    LocalDaemon --> Load
    LocalDaemon --> Tag
    LocalDaemon --> TagWithImageID
    LocalDaemon --> ImageID
    LocalDaemon --> ImageExists
    LocalDaemon --> ImageInspect
    LocalDaemon --> ConfigFile
    LocalDaemon --> Run
    LocalDaemon --> ContainerLogs
    LocalDaemon --> Delete
    LocalDaemon --> Stop
    LocalDaemon --> Prune
    LocalDaemon --> ImageRemove
    LocalDaemon --> DiskUsage
```

**Sources:** [pkg/skaffold/docker/image.go:82-114]()

### Implementation: localDaemon

[pkg/skaffold/docker/image.go:123-130]() defines the concrete implementation:

```go
type localDaemon struct {
    cfg            Config
    forceRemove    bool
    apiClient      client.CommonAPIClient  // Docker API client
    extraEnv       []string                // Environment for docker context
    imageCache     map[string]*v1.ConfigFile  // Cached image configs
    imageCacheLock sync.Mutex
}
```

**Key Methods:**

| Method | File Location | Description |
|--------|---------------|-------------|
| `Build` | [pkg/skaffold/docker/image.go:319-403]() | Builds image using Docker API, streams output, returns imageID |
| `Push` | [pkg/skaffold/docker/image.go:412-459]() | Pushes image to registry, checks if already pushed, returns digest |
| `Pull` | [pkg/skaffold/docker/image.go:490-529]() | Pulls image with credentials, falls back to anonymous if unauthorized |
| `TagWithImageID` | [pkg/skaffold/docker/image.go:556-572]() | Creates unique tag from imageID for Kubernetes |
| `ConfigFile` | [pkg/skaffold/docker/image.go:284-310]() | Retrieves and caches image configuration |

### Build Process Details

The `Build()` method in [pkg/skaffold/docker/image.go:319-403]() demonstrates the complete Docker build flow:

1. **Check BuildKit Compatibility:** [pkg/skaffold/docker/image.go:323-325]()
   - Validates secrets and SSH requirements need BuildKit
2. **Evaluate Build Arguments:** [pkg/skaffold/docker/image.go:326-333]()
   - Expands template variables with environment
3. **Get Registry Auth:** [pkg/skaffold/docker/image.go:337]()
   - Fetches all registry authentication configs
4. **Create Build Context:** [pkg/skaffold/docker/image.go:339-348]()
   - Packages workspace into tar stream in goroutine
   - Uses `CreateDockerTarContext` with Dockerfile and build args
5. **Execute Build:** [pkg/skaffold/docker/image.go:353-365]()
   - Calls `apiClient.ImageBuild()` with comprehensive options
6. **Stream Output:** [pkg/skaffold/docker/image.go:385-391]()
   - Parses JSON messages, displays progress, extracts imageID
7. **Fallback ID Lookup:** [pkg/skaffold/docker/image.go:393-400]()
   - If imageID not in response, query via `ImageID(tag)`

---

## Build Orchestration

The build orchestration layer coordinates building multiple artifacts, handling dependencies, parallelization, and error handling.

### Build Execution Flow

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Builder as BuilderMux
    participant Cache as ArtifactCache
    participant Pipeline as PipelineBuilder
    participant Artifact as ArtifactBuilder
    
    Runner->>Builder: Build(tags, platforms, artifacts)
    Builder->>Cache: Build(tags, artifacts, buildAndTest)
    
    Cache->>Cache: lookupArtifacts()<br/>(parallel hash computation)
    
    loop For each artifact
        Cache->>Cache: Check cache with hash
        alt Cache hit
            Cache->>Cache: Tag or push existing image
        else Cache miss
            Cache->>Cache: Add to needToBuild list
        end
    end
    
    Cache->>Builder: Call buildAndTest(needToBuild)
    
    Builder->>Builder: resolveDependencies()<br/>(topological sort)
    Builder->>Builder: Create build graph
    
    loop Build in dependency order
        Builder->>Pipeline: Build(artifact)
        Pipeline->>Artifact: Returns ArtifactBuilder func
        Builder->>Artifact: Execute build(tag, platforms)
        Artifact-->>Builder: Return tagged image
        Builder->>Cache: AddArtifact(result)
    end
    
    Builder-->>Cache: Return built artifacts
    Cache-->>Runner: Return all artifacts (built + cached)
```

**Sources:** [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/runner/new.go:146-156]()

### Dependency Resolution

Artifacts can depend on other artifacts, requiring builds in topological order. The dependency graph is maintained by `graph.ArtifactGraph`.

**Dependency Declaration:**

```yaml
artifacts:
  - image: base-image
    docker:
      dockerfile: Dockerfile.base
  - image: app-image
    docker:
      dockerfile: Dockerfile
    requires:
      - image: base-image
        alias: BASE
```

**Resolution Process:**

1. **Build Graph:** Create directed acyclic graph (DAG) of artifact dependencies
2. **Topological Sort:** Order artifacts so dependencies build first
3. **Validation:** Detect cycles and missing dependencies
4. **Build Args Injection:** Required artifacts passed as build args/env vars

[pkg/skaffold/build/cache/hash.go:82-89]() shows recursive hash computation that includes dependency hashes:

```go
for _, dep := range sortedDependencies(a, h.artifacts) {
    depHash, err := h.hash(ctx, out, dep, platforms, tag)
    if err != nil {
        return "", err
    }
    hashes = append(hashes, depHash)
}
```

### Parallel Execution

Build concurrency is controlled per `PipelineBuilder`:

| Builder Type | Default Concurrency | Configuration |
|--------------|---------------------|---------------|
| Local | 1 | `local.concurrency` |
| GCB | 0 (unlimited) | `googleCloudBuild.concurrency` |
| Cluster | 0 (unlimited) | `cluster.concurrency` |

When concurrency > 1 or unlimited:
- Independent artifacts build in parallel
- Dependencies enforce ordering constraints
- Shared resources (Docker daemon) are thread-safe

---

## Build Caching

The caching system avoids rebuilding unchanged artifacts by computing content hashes and storing build results.

### Cache Architecture

```mermaid
graph TB
    Cache["cache struct"]
    ArtifactCache["artifactCache: map[hash]ImageDetails"]
    CacheFile["~/.skaffold/cache<br/>(YAML file)"]
    
    Cache -->|"stores"| ArtifactCache
    ArtifactCache -->|"persisted to"| CacheFile
    
    subgraph "Hash Computation"
        Hasher["artifactHasher"]
        DepLister["DependencyLister<br/>(file dependencies)"]
        ArtifactConfig["Artifact configuration"]
        FilesHash["Hash of source files"]
        BuildArgs["Build arguments hash"]
        Platforms["Target platforms"]
        
        Hasher -->|"uses"| DepLister
        Hasher -->|"includes"| ArtifactConfig
        Hasher -->|"includes"| FilesHash
        Hasher -->|"includes"| BuildArgs
        Hasher -->|"includes"| Platforms
    end
    
    subgraph "ImageDetails"
        ID["ID: string<br/>(Docker imageID)"]
        Digest["Digest: string<br/>(Registry digest)"]
    end
    
    ArtifactCache -->|"maps to"| ID
    ArtifactCache -->|"maps to"| Digest
    
    subgraph "Cache Operations"
        Lookup["lookupArtifacts()"]
        Add["AddArtifact()"]
        Save["saveArtifactCache()"]
        
        Lookup -->|"reads"| ArtifactCache
        Add -->|"writes"| ArtifactCache
        Save -->|"persists"| CacheFile
    end
```

**Sources:** [pkg/skaffold/build/cache/cache.go:48-61](), [pkg/skaffold/build/cache/hash.go:49-68]()

### Cache Data Structures

[pkg/skaffold/build/cache/cache.go:39-46]() defines the cache types:

```go
type ImageDetails struct {
    Digest string `yaml:"digest,omitempty"`  // Registry digest
    ID     string `yaml:"id,omitempty"`      // Local Docker imageID
}

type ArtifactCache map[string]ImageDetails  // hash -> details
```

The `cache` struct in [pkg/skaffold/build/cache/cache.go:49-61]():
```go
type cache struct {
    artifactCache      ArtifactCache           // Hash to image mapping
    hashByName         map[string]string       // ImageName to current hash
    artifactGraph      graph.ArtifactGraph     // Dependency graph
    artifactStore      build.ArtifactStore     // Current build results
    cacheMutex         sync.RWMutex            // Thread-safe access
    client             docker.LocalDaemon      // Docker client
    cfg                Config                  // Runtime config
    cacheFile          string                  // Cache persistence file
    isLocalImage       func(string) (bool, error)
    importMissingImage func(string) (bool, error)
    lister             DependencyLister        // Dependency lister
}
```

### Hash Computation

The hash uniquely identifies an artifact's build inputs. Changes to any input invalidate the cache.

**Hash Inputs:** [pkg/skaffold/build/cache/hash.go:105-151]()

1. **Artifact Configuration:** JSON of artifact type (Docker, Jib, etc.) and its settings
2. **Source Files:** SHA256 hash of each file from `DependencyLister`
3. **Build Arguments:** Evaluated build args (with env var expansion)
4. **Target Platforms:** List of target OS/architecture combinations
5. **Dependency Hashes:** Recursively included for required artifacts

**Hash Algorithm:**

[pkg/skaffold/build/cache/hash.go:155-163]():
```go
func encode(inputs []string) (string, error) {
    hasher := sha256.New()
    enc := json.NewEncoder(hasher)
    if err := enc.Encode(inputs); err != nil {
        return "", err
    }
    return hex.EncodeToString(hasher.Sum(nil)), nil
}
```

### Cache Lookup Process

```mermaid
graph TB
    Start["lookupArtifacts()"]
    Start --> Parallel["For each artifact (parallel)"]
    
    Parallel --> Hash["Compute artifact hash"]
    Hash --> CacheLookup{"Hash in<br/>artifactCache?"}
    
    CacheLookup -->|"No"| TryImport{"tryImportMissing?"}
    TryImport -->|"Yes"| Pull["Pull from registry"]
    Pull --> AddCache["Add to cache"]
    TryImport -->|"No"| NeedsBuilding["needsBuilding{hash}"]
    CacheLookup -->|"Yes"| HasDetails["ImageDetails found"]
    
    HasDetails --> LocalOrRemote{"isLocalImage?"}
    
    LocalOrRemote -->|"Local"| CheckLocal["lookupLocal()"]
    CheckLocal --> LocalExists{"ImageID<br/>exists?"}
    LocalExists -->|"Same tag"| Found["found{hash}"]
    LocalExists -->|"Different tag"| NeedsTagging["needsLocalTagging{hash,tag,imageID}"]
    LocalExists -->|"Missing"| NeedsBuilding
    
    LocalOrRemote -->|"Remote"| CheckRemote["lookupRemote()"]
    CheckRemote --> RemoteExists{"Digest<br/>exists?"}
    RemoteExists -->|"Same tag"| Found
    RemoteExists -->|"Different tag"| NeedsPushing["needsRemoteTagging{hash,tag,digest}"]
    RemoteExists -->|"Local only"| NeedsPush["needsPushing{hash,tag,imageID}"]
    RemoteExists -->|"Missing"| NeedsBuilding
    
    Found --> Return["Return cacheDetails"]
    NeedsTagging --> Return
    NeedsPushing --> Return
    NeedsPush --> Return
    NeedsBuilding --> Return
```

**Sources:** [pkg/skaffold/build/cache/lookup.go:37-96](), [pkg/skaffold/build/cache/lookup.go:98-145]()

### Cache Details Types

[pkg/skaffold/build/cache/details.go:29-124]() defines result types from cache lookup:

| Type | Meaning | Action Required |
|------|---------|-----------------|
| `failed{err}` | Cache lookup error | Propagate error |
| `needsBuilding{hash}` | No cached image | Build artifact |
| `found{hash}` | Image cached with correct tag | Use as-is |
| `needsLocalTagging{hash,tag,imageID}` | Local image with wrong tag | Execute `docker.Tag()` |
| `needsRemoteTagging{hash,tag,digest}` | Remote image with wrong tag | Execute `AddRemoteTag()` |
| `needsPushing{hash,tag,imageID}` | Local image needs push | Execute `docker.Push()` |

### Cache Persistence

**File Location:** [pkg/skaffold/build/cache/cache.go:136-146]()
- Default: `~/.skaffold/cache`
- Configurable: `--cache-file` flag or `SKAFFOLD_CACHE_FILE` env var

**Save Operation:** [pkg/skaffold/build/cache/cache.go:160-167]()
- Marshals `ArtifactCache` to YAML
- Writes atomically to cache file
- Called after build completion

**Load Operation:** [pkg/skaffold/build/cache/cache.go:148-158]()
- Reads YAML from cache file
- Unmarshals into `ArtifactCache` map
- Empty cache if file doesn't exist

---

## Build Configuration

Build behavior is controlled through `skaffold.yaml` and runtime flags.

### Configuration Structure

```yaml
build:
  # Local build configuration
  local:
    push: false              # Push to registry (default: cluster.pushImages)
    useBuildkit: true        # Enable Docker BuildKit
    useDockerCLI: false      # Use docker CLI instead of API
    concurrency: 1           # Parallel builds (0 = unlimited)
    tryImportMissing: false  # Import missing images from registry
  
  # Google Cloud Build configuration
  googleCloudBuild:
    projectId: my-project
    bucket: my-bucket        # GCS bucket (default: {projectId}_cloudbuild)
    region: us-central1      # Regional builds
    workerPool: projects/my-project/locations/us-central1/workerPools/my-pool
    timeout: 20m
    concurrency: 0
  
  # Cluster build configuration
  cluster:
    namespace: default
    timeout: 20m
    pullSecretName: pull-secret
    dockerConfig:
      secretName: docker-config
    concurrency: 0
  
  # Artifact definitions
  artifacts:
    - image: my-app
      docker:
        dockerfile: Dockerfile
        target: production
        buildArgs:
          VERSION: "{{.VERSION}}"
        cacheFrom:
          - my-app:latest
```

### Builder Selection Logic

[pkg/skaffold/runner/new.go:146-152]() shows how the builder is chosen:

```go
builder, err = build.NewBuilderMux(runCtx, store, artifactCache, 
    func(p latest.Pipeline) (build.PipelineBuilder, error) {
        pb, err := GetBuilder(ctx, runCtx, store, sourceDependencies, p)
        if err != nil {
            return nil, err
        }
        return withPipelineBuildHooks(pb, p.Build.Hooks), nil
    })
```

The `GetBuilder` function checks the pipeline configuration:
- If `googleCloudBuild != nil`: Create `gcb.Builder`
- Else if `cluster != nil`: Create `cluster.Builder`
- Else: Create `local.Builder` (default)

### Build Options

Runtime flags override configuration:

| Flag | Effect | Scope |
|------|--------|-------|
| `--push` | Force push images to registry | Local builds only |
| `--cache-artifacts` | Enable/disable artifact caching | All builds |
| `--cache-file` | Specify cache file location | All builds |
| `--platform` | Target platforms for multi-arch | Local/GCB builds |
| `-p, --profile` | Activate configuration profile | All builds |

---

## Summary

The Build System provides a flexible, pluggable architecture for building container images:

**Three-Layer Architecture:**
1. **Builder (Top):** Coordinates multi-pipeline builds with caching
2. **PipelineBuilder (Middle):** Implements build strategies (local/GCB/cluster)
3. **ArtifactBuilder (Bottom):** Handles artifact-specific builds (Docker/Jib/etc)

**Key Design Patterns:**
- **Interface-based pluggability:** Each layer defines clear interfaces
- **Strategy pattern:** Multiple interchangeable implementations
- **Dependency injection:** Builders receive collaborators via constructors
- **Caching optimization:** Content-addressed caching with hash computation

**Build Locations:**
- **Local:** Developer machine with Docker daemon
- **GCB:** Google Cloud Platform infrastructure
- **Cluster:** In-cluster Kubernetes pods (Kaniko)

**Artifact Types Supported:** Docker, Jib, Buildpacks, Ko, Bazel, Custom

**Performance Optimizations:**
- Parallel builds (configurable concurrency)
- Artifact caching with content hashing
- Dependency-aware build ordering
- Incremental rebuilds in dev mode

For more information on triggering builds during development, see [Development Loop](#5). For configuration of build settings, see [Configuration System](#2).

---

# Page: Build Pipeline Architecture

# Build Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/build.go](pkg/skaffold/build/build.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/build/cluster/cluster.go](pkg/skaffold/build/cluster/cluster.go)
- [pkg/skaffold/build/cluster/types.go](pkg/skaffold/build/cluster/types.go)
- [pkg/skaffold/build/gcb/cloud_build.go](pkg/skaffold/build/gcb/cloud_build.go)
- [pkg/skaffold/build/gcb/types.go](pkg/skaffold/build/gcb/types.go)
- [pkg/skaffold/build/local/local.go](pkg/skaffold/build/local/local.go)
- [pkg/skaffold/build/local/local_test.go](pkg/skaffold/build/local/local_test.go)
- [pkg/skaffold/build/local/types.go](pkg/skaffold/build/local/types.go)
- [pkg/skaffold/docker/image.go](pkg/skaffold/docker/image.go)
- [pkg/skaffold/docker/image_test.go](pkg/skaffold/docker/image_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)
- [testutil/fake_image_api.go](testutil/fake_image_api.go)

</details>



## Purpose and Scope

This document describes the build pipeline architecture in Skaffold, focusing on how artifacts are built from source code to container images. The build pipeline is responsible for:

- Computing artifact hashes and checking the cache
- Resolving dependencies between artifacts
- Orchestrating parallel builds
- Dispatching to the appropriate builder (local, GCB, or cluster)
- Selecting artifact-specific builders (Docker, Jib, Buildpacks, etc.)
- Tagging and pushing images

For information about specific builder implementations, see [Local Docker Builds](#3.2), [Remote and Cluster Builds](#3.3), and [Build Caching](#3.5). For deployment after building, see [Deployment System](#4).

---

## Build Pipeline Overview

The build pipeline transforms artifact definitions from `skaffold.yaml` into built container images. It operates in several distinct phases, with each phase handling a specific aspect of the build process.

```mermaid
graph TB
    subgraph Input
        A["Artifact Definitions<br/>(from skaffold.yaml)"]
        B["tag.ImageTags<br/>(computed tags)"]
        C["platform.Resolver<br/>(target platforms)"]
    end
    
    subgraph "Cache Layer"
        D["cache.Build()"]
        E["Hash Computation"]
        F["Cache Lookup"]
        G{Cache Hit?}
    end
    
    subgraph "Build Orchestration"
        H["Dependency Resolution<br/>graph.ArtifactGraph"]
        I["Topological Sort"]
        J["Parallel Execution<br/>(with concurrency control)"]
    end
    
    subgraph "Builder Selection"
        K{Builder Type?}
        L["local.Builder"]
        M["gcb.Builder"]
        N["cluster.Builder"]
    end
    
    subgraph "Artifact Builder Dispatch"
        O["newPerArtifactBuilder()"]
        P["Docker/Jib/Buildpacks/Ko/Bazel/Custom"]
    end
    
    subgraph "Image Operations"
        Q["Tag Image"]
        R["Push/Load Image"]
        S["Store in ArtifactStore"]
    end
    
    subgraph Output
        T["[]graph.Artifact<br/>(built images with tags)"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G -->|Miss| H
    G -->|Hit| T
    
    H --> I
    I --> J
    
    J --> K
    
    K -->|Local| L
    K -->|GCB| M
    K -->|Cluster| N
    
    L --> O
    M --> O
    N --> O
    
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
```

**Diagram: Complete Build Pipeline Flow**

The pipeline follows a sequential flow through these phases, with the cache layer serving as a fast path for artifacts that haven't changed.

Sources: [pkg/skaffold/build/build.go:1-77](), [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/runner/new.go:44-191]()

---

## Core Interfaces

The build pipeline is defined by three key interfaces that enable extensibility and modularity.

### Builder Interface

The top-level `Builder` interface represents the complete build system:

```go
type Builder interface {
    Build(ctx context.Context, out io.Writer, tags tag.ImageTags, 
          platforms platform.Resolver, artifacts []*latest.Artifact) ([]graph.Artifact, error)
    Prune(context.Context, io.Writer) error
}
```

This interface is implemented by `BuilderMux` which orchestrates multiple pipelines and integrates with the cache layer.

Sources: [pkg/skaffold/build/build.go:29-38]()

### PipelineBuilder Interface

The `PipelineBuilder` interface represents a specific build pipeline type (local, GCB, or cluster):

```go
type PipelineBuilder interface {
    PreBuild(ctx context.Context, out io.Writer) error
    Build(ctx context.Context, out io.Writer, artifact *latest.Artifact) ArtifactBuilder
    PostBuild(ctx context.Context, out io.Writer) error
    Concurrency() *int
    Prune(context.Context, io.Writer) error
    PushImages() bool
    SupportedPlatforms() platform.Matcher
}
```

Key methods:
- `PreBuild()` - One-time setup (e.g., creating pull secrets for cluster builds)
- `Build()` - Returns an `ArtifactBuilder` function for the specific artifact
- `PostBuild()` - Cleanup after all builds complete
- `Concurrency()` - Max parallel builds (nil = unlimited, 0 = sequential)

Sources: [pkg/skaffold/build/build.go:42-64]()

### ArtifactBuilder Function

The `ArtifactBuilder` is a function type returned by `PipelineBuilder.Build()`:

```go
type ArtifactBuilder func(ctx context.Context, out io.Writer, 
    artifact *latest.Artifact, tag string, platforms platform.Matcher) (string, error)
```

This function performs the actual build and returns the final image reference (with digest or imageID).

Sources: [pkg/skaffold/build/local/local.go:33-39]()

---

## Phase 1: Cache Lookup

The cache layer is the first phase of the build pipeline. It computes artifact hashes and checks if artifacts can be reused from previous builds.

### Hash Computation

The hash computation includes:

| Hash Input | Description |
|------------|-------------|
| Artifact configuration | JSON-marshalled `ArtifactType` (Docker/Jib/etc. settings) |
| File dependencies | SHA256 hashes of all source files |
| Build arguments | Docker build args, environment variables |
| Target platforms | Target OS/architecture combinations |
| Required artifacts | Hashes of dependency artifacts (recursive) |
| Run mode | Dev vs. Build mode (affects buildpacks behavior) |

The hash is computed by `artifactHasher.hash()` which recursively hashes dependencies:

```mermaid
graph TB
    A["singleArtifactHash()"]
    B["Artifact Config<br/>(JSON)"]
    C["File Dependencies<br/>(sorted paths)"]
    D["Build Args<br/>(key-value pairs)"]
    E["Target Platforms<br/>(os/arch)"]
    F["Dependency Hashes<br/>(recursive)"]
    G["SHA256(all inputs)"]
    H["Final Hash"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H
    
    style G fill:#f0f0f0
```

**Diagram: Hash Computation Inputs**

Sources: [pkg/skaffold/build/cache/hash.go:70-95](), [pkg/skaffold/build/cache/hash.go:105-153]()

### Cache Lookup Process

The cache lookup determines whether an artifact needs building:

```mermaid
graph TB
    A["lookup()"]
    B["Compute Hash"]
    C{Hash in<br/>artifactCache?}
    D{Local or<br/>Remote Image?}
    
    E["lookupLocal()"]
    F{ImageID<br/>matches?}
    G["found"]
    H{ImageID<br/>exists locally?}
    I["needsLocalTagging"]
    J["needsBuilding"]
    
    K["lookupRemote()"]
    L{Digest<br/>matches?}
    M["found"]
    N{Digest exists<br/>remotely?}
    O["needsRemoteTagging"]
    P{ImageID<br/>exists locally?}
    Q["needsPushing"]
    
    A --> B
    B --> C
    C -->|No + !tryImport| J
    C -->|No + tryImport| tryImport["tryImport()<br/>Pull from registry"]
    tryImport --> C
    C -->|Yes| D
    
    D -->|Local| E
    E --> F
    F -->|Yes| G
    F -->|No| H
    H -->|Yes| I
    H -->|No| J
    
    D -->|Remote| K
    K --> L
    L -->|Yes| M
    L -->|No| N
    N -->|Yes| O
    N -->|No| P
    P -->|Yes| Q
    P -->|No| J
```

**Diagram: Cache Lookup Decision Tree**

The lookup returns one of these cache detail types:

| Type | Description | Action Required |
|------|-------------|----------------|
| `found` | Image exists with correct tag | None - use cached image |
| `needsBuilding` | Cache miss | Build from source |
| `needsLocalTagging` | Image exists locally, wrong tag | Re-tag image |
| `needsRemoteTagging` | Image exists remotely, wrong tag | Copy/re-tag remotely |
| `needsPushing` | Image exists locally, needs push | Push to registry |
| `failed` | Error during lookup | Propagate error |

Sources: [pkg/skaffold/build/cache/lookup.go:60-96](), [pkg/skaffold/build/cache/lookup.go:98-145](), [pkg/skaffold/build/cache/details.go:1-125]()

### Cache File Storage

The cache is persisted to disk at `~/.skaffold/cache` (by default) as a YAML file:

```yaml
<hash>:
  digest: sha256:abc123...  # For remote images
  id: sha256:def456...      # For local images
```

Sources: [pkg/skaffold/build/cache/cache.go:148-167]()

---

## Phase 2: Dependency Resolution

Artifacts can depend on other artifacts via the `dependencies` field in `skaffold.yaml`. The build pipeline must resolve these dependencies and build artifacts in the correct order.

### Artifact Graph Construction

The dependency graph is represented by `graph.ArtifactGraph`:

```go
type ArtifactGraph map[string]*ArtifactNode

type ArtifactNode struct {
    Artifact *latest.Artifact
    Deps     []*ArtifactNode  // Direct dependencies
}
```

The graph is constructed during runner initialization and used throughout the build process.

Sources: [pkg/skaffold/runner/new.go:60-61]()

### Topological Sort

Before building, the artifacts are topologically sorted to ensure dependencies are built first. The sort handles:

- **Linear dependencies**: A → B → C (sequential build order)
- **Diamond dependencies**: A → B, A → C, B → D, C → D (B and C can be parallel, D waits for both)
- **Circular dependencies**: Detected and rejected with an error

The sort is implemented within the build orchestration logic, ensuring that `artifact.Dependencies` references are resolved before the dependent artifact is built.

Sources: [pkg/skaffold/build/cache/hash.go:82-89]()

### Dependency Image References

When an artifact depends on another, the dependent artifact needs to reference the built image. This is handled by `docker.ResolveDependencyImages()`:

```go
// Returns map[dependencyAlias]*imageTag
func ResolveDependencyImages(dependencies []*latest.ArtifactDependency, 
                              store build.ArtifactStore, 
                              checkAliases bool) map[string]*string
```

The resolved images are:
- Passed as build arguments to Docker builds (e.g., `--build-arg BASE_IMAGE=...`)
- Passed as environment variables to custom builds (e.g., `IMAGES_IMAGE1=...`)

Sources: [pkg/skaffold/build/local/types.go:146](), [pkg/skaffold/build/cluster/cluster.go:85]()

---

## Phase 3: Parallel Build Execution

After sorting, artifacts are built in parallel where possible, subject to concurrency limits.

### Concurrency Control

Each `PipelineBuilder` specifies its concurrency via `Concurrency()`:

| Builder Type | Default Concurrency | Configurable? |
|--------------|---------------------|---------------|
| Local | 1 (sequential) | Yes - `local.concurrency` |
| GCB | Set via `googleCloudBuild.concurrency` | Yes |
| Cluster | Set via `cluster.concurrency` | Yes |

The build orchestrator respects this concurrency limit using a semaphore pattern.

Sources: [pkg/skaffold/build/local/local.go:75](), [pkg/skaffold/build/gcb/types.go:69-71](), [pkg/skaffold/build/cluster/types.go:79-81]()

### Build Execution Flow

```mermaid
sequenceDiagram
    participant C as cache.Build()
    participant O as Build Orchestrator
    participant P as PipelineBuilder
    participant A as ArtifactBuilder
    participant S as ArtifactStore
    
    C->>C: Lookup artifacts in cache
    C->>O: Pass artifacts needing build
    
    loop For each artifact (respecting dependencies & concurrency)
        O->>P: PreBuild() [first artifact only]
        O->>P: Build(artifact)
        P-->>O: ArtifactBuilder function
        O->>A: Execute ArtifactBuilder(tag, platforms)
        A->>A: Dispatch to artifact-specific builder
        A->>A: Build image
        A->>A: Tag image
        A->>A: Push/Load image
        A-->>O: Final image reference (tag@digest or tag:imageID)
        O->>S: Record(artifact, finalTag)
        O->>C: AddArtifact() [update cache]
    end
    
    O->>P: PostBuild()
    O-->>C: []graph.Artifact
```

**Diagram: Parallel Build Execution Sequence**

Sources: [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/build/local/local.go:33-39]()

---

## Phase 4: Builder Selection and Dispatch

### Pipeline Builder Selection

The appropriate `PipelineBuilder` is selected based on the build configuration:

```mermaid
graph TB
    A["GetBuilder()"]
    B{Build Type?}
    C["local.NewBuilder()"]
    D["gcb.NewBuilder()"]
    E["cluster.NewBuilder()"]
    
    A --> B
    B -->|LocalBuild| C
    B -->|GoogleCloudBuild| D
    B -->|ClusterDetails| E
    
    C --> F["LocalDaemon<br/>(Docker API client)"]
    D --> G["CloudBuild API client<br/>+ GCS bucket"]
    E --> H["kubectl CLI<br/>+ Kaniko"]
```

**Diagram: Pipeline Builder Selection**

Sources: [pkg/skaffold/runner/new.go:146-152](), [pkg/skaffold/build/local/types.go:83-124](), [pkg/skaffold/build/gcb/types.go:106-115](), [pkg/skaffold/build/cluster/types.go:62-77]()

### Artifact Builder Dispatch

Once the pipeline builder is selected, the specific artifact builder is dispatched based on the artifact type:

```mermaid
graph TB
    A["newPerArtifactBuilder()"]
    B{Artifact Type?}
    
    C["dockerbuilder.NewArtifactBuilder()"]
    D["bazel.NewArtifactBuilder()"]
    E["jib.NewArtifactBuilder()"]
    F["custom.NewArtifactBuilder()"]
    G["buildpacks.NewArtifactBuilder()"]
    H["ko.NewArtifactBuilder()"]
    
    A --> B
    B -->|DockerArtifact| C
    B -->|BazelArtifact| D
    B -->|JibArtifact| E
    B -->|CustomArtifact| F
    B -->|BuildpackArtifact| G
    B -->|KoArtifact| H
    
    C --> I["LocalDaemon.Build()"]
    E --> J["Jib Maven/Gradle plugin"]
    F --> K["Execute custom script"]
    G --> L["pack build (CNB)"]
```

**Diagram: Artifact Builder Dispatch**

The `newPerArtifactBuilder()` function is the central dispatch point:

Sources: [pkg/skaffold/build/local/types.go:133-158]()

### Artifact Builder Implementations

| Artifact Type | Builder Implementation | Build Method |
|--------------|----------------------|--------------|
| `DockerArtifact` | `dockerbuilder.Builder` | Invokes Docker daemon or BuildKit |
| `JibArtifact` | `jib.Builder` | Invokes Maven/Gradle Jib plugin |
| `BuildpackArtifact` | `buildpacks.Builder` | Invokes `pack build` CLI |
| `KoArtifact` | `ko.Builder` | Invokes `ko build` for Go applications |
| `BazelArtifact` | `bazel.Builder` | Invokes `bazel build` with container rules |
| `CustomArtifact` | `custom.Builder` | Executes user-defined build script |

Each builder receives:
- `localDocker` (LocalDaemon) - for local builds
- `cfg` (Config) - configuration context
- `pushImages` (bool) - whether to push after building
- Additional builder-specific parameters

Sources: [pkg/skaffold/build/local/types.go:135-156]()

---

## Phase 5: Image Operations

After building, images undergo tagging, pushing/loading, and storage operations.

### Image Tagging

Images are tagged based on the tagging policy (`tag.ImageTags`):

- **Git commit SHA**: `gcr.io/project/image:abc123`
- **Semantic version**: `gcr.io/project/image:v1.2.3`
- **Custom template**: `gcr.io/project/image:{{.FOO}}`

For local builds that don't push, Skaffold creates a unique tag from the imageID:

```go
func TagWithImageID(ctx context.Context, tag string, imageID string, 
                     client docker.LocalDaemon) (string, error) {
    parsed := ParseReference(tag)
    uniqueTag := parsed.BaseName + ":" + strings.TrimPrefix(imageID, "sha256:")
    client.Tag(ctx, imageID, uniqueTag)
    return uniqueTag, nil
}
```

This ensures Kubernetes can reference the image by a unique identifier.

Sources: [pkg/skaffold/docker/image.go:556-572](), [pkg/skaffold/build/local/local.go:129]()

### Image Push vs. Load

The decision to push or load images depends on the builder and configuration:

```mermaid
graph TB
    A["Built Image"]
    B{PushImages()?}
    
    C["Push to Registry"]
    D["Docker.Push()"]
    E["Return tag@digest"]
    
    F["Load Locally"]
    G{Local Cluster?}
    H["Already in daemon"]
    I["Load into cluster<br/>(kind/minikube)"]
    J["Return tag:imageID"]
    
    A --> B
    B -->|true| C
    C --> D
    D --> E
    
    B -->|false| F
    F --> G
    G -->|No| H
    G -->|Yes| I
    H --> J
    I --> J
```

**Diagram: Push vs. Load Decision**

The `PushImages()` value is determined by:
1. `--push` CLI flag (overrides all)
2. `local.push` in `skaffold.yaml`
3. `cluster.PushImages` (whether cluster needs pushed images)

Sources: [pkg/skaffold/build/local/local.go:77-79](), [pkg/skaffold/build/local/local.go:83-130](), [pkg/skaffold/docker/image.go:412-459]()

### ArtifactStore Recording

After successful build, the final image reference is recorded in the `ArtifactStore`:

```go
type ArtifactStore interface {
    Record(a *latest.Artifact, tag string)
    GetImageTag(imageName string) (string, bool)
    GetArtifacts([]*latest.Artifact) ([]graph.Artifact, error)
}
```

The store maintains a mapping of artifact names to their final tags (with digests or imageIDs). This allows:
- Dependent artifacts to reference built images
- Deploy phase to know which images to deploy
- File sync to identify running containers

Sources: [pkg/skaffold/build/local/local.go:128-129]()

---

## Build Output Artifacts

The build pipeline produces two main outputs:

### 1. In-Memory Build Results

The `Build()` function returns `[]graph.Artifact`:

```go
type Artifact struct {
    ImageName   string  // Original artifact name
    Tag         string  // Final tag (with digest or imageID)
    RuntimeType string  // Runtime type for debugging
}
```

These are passed to the deploy phase.

### 2. Build Metadata File

Skaffold writes `build.json` (or custom path via `--build-output`) containing:

```json
{
  "builds": [
    {
      "imageName": "gcr.io/project/app",
      "tag": "gcr.io/project/app:v1@sha256:abc123..."
    }
  ]
}
```

This file enables:
- `skaffold deploy` to deploy pre-built images
- CI/CD integration (build in one step, deploy in another)
- Build artifact verification

Sources: Build output implementation is handled at the runner level, not within the build pipeline itself.

---

## Builder-Specific Details

### Local Builder

The local builder uses the Docker daemon on the host machine:

```go
type Builder struct {
    local              latest.LocalBuild
    localDocker        docker.LocalDaemon  // Docker API client
    pushImages         bool
    tryImportMissing   bool  // Pull from registry if not found locally
    prune              bool  // Clean up old images
    artifactStore      build.ArtifactStore
    sourceDependencies graph.SourceDependenciesCache
}
```

Key features:
- **Docker API**: Uses `docker.LocalDaemon` which wraps `docker/docker/client`
- **BuildKit support**: Optional via `useBuildkit` flag
- **Docker CLI mode**: Falls back to `docker build` command for BuildKit secrets
- **Image pruning**: Can automatically clean up old images in dev mode

Sources: [pkg/skaffold/build/local/types.go:42-61](), [pkg/skaffold/build/local/local.go:83-170]()

### Google Cloud Build (GCB)

The GCB builder uploads source to GCS and triggers cloud builds:

```go
type Builder struct {
    *latest.GoogleCloudBuild
    cfg                Config
    artifactStore      build.ArtifactStore
    sourceDependencies graph.SourceDependenciesCache
}
```

Build process:
1. Create GCS bucket (if not exists): `{projectID}_cloudbuild`
2. Upload source tarball: `source/{projectID}-{uuid}.tar.gz`
3. Create cloud build with appropriate builder image
4. Poll build status and stream logs from GCS
5. Extract digest from build results

Sources: [pkg/skaffold/build/gcb/types.go:82-115](), [pkg/skaffold/build/gcb/cloud_build.go:73-282]()

### Cluster Builder

The cluster builder uses Kaniko to build inside Kubernetes:

```go
type Builder struct {
    *latest.ClusterDetails
    cfg          Config
    kubectlcli   *kubectl.CLI
    artifactStore build.ArtifactStore
    teardownFunc []func()  // Cleanup secrets
}
```

Build process:
1. Setup pull secrets and docker config secrets
2. Create Kaniko pod with build context
3. Kaniko builds and pushes image from within pod
4. Monitor pod logs for build output
5. Extract digest from Kaniko output

Sources: [pkg/skaffold/build/cluster/types.go:34-77](), [pkg/skaffold/build/cluster/cluster.go:36-96]()

---

## Error Handling and Retry Logic

The build pipeline implements several error handling strategies:

### Build Failures

When a build fails:
1. Error is propagated immediately (no retry)
2. Remaining parallel builds are cancelled
3. Partial cache updates are rolled back
4. Error includes actionable suggestions via `sErrors` package

### Cache Errors

Cache lookup failures are non-fatal:
- If hash computation fails → treat as cache miss
- If cache file is corrupted → log warning and continue without cache
- If remote digest lookup fails → treat as needs building

Sources: [pkg/skaffold/build/cache/retrieve.go:72-75]()

### Concurrency and Cancellation

The build pipeline respects context cancellation:
- Each build operation checks `ctx.Done()`
- Parallel builds stop when context is cancelled
- Cleanup operations (PostBuild) still execute on cancellation

---

## Key Configuration Options

| Configuration Path | Description | Default |
|-------------------|-------------|---------|
| `build.local.concurrency` | Max parallel local builds | 1 |
| `build.local.push` | Push local builds to registry | `false` |
| `build.local.useBuildkit` | Use Docker BuildKit | `false` |
| `build.local.tryImportMissing` | Pull missing images from registry | `false` |
| `build.googleCloudBuild.concurrency` | Max parallel GCB builds | - |
| `build.cluster.concurrency` | Max parallel cluster builds | - |
| `build.artifacts[].dependencies` | Required artifact dependencies | `[]` |

Sources: Configuration schema is defined in `pkg/skaffold/schema/latest` (not in provided files).

---

## Integration with Other Systems

The build pipeline integrates with:

- **[Build Caching](#3.5)**: Provides hash computation and cache lookup
- **[Dockerfile Processing](#3.4)**: For Docker artifact builds
- **[File Synchronization](#5.1)**: Build artifacts are stored for sync operations
- **[Deployment System](#4)**: Consumes `[]graph.Artifact` output
- **[Status Monitoring](#4.3)**: Reports build progress via event system

Sources: Integration patterns are shown throughout the document.

---

# Page: Local Docker Builds

# Local Docker Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/skaffold/build/build.go](pkg/skaffold/build/build.go)
- [pkg/skaffold/build/cluster/cluster.go](pkg/skaffold/build/cluster/cluster.go)
- [pkg/skaffold/build/cluster/types.go](pkg/skaffold/build/cluster/types.go)
- [pkg/skaffold/build/gcb/cloud_build.go](pkg/skaffold/build/gcb/cloud_build.go)
- [pkg/skaffold/build/gcb/types.go](pkg/skaffold/build/gcb/types.go)
- [pkg/skaffold/build/local/local.go](pkg/skaffold/build/local/local.go)
- [pkg/skaffold/build/local/local_test.go](pkg/skaffold/build/local/local_test.go)
- [pkg/skaffold/build/local/types.go](pkg/skaffold/build/local/types.go)
- [pkg/skaffold/docker/image.go](pkg/skaffold/docker/image.go)
- [pkg/skaffold/docker/image_test.go](pkg/skaffold/docker/image_test.go)
- [testutil/fake_image_api.go](testutil/fake_image_api.go)

</details>



This page explains how Skaffold builds container images using the local Docker daemon. Local Docker builds are executed directly on your development machine, using the Docker daemon installed locally. This is one of several build methods Skaffold supports; for remote build options, see [Remote Builds](#3.2).

## Overview

Local Docker builds in Skaffold allow you to build container images using your machine's Docker daemon. This method is generally faster for development compared to remote building options because it doesn't require uploading source code to a remote service. The built images can optionally be pushed to a remote registry.

The local builder supports various artifact types including Docker, Bazel, Jib, Buildpacks, and custom artifacts, but this page focuses specifically on Docker artifacts.

```mermaid
flowchart TD
    subgraph "Local Docker Build Pipeline"
        skaffoldCLI["skaffold CLI"] --> localBuilder["Local Builder"]
        localBuilder --> dockerDaemon["Docker Daemon"]
        dockerDaemon --> builtImage["Built Image"]
        builtImage --> |"if pushImages=true"| registry["Container Registry"]
        builtImage --> |"if pushImages=false"| localCache["Local Docker Cache"]
    end
```

Sources: [pkg/skaffold/build/local/local.go:31-59](), [pkg/skaffold/build/local/types.go:101-123]()

## Key Components

The local Docker build process in Skaffold involves several key components that work together:

```mermaid
classDiagram
    class Builder {
        +local latest.LocalBuild
        +localDocker LocalDaemon
        +pushImages bool
        +Build(ctx, out, artifact) ArtifactBuilder
        +PreBuild(ctx, out) error
        +PostBuild(ctx, out) error
        +buildArtifact(ctx, out, artifact, tag, platforms) (string, error)
    }
    
    class LocalDaemon {
        +Build(ctx, out, workspace, artifact, options) (string, error)
        +Push(ctx, out, ref) (string, error)
        +Tag(ctx, image, ref) error
        +ImageID(ctx, ref) (string, error)
    }
    
    class BuildOptions {
        +Tag string
        +Mode config.RunMode
        +ExtraBuildArgs map[string]*string
    }
    
    Builder --> LocalDaemon : uses
    Builder --> BuildOptions : creates
```

Sources: [pkg/skaffold/build/local/types.go:41-61](), [pkg/skaffold/docker/image.go:81-113](), [pkg/skaffold/docker/image.go:116-121]()

### Builder

The `Builder` in the `local` package is the main component that orchestrates the build process. It's responsible for:

1. Initializing connections to the Docker daemon
2. Managing build configurations
3. Executing the build process
4. Optionally pushing images to a registry
5. Managing image cleanup/pruning

Sources: [pkg/skaffold/build/local/types.go:41-61](), [pkg/skaffold/build/local/local.go:31-59]()

### LocalDaemon

The `LocalDaemon` is an interface that communicates with the Docker API. It handles:

1. Building images using the local Docker daemon
2. Pushing images to registries
3. Loading images from tar files
4. Tagging images
5. Querying image information

The concrete implementation is created via `NewLocalDaemon()`.

Sources: [pkg/skaffold/docker/image.go:81-113](), [pkg/skaffold/docker/image.go:132-141]()

## Build Process

The local Docker build process follows a specific workflow:

```mermaid
sequenceDiagram
    participant User
    participant SkaffoldCLI as "Skaffold CLI"
    participant Builder as "local.Builder"
    participant LocalDaemon as "docker.LocalDaemon"
    participant DockerAPI as "Docker API"
    participant Registry as "Container Registry"

    User->>SkaffoldCLI: skaffold build
    SkaffoldCLI->>Builder: Build()
    Builder->>Builder: buildArtifact()
    Builder->>Builder: runBuildForArtifact()
    Builder->>LocalDaemon: Build()
    
    LocalDaemon->>LocalDaemon: CreateDockerTarContext()
    Note over LocalDaemon: Creates tar with source files
    
    LocalDaemon->>DockerAPI: ImageBuild()
    DockerAPI-->>LocalDaemon: Build response
    LocalDaemon->>LocalDaemon: streamDockerMessages()
    
    alt pushImages = true
        LocalDaemon->>DockerAPI: ImagePush()
        DockerAPI->>Registry: Push image
        Registry-->>DockerAPI: Digest
        DockerAPI-->>LocalDaemon: Push response
        LocalDaemon-->>Builder: Image digest
    else pushImages = false
        LocalDaemon->>DockerAPI: ImageInspectWithRaw()
        DockerAPI-->>LocalDaemon: Image ID
        LocalDaemon-->>Builder: Image ID
    end
    
    Builder-->>SkaffoldCLI: Built image reference
    SkaffoldCLI-->>User: Success message
```

Sources: [pkg/skaffold/build/local/local.go:83-123](), [pkg/skaffold/docker/image.go:319-402]()

### Build Steps in Detail

1. **Initialization**:
   - The Builder is created with configuration options
   - A connection to the local Docker daemon is established

2. **Creating the Docker Context**:
   - Skaffold determines which files to include in the build
   - It creates a tar archive containing these files
   - The context includes the Dockerfile and all referenced files

3. **Building the Image**:
   - The tar context is sent to the Docker daemon
   - Build arguments, cache settings, and other options are configured
   - Docker executes the build and streams logs back to Skaffold

4. **Post-Build Processing**:
   - If `pushImages` is true, the image is pushed to a registry
   - The image ID or digest is returned
   - Images may be tagged with additional references

Sources: [pkg/skaffold/docker/image.go:319-402](), [pkg/skaffold/docker/context.go:28-44]()

## Docker Context Creation

A critical part of the local Docker build process is creating the Docker context - the set of files that are sent to the Docker daemon:

```mermaid
flowchart TD
    subgraph "Docker Context Creation"
        readDeps["Read Dependencies"]
        createTar["Create Tar Archive"]
        send["Send to Docker Daemon"]
        
        readDeps --> |"file paths"| createTar
        createTar --> |"tar archive"| send
    end
    
    subgraph "Dependency Resolution"
        parseDf["Parse Dockerfile"]
        findCopy["Find COPY/ADD Commands"]
        expandGlobs["Expand Glob Patterns"]
        filterIgnored["Filter Ignored Files"]
        
        parseDf --> findCopy
        findCopy --> expandGlobs
        expandGlobs --> filterIgnored
        filterIgnored --> readDeps
    end
```

The Docker context is created by:

1. Parsing the Dockerfile to find COPY and ADD commands
2. Resolving all files referenced by these commands
3. Expanding glob patterns
4. Filtering out files matched by .dockerignore
5. Creating a tar archive with all required files
6. Sending the archive to the Docker daemon

Sources: [pkg/skaffold/docker/context.go:28-44](), [pkg/skaffold/docker/parse.go:84-118](), [pkg/skaffold/util/tar.go:51-77]()

## Configuration Options

The local Docker builder supports several configuration options in the `skaffold.yaml` file:

```yaml
build:
  local:
    push: true  # Whether to push images to a registry
    useDockerCLI: false  # Use docker CLI instead of daemon API
    useBuildkit: false  # Use BuildKit to build Docker images
    concurrency: 1  # Number of artifacts to build concurrently
    tryImportMissing: false  # Try to import artifacts from Docker daemon if missing from registry
```

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| push | Push built images to registry | `false` for local clusters, `true` for remote clusters |
| useDockerCLI | Use Docker CLI instead of API | `false` |
| useBuildkit | Use BuildKit for builds | `false` |
| concurrency | How many artifacts to build concurrently | `1` |
| tryImportMissing | Try to import artifacts from Docker if missing | `false` |

Sources: [pkg/skaffold/build/local/types.go:41-61](), [pkg/skaffold/build/local/types.go:82-124]()

## Docker Build Options

When building Docker artifacts, Skaffold supports many Docker-specific options:

| Option | Description |
|--------|-------------|
| dockerfilePath | Path to the Dockerfile |
| buildArgs | Build arguments to pass to Docker |
| cacheFrom | External images to use as cache sources |
| target | Target build stage for multi-stage builds |
| networkMode | Network mode for the build |
| noCache | Don't use cache when building the image |
| squash | Squash newly built layers into a single layer |
| pullParent | Always attempt to pull parent images |
| secrets | Docker secrets |
| ssh | SSH agent socket or keys |

These options are specified in the `skaffold.yaml` file under the artifact's `docker` section:

```yaml
build:
  artifacts:
  - image: my-image
    docker:
      dockerfile: Dockerfile
      buildArgs:
        key1: value1
      cacheFrom:
        - image1
        - image2
      target: production
```

Sources: [pkg/skaffold/docker/image_test.go:178-183](), [pkg/skaffold/docker/image_test.go:282-360]()

## Build Implementation Details

The core of the local Docker build is implemented in the `Build` method of the `LocalDaemon` interface:

```mermaid
flowchart TD
    Build["LocalDaemon.Build(ctx, out, workspace, artifact, opts)"]
    CreateContext["CreateDockerTarContext(ctx, buildCtxWriter, config, cfg)"]
    ImageBuild["apiClient.ImageBuild(ctx, body, options)"]
    StreamOutput["streamDockerMessages(out, resp.Body, auxCallback)"]
    GetID["LocalDaemon.ImageID(ctx, opts.Tag)"]
    
    Build --> CreateContext
    CreateContext --> ImageBuild
    ImageBuild --> StreamOutput
    StreamOutput --> |"if imageID empty"| GetID
    StreamOutput --> |"return"| imageID
    GetID --> |"return"| imageID
```

The implementation:
1. Creates a Docker context with all necessary files
2. Sends it to the Docker daemon with build options
3. Streams and processes build output
4. Captures the resulting image ID
5. Returns the image ID or tagged reference

Sources: [pkg/skaffold/docker/image.go:319-402]()

## Pushing Images

After building an image, Skaffold can push it to a registry if `push: true` is configured:

```mermaid
flowchart TD
    Push["LocalDaemon.Push(ctx, out, ref)"]
    CheckPushed["isAlreadyPushed(ctx, ref, registryAuth)"]
    ImagePush["apiClient.ImagePush(ctx, ref, options)"]
    StreamOutput["streamDockerMessages(out, rc, auxCallback)"]
    GetDigest["RemoteDigest(ref, cfg, nil)"]
    
    Push --> CheckPushed
    CheckPushed --> |"if not pushed"| ImagePush
    CheckPushed --> |"if already pushed"| ReturnDigest["Return existing digest"]
    ImagePush --> StreamOutput
    StreamOutput --> |"if digest empty"| GetDigest
    StreamOutput --> |"return"| digest
    GetDigest --> |"return"| digest
```

The push process:
1. Checks if the image is already pushed (optimization)
2. Uses Docker API to push the image
3. Captures the resulting image digest
4. Returns the image reference with digest

Sources: [pkg/skaffold/docker/image.go:411-459]()

## Cache Handling

Skaffold supports Docker's cache mechanisms to speed up builds:

1. **Layer Caching**: Docker's default layer caching is used
2. **External Caching**: The `cacheFrom` option pulls specified images to use as cache sources
3. **Registry Caching**: When using the same registry, Docker can reuse cached layers

Sources: [pkg/skaffold/docker/image.go:357-358](), [pkg/skaffold/docker/image_test.go:147-160]()

## Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Authentication errors | Missing credentials for registry | Configure docker credential helpers or use `--default-repo` |
| Slow builds | Large context or inefficient Dockerfile | Optimize Dockerfile, use .dockerignore |
| BuildKit features not working | BuildKit not enabled | Set `useBuildkit: true` or use `DOCKER_BUILDKIT=1` |
| Permission denied | Insufficient permissions | Check Docker socket permissions |

Sources: [pkg/skaffold/docker/image.go:312-317](), [pkg/skaffold/docker/image.go:496-529]()

## Relationship with Other Components

Local Docker builds are one part of Skaffold's larger build system:

```mermaid
flowchart LR
    subgraph "Skaffold Build System"
        direction TB
        localBuild["Local Build"]
        gcbBuild["Google Cloud Build"]
        clusterBuild["Cluster Build"]
        
        buildSystem["Skaffold Build System"] --> localBuild
        buildSystem --> gcbBuild
        buildSystem --> clusterBuild
        
        localBuild --> localDockerBuild["Local Docker Build"]
        localBuild --> localJibBuild["Local Jib Build"]
        localBuild --> localBazelBuild["Local Bazel Build"]
        localBuild --> localCustomBuild["Local Custom Build"]
        localBuild --> localBuildpacksBuild["Local Buildpacks Build"]
    end
    
    subgraph "Deployment"
        direction TB
        deploy["Skaffold Deploy"]
        
        localDockerBuild -.-> deploy
        gcbBuild -.-> deploy
        clusterBuild -.-> deploy
    end
```

Sources: [pkg/skaffold/build/local/types.go:125-158]()

## Summary

Local Docker builds in Skaffold provide a seamless way to build container images using your local Docker daemon. Key benefits include:

1. **Speed**: No need to upload code to remote services
2. **Simplicity**: Works with existing Docker installations
3. **Flexibility**: Supports various Dockerfile features and build options
4. **Integration**: Seamlessly connects with Skaffold's deployment capabilities

By leveraging the local Docker daemon, Skaffold provides a familiar experience for Docker users while adding powerful capabilities like automated builds, dependency tracking, and integration with Kubernetes deployments.

Sources: [pkg/skaffold/build/local/local.go:31-59](), [pkg/skaffold/docker/image.go:319-402]()

---

# Page: Remote and Cluster Builds

# Remote Builds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs-v2/content/en/schemas/v4beta11.json](docs-v2/content/en/schemas/v4beta11.json)
- [docs-v2/content/en/schemas/v4beta12.json](docs-v2/content/en/schemas/v4beta12.json)
- [pkg/skaffold/build/build.go](pkg/skaffold/build/build.go)
- [pkg/skaffold/build/cluster/cluster.go](pkg/skaffold/build/cluster/cluster.go)
- [pkg/skaffold/build/cluster/kaniko.go](pkg/skaffold/build/cluster/kaniko.go)
- [pkg/skaffold/build/cluster/kaniko_test.go](pkg/skaffold/build/cluster/kaniko_test.go)
- [pkg/skaffold/build/cluster/pod.go](pkg/skaffold/build/cluster/pod.go)
- [pkg/skaffold/build/cluster/pod_test.go](pkg/skaffold/build/cluster/pod_test.go)
- [pkg/skaffold/build/cluster/secret.go](pkg/skaffold/build/cluster/secret.go)
- [pkg/skaffold/build/cluster/secret_test.go](pkg/skaffold/build/cluster/secret_test.go)
- [pkg/skaffold/build/cluster/types.go](pkg/skaffold/build/cluster/types.go)
- [pkg/skaffold/build/gcb/cloud_build.go](pkg/skaffold/build/gcb/cloud_build.go)
- [pkg/skaffold/build/gcb/kaniko.go](pkg/skaffold/build/gcb/kaniko.go)
- [pkg/skaffold/build/gcb/kaniko_test.go](pkg/skaffold/build/gcb/kaniko_test.go)
- [pkg/skaffold/build/gcb/types.go](pkg/skaffold/build/gcb/types.go)
- [pkg/skaffold/build/kaniko/args.go](pkg/skaffold/build/kaniko/args.go)
- [pkg/skaffold/build/kaniko/args_test.go](pkg/skaffold/build/kaniko/args_test.go)
- [pkg/skaffold/build/kaniko/types.go](pkg/skaffold/build/kaniko/types.go)
- [pkg/skaffold/build/local/local.go](pkg/skaffold/build/local/local.go)
- [pkg/skaffold/build/local/local_test.go](pkg/skaffold/build/local/local_test.go)
- [pkg/skaffold/build/local/types.go](pkg/skaffold/build/local/types.go)
- [pkg/skaffold/constants/constants.go](pkg/skaffold/constants/constants.go)
- [pkg/skaffold/docker/image.go](pkg/skaffold/docker/image.go)
- [pkg/skaffold/docker/image_test.go](pkg/skaffold/docker/image_test.go)
- [pkg/skaffold/schema/defaults/defaults.go](pkg/skaffold/schema/defaults/defaults.go)
- [pkg/skaffold/schema/defaults/defaults_test.go](pkg/skaffold/schema/defaults/defaults_test.go)
- [pkg/skaffold/schema/latest/config.go](pkg/skaffold/schema/latest/config.go)
- [pkg/skaffold/schema/profiles.go](pkg/skaffold/schema/profiles.go)
- [pkg/skaffold/schema/profiles_test.go](pkg/skaffold/schema/profiles_test.go)
- [pkg/skaffold/schema/versions.go](pkg/skaffold/schema/versions.go)
- [pkg/skaffold/schema/versions_test.go](pkg/skaffold/schema/versions_test.go)
- [testutil/fake_image_api.go](testutil/fake_image_api.go)

</details>



Remote builds in Skaffold allow you to build container images without using the local Docker daemon. This feature is essential when you need to:

- Offload resource-intensive builds to more powerful systems
- Build in environments where Docker is not available
- Ensure consistent build environments across teams
- Leverage specialized build tools with enhanced caching or security features

Skaffold supports two primary remote build options: **Google Cloud Build** and **Cluster Builder** (primarily using Kaniko). For information about local builds, see [Local Docker Builds](#3.1).

## Remote Build Options

### Google Cloud Build (GCB)

Google Cloud Build is a managed service that executes your builds on Google Cloud infrastructure. The Skaffold GCB integration:

1. Packages and uploads your build context to Google Cloud Storage (GCS)
2. Creates and submits a build configuration to Google Cloud Build
3. Streams logs and monitors the build process
4. Captures the resulting image digest and returns a fully qualified image reference

### Kubernetes Cluster Builder

The Cluster Builder executes builds inside your Kubernetes cluster, typically using Kaniko. This approach:

1. Sets up necessary secrets in your cluster
2. Creates a build pod with your source code mounted
3. Executes the build process (Kaniko or custom build script)
4. Pushes the image to your registry
5. Returns the image with its digest

## Implementation Architecture

```mermaid
flowchart TD
    subgraph "Skaffold Core"
        Runner["SkaffoldRunner"]
        Runner -->|"Remote Build"| Builder["Builder Interface"]
        Builder -->|"GCB"| GCBBuilder["gcb.Builder"]
        Builder -->|"Cluster"| ClusterBuilder["cluster.Builder"]
    end
    
    subgraph "Remote Build Services"
        GCBBuilder -->|"Upload Source"| GCS["Google Cloud Storage"]
        GCS -->|"Trigger Build"| CloudBuild["Google Cloud Build"]
        CloudBuild -->|"Build & Push"| Registry["Container Registry"]
        
        ClusterBuilder -->|"Create Pod"| K8sPod["Kaniko Pod in Kubernetes"]
        K8sPod -->|"Build & Push"| Registry
    end
    
    Registry -->|"Return Image with Digest"| Runner
```

Sources: [pkg/skaffold/build/gcb/cloud_build.go](), [pkg/skaffold/build/cluster/cluster.go]()

## Google Cloud Build Details

The GCB builder integrates with Google Cloud Build service to remotely build your container images. This integration works by creating a Cloud Build request for your artifact and monitoring its progress.

### GCB Build Flow

```mermaid
flowchart TD
    Build["gcb.Builder.Build()"]
    Build --> buildArtifact["buildArtifactWithCloudBuild()"]
    
    subgraph "Build Process"
        buildArtifact --> GCPClients["Get GCP clients"]
        GCPClients --> ProjectID["Determine projectID"]
        ProjectID --> Bucket["Create/verify GCS bucket"]
        Bucket --> Dependencies["Resolve dependencies"]
        Dependencies --> UploadSource["Upload to GCS (sources.UploadToGCS)"]
        UploadSource --> BuildSpec["Create build specification (buildSpec)"]
        BuildSpec --> CreateBuild["Submit build (createCloudBuild)"]
        CreateBuild --> MonitorBuild["Poll build status"]
        MonitorBuild --> ProcessLogs["Stream logs (getLogs)"]
        
        MonitorBuild --> |"SUCCESS"| GetDigest["Get image digest (getDigest)"]
        MonitorBuild --> |"FAILURE or other status"| BuildError["Return error"]
        
        GetDigest --> CleanupGCS["Delete source archive"]
        CleanupGCS --> ReturnImage["Return tagged image with digest"]
    end
```

Sources: [pkg/skaffold/build/gcb/cloud_build.go:52-282]()

### Configuration Options

The GCB builder can be configured in your `skaffold.yaml` file:

```yaml
build:
  googleCloudBuild:
    projectId: my-project  # Optional if you have gcloud default project
    diskSizeGb: 200        # Optional: VM disk size
    machineType: N1_HIGHCPU_8  # Optional: VM machine type
    timeout: 4000s         # Optional: build timeout
    dockerImage: gcr.io/cloud-builders/docker  # Optional: custom Docker builder
    kanikoImage: gcr.io/kaniko-project/executor  # Optional: custom Kaniko builder
    concurrency: 1         # Optional: how many artifacts to build concurrently
    bucket: "my-bucket"    # Optional: GCS bucket to use
```

Sources: [pkg/skaffold/build/gcb/types.go:81-91]()

### Supported Artifact Types

GCB Builder can build multiple artifact types:

- Docker artifacts (using Cloud Build's Docker builder)
- Jib artifacts (Java applications using Jib)
- Buildpacks artifacts (using Cloud Native Buildpacks)
- Kaniko artifacts (using Kaniko inside Cloud Build)

The build specification is automatically generated based on the artifact type in your `skaffold.yaml`.

## Cluster Builder Details

The Cluster Builder runs builds inside your Kubernetes cluster, typically using Kaniko. This is useful when you want to build without a Docker daemon (which requires privileged access) or leverage your cluster's resources.

### Cluster Build Flow

```mermaid
flowchart TD
    subgraph "Setup Phase"
        PreBuild["cluster.Builder.PreBuild()"]
        PreBuild --> SetupPullSecret["Setup pull secret"]
        PreBuild --> SetupDockerConfig["Setup Docker config secret"]
    end
    
    subgraph "Build Phase"
        Build["cluster.Builder.Build()"]
        Build --> buildArtifact["buildArtifact()"]
        buildArtifact --> runBuildForArtifact["runBuildForArtifact()"]
        
        runBuildForArtifact --> |"KanikoArtifact"| buildKaniko["buildWithKaniko()"]
        runBuildForArtifact --> |"CustomArtifact"| buildCustom["custom.Build()"]
        
        buildKaniko --> createPod["createKanikoPod()"]
        createPod --> waitForPod["waitForPodComplete()"]
        waitForPod --> streamLogs["streamLogs()"]
        streamLogs --> getDigest["RemoteDigest()"]
        getDigest --> tagWithDigest["Return tagged image with digest"]
    end
    
    subgraph "Cleanup Phase"
        PostBuild["cluster.Builder.PostBuild()"]
        PostBuild --> Cleanup["Execute teardown functions"]
    end
```

Sources: [pkg/skaffold/build/cluster/cluster.go:35-96]()

### Configuration Options

The Cluster Builder can be configured in your `skaffold.yaml` file:

```yaml
build:
  cluster:
    namespace: build-namespace  # Optional: K8s namespace for build pods
    pullSecretName: pull-secret # Optional: secret for pulling base images
    pullSecretPath: path/to/secret.json  # Optional: file with registry credentials
    dockerConfig:
      secretName: docker-config  # Optional: K8s secret with registry credentials
      path: .dockerconfigjson    # Optional: path in the secret
    timeout: 60m                 # Optional: build timeout
    concurrency: 1               # Optional: concurrent builds
```

Sources: [pkg/skaffold/build/cluster/types.go:33-45]()

### Supported Artifact Types

The Cluster Builder supports:

- Kaniko artifacts (using Kaniko inside the cluster)
- Custom artifacts (using custom build scripts)

## Comparison of Remote Build Options

| Feature | Google Cloud Build | Cluster Builder |
|---------|-------------------|-----------------|
| Infrastructure | Requires GCP account | Requires Kubernetes cluster |
| Artifact Types | Docker, Jib, Buildpacks, Kaniko | Kaniko, Custom |
| Setup Complexity | Low (GCP auth only) | Medium (requires secrets setup) |
| Resource Usage | Uses GCP resources (billed) | Uses your cluster resources |
| Build Speed | Often faster with higher resource options | Depends on cluster node resources |
| Registry Authentication | Managed through GCP | Requires secret configuration |
| Multi-platform Support | Yes | Limited by cluster node architectures |

## Common Requirements

Both remote build methods require:

1. **Image Registry Access**: Both methods build and push to container registries
2. **Network Connectivity**: Build systems need network access to dependencies and registries
3. **Authentication**: Both require authentication to push images to registries
4. **Build Context Management**: The build context must be transferred to the remote system

## When to Use Remote Builds

Consider using remote builds when:

1. Local machine resources are constrained (memory, CPU, disk)
2. You need consistent build environments across development and CI/CD
3. You're building large applications with many dependencies
4. You need to build for multiple platforms/architectures
5. You're working in an environment without Docker installed
6. You want to avoid pushing sensitive credentials to developer machines

Sources: [pkg/skaffold/build/gcb/cloud_build.go](), [pkg/skaffold/build/cluster/cluster.go](), [pkg/skaffold/build/local/local.go]()

---

# Page: Dockerfile Processing

# Dockerfile Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/skaffold/docker/context.go](pkg/skaffold/docker/context.go)
- [pkg/skaffold/docker/context_test.go](pkg/skaffold/docker/context_test.go)
- [pkg/skaffold/docker/parse.go](pkg/skaffold/docker/parse.go)
- [pkg/skaffold/docker/parse_test.go](pkg/skaffold/docker/parse_test.go)
- [pkg/skaffold/util/tar.go](pkg/skaffold/util/tar.go)
- [pkg/skaffold/util/tar_test.go](pkg/skaffold/util/tar_test.go)
- [pkg/skaffold/util/util.go](pkg/skaffold/util/util.go)
- [pkg/skaffold/util/util_test.go](pkg/skaffold/util/util_test.go)
- [testutil/tmp.go](testutil/tmp.go)

</details>



## Purpose and Scope

This document describes how Skaffold parses and processes Dockerfiles to extract build dependencies and create build contexts. Dockerfile processing is a critical component of the build system that enables Skaffold to:

1. Determine which files must be included in the Docker build context
2. Extract COPY/ADD commands to understand file dependencies
3. Expand build arguments (ARG) throughout the Dockerfile
4. Resolve ONBUILD instructions from base images
5. Create tar archives for local and remote builds

For information about how these dependencies are used in build caching, see [Build Caching](#3.5). For information about how tar contexts are sent to builders, see [Local Docker Builds](#3.2) and [Remote and Cluster Builds](#3.3).

---

## Dockerfile Parsing Architecture

Skaffold uses the Moby BuildKit parser to parse Dockerfiles into an Abstract Syntax Tree (AST). The parsing system validates the Dockerfile syntax and extracts all relevant instructions for dependency analysis.

### Parsing Flow

```mermaid
flowchart TD
    ReadFile["Read Dockerfile from disk<br/>os.ReadFile()"]
    ParseAST["Parse to AST<br/>parser.Parse()"]
    ValidateDF["Validate Dockerfile<br/>validateParsedDockerfile()"]
    CheckSyntax["Check for syntax directive<br/>parser.DetectSyntax()"]
    ValidateInstructions["Validate instructions<br/>instructions.Parse()"]
    ExpandArgs["Expand Build Arguments<br/>expandBuildArgs()"]
    ExpandOnbuild["Expand ONBUILD<br/>expandOnbuildInstructions()"]
    ExtractCopy["Extract COPY Commands<br/>extractCopyCommands()"]
    ExpandGlobs["Expand Glob Patterns<br/>expandSrcGlobPatterns()"]
    FromToList["[]FromTo<br/>File dependencies"]
    
    ReadFile --> ParseAST
    ParseAST --> ValidateDF
    ValidateDF --> CheckSyntax
    CheckSyntax -->|"No syntax directive"| ValidateInstructions
    CheckSyntax -->|"Has syntax directive"| ExpandArgs
    ValidateInstructions --> ExpandArgs
    ExpandArgs --> ExpandOnbuild
    ExpandOnbuild --> ExtractCopy
    ExtractCopy --> ExpandGlobs
    ExpandGlobs --> FromToList
```

**Sources:** [pkg/skaffold/docker/parse.go:86-118]()

The main entry point is `ReadCopyCmdsFromDockerfile`, which orchestrates the entire parsing pipeline. The function signature is:

```go
func ReadCopyCmdsFromDockerfile(ctx context.Context, onlyLastImage bool, 
    absDockerfilePath, workspace string, buildArgs map[string]*string, 
    cfg Config) ([]FromTo, error)
```

**Key Parameters:**
- `onlyLastImage`: If true, only returns dependencies from the final build stage
- `workspace`: Root directory for resolving relative paths
- `buildArgs`: Build arguments to expand in the Dockerfile
- Returns `[]FromTo`: List of file copy operations with source and destination paths

---

## FromTo Data Structure

The `FromTo` struct represents a single file copy operation extracted from a COPY or ADD instruction:

| Field | Type | Description |
|-------|------|-------------|
| `From` | `string` | Relative path of the source file (relative to workspace) |
| `To` | `string` | Destination path in the container (uses forward slashes) |
| `ToIsDir` | `bool` | Whether the destination must be treated as a directory |
| `StartLine` | `int` | Starting line number in the Dockerfile |
| `EndLine` | `int` | Ending line number in the Dockerfile |

**Sources:** [pkg/skaffold/docker/parse.go:43-54]()

---

## Build Argument Expansion

Build arguments declared with `ARG` instructions are expanded throughout the Dockerfile before dependency extraction. This ensures that file paths referencing build arguments are correctly resolved.

### Expansion Algorithm

```mermaid
flowchart TD
    Start["For each Dockerfile node"]
    IsArg{"Is ARG<br/>instruction?"}
    ExtractKey["Extract key from<br/>ARG key=value"]
    GetValue{"Value<br/>provided?"}
    UseBuildArg["Use value from<br/>buildArgs map"]
    UseDefault["Use default value<br/>from Dockerfile"]
    ReplaceNodes["Replace $key and ${key}<br/>in subsequent nodes"]
    CheckRedefine{"ARG redefined<br/>later?"}
    StopReplace["Stop replacing<br/>this key"]
    NextNode["Next node"]
    
    Start --> IsArg
    IsArg -->|"Yes"| ExtractKey
    IsArg -->|"No"| NextNode
    ExtractKey --> GetValue
    GetValue -->|"Yes"| UseBuildArg
    GetValue -->|"No"| UseDefault
    UseBuildArg --> ReplaceNodes
    UseDefault --> ReplaceNodes
    ReplaceNodes --> CheckRedefine
    CheckRedefine -->|"Yes"| StopReplace
    CheckRedefine -->|"No"| NextNode
    StopReplace --> NextNode
    NextNode --> Start
```

**Sources:** [pkg/skaffold/docker/parse.go:171-207]()

The `expandBuildArgs` function processes ARG instructions sequentially:

1. **Extract Key-Value**: Parse `ARG key=default` to extract key and optional default value
2. **Determine Value**: Use build arg from map if provided, otherwise use default from Dockerfile
3. **Replace References**: Replace all occurrences of `$key` and `${key}` in subsequent nodes
4. **Handle Redefinition**: Stop replacing when the same ARG key is redefined

**Environment Template Evaluation**: Build arguments are first evaluated as templates using `util.EvaluateEnvTemplateMap`, allowing build args to reference environment variables.

**Sources:** [pkg/skaffold/docker/parse.go:171-207]()

---

## COPY/ADD Command Extraction

COPY and ADD instructions are extracted from the Dockerfile AST to determine file dependencies. The extraction process accounts for multi-stage builds, environment variables, and WORKDIR instructions.

### Extraction State Machine

```mermaid
stateDiagram-v2
    [*] --> ProcessNode
    
    ProcessNode --> FromInstruction: FROM detected
    ProcessNode --> WorkdirInstruction: WORKDIR detected
    ProcessNode --> EnvInstruction: ENV detected
    ProcessNode --> CopyAddInstruction: COPY/ADD detected
    
    FromInstruction --> UpdateStage: Parse stage name
    UpdateStage --> RetrieveImage: Not a stage reference
    UpdateStage --> ProcessNode: Is stage reference
    
    RetrieveImage --> UpdateWorkdir: Get base image config
    UpdateWorkdir --> ClearCopied: onlyLastImage=true
    UpdateWorkdir --> ProcessNode: onlyLastImage=false
    ClearCopied --> ProcessNode
    
    WorkdirInstruction --> ResolveWorkdir: Process word with envs
    ResolveWorkdir --> ProcessNode
    
    EnvInstruction --> UpdateEnvs: Add to envs list
    UpdateEnvs --> ProcessNode
    
    CopyAddInstruction --> CheckMultiStage: Check --from flag
    CheckMultiStage --> ProcessNode: Has --from (skip)
    CheckMultiStage --> ReadCopyCmd: No --from
    ReadCopyCmd --> AddToCopied: srcs not empty
    ReadCopyCmd --> ProcessNode: srcs empty
    AddToCopied --> ProcessNode
    
    ProcessNode --> [*]: All nodes processed
```

**Sources:** [pkg/skaffold/docker/parse.go:251-315]()

### State Tracking During Extraction

The `extractCopyCommands` function maintains state as it iterates through Dockerfile nodes:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `stages` | `map[string]bool` | Tracks named build stages for stage reference detection |
| `workdir` | `string` | Current working directory (updated by WORKDIR instructions) |
| `envs` | `[]string` | Current environment variables (updated by ENV instructions) |
| `copied` | `[]*copyCommand` | Accumulated COPY/ADD commands |

**Sources:** [pkg/skaffold/docker/parse.go:251-315]()

### Reading Individual COPY Commands

The `readCopyCommand` function processes a single COPY or ADD node:

```mermaid
flowchart TD
    Start["COPY/ADD node"]
    CheckFlags{"Has --from<br/>flag?"}
    ReturnNil["Return nil<br/>(multi-stage copy)"]
    ProcessPaths["Process all path values<br/>with shell expansion"]
    FilterRemote["Filter remote URLs<br/>and heredocs"]
    SplitPaths["Split into srcs<br/>and dest"]
    CheckDest{"Dest ends with /<br/>or is . or ..?"}
    SetDirTrue["destIsDir = true"]
    SetDirFalse["destIsDir = false"]
    ResolveDir["Resolve dest relative<br/>to workdir"]
    ReturnCmd["Return copyCommand"]
    
    Start --> CheckFlags
    CheckFlags -->|"Yes"| ReturnNil
    CheckFlags -->|"No"| ProcessPaths
    ProcessPaths --> FilterRemote
    FilterRemote --> SplitPaths
    SplitPaths --> CheckDest
    CheckDest -->|"Yes"| SetDirTrue
    CheckDest -->|"No"| SetDirFalse
    SetDirTrue --> ResolveDir
    SetDirFalse --> ResolveDir
    ResolveDir --> ReturnCmd
```

**Sources:** [pkg/skaffold/docker/parse.go:326-370]()

**Multi-Stage Detection**: Commands with the `--from` flag are skipped because they copy from other build stages, not from the local filesystem. The `hasMultiStageFlag` helper checks for `--from=` prefix in the flags array.

**Remote Source Filtering**: Sources beginning with `http://`, `https://`, or `<<` (heredoc syntax) are skipped with a debug log message, as they don't represent local file dependencies.

**Shell Expansion**: Path values are processed through `shell.NewLex('\\').ProcessWord()` to expand environment variables and handle escaping.

**Sources:** [pkg/skaffold/docker/parse.go:326-370](), [pkg/skaffold/docker/parse.go:317-324](), [pkg/skaffold/docker/parse.go:471-478]()

---

## ONBUILD Instruction Expansion

Base images may contain ONBUILD instructions that are automatically executed during child image builds. Skaffold expands these instructions to accurately track file dependencies.

### ONBUILD Expansion Process

```mermaid
flowchart TD
    Start["Iterate through<br/>Dockerfile nodes"]
    IsFrom{"FROM<br/>instruction?"}
    ParseFrom["Parse FROM instruction<br/>fromInstruction()"]
    CheckCache{"ONBUILD nodes<br/>in cache?"}
    UseCache["Use cached nodes"]
    CheckEmpty{"Empty image<br/>name?"}
    SkipEmpty["Use empty list<br/>(build arg unavailable)"]
    RetrieveImg["Retrieve image<br/>RetrieveImage()"]
    CheckOnbuild{"Has ONBUILD<br/>instructions?"}
    ParseOnbuild["Parse ONBUILD<br/>parseOnbuild()"]
    CacheNodes["Cache nodes for<br/>stage name and image"]
    InsertNodes["Insert ONBUILD nodes<br/>after FROM"]
    NextNode["Continue to<br/>next node"]
    
    Start --> IsFrom
    IsFrom -->|"Yes"| ParseFrom
    IsFrom -->|"No"| NextNode
    ParseFrom --> CheckCache
    CheckCache -->|"Hit"| UseCache
    CheckCache -->|"Miss"| CheckEmpty
    CheckEmpty -->|"Yes"| SkipEmpty
    CheckEmpty -->|"No"| RetrieveImg
    RetrieveImg --> CheckOnbuild
    CheckOnbuild -->|"Yes"| ParseOnbuild
    CheckOnbuild -->|"No"| SkipEmpty
    ParseOnbuild --> CacheNodes
    UseCache --> InsertNodes
    SkipEmpty --> InsertNodes
    CacheNodes --> InsertNodes
    InsertNodes --> NextNode
    NextNode --> Start
```

**Sources:** [pkg/skaffold/docker/parse.go:372-411]()

### Image Config Retrieval

The `parseOnbuild` function retrieves base image configuration from the Docker daemon:

1. **Image Retrieval**: Call `RetrieveImage(ctx, image, cfg)` which queries the Docker daemon API
2. **Extract ONBUILD**: Read `img.Config.OnBuild` field (string array of instructions)
3. **Parse Instructions**: Join with newlines and parse through `parser.Parse()`
4. **Return AST Nodes**: Return `obRes.AST.Children` for insertion into parent Dockerfile

**Sources:** [pkg/skaffold/docker/parse.go:413-434]()

**Old Manifest Problem**: Images pushed with deprecated manifest v1 format cannot be retrieved. The `isOldImageManifestProblem` function detects this error and provides appropriate warnings and suggestions based on the run mode.

**Sources:** [pkg/skaffold/docker/parse.go:502-539]()

---

## Glob Pattern Expansion

Source paths in COPY/ADD commands may contain glob patterns. These patterns are expanded against the actual filesystem to produce concrete file paths.

### Glob Expansion Algorithm

```mermaid
flowchart TD
    Start["For each copyCommand"]
    InitMatch["matchesOne = false"]
    ForSrc["For each src pattern"]
    CheckExist{"File exists<br/>exactly?"}
    AddExact["Add to FromTo list<br/>Set matchesOne = true"]
    TryGlob["filepath.Glob(pattern)"]
    CheckMatches{"Glob returned<br/>files?"}
    AddMatches["Add all matches<br/>to FromTo list<br/>Set matchesOne = true"]
    NextSrc["Next src"]
    CheckMatch{"matchesOne<br/>= true?"}
    ErrorNoMatch["Error: pattern must<br/>match at least one file"]
    NextCmd["Next command"]
    Done["Return []FromTo"]
    
    Start --> InitMatch
    InitMatch --> ForSrc
    ForSrc --> CheckExist
    CheckExist -->|"Yes"| AddExact
    CheckExist -->|"No"| TryGlob
    AddExact --> NextSrc
    TryGlob --> CheckMatches
    CheckMatches -->|"Yes"| AddMatches
    CheckMatches -->|"No"| NextSrc
    AddMatches --> NextSrc
    NextSrc --> ForSrc
    ForSrc -->|"Done"| CheckMatch
    CheckMatch -->|"No"| ErrorNoMatch
    CheckMatch -->|"Yes"| NextCmd
    ErrorNoMatch --> Done
    NextCmd --> Start
    Start -->|"Done"| Done
```

**Sources:** [pkg/skaffold/docker/parse.go:209-249]()

**Validation Requirement**: At least one file must match each source pattern, otherwise an error is returned. This ensures that typos or missing files are caught early.

**Relative Paths**: All matched paths are converted to relative paths from the workspace using `filepath.Rel()`, ensuring consistency in the returned `FromTo` structures.

**Sources:** [pkg/skaffold/docker/parse.go:209-249]()

---

## Build Context Creation

Once file dependencies are extracted from the Dockerfile, Skaffold creates a tar archive containing all necessary files for the Docker build. This tar archive is the "build context" sent to the Docker daemon or remote builder.

### Context Creation Flow

```mermaid
flowchart TD
    GetDeps["GetDependenciesCached()<br/>Get file dependencies"]
    AbsolutePaths["Convert to absolute paths<br/>filepath.Join(workspace, path)"]
    CreateTar["util.CreateTar()<br/>Create tar archive"]
    OpenFiles["Open each file"]
    WriteTarHeader["Write tar header<br/>tar.Writer.WriteHeader()"]
    CopyContent["Copy file content<br/>io.Copy()"]
    NextFile["Next file"]
    CloseTar["Close tar writer"]
    
    GetDeps --> AbsolutePaths
    AbsolutePaths --> CreateTar
    CreateTar --> OpenFiles
    OpenFiles --> WriteTarHeader
    WriteTarHeader --> CopyContent
    CopyContent --> NextFile
    NextFile --> OpenFiles
    NextFile -->|"All files processed"| CloseTar
```

**Sources:** [pkg/skaffold/docker/context.go:28-44](), [pkg/skaffold/util/tar.go:66-92]()

### CreateDockerTarContext Function

The main entry point for creating Docker build contexts:

```go
func CreateDockerTarContext(ctx context.Context, w io.Writer, 
    buildCfg BuildConfig, cfg Config) error
```

**Process:**
1. **Get Dependencies**: Call `GetDependenciesCached()` to retrieve file paths (respects `.dockerignore`)
2. **Make Absolute**: Convert relative paths to absolute paths using workspace
3. **Create Tar**: Call `util.CreateTar()` to write tar archive to the writer
4. **Return**: Stream is written directly to the writer (no intermediate storage)

**Sources:** [pkg/skaffold/docker/context.go:28-44]()

---

## Tar Archive Creation

The `util.CreateTar` function creates tar archives with proper handling of symbolic links, directories, and file permissions.

### Tar Creation Details

| Feature | Implementation |
|---------|----------------|
| **Symbolic Links** | Preserved with `tar.FileInfoHeader(fi, target)` |
| **Directories** | Empty directories included in archive |
| **Permissions** | Windows permissions adjusted with `chmodTarEntry()` |
| **Sockets** | Skipped (mode & os.ModeSocket check) |
| **Cancellation** | Context checked with `cancelableWriter` wrapper |

**Sources:** [pkg/skaffold/util/tar.go:66-92](), [pkg/skaffold/util/tar.go:134-210]()

### Special Tar Variants

**CreateMappedTar**: Creates tar with custom source-to-destination mappings. Used when files should be placed at different paths in the archive than their filesystem locations.

**CreateTarWithParents**: Creates tar ensuring all parent directories are included. Sets custom UID, GID, and modification times on all entries. Used for consistent tar generation in file sync operations.

**CreateTarGz**: Wraps `CreateTar` with gzip compression for smaller transfer sizes.

**Sources:** [pkg/skaffold/util/tar.go:51-64](), [pkg/skaffold/util/tar.go:94-126](), [pkg/skaffold/util/tar.go:128-132]()

---

## Simplified Copy Command Extraction

For certain use cases (like file sync inference), Skaffold provides `ExtractOnlyCopyCommands` which extracts COPY/ADD commands without full dependency resolution:

```mermaid
flowchart LR
    Read["Read Dockerfile"]
    Parse["Parse AST"]
    Iterate["Iterate nodes"]
    IsCopy{"COPY/ADD?"}
    ReadCmd["readCopyCommand()"]
    AddToList["Add to FromTo list"]
    Return["Return []FromTo"]
    
    Read --> Parse
    Parse --> Iterate
    Iterate --> IsCopy
    IsCopy -->|"Yes"| ReadCmd
    IsCopy -->|"No"| Iterate
    ReadCmd --> AddToList
    AddToList --> Iterate
    Iterate -->|"Done"| Return
```

**Sources:** [pkg/skaffold/docker/parse.go:120-150]()

**Key Differences from Full Extraction:**
- No build argument expansion
- No ONBUILD expansion  
- No image retrieval from Docker daemon
- No glob pattern expansion
- Tracks WORKDIR and ENV manually
- Used when only copy command structure is needed, not actual file dependencies

**Sources:** [pkg/skaffold/docker/parse.go:120-150]()

---

## Helper Functions

### Directory Resolution

The `resolveDir` function resolves target directories accounting for absolute and relative paths:

```go
func resolveDir(cwd, targetDir string) string
```

- If `targetDir` is absolute, return cleaned absolute path
- If `targetDir` is relative, join with `cwd` and clean
- Used for WORKDIR resolution and COPY destination resolution

**Sources:** [pkg/skaffold/docker/parse.go:480-486]()

### Unquoting

The `unquote` function removes single and double quotes from Dockerfile values:

- Handles `"scratch"`, `'scratch'`, and repeated quotes like `"""scratch"""`
- Used for FROM instruction image names and tags
- Supports quoted tags like `golang:"1.15"`

**Sources:** [pkg/skaffold/docker/parse.go:448-460]()

### Build Args Filtering

The `filterUnusedBuildArgs` function removes build arguments not referenced in the Dockerfile:

```go
func filterUnusedBuildArgs(dockerFile io.Reader, 
    buildArgs map[string]*string) (map[string]*string, error)
```

- Parses Dockerfile to find all ARG instructions
- Returns map containing only build args that appear in ARG instructions
- Prevents passing unnecessary build args to Docker daemon

**Sources:** [pkg/skaffold/docker/parse.go:152-169]()

---

## Integration with Build System

Dockerfile processing integrates with other build system components:

```mermaid
flowchart LR
    Parser["Dockerfile Parser<br/>parse.go"]
    Cache["Build Cache<br/>Section 3.5"]
    LocalBuilder["Local Builder<br/>Section 3.2"]
    RemoteBuilder["Remote Builder<br/>Section 3.3"]
    FileSync["File Sync<br/>Section 5.1"]
    
    Parser -->|"File dependencies"| Cache
    Parser -->|"Tar context"| LocalBuilder
    Parser -->|"Tar context"| RemoteBuilder
    Parser -->|"COPY commands"| FileSync
    
    Cache -->|"Cache miss"| LocalBuilder
    Cache -->|"Cache miss"| RemoteBuilder
```

**Dependencies Flow:**
- **Build Cache**: Uses file dependencies for hash computation
- **Local Builder**: Receives tar context for `docker build`
- **Remote Builder**: Receives tar context for GCB/Kaniko
- **File Sync**: Uses COPY commands to infer sync rules

**Sources:** [pkg/skaffold/docker/parse.go](), [pkg/skaffold/docker/context.go]()

---

## Error Handling

### Dockerfile Validation Errors

The `validateParsedDockerfile` function validates Dockerfile syntax:

- Skips validation for Dockerfiles with explicit `# syntax` directive
- Uses `instructions.Parse()` from BuildKit to check for malformed instructions
- Returns error if Dockerfile has invalid syntax

**Sources:** [pkg/skaffold/docker/parse.go:488-500]()

### Old Manifest Problem

Images pushed with deprecated Docker manifest v1 cannot be retrieved. Detection and handling:

1. **Detection**: Regex match on error message for `unsupported MediaType.*manifest.v1+prettyjws`
2. **Warning Generation**: In dev/debug mode, generate user-friendly warning with suggestion
3. **Suggestion**: Recommends running `docker pull` to fetch image before retrying
4. **Continuation**: Processing continues, ignoring ONBUILD dependencies from affected images

**Sources:** [pkg/skaffold/docker/parse.go:502-539]()

### Glob Pattern Match Failures

When glob patterns don't match any files:

- Error message: `"file pattern %s must match at least one file"`
- Prevents builds from proceeding with incomplete dependencies
- Helps catch typos in COPY source patterns early

**Sources:** [pkg/skaffold/docker/parse.go:241-243]()

---

# Page: Build Caching

# Build Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_dependencies_test.go](integration/build_dependencies_test.go)
- [pkg/skaffold/build/cache/cache.go](pkg/skaffold/build/cache/cache.go)
- [pkg/skaffold/build/cache/details.go](pkg/skaffold/build/cache/details.go)
- [pkg/skaffold/build/cache/hash.go](pkg/skaffold/build/cache/hash.go)
- [pkg/skaffold/build/cache/hash_test.go](pkg/skaffold/build/cache/hash_test.go)
- [pkg/skaffold/build/cache/lookup.go](pkg/skaffold/build/cache/lookup.go)
- [pkg/skaffold/build/cache/lookup_test.go](pkg/skaffold/build/cache/lookup_test.go)
- [pkg/skaffold/build/cache/retrieve.go](pkg/skaffold/build/cache/retrieve.go)
- [pkg/skaffold/build/cache/retrieve_test.go](pkg/skaffold/build/cache/retrieve_test.go)
- [pkg/skaffold/runner/new.go](pkg/skaffold/runner/new.go)
- [pkg/skaffold/util/platform.go](pkg/skaffold/util/platform.go)

</details>



## Purpose and Scope

Build caching is Skaffold's optimization mechanism that avoids rebuilding artifacts when their dependencies have not changed. The cache system computes a hash for each artifact based on its source files, configuration, and build arguments. When a build is triggered, Skaffold checks if an artifact with the same hash exists in the cache. If found, it reuses the existing image instead of rebuilding.

This document covers:
- Cache data structures and storage format
- Hash computation algorithm
- Cache lookup and retrieval logic
- Cache decision types (found, needs building, needs tagging, needs pushing)

For information about the overall build pipeline that uses the cache, see [Build Pipeline Architecture](#3.1). For artifact-specific builders (Docker, Jib, etc.), see [Local Docker Builds](#3.2).

---

## Cache Architecture

The caching system consists of several key components that work together to determine whether artifacts need rebuilding.

### Core Data Structures

The cache is represented by the `cache` struct which maintains both in-memory and persistent state:

```mermaid
graph TB
    subgraph "cache struct"
        ArtifactCache["artifactCache<br/>ArtifactCache<br/>map[hash]ImageDetails"]
        HashByName["hashByName<br/>map[imageName]hash"]
        Client["client<br/>docker.LocalDaemon"]
        CacheFile["cacheFile<br/>string<br/>~/.skaffold/cache"]
        IsLocalImage["isLocalImage<br/>func(imageName) bool"]
        ImportMissing["importMissingImage<br/>func(imageName) bool"]
        Lister["lister<br/>DependencyLister"]
        ArtifactGraph["artifactGraph<br/>graph.ArtifactGraph"]
        Store["artifactStore<br/>build.ArtifactStore"]
        Mutex["cacheMutex<br/>sync.RWMutex"]
    end
    
    subgraph "ImageDetails struct"
        Digest["Digest<br/>string<br/>sha256:..."]
        ID["ID<br/>string<br/>Docker image ID"]
    end
    
    subgraph "Persistent Storage"
        YAMLFile["~/.skaffold/cache<br/>YAML file<br/>hash → ImageDetails"]
    end
    
    ArtifactCache --> ImageDetails
    CacheFile --> YAMLFile
    
    subgraph "Cache Interface"
        Build["Build()<br/>Check cache,<br/>build if needed"]
        AddArtifact["AddArtifact()<br/>Store built artifact"]
    end
```

**Sources:** [pkg/skaffold/build/cache/cache.go:48-61]()

### Cache Interface

The `Cache` interface provides the primary methods for interacting with the caching system:

| Method | Description |
|--------|-------------|
| `Build(ctx, out, tags, artifacts, platforms, buildAndTestFn)` | Main entry point: checks cache, builds missing artifacts |
| `AddArtifact(ctx, artifact)` | Stores a newly built artifact in the cache |

The actual implementation can be either a real cache (`cache` struct) or a no-op cache (`noCache`) when caching is disabled.

**Sources:** [pkg/skaffold/build/cache/cache.go:77-133]()

---

## Cache Initialization

The cache is initialized during the runner setup. The process involves resolving the cache file location, loading existing cache entries, and setting up the Docker client.

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant NewCache as cache.NewCache()
    participant File as Cache File System
    participant Docker as Docker Client
    
    Runner->>NewCache: Initialize cache
    
    alt CacheArtifacts = false
        NewCache-->>Runner: Return noCache{}
    else CacheArtifacts = true
        NewCache->>NewCache: resolveCacheFile()
        Note over NewCache: Default: ~/.skaffold/cache<br/>or custom from config
        
        NewCache->>File: retrieveArtifactCache(cacheFile)
        File->>File: Read YAML file
        File->>File: Unmarshal to ArtifactCache
        File-->>NewCache: ArtifactCache map
        
        NewCache->>Docker: docker.NewAPIClient()
        Docker-->>NewCache: LocalDaemon client
        
        NewCache->>NewCache: Create cache struct
        NewCache-->>Runner: cache instance
    end
```

The cache file is stored at `~/.skaffold/cache` by default, or at a custom location specified by `skaffold.yaml` configuration or the `--cache-file` flag.

**Sources:** [pkg/skaffold/build/cache/cache.go:77-133](), [pkg/skaffold/runner/new.go:138-142]()

---

## Hash Computation

Hash computation is the foundation of the caching system. Each artifact's hash is computed from its dependencies, configuration, and build arguments.

### Hash Components

The hash for an artifact includes:

1. **Artifact Configuration** - The artifact type and its specific configuration (e.g., Docker target, build args)
2. **File Dependencies** - All source files that affect the build
3. **Build Arguments** - Environment variables and build args (including auto-injected debug args)
4. **Target Platforms** - The platforms being built for
5. **Artifact Dependencies** - Hashes of dependent artifacts (for multi-artifact builds)

```mermaid
graph TB
    subgraph "Hash Computation Process"
        Artifact["Artifact<br/>(latest.Artifact)"]
        
        Artifact --> Config["1. Artifact Config<br/>artifactConfig()"]
        Artifact --> Files["2. File Dependencies<br/>depLister()"]
        Artifact --> BuildArgs["3. Build Arguments<br/>hashBuildArgs()"]
        Artifact --> Platforms["4. Target Platforms<br/>platform.Matcher"]
        Artifact --> Deps["5. Artifact Dependencies<br/>sortedDependencies()"]
        
        Config --> Hash1["artifact type JSON"]
        Files --> Hash2["sorted file hashes"]
        BuildArgs --> Hash3["sorted arg=value"]
        Platforms --> Hash4["sorted platform strings"]
        Deps --> Hash5["dependent artifact hashes"]
        
        Hash1 --> Encode["encode()<br/>SHA256 of JSON-encoded inputs"]
        Hash2 --> Encode
        Hash3 --> Encode
        Hash4 --> Encode
        Hash5 --> Encode
        
        Encode --> FinalHash["Artifact Hash<br/>hex string"]
    end
    
    subgraph "File Hasher"
        FilePath["File Path"]
        FilePath --> FileInfo["File Mode + Name"]
        FilePath --> FileContent["File Contents<br/>(if regular file)"]
        FileInfo --> FileHash["MD5 Hash"]
        FileContent --> FileHash
    end
    
    Files -.-> FilePath
```

**Sources:** [pkg/skaffold/build/cache/hash.go:70-102](), [pkg/skaffold/build/cache/hash.go:104-153]()

### Hash Computation Implementation

The `artifactHasherImpl` struct implements the hash computation:

```mermaid
graph LR
    subgraph "artifactHasherImpl"
        Hash["hash()<br/>Entry point"]
        SafeHash["safeHash()<br/>Thread-safe hash"]
        SingleHash["singleArtifactHash()<br/>Compute single hash"]
        SyncStore["syncStore<br/>util.SyncStore[string]<br/>Prevents duplicate work"]
    end
    
    Hash --> SafeHash
    SafeHash --> SyncStore
    SyncStore --> SingleHash
    
    Hash -.->|"Recursive call<br/>for dependencies"| Hash
```

The `SyncStore` ensures that each artifact's hash is computed exactly once per dev loop, even if multiple goroutines request it simultaneously.

**Sources:** [pkg/skaffold/build/cache/hash.go:53-68](), [pkg/skaffold/build/cache/hash.go:70-95]()

### Build Arguments in Hashing

Build arguments are included in the hash computation and undergo environment variable expansion and mode-specific transformations:

| Artifact Type | Build Arg Source | Notes |
|---------------|------------------|-------|
| Docker | `DockerArtifact.BuildArgs` | Auto-adds `SKAFFOLD_GO_GCFLAGS` in debug mode |
| Kaniko | `KanikoArtifact.BuildArgs` | Same as Docker |
| Buildpacks | `BuildpackArtifact.Env` | Auto-adds `GOOGLE_GOGCFLAGS` in debug mode |
| Custom | `CustomArtifact.Dependencies.Dockerfile.BuildArgs` | Only if Dockerfile dependency specified |

Build args support template expansion for image information:
- `{{.IMAGE_REPO}}` - Repository portion (e.g., `gcr.io/project`)
- `{{.IMAGE_NAME}}` - Image name portion (e.g., `my-app`)
- `{{.IMAGE_TAG}}` - Tag portion (e.g., `v1.0`)

**Sources:** [pkg/skaffold/build/cache/hash.go:174-208]()

---

## Cache Lookup and Retrieval

When a build is triggered, Skaffold performs cache lookup for each artifact to determine the appropriate action.

### Lookup Flow

```mermaid
graph TB
    Start["Build()<br/>Entry point"]
    
    Start --> Lookup["lookupArtifacts()<br/>Parallel lookup"]
    
    Lookup --> Hash["For each artifact:<br/>Compute hash"]
    Hash --> CheckCache{"Hash in<br/>artifactCache?"}
    
    CheckCache -->|No| TryImport{"tryImportMissing<br/>enabled?"}
    CheckCache -->|Yes| CheckLocation{"Local or<br/>Remote image?"}
    
    TryImport -->|Yes| Import["tryImport()<br/>Pull from registry"]
    TryImport -->|No| NeedsBuilding1["needsBuilding"]
    Import -->|Success| CheckLocation
    Import -->|Fail| NeedsBuilding1
    
    CheckLocation -->|Local| LookupLocal["lookupLocal()"]
    CheckLocation -->|Remote| LookupRemote["lookupRemote()"]
    
    LookupLocal --> LocalCheck{"Image exists<br/>locally?"}
    LocalCheck -->|"With same tag"| Found1["found"]
    LocalCheck -->|"With different tag"| NeedsLocalTagging["needsLocalTagging"]
    LocalCheck -->|No| NeedsBuilding2["needsBuilding"]
    
    LookupRemote --> RemoteCheck{"Image exists<br/>remotely?"}
    RemoteCheck -->|"With same tag"| Found2["found"]
    RemoteCheck -->|"With different tag"| NeedsRemoteTagging["needsRemoteTagging"]
    RemoteCheck -->|"Only locally"| NeedsPushing["needsPushing"]
    RemoteCheck -->|No| NeedsBuilding3["needsBuilding"]
    
    Found1 --> Aggregate["Aggregate results"]
    Found2 --> Aggregate
    NeedsLocalTagging --> Aggregate
    NeedsRemoteTagging --> Aggregate
    NeedsPushing --> Aggregate
    NeedsBuilding1 --> Aggregate
    NeedsBuilding2 --> Aggregate
    NeedsBuilding3 --> Aggregate
    
    Aggregate --> Action["Execute actions"]
    Action --> BuildFn["buildAndTest()<br/>for needsBuilding"]
    Action --> Tag["Tag images"]
    Action --> Push["Push images"]
    
    BuildFn --> Store["Store in cache"]
    Tag --> Store
    Push --> Store
    Store --> Return["Return artifacts"]
```

**Sources:** [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/build/cache/lookup.go:37-96]()

### Local Image Lookup

For local images (not pushed to registry), the lookup process checks the Docker daemon:

1. **Check cache entry** - If hash exists in cache and has an `ID` field
2. **Get current tag's image ID** - Call `client.ImageID(ctx, tag)`
3. **Compare image IDs**:
   - Same ID → `found` (cache hit with correct tag)
   - Different ID but image exists → `needsLocalTagging` (cache hit, wrong tag)
   - Image doesn't exist → `needsBuilding` (cache miss)

**Sources:** [pkg/skaffold/build/cache/lookup.go:98-121]()

### Remote Image Lookup

For remote images (pushed to registry), the lookup process checks both remote and local:

1. **Check remote digest** - Call `docker.RemoteDigest(tag, cfg, nil)`
2. **Compare with cached digest**:
   - Same digest → `found` (cache hit with correct tag)
   - Different digest but image with cached digest exists → `needsRemoteTagging` (wrong tag)
3. **Check local fallback** - If image exists locally with cached ID → `needsPushing`
4. **Otherwise** → `needsBuilding`

**Sources:** [pkg/skaffold/build/cache/lookup.go:123-145]()

---

## Cache Decision Types

The lookup process returns one of several decision types, each representing a different action to take.

```mermaid
classDiagram
    class cacheDetails {
        <<interface>>
        +Hash() string
    }
    
    class found {
        -hash string
        +Hash() string
    }
    
    class needsBuilding {
        -hash string
        +Hash() string
    }
    
    class needsLocalTagging {
        -hash string
        -tag string
        -imageID string
        +Hash() string
        +Tag(ctx, cache, platforms)
    }
    
    class needsRemoteTagging {
        -hash string
        -tag string
        -digest string
        -platforms []Platform
        +Hash() string
        +Tag(ctx, cache, platforms)
    }
    
    class needsPushing {
        -hash string
        -tag string
        -imageID string
        +Hash() string
        +Push(ctx, out, cache)
    }
    
    class failed {
        -err error
        +Hash() string
    }
    
    cacheDetails <|.. found
    cacheDetails <|.. needsBuilding
    cacheDetails <|.. needsLocalTagging
    cacheDetails <|.. needsRemoteTagging
    cacheDetails <|.. needsPushing
    cacheDetails <|.. failed
```

### Decision Type Actions

| Type | User Output | Action Taken |
|------|-------------|--------------|
| `found` | "Found Locally" or "Found Remotely" | Use existing image, no action needed |
| `needsBuilding` | "Not found. Building" | Call `buildAndTest()` to build the artifact |
| `needsLocalTagging` | "Found. Tagging" | Call `client.Tag()` to retag existing local image |
| `needsRemoteTagging` | "Found. Tagging" | Call `docker.AddRemoteTag()` to create new remote tag |
| `needsPushing` | "Found. Pushing" | Call `client.Tag()` then `client.Push()` |
| `failed` | "Error checking cache." | Return error |

**Sources:** [pkg/skaffold/build/cache/details.go:1-125](), [pkg/skaffold/build/cache/retrieve.go:66-144]()

### Action Execution

After lookup, the cache executes the appropriate action for each artifact:

```mermaid
sequenceDiagram
    participant Build as cache.Build()
    participant Lookup as lookupArtifacts()
    participant Actions as Action Execution
    participant Builder as buildAndTestFn
    participant Client as Docker Client
    participant Store as Cache Storage
    
    Build->>Lookup: Get cache decisions
    Lookup-->>Build: []cacheDetails
    
    loop For each artifact
        alt found
            Note over Build: Use existing image<br/>No action needed
        else needsLocalTagging
            Build->>Client: client.Tag(imageID, tag)
        else needsRemoteTagging
            Build->>Client: docker.AddRemoteTag()
        else needsPushing
            Build->>Client: client.Tag(imageID, tag)
            Build->>Client: client.Push(tag)
            Build->>Store: Update cache with digest
        else needsBuilding
            Note over Build: Add to needToBuild list
        end
    end
    
    Build->>Builder: buildAndTestFn(needToBuild)
    Builder-->>Build: Built artifacts
    
    loop For each built artifact
        Build->>Store: AddArtifact(artifact)
        Store->>Client: Get imageID or digest
        Store->>Store: Update artifactCache map
    end
    
    Build->>Store: saveArtifactCache(cacheFile)
    Build-->>Build: Return all artifacts (built + cached)
```

**Sources:** [pkg/skaffold/build/cache/retrieve.go:40-161](), [pkg/skaffold/build/cache/retrieve.go:178-205]()

---

## Cache Storage and Persistence

The cache is persisted to disk as a YAML file, allowing cache entries to survive across Skaffold invocations.

### Cache File Format

The cache file is a YAML mapping of artifact hash to image details:

```yaml
# ~/.skaffold/cache
<artifact-hash-1>:
  digest: sha256:abc...
  id: sha256:def...

<artifact-hash-2>:
  digest: sha256:ghi...
  id: sha256:jkl...
```

- **digest** - The image digest from the registry (for remote images)
- **id** - The Docker image ID from the local daemon (for local images)

Either `digest` or `id` (or both) may be present depending on whether the image is local, remote, or both.

**Sources:** [pkg/skaffold/build/cache/cache.go:39-46](), [pkg/skaffold/build/cache/cache.go:148-167]()

### Cache File Location

The cache file location is resolved in the following priority order:

1. **Explicit configuration** - `build.cache.file` in `skaffold.yaml` or `--cache-file` CLI flag
2. **Default location** - `~/.skaffold/cache`

The file is automatically created if it doesn't exist.

**Sources:** [pkg/skaffold/build/cache/cache.go:135-146]()

### Cache Updates

The cache is updated in two scenarios:

1. **After successful builds** - `AddArtifact()` stores the newly built artifact's image ID and/or digest
2. **After cache actions** - When an image is pushed via `needsPushing`, the digest is added to the cache entry

The cache file is written to disk after all artifacts are processed:

```mermaid
graph LR
    Build["Build Phase"] --> Update["Update in-memory<br/>artifactCache"]
    Update --> Save["saveArtifactCache()<br/>Write YAML to disk"]
    Save --> Done["Build Complete"]
```

**Sources:** [pkg/skaffold/build/cache/retrieve.go:147-151](), [pkg/skaffold/build/cache/details.go:107-124]()

---

## Configuration

Build caching can be configured through the `skaffold.yaml` configuration file.

### Enabling/Disabling Cache

```yaml
build:
  artifacts: [...]
  cache:
    # Enable/disable caching (default: true)
    enabled: true
    # Custom cache file location (default: ~/.skaffold/cache)
    file: /path/to/custom/cache
```

The cache can also be controlled via CLI flags:
- `--cache-artifacts=true` - Enable caching
- `--cache-artifacts=false` - Disable caching
- `--cache-file=/path/to/cache` - Set custom cache file location

**Sources:** [pkg/skaffold/build/cache/cache.go:66-75]()

### Try Import Missing

For local builds, the `tryImportMissing` option allows Skaffold to import images from the registry if they're not found locally but exist in the cache:

```yaml
build:
  local:
    tryImportMissing: true
```

When enabled, if a cache entry exists but the image isn't in the local Docker daemon, Skaffold attempts to pull it from the registry.

**Sources:** [pkg/skaffold/build/cache/lookup.go:147-184](), [pkg/skaffold/build/cache/cache.go:109-119]()

---

## Integration with Build Pipeline

The cache is integrated into the build pipeline through the `Builder` interface wrapper:

```mermaid
graph TB
    subgraph "Runner Initialization"
        NewForConfig["NewForConfig()"]
        CreateCache["cache.NewCache()"]
        CreateBuilder["build.NewBuilderMux()"]
        
        NewForConfig --> CreateCache
        NewForConfig --> CreateBuilder
        CreateCache --> CreateBuilder
    end
    
    subgraph "Build Execution"
        RunnerBuild["runner.Build()"]
        CacheBuild["cache.Build()"]
        ActualBuild["builder.Build()"]
        
        RunnerBuild --> CacheBuild
        CacheBuild -->|"Cache miss"| ActualBuild
        CacheBuild -->|"Cache hit"| Return["Return cached artifacts"]
    end
    
    NewForConfig --> RunnerBuild
```

The cache sits between the runner and the actual builder, intercepting build requests:
1. If all artifacts are cached, the actual builder is never invoked
2. If some artifacts need building, only those artifacts are passed to the builder
3. The cache merges cached and newly-built artifacts before returning

**Sources:** [pkg/skaffold/runner/new.go:138-158](), [pkg/skaffold/build/cache/retrieve.go:40-161]()

---

# Page: Deployment System

# Deployment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/diag/validator/pod.go](pkg/diag/validator/pod.go)
- [pkg/diag/validator/pod_test.go](pkg/diag/validator/pod_test.go)
- [pkg/diag/validator/resource.go](pkg/diag/validator/resource.go)
- [pkg/diag/validator/resource_test.go](pkg/diag/validator/resource_test.go)
- [pkg/skaffold/deploy/deploy.go](pkg/skaffold/deploy/deploy.go)
- [pkg/skaffold/deploy/kubectl/cli.go](pkg/skaffold/deploy/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli.go](pkg/skaffold/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli_test.go](pkg/skaffold/kubectl/cli_test.go)
- [pkg/skaffold/runner/deploy.go](pkg/skaffold/runner/deploy.go)
- [pkg/skaffold/runner/deploy_test.go](pkg/skaffold/runner/deploy_test.go)
- [pkg/skaffold/runner/notification.go](pkg/skaffold/runner/notification.go)
- [pkg/skaffold/runner/timings.go](pkg/skaffold/runner/timings.go)
- [pkg/skaffold/runner/timings_test.go](pkg/skaffold/runner/timings_test.go)

</details>



The Deployment System is responsible for taking built container images and deploying them to Kubernetes clusters. This system is a core component of Skaffold's pipeline that works in conjunction with the Build System to enable the full container application lifecycle. It provides abstractions over multiple deployment methods (kubectl, Helm, Kustomize) while offering a unified interface for deployment operations, status checking, and resource management.

## Architecture Overview

The Deployment System follows a modular design with clearly defined interfaces and implementations, allowing for different deployment strategies while maintaining a consistent API.

### Deployment System Component Architecture

```mermaid
graph TD
    subgraph "SkaffoldRunner Layer"
        Runner["SkaffoldRunner<br/>runner.SkaffoldRunner"]
        DeployMethod["Deploy()<br/>runner/deploy.go:66"]
        DeployAndLogMethod["DeployAndLog()<br/>runner/deploy.go:37"]
    end

    subgraph "Deployer Interface"
        DeployerIface["deploy.Deployer<br/>interface"]
        DeployOp["Deploy()"]
        CleanupOp["Cleanup()"]
        DependenciesOp["Dependencies()"]
        RegisterLocalOp["RegisterLocalImages()"]
    end

    subgraph "Associated Components"
        StatusMon["status.Monitor<br/>GetStatusMonitor()"]
        LoggerComp["log.Logger<br/>GetLogger()"]
        AccessorComp["access.Accessor<br/>GetAccessor()"]
        SyncerComp["sync.Syncer<br/>GetSyncer()"]
        DebuggerComp["debug.Debugger<br/>GetDebugger()"]
    end

    subgraph "Concrete Implementations"
        KubectlDep["kubectl.Deployer<br/>deploy/kubectl"]
        HelmDep["helm.Deployer<br/>deploy/helm"]
        KustomizeDep["kustomize.Deployer<br/>deploy/kustomize"]
    end

    subgraph "CLI Wrappers"
        KubectlCLI["kubectl.CLI<br/>kubectl/cli.go:28"]
        HelmCLI["helm CLI"]
        KustomizeCLI["kustomize CLI"]
    end

    subgraph "Decorators"
        WithTimingsDec["withTimings<br/>runner/timings.go:51"]
        WithNotifDec["withNotification<br/>runner/notification.go:41"]
    end

    Runner --> DeployMethod
    Runner --> DeployAndLogMethod
    
    DeployMethod --> DeployerIface
    DeployAndLogMethod --> DeployerIface
    
    DeployerIface --> DeployOp
    DeployerIface --> CleanupOp
    DeployerIface --> DependenciesOp
    DeployerIface --> RegisterLocalOp
    
    DeployerIface --> StatusMon
    DeployerIface --> LoggerComp
    DeployerIface --> AccessorComp
    DeployerIface --> SyncerComp
    DeployerIface --> DebuggerComp
    
    WithTimingsDec --> |"wraps"| DeployerIface
    WithNotifDec --> |"wraps"| DeployerIface
    
    KubectlDep --> |"implements"| DeployerIface
    HelmDep --> |"implements"| DeployerIface
    KustomizeDep --> |"implements"| DeployerIface
    
    KubectlDep --> KubectlCLI
    HelmDep --> HelmCLI
    KustomizeDep --> KustomizeCLI
    
    KubectlCLI --> K8sAPI["Kubernetes API"]
    HelmCLI --> K8sAPI
    KustomizeCLI --> K8sAPI
```

Sources: [pkg/skaffold/deploy/deploy.go:32-69](), [pkg/skaffold/runner/deploy.go:37-64](), [pkg/skaffold/runner/deploy.go:66-141](), [pkg/skaffold/kubectl/cli.go:28-36]()
</thinking>

## Core Interface: Deployer

The `Deployer` interface defined in [pkg/skaffold/deploy/deploy.go:34-69]() is the central abstraction of the Deployment System. It defines the contract that all deployer implementations must fulfill.

### Deployer Interface Methods

```mermaid
classDiagram
    class Deployer {
        <<interface>>
        +Deploy(context.Context, io.Writer, []graph.Artifact, manifest.ManifestListByConfig) error
        +Dependencies() ([]string, error)
        +Cleanup(context.Context, io.Writer, bool, manifest.ManifestListByConfig) error
        +GetDebugger() debug.Debugger
        +GetLogger() log.Logger
        +GetAccessor() access.Accessor
        +GetSyncer() sync.Syncer
        +TrackBuildArtifacts([]graph.Artifact, []graph.Artifact)
        +RegisterLocalImages([]graph.Artifact)
        +GetStatusMonitor() status.Monitor
        +ConfigName() string
    }

    class KubectlDeployer {
        +CLI *kubectl.CLI
        +Flags latest.KubectlFlags
        +forceDeploy bool
        +waitForDeletions config.WaitForDeletions
        +previousApply manifest.ManifestList
    }

    class HelmDeployer {
        +releases []latest.HelmRelease
    }

    class KustomizeDeployer {
        +paths []string
    }

    Deployer <|.. KubectlDeployer : implements
    Deployer <|.. HelmDeployer : implements
    Deployer <|.. KustomizeDeployer : implements
```

Sources: [pkg/skaffold/deploy/deploy.go:34-69](), [pkg/skaffold/deploy/kubectl/cli.go:42-49]()

## Core Interface: Deployer

The `Deployer` interface is the central abstraction of the Deployment System. It defines the contract that all deployer implementations must fulfill.

```mermaid
classDiagram
    class Deployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        +GetDebugger() Debugger
        +GetLogger() Logger
        +GetAccessor() Accessor
        +GetSyncer() Syncer
        +TrackBuildArtifacts(builds, deployedImages) void
        +RegisterLocalImages(images) void
        +GetStatusMonitor() Monitor
        +ConfigName() string
    }

    class KubectlDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    class HelmDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    class KustomizeDeployer {
        +Deploy(ctx, out, artifacts, manifests) error
        +Dependencies() []string, error
        +Cleanup(ctx, out, dryRun, manifests) error
        ...
    }

    Deployer <|-- KubectlDeployer
    Deployer <|-- HelmDeployer
    Deployer <|-- KustomizeDeployer
```

Sources: [pkg/skaffold/deploy/deploy.go:34-69](), [pkg/skaffold/deploy/kubectl/cli.go:42-49]()

The interface includes the following key methods:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Deploy` | `(ctx, out, artifacts, manifests) error` | Applies built artifacts to Kubernetes cluster |
| `Cleanup` | `(ctx, out, dryRun, manifests) error` | Removes deployed resources |
| `Dependencies` | `() ([]string, error)` | Returns list of files triggering redeployment |
| `RegisterLocalImages` | `([]graph.Artifact)` | Tracks local images for special handling (e.g., loading to kind/minikube) |
| `TrackBuildArtifacts` | `(builds, deployedImages)` | Associates build artifacts with deployed images |
| `GetStatusMonitor` | `() status.Monitor` | Returns status checking component |
| `GetLogger` | `() log.Logger` | Returns log aggregation component |
| `GetAccessor` | `() access.Accessor` | Returns port forwarding component |
| `GetSyncer` | `() sync.Syncer` | Returns file sync component |
| `GetDebugger` | `() debug.Debugger` | Returns debug support component |
| `ConfigName` | `() string` | Returns config file identifier |

Sources: [pkg/skaffold/deploy/deploy.go:34-69]()

## Deployment Process

The deployment process is orchestrated by the `SkaffoldRunner.Deploy` method and follows a well-defined sequence:

### Deploy Flow with Code References

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Deployer as deploy.Deployer
    participant StatusMon as status.Monitor
    participant KubeCLI as kubectl.CLI
    participant K8s as Kubernetes API

    Note over Runner: runner/deploy.go:66<br/>Deploy() entry
    
    Runner->>Runner: output.WithEventContext()<br/>Set context to "Deploy"
    
    Runner->>Runner: Print artifact tags<br/>lines 71-78
    
    Runner->>Runner: isLocalImage()<br/>Identify local images<br/>lines 81-87
    
    Runner->>Runner: deployutil.WithLogFile()<br/>Setup deploy logging<br/>line 95
    
    Runner->>Runner: event.DeployInProgress()<br/>eventV2.TaskInProgress()<br/>lines 100-101
    
    Runner->>Runner: instrumentation.StartTrace()<br/>"Deploy_Deploying"<br/>line 102
    
    Runner->>Runner: Filter localAndBuiltImages<br/>lines 106-111
    
    Runner->>Deployer: RegisterLocalImages()<br/>line 113
    
    Runner->>Deployer: Deploy(ctx, deployOut, artifacts, list)<br/>line 114
    
    alt kubectl deployer
        Deployer->>KubeCLI: Apply(ctx, out, manifests)<br/>kubectl/cli.go:91
        KubeCLI->>KubeCLI: previousApply.Diff(manifests)<br/>Compute diff<br/>line 98
        KubeCLI->>K8s: kubectl apply (updated only)
    else helm/kustomize
        Deployer->>K8s: Deploy via helm/kustomize
    end
    
    K8s-->>Deployer: Success/Error
    Deployer-->>Runner: err
    
    Runner->>Runner: r.deployManifests = list<br/>Save for cleanup<br/>line 115
    
    alt Deploy succeeded
        Runner->>Runner: event.DeployComplete()<br/>line 131
        
        alt IterativeStatusCheck disabled
            Runner->>Runner: deployutil.WithStatusCheckLogFile()<br/>line 124
            Runner->>StatusMon: GetStatusMonitor().Check()<br/>line 134
            StatusMon->>K8s: Query resource status
            K8s-->>StatusMon: Status responses
            StatusMon-->>Runner: Status result
        end
        
        Runner->>Runner: eventV2.TaskSucceeded()<br/>line 139
    else Deploy failed
        Runner->>Runner: event.DeployFailed(err)<br/>eventV2.TaskFailed()<br/>lines 118-119
    end
```

Sources: [pkg/skaffold/runner/deploy.go:66-141](), [pkg/skaffold/deploy/kubectl/cli.go:90-120]()

### Deployment Phases

The `Deploy` method in [pkg/skaffold/runner/deploy.go:66-141]() executes the following phases:

1. **Context Setup** (lines 69-78): Sets up output context and prints artifact tags
2. **Local Image Detection** (lines 80-93): Identifies images that are local-only and logs special handling requirements
3. **Logging Setup** (line 95): Creates deployment log file via `deployutil.WithLogFile`
4. **Event Emission** (lines 100-101): Emits `DeployInProgress` events for monitoring
5. **Tracing** (line 102): Starts instrumentation trace "Deploy_Deploying"
6. **Image Registration** (lines 106-113): Filters and registers local images that were built by this runner
7. **Actual Deployment** (line 114): Calls `deployer.Deploy()` with artifacts and manifests
8. **Manifest Storage** (line 115): Saves `deployManifests` for cleanup, even if deployment failed
9. **Status Checking** (lines 124-138): Performs final aggregated status check if iterative mode is disabled
10. **Event Completion** (lines 118-139): Emits completion/failure events

Sources: [pkg/skaffold/runner/deploy.go:66-141]()

## Deployer Implementations

### kubectl.CLI: The Core kubectl Wrapper

The `kubectl.CLI` struct in [pkg/skaffold/deploy/kubectl/cli.go:42-49]() wraps the kubectl command-line tool and provides key deployment operations.

### kubectl.CLI Structure and Methods

```mermaid
graph TD
    subgraph "kubectl.CLI Structure"
        CLIStruct["kubectl.CLI<br/>deploy/kubectl/cli.go:42"]
        BaseCLI["*kubectl.CLI<br/>Base CLI wrapper"]
        Flags["Flags: latest.KubectlFlags"]
        ForceDeploy["forceDeploy: bool"]
        WaitForDel["waitForDeletions: config.WaitForDeletions"]
        PrevApply["previousApply: manifest.ManifestList"]
    end
    
    subgraph "Key Methods"
        Apply["Apply()<br/>line 91"]
        Delete["Delete()<br/>line 81"]
        ReadManifests["ReadManifests()<br/>line 197"]
        WaitForDeletions["WaitForDeletions()<br/>line 132"]
    end
    
    subgraph "Apply Implementation"
        ApplyEntry["Apply() entry<br/>line 91"]
        ApplyDiff["previousApply.Diff(manifests)<br/>line 98"]
        ApplyFilter["Filter updated manifests<br/>lines 98-102"]
        ApplyArgs["Build args: -f, --force, --validate<br/>lines 104-111"]
        ApplyRun["CLI.Run('apply', args)<br/>line 113"]
        ApplyStore["previousApply = manifests<br/>line 117"]
    end
    
    subgraph "WaitForDeletions Flow"
        WaitEntry["WaitForDeletions() entry<br/>line 132"]
        WaitCheck["Check waitForDeletions.Enabled<br/>line 133"]
        WaitTimeout["context.WithTimeout(Max)<br/>line 137"]
        WaitLoop["Poll loop<br/>line 143"]
        WaitGet["CLI.RunOutInput('get', -f, -ojson)<br/>line 149"]
        WaitParse["Parse getResult JSON<br/>line 161"]
        WaitFilter["Filter by DeletionTimestamp<br/>lines 166-170"]
        WaitDelay["Wait Delay<br/>line 190"]
    end
    
    CLIStruct --> BaseCLI
    CLIStruct --> Flags
    CLIStruct --> ForceDeploy
    CLIStruct --> WaitForDel
    CLIStruct --> PrevApply
    
    CLIStruct --> Apply
    CLIStruct --> Delete
    CLIStruct --> ReadManifests
    CLIStruct --> WaitForDeletions
    
    Apply --> ApplyEntry
    ApplyEntry --> ApplyDiff
    ApplyDiff --> ApplyFilter
    ApplyFilter --> ApplyArgs
    ApplyArgs --> ApplyRun
    ApplyRun --> ApplyStore
    
    WaitForDeletions --> WaitEntry
    WaitEntry --> WaitCheck
    WaitCheck --> WaitTimeout
    WaitTimeout --> WaitLoop
    WaitLoop --> WaitGet
    WaitGet --> WaitParse
    WaitParse --> WaitFilter
    WaitFilter --> WaitDelay
    WaitDelay --> WaitLoop
```

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-49](), [pkg/skaffold/deploy/kubectl/cli.go:90-120](), [pkg/skaffold/deploy/kubectl/cli.go:132-194]()

### Key kubectl.CLI Features

**Manifest Diffing** ([pkg/skaffold/deploy/kubectl/cli.go:98]()):
- Only redeploys modified or new manifests using `previousApply.Diff(manifests)`
- Reduces unnecessary kubectl operations
- Stores applied manifests in `previousApply` field for next comparison

**Force Deployment** ([pkg/skaffold/deploy/kubectl/cli.go:105-107]()):
- When `forceDeploy` is true, adds `--force --grace-period=0` flags
- Enables immediate resource replacement

**Validation Control** ([pkg/skaffold/deploy/kubectl/cli.go:109-111]()):
- Supports `--validate=false` flag via `Flags.DisableValidation`
- Allows deployment of manifests with validation warnings

**Deletion Waiting** ([pkg/skaffold/deploy/kubectl/cli.go:132-194]()):
- Waits for resources marked for deletion (with `metadata.deletionTimestamp`) to complete
- Uses polling loop with configurable `waitForDeletions.Delay` and `waitForDeletions.Max`
- Parses JSON output from `kubectl get` to detect deletion status
- Prevents deployment conflicts with terminating resources

**Manifest Reading** ([pkg/skaffold/deploy/kubectl/cli.go:197-235]()):
- Uses `kubectl create --dry-run -oyaml` to read and validate manifests
- Handles API version compatibility (1.18+)
- Attempts with and without namespace flag for flexibility

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-246]()

## DeployAndLog: Enhanced Deployment with Services

The `SkaffoldRunner.DeployAndLog` method in [pkg/skaffold/runner/deploy.go:37-64]() extends basic deployment with logging and port forwarding services.

### DeployAndLog Flow

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Deployer as deploy.Deployer
    participant Logger as log.Logger
    participant Accessor as access.Accessor

    Note over Runner: runner/deploy.go:37<br/>DeployAndLog() entry
    
    Runner->>Logger: GetLogger().SetSince(time.Now())<br/>Set log start time<br/>line 41
    
    Runner->>Runner: Deploy(ctx, out, artifacts, list)<br/>Execute deployment<br/>line 43
    
    alt Deploy failed
        Runner-->>Runner: Return error
    end
    
    Runner->>Accessor: GetAccessor().Start(ctx, out)<br/>Start port forwarding<br/>line 49
    
    Note over Runner: Log warning if port forward fails<br/>line 50
    
    Runner->>Logger: GetLogger().Start(ctx, out)<br/>Start log streaming<br/>line 54
    
    alt Tail or PortForward enabled
        Runner->>Runner: Output "Press Ctrl+C to exit"<br/>line 59
        Runner->>Runner: Wait for context cancellation<br/><-ctx.Done()<br/>line 60
    end
    
    Note over Runner: Cleanup via defer:<br/>GetLogger().Stop()<br/>GetAccessor().Stop()
```

Sources: [pkg/skaffold/runner/deploy.go:37-64]()

### Post-Deployment Services

The `DeployAndLog` method coordinates three post-deployment services:

| Service | Interface | Purpose | Start Method |
|---------|-----------|---------|--------------|
| **Logger** | `log.Logger` | Aggregates logs from deployed containers | `GetLogger().Start()` (line 54) |
| **Accessor** | `access.Accessor` | Establishes port forwarding for local access | `GetAccessor().Start()` (line 49) |
| **Status Monitor** | Reset before deployment | Clears previous status tracking | `GetStatusMonitor().Reset()` (line 67) |

Sources: [pkg/skaffold/runner/deploy.go:37-64](), [pkg/skaffold/runner/deploy.go:67]()

## Status Checking System

After deployment, Skaffold checks the status of deployed resources to verify successful deployment. The status monitor is reset before each deployment at [pkg/skaffold/runner/deploy.go:67]().

### Pod Selection for Status Checking

```mermaid
graph TD
    subgraph "validator.PodSelector"
        PodSelector["PodSelector interface<br/>diag/validator"]
        Select["Select(ctx, namespace, opts)"]
    end
    
    subgraph "Standalone Pod Selector"
        StandaloneSel["standalonePodsSelector<br/>diag/validator/pod.go:27"]
        SelectImpl["Select() implementation<br/>line 35"]
        ListPods["k.CoreV1().Pods(ns).List()<br/>line 36"]
        FilterLoop["For each pod<br/>line 41"]
        CheckOwner["metav1.GetControllerOfNoCopy()<br/>line 43"]
        FilterStandalone["Filter pods with no controller<br/>line 43-44"]
    end
    
    subgraph "Resource Abstraction"
        Resource["validator.Resource<br/>diag/validator/resource.go:28"]
        Fields["namespace, kind, name<br/>status, logs, ae"]
        NewResource["NewResource()<br/>line 56"]
        NewFromObject["NewResourceFromObject()<br/>line 67"]
    end
    
    PodSelector --> StandaloneSel
    Select --> SelectImpl
    SelectImpl --> ListPods
    ListPods --> FilterLoop
    FilterLoop --> CheckOwner
    CheckOwner --> FilterStandalone
    
    FilterStandalone --> Resource
    Resource --> Fields
    Fields --> NewResource
    Fields --> NewFromObject
```

Sources: [pkg/diag/validator/pod.go:27-48](), [pkg/diag/validator/resource.go:28-69]()

### standalonePodsSelector Implementation

The `standalonePodsSelector` in [pkg/diag/validator/pod.go:27-48]() filters pods that have no controller (no `OwnerReferences`). These are pods defined directly in manifests rather than created by Deployments, StatefulSets, etc.

**Key Logic**:
1. Lists all pods in namespace using `k.CoreV1().Pods(ns).List(ctx, opts)` (line 36)
2. Filters pods where `metav1.GetControllerOfNoCopy(&po) == nil` (line 43)
3. Returns only standalone pods without controller owner references

This ensures status checking properly monitors both controller-managed pods and standalone pods.

Sources: [pkg/diag/validator/pod.go:35-48]()

### Resource Status Representation

The `Resource` struct in [pkg/diag/validator/resource.go:28-58]() encapsulates status information for Kubernetes resources:

| Field | Type | Purpose |
|-------|------|---------|
| `namespace` | `string` | Resource namespace |
| `kind` | `string` | Resource kind (Pod, Deployment, etc.) |
| `name` | `string` | Resource name |
| `status` | `Status` | Current status enum |
| `logs` | `[]string` | Container logs |
| `ae` | `*proto.ActionableErr` | Error details with actionable suggestions |

**Methods**:
- `String()`: Returns formatted name like `"namespace:kind/name"` or `"kind/name"` for default namespace
- `StatusUpdated()`: Compares error codes to detect status changes
- `NewResourceFromObject()`: Creates Resource from Kubernetes object with metadata

Sources: [pkg/diag/validator/resource.go:28-69]()

## Decorator Pattern for Cross-Cutting Concerns

The Deployment System uses the decorator pattern to add cross-cutting functionality without modifying core deployer implementations.

### Decorator Wrapping Structure

```mermaid
graph LR
    subgraph "Decorator Creation"
        Raw["Raw Deployer<br/>(kubectl/helm/kustomize)"]
        WithTimingsCall["WithTimings()<br/>runner/timings.go:39"]
        TimingsWrapper["withTimings struct<br/>line 51"]
        WithNotifCall["WithNotification()<br/>runner/notification.go:35"]
        NotifWrapper["withNotification struct<br/>line 41"]
        Final["Final Deployer<br/>(used by Runner)"]
    end
    
    Raw --> WithTimingsCall
    WithTimingsCall --> TimingsWrapper
    TimingsWrapper --> WithNotifCall
    WithNotifCall --> NotifWrapper
    NotifWrapper --> Final
```

Sources: [pkg/skaffold/runner/timings.go:38-49](), [pkg/skaffold/runner/notification.go:34-51]()

### withTimings Decorator

The `withTimings` struct in [pkg/skaffold/runner/timings.go:51-57]() wraps a deployer to add timing measurements.

**Deploy Method Implementation** ([pkg/skaffold/runner/timings.go:98-108]()):

```
func (w withTimings) Deploy(ctx, out, builds, manifests) error {
    start := time.Now()
    output.Default.Fprintln(out, "Starting deploy...")
    
    err := w.Deployer.Deploy(ctx, out, builds, manifests)  // Call wrapped deployer
    if err != nil {
        return err
    }
    
    log.Entry(ctx).Infoln("Deploy completed in", timeutil.Humanize(time.Since(start)))
    return err
}
```

**Also wraps**:
- `Build()` (line 59)
- `Test()` (line 74)
- `Render()` (line 86)
- `Cleanup()` (line 110)
- `Prune()` (line 122)

Sources: [pkg/skaffold/runner/timings.go:51-136]()

### withNotification Decorator

The `withNotification` struct in [pkg/skaffold/runner/notification.go:41-43]() adds terminal bell notification on deployment failure.

**Deploy Method Implementation** ([pkg/skaffold/runner/notification.go:45-51]()):

```
func (w withNotification) Deploy(ctx, out, builds, manifests) error {
    err := w.Deployer.Deploy(ctx, out, builds, manifests)
    if err != nil {
        fmt.Fprint(out, terminalBell)  // "\007" ASCII bell character
    }
    return err
}
```

The decorator emits the ASCII bell character (`\007`) to trigger an audible alert in the terminal when deployment fails, providing immediate feedback to developers who may not be actively watching the terminal output.

Sources: [pkg/skaffold/runner/notification.go:29-51]()

## kubectl.CLI Base Wrapper

The base `kubectl.CLI` struct in [pkg/skaffold/kubectl/cli.go:28-36]() provides low-level kubectl command execution.

### kubectl.CLI Structure and Command Building

```mermaid
graph TD
    subgraph "kubectl.CLI Fields"
        CLIFields["kubectl.CLI<br/>kubectl/cli.go:29"]
        KubeContext["KubeContext: string"]
        KubeConfig["KubeConfig: string"]
        Namespace["Namespace: string"]
        Version["version: ClientVersion"]
    end
    
    subgraph "Command Building"
        ArgsMethod["args(command, namespace, arg...)<br/>line 127"]
        ContextFlag["Add --context<br/>if KubeContext != ''<br/>line 129"]
        NamespaceFlag["Add --namespace<br/>if namespace != ''<br/>line 132"]
        ConfigFlag["Add --kubeconfig<br/>if KubeConfig != ''<br/>line 138"]
        AppendCmd["Append command<br/>line 141"]
        AppendArgs["Append additional args<br/>line 142"]
    end
    
    subgraph "Command Execution Methods"
        Command["Command(ctx, command, arg...)<br/>line 60"]
        Run["Run(ctx, in, out, command, arg...)<br/>line 78"]
        RunOut["RunOut(ctx, command, arg...)<br/>line 102"]
        RunOutInput["RunOutInput(ctx, in, command, arg...)<br/>line 108"]
        CommandWithStrictCancel["CommandWithStrictCancellation()<br/>line 115"]
        Kustomize["Kustomize(ctx, args)<br/>line 121"]
    end
    
    CLIFields --> KubeContext
    CLIFields --> KubeConfig
    CLIFields --> Namespace
    CLIFields --> Version
    
    ArgsMethod --> ContextFlag
    ContextFlag --> NamespaceFlag
    NamespaceFlag --> ConfigFlag
    ConfigFlag --> AppendCmd
    AppendCmd --> AppendArgs
    
    CLIFields --> Command
    CLIFields --> Run
    CLIFields --> RunOut
    CLIFields --> RunOutInput
    CLIFields --> CommandWithStrictCancel
    CLIFields --> Kustomize
    
    Command --> ArgsMethod
    Run --> ArgsMethod
    RunOut --> ArgsMethod
    RunOutInput --> ArgsMethod
```

Sources: [pkg/skaffold/kubectl/cli.go:28-152]()

### kubectl.CLI Execution Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `Command()` | `(ctx, command, arg...) *exec.Cmd` | Creates raw exec.Cmd for kubectl |
| `Run()` | `(ctx, in, out, command, arg...) error` | Executes kubectl with stdin/stdout |
| `RunOut()` | `(ctx, command, arg...) ([]byte, error)` | Executes kubectl and captures output |
| `RunOutInput()` | `(ctx, in, command, arg...) ([]byte, error)` | Executes with stdin and captures output |
| `CommandWithStrictCancellation()` | `(ctx, command, arg...) *Cmd` | Windows-compatible strict cancellation |
| `Kustomize()` | `(ctx, args) ([]byte, error)` | Executes `kubectl kustomize` |

All methods use the `args()` helper ([pkg/skaffold/kubectl/cli.go:127-144]()) to consistently add `--context`, `--namespace`, and `--kubeconfig` flags before the command and arguments.

Sources: [pkg/skaffold/kubectl/cli.go:60-123]()

## Deployment Configuration

The Deployment System is configured through the Skaffold configuration file with deployer-specific options:

| Deployer Type | Configuration Section | Key Configuration Fields |
|---------------|----------------------|--------------------------|
| kubectl | `deploy.kubectl` | `flags.global`, `flags.apply`, `flags.delete`, `manifests`, `remoteManifests` |
| helm | `deploy.helm` | `releases[]`, `flags`, `repo` |
| kustomize | `deploy.kustomize` | `paths[]`, `flags`, `buildArgs` |

The `kubectl.CLI` struct stores deployment-specific flags in the `Flags` field of type `latest.KubectlFlags`, and configuration options like `forceDeploy` and `waitForDeletions` control deployment behavior.

Sources: [pkg/skaffold/deploy/kubectl/cli.go:42-78](), [pkg/skaffold/kubectl/cli.go:28-57]()

## Integration with Other Systems

The Deployment System integrates with several other Skaffold systems:

- **Build System**: Receives built artifacts to deploy
- **Render System**: Receives rendered manifests to apply
- **Status System**: Verifies the health of deployed resources
- **Event System**: Reports deployment progress and results
- **Logging System**: Captures and presents deployment logs

## Conclusion

The Deployment System provides a flexible and extensible framework for deploying applications to Kubernetes. Its modular design with the Deployer interface, multiple implementations, and decorator pattern allows for a wide range of deployment scenarios while maintaining a consistent user experience.

For more details on specific deployers, see the [Deployers](#4.1) page. For information on how status checking works, see the [Status Checking](#4.2) page.

---

# Page: Deployer Interface and Implementations

# Deployer Interface and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/skaffold/deploy/deploy.go](pkg/skaffold/deploy/deploy.go)
- [pkg/skaffold/deploy/kubectl/cli.go](pkg/skaffold/deploy/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli.go](pkg/skaffold/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli_test.go](pkg/skaffold/kubectl/cli_test.go)
- [pkg/skaffold/runner/notification.go](pkg/skaffold/runner/notification.go)
- [pkg/skaffold/runner/timings.go](pkg/skaffold/runner/timings.go)
- [pkg/skaffold/runner/timings_test.go](pkg/skaffold/runner/timings_test.go)

</details>



## Purpose and Scope

This document describes the `Deployer` interface and its concrete implementations in Skaffold's deployment system. The Deployer is responsible for taking built container images and deploying them to a Kubernetes cluster using one of three supported strategies: kubectl (raw YAML manifests), Helm (packaged charts), or Kustomize (overlay-based configuration).

For information about the deployment workflow and status monitoring, see [Status Checking and Monitoring](#4.3). For details about kubectl-specific deployment operations, see [kubectl Deployer](#4.2).

**Sources:** [pkg/skaffold/deploy/deploy.go:1-70]()

---

## Core Deployer Interface

The `Deployer` interface defines the contract that all deployment implementations must satisfy. It serves as the central abstraction in Skaffold's deployment system, enabling pluggable deployment strategies while maintaining a consistent API.

### Interface Definition

```mermaid
classDiagram
    class Deployer {
        <<interface>>
        +Deploy(ctx, out, builds, manifests) error
        +Dependencies() ([]string, error)
        +Cleanup(ctx, out, dryRun, manifests) error
        +GetDebugger() debug.Debugger
        +GetLogger() log.Logger
        +GetAccessor() access.Accessor
        +GetSyncer() sync.Syncer
        +TrackBuildArtifacts(builds, deployedImages)
        +RegisterLocalImages([]graph.Artifact)
        +GetStatusMonitor() status.Monitor
        +ConfigName() string
    }
    
    class KubectlDeployer {
        +CLI kubectl.CLI
        +configFile string
        +labels map[string]string
    }
    
    class HelmDeployer {
        +namespace string
        +kubeContext string
        +releases []HelmRelease
    }
    
    class KustomizeDeployer {
        +buildArgs []string
        +defaultNamespace string
    }
    
    Deployer <|.. KubectlDeployer
    Deployer <|.. HelmDeployer
    Deployer <|.. KustomizeDeployer
```

**Sources:** [pkg/skaffold/deploy/deploy.go:34-69]()

### Method Responsibilities

| Method | Purpose | Returns |
|--------|---------|---------|
| `Deploy` | Deploy built artifacts to the cluster using rendered manifests | Error on deployment failure |
| `Dependencies` | Return file paths that trigger redeployment when changed | List of file dependencies, error |
| `Cleanup` | Delete deployed resources from the cluster | Error on cleanup failure |
| `GetDebugger` | Provide debugging capabilities for deployed containers | `debug.Debugger` implementation |
| `GetLogger` | Provide log aggregation from deployed pods | `log.Logger` implementation |
| `GetAccessor` | Provide access control (port forwarding, etc.) | `access.Accessor` implementation |
| `GetSyncer` | Provide file synchronization for hot reloading | `sync.Syncer` implementation |
| `TrackBuildArtifacts` | Register build artifacts for tracking | None |
| `RegisterLocalImages` | Track images that need local cluster loading | None |
| `GetStatusMonitor` | Provide deployment status monitoring | `status.Monitor` implementation |
| `ConfigName` | Return unique config file identifier | Config name string |

The interface design demonstrates separation of concerns: core deployment operations (`Deploy`, `Cleanup`, `Dependencies`) are distinct from support systems (`GetDebugger`, `GetLogger`, `GetAccessor`, `GetSyncer`, `GetStatusMonitor`).

**Sources:** [pkg/skaffold/deploy/deploy.go:34-69]()

---

## Deployer Implementation Overview

Skaffold provides three concrete deployer implementations, each supporting a different Kubernetes deployment workflow. The choice of deployer is determined by the `skaffold.yaml` configuration.

### Deployer Selection Architecture

```mermaid
graph TB
    SkaffoldConfig["SkaffoldConfig<br/>parsed from skaffold.yaml"]
    
    DeployerFactory["Deployer Factory<br/>NewDeployer()"]
    
    ConfigCheck{Deploy Config<br/>Type?}
    
    KubectlConfig["kubectl:<br/>- manifests: []string<br/>- flags: KubectlFlags"]
    HelmConfig["helm:<br/>- releases: []HelmRelease<br/>- flags: HelmFlags"]
    KustomizeConfig["kustomize:<br/>- paths: []string<br/>- buildArgs: []string"]
    
    KubectlDeployer["kubectl.Deployer<br/>Raw YAML manifests"]
    HelmDeployer["helm.Deployer<br/>Helm charts"]
    KustomizeDeployer["kustomize.Deployer<br/>Kustomize overlays"]
    
    RunContext["runcontext.RunContext<br/>with Deployer instance"]
    
    SkaffoldConfig --> DeployerFactory
    DeployerFactory --> ConfigCheck
    
    ConfigCheck -->|kubectl| KubectlConfig
    ConfigCheck -->|helm| HelmConfig
    ConfigCheck -->|kustomize| KustomizeConfig
    
    KubectlConfig --> KubectlDeployer
    HelmConfig --> HelmDeployer
    KustomizeConfig --> KustomizeDeployer
    
    KubectlDeployer --> RunContext
    HelmDeployer --> RunContext
    KustomizeDeployer --> RunContext
```

### Implementation Comparison

| Feature | kubectl Deployer | Helm Deployer | Kustomize Deployer |
|---------|------------------|---------------|-------------------|
| **Config Source** | Raw YAML files | Helm charts with values | Kustomize overlays |
| **Templating** | None (static YAML) | Go templates | Patch-based overlays |
| **Dependency Management** | None | Chart dependencies | Base + overlays |
| **Release Management** | None | Helm releases | None |
| **Rollback Support** | Manual | Built-in (`helm rollback`) | Manual |
| **State Management** | None | Helm secrets/configmaps | None |
| **Typical Use Case** | Simple deployments | Complex applications | Environment-specific configs |

**Sources:** [pkg/skaffold/deploy/deploy.go:34-69]()

---

## kubectl CLI Wrapper

All kubectl-based operations (used by both kubectl and Kustomize deployers) are performed through the `kubectl.CLI` wrapper, which provides a consistent interface for executing kubectl commands with proper context, namespace, and kubeconfig configuration.

### CLI Structure

The `kubectl.CLI` struct and its deployer-specific extension `deploy/kubectl.CLI` form a two-layer architecture:

```mermaid
classDiagram
    class BaseCLI {
        +KubeContext string
        +KubeConfig string
        +Namespace string
        -version ClientVersion
        -versionOnce sync.Once
        +Command(ctx, command, args) *exec.Cmd
        +Run(ctx, in, out, command, args) error
        +RunOut(ctx, command, args) ([]byte, error)
        +RunOutInput(ctx, in, command, args) ([]byte, error)
    }
    
    class DeployCLI {
        +CLI *kubectl.CLI
        +Flags latest.KubectlFlags
        +forceDeploy bool
        +waitForDeletions config.WaitForDeletions
        +previousApply manifest.ManifestList
        +Apply(ctx, out, manifests) error
        +Delete(ctx, out, manifests) error
        +WaitForDeletions(ctx, out, manifests) error
        +ReadManifests(ctx, manifests) (ManifestList, error)
    }
    
    class Config {
        <<interface>>
        +GetKubeContext() string
        +GetKubeConfig() string
        +GetKubeNamespace() string
        +ForceDeploy() bool
        +WaitForDeletions() WaitForDeletions
    }
    
    DeployCLI o-- BaseCLI
    DeployCLI ..> Config
    BaseCLI ..> Config
```

**Sources:** [pkg/skaffold/kubectl/cli.go:28-151](), [pkg/skaffold/deploy/kubectl/cli.go:41-78]()

### Command Construction

The CLI uses a consistent pattern for building kubectl commands with proper flags:

```mermaid
sequenceDiagram
    participant Client as "CLI Client"
    participant CLI as "kubectl.CLI"
    participant ArgsBuilder as "args() method"
    participant Exec as "exec.Command"
    
    Client->>CLI: RunOut(ctx, "get", "pods")
    CLI->>ArgsBuilder: args("get", nil, "pods")
    
    ArgsBuilder->>ArgsBuilder: Add --context if KubeContext != ""
    ArgsBuilder->>ArgsBuilder: Add --namespace if Namespace != ""
    ArgsBuilder->>ArgsBuilder: Add --kubeconfig if KubeConfig != ""
    ArgsBuilder->>ArgsBuilder: Add command + args
    
    ArgsBuilder-->>CLI: ["--context", "ctx", "--namespace", "ns", "get", "pods"]
    CLI->>Exec: exec.CommandContext("kubectl", args...)
    Exec-->>CLI: *exec.Cmd
    CLI->>CLI: Execute command
    CLI-->>Client: Output bytes, error
```

The `args()` method [pkg/skaffold/kubectl/cli.go:127-144]() constructs command arguments in a consistent order:
1. Global flags (`--context`, `--namespace`, `--kubeconfig`)
2. Command name (e.g., `apply`, `delete`, `get`)
3. Command-specific flags and arguments

**Sources:** [pkg/skaffold/kubectl/cli.go:59-151]()

### Deploy-Specific Operations

The deployer extension adds deployment-specific operations:

#### Apply Operation

```mermaid
graph TB
    ApplyStart["Apply(ctx, out, manifests)"]
    
    DiffCheck["previousApply.Diff(manifests)<br/>Calculate changed manifests"]
    
    EmptyCheck{Updated<br/>manifests == 0?}
    
    ReturnEarly["Return nil<br/>(no changes)"]
    
    BuildArgs["Build args:<br/>- Base: -f -<br/>- Force: --force --grace-period=0<br/>- Validation: --validate=false"]
    
    RunKubectl["Run(ctx, manifests, out, 'apply', args)"]
    
    SaveState["previousApply = manifests"]
    
    ReturnResult["Return error or nil"]
    
    ApplyStart --> DiffCheck
    DiffCheck --> EmptyCheck
    EmptyCheck -->|Yes| ReturnEarly
    EmptyCheck -->|No| BuildArgs
    BuildArgs --> RunKubectl
    RunKubectl --> SaveState
    SaveState --> ReturnResult
```

The `Apply` method [pkg/skaffold/deploy/kubectl/cli.go:91-120]() implements an optimization by only deploying manifests that have changed since the previous apply operation. This reduces kubectl overhead and cluster load during development loops.

**Sources:** [pkg/skaffold/deploy/kubectl/cli.go:91-120]()

#### Delete Operation

The `Delete` method [pkg/skaffold/deploy/kubectl/cli.go:81-88]() executes `kubectl delete` with flags:
- `--ignore-not-found=true`: Don't error if resource doesn't exist
- `--wait=false`: Don't block waiting for deletion to complete
- `-f -`: Read manifests from stdin

**Sources:** [pkg/skaffold/deploy/kubectl/cli.go:81-88]()

#### Wait for Deletions

The `WaitForDeletions` method [pkg/skaffold/deploy/kubectl/cli.go:132-194]() implements a polling loop that waits for resources marked for deletion to complete their deletion before proceeding with deployment:

```mermaid
sequenceDiagram
    participant Deploy as "Deployment Flow"
    participant Wait as "WaitForDeletions"
    participant Kubectl as "kubectl get"
    participant Parse as "JSON Parser"
    
    Deploy->>Wait: WaitForDeletions(ctx, manifests)
    Wait->>Wait: Check if enabled
    
    loop Until all deleted or timeout
        Wait->>Kubectl: get -f - --ignore-not-found -ojson
        Kubectl-->>Wait: JSON response
        
        Wait->>Parse: json.Unmarshal(buf, &result)
        Parse-->>Wait: getResult struct
        
        Wait->>Wait: Filter items with deletionTimestamp
        
        alt Resources still deleting
            Wait->>Wait: Log/print status
            Wait->>Wait: Sleep for delay period
        else All deleted
            Wait-->>Deploy: nil (success)
        end
    end
    
    alt Timeout reached
        Wait-->>Deploy: Error: failed to complete deletion
    end
```

This mechanism prevents the "already exists" errors that can occur when redeploying resources that haven't finished deleting.

**Sources:** [pkg/skaffold/deploy/kubectl/cli.go:132-194]()

#### Read Manifests

The `ReadManifests` method [pkg/skaffold/deploy/kubectl/cli.go:197-235]() uses `kubectl create --dry-run` to read and validate manifest files without actually creating resources. This serves two purposes:
1. Validate manifest syntax and schema
2. Normalize manifests to YAML format for further processing

**Sources:** [pkg/skaffold/deploy/kubectl/cli.go:197-235]()

---

## Deployer Wrapper Pattern

Skaffold uses the decorator pattern to add cross-cutting concerns to deployers without modifying their core implementations. This enables composable functionality like timing instrumentation and notification handling.

### Wrapper Architecture

```mermaid
graph TB
    BaseDeployer["Base Deployer<br/>(kubectl/Helm/Kustomize)"]
    
    WithTimings["withTimings wrapper<br/>Logs phase durations"]
    
    WithNotification["withNotification wrapper<br/>Terminal bell on errors"]
    
    RunContext["RunContext.Deployer<br/>Used by Runner"]
    
    BaseDeployer --> WithTimings
    WithTimings --> WithNotification
    WithNotification --> RunContext
    
    style WithTimings fill:#f9f9f9
    style WithNotification fill:#f9f9f9
```

### Timing Wrapper Implementation

The `withTimings` wrapper [pkg/skaffold/runner/timings.go:51-57]() decorates all major pipeline operations:

```mermaid
classDiagram
    class withTimings {
        +Builder build.Builder
        +Tester test.Tester
        +Renderer renderer.Renderer
        +Deployer deploy.Deployer
        +cacheArtifacts bool
        +Deploy(ctx, out, builds, manifests) error
        +Cleanup(ctx, out, dryRun, manifests) error
    }
    
    class Deployer {
        <<interface>>
        +Deploy(ctx, out, builds, manifests) error
        +Cleanup(ctx, out, dryRun, manifests) error
    }
    
    withTimings ..|> Deployer : implements
    withTimings o-- Deployer : wraps
```

The `Deploy` method [pkg/skaffold/runner/timings.go:98-108]() wraps the underlying deployer's Deploy call:

1. Record start time
2. Print "Starting deploy..." to output
3. Call wrapped deployer's Deploy method
4. Calculate duration
5. Log "Deploy completed in X" to info log
6. Return error (if any)

This pattern maintains the same interface while adding timing telemetry.

**Sources:** [pkg/skaffold/runner/timings.go:38-137]()

### Notification Wrapper Implementation

The `withNotification` wrapper [pkg/skaffold/runner/notification.go:35-43]() provides user feedback on deployment errors:

```mermaid
sequenceDiagram
    participant Runner as "SkaffoldRunner"
    participant Wrapper as "withNotification"
    participant Base as "Base Deployer"
    participant Terminal as "Terminal"
    
    Runner->>Wrapper: Deploy(ctx, out, builds, manifests)
    Wrapper->>Base: Deploy(ctx, out, builds, manifests)
    
    alt Deployment succeeds
        Base-->>Wrapper: nil
        Wrapper-->>Runner: nil
    else Deployment fails
        Base-->>Wrapper: error
        Wrapper->>Terminal: fmt.Fprint(out, "\007")
        Note over Terminal: Terminal beep (ASCII bell)
        Wrapper-->>Runner: error
    end
```

The wrapper emits a terminal bell character (`\007`) [pkg/skaffold/runner/notification.go:31]() when deployment fails, providing audio feedback during long-running dev loops.

**Sources:** [pkg/skaffold/runner/notification.go:29-52]()

---

## Integration with Support Systems

The Deployer interface provides access to multiple support systems through dedicated getter methods. This design allows deployer implementations to provide customized behavior for each subsystem while maintaining interface compatibility.

### Support System Architecture

```mermaid
graph TB
    Deployer["deploy.Deployer<br/>interface"]
    
    Debugger["GetDebugger()<br/>debug.Debugger"]
    Logger["GetLogger()<br/>log.Logger"]
    Accessor["GetAccessor()<br/>access.Accessor"]
    Syncer["GetSyncer()<br/>sync.Syncer"]
    Monitor["GetStatusMonitor()<br/>status.Monitor"]
    
    DebugImpl["Runtime-specific<br/>debug support"]
    LogImpl["Pod log<br/>aggregation"]
    AccessImpl["Port forwarding<br/>service access"]
    SyncImpl["File sync<br/>hot reload"]
    MonitorImpl["Resource status<br/>health checks"]
    
    Deployer --> Debugger
    Deployer --> Logger
    Deployer --> Accessor
    Deployer --> Syncer
    Deployer --> Monitor
    
    Debugger --> DebugImpl
    Logger --> LogImpl
    Accessor --> AccessImpl
    Syncer --> SyncImpl
    Monitor --> MonitorImpl
```

### Support System Responsibilities

| System | Interface | Purpose | Primary Use Case |
|--------|-----------|---------|------------------|
| **Debugger** | `debug.Debugger` | Inject debuggers into containers | Attach IDE debuggers to running pods |
| **Logger** | `log.Logger` | Aggregate logs from pods | Stream container logs to console |
| **Accessor** | `access.Accessor` | Provide service access | Port forwarding for local development |
| **Syncer** | `sync.Syncer` | Hot-reload file changes | Sync code changes without rebuild |
| **Monitor** | `status.Monitor` | Track deployment health | Wait for deployments to become ready |

Each getter method returns an implementation that understands the deployer's manifest structure and resource organization. For example, the kubectl deployer's status monitor can parse deployed YAML to extract resource references, while the Helm deployer's monitor understands Helm release status.

**Sources:** [pkg/skaffold/deploy/deploy.go:46-65]()

### Artifact Tracking

The Deployer interface includes two methods for artifact lifecycle management:

#### TrackBuildArtifacts

The `TrackBuildArtifacts` method [pkg/skaffold/deploy/deploy.go:59]() registers build artifacts with the deployer:
- `builds []graph.Artifact`: Artifacts built in current iteration
- `deployedImages []graph.Artifact`: Images currently deployed

This enables the deployer to understand which images correspond to which deployments, supporting features like selective redeployment and image substitution.

#### RegisterLocalImages

The `RegisterLocalImages` method [pkg/skaffold/deploy/deploy.go:62]() tracks images that exist only in local Docker daemons and need to be loaded into the target cluster (e.g., kind, minikube).

**Sources:** [pkg/skaffold/deploy/deploy.go:59-62]()

---

## Configuration Interface

Deployer implementations receive configuration through the `Config` interface, which aggregates multiple configuration sources:

```mermaid
classDiagram
    class Config {
        <<interface>>
        +GetKubeContext() string
        +GetKubeConfig() string
        +GetKubeNamespace() string
        +ForceDeploy() bool
        +WaitForDeletions() WaitForDeletions
        +Mode() config.RunMode
        +HydratedManifests() []string
        +DefaultPipeline() latest.Pipeline
        +Tail() bool
        +IsMultiCluster() bool
        +PipelineForImage(imageName) (Pipeline, bool)
        +JSONParseConfig() JSONParseConfig
        +EnablePlatformNodeAffinityInRenderedManifests() bool
        +EnableGKEARMNodeTolerationInRenderedManifests() bool
    }
    
    class kubectlConfig {
        <<interface>>
        +Config
        +kubectl.Config
        +kstatus.Config
        +kloader.Config
        +portforward.Config
        +deploy.Config
    }
    
    Config <|-- kubectlConfig
```

The `Config` interface [pkg/skaffold/deploy/kubectl/cli.go:51-69]() demonstrates interface composition, combining:
- Kubernetes client configuration (`kubectl.Config`)
- Status monitoring configuration (`kstatus.Config`)
- Image loading configuration (`kloader.Config`)
- Port forwarding configuration (`portforward.Config`)
- Deploy-specific configuration (`deploy.Config`)

This composition allows deployers to access all configuration they need through a single interface while maintaining type safety.

**Sources:** [pkg/skaffold/deploy/kubectl/cli.go:51-69](), [pkg/skaffold/kubectl/cli.go:38-42]()

---

# Page: kubectl Deployer

# kubectl Deployer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/skaffold/deploy/deploy.go](pkg/skaffold/deploy/deploy.go)
- [pkg/skaffold/deploy/kubectl/cli.go](pkg/skaffold/deploy/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli.go](pkg/skaffold/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli_test.go](pkg/skaffold/kubectl/cli_test.go)
- [pkg/skaffold/runner/notification.go](pkg/skaffold/runner/notification.go)
- [pkg/skaffold/runner/timings.go](pkg/skaffold/runner/timings.go)
- [pkg/skaffold/runner/timings_test.go](pkg/skaffold/runner/timings_test.go)

</details>



## Purpose and Scope

The kubectl deployer is one of three deployment implementations in Skaffold (alongside Helm and Kustomize) that deploys Kubernetes resources by directly invoking the `kubectl` command-line tool. It applies raw YAML manifests to a cluster using `kubectl apply` and includes optimizations such as manifest diffing to avoid unnecessary redeployments and deletion waiting to prevent resource conflicts.

This document covers the kubectl deployer's implementation, including its CLI wrapper, deployment operations, and manifest handling. For information about the general Deployer interface and other deployment strategies, see [Deployer Interface and Implementations](#4.1). For details on how deployment status is monitored after apply operations, see [Status Checking and Monitoring](#4.3).

## kubectl Deployer Architecture

The kubectl deployer is implemented through the `CLI` struct in the `kubectl` package, which wraps the base kubectl CLI with deployment-specific functionality.

```mermaid
graph TB
    subgraph "Deployment System"
        Deployer["deploy.Deployer<br/>Interface"]
        KubectlDeploy["kubectl.CLI<br/>pkg/skaffold/deploy/kubectl"]
        HelmDeploy["Helm Deployer"]
        KustomizeDeploy["Kustomize Deployer"]
    end
    
    subgraph "kubectl Deployer Components"
        KubectlDeploy --> BaseCLI["kubectl.CLI<br/>pkg/skaffold/kubectl"]
        KubectlDeploy --> Flags["latest.KubectlFlags<br/>Global, Apply, Delete"]
        KubectlDeploy --> State["Deployment State<br/>forceDeploy, waitForDeletions<br/>previousApply"]
    end
    
    subgraph "kubectl CLI Operations"
        BaseCLI --> Command["Command()<br/>Build exec.Cmd"]
        BaseCLI --> Run["Run()<br/>Execute with I/O"]
        BaseCLI --> RunOut["RunOut()<br/>Capture output"]
        BaseCLI --> Context["Context Management<br/>KubeContext, KubeConfig<br/>Namespace"]
    end
    
    subgraph "Deployment Operations"
        KubectlDeploy --> Apply["Apply()<br/>kubectl apply"]
        KubectlDeploy --> Delete["Delete()<br/>kubectl delete"]
        KubectlDeploy --> ReadManifests["ReadManifests()<br/>kubectl create --dry-run"]
        KubectlDeploy --> WaitForDeletions["WaitForDeletions()<br/>Deletion polling"]
    end
    
    subgraph "External Dependencies"
        KubectlBin["kubectl binary"]
        K8sCluster["Kubernetes Cluster"]
    end
    
    Deployer --> KubectlDeploy
    Deployer --> HelmDeploy
    Deployer --> KustomizeDeploy
    
    Command --> KubectlBin
    Run --> KubectlBin
    RunOut --> KubectlBin
    
    KubectlBin --> K8sCluster
```

Sources: [pkg/skaffold/deploy/kubectl/cli.go:41-78](), [pkg/skaffold/kubectl/cli.go:28-57](), [pkg/skaffold/deploy/deploy.go:34-69]()

## CLI Structure

The kubectl deployer's main data structure is the `CLI` struct, which embeds the base kubectl CLI and adds deployment-specific state.

```mermaid
classDiagram
    class CLI {
        +*kubectl.CLI
        +Flags latest.KubectlFlags
        -forceDeploy bool
        -waitForDeletions config.WaitForDeletions
        -previousApply manifest.ManifestList
        +Apply(ctx, out, manifests) error
        +Delete(ctx, out, manifests) error
        +ReadManifests(ctx, manifests) ManifestList
        +WaitForDeletions(ctx, out, manifests) error
        -args(commandFlags, additionalArgs) []string
    }
    
    class KubectlCLI {
        +KubeContext string
        +KubeConfig string
        +Namespace string
        -version ClientVersion
        +Command(ctx, command, args) *exec.Cmd
        +Run(ctx, in, out, command, args) error
        +RunOut(ctx, command, args) []byte
        +RunOutInput(ctx, in, command, args) []byte
    }
    
    class KubectlFlags {
        +Global []string
        +Apply []string
        +Delete []string
        +DisableValidation bool
    }
    
    class WaitForDeletions {
        +Enabled bool
        +Max time.Duration
        +Delay time.Duration
    }
    
    CLI --> KubectlCLI : embeds
    CLI --> KubectlFlags : has
    CLI --> WaitForDeletions : has
```

**Key Fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `*kubectl.CLI` | Embedded | Base kubectl CLI with context, config, and namespace management |
| `Flags` | `latest.KubectlFlags` | Global, apply, and delete flags to pass to kubectl commands |
| `forceDeploy` | `bool` | When true, adds `--force --grace-period=0` to apply operations |
| `waitForDeletions` | `config.WaitForDeletions` | Configuration for waiting on resource deletion completion |
| `previousApply` | `manifest.ManifestList` | Previously applied manifests for diff-based optimization |

Sources: [pkg/skaffold/deploy/kubectl/cli.go:41-49](), [pkg/skaffold/kubectl/cli.go:28-36]()

## Constructor and Configuration

The `NewCLI` function constructs a kubectl deployer instance from configuration:

```mermaid
sequenceDiagram
    participant Config as Config Interface
    participant NewCLI as NewCLI()
    participant BaseCLI as kubectl.NewCLI()
    participant CLI as kubectl.CLI
    
    Config->>NewCLI: cfg, flags, defaultNamespace
    NewCLI->>BaseCLI: cfg, defaultNamespace
    BaseCLI-->>NewCLI: *kubectl.CLI
    NewCLI->>NewCLI: Extract cfg.ForceDeploy()
    NewCLI->>NewCLI: Extract cfg.WaitForDeletions()
    NewCLI-->>Config: CLI instance
```

The `Config` interface aggregates multiple configuration concerns:

| Interface Method | Purpose |
|-----------------|---------|
| `kubectl.Config` | KubeContext, KubeConfig, Namespace |
| `kstatus.Config` | Status checking configuration |
| `kloader.Config` | Image loading configuration |
| `portforward.Config` | Port forwarding settings |
| `deploy.Config` | General deployment config |
| `ForceDeploy()` | Whether to force redeployment |
| `WaitForDeletions()` | Deletion waiting configuration |
| `GetNamespace()` | Target namespace |

Sources: [pkg/skaffold/deploy/kubectl/cli.go:51-78]()

## Apply Operation with Manifest Diffing

The `Apply` method implements an optimization where only modified or new manifests are redeployed, avoiding unnecessary cluster operations.

```mermaid
sequenceDiagram
    participant Caller
    participant Apply as Apply()
    participant Diff as previousApply.Diff()
    participant Run as CLI.Run()
    participant Kubectl as kubectl apply
    
    Caller->>Apply: ctx, out, manifests
    Apply->>Apply: Start instrumentation trace
    Apply->>Diff: manifests
    Diff-->>Apply: updated ManifestList
    Apply->>Apply: Log: X manifests, Y updated
    
    alt len(updated) == 0
        Apply-->>Caller: nil (no-op)
    else
        Apply->>Apply: Build args: ["-f", "-"]
        
        alt forceDeploy == true
            Apply->>Apply: Add --force --grace-period=0
        end
        
        alt DisableValidation == true
            Apply->>Apply: Add --validate=false
        end
        
        Apply->>Run: ctx, updated.Reader(), "apply", args
        Run->>Kubectl: Execute kubectl apply
        Kubectl-->>Run: result
        Run-->>Apply: error or nil
        
        alt error != nil
            Apply->>Apply: End trace with error
            Apply-->>Caller: userErr(error)
        else
            Apply->>Apply: previousApply = manifests
            Apply->>Apply: End trace
            Apply-->>Caller: nil
        end
    end
```

**Key Implementation Details:**

1. **Manifest Diffing**: [pkg/skaffold/deploy/kubectl/cli.go:98]() computes the difference between current manifests and `previousApply`, returning only changed resources
2. **No-op Optimization**: [pkg/skaffold/deploy/kubectl/cli.go:100-102]() skips the apply entirely if no manifests changed
3. **Force Deploy**: [pkg/skaffold/deploy/kubectl/cli.go:105-107]() adds `--force --grace-period=0` flags when configured
4. **Validation**: [pkg/skaffold/deploy/kubectl/cli.go:109-111]() can disable validation with `--validate=false`
5. **Stdin Input**: [pkg/skaffold/deploy/kubectl/cli.go:113]() passes manifests via stdin using `updated.Reader()` with `-f -`
6. **State Update**: [pkg/skaffold/deploy/kubectl/cli.go:117]() updates `previousApply` only on success
7. **Instrumentation**: [pkg/skaffold/deploy/kubectl/cli.go:92-95]() traces the operation with "AppliedBy: kubectl" metadata

Sources: [pkg/skaffold/deploy/kubectl/cli.go:90-120]()

## Delete Operation

The `Delete` method removes resources from the cluster using `kubectl delete`:

```mermaid
graph LR
    Input["manifest.ManifestList"] --> BuildArgs["Build args:<br/>Global + Delete flags<br/>+ --ignore-not-found=true<br/>+ --wait=false<br/>+ -f -"]
    BuildArgs --> Run["CLI.Run(ctx, manifests.Reader(),<br/>out, 'delete', args)"]
    Run --> Kubectl["kubectl delete"]
    Kubectl --> Result{Success?}
    Result -->|Yes| Return["return nil"]
    Result -->|No| Error["return CleanupErr"]
```

**Implementation Notes:**

- **Non-blocking**: [pkg/skaffold/deploy/kubectl/cli.go:82]() uses `--wait=false` to avoid blocking on resource finalization
- **Ignore Missing**: [pkg/skaffold/deploy/kubectl/cli.go:82]() uses `--ignore-not-found=true` to prevent errors if resources don't exist
- **Error Wrapping**: [pkg/skaffold/deploy/kubectl/cli.go:84]() wraps errors with `deployerr.CleanupErr` for proper error classification

Sources: [pkg/skaffold/deploy/kubectl/cli.go:80-88]()

## ReadManifests Operation

The `ReadManifests` method validates and normalizes manifests by running `kubectl create --dry-run`, which processes the manifests through the API server without creating resources.

```mermaid
graph TB
    Input["[]string manifest paths"] --> BuildList["Build -f args for each path"]
    BuildList --> CheckVersion["Check kubectl version"]
    CheckVersion --> DryRun{">= 1.18?"}
    DryRun -->|Yes| DryRunClient["--dry-run=client"]
    DryRun -->|No| DryRunServer["--dry-run"]
    
    DryRunClient --> BuildArgs["args = Global + [dry-run, -oyaml] + list"]
    DryRunServer --> BuildArgs
    
    BuildArgs --> AddValidation{DisableValidation?}
    AddValidation -->|Yes| AddValidateFlag["Add --validate=false"]
    AddValidation -->|No| CheckNamespace
    AddValidateFlag --> CheckNamespace
    
    CheckNamespace["Parse namespace from Apply flags"] --> TryWithNS{Has namespace?}
    TryWithNS -->|Yes| AddNS["Add -n namespace"]
    TryWithNS -->|No| FirstAttempt["kubectl create args"]
    AddNS --> FirstAttempt
    
    FirstAttempt --> RunFirst["CLI.RunOut(ctx, 'create', args)"]
    RunFirst --> FirstResult{Success?}
    FirstResult -->|Yes| Parse["Parse YAML output"]
    FirstResult -->|No| RetryWithoutNS["CLI.RunOutWithoutNamespace()"]
    
    RetryWithoutNS --> SecondResult{Success?}
    SecondResult -->|Yes| Parse
    SecondResult -->|No| Error["return readManifestErr"]
    
    Parse --> Return["return ManifestList"]
```

**Version Handling:**

The dry-run flag format changed in kubectl 1.18:
- **< 1.18**: `--dry-run` (server-side dry run)
- **>= 1.18**: `--dry-run=client` (client-side dry run, preferred)

[pkg/skaffold/deploy/kubectl/cli.go:203-210]() detects the kubectl version and uses the appropriate flag.

**Namespace Fallback:**

If the first attempt fails, the method retries without the namespace flag [pkg/skaffold/deploy/kubectl/cli.go:224-228](). This handles cases where cluster-scoped resources don't accept namespace arguments.

Sources: [pkg/skaffold/deploy/kubectl/cli.go:196-235]()

## WaitForDeletions Operation

The `WaitForDeletions` method polls the cluster to wait for resources marked for deletion to complete their deletion process before proceeding with deployment. This prevents conflicts when redeploying resources with the same names.

```mermaid
graph TB
    Start["WaitForDeletions(ctx, out, manifests)"] --> Enabled{waitForDeletions<br/>.Enabled?}
    Enabled -->|No| ReturnNil["return nil"]
    Enabled -->|Yes| CreateTimeout["ctx with timeout = waitForDeletions.Max"]
    
    CreateTimeout --> Loop["Polling Loop"]
    
    Loop --> CtxCheck{ctx.Done()?}
    CtxCheck -->|Yes| TimeoutErr["return waitForDeletionErr:<br/>N resources failed to delete"]
    
    CtxCheck -->|No| GetResources["kubectl get -f - --ignore-not-found -ojson"]
    GetResources --> GotOutput{len(output) == 0?}
    GotOutput -->|Yes| Success["return nil<br/>(all deleted)"]
    
    GotOutput -->|No| ParseJSON["json.Unmarshal to getResult"]
    ParseJSON --> FindMarked["Find items with<br/>metadata.deletionTimestamp"]
    FindMarked --> CheckMarked{len(marked) == 0?}
    CheckMarked -->|Yes| Success
    
    CheckMarked -->|No| Changed{list != previousList?}
    Changed -->|Yes| LogOutput["fmt.Fprintf: N resources<br/>marked for deletion"]
    Changed -->|No| Wait
    LogOutput --> UpdatePrevious["previousList = list<br/>previousCount = len(marked)"]
    UpdatePrevious --> Wait
    
    Wait["time.After(waitForDeletions.Delay)"] --> Loop
```

**Configuration:**

| Field | Type | Purpose |
|-------|------|---------|
| `Enabled` | `bool` | Whether to wait for deletions |
| `Max` | `time.Duration` | Maximum time to wait before timeout |
| `Delay` | `time.Duration` | Delay between polling attempts |

**JSON Response Structure:**

The method parses the JSON output from `kubectl get` into a `getResult` struct [pkg/skaffold/deploy/kubectl/cli.go:122-129]():

```go
type getResult struct {
    Items []struct {
        Metadata struct {
            Name              string `json:"name"`
            DeletionTimestamp string `json:"deletionTimestamp"`
        } `json:"metadata"`
    } `json:"items"`
}
```

Resources are marked for deletion when they have a non-empty `metadata.deletionTimestamp` field [pkg/skaffold/deploy/kubectl/cli.go:167]().

**User Feedback:**

The method provides progress updates [pkg/skaffold/deploy/kubectl/cli.go:178-182]():
- Single resource: `"resource-name" is marked for deletion, waiting for completion`
- Multiple resources: `N resources are marked for deletion, waiting for completion: "res1", "res2", ...`

Sources: [pkg/skaffold/deploy/kubectl/cli.go:131-194]()

## Argument Building and Flag Management

The `args` method consolidates flags from multiple sources into a single argument list for kubectl commands:

```mermaid
graph LR
    GlobalFlags["Flags.Global<br/>(context, kubeconfig, etc.)"] --> Merge["Concatenate in order"]
    CommandFlags["Command-specific Flags<br/>(Apply/Delete flags)"] --> Merge
    AdditionalArgs["Additional Args<br/>(-f -, --force, etc.)"] --> Merge
    Merge --> FinalArgs["[]string args<br/>for kubectl"]
```

The order is important: global flags must come before the command name in kubectl invocations.

**Flag Types:**

| Flag Set | Source | Example Flags |
|----------|--------|---------------|
| Global | `Flags.Global` | `--context`, `--kubeconfig`, `--namespace` |
| Apply-specific | `Flags.Apply` | User-defined flags from skaffold.yaml |
| Delete-specific | `Flags.Delete` | User-defined flags from skaffold.yaml |

The base `kubectl.CLI.args` method [pkg/skaffold/kubectl/cli.go:127-144]() handles context, namespace, and kubeconfig injection:

```go
args := []string{}
if c.KubeContext != "" {
    args = append(args, "--context", c.KubeContext)
}
if namespace != nil {
    ns := c.resolveNamespace(*namespace)
    if ns != "" {
        args = append(args, "--namespace", ns)
    }
}
if c.KubeConfig != "" {
    args = append(args, "--kubeconfig", c.KubeConfig)
}
args = append(args, command)
args = append(args, arg...)
```

Sources: [pkg/skaffold/deploy/kubectl/cli.go:237-245](), [pkg/skaffold/kubectl/cli.go:127-144]()

## Command Execution Patterns

The kubectl deployer uses several execution patterns from the base kubectl CLI:

| Method | Input | Output | Use Case |
|--------|-------|--------|----------|
| `Run()` | stdin, stdout | error | Apply/Delete operations that stream output |
| `RunOut()` | none | []byte, error | ReadManifests, version checks |
| `RunOutInput()` | stdin | []byte, error | WaitForDeletions (get with manifest input) |
| `Command()` | none | *exec.Cmd | Low-level command creation |
| `CommandWithStrictCancellation()` | none | *Cmd | Commands requiring process tree termination |

**Command Construction:**

All methods create commands via [pkg/skaffold/kubectl/cli.go:60-63]():

```go
func (c *CLI) Command(ctx context.Context, command string, arg ...string) *exec.Cmd {
    args := c.args(command, util.Ptr(""), arg...)
    return exec.CommandContext(ctx, "kubectl", args...)
}
```

This ensures consistent flag injection and context handling across all kubectl invocations.

Sources: [pkg/skaffold/kubectl/cli.go:60-118]()

## Error Handling and Classification

The kubectl deployer wraps errors with specific error types for proper handling by the runner:

```mermaid
graph TB
    KubectlError["kubectl command error"] --> CheckOperation{Operation?}
    
    CheckOperation -->|Apply| UserErr["userErr()<br/>User-facing error"]
    CheckOperation -->|Delete| CleanupErr["deployerr.CleanupErr<br/>Cleanup phase error"]
    CheckOperation -->|ReadManifests| ReadManifestErr["readManifestErr()<br/>Manifest reading error"]
    CheckOperation -->|WaitForDeletions| WaitForDeletionErr["waitForDeletionErr()<br/>Deletion waiting error"]
    CheckOperation -->|Version Check| VersionGetErr["versionGetErr()<br/>Version detection error"]
```

**Error Types:**

- **User Errors**: [pkg/skaffold/deploy/kubectl/cli.go:115]() - Deployment failures that users need to fix (e.g., invalid manifests, insufficient permissions)
- **Cleanup Errors**: [pkg/skaffold/deploy/kubectl/cli.go:84]() - Errors during deletion operations
- **Configuration Errors**: Manifest reading, version checking failures

This classification enables the runner to provide appropriate error messages and decide whether to retry operations.

Sources: [pkg/skaffold/deploy/kubectl/cli.go:84](), [pkg/skaffold/deploy/kubectl/cli.go:115](), [pkg/skaffold/deploy/error/errors.go]()

## Integration with Deployment Pipeline

The kubectl deployer integrates with Skaffold's broader deployment pipeline through wrapper implementations:

```mermaid
graph TB
    subgraph "Pipeline Wrappers"
        OriginalDeployer["kubectl.CLI<br/>(Implements deploy.Deployer)"]
        TimingsWrapper["withTimings<br/>Log deployment duration"]
        NotificationWrapper["withNotification<br/>Terminal bell on error"]
    end
    
    subgraph "Runner Integration"
        Runner["SkaffoldRunner"] --> CreateDeployer["Create kubectl deployer"]
        CreateDeployer --> WrapTimings["WithTimings()"]
        WrapTimings --> WrapNotification["WithNotification()"]
        WrapNotification --> FinalDeployer["Wrapped Deployer"]
    end
    
    subgraph "Deploy Call Chain"
        RunnerDeploy["runner.Deploy()"] --> FinalDeploy["deployer.Deploy()"]
        FinalDeploy --> NotificationDeploy["withNotification.Deploy()"]
        NotificationDeploy --> TimingsDeploy["withTimings.Deploy()"]
        TimingsDeploy --> KubectlApply["kubectl.CLI.Apply()"]
    end
    
    OriginalDeployer --> TimingsWrapper
    TimingsWrapper --> NotificationWrapper
```

**Timing Wrapper:**

[pkg/skaffold/runner/timings.go:98-108]() logs deployment duration:

```go
func (w withTimings) Deploy(ctx context.Context, out io.Writer, builds []graph.Artifact, l manifest.ManifestListByConfig) error {
    start := time.Now()
    output.Default.Fprintln(out, "Starting deploy...")
    
    err := w.Deployer.Deploy(ctx, out, builds, l)
    if err != nil {
        return err
    }
    log.Entry(ctx).Infoln("Deploy completed in", timeutil.Humanize(time.Since(start)))
    return err
}
```

**Notification Wrapper:**

[pkg/skaffold/runner/notification.go:45-51]() triggers a terminal bell on deployment errors for developer feedback.

Sources: [pkg/skaffold/runner/timings.go:38-49](), [pkg/skaffold/runner/timings.go:98-108](), [pkg/skaffold/runner/notification.go:35-51]()

## Relationship to Other Deployers

The kubectl deployer is one of three deployer implementations, each suited for different use cases:

| Deployer | Manifest Source | Processing | Use Case |
|----------|----------------|------------|----------|
| **kubectl** | Raw YAML files | None (direct apply) | Simple applications, direct manifest control |
| **Helm** | Helm charts | Template rendering, values merging | Packaged applications, configuration management |
| **Kustomize** | Kustomization overlays | Patch application, resource merging | Environment-specific variants, manifest composition |

All three implement the same `deploy.Deployer` interface [pkg/skaffold/deploy/deploy.go:34-69](), making them interchangeable from the runner's perspective:

```go
type Deployer interface {
    Deploy(context.Context, io.Writer, []graph.Artifact, manifest.ManifestListByConfig) error
    Dependencies() ([]string, error)
    Cleanup(context.Context, io.Writer, bool, manifest.ManifestListByConfig) error
    GetDebugger() debug.Debugger
    GetLogger() log.Logger
    GetAccessor() access.Accessor
    GetSyncer() sync.Syncer
    TrackBuildArtifacts(builds, deployedImages []graph.Artifact)
    RegisterLocalImages([]graph.Artifact)
    GetStatusMonitor() status.Monitor
    ConfigName() string
}
```

The kubectl deployer is the simplest, most direct deployer, making it ideal for applications that already have complete, production-ready manifests.

Sources: [pkg/skaffold/deploy/deploy.go:34-69]()

---

# Page: Status Checking and Monitoring

# Status Checking and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/diag/validator/pod.go](pkg/diag/validator/pod.go)
- [pkg/diag/validator/pod_test.go](pkg/diag/validator/pod_test.go)
- [pkg/diag/validator/resource.go](pkg/diag/validator/resource.go)
- [pkg/diag/validator/resource_test.go](pkg/diag/validator/resource_test.go)
- [pkg/skaffold/runner/deploy.go](pkg/skaffold/runner/deploy.go)
- [pkg/skaffold/runner/deploy_test.go](pkg/skaffold/runner/deploy_test.go)

</details>



## Purpose and Scope

The status checking and monitoring system verifies that Kubernetes resources have successfully deployed and reached a healthy state. After applying manifests to the cluster, this system monitors pods, deployments, and other resources to determine whether the deployment succeeded or failed. This page documents the resource monitoring architecture, status aggregation logic, and integration with the deployment pipeline.

For information about the deployment process itself, see [Deployer Interface and Implementations](#4.1). For log aggregation from running resources, see [Logging and Events](#5.3).

---

## System Architecture

The status checking system operates as part of the deployment pipeline, providing health monitoring capabilities through several key components:

```mermaid
graph TB
    subgraph "Deployment Flow"
        Deploy["deployer.Deploy()"]
        StatusMonitor["StatusMonitor"]
        Reset["Reset()"]
        Check["Check()"]
    end
    
    subgraph "Resource Selection"
        PodSelector["PodSelector Interface"]
        StandalonePods["standalonePodsSelector"]
        ManagedPods["Managed Pods<br/>(via controllers)"]
    end
    
    subgraph "Resource Tracking"
        Resource["Resource struct"]
        Status["Status enum"]
        ActionableErr["ActionableErr proto"]
        Logs["Resource logs"]
    end
    
    subgraph "Status States"
        InProgress["InProgress"]
        Success["Success"]
        Failed["Failed"]
    end
    
    Deploy --> Reset
    Reset --> StatusMonitor
    StatusMonitor --> Check
    
    Check --> PodSelector
    PodSelector --> StandalonePods
    PodSelector --> ManagedPods
    
    StandalonePods --> Resource
    ManagedPods --> Resource
    
    Resource --> Status
    Resource --> ActionableErr
    Resource --> Logs
    
    Status --> InProgress
    Status --> Success
    Status --> Failed
```

**Sources:** [pkg/skaffold/runner/deploy.go:66-141](), [pkg/diag/validator/pod.go:27-48](), [pkg/diag/validator/resource.go:28-69]()

The system follows a clear lifecycle:

1. **Reset Phase**: Status monitor is reset before deployment begins ([pkg/skaffold/runner/deploy.go:67]())
2. **Deployment Phase**: Resources are applied to the cluster
3. **Monitoring Phase**: Status monitor checks resource health ([pkg/skaffold/runner/deploy.go:134]())
4. **Aggregation Phase**: Individual resource statuses are combined into an overall result

---

## Status Monitor Integration

The `StatusMonitor` is accessed through the `Deployer` interface and provides two primary operations:

### Monitor Lifecycle

| Operation | Purpose | Invocation Point |
|-----------|---------|------------------|
| `Reset()` | Clear previous monitoring state | Beginning of `Deploy()` via deferred call |
| `Check(ctx, out)` | Perform status check on deployed resources | End of `Deploy()` if iterative check disabled |

The status monitor is reset at the start of each deployment to ensure clean state:

```
defer r.deployer.GetStatusMonitor().Reset()
```

This deferred call ensures the monitor is reset even if the deployment fails partway through.

### Iterative vs Final Status Checking

Skaffold supports two status checking modes ([pkg/skaffold/runner/deploy.go:132-138]()):

1. **Iterative Status Check**: Resources are monitored continuously during deployment (enabled by default in dev mode)
2. **Final Aggregated Status Check**: Single status check after all resources deployed (used when iterative check disabled)

```go
if !r.runCtx.IterativeStatusCheck() {
    if err = r.deployer.GetStatusMonitor().Check(ctx, statusCheckOut); err != nil {
        eventV2.TaskFailed(constants.Deploy, err)
        return err
    }
}
```

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

---

## Resource Representation

Each monitored Kubernetes resource is represented by the `Resource` struct, which encapsulates all information needed for status tracking and error reporting.

```mermaid
graph LR
    Resource["Resource struct"]
    
    Resource --> namespace["namespace: string"]
    Resource --> kind["kind: string"]
    Resource --> name["name: string"]
    Resource --> status["status: Status"]
    Resource --> logs["logs: []string"]
    Resource --> ae["ae: *ActionableErr"]
    
    status --> StatusEnum["Status type<br/>(custom string)"]
    ae --> ProtoMsg["proto.ActionableErr<br/>(error codes + suggestions)"]
```

**Sources:** [pkg/diag/validator/resource.go:28-69]()

### Resource Construction

Resources are created from Kubernetes objects using factory functions:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `NewResource()` | Create resource from discrete values | namespace, kind, name, status, error, logs |
| `NewResourceFromObject()` | Create resource from K8s object | `objectWithMetadata`, status, error, logs |

The `NewResourceFromObject()` function ([pkg/diag/validator/resource.go:67-69]()) extracts metadata from any Kubernetes object implementing `runtime.Object` and `metav1.Object`:

```go
func NewResourceFromObject(object objectWithMetadata, status Status, 
    ae *proto.ActionableErr, logs []string) Resource {
    return NewResource(object.GetNamespace(), 
        object.GetObjectKind().GroupVersionKind().Kind, 
        object.GetName(), status, ae, logs)
}
```

### Resource String Representation

Resources use namespace-aware string formatting ([pkg/diag/validator/resource.go:42-47]()):

- **Default namespace**: `kind/name` (e.g., `Pod/nginx`)
- **Other namespaces**: `namespace:kind/name` (e.g., `production:Pod/nginx`)

This format provides clear identification while avoiding redundancy for default namespace resources.

**Sources:** [pkg/diag/validator/resource.go:28-69]()

---

## Pod Selection Strategies

The status monitoring system must handle two distinct categories of pods: standalone pods (created directly) and managed pods (created by controllers like Deployments or ReplicaSets).

### Standalone Pod Selection

The `standalonePodsSelector` identifies pods that were created directly rather than through a controller:

```mermaid
graph TB
    Select["standalonePodsSelector.Select()"]
    ListPods["List all pods<br/>k.CoreV1().Pods(ns).List()"]
    Filter["Filter pods"]
    CheckOwner{"Has controller<br/>owner reference?"}
    Include["Include in result"]
    Exclude["Exclude from result"]
    Return["Return filtered pods"]
    
    Select --> ListPods
    ListPods --> Filter
    Filter --> CheckOwner
    CheckOwner -->|No| Include
    CheckOwner -->|Yes| Exclude
    Include --> Return
    Exclude --> Filter
```

**Sources:** [pkg/diag/validator/pod.go:27-48]()

### Implementation Details

The selector implements the `PodSelector` interface and uses owner reference metadata to distinguish standalone pods:

```go
type standalonePodsSelector struct {
    k kubernetes.Interface
}

func (s *standalonePodsSelector) Select(ctx context.Context, 
    ns string, opts metav1.ListOptions) ([]v1.Pod, error) {
    pods, err := s.k.CoreV1().Pods(ns).List(ctx, opts)
    if err != nil {
        return nil, err
    }
    var filtered []v1.Pod
    for _, po := range pods.Items {
        // deployments defining pods directly don't have owner references
        if metav1.GetControllerOfNoCopy(&po) == nil {
            filtered = append(filtered, po)
        }
    }
    return filtered, nil
}
```

Key aspects of the implementation ([pkg/diag/validator/pod.go:35-48]()):

1. **Owner Reference Check**: Uses `metav1.GetControllerOfNoCopy(&po)` to check for controller ownership
2. **No Controller = Standalone**: Pods without owner references are standalone and need direct monitoring
3. **Managed Pods Excluded**: Pods with controllers are monitored through their parent resources (Deployment, ReplicaSet, etc.)

### Why Standalone Pod Detection Matters

Standalone pods require special handling because:

- They don't have a parent controller to report aggregate status
- Each pod must be monitored individually
- Failures require different diagnostics than controller-managed pod failures

**Sources:** [pkg/diag/validator/pod.go:27-48](), [pkg/diag/validator/pod_test.go:31-117]()

---

## Status Check Flow

The status checking process occurs after deployment completes and follows a structured sequence to ensure all resources reach a healthy state.

```mermaid
sequenceDiagram
    participant Runner as SkaffoldRunner
    participant Deployer
    participant Monitor as StatusMonitor
    participant K8s as Kubernetes API
    participant Events as Event System
    
    Note over Runner,K8s: Deployment Phase
    Runner->>Monitor: Reset()
    Note over Monitor: Clear previous state
    
    Runner->>Deployer: Deploy(ctx, out, artifacts, manifests)
    Deployer->>K8s: Apply manifests
    K8s-->>Deployer: Resources created
    Deployer-->>Runner: Deployment complete
    
    Note over Runner,K8s: Status Monitoring Phase
    alt Iterative status check disabled
        Runner->>Monitor: Check(ctx, statusCheckOut)
        
        loop For each deployed resource
            Monitor->>K8s: Get resource status
            K8s-->>Monitor: Resource metadata + status
            Monitor->>Monitor: Evaluate resource health
            
            alt Resource has DeletionTimestamp
                Monitor->>K8s: Wait for deletion
                K8s-->>Monitor: Deletion complete
            end
            
            alt Resource is Pod without owner
                Monitor->>K8s: Check pod phase
                Monitor->>K8s: Check container statuses
            end
            
            alt Resource is Deployment/StatefulSet
                Monitor->>K8s: Check replicas ready
                Monitor->>K8s: Check conditions
            end
        end
        
        Monitor->>Monitor: Aggregate resource statuses
        
        alt All resources healthy
            Monitor-->>Runner: Success
            Runner->>Events: TaskSucceeded(Deploy)
        else Any resource unhealthy
            Monitor-->>Runner: Error with diagnostics
            Runner->>Events: TaskFailed(Deploy, err)
        end
    end
```

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

### Status Check Phases

The monitoring process consists of several sequential phases as shown in Diagram 4 of the high-level architecture:

1. **Wait for Deletions**: Resources marked with `DeletionTimestamp` are waited on until fully deleted
2. **Resource Status Check**: Health of each resource type checked (Pods, Deployments, etc.)
3. **Standalone Pod Selection**: Pods without controllers are identified and monitored directly
4. **Status Aggregation**: Individual resource statuses combined into overall deployment result

### Output and Logging

Status check output is written to a dedicated log file ([pkg/skaffold/runner/deploy.go:124-129]()):

```go
statusCheckOut, postStatusCheckFn, err := 
    deployutil.WithStatusCheckLogFile(time.Now().Format(deployutil.TimeFormat)+".log", 
    out, r.runCtx.Muted())
defer postStatusCheckFn()
```

This creates a timestamped log file for the status check output, separate from the deployment log, making it easier to diagnose status check issues.

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

---

## Status States and Transitions

Resources transition through different status states during monitoring, with each state representing a distinct health condition.

### Status Type System

The `Status` type is a custom string type used throughout the validator package ([pkg/diag/validator/resource.go:33]()):

```go
type Resource struct {
    namespace string
    kind      string
    name      string
    logs      []string
    status    Status  // Custom Status type (string-based)
    ae        *proto.ActionableErr
}
```

While the exact status values are defined in the validator implementation (not shown in provided files), the system distinguishes between:

- **InProgress**: Resource is being created or updated
- **Success**: Resource has reached healthy state
- **Failed**: Resource encountered an error or timeout

### Status Change Detection

The `Resource` type provides a method to detect status changes ([pkg/diag/validator/resource.go:51-53]()):

```go
func (r Resource) StatusUpdated(another Resource) bool {
    return r.ae.ErrCode != another.ae.ErrCode
}
```

This method compares error codes rather than status strings, allowing the system to detect meaningful state transitions even when the status label remains the same but the underlying error condition changes.

**Sources:** [pkg/diag/validator/resource.go:28-69]()

---

## Actionable Errors and Diagnostics

When status checks fail, the system provides detailed diagnostic information through the `ActionableErr` protobuf message.

### Error Structure

Each resource tracks an actionable error that provides:

| Field | Purpose |
|-------|---------|
| `ErrCode` | Unique error code for programmatic handling |
| Error message | Human-readable description |
| Suggestions | Recommended remediation actions |

The `Resource` struct exposes this information ([pkg/diag/validator/resource.go:48-50]()):

```go
func (r Resource) ActionableError() *proto.ActionableErr {
    return r.ae
}
```

### Resource Logs

In addition to actionable errors, resources can include raw log output ([pkg/diag/validator/resource.go:41]()):

```go
func (r Resource) Logs() []string { return r.logs }
```

These logs typically contain:
- Container startup logs (for pods)
- Event messages from the Kubernetes API
- Error messages from failed operations

The combination of actionable errors and logs provides comprehensive diagnostics when deployments fail status checks.

**Sources:** [pkg/diag/validator/resource.go:28-69]()

---

## Integration with Deployment Pipeline

The status monitoring system is tightly integrated with Skaffold's deployment pipeline, operating as a post-deployment verification step.

```mermaid
graph TB
    subgraph "Pre-Deploy"
        RegisterImages["Register Local Images"]
        RecordEvent["Record Deploy Event"]
    end
    
    subgraph "Deploy Phase"
        ResetMonitor["StatusMonitor.Reset()<br/>(deferred)"]
        DeployExec["deployer.Deploy()"]
        SetManifests["Set r.deployManifests"]
    end
    
    subgraph "Status Check Phase"
        CreateLogFile["Create status check log file"]
        CheckEnabled{"IterativeStatusCheck<br/>disabled?"}
        RunCheck["StatusMonitor.Check()"]
        HandleResult{"Check<br/>Result?"}
    end
    
    subgraph "Post-Deploy Services"
        PortForward["Start Port Forwarding"]
        LogStream["Start Log Streaming"]
    end
    
    subgraph "Events"
        DeployInProgress["DeployInProgress event"]
        DeployComplete["DeployComplete event"]
        TaskSucceeded["TaskSucceeded event"]
        TaskFailed["TaskFailed event"]
    end
    
    RegisterImages --> RecordEvent
    RecordEvent --> DeployInProgress
    DeployInProgress --> ResetMonitor
    ResetMonitor --> DeployExec
    DeployExec --> SetManifests
    SetManifests --> DeployComplete
    DeployComplete --> CreateLogFile
    CreateLogFile --> CheckEnabled
    
    CheckEnabled -->|Yes| RunCheck
    CheckEnabled -->|No| TaskSucceeded
    
    RunCheck --> HandleResult
    
    HandleResult -->|Success| TaskSucceeded
    HandleResult -->|Failure| TaskFailed
    
    TaskSucceeded --> PortForward
    PortForward --> LogStream
```

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

### Deploy Function Structure

The `Deploy()` function orchestrates the entire deployment and status checking flow ([pkg/skaffold/runner/deploy.go:66-141]()):

1. **Line 67**: `defer r.deployer.GetStatusMonitor().Reset()` - Ensure monitor cleanup
2. **Lines 95-99**: Create deployment log file with timestamp
3. **Lines 100-102**: Emit deployment events and start tracing
4. **Lines 113-114**: Register local images and execute deployment
5. **Line 115**: Store deployed manifests even if deployment fails (for cleanup)
6. **Lines 124-129**: Create status check log file
7. **Line 131**: Emit deployment complete event
8. **Lines 132-138**: Conditionally run final status check
9. **Line 139**: Emit task succeeded event if all checks pass

### Event Integration

The status monitoring system integrates with Skaffold's event system to provide real-time feedback:

```go
event.DeployComplete()
if !r.runCtx.IterativeStatusCheck() {
    if err = r.deployer.GetStatusMonitor().Check(ctx, statusCheckOut); err != nil {
        eventV2.TaskFailed(constants.Deploy, err)
        return err
    }
}
eventV2.TaskSucceeded(constants.Deploy)
```

This allows external tools (via RPC API) to monitor deployment progress and status check results.

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

---

## Testing and Validation

The status monitoring system includes comprehensive tests to ensure correct resource selection and status tracking behavior.

### Standalone Pod Selector Tests

The test suite validates pod selection logic across various scenarios ([pkg/diag/validator/pod_test.go:31-117]()):

| Test Case | Pod Configuration | Expected Behavior |
|-----------|------------------|-------------------|
| Wrong namespace | Pod in different namespace | Excluded from results |
| Controller-managed | Pod with OwnerReference | Excluded from results |
| Standalone only | Pod without OwnerReference | Included in results |
| Mixed pods | Both standalone and managed | Only standalone included |

The tests use fake Kubernetes clientsets to simulate various pod configurations:

```go
func TestStandalonePodsSelector(t *testing.T) {
    // Test creates pods with/without owner references
    // Validates that only standalone pods are selected
}
```

### Resource Creation Tests

The resource representation tests verify correct metadata extraction and string formatting ([pkg/diag/validator/resource_test.go:31-70]()):

```go
func TestNewResource(t *testing.T) {
    tests := []struct {
        description  string
        resource     objectWithMetadata
        expected     Resource
        expectedName string
    }{
        {
            description: "pod in default namespace",
            // Validates: "pod/foo" format
        },
        {
            description: "pod in another namespace", 
            // Validates: "namespace:pod/bar" format
        },
    }
}
```

**Sources:** [pkg/diag/validator/pod_test.go:31-117](), [pkg/diag/validator/resource_test.go:31-70]()

---

## Configuration and Behavior Control

Status checking behavior can be controlled through configuration options:

### Iterative Status Check

The `IterativeStatusCheck` flag ([pkg/skaffold/runner/deploy.go:132]()) controls when status checks occur:

- **Enabled** (default in dev mode): Status checked continuously during deployment
- **Disabled**: Single aggregated check after deployment completes

This is accessed via the run context:

```go
if !r.runCtx.IterativeStatusCheck() {
    // Run final aggregated status check
}
```

### Status Check Output

Status check output is separated from deployment output through dedicated log files ([pkg/skaffold/runner/deploy.go:124-129]()):

```go
statusCheckOut, postStatusCheckFn, err := 
    deployutil.WithStatusCheckLogFile(
        time.Now().Format(deployutil.TimeFormat)+".log", 
        out, 
        r.runCtx.Muted())
```

The `postStatusCheckFn` deferred function ensures proper cleanup and file closure.

**Sources:** [pkg/skaffold/runner/deploy.go:66-141]()

---

## Summary

The status checking and monitoring system provides crucial health verification for Kubernetes deployments through:

1. **Resource Tracking**: Rich `Resource` representation with status, logs, and actionable errors
2. **Specialized Selection**: Standalone pod selector for direct pod monitoring
3. **Phased Checking**: Sequential verification of deletions, resource health, and aggregation
4. **Event Integration**: Real-time status updates through Skaffold's event system
5. **Comprehensive Diagnostics**: Actionable errors and logs for troubleshooting failures
6. **Configurable Behavior**: Support for both iterative and final status checking modes

The system ensures that deployments don't succeed until all resources reach a healthy state, providing confidence that applications are running correctly before proceeding with port forwarding, log streaming, and other development services.

---

# Page: Development Loop

# Development Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



The Development Loop is a core feature of Skaffold that provides a continuous development workflow by automating the build, test, deploy, and file synchronization processes. It watches your source code, configuration files, and dependencies for changes, then intelligently determines whether to rebuild artifacts, synchronize files directly to containers, or redeploy applications.

For information on file synchronization specifically, see [File Synchronization](#5.1).

## Overview of the Development Loop

Skaffold's development loop enables developers to focus on writing code while Skaffold handles the entire development workflow. It shortens the edit-build-test cycle by automating the process of rebuilding and redeploying applications when changes are detected.

```mermaid
flowchart TD
    Start["Start 'skaffold dev'"] --> InitialBuild["Initial Build & Deploy"]
    InitialBuild --> WatchLoop["Watch for Changes"]
    WatchLoop --> |"File Change"| ChangeDetection["Detect Changes"]
    
    ChangeDetection --> Analysis["Analyze Changes"]
    Analysis --> Decision{"Determine Action"}
    
    Decision -->|"Needs Sync"| FileSync["Direct File Sync to Container"]
    Decision -->|"Needs Rebuild"| RebuildArtifact["Rebuild Artifact"]
    Decision -->|"Needs Test"| RunTests["Run Tests"]
    Decision -->|"Needs Redeploy"| Redeploy["Redeploy Application"]
    
    FileSync --> WatchLoop
    RebuildArtifact --> RunTests
    RunTests --> Redeploy
    Redeploy --> WatchLoop
    
    subgraph "Optional Features"
        PortForward["Port Forwarding"]
        LogStreaming["Log Streaming"]
        StatusChecking["Status Checking"]
    end
```

Sources: [pkg/skaffold/runner/dev.go:50-457](), [cmd/skaffold/app/cmd/dev.go:34-99]()

## Development Loop Execution Flow

The development loop starts with the `skaffold dev` command and follows this execution flow:

1. **Initialization**:
   - Parses configuration from skaffold.yaml
   - Sets up file monitors for source code, tests, and deployment files
   - Performs initial build, test, and deploy

2. **Continuous Watch Loop**:
   - Monitors files for changes using file watchers
   - When changes are detected, determines the appropriate action
   - Executes the action (sync, build, test, deploy)
   - Returns to watching state

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Skaffold CLI"
    participant Runner as "SkaffoldRunner"
    participant Monitor as "File Monitor"
    participant Builder as "Builder"
    participant Syncer as "File Syncer"
    participant Deployer as "Deployer"

    User->>CLI: skaffold dev
    CLI->>Runner: Dev(ctx, out, artifacts)
    Runner->>Builder: Build(artifacts)
    Runner->>Deployer: Deploy(artifacts)
    
    Runner->>Monitor: Register(sources, callback)
    Runner->>+Monitor: WatchForChanges()
    
    loop Watch Loop
        Monitor-->>Monitor: Detect changes
        Monitor->>Runner: Trigger callback
        Runner->>Runner: Create ChangeSet
        
        alt Needs Sync
            Runner->>Syncer: Sync(files)
        else Needs Rebuild
            Runner->>Builder: Build(artifacts)
            Runner->>Deployer: Deploy(artifacts)
        else Needs Redeploy
            Runner->>Deployer: Deploy(artifacts)
        end
    end
```

Sources: [pkg/skaffold/runner/dev.go:237-457](), [pkg/skaffold/runner/dev.go:50-233]()

## ChangeSet & Intents System

At the heart of Skaffold's development loop is a sophisticated mechanism to determine what actions need to be taken when files change. This system uses two primary components:

### ChangeSet

The `ChangeSet` tracks what needs to be updated based on the file changes detected. It contains:

- `needsRebuild`: Artifacts that need to be rebuilt
- `needsResync`: Files that can be directly synchronized to containers
- `needsRetest`: Artifacts that need to be retested
- `needsRedeploy`: Whether a redeployment is needed
- `needsReload`: Whether configuration needs to be reloaded

```mermaid
classDiagram
    class ChangeSet {
        needsRebuild[] *Artifact
        rebuildTracker map[string]*Artifact
        needsResync[] *SyncItem
        resyncTracker map[string]*SyncItem
        needsRetest map[string]bool
        needsRedeploy bool
        needsReload bool
        
        AddRebuild(a *Artifact)
        AddResync(s *SyncItem)
        AddRetest(a *Artifact)
        Redeploy()
        Reload()
        ResetBuild()
        ResetSync()
        ResetDeploy()
        ResetTest()
    }
```

Sources: [pkg/skaffold/runner/changeset.go:18-114]()

### Intents

The `Intents` system allows Skaffold to manage automatic and manual triggers for builds, syncs, and deploys. It works with the following CLI flags:

- `--auto-build`: Automatically build when changes are detected (default: true in dev mode)
- `--auto-sync`: Automatically sync files when possible (default: true in dev mode)
- `--auto-deploy`: Automatically deploy after successful builds (default: true in dev mode)
- `--trigger`: How change detection is triggered (polling, notify, or manual)

Sources: [cmd/skaffold/app/cmd/flags.go:454-501]()

## File Monitoring

Skaffold uses a file monitoring system to detect changes in:

1. **Source code** for each artifact
2. **Test files** that may trigger retests
3. **Kubernetes manifests** or templates
4. **Skaffold configuration**

When changes are detected, the file monitor triggers callbacks that update the `ChangeSet`.

```mermaid
flowchart LR
    subgraph "Source Types"
        Source["Source Code"]
        Tests["Test Files"]
        Manifests["K8s Manifests"]
        Config["Skaffold Config"]
    end
    
    subgraph "Monitor System"
        Monitor["File Monitor"]
        Callbacks["Registered Callbacks"]
    end
    
    subgraph "Action System"
        ChangeSet["ChangeSet"]
        Intents["Intents"]
        Actions["Dev Loop Actions"]
    end
    
    Source --> Monitor
    Tests --> Monitor
    Manifests --> Monitor
    Config --> Monitor
    
    Monitor --> Callbacks
    Callbacks --> ChangeSet
    ChangeSet --> Actions
    Intents --> Actions
```

Sources: [pkg/skaffold/runner/dev.go:345-446]()

## File Synchronization

When source file changes are detected, Skaffold first tries to synchronize them directly to running containers instead of rebuilding the entire artifact. This leads to much faster development cycles.

Skaffold supports three synchronization strategies:

1. **Manual Sync**: Explicitly defined sync rules in skaffold.yaml
2. **Auto Sync**: Automatically inferred sync rules for specific builders (e.g., Jib, Buildpacks)
3. **Infer Sync**: Pattern-based file matching for sync

```mermaid
flowchart TD
    FileChange["File Change Detected"] --> EvalSync["Evaluate Sync Options"]
    
    EvalSync --> Decision{"Sync Possible?"}
    
    Decision -->|"Yes"| SyncMethod{"Sync Method"}
    Decision -->|"No"| Rebuild["Rebuild Artifact"]
    
    SyncMethod -->|"Manual"| ManualSync["Apply Manual Sync Rules"]
    SyncMethod -->|"Auto"| AutoSync["Use Builder's Auto Sync"]
    SyncMethod -->|"Infer"| InferSync["Use Pattern Matching"]
    
    ManualSync --> CopyFiles["Copy Files to Container"]
    AutoSync --> CopyFiles
    InferSync --> CopyFiles
    
    CopyFiles --> ContinueWatch["Continue Watching"]
    Rebuild --> Deploy["Deploy After Build"]
    Deploy --> ContinueWatch
```

Sources: [pkg/skaffold/sync/sync.go:55-167](), [pkg/skaffold/sync/types.go:28-63]()

## Rebuild, Test, and Deploy Process

When file changes cannot be synchronized directly or when configuration files change, Skaffold executes a combination of rebuild, test, and deploy actions:

1. **Rebuild**: Rebuilds the affected artifacts with the appropriate builder
2. **Test**: Runs tests for the rebuilt artifacts if testing is enabled
3. **Render**: Generates Kubernetes manifests with the updated image references
4. **Deploy**: Applies the updated manifests to the Kubernetes cluster

```mermaid
flowchart TD
    DevLoop["Development Loop"] --> ChangeDetection["Change Detection"]
    
    ChangeDetection --> BuildNeeded{"Build Needed?"}
    
    BuildNeeded -->|"Yes"| BuildProcess["Build Process"]
    BuildNeeded -->|"No"| SyncOrDeploy{"Sync or Deploy?"}
    
    BuildProcess --> TestProcess["Test Process"]
    TestProcess --> DeployProcess["Deploy Process"]
    
    SyncOrDeploy -->|"Sync"| SyncProcess["Sync Process"]
    SyncOrDeploy -->|"Deploy"| DeployProcess
    
    SyncProcess --> Continuation["Continue Loop"]
    DeployProcess --> Continuation
    
    subgraph "Build Process"
        BuildArtifacts["Build Artifacts"]
        TagImages["Tag Images"]
    end
    
    subgraph "Deploy Process"
        RenderManifests["Render Manifests"]
        ApplyManifests["Apply to Kubernetes"]
        StatusCheck["Status Check"]
    end
```

Sources: [pkg/skaffold/runner/dev.go:130-231]()

## Configuration Options

The development loop can be customized with various CLI flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--trigger` | How is change detection triggered (polling, notify, manual) | notify |
| `--auto-build` | Automatically build on changes | true |
| `--auto-sync` | Automatically sync files on changes | true |
| `--auto-deploy` | Automatically deploy on changes | true |
| `--watch-image` | Only watch specified artifacts | all |
| `--watch-poll-interval` | Interval between polling for changes (ms) | 1000 |
| `--port-forward` | Port-forwarding configuration | user |
| `--tail` | Stream logs from deployed pods | true |
| `--cleanup` | Delete deployments when dev mode is interrupted | true |

These options can be set via CLI flags, environment variables, or in the global Skaffold configuration.

Sources: [cmd/skaffold/app/cmd/flags.go:454-520](), [pkg/skaffold/config/options.go:33-116]()

## Debug Mode Integration

Skaffold also offers a dedicated debug mode that builds on top of the development loop but configures applications for debugging:

```mermaid
flowchart LR
    DevCommand["skaffold dev"] -->|"Normal Development"| DevLoop["Development Loop"]
    DebugCommand["skaffold debug"] -->|"Debug Configuration"| DevLoop
    
    subgraph "Development Loop"
        Watch["File Watching"]
        Build["Build Process"]
        Sync["File Sync"]
        Deploy["Deploy Process"]
    end
    
    subgraph "Debug Additions"
        DebugTransform["Debugging Transforms"]
        RemoteDebugging["Remote Debugging Support"]
        DebugPortForward["Automatic Debug Port Forwarding"]
    end
    
    DebugCommand --> DebugTransform
    DebugTransform --> Deploy
    Deploy --> RemoteDebugging
    RemoteDebugging --> DebugPortForward
```

In debug mode, the default values for `--auto-build`, `--auto-sync`, and `--auto-deploy` are set to `false` to prevent accidental disruption of debug sessions.

Sources: [cmd/skaffold/app/cmd/debug.go:33-57]()

## Best Practices

1. **Define Sync Rules**: Use explicit sync rules in your skaffold.yaml to speed up the development loop
2. **Optimize Dependencies**: Ensure your artifact dependencies are correctly modeled to prevent unnecessary rebuilds
3. **Use Profiles**: Create different profiles for development, testing, and production
4. **Tune Watch Options**: Adjust poll intervals and triggers based on your file system and development environment

By understanding and configuring Skaffold's development loop, developers can create an optimized workflow that significantly reduces the time between code changes and seeing those changes in a running application.

---

# Page: File Synchronization

# File Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)

</details>



**Purpose**: This document describes Skaffold's file synchronization system, which enables hot-reloading of application code without rebuilding container images during development. File synchronization is a core optimization feature of `skaffold dev` that dramatically reduces iteration time by directly copying changed files into running containers.

**Scope**: This page covers sync strategies (manual, inferred, Jib auto-sync), configuration syntax, execution mechanics, and integration with the development loop. For information about the broader development loop context, see [Development Loop](#5). For port forwarding, see [Port Forwarding](#5.2). For log aggregation, see [Logging and Events](#5.3).

---

## System Overview

File synchronization is Skaffold's mechanism for updating running containers without triggering a full rebuild-redeploy cycle. When syncable files change during `skaffold dev`, the system copies the changed files directly into the running pods using `kubectl exec`, avoiding the overhead of image rebuilds.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Manual Sync** | User-defined glob patterns mapping source paths to container destinations |
| **Inferred Sync** | Automatic sync rule derivation from Dockerfile `COPY`/`ADD` instructions |
| **Jib Auto Sync** | Java-specific sync that compiles sources and syncs class files only |
| **API Control** | Programmatic sync triggering via RPC API |
| **Auto-Sync Toggle** | Enable/disable automatic synchronization on file changes |

Sources: [integration/sync_test.go:1-342](), high-level architecture diagram 6

---

## Sync Strategies

Skaffold supports three distinct synchronization strategies, each optimized for different use cases.

### Strategy Comparison

```mermaid
graph TB
    FileChange["File Change Detected"]
    StrategySelect{Sync<br/>Strategy?}
    
    ManualSync["Manual Sync<br/>User-Defined Rules"]
    InferredSync["Inferred Sync<br/>Dockerfile Analysis"]
    JibAutoSync["Jib Auto Sync<br/>Compile + Sync"]
    
    ManualExec["Apply glob patterns<br/>src/* → /app/*"]
    InferredExec["Parse Dockerfile<br/>COPY/ADD commands"]
    JibExec["mvn/gradle compile<br/>Sync .class files"]
    
    KubectlExec["kubectl exec<br/>rsync/tar to pod"]
    
    FileChange --> StrategySelect
    StrategySelect -->|manual| ManualSync
    StrategySelect -->|infer| InferredSync
    StrategySelect -->|jib| JibAutoSync
    
    ManualSync --> ManualExec
    InferredSync --> InferredExec
    JibAutoSync --> JibExec
    
    ManualExec --> KubectlExec
    InferredExec --> KubectlExec
    JibExec --> KubectlExec
```

**Diagram: File Sync Strategy Selection Flow**

Sources: [integration/sync_test.go:42-62](), [integration/dev_test.go:331-369]()

### Manual Sync

Manual sync uses explicit user-defined rules to map source files to destination paths in containers. This strategy provides the most control and is suitable when file relationships are complex or non-standard.

**Configuration Structure**:
```yaml
sync:
  manual:
    - src: "src/**/*.js"
      dest: /app/src
    - src: "static/**"
      dest: /static
```

The manual sync configuration in `testdata/file-sync/skaffold-manual.yaml` demonstrates basic file mapping. When a file matching `src` pattern changes, it is copied to the corresponding `dest` path in all matching pods.

**Test Verification**: The test suite verifies manual sync by:
1. Starting `skaffold dev` with manual sync configuration
2. Waiting for pod readiness
3. Writing content to a local file (`testdata/file-sync/foo`)
4. Polling the pod with `kubectl exec` to verify file content appears

Sources: [integration/sync_test.go:64-94](), [integration/testdata/file-sync/foo:1]()

### Inferred Sync

Inferred sync automatically derives synchronization rules by parsing Dockerfile instructions, specifically `COPY` and `ADD` commands. This eliminates the need for manual configuration when the Dockerfile already defines the file mappings.

**Dockerfile Example**:
```dockerfile
FROM busybox
COPY foo /
CMD while true; do cat /foo && sleep 5; done
```

For this Dockerfile, Skaffold infers that local file `foo` should sync to `/foo` in the container. The inference system analyzes the Dockerfile at configuration time and creates sync rules automatically.

**Test Verification**: [integration/sync_test.go:64-94]() runs identical tests for both manual and inferred sync strategies using different configuration files, demonstrating that inferred sync achieves the same result without explicit configuration.

Sources: [integration/sync_test.go:58-62](), [integration/testdata/file-sync/Dockerfile:1-8]()

### Jib Auto Sync

Jib auto-sync is specialized for Java applications built with Jib (Maven or Gradle). Instead of syncing source files, it:

1. Compiles changed Java sources to `.class` files
2. Syncs only the compiled classes to the container
3. Allows the JVM to hot-reload the classes

This strategy provides the fastest iteration for Java development because it avoids full image rebuilds while maintaining proper Java compilation.

**Maven/Gradle Sync Test Flow**:

```mermaid
sequenceDiagram
    participant Test as Integration Test
    participant Skaffold as Skaffold Dev
    participant FileWatcher as File Watcher
    participant Jib as Jib Builder
    participant Pod as Running Pod
    
    Test->>Skaffold: Start dev with notify trigger
    Skaffold->>Pod: Deploy and wait for ready
    
    Note over Test: Modify HelloController.java
    Test->>FileWatcher: Change detected
    
    FileWatcher->>Jib: Trigger compilation
    Jib->>Jib: mvn/gradle compile
    Jib->>Jib: Extract .class files
    
    Jib->>Pod: kubectl exec tar/rsync
    Pod->>Pod: JVM hot-reload classes
    
    Test->>Pod: wget localhost:8080
    Pod-->>Test: Updated response
```

**Diagram: Jib Auto Sync Execution Flow**

The test at [integration/sync_test.go:151-240]() verifies Jib auto-sync by:
1. Starting a Jib-built Java application in dev mode
2. Modifying `HelloController.java` source file
3. Waiting for automatic compilation and sync
4. Verifying the application behavior changed via HTTP request

**Dual Sync Operations**: Jib auto-sync also supports direct file sync for resources in `src/main/jib/` directory, which are copied without compilation [integration/sync_test.go:204-217]().

Sources: [integration/sync_test.go:151-240](), [integration/examples/jib-gradle/skaffold.yaml:1-21]()

---

## Configuration

File synchronization is configured in the `skaffold.yaml` file at the artifact level within the `sync` field.

### Manual Sync Configuration

```yaml
build:
  artifacts:
  - image: my-app
    sync:
      manual:
      - src: "src/**/*.js"
        dest: /app/src
        strip: src/
      - src: "assets/**/*.css"
        dest: /static/css
```

| Field | Description | Required |
|-------|-------------|----------|
| `src` | Glob pattern for source files relative to artifact context | Yes |
| `dest` | Destination path in container | Yes |
| `strip` | Prefix to strip from source path when constructing destination | No |

### Inferred Sync Configuration

```yaml
build:
  artifacts:
  - image: my-app
    sync:
      infer: ["**/*"]
```

Inferred sync accepts glob patterns to filter which Dockerfile-inferred rules should be active. The pattern `["**/*"]` enables all inferred rules.

### Jib Auto Sync

Jib auto-sync is enabled automatically when using Jib builders and requires no explicit sync configuration:

```yaml
build:
  artifacts:
  - image: my-java-app
    jib:
      type: maven  # or gradle
```

Sources: [integration/testdata/jib/skaffold.yaml:1-21](), [integration/examples/jib-gradle/skaffold.yaml:1-21]()

---

## Implementation Architecture

### Component Interaction

```mermaid
graph TB
    subgraph "File Monitoring"
        FileWatcher["FileWatcher<br/>(fsnotify/polling)"]
        ChangeDetector["ChangeDetector"]
    end
    
    subgraph "Sync Decision Engine"
        SyncRuleEngine["SyncRuleEngine"]
        ManualRules["ManualSyncRules"]
        InferredRules["InferredSyncRules<br/>(from Dockerfile)"]
        JibRules["JibAutoSyncRules<br/>(compile logic)"]
    end
    
    subgraph "Execution Layer"
        SyncExecutor["SyncExecutor"]
        KubectlExec["kubectl exec<br/>(tar/rsync)"]
        JibCompiler["JibCompiler<br/>(mvn/gradle)"]
    end
    
    subgraph "Pod Resources"
        RunningPods["Running Pods<br/>(matched by labels)"]
    end
    
    FileWatcher --> ChangeDetector
    ChangeDetector --> SyncRuleEngine
    
    SyncRuleEngine --> ManualRules
    SyncRuleEngine --> InferredRules
    SyncRuleEngine --> JibRules
    
    ManualRules --> SyncExecutor
    InferredRules --> SyncExecutor
    JibRules --> JibCompiler
    
    JibCompiler --> SyncExecutor
    SyncExecutor --> KubectlExec
    KubectlExec --> RunningPods
```

**Diagram: File Sync Component Architecture**

Sources: High-level architecture diagram 6, [integration/sync_test.go:64-94]()

### Sync Execution Mechanics

The synchronization process uses `kubectl exec` to transfer files into running containers. The execution flow follows these steps:

**Step-by-Step Sync Process**:

1. **File Change Detection**: File watcher detects changes (polling or inotify-based)
2. **Rule Matching**: Changed files are matched against sync rules
3. **Pod Selection**: Identify target pods based on artifact-pod mapping
4. **File Transfer**: Execute `kubectl exec` with tar or rsync to copy files
5. **Verification**: Monitor logs to confirm sync completion

**Command Example** (from test verification):
```bash
kubectl exec test-file-sync -n <namespace> -- cat foo
```

The test suite uses this command pattern to verify that synced file content appears in the pod [integration/sync_test.go:88-90]().

**File Content Verification**: Tests write specific content to local files and poll the pod until the content appears, confirming the sync completed [integration/sync_test.go:84-91]().

Sources: [integration/sync_test.go:84-91](), [integration/sync_test.go:213-217]()

---

## Dev Loop Integration

File synchronization is deeply integrated into the `skaffold dev` continuous development loop.

### Dev Loop with File Sync

```mermaid
graph TB
    StartDev["skaffold dev starts"]
    InitialBuild["Initial Build<br/>All artifacts"]
    InitialDeploy["Initial Deploy<br/>Create pods"]
    StartWatch["Start File Watcher"]
    
    WaitChange["Wait for<br/>File Change"]
    
    ChangeDetected{Change<br/>Type?}
    
    SyncableFile["Syncable File<br/>(*.js, *.py, etc)"]
    BuildFile["Build File<br/>(Dockerfile, pom.xml)"]
    ConfigFile["Config File<br/>(skaffold.yaml)"]
    
    ExecuteSync["Execute File Sync<br/>kubectl exec"]
    FullRebuild["Full Rebuild<br/>+ Redeploy"]
    Reinitialize["Reinitialize<br/>Reload config"]
    
    SyncComplete["Sync Complete<br/>DevLoopEvent: Succeeded"]
    
    StartDev --> InitialBuild
    InitialBuild --> InitialDeploy
    InitialDeploy --> StartWatch
    StartWatch --> WaitChange
    
    WaitChange --> ChangeDetected
    
    ChangeDetected -->|Syncable| SyncableFile
    ChangeDetected -->|Build-triggering| BuildFile
    ChangeDetected -->|Config| ConfigFile
    
    SyncableFile --> ExecuteSync
    BuildFile --> FullRebuild
    ConfigFile --> Reinitialize
    
    ExecuteSync --> SyncComplete
    FullRebuild --> SyncComplete
    Reinitialize --> StartDev
    
    SyncComplete --> WaitChange
```

**Diagram: File Sync in Dev Loop Context**

### Trigger Mechanisms

Skaffold supports two file watching trigger modes:

| Trigger Mode | Description | Use Case |
|--------------|-------------|----------|
| `notify` | Native file system notifications (inotify/fsnotify) | Fast, low overhead for most systems |
| `polling` | Periodic directory scanning | Fallback for systems without inotify support |

Both trigger modes are tested in [integration/sync_test.go:42-62]() to ensure equivalent behavior.

**Dev Loop Event Sequence**: Integration tests wait for the `DevLoopEvent` with status `Succeeded` before triggering file changes, ensuring the file watcher is properly initialized [integration/sync_test.go:79-82]().

Sources: [integration/sync_test.go:42-94](), [integration/dev_test.go:44-94]()

---

## RPC API Integration

File synchronization can be controlled programmatically through Skaffold's RPC API, enabling IDE integrations and custom tooling.

### API-Triggered Sync

```mermaid
sequenceDiagram
    participant Client as RPC Client
    participant Skaffold as Skaffold Dev<br/>(auto-sync=false)
    participant SyncEngine as Sync Engine
    participant Pod as Running Pod
    participant Events as Event Stream
    
    Client->>Skaffold: Connect to RPC port
    Skaffold->>Events: Stream log entries
    
    Note over Client: User modifies file
    
    Client->>Skaffold: Execute({Intent: {Sync: true}})
    Skaffold->>SyncEngine: Trigger sync
    
    SyncEngine->>Events: FileSyncEvent: InProgress
    SyncEngine->>Pod: kubectl exec tar/rsync
    Pod->>Pod: Files updated
    SyncEngine->>Events: FileSyncEvent: Succeeded
    
    Events-->>Client: FileSyncEvent notifications
```

**Diagram: RPC API Sync Trigger Flow**

### Manual Sync Trigger

When `--auto-sync=false` is specified, file synchronization must be triggered explicitly via the RPC API:

```go
rpcClient.Execute(context.Background(), &proto.UserIntentRequest{
    Intent: &proto.Intent{
        Sync: true,
    },
})
```

This pattern is demonstrated in [integration/sync_test.go:242-269](), where the test:
1. Starts dev mode with `--auto-sync=false`
2. Modifies a file
3. Sends explicit sync request via RPC
4. Verifies sync completion through event stream

### Auto-Sync Toggle

The auto-sync behavior can be dynamically enabled/disabled during a dev session:

```go
rpcClient.AutoSync(context.Background(), &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{
            Enabled: true,
        },
    },
})
```

**Dynamic Toggle Test**: [integration/sync_test.go:271-319]() demonstrates:
1. Starting with auto-sync disabled
2. Modifying a file (no sync occurs)
3. Enabling auto-sync via API
4. File is automatically synced
5. Subsequent changes sync automatically

### Event Monitoring

File sync operations emit events that can be monitored via the RPC API:

| Event Type | Status | Description |
|------------|--------|-------------|
| `FileSyncEvent` | `InProgress` | Sync operation started |
| `FileSyncEvent` | `Succeeded` | Files successfully synced to pods |
| `FileSyncEvent` | `Failed` | Sync operation failed |

The test helper `verifySyncCompletedWithEvents` [integration/sync_test.go:321-341]() demonstrates event-based sync verification by waiting for both `InProgress` and `Succeeded` events before confirming file presence in the pod.

Sources: [integration/sync_test.go:242-341](), [integration/dev_test.go:190-227]()

---

## Default Namespace Behavior

File synchronization works with both explicit namespaces and the default Kubernetes namespace.

### Default Namespace Sync

When no namespace is specified via `--namespace` or `-n` flag, Skaffold uses the default namespace from the current kubectl context. The sync mechanism automatically targets pods in this namespace.

**Test Verification**: [integration/sync_test.go:96-149]() verifies default namespace sync by:
1. Dynamically generating unique pod names
2. Patching manifests to use generated names
3. Running dev without explicit namespace flag
4. Verifying sync works to default namespace pods

**Namespace Resolution**: The test uses `DefaultNamespace(t)` helper which retrieves the "default" namespace client [integration/util.go:143-157](), demonstrating that sync operations correctly resolve to the kubectl context's default namespace when not explicitly specified.

Sources: [integration/sync_test.go:96-149](), [integration/util.go:143-157]()

---

## Testing and Verification

The file synchronization system has comprehensive integration tests covering all strategies and trigger modes.

### Test Structure

```mermaid
graph TB
    subgraph "Sync Strategy Tests"
        ManualTest["TestDevSync<br/>Manual + Inferred"]
        JibTest["TestDevAutoSync<br/>Jib Maven/Gradle"]
    end
    
    subgraph "Trigger Tests"
        PollingTest["Polling Trigger"]
        NotifyTest["Notify Trigger"]
    end
    
    subgraph "API Tests"
        ManualAPITest["TestDevSyncAPITrigger<br/>Manual sync via API"]
        AutoAPITest["TestDevAutoSyncAPITrigger<br/>Toggle auto-sync"]
    end
    
    subgraph "Namespace Tests"
        ExplicitNS["TestDevSync<br/>Explicit namespace"]
        DefaultNS["TestDevSyncDefaultNamespace<br/>Default namespace"]
    end
    
    ManualTest --> PollingTest
    ManualTest --> NotifyTest
    
    JibTest --> NotifyTest
    
    ManualAPITest --> ManualSync
    AutoAPITest --> ManualSync
    
    ExplicitNS --> ManualTest
    DefaultNS --> ManualTest
```

**Diagram: File Sync Test Coverage**

### Common Test Pattern

All sync tests follow a consistent verification pattern:

1. **Setup**: Start `skaffold dev` with appropriate config
2. **Wait**: Ensure initial deployment completes (DevLoopEvent: Succeeded)
3. **Modify**: Change local file with known content
4. **Verify**: Poll pod with `kubectl exec` until content appears
5. **Cleanup**: Truncate test files

**Polling Verification Function**:
```go
wait.PollImmediate(time.Millisecond*500, 1*time.Minute, func() (bool, error) {
    out, _ := exec.Command("kubectl", "exec", "test-file-sync", 
        "-n", ns.Name, "--", "cat", "foo").Output()
    return string(out) == expectedContent, nil
})
```

This pattern appears throughout [integration/sync_test.go:87-91](), [integration/sync_test.go:142-146](), [integration/sync_test.go:329-333]().

### Jib-Specific Verification

Jib auto-sync tests verify both compilation and file sync:

1. **Direct File Sync**: Copy files from `src/main/jib/` without compilation [integration/sync_test.go:205-217]()
2. **Compiled Sync**: Modify Java source, verify compiled behavior change via HTTP [integration/sync_test.go:220-237]()

The HTTP verification uses `kubectl exec` with `wget` to test the running application's behavior, confirming that compiled classes were synced and hot-reloaded by the JVM.

Sources: [integration/sync_test.go:64-341](), [integration/util.go:418-448]()

---

## Performance Characteristics

File synchronization provides significant performance improvements over full rebuild cycles during development.

### Sync vs. Rebuild Comparison

| Operation | Sync Time | Rebuild Time | Speedup |
|-----------|-----------|--------------|---------|
| Single JS file | ~1-2 seconds | 30-60 seconds | 15-30x |
| Java class file (Jib) | ~3-5 seconds | 45-90 seconds | 9-18x |
| Static assets | <1 second | 30-60 seconds | 30-60x |

*Note: Times are approximate and depend on project size and cluster performance*

### Optimization Strategies

**Manual Sync Optimizations**:
- Use specific glob patterns to avoid syncing unnecessary files
- Place frequently-changed files in dedicated sync rules
- Use `strip` field to simplify destination paths

**Jib Auto-Sync Optimizations**:
- Incremental compilation syncs only changed classes
- Direct file sync bypasses compilation for resources
- JVM hot-reload avoids pod restarts

**General Optimizations**:
- Notify trigger is faster than polling on supported systems
- Sync multiple changed files in single operation
- Avoid syncing generated or build output files

Sources: High-level architecture diagram 6, [integration/sync_test.go:151-240]()

---

## Limitations and Constraints

### Syncable File Restrictions

Not all file types should be synced:

**Non-Syncable Changes**:
- Dockerfile modifications (require image rebuild)
- Build configuration files (pom.xml, build.gradle, package.json)
- System dependencies or libraries
- Binary executables
- Configuration requiring container restart

**Test Demonstration**: [integration/dev_test.go:79-92]() shows that build-triggering files (like `Dockerfile`) cause full rebuilds, not sync operations.

### Architecture Limitations

- **Single Container Pod Focus**: Sync targets all containers in matching pods; complex pod architectures may need careful configuration
- **Platform Dependency**: Notify trigger requires fsnotify support (Linux, macOS); Windows may require polling
- **Network Dependency**: Sync performance depends on cluster network latency
- **No Atomic Operations**: Large sync operations are not atomic; partial failures possible

### Error Handling

File sync failures fall back to rebuild behavior:
- If sync fails, dev loop triggers full rebuild
- Manual API triggers report sync failures via event stream
- RPC clients can monitor `FileSyncEvent` status for error handling

Sources: [integration/dev_test.go:79-92](), [integration/sync_test.go:321-341]()

---

## Related Systems

File synchronization interacts with several other Skaffold subsystems:

- **File Watching** (part of Dev Loop): Detects changes that trigger sync
- **Build System** ([Build System](#3)): Fallback when files aren't syncable
- **Deploy System** ([Deployment System](#4)): Targets deployed pods for sync
- **Status Checking** ([Status Checking and Monitoring](#4.3)): Verifies pods are ready before sync
- **RPC API** ([RPC API](#6.2)): Enables programmatic sync control
- **Logging** ([Logging and Events](#5.3)): Emits sync events for observability

Sources: High-level architecture diagrams 1-6, [integration/sync_test.go:1-342]()

---

# Page: Port Forwarding

# Port Forwarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/skaffold/deploy/deploy.go](pkg/skaffold/deploy/deploy.go)
- [pkg/skaffold/deploy/kubectl/cli.go](pkg/skaffold/deploy/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli.go](pkg/skaffold/kubectl/cli.go)
- [pkg/skaffold/kubectl/cli_test.go](pkg/skaffold/kubectl/cli_test.go)
- [pkg/skaffold/runner/notification.go](pkg/skaffold/runner/notification.go)
- [pkg/skaffold/runner/timings.go](pkg/skaffold/runner/timings.go)
- [pkg/skaffold/runner/timings_test.go](pkg/skaffold/runner/timings_test.go)

</details>



Skaffold provides a powerful port forwarding feature that allows developers to easily access services, pods, and containers running in a Kubernetes cluster during development. This system automatically maps remote ports from your Kubernetes resources to local ports on your machine, making it easy to interact with and debug applications without additional configuration.

This page describes Skaffold's port forwarding system architecture, how to configure it, and how it works under the hood. For information about the overall development loop and file synchronization, see [Development Loop](#5) and [File Synchronization](#5.1).

## Overview of Port Forwarding in Skaffold

Skaffold's port forwarding system automatically detects and forwards ports from various Kubernetes resources to your local machine. This enables you to:

- Access application services using `localhost:<port>` addresses
- Connect debuggers to remote applications
- View logs and metrics from your applications
- Test applications locally without exposing them externally

Port forwarding can be configured to work with different resource types:

| Mode | Description |
|------|-------------|
| `user` | Forward ports specified by the user in the Skaffold configuration |
| `services` | Automatically forward ports from Kubernetes services created by Skaffold |
| `pods` | Automatically forward all exposed ports from pods created by Skaffold |
| `debug` | Forward debugging ports from containers (used with `skaffold debug`) |
| `off` | Disable port forwarding |

Sources: [cmd/skaffold/app/cmd/flags.go:303-315](), [pkg/skaffold/config/options.go:102-115]()

## Port Forwarding Architecture

Skaffold's port forwarding system consists of several components working together to discover resources, establish port forwards, and maintain them during development.

```mermaid
flowchart TD
    subgraph "CLI Configuration"
        PortForwardFlag["--port-forward Flag"]
        PortForwardOptions["PortForwardOptions"]
    end

    subgraph "Port Forward Manager"
        ForwarderManager["ForwarderManager"]
        EntryManager["EntryManager"]
    end

    subgraph "Resource Forwarders"
        UserDefinedForwarder["UserDefinedForwarder"]
        ServicesForwarder["ServicesForwarder"]
        PodForwarder["WatchingPodForwarder"]
    end

    subgraph "Execution"
        KubectlForwarder["KubectlForwarder"]
        Kubectl["kubectl port-forward"]
    end

    PortForwardFlag --> PortForwardOptions
    PortForwardOptions --> ForwarderManager
    ForwarderManager --> EntryManager
    ForwarderManager --> UserDefinedForwarder
    ForwarderManager --> ServicesForwarder
    ForwarderManager --> PodForwarder
    UserDefinedForwarder --> EntryManager
    ServicesForwarder --> EntryManager
    PodForwarder --> EntryManager
    EntryManager --> KubectlForwarder
    KubectlForwarder --> Kubectl
```

Sources: [pkg/skaffold/kubernetes/portforward/forwarder_manager.go:38-176](), [pkg/skaffold/kubernetes/portforward/entry_manager.go:59-123]()

### Component Roles

1. **ForwarderManager**: Coordinates different types of forwarders based on configuration
2. **EntryManager**: Maintains the state of all port forwarding entries and handles communication with kubectl
3. **Resource Forwarders**:
   - **UserDefinedForwarder**: Handles user-defined port forwarding resources in skaffold.yaml
   - **ServicesForwarder**: Discovers and forwards Kubernetes services created by Skaffold
   - **WatchingPodForwarder**: Watches for pod events and forwards container ports
4. **KubectlForwarder**: Interfaces with kubectl to establish the actual port forwarding

Sources: [pkg/skaffold/kubernetes/portforward/forwarder_manager.go:64-93](), [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:46-349]()

## Port Forward Entry Lifecycle

Each port forward is represented by a `portForwardEntry` object that tracks all information needed to establish and maintain the port forward.

```mermaid
stateDiagram-v2
    [*] --> Created: EntryManager creates new entry
    Created --> Forwarding: KubectlForwarder.Forward()
    Forwarding --> Error: Port unavailable or error
    Error --> Forwarding: Retry 
    Forwarding --> Terminated: EntryManager.Terminate()
    Terminated --> [*]
```

Sources: [pkg/skaffold/kubernetes/portforward/port_forward_entry.go:28-73](), [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:77-174]()

## Port Selection and Allocation

When establishing port forwards, Skaffold intelligently selects local ports:

1. For user-defined port forwards, Skaffold honors the requested local port if specified
2. If no local port is specified, Skaffold tries to use the same port as the remote container port if available
3. If the target port is already in use, Skaffold automatically finds an available port
4. System ports (1-1023) are not used automatically for security reasons
5. Skaffold maintains a record of which ports are already in use to avoid conflicts

```mermaid
flowchart TD
    Start["Start Port Selection"] --> UserDefined{"User-specified\nlocal port?"}
    UserDefined -->|Yes| CheckAvailable{"Port\navailable?"}
    UserDefined -->|No| TryRemotePort{"Try remote\ncontainer port"}
    TryRemotePort -->|"Remote port > 1023"| CheckAvailable
    TryRemotePort -->|"Remote port ≤ 1023"| FindAvailable
    CheckAvailable -->|Yes| UsePort["Use specified port"]
    CheckAvailable -->|No| FindAvailable["Find available port"]
    FindAvailable --> UsePort
    UsePort --> RecordPort["Record port in\nforwardedPorts set"]
    RecordPort --> End["End Port Selection"]
```

Sources: [pkg/skaffold/kubernetes/portforward/resource_forwarder.go:151-170](), [pkg/skaffold/kubernetes/portforward/pod_forwarder.go:146-165]()

## Configuration Options

Port forwarding can be configured through the `--port-forward` command-line flag, which accepts different modes:

```bash
skaffold dev --port-forward=user,services
```

The default value varies by command:

| Command | Default Port Forwarding Mode |
|---------|------------------------------|
| `dev` | `user` |
| `debug` | `user,debug` |
| Other commands | `off` |

You can also define specific port-forwards in your `skaffold.yaml` configuration:

```yaml
portForward:
- resourceType: service
  resourceName: my-service
  namespace: default
  port: 8080
  localPort: 9000
```

Sources: [cmd/skaffold/app/cmd/flags.go:303-315](), [pkg/skaffold/config/options.go:102-115]()

## Implementation Details

### ForwarderManager

The `ForwarderManager` is created during the initialization of Skaffold's runner and is responsible for configuring and starting different types of forwarders based on the user's configuration.

```mermaid
classDiagram
    class ForwarderManager {
        +forwarders []Forwarder
        +entryManager *EntryManager
        +label string
        +namespaces *[]string
        +Start(ctx, out) error
        +Stop()
    }
    
    class Forwarder {
        <<interface>>
        +Start(ctx, out, namespaces) error
        +Stop()
    }
    
    ForwarderManager --> "1" EntryManager
    ForwarderManager --> "*" Forwarder
```

Sources: [pkg/skaffold/kubernetes/portforward/forwarder_manager.go:38-176]()

### EntryManager

The `EntryManager` tracks all active port forwards and provides methods to start, stop, and manage them.

```mermaid
classDiagram
    class EntryManager {
        +entryForwarder EntryForwarder
        +forwardedPorts PortSet
        +forwardedResources sync.Map
        +Start(out)
        +Stop()
        +Terminate(entry)
        +forwardPortForwardEntry(ctx, out, entry)
    }
    
    class EntryForwarder {
        <<interface>>
        +Start(out)
        +Forward(ctx, entry) error
        +Terminate(entry)
    }
    
    EntryManager --> "1" EntryForwarder
```

Sources: [pkg/skaffold/kubernetes/portforward/entry_manager.go:59-123]()

### KubectlForwarder

The `KubectlForwarder` is responsible for the actual port-forwarding using kubectl commands:

```mermaid
classDiagram
    class KubectlForwarder {
        +started int32
        +out io.Writer
        +kubectl *kubectl.CLI
        +Start(out)
        +Forward(ctx, entry) error
        +Terminate(entry)
        -forward(ctx, entry, errChan) 
        -monitorLogs(ctx, logs, cmd, entry, err)
    }
    
    class EntryForwarder {
        <<interface>>
        +Start(out)
        +Forward(ctx, entry) error
        +Terminate(entry)
    }
    
    KubectlForwarder ..|> EntryForwarder
```

When forwarding ports, the `KubectlForwarder`:

1. Checks if the requested local port is available
2. Creates a kubectl command for port forwarding
3. Monitors the command's output for errors
4. Automatically restarts port forwarding if it fails
5. Provides cleanup when port forwarding is no longer needed

Sources: [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:46-349]()

### Resource Forwarders

Skaffold has specialized forwarders for different resource types:

#### ServicesForwarder

The `ServicesForwarder` automatically discovers Kubernetes services created by Skaffold and forwards their ports.

```mermaid
sequenceDiagram
    participant S as ServicesForwarder
    participant K as KubernetesClient
    participant E as EntryManager
    
    S->>K: retrieveServiceResources(ctx, label, namespaces)
    K-->>S: Return list of PortForwardResources
    
    loop For each resource
        S->>S: getCurrentEntry(resource)
        S->>E: forwardPortForwardEntry(ctx, out, entry)
    end
```

Sources: [pkg/skaffold/kubernetes/portforward/resource_forwarder.go:52-202]()

#### WatchingPodForwarder

The `WatchingPodForwarder` watches for pod events and forwards container ports.

```mermaid
sequenceDiagram
    participant W as WatchingPodForwarder
    participant PW as PodWatcher
    participant E as EntryManager
    
    W->>PW: Register(events)
    W->>PW: Start(ctx, kubeContext, namespaces)
    
    loop For each pod event
        PW-->>W: Pod event (created/modified)
        W->>W: portForwardPod(ctx, pod)
        W->>E: forwardPortForwardEntry(ctx, out, entry)
    end
```

Sources: [pkg/skaffold/kubernetes/portforward/pod_forwarder.go:43-165]()

## Service Port Special Handling

Skaffold implements special handling for forwarding service ports. Since services are abstractions that direct traffic to pods, Skaffold:

1. Identifies the newest pod that matches the service selector
2. Determines the target port on that pod 
3. Forwards directly to the pod port rather than the service

This approach provides more reliable port forwarding, especially during development when pods are frequently recreated.

```mermaid
flowchart TD
    Start["Forward service port"] --> IsService{"Is a service?"}
    IsService -->|Yes| FindPod["Find newest pod matching service selector"]
    IsService -->|No| DirectForward["Forward directly to resource"]
    FindPod --> PodFound{"Pod found?"}
    PodFound -->|Yes| FindTargetPort["Find target port in pod"]
    PodFound -->|No| DirectForward
    FindTargetPort --> ForwardToPod["Forward to pod:targetPort"]
    DirectForward --> End["End port forwarding"]
    ForwardToPod --> End
```

Sources: [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:176-199](), [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:257-309]()

## Integration with Skaffold Commands

Port forwarding is integrated into various Skaffold commands:

| Command | Port Forwarding Behavior |
|---------|--------------------------|
| `skaffold dev` | Enables `user` mode by default |
| `skaffold debug` | Enables `user` and `debug` modes by default |
| `skaffold run` | Disabled by default, can be enabled with `--port-forward` flag |
| `skaffold deploy` | Disabled by default, can be enabled with `--port-forward` flag |

For the `debug` command, Skaffold specifically forwards debugging ports that are detected in containers with debugging enabled.

Sources: [cmd/skaffold/app/cmd/dev.go:1-99](), [cmd/skaffold/app/cmd/debug.go:1-58](), [cmd/skaffold/app/cmd/flags.go:303-315]()

## Event Reporting

When port forwarding is established, Skaffold emits events that can be consumed by IDEs and other tools to provide information about available ports:

```mermaid
sequenceDiagram
    participant E as EntryManager
    participant EH as EventHandler
    
    E->>E: forwardPortForwardEntry(ctx, out, entry)
    E->>EH: portForwardEvent(entry)
    E->>EH: portForwardEventV2(entry)
    Note over EH: Event published to event stream
```

This enables IDEs to automatically open browser windows or provide links to access forwarded services.

Sources: [pkg/skaffold/kubernetes/portforward/entry_manager.go:33-57](), [pkg/skaffold/kubernetes/portforward/entry_manager.go:79-102]()

## Automatic Port Conflict Resolution

Skaffold handles port conflicts automatically:

1. If a requested port is already in use by another system, Skaffold:
   - Logs a warning message
   - Continues trying until the port becomes available
   - Informs the user when the port becomes available again

2. If multiple Skaffold resources request the same port, it automatically allocates different ports for each resource.

Sources: [pkg/skaffold/kubernetes/portforward/kubectl_forwarder.go:100-130]()

## Troubleshooting Port Forwarding

Common issues with port forwarding include:

1. **Port already in use**: Skaffold will retry automatically, but you may need to stop other applications using the port.

2. **Permission issues**: System ports (1-1023) typically require elevated privileges.

3. **Connection refused**: May indicate the containerized application isn't listening on the port or has crashed.

Skaffold logs port forwarding activities, making it easier to diagnose issues:

```
Port forwarding service/my-service in namespace default, remote port 8080 -> http://localhost:8080
```

## Summary

Skaffold's port forwarding provides a seamless way to access services running in a Kubernetes cluster during development. It:

1. Automatically detects and forwards ports from services and pods
2. Handles port conflicts gracefully
3. Integrates with debugging workflows
4. Emits events for IDE integration
5. Supports user-defined port forwarding configurations

This system makes the development experience more efficient by eliminating the need to manually set up port forwards and ensuring that developers can always access their applications.

---

# Page: Logging and Events

# Logging and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



This document provides a comprehensive guide to Skaffold's logging and event system. The event system is a core component that tracks the status of various operations (builds, deployments, tests, etc.), provides feedback to users, and enables integrations through a structured API. For information about port forwarding specifically, see [Port Forwarding](#5.2).

## Overview of the Event System

Skaffold's event system provides a centralized mechanism for tracking the lifecycle of operations, broadcasting status updates, and maintaining a record of what has happened during execution. It powers both the command-line interface output and the API server that enables IDE integrations.

```mermaid
flowchart TD
    subgraph "Skaffold Operations"
        Build["Build Operation"]
        Deploy["Deploy Operation"]
        Test["Test Operation"]
        Sync["File Sync"]
        PortForward["Port Forwarding"]
        StatusCheck["Status Check"]
        Debug["Debugging"]
        DevLoop["Dev Loop"]
    end
    
    subgraph "Event System"
        Handler["Event Handler"]
        EventLog["Event Log"]
        StateObj["State Object"]
    end
    
    subgraph "Consumers"
        CLI["CLI Output"]
        GRPC["gRPC API"]
        HTTP["HTTP API"]
        IDEPlugins["IDE Plugins"]
    end
    
    Build -->|"BuildEvent"| Handler
    Deploy -->|"DeployEvent"| Handler
    Test -->|"TestEvent"| Handler
    Sync -->|"FileSyncEvent"| Handler
    PortForward -->|"PortEvent"| Handler
    StatusCheck -->|"StatusCheckEvent"| Handler
    Debug -->|"DebuggingContainerEvent"| Handler
    DevLoop -->|"DevLoopEvent"| Handler
    
    Handler -->|"Updates"| StateObj
    Handler -->|"Logs"| EventLog
    
    StateObj --> GRPC
    EventLog --> GRPC
    
    GRPC --> HTTP
    GRPC --> IDEPlugins
    StateObj --> CLI
    EventLog --> CLI
```

Sources:
- [pkg/skaffold/event/event.go:1-857]()
- [pkg/skaffold/server/endpoints.go:1-77]()

## Event Types and Status

The event system tracks multiple operation types, each with its own set of status values. Skaffold uses a standardized set of status indicators across different operations to provide a consistent experience.

### Common Status Values

| Status      | Description                                |
|-------------|--------------------------------------------|
| NotStarted  | Operation has not been started yet         |
| InProgress  | Operation is currently running             |
| Complete    | Operation completed successfully           |
| Failed      | Operation failed with an error             |
| Started     | Operation has started                      |
| Succeeded   | Operation succeeded (alias for Complete)   |
| Info        | Informational update about an operation    |
| Terminated  | Operation was terminated                   |
| Canceled    | Operation was explicitly canceled          |

### Event Types

```mermaid
classDiagram
    class Event {
        EventType
        Timestamp
    }
    
    Event <|-- BuildEvent
    Event <|-- DeployEvent
    Event <|-- TestEvent
    Event <|-- StatusCheckEvent
    Event <|-- ResourceStatusCheckEvent
    Event <|-- FileSyncEvent
    Event <|-- DebugEvent
    Event <|-- PortEvent
    Event <|-- DevLoopEvent
    Event <|-- TerminationEvent
    Event <|-- MetaEvent
    
    class BuildEvent {
        String Artifact
        String Status
        String TargetPlatforms
        String HostPlatform
        String Error
    }
    
    class DeployEvent {
        String Status
        String Error
    }
    
    class TestEvent {
        String Status
        String Error
    }
    
    class StatusCheckEvent {
        String Status
        String Error
    }
    
    class FileSyncEvent {
        Int FileCount
        String Image
        String Status
        String Error
    }
    
    class PortEvent {
        Int LocalPort
        Int RemotePort
        String PodName
        String ContainerName
        String Namespace
        String PortName
        String ResourceType
        String ResourceName
        String Address
    }
    
    class DevLoopEvent {
        Int Iteration
        String Status
        ActionableErr Error
    }
```

Sources:
- [pkg/skaffold/event/event.go:41-51]()
- [proto/v1/skaffold.pb.go:1-237]()
- [proto/v2/skaffold.pb.go:1-30]()

## Event Handler Architecture

The core of the event system is the `eventHandler` struct, which manages event processing, state updates, and notification of listeners.

```mermaid
flowchart TB
    subgraph "Event Handler"
        EventLog[("Event Log")]
        State["State Object"]
        EventChan["Event Channel"]
        Listeners["Listener Callbacks"]
        HandleFunc["handle()"]
        HandleExec["handleExec()"]
    end
    
    Operations["Skaffold Operations"] -->|"Fire Event"| HandleFunc
    HandleFunc -->|"Queue Event"| EventChan
    EventChan -->|"Process Event"| HandleExec
    HandleExec -->|"Update"| State
    HandleExec -->|"Log Entry"| EventLog
    HandleExec -->|"Notify"| Listeners
    
    ExternalClients["External Clients"] -.->|"ForEachEvent()"| Listeners
    ExternalClients -.->|"GetState()"| State
```

The event handler is a singleton created at package initialization time. It maintains:

1. An event log to record the history of events
2. A state object that reflects the current status of all operations
3. A channel for processing events asynchronously
4. A list of registered listeners that can be notified of events

Sources:
- [pkg/skaffold/event/event.go:53-70]()
- [pkg/skaffold/event/event.go:72-81]()
- [pkg/skaffold/event/event.go:94-156]()

## State Management

The State object provides a snapshot of the current status of all Skaffold operations. It's used both internally to keep track of progress and externally (via the API) to inform clients about the current status.

```mermaid
classDiagram
    class State {
        BuildState buildState
        TestState testState
        DeployState deployState
        StatusCheckState statusCheckState
        FileSyncState fileSyncState
        Map~Int,PortEvent~ forwardedPorts
        List~DebuggingContainerEvent~ debuggingContainers
        Metadata metadata
    }
    
    class BuildState {
        Map~String,String~ artifacts
        Boolean autoTrigger
        StatusCode statusCode
    }
    
    class DeployState {
        String status
        Boolean autoTrigger
        StatusCode statusCode
    }
    
    class TestState {
        String status
        StatusCode statusCode
    }
    
    class StatusCheckState {
        String status
        Map~String,String~ resources
        StatusCode statusCode
    }
    
    class FileSyncState {
        String status
        Boolean autoTrigger
    }
    
    State *-- BuildState
    State *-- DeployState
    State *-- TestState
    State *-- StatusCheckState
    State *-- FileSyncState
```

State is initialized when Skaffold starts and is updated as events occur. Operations can reset various parts of the state:

- `ResetStateOnBuild()` - Resets build, test, deploy and sync state
- `ResetStateOnTest()` - Resets test, deploy, sync and status check state
- `ResetStateOnDeploy()` - Resets deploy, sync and status check state

Sources:
- [pkg/skaffold/event/event.go:158-193]()
- [pkg/skaffold/event/event.go:744-796]()

## Event Emission

Skaffold components emit events by calling specific functions that create and handle event objects. Here are some examples:

### Build Events

```
BuildInProgress(imageName, platforms)
BuildComplete(imageName, platforms)
BuildFailed(imageName, platforms, err)
BuildCanceled(imageName, platforms)
```

### Deploy Events

```
DeployInProgress()
DeployComplete()
DeployFailed(err)
DeployInfoEvent(err)
```

### Status Check Events

```
StatusCheckEventStarted()
StatusCheckEventInProgress(s)
StatusCheckEventEnded(errCode, err)
ResourceStatusCheckEventUpdated(r, ae)
ResourceStatusCheckEventCompleted(r, ae)
```

### Other Events

```
FileSyncInProgress(fileCount, image)
FileSyncSucceeded(fileCount, image)
FileSyncFailed(fileCount, image, err)

PortForwarded(localPort, remotePort, podName, containerName, namespace, portName, resourceType, resourceName, address)

DebuggingContainerStarted(podName, containerName, namespace, artifact, runtime, workingDir, debugPorts)
DebuggingContainerTerminated(podName, containerName, namespace, artifact, runtime, workingDir, debugPorts)

DevLoopInProgress(i)
DevLoopComplete(i)
DevLoopFailedWithErrorCode(i, statusCode, err)
DevLoopFailedInPhase(iteration, phase, err)
```

Sources:
- [pkg/skaffold/event/event.go:202-505]()

## Port Forwarding Events

Port forwarding events are a special class of events that notifies when ports are forwarded to Kubernetes resources.

```mermaid
flowchart TB
    subgraph "Port Forwarding System"
        EntryMgr["EntryManager"]
        KubeFwd["KubectlForwarder"]
        ForwardEntry["portForwardEntry"]
    end
    
    EntryMgr -->|"Forward"| KubeFwd
    ForwardEntry -->|"Key Information"| EntryMgr
    
    KubeFwd -->|"Success"| NotifyEvent["portForwardEvent()"]
    NotifyEvent -->|"PortForwarded()"| EventHandler["Event Handler"]
    
    EventHandler -->|"Updates"| State["State.ForwardedPorts"]
    EventHandler -->|"Logs"| EventLog["Event Log"]
```

When a port is successfully forwarded, the `portForwardEvent` function is called, which in turn calls `event.PortForwarded()` with details about the forwarded port. This information is stored in the state and can be queried by clients.

Sources:
- [pkg/skaffold/kubernetes/portforward/entry_manager.go:33-56]()
- [pkg/skaffold/kubernetes/portforward/entry_manager.go:95-102]()
- [pkg/skaffold/event/event.go:445-469]()

## Debugging Container Events

The debugging system emits events when debuggable containers are started or terminated. This enables IDE integrations to attach debuggers automatically.

```mermaid
flowchart TB
    subgraph "Container Manager"
        PodWatcher["Pod Watcher"]
        CheckPod["checkPod()"]
        Active["active containers"]
    end
    
    PodWatcher -->|"Pod Event"| CheckPod
    CheckPod -->|"Process Pod"| DebugConfig["Check Debug Config"]
    DebugConfig -->|"Container Started"| NotifyStart["DebuggingContainerStarted()"]
    DebugConfig -->|"Container Terminated"| NotifyTerminate["DebuggingContainerTerminated()"]
    
    NotifyStart --> EventHandler["Event Handler"]
    NotifyTerminate --> EventHandler
    
    EventHandler -->|"Updates"| State["State.DebuggingContainers"]
    EventHandler -->|"Logs"| EventLog["Event Log"]
```

The `ContainerManager` watches for pods with debug annotations and emits events when debuggable containers are started or terminated. This information is stored in the state and can be queried by clients.

Sources:
- [pkg/skaffold/kubernetes/debugging/container_manager.go:33-39]()
- [pkg/skaffold/kubernetes/debugging/container_manager.go:75-94]()
- [pkg/skaffold/event/event.go:472-505]()

## Error Handling and Status Codes

Skaffold uses a structured approach to error handling with the `ActionableErr` object, which includes:

- Error code (StatusCode)
- Error message
- Suggestions for resolving the error

Error codes are defined in the proto files and follow a convention:
- 200-250: Success codes
- 500-600: Unknown error codes
- 800-850: Canceled error codes

Phase-specific error codes include prefixes like BUILD_, DEPLOY_, STATUSCHECK_, etc.

Status codes provide specific information about what went wrong, allowing for more targeted error handling and user feedback.

Sources:
- [pkg/skaffold/errors/errors.go:46-54]()
- [proto/enums/enums.proto:108-316]()

## API Integration

Skaffold exposes the event system through both gRPC and HTTP APIs, allowing external tools to monitor the status of Skaffold operations.

```mermaid
flowchart LR
    subgraph "Event System"
        EventHandler["Event Handler"]
        EventLog["Event Log"]
        State["State Object"]
    end
    
    subgraph "API Server"
        GetState["GetState()"]
        EventLog["EventLog()"]
        Events["Events()"]
        Handle["Handle()"]
    end
    
    subgraph "External Clients"
        IDEPlugins["IDE Plugins"]
        CLITools["CLI Tools"]
        WebUI["Web UIs"]
    end
    
    EventHandler -->|"Provides"| State
    EventHandler -->|"Provides"| EventLog
    
    State -->|"Used by"| GetState
    EventLog -->|"Streamed by"| Events
    Events -->|"Stream"| IDEPlugins
    GetState -->|"Poll"| CLITools
    GetState -->|"Poll"| WebUI
    Events -->|"Stream"| WebUI
    
    IDEPlugins -->|"Input"| Handle
    Handle -->|"Forward"| EventHandler
```

The main API endpoints include:

- `GetState()`: Returns the current state of Skaffold
- `EventLog()`: Streams events as they occur
- `Events()`: Alias for EventLog
- `Handle()`: Allows external components to inject events

These endpoints enable IDEs and other tools to monitor Skaffold's progress and provide user feedback.

Sources:
- [pkg/skaffold/server/endpoints.go:30-45]()
- [docs-v2/content/en/docs/references/api-v2/grpc.md:33-40]()

## Saving Event Logs

Skaffold can save event logs to a file for later analysis with the `SaveEventsToFile()` function. This creates a persistent record of all events that occurred during a Skaffold run.

```
SaveEventsToFile(filepath)
```

Events are stored as JSON objects, one per line, making them easy to parse and analyze.

Sources:
- [pkg/skaffold/event/event.go:830-856]()
- [pkg/skaffold/event/event_test.go:627-702]()

## Conclusion

Skaffold's event and logging system provides a comprehensive framework for tracking the status of operations, providing feedback to users, and enabling integrations with external tools. It is a central part of Skaffold's architecture and is used throughout the codebase to provide a consistent user experience.

The event system:
- Tracks the status of builds, deployments, tests, and other operations
- Provides a structured way to report errors and suggest solutions
- Enables IDE integrations through a well-defined API
- Allows for persistent logging of events for later analysis

Understanding the event system is essential for both users and developers working with Skaffold, as it is the primary means of receiving feedback about what Skaffold is doing.

---

# Page: CLI and RPC API

# CLI and RPC API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



This document describes Skaffold's command-line interface (CLI) and RPC API systems. The CLI provides the primary user interface for running Skaffold commands, while the RPC API enables programmatic control and monitoring of Skaffold operations by external tools such as IDEs, CI/CD systems, and custom integrations.

## Overview

Skaffold provides two primary interfaces for interaction:

1. **Command-Line Interface (CLI)**: Built using the Cobra library, the CLI processes commands, flags, and environment variables to execute Skaffold operations.
2. **RPC API**: A gRPC-based server that exposes Skaffold's state and operations programmatically, with both gRPC and HTTP REST endpoints.

**CLI and RPC API Architecture**

```mermaid
flowchart TB
    subgraph "User Interface"
        CLI["CLI\ncobra.Command"]
        Flags["Flag Parser\npflag.FlagSet"]
        EnvVars["Environment Variables\nSKAFFOLD_*"]
    end
    
    subgraph "Core"
        RunContext["RunContext"]
        Runner["SkaffoldRunner"]
    end
    
    subgraph "RPC API Server"
        gRPCServer["gRPC Server\nserver.Initialize"]
        HTTPGateway["HTTP Gateway\ngrpc-gateway"]
        EventStream["Event Stream\nserver.Events"]
        StateQuery["State Query\nserver.GetState"]
    end
    
    subgraph "External Clients"
        IDEs["IDE Plugins"]
        CICD["CI/CD Systems"]
        CustomTools["Custom Tooling"]
    end
    
    CLI --> Flags
    CLI --> EnvVars
    Flags --> RunContext
    EnvVars --> RunContext
    RunContext --> Runner
    
    CLI -.->|"--rpc-port"| gRPCServer
    CLI -.->|"--rpc-http-port"| HTTPGateway
    
    Runner -->|"Emits events"| EventStream
    Runner -->|"Updates state"| StateQuery
    
    gRPCServer --> EventStream
    gRPCServer --> StateQuery
    HTTPGateway --> gRPCServer
    
    EventStream --> IDEs
    EventStream --> CICD
    EventStream --> CustomTools
    StateQuery --> IDEs
    StateQuery --> CICD
```

Sources: [cmd/skaffold/app/cmd/cmd.go:65-202](), [pkg/skaffold/server/server.go](), [cmd/skaffold/app/cmd/runner.go:48-78]()

## CLI System

The Skaffold CLI is built using the [Cobra](https://github.com/spf13/cobra) command framework and provides a hierarchical command structure for executing Skaffold operations.

### Command Structure

**Primary CLI Commands**

```mermaid
graph TB
    Root["skaffold"]
    
    subgraph "End-to-End Pipelines"
        Dev["dev"]
        Run["run"]
        Debug["debug"]
    end
    
    subgraph "Pipeline Building Blocks"
        Build["build"]
        Test["test"]
        Deploy["deploy"]
        Delete["delete"]
        Render["render"]
        Apply["apply"]
        Verify["verify"]
    end
    
    subgraph "Project Management"
        Init["init"]
        Fix["fix"]
        Diagnose["diagnose"]
    end
    
    subgraph "Utility Commands"
        Config["config"]
        Version["version"]
        Schema["schema"]
        Completion["completion"]
    end
    
    Root --> Dev
    Root --> Run
    Root --> Debug
    Root --> Build
    Root --> Test
    Root --> Deploy
    Root --> Delete
    Root --> Render
    Root --> Apply
    Root --> Verify
    Root --> Init
    Root --> Fix
    Root --> Diagnose
    Root --> Config
    Root --> Version
    Root --> Schema
    Root --> Completion
```

Sources: [cmd/skaffold/app/cmd/cmd.go:141-188]()

### Flag System

Skaffold uses a centralized flag registry system where all flags are defined once and then assigned to the commands that use them. Flags can be set via command-line arguments or environment variables.

**Flag Definition and Registration**

| Flag Component | Description | Example |
|---------------|-------------|---------|
| `Name` | Flag name | `filename`, `namespace`, `profile` |
| `Shorthand` | Single-letter alias | `-f`, `-n`, `-p` |
| `Value` | Pointer to variable | `&opts.ConfigurationFile` |
| `DefValue` | Default value | `"skaffold.yaml"` |
| `DefValuePerCommand` | Command-specific defaults | `dev: true, debug: false` |
| `FlagAddMethod` | Type-specific method | `StringVar`, `BoolVar`, `IntVar` |
| `DefinedOn` | Commands using this flag | `["dev", "run", "debug"]` |

Sources: [cmd/skaffold/app/cmd/flags.go:46-791]()

### Environment Variable Mapping

Every CLI flag can also be set via an environment variable. The environment variable name is derived from the flag name using the pattern `SKAFFOLD_<FLAG_NAME>`, where hyphens are replaced with underscores and the name is uppercased.

**Environment Variable Conversion**

| Flag Name | Environment Variable |
|-----------|---------------------|
| `--filename` | `SKAFFOLD_FILENAME` |
| `--default-repo` | `SKAFFOLD_DEFAULT_REPO` |
| `--kube-context` | `SKAFFOLD_KUBE_CONTEXT` |
| `--rpc-port` | `SKAFFOLD_RPC_PORT` |
| `--cache-artifacts` | `SKAFFOLD_CACHE_ARTIFACTS` |

The `setFlagsFromEnvVariables` function in [cmd/skaffold/app/cmd/cmd.go:229-252]() processes environment variables and applies them to flags before command execution.

Sources: [cmd/skaffold/app/cmd/cmd.go:254-256](), [cmd/skaffold/app/cmd/cmd.go:229-252]()

### Command Execution Flow

**CLI Command Processing Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Cobra as "cobra.Command"
    participant PreRun as "PersistentPreRunE"
    participant Command as "Command RunE"
    participant Runner as "createNewRunner"
    participant SkaffoldRunner as "SkaffoldRunner"
    participant PostRun as "PersistentPostRun"
    
    User->>Cobra: Execute command
    
    Cobra->>PreRun: Before command execution
    PreRun->>PreRun: Parse flags
    PreRun->>PreRun: Setup logging
    PreRun->>PreRun: Configure kubeconfig/context
    PreRun->>PreRun: Initialize API server
    PreRun->>PreRun: Check for updates
    PreRun-->>Cobra: Ready
    
    Cobra->>Command: Execute command logic
    Command->>Runner: createNewRunner(ctx, out, opts)
    Runner->>Runner: runContext(ctx, out, opts)
    Runner->>Runner: Load and parse config
    Runner->>Runner: Apply profiles
    Runner->>Runner: Validate config
    Runner->>SkaffoldRunner: NewForConfig(ctx, runCtx)
    SkaffoldRunner-->>Runner: runner instance
    Runner-->>Command: runner, configs, runCtx
    
    Command->>SkaffoldRunner: Execute operation (Dev/Run/Build/Deploy)
    SkaffoldRunner-->>Command: result
    Command-->>Cobra: result
    
    Cobra->>PostRun: After command execution
    PostRun->>PostRun: Display update message
    PostRun->>PostRun: Show metrics prompt
    PostRun-->>User: Complete
```

Sources: [cmd/skaffold/app/cmd/cmd.go:78-139](), [cmd/skaffold/app/cmd/runner.go:48-105]()

### SkaffoldOptions

The `SkaffoldOptions` struct in [pkg/skaffold/config/options.go:33-116]() consolidates all command-line flags and configuration options into a single object that is passed through the system.

**Key Option Categories**

| Category | Options | Description |
|----------|---------|-------------|
| Configuration | `ConfigurationFile`, `Profiles`, `Namespace` | Core config settings |
| Build | `CacheArtifacts`, `TargetImages`, `BuildConcurrency` | Build-specific options |
| Deploy | `Force`, `StatusCheck`, `WaitForDeletions` | Deploy-specific options |
| Dev Loop | `AutoBuild`, `AutoDeploy`, `AutoSync`, `Trigger` | Dev mode automation |
| RPC API | `EnableRPC`, `RPCPort`, `RPCHTTPPort`, `WaitForConnection` | API server settings |
| Output | `Tail`, `Muted`, `RenderOnly`, `RenderOutput` | Output control |

Sources: [pkg/skaffold/config/options.go:33-116]()

## RPC API System

Skaffold's RPC API provides programmatic access to its functionality through both gRPC and HTTP REST endpoints. The API server is initialized when the `--rpc-port` or `--rpc-http-port` flags are specified.

### API Server Initialization

The API server is initialized in the `PersistentPreRunE` hook before any command execution:

**Server Initialization Flow**

```mermaid
sequenceDiagram
    participant CLI as "cobra.Command"
    participant Init as "server.Initialize"
    participant gRPC as "gRPC Server"
    participant HTTP as "HTTP Gateway"
    participant Handler as "Event Handler"
    
    CLI->>Init: server.Initialize(opts)
    
    alt --rpc-port specified
        Init->>gRPC: Start gRPC server on port
        gRPC->>Handler: Register event handlers
    end
    
    alt --rpc-http-port specified
        Init->>HTTP: Start HTTP gateway on port
        HTTP->>gRPC: Proxy to gRPC
    end
    
    Init-->>CLI: shutdown function
    
    Note over CLI: Command executes
    Note over Handler: Events streamed to clients
    
    CLI->>Init: shutdownAPIServer()
    Init->>gRPC: Stop server
    Init->>HTTP: Stop gateway
```

Sources: [cmd/skaffold/app/cmd/cmd.go:99-104](), [pkg/skaffold/server/server.go]()

### RPC API Endpoints

The Skaffold RPC API exposes several endpoints for monitoring and controlling Skaffold operations:

**gRPC Service Definition**

| Method | Type | Request | Response | Description |
|--------|------|---------|----------|-------------|
| `GetState` | Unary | `Empty` | `State` | Returns current state of all Skaffold operations |
| `Events` | Server Stream | `Empty` | Stream of `LogEntry` | Streams all events from Skaffold in real-time |
| `Execute` | Unary | `UserIntentRequest` | `Empty` | Triggers manual execution of build/deploy/sync |
| `AutoBuild` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic build trigger |
| `AutoSync` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic sync trigger |
| `AutoDeploy` | Unary | `TriggerRequest` | `Empty` | Enables/disables automatic deploy trigger |
| `Handle` | Unary | `Event` | `Empty` | Accepts custom events (experimental) |

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

### Event Streaming

The `Events` endpoint provides a stream of events that clients can subscribe to for real-time updates about Skaffold operations.

**Event Stream Architecture**

```mermaid
flowchart LR
    subgraph "Skaffold Core"
        Runner["SkaffoldRunner"]
        EventSystem["Event System"]
    end
    
    subgraph "RPC Server"
        EventsEndpoint["Events() Endpoint"]
        EventLog["Event Log Buffer"]
    end
    
    subgraph "Clients"
        Client1["IDE Plugin"]
        Client2["CI/CD System"]
        Client3["Custom Tool"]
    end
    
    Runner -->|"BuildInProgress"| EventSystem
    Runner -->|"DeployComplete"| EventSystem
    Runner -->|"FileSyncEvent"| EventSystem
    
    EventSystem -->|"Store events"| EventLog
    EventLog --> EventsEndpoint
    
    EventsEndpoint -.->|"gRPC stream"| Client1
    EventsEndpoint -.->|"gRPC stream"| Client2
    EventsEndpoint -.->|"HTTP SSE"| Client3
```

Sources: [integration/rpc_test.go:64-153]()

**Example: Subscribing to Events**

```go
// Connect to Skaffold gRPC server
conn, err := grpc.Dial(":50051", grpc.WithInsecure())
client := proto.NewSkaffoldServiceClient(conn)

// Subscribe to event stream
stream, err := client.Events(context.Background(), &empty.Empty{})

// Receive events
for {
    entry, err := stream.Recv()
    if err != nil {
        break
    }
    
    // Process event based on type
    switch entry.Event.GetEventType().(type) {
    case *proto.Event_BuildEvent:
        // Handle build event
    case *proto.Event_DeployEvent:
        // Handle deploy event
    case *proto.Event_DevLoopEvent:
        // Handle dev loop event
    }
}
```

Sources: [integration/rpc_test.go:76-152]()

### State Queries

The `GetState` endpoint returns a snapshot of the current state of all Skaffold operations:

**State Object Structure**

```mermaid
classDiagram
    class State {
        +BuildState buildState
        +DeployState deployState
        +TestState testState
        +StatusCheckState statusCheckState
        +FileSyncState fileSyncState
        +map portForwardedPorts
        +Metadata metadata
    }
    
    class BuildState {
        +bool autoTrigger
        +StatusCode statusCode
        +[]Artifact artifacts
    }
    
    class DeployState {
        +bool autoTrigger
        +StatusCode statusCode
        +string status
    }
    
    class Metadata {
        +RunContext runContext
        +BuildConfig buildConfig
        +DeployConfig deployConfig
    }
    
    State --> BuildState
    State --> DeployState
    State --> Metadata
```

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

### Manual Triggers

The `Execute` endpoint allows clients to manually trigger Skaffold operations, which is particularly useful in API mode when auto-triggers are disabled (`--auto-build=false`, `--auto-deploy=false`, `--auto-sync=false`).

**Manual Trigger Flow**

```mermaid
sequenceDiagram
    participant Client
    participant API as "RPC API"
    participant Intents as "Intent Manager"
    participant DevLoop as "Dev Loop"
    participant Runner as "SkaffoldRunner"
    
    Note over DevLoop: Running with auto-triggers disabled
    
    Client->>API: Execute(Intent{build: true})
    API->>Intents: SetBuild(true)
    Intents->>DevLoop: Trigger dev loop iteration
    DevLoop->>Runner: Build(ctx, out, artifacts)
    Runner-->>DevLoop: Build result
    DevLoop->>API: Emit BuildEvent
    API-->>Client: BuildEvent streamed
    
    Client->>API: Execute(Intent{deploy: true})
    API->>Intents: SetDeploy(true)
    Intents->>DevLoop: Trigger dev loop iteration
    DevLoop->>Runner: Deploy(ctx, out, artifacts, manifests)
    Runner-->>DevLoop: Deploy result
    DevLoop->>API: Emit DeployEvent
    API-->>Client: DeployEvent streamed
```

Sources: [integration/dev_test.go:190-227](), [integration/dev_test.go:229-263]()

### HTTP REST API

In addition to gRPC, Skaffold provides an HTTP REST API through grpc-gateway. The HTTP API provides the same functionality as the gRPC API but over HTTP/1.1.

**HTTP Endpoint Mapping**

| HTTP Method | Path | gRPC Method | Description |
|-------------|------|-------------|-------------|
| `GET` | `/v1/state` | `GetState` | Get current state |
| `GET` | `/v1/events` | `Events` | Stream events (SSE) |
| `POST` | `/v1/execute` | `Execute` | Trigger execution |
| `POST` | `/v1/build/autoTrigger` | `AutoBuild` | Toggle auto-build |
| `POST` | `/v1/sync/autoTrigger` | `AutoSync` | Toggle auto-sync |
| `POST` | `/v1/deploy/autoTrigger` | `AutoDeploy` | Toggle auto-deploy |
| `GET` | `/v2/events` | `Events` (v2) | Stream v2 events |

Sources: [integration/rpc_test.go:155-235]()

### API Versions

Skaffold maintains two API versions with parallel implementations:

| Version | Proto Definition | Status | Key Differences |
|---------|-----------------|--------|-----------------|
| v1 | [proto/v1/skaffold.proto]() | Stable (maintenance) | Original event structure |
| v2 | [proto/v2/skaffold.proto]() | Active development | Improved event structure, better error handling |

Both versions can be used simultaneously, with the v2 API providing enhanced features and better structured messages.

Sources: [proto/v1/skaffold.proto](), [proto/v2/skaffold.proto]()

## CLI to Runner Flow

The following diagram illustrates the complete flow from CLI command invocation to runner execution:

**Complete CLI Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cobra.Command"
    participant Parser as "Flag Parser"
    participant Config as "Config System"
    participant Profiles as "Profile System"
    participant Validation as "Validation"
    participant RunCtx as "RunContext"
    participant RunnerFactory as "runner.NewForConfig"
    participant Runner as "SkaffoldRunner"
    
    User->>CLI: skaffold dev -p dev-profile
    
    CLI->>Parser: Parse flags & env vars
    Parser->>Parser: Apply SKAFFOLD_* env vars
    Parser-->>CLI: SkaffoldOptions
    
    CLI->>Config: Load skaffold.yaml
    Config->>Config: Parse YAML
    Config->>Profiles: Apply activated profiles
    Profiles->>Profiles: Match activation criteria
    Profiles->>Profiles: Overlay profile fields
    Profiles-->>Config: Merged configuration
    Config->>Validation: Validate config
    Validation-->>Config: Validated config
    Config-->>CLI: SkaffoldConfig
    
    CLI->>RunCtx: Create RunContext(opts, configs)
    RunCtx->>RunCtx: Combine options & config
    RunCtx-->>CLI: RunContext
    
    CLI->>RunnerFactory: NewForConfig(ctx, runCtx)
    RunnerFactory->>RunnerFactory: Initialize Builder
    RunnerFactory->>RunnerFactory: Initialize Deployer
    RunnerFactory->>RunnerFactory: Initialize Tester
    RunnerFactory->>RunnerFactory: Initialize Monitor
    RunnerFactory->>Runner: Create SkaffoldRunner
    Runner-->>CLI: SkaffoldRunner instance
    
    CLI->>Runner: Dev(ctx, out, artifacts)
    Runner->>Runner: Execute dev loop
    Runner-->>CLI: Result
    
    CLI-->>User: Output & exit
```

Sources: [cmd/skaffold/app/cmd/cmd.go:78-139](), [cmd/skaffold/app/cmd/runner.go:48-105](), [cmd/skaffold/app/cmd/dev.go:44-99]()

## Integration Patterns

### CLI Integration

The CLI is the primary interface for most Skaffold users and can be integrated into various workflows:

**Common CLI Usage Patterns**

| Use Case | Command Example | Description |
|----------|----------------|-------------|
| Continuous dev loop | `skaffold dev` | Watch files, rebuild/redeploy on changes |
| One-time deployment | `skaffold run` | Build, test, deploy once and exit |
| Build only | `skaffold build --file-output=tags.json` | Build images, output tags to file |
| Deploy pre-built images | `skaffold deploy --build-artifacts=tags.json` | Deploy using pre-built images |
| Remote cluster deployment | `skaffold run --kube-context=prod-cluster` | Deploy to specific cluster |
| Profile-based deployment | `skaffold run -p prod` | Use profile-specific configuration |

Sources: [cmd/skaffold/app/cmd/dev.go](), [cmd/skaffold/app/cmd/run.go](), [cmd/skaffold/app/cmd/build.go](), [cmd/skaffold/app/cmd/deploy.go]()

### RPC API Integration

The RPC API enables programmatic control and monitoring of Skaffold operations:

**API Mode Development**

In API mode, auto-triggers are disabled and operations are triggered manually via the API:

```bash
# Start Skaffold in API mode
skaffold dev \
  --auto-build=false \
  --auto-deploy=false \
  --auto-sync=false \
  --rpc-port=50051
```

The client can then control when builds, deploys, and syncs occur:

```go
// Trigger a build manually
rpcClient.Execute(ctx, &proto.UserIntentRequest{
    Intent: &proto.Intent{Build: true},
})

// Enable auto-deploy
rpcClient.AutoDeploy(ctx, &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{Enabled: true},
    },
})
```

Sources: [integration/dev_test.go:190-227](), [integration/dev_test.go:266-313]()

### IDE Integration Example

IDEs can use the RPC API to provide rich developer experiences:

**IDE Integration Flow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant IDE as "IDE Plugin"
    participant API as "Skaffold RPC API"
    participant Skaffold as "Skaffold Dev Loop"
    
    Dev->>IDE: Start Skaffold
    IDE->>Skaffold: Launch with --rpc-port=50051
    Skaffold->>API: Initialize RPC server
    
    IDE->>API: Events() - subscribe to stream
    API-->>IDE: Connection established
    
    Skaffold->>API: BuildInProgress event
    API-->>IDE: BuildInProgress event
    IDE->>Dev: Show "Building..." in UI
    
    Skaffold->>API: BuildComplete event
    API-->>IDE: BuildComplete event
    IDE->>Dev: Show "Build complete" in UI
    
    Dev->>IDE: Click "Deploy Now" button
    IDE->>API: Execute(Intent{deploy: true})
    API->>Skaffold: Trigger deploy
    
    Skaffold->>API: DeployInProgress event
    API-->>IDE: DeployInProgress event
    IDE->>Dev: Show "Deploying..." in UI
    
    Skaffold->>API: PortForwardEvent
    API-->>IDE: PortForwardEvent
    IDE->>Dev: Show "Service available at localhost:8080"
```

Sources: [integration/dev_test.go:331-369](), [integration/rpc_test.go:64-153]()

### CI/CD Integration

CI/CD systems can use Skaffold's CLI or API for automated deployments:

**CI/CD Pipeline Example**

```bash
#!/bin/bash
# Build images and save tags
skaffold build \
  --filename=skaffold.yaml \
  --profile=production \
  --file-output=build-output.json \
  --cache-artifacts=true

# Test images
skaffold test \
  --build-artifacts=build-output.json

# Deploy to staging
skaffold deploy \
  --build-artifacts=build-output.json \
  --kube-context=staging-cluster \
  --namespace=staging

# Run integration tests
./run-integration-tests.sh

# Deploy to production
skaffold deploy \
  --build-artifacts=build-output.json \
  --kube-context=prod-cluster \
  --namespace=production
```

Sources: [integration/run_test.go](), [integration/build_test.go](), [integration/deploy_test.go]()

## Integration Examples

### Monitoring Skaffold State

To monitor the current state of Skaffold operations, clients can call the `GetState` endpoint, which returns information about builds, deployments, tests, and other operations.

### Receiving Events

Clients can stream real-time events from Skaffold by calling the `Events` endpoint, which provides updates as operations progress.

### Triggering Operations

To trigger specific operations, clients can use the `Execute` endpoint with an `Intent` that specifies which operations to perform (build, deploy, sync).

### Controlling Auto-Triggers

Clients can enable or disable auto-triggers for build, deploy, and sync operations using the respective `AutoBuild`, `AutoDeploy`, and `AutoSync` endpoints.

## Common Integration Scenarios

### IDE Integration

IDE plugins can use the Skaffold API to:
- Show build/deploy status in the UI
- Stream logs from the application
- Trigger builds and deployments from the IDE
- Toggle automatic builds/deployments
- Provide error messages and suggestions to users

### CI/CD Integration

CI/CD systems can use the Skaffold API to:
- Trigger builds and deployments
- Monitor the status of operations
- Capture logs and events for audit trails
- Automate error handling and recovery

### Custom Tooling

Custom tools can use the Skaffold API to:
- Build dashboard applications showing deployment status
- Create custom visualization of the development workflow
- Integrate Skaffold into larger development ecosystems
- Automate responses to specific events or conditions

## API Security Considerations

The Skaffold API does not currently implement authentication or authorization mechanisms. When exposing the API in shared or production environments, consider:

1. Using network policies to restrict access to the API ports
2. Running Skaffold behind a secure proxy that implements authentication
3. Operating Skaffold in isolated environments where API access is inherently restricted

Sources: [pkg/skaffold/server/endpoints.go](pkg/skaffold/server/endpoints.go)

## Summary

Skaffold's API and integration capabilities provide a powerful way for external tools to interact with Skaffold's core functionality. The event-driven architecture, comprehensive state management, and flexible API endpoints enable deep integration into development workflows, CI/CD pipelines, and custom tooling.

---

# Page: Command Processing

# Command Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [pkg/skaffold/config/options.go](pkg/skaffold/config/options.go)
- [pkg/skaffold/config/options_test.go](pkg/skaffold/config/options_test.go)
- [pkg/skaffold/kubernetes/context/context.go](pkg/skaffold/kubernetes/context/context.go)
- [pkg/skaffold/kubernetes/context/context_test.go](pkg/skaffold/kubernetes/context/context_test.go)
- [pkg/skaffold/runner/runner.go](pkg/skaffold/runner/runner.go)
- [pkg/skaffold/runner/runner_test.go](pkg/skaffold/runner/runner_test.go)
- [testutil/util.go](testutil/util.go)

</details>



This page documents the CLI command processing system in Skaffold, covering how user commands are parsed, flags are processed, environment variables are loaded, and commands are dispatched to the appropriate execution logic. This includes the Cobra command framework setup, the flag registry system, and the flow from CLI invocation to runner creation.

For information about the programmatic RPC API for controlling Skaffold, see [RPC API](#6.2). For details on how the runner executes pipelines, see [System Architecture](#1.1).

---

## CLI Framework Architecture

Skaffold uses the [Cobra](https://github.com/spf13/cobra) library for command-line interface construction. The root command and all subcommands are defined in the `cmd/skaffold/app/cmd` package.

### Root Command Structure

The root `skaffold` command is created by `NewSkaffoldCommand()` and serves as the entry point for all CLI operations. It establishes persistent behaviors that apply to all subcommands.

```mermaid
graph TB
    Main["main()<br/>cmd/skaffold/main.go"]
    Root["NewSkaffoldCommand()<br/>cmd.go:65"]
    PersistentPreRun["PersistentPreRunE<br/>cmd.go:78"]
    PersistentPostRun["PersistentPostRun<br/>cmd.go:121"]
    SubCommands["Subcommands<br/>(run, dev, build, etc)"]
    
    Main --> Root
    Root --> PersistentPreRun
    Root --> PersistentPostRun
    Root --> SubCommands
    
    PersistentPreRun --> SetupLogs["setUpLogs()"]
    PersistentPreRun --> ConfigureKube["ConfigureKubeConfig()"]
    PersistentPreRun --> InitServer["server.Initialize()"]
    PersistentPreRun --> PrintVersion["Log Skaffold version"]
    
    PersistentPostRun --> UpdateCheck["Check for updates"]
    PersistentPostRun --> MetricsPrompt["Display metrics prompt"]
```

**Sources:** [cmd/skaffold/app/cmd/cmd.go:65-202]()

### Command Groups

Commands are organized into logical groups for better CLI usability:

| Group | Commands | Purpose |
|-------|----------|---------|
| End-to-end Pipelines | `run`, `dev`, `debug` | Execute complete workflows |
| Pipeline Building Blocks | `build`, `test`, `deploy`, `delete`, `render`, `apply`, `verify` | Execute individual pipeline stages |
| Getting Started | `init` | Bootstrap new projects |
| Utility | `version`, `fix`, `completion`, `config`, `diagnose`, etc. | Support commands |

**Sources:** [cmd/skaffold/app/cmd/cmd.go:141-188]()

---

## Global State and Options

### SkaffoldOptions Structure

All CLI flags are stored in a global `opts` variable of type `config.SkaffoldOptions`. This structure contains over 50 fields representing all possible command-line options.

```mermaid
graph LR
    GlobalOpts["opts<br/>config.SkaffoldOptions<br/>cmd.go:47"]
    
    GlobalOpts --> Flags["CLI Flags<br/>--namespace<br/>--profile<br/>--kube-context<br/>etc."]
    GlobalOpts --> Booleans["Boolean Options<br/>Cleanup<br/>SkipTests<br/>Tail<br/>etc."]
    GlobalOpts --> Strings["String Options<br/>ConfigurationFile<br/>Namespace<br/>KubeContext<br/>etc."]
    GlobalOpts --> Slices["Slice Options<br/>Profiles<br/>TargetImages<br/>Platforms<br/>etc."]
    GlobalOpts --> Special["Special Types<br/>StatusCheck<br/>PortForward<br/>DefaultRepo<br/>etc."]
```

Key fields in `SkaffoldOptions`:

| Field | Type | Purpose |
|-------|------|---------|
| `ConfigurationFile` | `string` | Path to skaffold.yaml |
| `Profiles` | `[]string` | Activated profile names |
| `Namespace` | `string` | Kubernetes namespace |
| `KubeContext` | `string` | Kubernetes context |
| `CustomTag` | `string` | Override tag for images |
| `Cleanup` | `bool` | Delete deployments on exit |
| `SkipTests` | `bool` | Skip test phase |
| `Tail` | `bool` | Stream logs |
| `PortForward` | `PortForwardOptions` | Port forwarding settings |
| `Command` | `string` | Current command name |

**Sources:** [pkg/skaffold/config/options.go:33-116]()

---

## Flag System

### Flag Registry

Skaffold uses a centralized flag registry to define all CLI flags in a declarative manner. This enables consistent flag definitions across commands and automatic environment variable mapping.

```mermaid
graph TB
    Registry["flagRegistry<br/>[]Flag<br/>flags.go:72"]
    FlagDef["Flag Definition<br/>flags.go:48-63"]
    
    Registry --> FlagDef
    
    FlagDef --> Name["Name: 'namespace'"]
    FlagDef --> Shorthand["Shorthand: 'n'"]
    FlagDef --> Usage["Usage: description"]
    FlagDef --> Value["Value: &opts.Namespace"]
    FlagDef --> DefValue["DefValue: ''"]
    FlagDef --> DefValuePerCommand["DefValuePerCommand:<br/>map[string]interface{}"]
    FlagDef --> DefinedOn["DefinedOn:<br/>[]string{&quot;dev&quot;, &quot;run&quot;, ...}"]
    FlagDef --> FlagAddMethod["FlagAddMethod: 'StringVar'"]
```

#### Flag Structure

Each flag is defined by a `Flag` struct with these key fields:

```
type Flag struct {
    Name                 string
    Shorthand            string
    Usage                string
    Value                interface{}        // Pointer to opts field
    DefValue             interface{}        // Default value
    DefValuePerCommand   map[string]interface{}  // Command-specific defaults
    FlagAddMethod        string            // pflag method name
    DefinedOn            []string          // Commands this flag applies to
    Hidden               bool
    IsEnum               bool
}
```

**Sources:** [cmd/skaffold/app/cmd/flags.go:48-63]()

### Environment Variable Mapping

Every flag can be set via an environment variable prefixed with `SKAFFOLD_`. The mapping follows this pattern:

```
Flag Name → Environment Variable
--namespace → SKAFFOLD_NAMESPACE
--kube-context → SKAFFOLD_KUBE_CONTEXT
--default-repo → SKAFFOLD_DEFAULT_REPO
```

The conversion is performed by `FlagToEnvVarName()`:

```mermaid
graph LR
    Flag["--kube-context"]
    Upper["KUBE_CONTEXT"]
    Replace["KUBE-CONTEXT → KUBE_CONTEXT"]
    Prefix["SKAFFOLD_KUBE_CONTEXT"]
    
    Flag --> Upper
    Upper --> Replace
    Replace --> Prefix
```

Environment variables are processed in `setFlagsFromEnvVariables()` which:
1. Iterates through all defined flags
2. Constructs the environment variable name
3. Sets the flag value if the environment variable exists
4. Processes both persistent flags and command-specific flags

**Sources:** [cmd/skaffold/app/cmd/cmd.go:229-252](), [cmd/skaffold/app/cmd/cmd.go:254-256]()

### Environment File Loading

Before processing environment variables, Skaffold loads a `skaffold.env` file from the current directory if it exists:

```mermaid
graph LR
    Start["setEnvVariablesFromFile()"]
    Check["Check skaffold.env exists"]
    Load["godotenv.Load()"]
    Process["Environment variables<br/>available to process"]
    
    Start --> Check
    Check -->|Exists| Load
    Check -->|Not exists| Skip["Skip loading"]
    Load --> Process
```

**Sources:** [cmd/skaffold/app/cmd/cmd.go:216-226]()

### Command-Specific Defaults

Many flags have different default values depending on the command being executed. This is handled through the `DefValuePerCommand` field:

**Example: `--tail` flag**

| Command | Default Value |
|---------|---------------|
| `dev` | `true` |
| `debug` | `true` |
| `run` | `false` |
| `deploy` | `false` |

**Example: `--auto-build` flag**

| Command | Default Value |
|---------|---------------|
| `dev` | `true` |
| `debug` | `false` |

The `ResetFlagDefaults()` function applies these command-specific defaults after flag parsing but before execution.

**Sources:** [cmd/skaffold/app/cmd/flags.go:854-865](), [cmd/skaffold/app/cmd/flags.go:246-256](), [cmd/skaffold/app/cmd/flags.go:464-475]()

---

## Command Execution Flow

### High-Level Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Cobra Command"
    participant PreRun as "PersistentPreRunE"
    participant CmdFunc as "Command Function<br/>(doDev, doBuild, etc)"
    participant WithRunner as "withRunner()"
    participant CreateRunner as "createRunner()"
    participant Runner as "SkaffoldRunner"
    participant PostRun as "PersistentPostRun"
    
    User->>CLI: skaffold dev --profile prod
    
    CLI->>PreRun: Execute
    PreRun->>PreRun: setUpLogs()
    PreRun->>PreRun: ConfigureKubeConfig()
    PreRun->>PreRun: server.Initialize()
    PreRun->>PreRun: Log version info
    PreRun-->>CLI: Continue
    
    CLI->>CmdFunc: Execute command
    CmdFunc->>WithRunner: withRunner(ctx, out, action)
    WithRunner->>CreateRunner: createNewRunner(ctx, out, opts)
    
    CreateRunner->>CreateRunner: runContext()<br/>Parse config
    CreateRunner->>CreateRunner: Validate config
    CreateRunner->>CreateRunner: runner.NewForConfig()
    CreateRunner-->>WithRunner: runner, configs, runCtx
    
    WithRunner->>Runner: action(runner, configs)<br/>(e.g., runner.Dev())
    Runner-->>WithRunner: Result
    WithRunner-->>CmdFunc: Result
    CmdFunc-->>CLI: Result
    
    CLI->>PostRun: Execute
    PostRun->>PostRun: Display update message
    PostRun->>PostRun: Display metrics prompt
    PostRun-->>CLI: Complete
    
    CLI-->>User: Exit
```

**Sources:** [cmd/skaffold/app/cmd/cmd.go:78-139](), [cmd/skaffold/app/cmd/runner.go:48-57](), [cmd/skaffold/app/cmd/runner.go:60-78]()

### Command Implementation Pattern

Most Skaffold commands follow a consistent pattern:

1. **Command Definition**: Use `NewCmd()` builder pattern
2. **Action Function**: Define a `doXxx()` function that implements the command logic
3. **Runner Integration**: Use `withRunner()` to execute with proper setup

**Example: `build` command**

```mermaid
graph TB
    NewCmdBuild["NewCmdBuild()<br/>build.go:43"]
    Builder["NewCmd('build')<br/>.WithDescription()<br/>.WithFlags()<br/>.NoArgs(doBuild)"]
    DoBuild["doBuild(ctx, out)<br/>build.go:65"]
    WithRunner["withRunner(ctx, out, action)<br/>runner.go:48"]
    Action["action: func(r runner.Runner)<br/>r.Build(ctx, out, artifacts)"]
    
    NewCmdBuild --> Builder
    Builder --> DoBuild
    DoBuild --> WithRunner
    WithRunner --> Action
```

**Sources:** [cmd/skaffold/app/cmd/build.go:43-63](), [cmd/skaffold/app/cmd/build.go:65-96]()

### withRunner() Function

The `withRunner()` function is the primary abstraction for command execution. It handles:

1. **Runner Creation**: Calls `createRunner()` to instantiate a `SkaffoldRunner`
2. **Action Execution**: Invokes the provided action function with the runner
3. **Error Handling**: Processes errors with context cancellation awareness

```mermaid
graph TB
    WithRunner["withRunner(ctx, out, action)"]
    CreateRunner["runner, config, runCtx, err<br/>:= createRunner(ctx, out, opts)"]
    CheckError1{Error?}
    ExecuteAction["err := action(runner, config)"]
    ProcessError["alwaysSucceedWhenCancelled(ctx, runCtx, err)"]
    Return["Return error"]
    
    WithRunner --> CreateRunner
    CreateRunner --> CheckError1
    CheckError1 -->|Yes| Return
    CheckError1 -->|No| ExecuteAction
    ExecuteAction --> ProcessError
    ProcessError --> Return
```

**Sources:** [cmd/skaffold/app/cmd/runner.go:48-57]()

### Runner Creation

The `createNewRunner()` function performs the critical transformation from CLI options to a configured runner:

```mermaid
graph TB
    CreateRunner["createNewRunner(ctx, out, opts)"]
    RunContext["runContext(ctx, out, opts)"]
    GetConfigSet["parser.GetConfigSet()"]
    Validate["validation.Process()"]
    GetRunContext["runcontext.GetRunContext()"]
    InstrumentationInit["instrumentation.Init()"]
    HooksSetup["hooks.SetupStaticEnvOptions()"]
    NewRunner["runner.NewForConfig(ctx, runCtx)"]
    
    CreateRunner --> RunContext
    RunContext --> GetConfigSet
    GetConfigSet --> Validate
    Validate --> GetRunContext
    GetRunContext --> InstrumentationInit
    InstrumentationInit --> HooksSetup
    HooksSetup --> NewRunner
```

**Key Steps:**

1. **Load Configuration**: Parse `skaffold.yaml` and dependencies via `parser.GetConfigSet()`
2. **Validate**: Run schema and semantic validation on parsed configs
3. **Create RunContext**: Convert configs and options to `runcontext.RunContext`
4. **Initialize Instrumentation**: Setup telemetry with configs and kube context
5. **Setup Hooks**: Configure environment variables for hooks
6. **Create Runner**: Instantiate `SkaffoldRunner` with builders, deployers, etc.

**Sources:** [cmd/skaffold/app/cmd/runner.go:60-78](), [cmd/skaffold/app/cmd/runner.go:80-105]()

---

## Configuration Processing Integration

### From Options to RunContext

The `opts` variable flows through several transformations to become a `RunContext`:

```mermaid
graph LR
    Opts["opts<br/>config.SkaffoldOptions"]
    Parser["parser.GetConfigSet(ctx, opts)"]
    Configs["parser.SkaffoldConfigSet"]
    GetRunContext["runcontext.GetRunContext(ctx, opts, configs)"]
    RunContext["runcontext.RunContext"]
    Runner["SkaffoldRunner"]
    
    Opts --> Parser
    Parser --> Configs
    Opts --> GetRunContext
    Configs --> GetRunContext
    GetRunContext --> RunContext
    RunContext --> Runner
```

**The `RunContext` contains:**
- Parsed and merged `SkaffoldConfig` instances
- Resolved profiles
- Kubernetes client configuration
- Working directory and file paths
- All CLI options
- Pipeline configurations (Build, Deploy, Test)

**Sources:** [cmd/skaffold/app/cmd/runner.go:80-105]()

### Auto-Configuration

For certain commands (`dev`, `run`, `debug`), if no `skaffold.yaml` exists and `--auto-create-config` or `--auto` is set, Skaffold attempts automatic configuration generation:

```mermaid
graph TB
    GetConfigs["parser.GetConfigSet()"]
    CheckError{Config<br/>Not Found?}
    CheckAuto{"--auto-create-config<br/>or --auto?"}
    CheckValidCmd{"Valid command<br/>for auto-init?"}
    InitTransparent["initializer.Transparent()"]
    SetDefaults["defaults.Set(config)"]
    UseConfig["Use generated config"]
    
    GetConfigs --> CheckError
    CheckError -->|Yes| CheckAuto
    CheckError -->|No| UseConfig
    CheckAuto -->|Yes| CheckValidCmd
    CheckAuto -->|No| ErrorOut["Error: config not found"]
    CheckValidCmd -->|Yes| InitTransparent
    CheckValidCmd -->|No| ErrorOut
    InitTransparent --> SetDefaults
    SetDefaults --> UseConfig
```

**Sources:** [cmd/skaffold/app/cmd/runner.go:107-140]()

---

## Command-Specific Patterns

### Development Commands (dev, debug)

The `dev` and `debug` commands follow a continuous loop pattern with configuration reload support:

```mermaid
graph TB
    Start["doDev(ctx, out)"]
    Loop{Loop}
    CheckCancel{ctx.Done?}
    WithRunner["withRunner(ctx, out, action)"]
    DevAction["runner.Dev(ctx, out, artifacts)"]
    CheckConfigChanged{"err ==<br/>ErrorConfigurationChanged?"}
    SetupCleanup["Setup cleanup functions"]
    Return["Return error"]
    
    Start --> Loop
    Loop --> CheckCancel
    CheckCancel -->|Yes| Return
    CheckCancel -->|No| WithRunner
    WithRunner --> DevAction
    DevAction --> CheckConfigChanged
    CheckConfigChanged -->|Yes| Loop
    CheckConfigChanged -->|No| Return
    DevAction --> SetupCleanup
```

**Special handling:**
- Cleanup function registered for resource deletion
- Prune function registered for image cleanup
- Configuration change detection triggers loop restart

**Sources:** [cmd/skaffold/app/cmd/dev.go:44-99]()

### One-Shot Commands (run, build, deploy)

One-shot commands execute a linear pipeline and exit:

```mermaid
graph LR
    Start["doRun(ctx, out)"]
    Build["runner.Build()"]
    Test["runner.Test()"]
    Render["runner.Render()"]
    Deploy["runner.DeployAndLog()"]
    Return["Return"]
    
    Start --> Build
    Build --> Test
    Test --> Render
    Render --> Deploy
    Deploy --> Return
```

**Sources:** [cmd/skaffold/app/cmd/run.go:44-76]()

### Artifact Filtering

Commands that build artifacts (`build`, `run`, `dev`) support targeting specific images with the `--build-image` or `--watch-image` flags:

```mermaid
graph TB
    AllArtifacts["All artifacts<br/>from configs"]
    Filter["targetArtifacts(opts, configs)"]
    Check{TargetImages<br/>specified?}
    CheckMatch{"Image name<br/>contains target?"}
    Include["Include artifact"]
    Exclude["Exclude artifact"]
    Result["Filtered artifacts"]
    
    AllArtifacts --> Filter
    Filter --> Check
    Check -->|No| Include
    Check -->|Yes| CheckMatch
    CheckMatch -->|Yes| Include
    CheckMatch -->|No| Exclude
    Include --> Result
    Exclude --> Result
```

**The filtering logic:**
```
func IsTargetImage(artifact *latest.Artifact) bool {
    if len(opts.TargetImages) == 0 {
        return true  // No filter, include all
    }
    for _, targetImage := range opts.TargetImages {
        if strings.Contains(artifact.ImageName, targetImage) {
            return true
        }
    }
    return false
}
```

**Sources:** [cmd/skaffold/app/cmd/build.go:98-108](), [pkg/skaffold/config/options.go:150-162]()

---

## Error Handling and Context Cancellation

### Context Awareness

All command functions receive a `context.Context` which enables:
- Graceful shutdown on Ctrl+C
- Timeout handling
- Cancellation propagation

The `alwaysSucceedWhenCancelled()` function ensures proper handling of context cancellation:

```mermaid
graph TB
    Error["Error returned"]
    IsNil{err == nil?}
    ContextDone{"ctx.Err() ==<br/>context.Canceled?"}
    IsCanceled{"err ==<br/>context.Canceled?"}
    ShowAI["sErrors.ShowAIError()"]
    ReturnNil["Return nil<br/>(success)"]
    ReturnError["Return error"]
    
    Error --> IsNil
    IsNil -->|Yes| ReturnNil
    IsNil -->|No| ContextDone
    ContextDone -->|Yes| ReturnNil
    ContextDone -->|No| IsCanceled
    IsCanceled -->|Yes| ReturnError
    IsCanceled -->|No| ShowAI
    ShowAI --> ReturnError
```

**Rationale:** When a user cancels with Ctrl+C, the context is cancelled. This should not be treated as an error but as a successful exit, so the function returns `nil` to avoid error messages.

**Sources:** [cmd/skaffold/app/cmd/cmd.go:262-278]()

### API Server Cleanup

The API server (if enabled) must be shut down cleanly even if errors occur:

```
func apiServerShutdownHook(err error) error {
    if shutdownAPIServer != nil {
        event.SendErrorMessageOnce(constants.DevLoop, constants.SubtaskIDNone, err)
        shutdownAPIServer()
    }
    return err
}
```

This ensures:
1. Error events are sent to connected clients
2. The gRPC/HTTP server is stopped
3. Clients receive proper connection closure

**Sources:** [cmd/skaffold/app/cmd/cmd.go:319-328]()

---

## Housekeeping and Lifecycle Hooks

### PersistentPreRunE

Executed before every command, `PersistentPreRunE` performs essential setup:

| Step | Function | Purpose |
|------|----------|---------|
| 1 | Silence Cobra usage on errors | Prevent duplicate help on errors |
| 2 | Set command name in opts | Track which command is running |
| 3 | Setup output writer | Configure colored/timestamped output |
| 4 | Setup logs | Initialize logging with verbosity level |
| 5 | Configure kubeconfig | Set kubectl context and config file |
| 6 | Initialize API server | Start gRPC/HTTP server if requested |
| 7 | Log version info | Print Skaffold version to logs |
| 8 | Start update check | Asynchronously check for newer versions |
| 9 | Check metrics prompt | Determine if telemetry prompt should show |

**Sources:** [cmd/skaffold/app/cmd/cmd.go:78-120]()

### PersistentPostRun

Executed after every command completes, handles housekeeping:

```mermaid
graph LR
    PostRun["PersistentPostRun"]
    CheckQuiet{"Quiet mode<br/>or not allowed?"}
    CheckUpdate["Check for update message"]
    DisplayUpdate["Display update message"]
    CheckMetrics{"Show metrics<br/>prompt?"}
    DisplayMetrics["prompt.DisplayMetricsPrompt()"]
    
    PostRun --> CheckQuiet
    CheckQuiet -->|No| CheckUpdate
    CheckQuiet -->|Yes| Skip["Skip housekeeping"]
    CheckUpdate --> DisplayUpdate
    DisplayUpdate --> CheckMetrics
    CheckMetrics -->|Yes| DisplayMetrics
    CheckMetrics -->|No| Skip
```

**Commands that allow housekeeping messages** are marked with the `HouseKeepingMessagesAllowedAnnotation` annotation. This prevents prompts on utility commands like `config`, `fix`, etc.

**Sources:** [cmd/skaffold/app/cmd/cmd.go:121-138](), [cmd/skaffold/app/cmd/cmd.go:280-285]()

---

## Testing Patterns

### Command Testing

Command tests use several patterns to mock dependencies and verify behavior:

**1. Override createRunner:**
```
t.Override(&createRunner, func(...) (runner.Runner, ...) {
    return &mockRunner{}, configs, nil, nil
})
```

**2. Override global flags:**
```
t.Override(&quietFlag, true)
t.Override(&opts.CustomTag, "v1.0.0")
```

**3. Capture output:**
```
var output bytes.Buffer
err := doBuild(context.Background(), &output)
t.CheckDeepEqual(expectedOutput, output.String())
```

**4. Verify file creation:**
```
t.Override(&buildOutputFlag, "output.json")
err := doBuild(context.Background(), io.Discard)
content, _ := os.ReadFile("output.json")
t.CheckDeepEqual(expectedJSON, string(content))
```

**Sources:** [cmd/skaffold/app/cmd/build_test.go:1-243]()

### Flag Testing

Flag tests verify:
- Command annotation matching
- Default value application
- Command-specific defaults
- Environment variable mapping
- Flag value type conversions

**Example test structure:**
```
tests := []struct {
    description string
    command     string
    expected    interface{}
}{
    {"default value", "build", "default"},
    {"command-specific", "debug", "debug-value"},
}
for _, test := range tests {
    cmd := &cobra.Command{Use: test.command}
    AddFlags(cmd)
    ResetFlagDefaults(cmd, flags)
    // verify expected value
}
```

**Sources:** [cmd/skaffold/app/cmd/flags_test.go:1-217]()

---

## Summary

The Skaffold command processing system is built on several key architectural components:

1. **Cobra Framework**: Provides command structure, flag parsing, and help generation
2. **Global Options**: Centralized `opts` variable captures all CLI configuration
3. **Flag Registry**: Declarative flag definitions with automatic environment variable mapping
4. **Command Pattern**: Consistent `NewCmdXxx()` + `doXxx()` + `withRunner()` pattern
5. **Runner Abstraction**: Commands delegate to `SkaffoldRunner` for execution
6. **Context Propagation**: Proper cancellation and timeout handling throughout
7. **Lifecycle Hooks**: Pre/post run hooks for setup and cleanup

This architecture enables:
- Consistent flag handling across all commands
- Easy addition of new commands and flags
- Proper cleanup and error handling
- Good testability through dependency injection
- Clear separation between CLI concerns and business logic

**Sources:** [cmd/skaffold/app/cmd/cmd.go:1-345](), [cmd/skaffold/app/cmd/flags.go:1-953](), [cmd/skaffold/app/cmd/runner.go:1-162]()

---

# Page: RPC API

# RPC API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)

</details>



## Overview

The RPC API provides programmatic control over Skaffold's build, deploy, and development operations. It enables external tools (IDEs, CI/CD systems, monitoring dashboards) to interact with Skaffold through both gRPC and HTTP interfaces. The API supports three primary capabilities: **event streaming** for real-time observability, **state queries** for inspecting current pipeline status, and **manual triggers** for controlling build/deploy/sync operations.

For information about the CLI command processing system, see [Command Processing](#6.1). For details about the development loop that the RPC API integrates with, see [Development Loop](#5).

## Architecture

The RPC API consists of two parallel interfaces: a native gRPC server and an HTTP REST wrapper. Both expose the same functionality through different protocols, with the HTTP interface translating requests to gRPC calls internally.

### RPC Server Components

```mermaid
graph TB
    subgraph "RPC Server Initialization"
        CLI["Skaffold CLI<br/>cobra.Command"]
        RPCFlags["RPC Flags<br/>--rpc-port, --rpc-http-port"]
        ServerSetup["Server Setup<br/>setupRPCClient()"]
    end
    
    subgraph "gRPC Interface"
        GRPCServer["gRPC Server<br/>proto.SkaffoldServiceServer"]
        ProtoV1["proto/v1<br/>SkaffoldService"]
        ProtoV2["proto/v2<br/>SkaffoldV2Service"]
    end
    
    subgraph "HTTP Interface"
        HTTPServer["HTTP Server<br/>gRPC Gateway"]
        RESTEndpoints["REST Endpoints<br/>/v1/events<br/>/v1/state<br/>/v1/execute"]
    end
    
    subgraph "Core API Methods"
        Events["Events()<br/>Stream log entries"]
        EventLog["EventLog()<br/>Backward compat"]
        GetState["GetState()<br/>Query pipeline state"]
        Execute["Execute()<br/>Manual triggers"]
        AutoTriggers["AutoBuild()<br/>AutoDeploy()<br/>AutoSync()"]
    end
    
    CLI --> RPCFlags
    RPCFlags --> ServerSetup
    ServerSetup --> GRPCServer
    ServerSetup --> HTTPServer
    
    GRPCServer --> ProtoV1
    GRPCServer --> ProtoV2
    HTTPServer --> RESTEndpoints
    
    ProtoV1 --> Events
    ProtoV1 --> EventLog
    ProtoV1 --> GetState
    ProtoV1 --> Execute
    ProtoV1 --> AutoTriggers
    
    ProtoV2 --> Events
    
    RESTEndpoints --> Events
    RESTEndpoints --> GetState
    RESTEndpoints --> Execute
```

**Sources:** [integration/rpc_test.go:64-153](), [integration/rpc_test.go:155-242](), [integration/dev_test.go:190-227]()

The RPC server is initialized when Skaffold commands (`dev`, `run`, `debug`) are invoked with `--rpc-port` or `--rpc-http-port` flags. The `--enable-rpc` flag has been deprecated in favor of simply specifying the port.

## Starting the RPC Server

### Command-Line Flags

| Flag | Description | Example |
|------|-------------|---------|
| `--rpc-port` | Port for gRPC server | `--rpc-port 50051` |
| `--rpc-http-port` | Port for HTTP/REST server | `--rpc-http-port 50052` |
| `--enable-rpc` | Deprecated flag | ⚠️ Use `--rpc-port` instead |

### Usage Pattern

```bash
# Start dev mode with gRPC API
skaffold dev --rpc-port 50051

# Start dev mode with HTTP API
skaffold dev --rpc-http-port 50052

# Start with both interfaces
skaffold dev --rpc-port 50051 --rpc-http-port 50052
```

The RPC server runs alongside the main Skaffold operation, enabling real-time monitoring and control without interrupting the workflow.

**Sources:** [integration/rpc_test.go:51-62](), [integration/dev_test.go:69-70](), [integration/skaffold/helper.go:38-49]()

## Event Streaming

Event streaming provides a continuous flow of structured events representing all Skaffold operations. This enables real-time monitoring, progress tracking, and integration with external observability tools.

### Event Stream Architecture

```mermaid
sequenceDiagram
    participant Client as RPC Client
    participant Server as RPC Server
    participant Runner as SkaffoldRunner
    participant EventBus as Event Bus
    
    Client->>Server: Events() / EventLog()
    Server->>Server: Create stream
    Server-->>Client: Stream ready
    
    loop Continuous Operation
        Runner->>EventBus: Emit event
        Note over EventBus: BuildEvent<br/>DeployEvent<br/>DevLoopEvent<br/>FileSyncEvent<br/>PortEvent<br/>etc.
        EventBus->>Server: Forward event
        Server->>Client: Stream event
    end
    
    Note over Client: Process events:<br/>- Update UI<br/>- Track progress<br/>- Aggregate metrics<br/>- Trigger actions
```

**Sources:** [integration/rpc_test.go:98-153](), [integration/dev_test.go:74-92]()

### Event Types

The API streams multiple event types representing different pipeline stages:

| Event Type | Purpose | Example Content |
|------------|---------|-----------------|
| `MetaEvent` | Metadata about Skaffold run | Configuration, version |
| `BuildEvent` | Build progress and results | Artifact name, status, image tag |
| `DeployEvent` | Deployment progress | Status, resource counts |
| `DevLoopEvent` | Dev loop iteration completion | Iteration number, status |
| `FileSyncEvent` | File sync operations | Files synced, status |
| `PortEvent` | Port forwarding changes | Resource name, local port |
| `DebuggingContainerEvent` | Debug session started | Container name, debug port |
| `TaskEvent` (v2) | Generic task progress | Task name, status, subtasks |

### gRPC Event Streaming

```go
// Example from integration tests
conn, err := grpc.Dial(fmt.Sprintf(":%s", rpcAddr), grpc.WithInsecure())
client := proto.NewSkaffoldServiceClient(conn)

stream, err := client.Events(context.Background(), &empty.Empty{})
for {
    entry, err := stream.Recv()
    // Process entry.Event
    switch entry.Event.GetEventType().(type) {
    case *proto.Event_BuildEvent:
        // Handle build event
    case *proto.Event_DeployEvent:
        // Handle deploy event
    }
}
```

**Sources:** [integration/rpc_test.go:76-127](), [integration/rpc_test.go:392-428]()

### HTTP Event Streaming

The HTTP interface provides the same event stream over HTTP using server-sent events or JSON streaming:

```bash
# Stream events via HTTP
curl http://localhost:50052/v1/events

# Each event arrives as JSON
{"result":{"event":{"buildEvent":{"artifact":"example","status":"InProgress"}}}}
{"result":{"event":{"buildEvent":{"artifact":"example","status":"Complete"}}}}
```

The HTTP wrapper wraps each proto message in a `{"result": ...}` envelope for JSON compatibility.

**Sources:** [integration/rpc_test.go:155-242]()

### Event Waiting Patterns

Integration tests demonstrate common patterns for waiting on specific events:

```go
// Wait for specific event condition
func waitForEvent(timeout time.Duration, entries chan *proto.LogEntry, 
                  condition func(*proto.LogEntry) bool) error {
    ctx, cancel := context.WithTimeout(context.Background(), timeout)
    defer cancel()
    
    for {
        select {
        case <-ctx.Done():
            return fmt.Errorf("timed out waiting for event")
        case entry := <-entries:
            if condition(entry) {
                return nil
            }
        }
    }
}

// Example: Wait for dev loop completion
waitForEvent(90*time.Second, entries, func(e *proto.LogEntry) bool {
    dle, ok := e.Event.EventType.(*proto.Event_DevLoopEvent)
    return ok && dle.DevLoopEvent.Status == "Succeeded"
})
```

**Sources:** [integration/rpc_test.go:529-542](), [integration/dev_test.go:77-80]()

## State Queries

The `GetState()` API provides point-in-time snapshots of the current pipeline state, enabling clients to inspect build and deployment status without processing the entire event stream.

### State Query Flow

```mermaid
sequenceDiagram
    participant Client as RPC Client
    participant Server as RPC Server
    participant Runner as SkaffoldRunner
    
    Client->>Server: GetState()
    Server->>Runner: Query current state
    Runner->>Server: BuildState + DeployState
    Server->>Client: proto.State
    
    Note over Client: State contains:<br/>- BuildState.Artifacts<br/>- DeployState.Status<br/>- StatusCheckState<br/>- ForwardedPorts
```

**Sources:** [integration/rpc_test.go:244-327]()

### State Structure

The `State` message contains comprehensive pipeline status:

```protobuf
message State {
    BuildState buildState = 1;
    DeployState deployState = 2;
    StatusCheckState statusCheckState = 4;
    ForwardedPorts forwardedPorts = 5;
}

message BuildState {
    map<string, string> artifacts = 1;  // artifact name -> status
    bool autoTrigger = 2;
}

message DeployState {
    string status = 1;  // "Complete", "Failed", "InProgress"
    bool autoTrigger = 2;
}
```

### gRPC State Query

```go
client := proto.NewSkaffoldServiceClient(conn)
state, err := client.GetState(context.Background(), &empty.Empty{})

// Check if build is complete
for _, status := range state.BuildState.Artifacts {
    if status != "Complete" {
        // Build still in progress
    }
}

// Check deployment status
if state.DeployState.Status == "Complete" {
    // Deployment finished
}
```

**Sources:** [integration/rpc_test.go:315-327](), [integration/rpc_test.go:378-390]()

### HTTP State Query

```bash
# Query state via HTTP
curl http://localhost:50052/v1/state

# Response (JSON-encoded proto)
{
  "buildState": {
    "artifacts": {
      "example-app": "Complete"
    },
    "autoTrigger": true
  },
  "deployState": {
    "status": "Complete",
    "autoTrigger": true
  }
}
```

**Sources:** [integration/rpc_test.go:329-347]()

## Manual Triggers

The RPC API enables external control over Skaffold's automatic behaviors through manual trigger endpoints. This is particularly useful when running in `--auto-build=false` or `--auto-deploy=false` modes.

### Trigger API Architecture

```mermaid
graph TB
    subgraph "Client Control"
        IDE["IDE Extension"]
        Dashboard["Monitoring Dashboard"]
        Script["Automation Script"]
    end
    
    subgraph "RPC Trigger APIs"
        Execute["Execute()<br/>UserIntentRequest"]
        AutoBuild["AutoBuild()<br/>TriggerRequest"]
        AutoDeploy["AutoDeploy()<br/>TriggerRequest"]
        AutoSync["AutoSync()<br/>TriggerRequest"]
    end
    
    subgraph "Intent Processing"
        IntentHandler["Intent Handler"]
        BuildTrigger["Trigger Build"]
        DeployTrigger["Trigger Deploy"]
        SyncTrigger["Trigger Sync"]
    end
    
    subgraph "Dev Loop"
        DevLoopMonitor["Dev Loop Monitor"]
        FileWatcher["File Watcher"]
        Builder["Builder"]
        Deployer["Deployer"]
        Syncer["File Syncer"]
    end
    
    IDE --> Execute
    Dashboard --> AutoBuild
    Script --> AutoDeploy
    
    Execute --> IntentHandler
    AutoBuild --> IntentHandler
    AutoDeploy --> IntentHandler
    AutoSync --> IntentHandler
    
    IntentHandler --> BuildTrigger
    IntentHandler --> DeployTrigger
    IntentHandler --> SyncTrigger
    
    BuildTrigger --> DevLoopMonitor
    DeployTrigger --> DevLoopMonitor
    SyncTrigger --> DevLoopMonitor
    
    DevLoopMonitor --> Builder
    DevLoopMonitor --> Deployer
    DevLoopMonitor --> Syncer
```

**Sources:** [integration/dev_test.go:190-227](), [integration/sync_test.go:242-269]()

### Execute API - One-Shot Triggers

The `Execute()` API allows triggering specific operations immediately:

```go
// Manual build trigger
rpcClient.Execute(context.Background(), &proto.UserIntentRequest{
    Intent: &proto.Intent{
        Build: true,
    },
})

// Manual deploy trigger
rpcClient.Execute(context.Background(), &proto.UserIntentRequest{
    Intent: &proto.Intent{
        Deploy: true,
    },
})

// Manual sync trigger
rpcClient.Execute(context.Background(), &proto.UserIntentRequest{
    Intent: &proto.Intent{
        Sync: true,
    },
})
```

**Sources:** [integration/dev_test.go:216-220](), [integration/dev_test.go:256-260](), [integration/sync_test.go:262-266]()

### Auto-Trigger APIs - Toggle Automatic Behavior

The auto-trigger APIs enable or disable Skaffold's automatic watch-and-rebuild behavior:

```go
// Enable auto-build
rpcClient.AutoBuild(context.Background(), &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{
            Enabled: true,
        },
    },
})

// Disable auto-deploy
rpcClient.AutoDeploy(context.Background(), &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{
            Enabled: false,
        },
    },
})

// Enable auto-sync
rpcClient.AutoSync(context.Background(), &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{
            Enabled: true,
        },
    },
})
```

**Sources:** [integration/dev_test.go:292-298](), [integration/dev_test.go:305-311](), [integration/sync_test.go:297-303]()

### Trigger Use Cases

| Use Case | API Method | Typical Scenario |
|----------|------------|------------------|
| IDE "Build Now" button | `Execute(Build: true)` | User manually triggers build |
| CI/CD pipeline control | `Execute(Deploy: true)` | Deploy after external tests pass |
| Manual file sync | `Execute(Sync: true)` | Force sync without file change |
| Pause auto-rebuild | `AutoBuild(Enabled: false)` | Debug without rebuilds |
| Resume auto-deploy | `AutoDeploy(Enabled: true)` | Re-enable automatic deployment |

## Integration with Dev Mode

The RPC API is tightly integrated with Skaffold's dev mode, providing observability and control over the continuous development loop.

### Dev Mode RPC Integration

```mermaid
sequenceDiagram
    participant Client as IDE/Tool
    participant RPC as RPC Server
    participant DevLoop as Dev Loop
    participant FileWatch as File Watcher
    participant Pipeline as Build/Deploy Pipeline
    
    Client->>RPC: Start listening to events
    DevLoop->>FileWatch: Monitor files
    
    Note over DevLoop: Initial build/deploy
    DevLoop->>RPC: DevLoopEvent (InProgress)
    DevLoop->>Pipeline: Build artifacts
    Pipeline->>RPC: BuildEvent (InProgress)
    Pipeline->>RPC: BuildEvent (Complete)
    DevLoop->>Pipeline: Deploy
    Pipeline->>RPC: DeployEvent (InProgress)
    Pipeline->>RPC: DeployEvent (Complete)
    DevLoop->>RPC: DevLoopEvent (Succeeded)
    RPC->>Client: Stream all events
    
    FileWatch->>DevLoop: File changed detected
    Client->>RPC: Execute(Sync: true)
    DevLoop->>Pipeline: Sync files
    Pipeline->>RPC: FileSyncEvent (InProgress)
    Pipeline->>RPC: FileSyncEvent (Succeeded)
    RPC->>Client: Stream sync events
```

**Sources:** [integration/dev_test.go:69-92](), [integration/sync_test.go:73-94]()

### Common Integration Patterns

#### Pattern 1: Event-Driven UI Updates

```go
// Start dev mode with RPC enabled
skaffold.Dev("--rpc-port", rpcAddr).RunBackground()

// Setup event stream
client := setupRPCClient(rpcAddr)
stream, _ := client.Events(context.Background(), &empty.Empty{})

// Update UI based on events
for {
    entry, _ := stream.Recv()
    switch entry.Event.GetEventType().(type) {
    case *proto.Event_BuildEvent:
        updateBuildUI(entry.Event.GetBuildEvent())
    case *proto.Event_DeployEvent:
        updateDeployUI(entry.Event.GetDeployEvent())
    case *proto.Event_PortEvent:
        updatePortForwardingUI(entry.Event.GetPortEvent())
    }
}
```

**Sources:** [integration/dev_test.go:74-92](), [integration/dev_test.go:458-487]()

#### Pattern 2: Conditional Auto-Trigger Control

```go
// Start with auto-build disabled
skaffold.Dev("--auto-build=false", "--rpc-port", rpcAddr).RunBackground()

// Wait for initial dev loop
waitForEvent(entries, isDevLoopComplete)

// Make code changes
modifySourceFile("app.go")

// Manually trigger build only when ready
client.Execute(context.Background(), &proto.UserIntentRequest{
    Intent: &proto.Intent{Build: true},
})

// Wait for build completion
waitForEvent(entries, isBuildComplete)

// Auto-enable deployments for subsequent changes
client.AutoDeploy(context.Background(), &proto.TriggerRequest{
    State: &proto.TriggerState{
        Val: &proto.TriggerState_Enabled{Enabled: true},
    },
})
```

**Sources:** [integration/dev_test.go:190-227](), [integration/dev_test.go:265-313]()

#### Pattern 3: Port Forwarding Event Handling

```go
// Start dev with port forwarding
skaffold.Dev("--port-forward", "--rpc-port", rpcAddr).RunBackground()

// Wait for port forwarding event
address, localPort := getLocalPortFromPortForwardEvent(
    entries, "leeroy-app", "service", namespace)

// Use forwarded port for testing
resp, _ := http.Get(fmt.Sprintf("http://%s:%d", address, localPort))
```

**Sources:** [integration/dev_test.go:331-369](), [integration/dev_test.go:458-487]()

## Client Setup and Connection Management

### gRPC Client Setup Pattern

```go
func setupRPCClient(port string) proto.SkaffoldServiceClient {
    var conn *grpc.ClientConn
    var client proto.SkaffoldServiceClient
    
    // Retry connection with backoff
    for i := 0; i < connectionRetries; i++ {
        conn, err := grpc.Dial(
            fmt.Sprintf(":%s", port),
            grpc.WithInsecure(),
            grpc.WithBackoffMaxDelay(10*time.Second))
        if err == nil {
            client = proto.NewSkaffoldServiceClient(conn)
            break
        }
        time.Sleep(waitTime)
    }
    
    return client
}

// V2 API client
func setupV2RPCClient(port string) protoV2.SkaffoldV2ServiceClient {
    conn, _ := grpc.Dial(fmt.Sprintf(":%s", port), grpc.WithInsecure())
    return protoV2.NewSkaffoldV2ServiceClient(conn)
}
```

**Sources:** [integration/rpc_test.go:430-458](), [integration/rpc_test.go:460-488]()

### HTTP Client Setup Pattern

HTTP clients can use standard HTTP libraries without special setup:

```bash
# No connection pooling needed
curl http://localhost:50052/v1/state
curl http://localhost:50052/v1/events
```

**Sources:** [integration/rpc_test.go:329-346]()

## Protocol Versions

Skaffold supports two protocol versions:

| Protocol | Status | Key Features |
|----------|--------|--------------|
| `proto/v1` | Stable | Original API, backward compatible |
| `proto/v2` | Newer | Enhanced task events, structured subtasks |

Both protocols can be used simultaneously. The v2 API provides more granular task-level events suitable for detailed progress tracking.

**Sources:** [integration/dev_test.go:74-92](), [integration/rpc_test.go:507-527]()

## Best Practices

1. **Connection Management**: Always implement retry logic when connecting to RPC server, as the server may take time to start
2. **Event Processing**: Use non-blocking event processing to avoid backpressure on the event stream
3. **State Queries**: For point-in-time status checks, prefer `GetState()` over processing event history
4. **Graceful Shutdown**: Close RPC client connections properly to avoid resource leaks
5. **Error Handling**: Handle `gRPC.Unavailable` errors gracefully as they indicate server shutdown
6. **Timeout Management**: Set appropriate context timeouts for state queries (5-10 seconds typical)

**Sources:** [integration/rpc_test.go:76-89](), [integration/rpc_test.go:315-327]()

---

# Page: Project Development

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

# Page: Building Skaffold

# Building Skaffold

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [Makefile.diag](Makefile.diag)
- [deploy/cloudbuild-release-lts.yaml](deploy/cloudbuild-release-lts.yaml)
- [deploy/cloudbuild-release.yaml](deploy/cloudbuild-release.yaml)
- [deploy/cloudbuild.yaml](deploy/cloudbuild.yaml)
- [deploy/cross/Dockerfile](deploy/cross/Dockerfile)
- [deploy/setup-secret.sh](deploy/setup-secret.sh)
- [deploy/skaffold/Dockerfile](deploy/skaffold/Dockerfile)
- [deploy/skaffold/Dockerfile.lts](deploy/skaffold/Dockerfile.lts)
- [deploy/skaffold/Dockerfile.skaffold](deploy/skaffold/Dockerfile.skaffold)
- [deploy/webhook/Dockerfile](deploy/webhook/Dockerfile)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [hack/build.bat](hack/build.bat)
- [hack/checks.sh](hack/checks.sh)
- [hack/gotest.sh](hack/gotest.sh)
- [hack/skaffold-deps-sha1.sh](hack/skaffold-deps-sha1.sh)
- [hack/tests/main.go](hack/tests/main.go)
- [pkg/diag/version/version.go](pkg/diag/version/version.go)
- [pkg/diag/version/version_test.go](pkg/diag/version/version_test.go)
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



This page explains how to build Skaffold from source code. It covers the prerequisites, build process, installation, cross-compilation for multiple platforms, and more advanced build topics. If you're looking for information about how to use Skaffold once it's built, see the user documentation in the main Skaffold website.

## Prerequisites

Before building Skaffold, you must install:

- **Go**: version 1.25.4 or later (as specified in `go.mod`)
- **Git**: for source control
- **Make**: for executing build targets

Sources: [DEVELOPMENT.md:8-14](), [go.mod:3]()

## Setting Up the Repository

To get started with Skaffold development, set up your GitHub account and repository:

1. Fork the Skaffold repository at `https://github.com/GoogleContainerTools/skaffold`
2. Clone your fork locally:
   ```shell
   git clone git@github.com:${YOUR_GITHUB_USERNAME}/skaffold.git
   cd skaffold
   git remote add upstream git@github.com:GoogleContainerTools/skaffold.git
   git remote set-url --push upstream no_push
   ```

This setup allows you to develop locally while keeping the upstream repository as a reference.

Sources: [DEVELOPMENT.md:17-47]()

## Basic Build Process

### Diagram: Makefile Build Target Flow

```mermaid
graph TB
    Make["make"] --> Target1["$(BUILD_DIR)/$(PROJECT)"]
    Target1 --> Check["Check $(EMBEDDED_FILES_CHECK)"]
    Check --> Vars["Set Build Variables"]
    Vars --> Tags["Compute GO_BUILD_TAGS"]
    Vars --> LDFlags["Compute GO_LDFLAGS"]
    Tags --> GoBuild["go build"]
    LDFlags --> GoBuild
    
    GoBuild --> Binary["out/skaffold"]
    Binary --> CodeSign["codesign (macOS only)"]
    
    subgraph "Version Variables (Makefile:43-60)"
        V1["VERSION from git"]
        V2["COMMIT = git rev-parse HEAD"]
        V3["BUILD_DATE"]
        V4["VERSION_PACKAGE"]
    end
    
    subgraph "Build Tags (Makefile:62-69)"
        T1["GO_BUILD_TAGS = timetzdata"]
        T2["GO_BUILD_TAGS_linux"]
        T3["GO_BUILD_TAGS_windows"]
        T4["GO_BUILD_TAGS_darwin"]
    end
    
    subgraph "LD Flags (Makefile:57-60)"
        L1["-X version.version"]
        L2["-X version.buildDate"]
        L3["-X version.gitCommit"]
        L4["-s -w"]
    end
    
    V1 --> LDFlags
    V2 --> LDFlags
    V3 --> LDFlags
    
    T1 --> Tags
    T2 --> Tags
    T3 --> Tags
    T4 --> Tags
    
    L1 --> LDFlags
    L2 --> LDFlags
    L3 --> LDFlags
    L4 --> LDFlags
```

Sources: [Makefile:76-83](), [Makefile:43-60](), [Makefile:62-69]()

### Building Locally

Build the Skaffold binary:

```shell
make
```

This invokes the `$(BUILD_DIR)/$(PROJECT)` target, creating `./out/skaffold`. The Makefile uses these variables:

- `BUILD_DIR` = `./out` (line 18)
- `PROJECT` = `skaffold` (line 20)
- `BUILD_PACKAGE` = `github.com/GoogleContainerTools/skaffold/v2/cmd/skaffold` (line 38)

The build command executed:

```shell
GOOS=$(GOOS) GOARCH=$(GOARCH) CGO_ENABLED=1 \
  go build -mod="vendor" -gcflags="all=-N -l" -tags "$(tags)" -ldflags "$(ldflags)" -o $@ $(BUILD_PACKAGE)
```

Build flags include:
- `-mod="vendor"`: Use vendored dependencies
- `-gcflags="all=-N -l"`: Disable optimizations for debugging
- `-tags`: Platform-specific build tags (e.g., `timetzdata`, `osusergo`, `netgo`)
- `-ldflags`: Linker flags for version information and stripping

The version information is injected via:

```makefile
GO_LDFLAGS = -X $(VERSION_PACKAGE).version=$(VERSION)
GO_LDFLAGS += -X $(VERSION_PACKAGE).buildDate=$(BUILD_DATE)
GO_LDFLAGS += -X $(VERSION_PACKAGE).gitCommit=$(COMMIT)
GO_LDFLAGS += -s -w
```

Where `VERSION_PACKAGE` = `github.com/GoogleContainerTools/skaffold/v2/pkg/skaffold/version`.

On macOS, the binary is code-signed after compilation (lines 81-83).

Sources: [Makefile:76-83](), [Makefile:57-60](), [Makefile:14-22](), [Makefile:38](), [Makefile:62-69]()

### Installing Skaffold

Build and install to your system:

```shell
make install
```

The `install` target (lines 85-89):
1. Builds `$(BUILD_DIR)/$(PROJECT)` (triggers compilation)
2. Creates `$(GOBIN)` directory if needed
3. Removes existing `$(GOBIN)/$(PROJECT)` if present
4. Copies binary to `$(GOBIN)/$(PROJECT)`

`GOBIN` defaults to `$GOPATH/bin` if not set (line 15).

Sources: [Makefile:85-89](), [Makefile:15]()

### Verifying Your Build

Check the installed version:

```shell
skaffold version
```

Output containing `dirty` (e.g., `v1.39.1-dirty`) indicates a locally built version with uncommitted changes. The version string is determined by `git describe --always --tags --dirty` (line 47).

Sources: [DEVELOPMENT.md:185-187](), [Makefile:47]()

## Cross-Compilation

### Diagram: Cross-Compilation Target Pattern

```mermaid
graph TB
    Cross["make cross"] --> Platforms["Expand SUPPORTED_PLATFORMS"]
    Platforms --> Target["$(BUILD_DIR)/$(PROJECT)-%"]
    
    Target --> Parse["Parse platform from %"]
    Parse --> ExtractOS["Extract os = firstword"]
    Parse --> ExtractArch["Extract arch = lastword"]
    
    ExtractOS --> SetVars["Set GOOS=$(os)"]
    ExtractArch --> SetVars2["Set GOARCH=$(arch)"]
    
    SetVars --> ComputeFlags["Compute tags and ldflags"]
    SetVars2 --> ComputeFlags
    
    ComputeFlags --> Build["go build with CGO_ENABLED=1"]
    Build --> Binary["out/skaffold-{platform}"]
    Binary --> SHA["shasum -a 256"]
    SHA --> Checksum["out/skaffold-{platform}.sha256"]
    Binary --> File["file command (display info)"]
    
    subgraph "SUPPORTED_PLATFORMS (Makefile:37)"
        P1["linux-amd64"]
        P2["darwin-amd64"]
        P3["windows-amd64.exe"]
        P4["linux-arm64"]
        P5["darwin-arm64"]
    end
    
    subgraph "Platform-Specific Build Tags"
        BT1["GO_BUILD_TAGS_linux = osusergo netgo static_build release"]
        BT2["GO_BUILD_TAGS_windows = release"]
        BT3["GO_BUILD_TAGS_darwin = release"]
    end
    
    subgraph "Platform-Specific Linker Flags"
        LF1["LDFLAGS_linux = -static"]
    end
```

Sources: [Makefile:92-104](), [Makefile:37](), [Makefile:62-69]()

### Building for Multiple Platforms

Cross-compile for all supported platforms:

```shell
make cross
```

The `cross` target (line 94) depends on:

```makefile
$(foreach platform, $(SUPPORTED_PLATFORMS), $(BUILD_DIR)/$(PROJECT)-$(platform))
```

Supported platforms (line 37):
- `linux-amd64`
- `darwin-amd64`
- `windows-amd64.exe`
- `linux-arm64`
- `darwin-arm64`

The pattern rule `$(BUILD_DIR)/$(PROJECT)-%` (lines 96-103):
1. Parses OS from `$*` using `firstword(subst -, ,$*)`
2. Parses arch from `$*` using `lastword(subst -, ,subst .exe,,$*)`
3. Sets platform-specific build tags (lines 64-69)
4. Sets platform-specific ldflags (e.g., `-static` for Linux, line 65)
5. Builds with `CGO_ENABLED=1` and appropriate `GOOS`/`GOARCH`
6. Generates SHA256 checksum using `shasum -a 256`
7. Displays file info using `file` command

Binary naming convention: `out/skaffold-{platform}` (e.g., `out/skaffold-linux-amd64`).

Sources: [Makefile:92-104](), [Makefile:37](), [Makefile:64-69]()

### Building for a Specific Platform

Build for a specific OS/architecture:

```shell
GOOS=linux GOARCH=arm64 make
```

Or invoke the pattern rule directly:

```shell
make out/skaffold-linux-arm64
```

The Makefile respects `GOOS` and `GOARCH` environment variables (lines 16-17), defaulting to your current platform.

Sources: [Makefile:76-83](), [Makefile:16-17](), [Makefile:96-103]()

## Build Customization

You can customize the build process using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `GOPATH` | Go path | `$(shell go env GOPATH)` |
| `GOBIN` | Go binary directory | `$(GOPATH)/bin` if not set |
| `GOOS` | Target operating system | `$(shell go env GOOS)` |
| `GOARCH` | Target architecture | `$(shell go env GOARCH)` |
| `BUILD_DIR` | Output directory | `./out` |
| `VERSION` | Version string | Git tag/commit if not set |
| `LOCAL` | Skip embedded files check | `false` |

Sources: [Makefile:14-19](), [Makefile:43-48](), [Makefile:71-73]()

## Advanced Build Topics

### Diagram: Containerized Release Build

```mermaid
graph TB
    Release["make release"] --> Docker["docker build"]
    Docker --> Version["Set BUILD_ARG VERSION"]
    Docker --> Dockerfile["deploy/skaffold/Dockerfile"]
    
    Dockerfile --> Stage1["FROM build_deps as build"]
    Stage1 --> Stage2["FROM build as builder"]
    Stage2 --> Make["RUN make clean out/skaffold VERSION=$VERSION"]
    Make --> Move["RUN mv out/skaffold /usr/bin/skaffold"]
    
    Move --> Stage3["FROM build as release"]
    Stage3 --> Copy["COPY --from=builder /usr/bin/skaffold"]
    Copy --> Credits["RUN skaffold credits -d /THIRD_PARTY_NOTICES"]
    
    Credits --> Tag1["gcr.io/$GCP_PROJECT/skaffold:$VERSION"]
    Credits --> Tag2["gcr.io/$GCP_PROJECT/skaffold:latest"]
    
    subgraph "Base Image"
        Base["gcr.io/k8s-skaffold/build_deps:latest"]
    end
    
    subgraph "Makefile Variables (Makefile:154-162)"
        V1["VERSION from BUILD_DIR/VERSION"]
        V2["GCP_PROJECT = k8s-skaffold (default)"]
    end
```

Sources: [deploy/skaffold/Dockerfile:16-26](), [Makefile:154-162]()

### Containerized Builds

Build Docker image with Skaffold:

```shell
make release
```

The `release` target (lines 154-162) executes:

```shell
docker build \
  --build-arg VERSION=$(VERSION) \
  -f deploy/skaffold/Dockerfile \
  --target release \
  -t gcr.io/$(GCP_PROJECT)/skaffold:$(VERSION) \
  -t gcr.io/$(GCP_PROJECT)/skaffold:latest \
  .
```

Multi-stage Dockerfile (`deploy/skaffold/Dockerfile`):

| Stage | Base | Action |
|-------|------|--------|
| `build` | `gcr.io/k8s-skaffold/build_deps:latest` | Development dependencies |
| `builder` | `build` | Compiles Skaffold (`make clean out/skaffold`) |
| `release` | `build` | Final image with binary and third-party notices |

The `builder` stage runs:
```dockerfile
RUN make clean out/skaffold VERSION=$VERSION && mv out/skaffold /usr/bin/skaffold
```

The `release` stage:
```dockerfile
COPY --from=builder /usr/bin/skaffold /usr/bin/skaffold
RUN skaffold credits -d /THIRD_PARTY_NOTICES
```

Default `GCP_PROJECT` is `k8s-skaffold` (line 33).

Sources: [deploy/skaffold/Dockerfile:16-26](), [Makefile:154-162](), [Makefile:33]()

### Cloud Build Integration

### Diagram: Cloud Build Release Pipeline

```mermaid
graph TB
    Trigger["make submit-release-trigger"] --> GCloud["gcloud builds submit"]
    GCloud --> Config["deploy/cloudbuild-release.yaml"]
    
    Config --> Step1["Build build_deps image"]
    Step1 --> Step2["Grab secret credentials"]
    Step2 --> Step3["Build skaffold-builder image"]
    Step3 --> Step4["Run make release"]
    Step4 --> Step5["Verify skaffold version"]
    
    Step4 --> Outputs["Push images"]
    
    subgraph "Build Steps (cloudbuild-release.yaml)"
        BS1["gcr.io/cloud-builders/docker build build_deps"]
        BS2["gcr.io/cloud-builders/gcloud (setup-secret.sh)"]
        BS3["gcr.io/cloud-builders/docker build skaffold-builder"]
        BS4["gcr.io/$PROJECT_ID/skaffold-builder:latest make release"]
        BS5["gcr.io/$PROJECT_ID/skaffold:latest skaffold version"]
    end
    
    subgraph "Output Images"
        O1["gcr.io/$PROJECT_ID/skaffold:$TAG_NAME"]
        O2["gcr.io/$PROJECT_ID/skaffold:latest"]
    end
    
    subgraph "Makefile Variables (Makefile:303-307)"
        M1["VERSION=$TAG_NAME"]
        M2["RELEASE_BUCKET"]
        M3["GCP_PROJECT"]
    end
```

Sources: [deploy/cloudbuild-release.yaml:3-54](), [Makefile:303-307]()

Submit a release build to Cloud Build:

```shell
make submit-release-trigger
```

This executes (lines 303-307):

```shell
gcloud builds submit . \
  --config=deploy/cloudbuild-release.yaml \
  --substitutions="_RELEASE_BUCKET=$(RELEASE_BUCKET),TAG_NAME=$(VERSION)"
```

Cloud Build pipeline (`deploy/cloudbuild-release.yaml`):

1. **Build dependencies image** (lines 6-15): Cache `build_deps` from `gcr.io/k8s-skaffold/build_deps:latest`
2. **Setup secrets** (lines 18-20): Run `deploy/setup-secret.sh` to fetch service account keys
3. **Build skaffold-builder** (lines 23-30): Create builder image with all build dependencies
4. **Execute release** (lines 33-39): Run `make release VERSION=$TAG_NAME` in builder container
5. **Verify** (lines 42-45): Test `skaffold version` in final image

Output images (lines 47-49):
- `gcr.io/$PROJECT_ID/skaffold:$TAG_NAME`
- `gcr.io/$PROJECT_ID/skaffold:latest`

Build configuration:
- Machine type: `N1_HIGHCPU_8` (line 52)
- Timeout: 1500s (line 54)

Sources: [deploy/cloudbuild-release.yaml:1-54](), [Makefile:303-307]()

### Integration Testing

### Diagram: Integration Testing in Kind

```mermaid
graph TB
    IntTest["make integration-in-kind"] --> BuildImg["make skaffold-builder"]
    BuildImg --> CreateCfg["Create /tmp/docker-config"]
    CreateCfg --> Network["Ensure docker network 'kind'"]
    Network --> Run["docker run gcr.io/$GCP_PROJECT/skaffold-builder"]
    
    Run --> KindCheck{"Kind cluster exists?"}
    KindCheck -->|No| GenConfig["hack/generate-kind-config.sh"]
    GenConfig --> CreateKind["kind create cluster"]
    CreateKind --> GetKubeconfig["kind get kubeconfig --internal"]
    KindCheck -->|Yes| GetKubeconfig
    
    GetKubeconfig --> MakeInt["make integration"]
    MakeInt --> IntTests["Run integration tests"]
    
    subgraph "Docker Run Environment (Makefile:228-250)"
        E1["-v /var/run/docker.sock"]
        E2["-v $HOME/.gradle:/root/.gradle"]
        E3["-v $HOME/.cache:/root/.cache"]
        E4["-e KUBECONFIG=/tmp/kind-config"]
        E5["-e INTEGRATION_TEST_ARGS"]
        E6["-e IT_PARTITION"]
        E7["--network kind"]
    end
    
    subgraph "Integration Target (Makefile:151-152)"
        I1["Depends on: install"]
        I2["Then runs: integration-tests"]
    end
```

Sources: [Makefile:226-251](), [Makefile:151-152]()

Run integration tests in Kind cluster:

```shell
make integration-in-kind
```

The `integration-in-kind` target (lines 226-250):
1. Builds `skaffold-builder` image (line 227)
2. Creates empty Docker config at `/tmp/docker-config`
3. Ensures `kind` Docker network exists
4. Runs tests in container with:
   - Docker socket mounted (`-v /var/run/docker.sock`)
   - Build cache directories mounted (`.gradle`, `.cache`)
   - Maven settings mounted (`hack/maven/settings.xml`)
   - Network mode: `kind` (for cluster access)
   - Environment variables: `KUBECONFIG`, `INTEGRATION_TEST_ARGS`, `IT_PARTITION`

Container shell script (lines 241-249):
1. Checks if Kind cluster exists: `kind get clusters | grep -q kind`
2. If not, generates config: `hack/generate-kind-config.sh > /tmp/kind-config.yaml`
3. Creates cluster: `kind create cluster --config /tmp/kind-config.yaml`
4. Gets internal kubeconfig: `kind get kubeconfig --internal > /tmp/kind-config`
5. Runs: `make integration`

The `integration` target (line 152) depends on `install` then runs `integration-tests`.

Sources: [Makefile:226-250](), [Makefile:151-152](), [Makefile:140-149]()

## Build System Architecture

### Diagram: Build System Components

```mermaid
graph TB
    subgraph "Build Entry Points"
        Make["Makefile"]
        CloudBuild["deploy/cloudbuild*.yaml"]
        DevScript["hack/build.bat (Windows)"]
    end
    
    subgraph "Core Build Targets (Makefile)"
        T1["$(BUILD_DIR)/$(PROJECT)"]
        T2["install"]
        T3["cross"]
        T4["release"]
        T5["integration-in-kind"]
    end
    
    subgraph "Supporting Scripts (hack/)"
        S1["gotest.sh - Test runner"]
        S2["checks.sh - Validation scripts"]
        S3["linters.sh - Code linting"]
        S4["generate-kind-config.sh - Kind setup"]
        S5["skaffold-deps-sha1.sh - Deps hash"]
    end
    
    subgraph "Docker Build Files (deploy/)"
        D1["skaffold/Dockerfile - Main build"]
        D2["skaffold/Dockerfile.deps - Dependencies"]
        D3["skaffold/Dockerfile.lts - LTS release"]
        D4["skaffold/Dockerfile.skaffold - Distroless"]
        D5["cross/Dockerfile - Cross-compile"]
    end
    
    subgraph "Version Package"
        V1["pkg/skaffold/version/version.go"]
        V2["pkg/diag/version/version.go"]
    end
    
    Make --> T1
    Make --> T2
    Make --> T3
    Make --> T4
    Make --> T5
    
    T1 --> V1
    T1 --> V2
    
    T4 --> D1
    D1 --> D2
    
    T5 --> S4
    
    CloudBuild --> D1
    CloudBuild --> D2
```

Sources: [Makefile:1-361](), [deploy/skaffold/Dockerfile:1-27](), [hack/gotest.sh:1-27]()

The build system comprises:

**1. Makefile** (central build configuration)
- Defines build targets, variables, and dependencies
- Location: root directory
- Primary targets: `make`, `install`, `cross`, `release`, `test`, `integration`

**2. Build Scripts** (`hack/` directory)
- `gotest.sh`: Enhanced test runner with colored output (lines 1-27)
- `checks.sh`: Runs validation scripts (schema, docs, licenses)
- `linters.sh`: Code linting
- `generate-kind-config.sh`: Generates Kind cluster configuration
- `skaffold-deps-sha1.sh`: Computes dependency hash

**3. Docker Build Files** (`deploy/` directory)
- `skaffold/Dockerfile`: Multi-stage build (build → builder → release)
- `skaffold/Dockerfile.deps`: Build dependencies base image
- `skaffold/Dockerfile.lts`: LTS release image
- `skaffold/Dockerfile.skaffold`: Distroless minimal image
- `cross/Dockerfile`: Cross-compilation environment

**4. Cloud Build Configurations**
- `deploy/cloudbuild.yaml`: Edge builds on every commit
- `deploy/cloudbuild-release.yaml`: Release builds on tags
- `deploy/cloudbuild-release-lts.yaml`: LTS release builds

**5. Version Management**

Two version packages exist:
- `pkg/skaffold/version/version.go`: Main Skaffold version
- `pkg/diag/version/version.go`: Diagnostics package version

Version injection via linker flags (lines 57-60):

```makefile
GO_LDFLAGS = -X $(VERSION_PACKAGE).version=$(VERSION)
GO_LDFLAGS += -X $(VERSION_PACKAGE).buildDate=$(BUILD_DATE)
GO_LDFLAGS += -X $(VERSION_PACKAGE).gitCommit=$(COMMIT)
GO_LDFLAGS += -s -w
```

Where:
- `VERSION_PACKAGE` = `github.com/GoogleContainerTools/skaffold/v2/pkg/skaffold/version` (line 43)
- `VERSION` = Git tag/commit (determined at line 47)
- `BUILD_DATE` = Build timestamp (lines 51-55)
- `COMMIT` = `git rev-parse HEAD` (line 44)

The version string in the binary is set at compile time, allowing each build to report its exact provenance.

Sources: [Makefile:43-60](), [pkg/skaffold/version/version.go:1-42](), [pkg/diag/version/version.go:1-42]()

## Additional Build Targets

### Testing and Validation

| Target | Description | Command |
|--------|-------------|---------|
| `test` | Run unit tests, checks, and linters | `make test` |
| `unit-tests` | Run only unit tests | `make unit-tests` |
| `coverage` | Generate coverage report | `make coverage` |
| `quicktest` | Fast unit tests (60s timeout) | `make quicktest` |
| `checks` | Run validation scripts | `make checks` |
| `linters` | Run code linters | `make linters` |

Sources: [Makefile:112-138]()

### Integration Testing Variants

| Target | Description |
|--------|-------------|
| `integration` | Install then run integration tests |
| `integration-tests` | Run integration tests directly |
| `integration-in-kind` | Run in Kind cluster |
| `integration-in-k3d` | Run in K3d cluster |
| `integration-in-docker` | Run in Docker with GCP credentials |

Sources: [Makefile:140-296]()

### Release Targets

| Target | Description |
|--------|-------------|
| `release` | Build release Docker image with version tag |
| `release-build` | Build edge release image |
| `release-lts` | Build LTS release image |
| `release-lts-build` | Build edge LTS image |

Sources: [Makefile:154-191]()

### Utility Targets

| Target | Description |
|--------|-------------|
| `clean` | Remove build artifacts and generated files |
| `$(BUILD_DIR)/VERSION` | Generate VERSION file |
| `build_deps` | Build and push dependencies image |

Sources: [Makefile:193-204]()

## Troubleshooting

### Common Build Issues

**Missing dependencies**: Verify Go (≥1.25.4), Git, and Make are installed:
```shell
go version
git --version
make --version
```

**Permission issues**: If `make install` fails, ensure `$GOBIN` is writable or use:
```shell
sudo make install
```

**Cross-compilation errors**: Ensure CGO dependencies are available for target platform. Linux builds require static linking flags (line 65).

**Embedded files check failure**: If you see embedded files errors during local development, set:
```shell
LOCAL=true make
```
This skips the `$(EMBEDDED_FILES_CHECK)` requirement (lines 71-73).

**Version mismatch**: If `skaffold version` shows unexpected output, check which binary is in your PATH:
```shell
which skaffold
```

Sources: [Makefile:71-73](), [Makefile:15](), [go.mod:3]()

### Windows Build Support

Windows developers have two options:

1. **Batch script**: Use `hack/build.bat` (lines 1-28)
   ```batch
   hack\build.bat
   ```
   This sets `GOOS=windows`, `GOARCH=amd64`, `CGO_ENABLED=1`, and runs the build.

2. **WSL**: Build within Windows Subsystem for Linux using standard Makefile targets.

Sources: [hack/build.bat:14-28]()

## Conclusion

Building Skaffold from source is a straightforward process using the provided Makefile targets. The build system supports local development, cross-compilation for multiple platforms, and containerized builds for releases.

For more information on developing Skaffold, contributing changes, or running tests, refer to the `DEVELOPMENT.md` file in the repository.

Sources: [DEVELOPMENT.md:1-311]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [Makefile](Makefile)
- [Makefile.diag](Makefile.diag)
- [deploy/cloudbuild-release-lts.yaml](deploy/cloudbuild-release-lts.yaml)
- [deploy/cloudbuild-release.yaml](deploy/cloudbuild-release.yaml)
- [deploy/cloudbuild.yaml](deploy/cloudbuild.yaml)
- [deploy/cross/Dockerfile](deploy/cross/Dockerfile)
- [deploy/setup-secret.sh](deploy/setup-secret.sh)
- [deploy/skaffold/Dockerfile](deploy/skaffold/Dockerfile)
- [deploy/skaffold/Dockerfile.lts](deploy/skaffold/Dockerfile.lts)
- [deploy/skaffold/Dockerfile.skaffold](deploy/skaffold/Dockerfile.skaffold)
- [deploy/webhook/Dockerfile](deploy/webhook/Dockerfile)
- [hack/build.bat](hack/build.bat)
- [hack/checks.sh](hack/checks.sh)
- [hack/gotest.sh](hack/gotest.sh)
- [hack/skaffold-deps-sha1.sh](hack/skaffold-deps-sha1.sh)
- [hack/tests/main.go](hack/tests/main.go)
- [integration/build_test.go](integration/build_test.go)
- [integration/config_test.go](integration/config_test.go)
- [integration/debug_test.go](integration/debug_test.go)
- [integration/deploy_test.go](integration/deploy_test.go)
- [integration/dev_test.go](integration/dev_test.go)
- [integration/examples/jib-gradle/skaffold.yaml](integration/examples/jib-gradle/skaffold.yaml)
- [integration/fix_test.go](integration/fix_test.go)
- [integration/helm_test.go](integration/helm_test.go)
- [integration/init_test.go](integration/init_test.go)
- [integration/port_forward_test.go](integration/port_forward_test.go)
- [integration/rpc_test.go](integration/rpc_test.go)
- [integration/run_test.go](integration/run_test.go)
- [integration/skaffold/helper.go](integration/skaffold/helper.go)
- [integration/sync_test.go](integration/sync_test.go)
- [integration/testdata/debug/skaffold.yaml](integration/testdata/debug/skaffold.yaml)
- [integration/testdata/dev/Dockerfile](integration/testdata/dev/Dockerfile)
- [integration/testdata/file-sync/Dockerfile](integration/testdata/file-sync/Dockerfile)
- [integration/testdata/file-sync/foo](integration/testdata/file-sync/foo)
- [integration/testdata/jib/skaffold.yaml](integration/testdata/jib/skaffold.yaml)
- [integration/util.go](integration/util.go)
- [pkg/diag/version/version.go](pkg/diag/version/version.go)
- [pkg/diag/version/version_test.go](pkg/diag/version/version_test.go)

</details>



This document describes the testing framework used within the Skaffold project, focusing on unit tests and integration tests. It covers how tests are structured, executed, and the utilities available for writing new tests. For information on building Skaffold from source, see [7.1](). For details on the continuous integration and deployment pipeline, see [7.3]().

## Unit Tests

Unit tests in Skaffold are co-located with the code they test. They are designed to verify individual functions, methods, or small components in isolation.

### Execution

Unit tests can be executed using the `make quicktest` command:
```bash
make quicktest
```
This command runs a subset of tests with a shorter timeout, suitable for rapid development cycles.

A more comprehensive suite of checks, including unit tests, documentation checks, and linters, can be run using `make test`:
```bash
make test
```
This command invokes the `hack/gotest.sh` script [hack/gotest.sh]() which provides enhanced output, including colored failures, a recap of failed tests, and a list of the slowest tests.

Sources:
- [Makefile:118-121]()
- [Makefile:137-139]()
- [Makefile:112-115]()
- [hack/gotest.sh]()
- [hack/tests/main.go]()

## Integration Tests

Integration tests verify the interaction between multiple Skaffold components and external systems, such as Docker daemons and Kubernetes clusters. These tests are located in the `integration/` directory.

### Execution Environment

Integration tests require a Docker daemon and a Kubernetes cluster. They also depend on various tools used by different builders and deployers, such as `kubectl`, `bazel`, `java`, and `kustomize`.

To run all integration tests:
```bash
make integration
```

For environments where these tools are not readily available or to avoid direct Kubernetes cluster setup, integration tests can be run within a `kind` cluster:
```bash
make integration-in-kind
```
This command leverages `kind` (Kubernetes in Docker) to provision a local Kubernetes cluster for testing.

### Running a Subset of Tests

Specific integration tests can be executed using the `INTEGRATION_TEST_ARGS` environment variable. This allows filtering tests by name or other `go test` flags.

Example: Running tests related to the `dev` command:
```bash
INTEGRATION_TEST_ARGS="-run=TestDev/" make integration
```

### GCP-Specific Integration Tests

A subset of integration tests requires access to a Google Cloud Platform (GCP) project. These tests typically involve pushing images to Google Container Registry (GCR) or using Google Cloud Build (GCB) for artifact builds.

To run GCP-specific integration tests:
```bash
GCP_ONLY=true make integration
```

The `MarkIntegrationTest` function [integration/util.go:57-80]() is used to categorize tests based on their GCP dependency. Tests marked with `NeedsGcp` will only run if `GCP_ONLY=true` is set, while tests marked `CanRunWithoutGcp` will be skipped if `GCP_ONLY=true` is set.

### Test Partitioning

Integration tests can be partitioned across multiple runners using the `IT_PARTITION` environment variable. This is useful for parallelizing test execution in CI/CD pipelines. The `matchesPartition` function [integration/util.go:90-95]() uses a hash of the test name to assign it to a specific partition.

Sources:
- [Makefile:140-149]()
- [Makefile:227-250]()
- [DEVELOPMENT.md:225-262]()
- [integration/util.go:57-80]()
- [integration/util.go:90-95]()

### Integration Test Utilities

The `integration/skaffold` package provides a `RunBuilder` struct [integration/skaffold/helper.go:38-47]() to construct and execute Skaffold commands within integration tests. This builder simplifies setting up test environments and asserting outcomes.

#### `RunBuilder` Usage

The `RunBuilder` offers methods to configure the Skaffold command, such as:
- `InDir(dir string)`: Sets the working directory for the Skaffold command [integration/skaffold/helper.go:160-163]().
- `WithConfig(configFile string)`: Specifies the Skaffold configuration file [integration/skaffold/helper.go:166-169]().
- `InNs(ns string)`: Sets the Kubernetes namespace for deployment [integration/skaffold/helper.go:184-187]().
- `WithEnv(env []string)`: Adds environment variables to the command execution [integration/skaffold/helper.go:190-193]().
- `RunOrFail(t *testing.T)`: Executes the command and fails the test if an error occurs [integration/skaffold/helper.go:258-261]().
- `RunLive(t *testing.T)`: Executes the command in the background, providing a live output stream [integration/skaffold/helper.go:215-227]().

**Diagram: `RunBuilder` Interaction Flow**

```mermaid
graph TD
    A[Test Function] --> B{skaffold.Command(args...)}
    B --> C[RunBuilder Instance]
    C --> D[InDir(dir)]
    C --> E[WithConfig(file)]
    C --> F[InNs(namespace)]
    C --> G[WithEnv(envVars)]
    C --> H[RunOrFail(t)]
    C --> I[RunLive(t)]
    C --> J[RunBackground(t)]
    H --> K{Skaffold CLI Execution}
    I --> L{Skaffold CLI Execution (Live Output)}
    J --> M{Skaffold CLI Execution (Background)}
    K --> N[Test Result (Pass/Fail)]
    L --> O[io.ReadCloser for Output]
    M --> P[Background Process]

    style C fill:#e1f5ff
    style H fill:#ffe1e1
    style I fill:#e1ffe1
    style J fill:#fff4e1
```
Sources:
- [integration/skaffold/helper.go:38-47]()
- [integration/skaffold/helper.go:160-163]()
- [integration/skaffold/helper.go:166-169]()
- [integration/skaffold/helper.go:184-187]()
- [integration/skaffold/helper.go:190-193]()
- [integration/skaffold/helper.go:258-261]()
- [integration/skaffold/helper.go:215-227]()

#### Kubernetes Client Utilities

The `integration` package also provides `NSKubernetesClient` [integration/util.go:159-164]() for interacting with Kubernetes resources within a specific namespace. This client simplifies common operations like waiting for pods or deployments to stabilize.

Key methods include:
- `SetupNamespace(t *testing.T)`: Creates a new Kubernetes namespace for the test and returns an `NSKubernetesClient` instance [integration/util.go:111-141]().
- `WaitForPodsReady(podNames ...string)`: Waits for specified pods to reach a ready state [integration/util.go:200-211]().
- `WaitForDeploymentsToStabilize(depNames ...string)`: Waits for specified deployments to become stable [integration/util.go:313-317]().
- `GetDeployment(depName string)`: Retrieves a Kubernetes Deployment resource [integration/util.go:301-311]().

**Diagram: `NSKubernetesClient` Operations**

```mermaid
graph TD
    A[Test Function] --> B[SetupNamespace(t)]
    B --> C[NSKubernetesClient Instance]
    C --> D[Pods()]
    C --> E[Deployments()]
    C --> F[WaitForPodsReady(names...)]
    C --> G[WaitForDeploymentsToStabilize(names...)]
    C --> H[GetDeployment(name)]
    F --> I{Kubernetes API Call}
    G --> J{Kubernetes API Call}
    H --> K{Kubernetes API Call}

    style C fill:#e1f5ff
    style F fill:#ffe1e1
    style G fill:#e1ffe1
    style H fill:#fff4e1
```
Sources:
- [integration/util.go:159-164]()
- [integration/util.go:111-141]()
- [integration/util.go:200-211]()
- [integration/util.go:313-317]()
- [integration/util.go:301-311]()

#### Example Test Structure

Integration tests typically follow a pattern:
1. Mark the test with `MarkIntegrationTest` to handle GCP dependencies and partitioning [integration/run_test.go:208]().
2. Set up a dedicated Kubernetes namespace using `SetupNamespace` [integration/run_test.go:211]().
3. Use the `skaffold.Command()` builder to execute Skaffold commands [integration/run_test.go:219]().
4. Assert expected outcomes using `NSKubernetesClient` methods or by inspecting command output [integration/run_test.go:221-222]().
5. Clean up resources, often using `skaffold.Delete()` [integration/run_test.go:224]().

```go
func TestRun(t *testing.T) {
	for _, test := range tests {
		t.Run(test.description, func(t *testing.T) {
			MarkIntegrationTest(t, CanRunWithoutGcp)

			ns, client := SetupNamespace(t)
			args := append(test.args, "--cache-artifacts=false")
			// ... (setup test data) ...
			skaffold.Run(args...).InDir(test.dir).InNs(ns.Name).WithEnv(test.env).RunOrFail(t)

			client.WaitForPodsReady(test.pods...)
			client.WaitForDeploymentsToStabilize(test.deployments...)

			skaffold.Delete().InDir(test.dir).InNs(ns.Name).WithEnv(test.env).RunOrFail(t)
		})
	}
}
```
Sources:
- [integration/run_test.go:205-227]()
- [integration/run_test.go:208]()
- [integration/run_test.go:211]()
- [integration/run_test.go:219]()
- [integration/run_test.go:221-222]()
- [integration/run_test.go:224]()

### RPC API Testing

The `integration/rpc_test.go` file contains tests for Skaffold's RPC API. These tests verify that the gRPC and HTTP endpoints function correctly, allowing programmatic interaction with Skaffold.

Key aspects tested include:
- Event streaming: Verifying that events (build, deploy, dev loop) are correctly emitted and can be consumed via RPC [integration/rpc_test.go:64-153]().
- State retrieval: Checking that the current Skaffold state can be queried via RPC [integration/rpc_test.go:244-291]().
- API triggers: Testing the ability to trigger actions (e.g., build, deploy, sync) via RPC calls [integration/dev_test.go:216-220]().

The `apiEvents` and `v2apiEvents` functions [integration/rpc_test.go:392-412](), [integration/rpc_test.go:507-527]() are used to set up RPC clients and stream events for testing.

Sources:
- [integration/rpc_test.go:64-153]()
- [integration/rpc_test.go:244-291]()
- [integration/dev_test.go:216-220]()
- [integration/rpc_test.go:392-412]()
- [integration/rpc_test.go:507-527]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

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



This document describes the Continuous Integration (CI) and Continuous Delivery (CD) pipeline used for the Skaffold project. It covers the build, test, and release processes that ensure the quality and reliability of Skaffold. For information about building Skaffold locally, see [Building Skaffold](#7.1), and for details about Skaffold's testing framework, see [Testing Framework](#7.2).

## Overview

The Skaffold project uses a combination of GitHub Actions and Google Cloud Build to implement its CI/CD pipeline. This pipeline handles everything from validating pull requests to building and releasing official versions of Skaffold.

```mermaid
flowchart TD
    subgraph "Continuous Integration"
        PR["Pull Request"]
        GHA["GitHub Actions"]
        Tests["Unit & Integration Tests"]
        Checks["Linters & Checks"]
        Security["Security Scanning"]
        Performance["Performance Comparison"]
    end
    
    subgraph "Continuous Delivery"
        Merge["Merge to main"]
        GCB["Google Cloud Build"]
        EdgeRelease["Edge Release"]
        TagRelease["Tagged Release"]
        GCS["Google Cloud Storage"]
        GCR["Google Container Registry"]
    end
    
    PR --> GHA
    GHA --> Tests
    GHA --> Checks
    GHA --> Security
    GHA --> Performance
    
    Merge --> GCB
    GCB --> EdgeRelease
    TagRelease --> GCB
    GCB --> GCS
    GCB --> GCR
```

Sources: `.github/workflows/integration-linux.yml`, `.github/workflows/unit-tests-linux.yml`, `.github/workflows/linters-checks.yml`, `.github/workflows/codeql-analysis.yml`, `.github/workflows/scorecards.yml`, `deploy/cloudbuild.yaml`, `deploy/cloudbuild-release.yaml`, `Makefile`

## Continuous Integration

Skaffold's CI process is primarily implemented through GitHub Actions workflows, which run various tests and checks on pull requests and changes to the main branch.

### GitHub Actions Workflows

Skaffold uses multiple GitHub Actions workflows to ensure code quality:

| Workflow | Purpose | Trigger | Source File |
|----------|---------|---------|-------------|
| Unit Tests (Linux) | Run unit tests on Linux | PRs, pushes | `.github/workflows/unit-tests-linux.yml` |
| Unit Tests (Windows) | Run unit tests on Windows | PRs, pushes | `.github/workflows/unit-tests-windows.yml` |
| Unit Tests (Darwin) | Run unit tests on macOS | PRs, pushes | `.github/workflows/unit-tests-darwin.yml` |
| Integration Tests (Linux) | Run integration tests with real Kubernetes | PRs, pushes | `.github/workflows/integration-linux.yml` |
| Linters & Checks | Run linters and validation checks | PRs, pushes | `.github/workflows/linters-checks.yml` |
| CodeQL Analysis | Run security scanning | Schedule (nightly) | `.github/workflows/codeql-analysis.yml` |
| Supply-chain Security | Run OSSF Scorecard checks | Schedule (weekly), pushes to main | `.github/workflows/scorecards.yml` |
| Performance Comparison | Compare performance between versions | PR comment trigger | `.github/workflows/performance-comparison.yml` |

Sources: `.github/workflows/unit-tests-linux.yml`, `.github/workflows/unit-tests-windows.yml`, `.github/workflows/unit-tests-darwin.yml`, `.github/workflows/integration-linux.yml`, `.github/workflows/linters-checks.yml`, `.github/workflows/codeql-analysis.yml`, `.github/workflows/scorecards.yml`, `.github/workflows/performance-comparison.yml`

### Testing Infrastructure

Skaffold's testing infrastructure is designed to ensure comprehensive validation across different platforms and environments.

```mermaid
flowchart TD
    subgraph "Test Execution"
        GoTest["go test"]
        TestFormatter["hack/tests/main.go"]
        TestOutput["Formatted Test Output"]
    end
    
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        QuickTests["Quick Tests"]
    end
    
    subgraph "Test Environments"
        DockerEnv["Docker Environment"]
        K8sEnv["Kubernetes Environment"]
        Minikube["Minikube"]
        KindCluster["Kind Cluster"]
        GKECluster["GKE Cluster"]
    end
    
    UnitTests --> GoTest
    IntegrationTests --> GoTest
    QuickTests --> GoTest
    
    GoTest --> TestFormatter
    TestFormatter --> TestOutput
    
    IntegrationTests --> DockerEnv
    IntegrationTests --> K8sEnv
    
    K8sEnv --> Minikube
    K8sEnv --> KindCluster
    K8sEnv --> GKECluster
```

Sources: `hack/gotest.sh`, `hack/tests/main.go`, `Makefile`, `.github/workflows/integration-linux.yml`

### Key Test Commands

The CI pipeline uses several key commands for testing:

- **Unit Tests**: `make unit-tests` or `./hack/gotest.sh -count=1 -race -short -timeout=90s $(SKAFFOLD_TEST_PACKAGES)`
- **Integration Tests**: `make integration-tests` or `IT_PARTITION=${{ matrix.integration_test_partitions }} make integration-tests`
- **Code Coverage**: `make coverage` or `./hack/gotest.sh -count=1 -race -cover -short -timeout=90s -coverprofile=out/coverage.txt -coverpkg="./pkg/...,./cmd/..." $(SKAFFOLD_TEST_PACKAGES)`
- **Linters**: `make linters` or `./hack/linters.sh`
- **Checks**: `make checks` or `./hack/checks.sh`

The integration tests can be run in various environments:
- Local Kubernetes using `minikube`
- Kind cluster using `make integration-in-kind`
- K3d cluster using `make integration-in-k3d`
- GKE cluster using `make integration-in-docker` with appropriate GCP environment variables

Sources: `Makefile`, `hack/gotest.sh`, `hack/checks.sh`, `hack/linters.sh`

## Continuous Delivery

Skaffold's CD process uses Google Cloud Build to automate the build and release of binaries and container images.

### Build Pipeline

The build pipeline is responsible for compiling Skaffold binaries for multiple platforms and creating container images.

```mermaid
flowchart TD
    subgraph "Build Triggers"
        Push["Push to main"]
        Tag["Git Tag"]
    end
    
    subgraph "Google Cloud Build"
        CloudBuild["Cloud Build"]
        BuildDeps["Build build_deps Image"]
        BuildSkaffold["Build Skaffold"]
        CrossCompile["Cross Compile"]
        BuildImage["Build Container Image"]
    end
    
    subgraph "Artifacts"
        Binaries["Platform Binaries"]
        Image["Container Images"]
        GCSBucket["GCS Bucket"]
        GCRegistry["GCR Repository"]
    end
    
    Push --> CloudBuild
    Tag --> CloudBuild
    
    CloudBuild --> BuildDeps
    BuildDeps --> BuildSkaffold
    BuildSkaffold --> CrossCompile
    BuildSkaffold --> BuildImage
    
    CrossCompile --> Binaries
    BuildImage --> Image
    
    Binaries --> GCSBucket
    Image --> GCRegistry
```

Sources: `deploy/cloudbuild.yaml`, `deploy/cloudbuild-release.yaml`, `Makefile`, `deploy/skaffold/Dockerfile`, `deploy/skaffold/Dockerfile.deps`

### Release Types

Skaffold has two main types of releases:

1. **Edge Releases**: Automated builds from the main branch
   - Triggered by pushes to main
   - Images tagged as `gcr.io/k8s-skaffold/skaffold:edge`
   - Binaries stored in `gs://skaffold/builds/latest`
   - Built using `deploy/cloudbuild.yaml`

2. **Tagged Releases**: Official versioned releases
   - Triggered by git tags
   - Images tagged as `gcr.io/k8s-skaffold/skaffold:latest` and `gcr.io/k8s-skaffold/skaffold:$TAG_NAME`
   - Binaries stored in `gs://skaffold/releases/$VERSION`
   - Built using `deploy/cloudbuild-release.yaml`

Additionally, Skaffold maintains an LTS (Long Term Support) release track with similar patterns but using `-lts` suffixes.

Sources: `Makefile`, `deploy/cloudbuild.yaml`, `deploy/cloudbuild-release.yaml`

### Release Workflow

```mermaid
flowchart TD
    subgraph "Release Process"
        direction LR
        GitTag["Git Tag Creation"]
        TriggerBuild["Trigger Cloud Build"]
        BuildDeps["Build Dependencies"]
        GetCredentials["Get GCP Credentials"]
        BuildBinaries["Build Skaffold Binaries"]
        CrossCompile["Cross-compile for Platforms"]
        CreateImages["Create Container Images"]
        PublishArtifacts["Publish Artifacts"]
    end
    
    subgraph "Destinations"
        GCS["Google Cloud Storage
        gs://skaffold/releases/vX.Y.Z"]
        GCR["Google Container Registry
        gcr.io/k8s-skaffold/skaffold:vX.Y.Z
        gcr.io/k8s-skaffold/skaffold:latest"]
    end
    
    GitTag --> TriggerBuild
    TriggerBuild --> BuildDeps
    BuildDeps --> GetCredentials
    GetCredentials --> BuildBinaries
    BuildBinaries --> CrossCompile
    BuildBinaries --> CreateImages
    CrossCompile --> PublishArtifacts
    CreateImages --> PublishArtifacts
    PublishArtifacts --> GCS
    PublishArtifacts --> GCR
```

Sources: `deploy/cloudbuild-release.yaml`, `Makefile`, `deploy/setup-secret.sh`

### Release Commands

The main release-related Makefile targets are:

- `make release`: Build release artifacts with a specific version
- `make release-build`: Build and tag edge release
- `make release-lts`: Build LTS release artifacts
- `make release-lts-build`: Build and tag LTS edge release
- `make cross`: Cross-compile for all supported platforms
- `make submit-build-trigger`: Submit a build to Google Cloud Build
- `make submit-release-trigger`: Submit a release build to Google Cloud Build

Sources: `Makefile`

## CI/CD Infrastructure

### Build Dependencies

Skaffold maintains a dependency image (`gcr.io/k8s-skaffold/build_deps`) that contains all the tools needed for building and testing. This image is rebuilt when dependencies change, determined by hashing the Dockerfile.deps file with `hack/skaffold-deps-sha1.sh`.

The main build tooling is encapsulated in these Docker images:
- `gcr.io/k8s-skaffold/build_deps`: Base image with build dependencies
- `gcr.io/k8s-skaffold/skaffold-builder`: Image for building Skaffold
- `gcr.io/k8s-skaffold/skaffold`: The actual Skaffold image

Sources: `deploy/skaffold/Dockerfile`, `deploy/skaffold/Dockerfile.deps`, `hack/skaffold-deps-sha1.sh`

### Cross-Platform Support

Skaffold builds for multiple platforms:

```
SUPPORTED_PLATFORMS = linux-amd64 darwin-amd64 windows-amd64.exe linux-arm64 darwin-arm64
```

The build process handles platform-specific requirements:
- Windows: Uses `.exe` extension
- macOS: Applies code signing (`codesign --force --deep --sign - $@`)
- Linux: Builds with static linking

Sources: `Makefile`, `deploy/cross/Dockerfile`

### Build Versioning

Skaffold embeds version information into binaries:

```
GO_LDFLAGS = -X $(VERSION_PACKAGE).version=$(VERSION)
GO_LDFLAGS += -X $(VERSION_PACKAGE).buildDate=$(BUILD_DATE)
GO_LDFLAGS += -X $(VERSION_PACKAGE).gitCommit=$(COMMIT)
GO_LDFLAGS += -s -w
```

This version information is made available through the `pkg/skaffold/version` package and accessible via the `skaffold version` command.

Sources: `Makefile`, `pkg/diag/version/version.go`

## Security in the CI/CD Pipeline

Skaffold incorporates several security measures in its CI/CD pipeline:

1. **Code Scanning**: Uses GitHub CodeQL for daily scanning (`codeql-analysis.yml`)
2. **Supply Chain Security**: Implements OSSF Scorecard checks (`scorecards.yml`)
3. **Secure Secret Management**: Uses GCP-managed secrets for CI/CD credentials
4. **Container Scanning**: Container images are scanned in the GCP environment 

The pipeline retrieves credentials securely using the `deploy/setup-secret.sh` script, which either downloads existing service account keys or creates new ones as needed.

Sources: `.github/workflows/codeql-analysis.yml`, `.github/workflows/scorecards.yml`, `deploy/setup-secret.sh`

## CI/CD Pipeline for Contributors

If you're contributing to Skaffold, here's how the CI/CD pipeline affects your workflow:

1. When you submit a PR, GitHub Actions will automatically run:
   - Unit tests on all supported platforms
   - Integration tests on Linux
   - Linters and various code checks
   
2. For performance testing, a maintainer can trigger performance comparison by:
   - Adding the `help:run-comparisonstats` label, or
   - Commenting `/run-comparisonstats` followed by configuration YAML

3. PRs are only merged after passing required checks. On merge:
   - The changes are automatically built in the edge release
   - The edge release becomes available for immediate testing

4. For documentation-only changes:
   - Tests are skipped if all changes are under the `docs/` directory
   - Maintainers can preview documentation with the `docs-modifications` label

Sources: `.github/workflows/performance-comparison.yml`, `.github/workflows/performance-comparison-label.yml`, `DEVELOPMENT.md`

## Supported Platforms

The Skaffold release process generates binaries for the following platforms:

| Platform | Architecture | File Extension |
|----------|--------------|----------------|
| Linux | amd64 | (none) |
| macOS (Darwin) | amd64 | (none) |
| Windows | amd64 | .exe |
| Linux | arm64 | (none) |
| macOS (Darwin) | arm64 | (none) |

Sources: `Makefile`

## CI/CD Pipeline Maintenance

The CI/CD pipeline itself is maintained through:

1. GitHub workflow files in the `.github/workflows/` directory
2. Cloud Build configuration files in `deploy/`
3. Build scripts in `hack/` directory
4. Dockerfiles in `deploy/skaffold/`

To update the pipeline:
- Modify the corresponding workflow files or build configurations
- Test changes locally when possible
- Submit changes as PRs for review

Sources: `.github/workflows/`, `deploy/cloudbuild.yaml`, `deploy/cloudbuild-release.yaml`, `hack/`

---

# Page: Dependencies and Tooling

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