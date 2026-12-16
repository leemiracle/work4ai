<!-- source: DeepWiki mcp.deepwiki.com · repo GoogleContainerTools/skaffold · page 2 Configuration System · fetched 2026-11-19 -->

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

