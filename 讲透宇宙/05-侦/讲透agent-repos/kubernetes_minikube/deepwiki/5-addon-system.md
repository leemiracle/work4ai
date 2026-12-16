<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes/minikube · page 5 Addon System · fetched 2026-11-19 -->

# Addon System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/minikube/cmd/config/disable.go](cmd/minikube/cmd/config/disable.go)
- [cmd/minikube/cmd/config/enable.go](cmd/minikube/cmd/config/enable.go)
- [cmd/minikube/cmd/config/prompt.go](cmd/minikube/cmd/config/prompt.go)
- [deploy/addons/assets.go](deploy/addons/assets.go)
- [deploy/addons/volcano/volcano-development.yaml.tmpl](deploy/addons/volcano/volcano-development.yaml.tmpl)
- [pkg/addons/addons.go](pkg/addons/addons.go)
- [pkg/addons/addons_test.go](pkg/addons/addons_test.go)
- [pkg/addons/config.go](pkg/addons/config.go)
- [pkg/addons/helm.go](pkg/addons/helm.go)
- [pkg/addons/helm_test.go](pkg/addons/helm_test.go)
- [pkg/addons/validations.go](pkg/addons/validations.go)
- [pkg/addons/validations_test.go](pkg/addons/validations_test.go)
- [pkg/minikube/assets/addons.go](pkg/minikube/assets/addons.go)
- [pkg/minikube/config/extra_options.go](pkg/minikube/config/extra_options.go)
- [site/content/en/docs/contrib/addons.en.md](site/content/en/docs/contrib/addons.en.md)
- [site/content/en/docs/contrib/releasing/gvisor.md](site/content/en/docs/contrib/releasing/gvisor.md)
- [test/integration/testdata/vcjob.yaml](test/integration/testdata/vcjob.yaml)

</details>



The minikube Addon System extends cluster functionality through optional components that can be enabled or disabled. Addons are deployed as Kubernetes manifests or Helm charts and include features like dashboards, ingress controllers, storage provisioners, GPU device plugins, and observability tools.

## System Architecture

The addon system consists of three primary layers: the command interface, the addon management layer, and the deployment layer.

**High-Level Addon System Architecture**

```mermaid
graph TB
    subgraph "CLI Layer"
        EnableCmd["addonsEnableCmd<br/>cmd/minikube/cmd/config/enable.go"]
        DisableCmd["addonsDisableCmd<br/>cmd/minikube/cmd/config/disable.go"]
        ListCmd["addonsListCmd<br/>cmd/minikube/cmd/config/addons_list.go"]
    end
    
    subgraph "Addon Management Layer"
        SetAndSave["SetAndSave()<br/>pkg/addons/addons.go:185-204"]
        RunCallbacks["RunCallbacks()<br/>pkg/addons/addons.go:69-97"]
        EnableOrDisable["EnableOrDisableAddon()<br/>pkg/addons/addons.go:238-312"]
    end
    
    subgraph "Registry Layer"
        AssetsAddons["assets.Addons map<br/>pkg/minikube/assets/addons.go:116-797"]
        ConfigAddons["addons.Addons slice<br/>pkg/addons/config.go:44-249"]
        EmbedFS["embed.FS assets<br/>deploy/addons/assets.go:21-181"]
    end
    
    subgraph "Deployment Layer"
        KubectlDeploy["kubectlCommand()<br/>kubectl apply/delete"]
        HelmDeploy["helmUninstallOrInstall()<br/>pkg/addons/helm.go:69-74"]
        Runner["command.Runner<br/>executes in VM/container"]
    end
    
    EnableCmd --> SetAndSave
    DisableCmd --> SetAndSave
    SetAndSave --> RunCallbacks
    RunCallbacks --> EnableOrDisable
    
    EnableOrDisable --> AssetsAddons
    EnableOrDisable --> ConfigAddons
    EnableOrDisable --> EmbedFS
    
    EnableOrDisable --> KubectlDeploy
    EnableOrDisable --> HelmDeploy
    KubectlDeploy --> Runner
    HelmDeploy --> Runner
```

The system uses two parallel addon registries: `assets.Addons` defines addon metadata and embedded assets, while `addons.Addons` specifies validation and callback functions.

Sources: [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249](), [pkg/addons/addons.go:69-312](), [cmd/minikube/cmd/config/enable.go:36-97]()

## Core Data Structures

The addon system uses two primary structures defined in different packages:

**Addon Definition Structure**

```mermaid
classDiagram
    class AssetsAddon {
        +Assets []*BinAsset
        +enabled bool
        +addonName string
        +Maintainer string
        +VerifiedMaintainer string
        +Docs string
        +Images map[string]string
        +Registries map[string]string
        +HelmChart *HelmChart
        +Name() string
        +IsEnabled(cc) bool
        +IsEnabledOrDefault(cc) bool
    }
    
    class ConfigAddon {
        +name string
        +set setFn
        +validations []setFn
        +callbacks []setFn
    }
    
    class BinAsset {
        +sourcePath string
        +targetDir string
        +targetName string
        +permissions string
        +IsTemplate() bool
        +Evaluate(data) CopyableFile
    }
    
    class HelmChart {
        +Name string
        +Repo string
        +Namespace string
        +Values []string
        +ValueFiles []string
    }
    
    AssetsAddon "1" --> "*" BinAsset : contains
    AssetsAddon "1" --> "0..1" HelmChart : may use
```

The `assets.Addon` structure (defined in [pkg/minikube/assets/addons.go:47-60]()) contains:
- **Assets**: Manifest files and templates (`*BinAsset` references)
- **enabled**: Default enabled state
- **addonName**: Unique identifier
- **Maintainer**: Responsible organization (e.g., "Kubernetes", "minikube", "3rd party")
- **VerifiedMaintainer**: GitHub handle for 3rd party addons
- **Docs**: Documentation URL
- **Images**: Map of image keys to container image references (with digests)
- **Registries**: Default registry for each image
- **HelmChart**: Optional Helm chart configuration

The `addons.Addon` structure (defined in [pkg/addons/config.go:27-32]()) contains:
- **name**: Addon identifier (matches `assets.Addon.addonName`)
- **set**: Function to persist addon state (typically `SetBool`)
- **validations**: Pre-flight checks before enabling
- **callbacks**: Functions to execute during enable/disable

Sources: [pkg/minikube/assets/addons.go:47-80](), [pkg/addons/config.go:27-32](), [pkg/minikube/assets/addons.go:37-44]()

## Command Interface

The addon system exposes three primary CLI commands:

| Command | Implementation | Description |
|---------|---------------|-------------|
| `minikube addons list` | [cmd/minikube/cmd/config/addons_list.go]() | Display available addons and their status |
| `minikube addons enable <name>` | [cmd/minikube/cmd/config/enable.go:36-97]() | Enable an addon with optional custom images/registries |
| `minikube addons disable <name>` | [cmd/minikube/cmd/config/disable.go:31-62]() | Disable an addon and remove its resources |

**Addon Enable Flow**

```mermaid
sequenceDiagram
    participant User
    participant addonsEnableCmd
    participant SetAndSave
    participant RunCallbacks
    participant invoke
    participant EnableOrDisableAddon
    participant Runner
    
    User->>addonsEnableCmd: minikube addons enable dashboard
    addonsEnableCmd->>addonsEnableCmd: isAddonValid("dashboard")
    addonsEnableCmd->>addonsEnableCmd: Check deprecations
    addonsEnableCmd->>SetAndSave: SetAndSave(profile, "dashboard", "true")
    
    SetAndSave->>RunCallbacks: RunCallbacks(cc, "dashboard", "true")
    RunCallbacks->>invoke: invoke validations
    
    alt Validations fail
        invoke-->>User: Return validation error
    end
    
    RunCallbacks->>invoke: invoke callbacks
    invoke->>EnableOrDisableAddon: EnableOrDisableAddon(cc, "dashboard", "true")
    
    EnableOrDisableAddon->>EnableOrDisableAddon: SelectAndPersistImages(addon, cc)
    EnableOrDisableAddon->>EnableOrDisableAddon: GenerateTemplateData(addon, cc)
    EnableOrDisableAddon->>EnableOrDisableAddon: enableOrDisableAddonInternal()
    EnableOrDisableAddon->>Runner: Copy assets to VM/container
    EnableOrDisableAddon->>Runner: kubectl apply -f manifests
    
    EnableOrDisableAddon-->>SetAndSave: Success
    SetAndSave->>SetAndSave: Set(cc, "dashboard", "true")
    SetAndSave->>SetAndSave: config.Write(profile, cc)
    SetAndSave-->>User: "The 'dashboard' addon is enabled"
```

The enable command supports custom image and registry overrides via flags:
```bash
minikube addons enable registry \
  --images=Registry=myregistry:2.8.1 \
  --registries=Registry=myregistry.io
```

Sources: [cmd/minikube/cmd/config/enable.go:36-97](), [pkg/addons/addons.go:185-204](), [pkg/addons/addons.go:69-97](), [pkg/addons/addons.go:238-312]()

## Addon Categories and Examples

Minikube ships with 40+ addons organized by functionality:

| Category | Example Addons | Key Features |
|----------|---------------|--------------|
| **UI & Observability** | dashboard, metrics-server, headlamp, yakd, inspektor-gadget | Cluster visualization, metrics collection, pod inspection |
| **Storage** | default-storageclass, storage-provisioner, storage-provisioner-rancher, volumesnapshots, csi-hostpath-driver | PersistentVolume provisioning, snapshot support |
| **Networking** | ingress, metallb, kong, ingress-dns | Load balancing, ingress controllers, DNS |
| **Registry** | registry, registry-creds, registry-aliases | Local container registry, credential management |
| **Service Mesh** | istio, istio-provisioner | Service mesh control plane |
| **GPU Support** | nvidia-device-plugin, nvidia-driver-installer, amd-gpu-device-plugin | GPU resource scheduling |
| **Security & Auth** | pod-security-policy, gcp-auth | Pod security policies, GCP credential injection |
| **Scheduling** | volcano | Batch job scheduling |
| **Development** | auto-pause, freshpod, gvisor, portainer, cloud-spanner | Auto-pausing, pod restarts, sandboxing, emulators |

### Representative Addon Definitions

**Manifest-based addon (dashboard)**:
```go
"dashboard": NewAddon([]*BinAsset{
    MustBinAsset(addons.DashboardAssets, 
        "dashboard/dashboard-ns.yaml", 
        vmpath.GuestAddonsDir, "dashboard-ns.yaml", "0640"),
    MustBinAsset(addons.DashboardAssets, 
        "dashboard/dashboard-dp.yaml.tmpl", 
        vmpath.GuestAddonsDir, "dashboard-dp.yaml", "0640"),
    // ... more assets
}, false, "dashboard", "Kubernetes", "", "https://...", 
   map[string]string{
       "Dashboard": "kubernetesui/dashboard:v2.7.0@sha256:...",
       "MetricsScraper": "kubernetesui/metrics-scraper:v1.0.8@sha256:...",
   }, 
   map[string]string{
       "Dashboard": "docker.io",
       "MetricsScraper": "docker.io",
   }, nil)
```

**Template-based addon with configuration (ingress)**:
```go
"ingress": NewAddon([]*BinAsset{
    MustBinAsset(addons.IngressAssets,
        "ingress/ingress-deploy.yaml.tmpl",
        vmpath.GuestAddonsDir, "ingress-deploy.yaml", "0640"),
}, false, "ingress", "Kubernetes", "", "https://...",
   map[string]string{
       "IngressController": "ingress-nginx/controller:v1.14.1@sha256:...",
       "KubeWebhookCertgenCreate": "ingress-nginx/kube-webhook-certgen:v1.6.5@sha256:...",
       "KubeWebhookCertgenPatch": "ingress-nginx/kube-webhook-certgen:v1.6.5@sha256:...",
   },
   map[string]string{
       "IngressController": "registry.k8s.io",
       "KubeWebhookCertgenCreate": "registry.k8s.io",
       "KubeWebhookCertgenPatch": "registry.k8s.io",
   }, nil)
```

All addon definitions are stored in the `assets.Addons` map ([pkg/minikube/assets/addons.go:116-797]()) with corresponding callback configurations in `addons.Addons` ([pkg/addons/config.go:44-249]()).

Sources: [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249]()

## Addon Lifecycle and State Management

Addon state is persisted in the cluster configuration file (`$MINIKUBE_HOME/profiles/<profile>/config.json`) as a boolean map:

```go
type ClusterConfig struct {
    // ...
    Addons map[string]bool `json:"addons"`
    // ...
}
```

**Addon State Checking**

```mermaid
flowchart TD
    Start["IsEnabled(cc)"] --> CheckMap{"Addon in<br/>cc.Addons map?"}
    CheckMap -->|Yes| ReturnValue["Return cc.Addons[name]"]
    CheckMap -->|No| ReturnDefault["Return false"]
    
    Start2["IsEnabledOrDefault(cc)"] --> CheckMap2{"Addon in<br/>cc.Addons map?"}
    CheckMap2 -->|Yes| ReturnValue2["Return cc.Addons[name]"]
    CheckMap2 -->|No| ReturnDefaultState["Return addon.enabled<br/>(default state)"]
```

Two addons are enabled by default:
- **default-storageclass**: Provides default StorageClass for PersistentVolumeClaims
- **storage-provisioner**: Dynamically provisions PersistentVolumes

Sources: [pkg/minikube/assets/addons.go:89-107](), [pkg/minikube/assets/addons.go:174-180](), [pkg/minikube/assets/addons.go:188-198]()

**Enable/Disable Lifecycle**

```mermaid
flowchart TD
    Start([EnableOrDisableAddon]) --> CheckAlreadySet{"isAddonAlreadySet()?"}
    CheckAlreadySet -->|Already Set| ReturnEarly["Return (no-op)"]
    CheckAlreadySet -->|Not Set| SelectImages["SelectAndPersistImages(addon, cc)"]
    
    SelectImages --> CheckCluster{"Cluster running?"}
    CheckCluster -->|No| SaveOnly["Set config only, return"]
    CheckCluster -->|Yes| GetRunner["machine.CommandRunner(host)"]
    
    GetRunner --> AddonChecks["addonSpecificChecks(cc, name, enable)"]
    AddonChecks --> GenerateData["GenerateTemplateData(addon, cc, networkInfo)"]
    GenerateData --> InternalEnable["enableOrDisableAddonInternal()"]
    
    InternalEnable --> ProcessAssets["Process BinAssets"]
    ProcessAssets --> CopyFiles["runner.Copy(f)"]
    CopyFiles --> CheckDeployType{"Helm or<br/>kubectl?"}
    
    CheckDeployType -->|Helm| HelmCheck["HelmChart != nil"]
    HelmCheck --> InstallHelm["helmInstallBinary(addon, runner)"]
    InstallHelm --> HelmCmd["helmUninstallOrInstall(ctx, chart, enable)"]
    HelmCmd --> RunHelm["runner.RunCmd(helm upgrade/uninstall)"]
    
    CheckDeployType -->|kubectl| BuildCmd["kubectlCommand(ctx, cc, files, enable)"]
    BuildCmd --> RunKubectl["runner.RunCmd(kubectl apply/delete)"]
    
    RunHelm --> RetryLogic["retry.Expo(apply, 250ms, 2min)"]
    RunKubectl --> RetryLogic
    RetryLogic --> Success([Success])
```

Sources: [pkg/addons/addons.go:238-312](), [pkg/addons/addons.go:418-484]()

## Image and Registry Customization

Users can override default images and registries when enabling addons. This supports air-gapped environments, private registries, and custom image versions.

**Command-line Flags**:
```bash
minikube addons enable registry \
  --images="KubeRegistryProxy=myregistry/proxy:v1.0,Registry=myregistry/registry:3.0" \
  --registries="KubeRegistryProxy=gcr.io,Registry=docker.io"
```

**Image Selection Process**

```mermaid
flowchart TD
    Start["SelectAndPersistImages(addon, cc)"] --> ParseUserImages["parseMapString(viper.GetString(AddonImages))"]
    ParseUserImages --> ParseUserRegs["parseMapString(viper.GetString(AddonRegistries))"]
    ParseUserRegs --> GetStoredImages["cc.CustomAddonImages[addon.Name()]"]
    GetStoredImages --> GetStoredRegs["cc.CustomAddonRegistries[addon.Name()]"]
    
    GetStoredRegs --> MergeImages["mergeMaps(addonImages, userImages)"]
    MergeImages --> OverrideDefaults["overrideDefaults(addon.Images, merged)"]
    OverrideDefaults --> FilterImages["filterKeySpace(addon.Images, final)"]
    
    FilterImages --> MergeRegs["mergeMaps(addonRegs, userRegs)"]
    MergeRegs --> OverrideRegDefaults["overrideDefaults(addon.Registries, merged)"]
    OverrideRegDefaults --> FilterRegs["filterKeySpace(addon.Registries, final)"]
    
    FilterRegs --> PersistImages["cc.CustomAddonImages[name] = finalImages"]
    PersistImages --> PersistRegs["cc.CustomAddonRegistries[name] = finalRegs"]
    PersistRegs --> Return["Return (images, registries, nil)"]
```

The `SelectAndPersistImages` function ([pkg/minikube/assets/addons.go:844-892]()) performs image resolution with precedence:
1. User-provided images via CLI flags (highest priority)
2. Previously saved custom images in cluster config
3. Default images defined in addon definition (fallback)

Image keys must match those defined in the addon's `Images` map. For example, the registry addon uses keys `KubeRegistryProxy` and `Registry` ([pkg/minikube/assets/addons.go:367-389]()).

**Special Registry Handling for Aliyun Mirror**

When `cc.KubernetesConfig.ImageRepository` is set to `constants.AliyunMirror`, the `FixAddonImagesAndRegistries` function ([pkg/minikube/assets/addons.go:917-1032]()) automatically remaps certain images to Aliyun-hosted mirrors using mappings from [deploy/addons/aliyun_mirror.json]().

Sources: [pkg/minikube/assets/addons.go:844-892](), [pkg/minikube/assets/addons.go:799-826](), [pkg/minikube/assets/addons.go:917-1032](), [cmd/minikube/cmd/config/enable.go:83-88]()

## Validation and Callback System

The addon system uses a validation and callback architecture to ensure prerequisites are met and to perform addon-specific actions.

**Validation Functions**

Defined in the `addons.Addon.validations` field ([pkg/addons/config.go:30]()), validations run before any addon changes. Common validations include:

| Validation Function | Purpose | Example Addons |
|---------------------|---------|----------------|
| `isRuntimeContainerd` | Checks if containerd is the container runtime | gvisor |
| `isVolumesnapshotsEnabled` | Warns if volumesnapshots addon is disabled | csi-hostpath-driver |
| `isKVMDriverForNVIDIA` | Verifies KVM driver for GPU support | nvidia-driver-installer, nvidia-gpu-device-plugin |

```go
// Example from pkg/addons/config.go:73-77
{
    name:        "gvisor",
    set:         SetBool,
    validations: []setFn{isRuntimeContainerd},
    callbacks:   []setFn{EnableOrDisableAddon, verifyAddonStatus},
}
```

**Callback Functions**

Defined in the `addons.Addon.callbacks` field ([pkg/addons/config.go:31]()), callbacks execute during enable/disable operations:

| Callback Function | Purpose | Implementation |
|-------------------|---------|----------------|
| `EnableOrDisableAddon` | Core enable/disable logic, applies manifests | [pkg/addons/addons.go:238-312]() |
| `verifyAddonStatus` | Waits for addon pods to be ready | [pkg/addons/addons.go:486-517]() |
| `enableOrDisableStorageClasses` | Manages storage class addons | [pkg/addons/storage_classes.go]() |
| `enableOrDisableAutoPause` | Configures auto-pause systemd service | [pkg/addons/auto_pause.go]() |
| `enableOrDisableGCPAuth` | Mounts GCP credentials | [pkg/addons/gcp_auth.go]() |

**Validation and Callback Execution Flow**

```mermaid
sequenceDiagram
    participant RunCallbacks
    participant invoke as invoke()
    participant Validation as Validation Functions
    participant Callback as Callback Functions
    
    RunCallbacks->>invoke: invoke(cc, name, value, addon.validations)
    
    loop For each validation function
        invoke->>Validation: validationFn(cc, name, value, options)
        alt Validation fails
            Validation-->>invoke: Return error
            invoke-->>RunCallbacks: Return error (stop)
        else ErrSkipThisAddon
            Validation-->>invoke: Return ErrSkipThisAddon
            invoke-->>RunCallbacks: Return ErrSkipThisAddon (stop)
        else Success
            Validation-->>invoke: Return nil (continue)
        end
    end
    
    invoke-->>RunCallbacks: Validations passed
    
    RunCallbacks->>invoke: invoke(cc, name, value, addon.callbacks)
    
    loop For each callback function
        invoke->>Callback: callbackFn(cc, name, value, options)
        alt Callback fails
            Callback-->>invoke: Return error
            invoke-->>RunCallbacks: Return error (stop)
        else Success
            Callback-->>invoke: Return nil (continue)
        end
    end
    
    invoke-->>RunCallbacks: Callbacks complete
```

Sources: [pkg/addons/addons.go:69-97](), [pkg/addons/addons.go:207-222](), [pkg/addons/validations.go:52-88](), [pkg/addons/config.go:44-249]()

**Addon-Specific Checks**

The `addonSpecificChecks` function ([pkg/addons/addons.go:314-370]()) performs runtime checks:

- **ingress**: Displays tunnel tip for KIC driver on macOS/Windows
- **istio**: Warns if cluster has insufficient memory/CPU
- **registry**: Displays forwarded port for KIC driver
- **auto-pause**: Disables systemd service before manifest deletion
- **gcp-auth**: Verifies GCP credentials are mounted
- **volcano**: Blocks enabling with CRI-O runtime (incompatible)

Sources: [pkg/addons/addons.go:314-370]()

## Template Rendering System

Addons can use Go templates (`.tmpl` files) to inject runtime configuration. Templates are rendered using the `Evaluate` method on `BinAsset` objects.

**Template Data Structure**

```go
// Generated by GenerateTemplateData in pkg/minikube/assets/addons.go
type TemplateData struct {
    ImageRepository        string
    LoadBalancerStartIP    string
    LoadBalancerEndIP      string
    CustomIngressCert      string
    ContainerRuntime       string
    ControlPlaneNodeIP     string
    ControlPlaneNodePort   int
    Arch                   string
    ExoticArch             bool
    Images                 map[string]string
    Registries             map[string]string
    CustomRegistries       map[string]string
    NetworkInfo            NetworkInfo
}
```

**Template Processing Flow**

```mermaid
flowchart TD
    Start["enableOrDisableAddonInternal(addon)"] --> LoopAssets["For each asset in addon.Assets"]
    
    LoopAssets --> IsTemplate{"asset.IsTemplate()?"}
    IsTemplate -->|Yes| Evaluate["asset.Evaluate(data)"]
    IsTemplate -->|No| UseAsset["Use asset as-is"]
    
    Evaluate --> ProcessedFile["CopyableFile with rendered content"]
    UseAsset --> ProcessedFile
    
    ProcessedFile --> GetPath["fPath = f.GetTargetDir() + f.GetTargetName()"]
    GetPath --> CheckEnable{"enable?"}
    
    CheckEnable -->|Yes| CopyToVM["runner.Copy(f)"]
    CheckEnable -->|No| RemoveFromVM["runner.Remove(f)"]
    
    CopyToVM --> CollectYAML{"strings.HasSuffix(fPath, .yaml)?"}
    RemoveFromVM --> CollectYAML
    CollectYAML -->|Yes| AddToList["deployFiles = append(deployFiles, fPath)"]
    CollectYAML -->|No| Continue["Continue"]
    
    AddToList --> Continue
    Continue --> MoreAssets{"More assets?"}
    MoreAssets -->|Yes| LoopAssets
    MoreAssets -->|No| DeployFiles["Deploy collected YAML files"]
```

**Example Template Variables**

From the ingress addon deployment template ([deploy/addons/ingress/ingress-deploy.yaml.tmpl]()):
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ingress-nginx-controller
spec:
  template:
    spec:
      containers:
      - image: {{.CustomRegistries.IngressController | default .ImageRepository | default .Registries.IngressController}}{{.Images.IngressController}}
        args:
        - --controller-class=k8s.io/ingress-nginx
```

The template uses:
- `.Images.IngressController`: Image name with digest
- `.Registries.IngressController`: Default registry (registry.k8s.io)
- `.CustomRegistries.IngressController`: User-provided registry override
- `.ImageRepository`: Global registry override (if set)

Sources: [pkg/addons/addons.go:418-451](), [pkg/minikube/assets/addons.go:893-916](), [pkg/minikube/assets/vm_assets.go]()

## Embedded Asset System

Addon manifests and templates are embedded directly into the minikube binary using Go's `embed` package. This eliminates external dependencies and ensures addons are always available.

**Asset Organization**

```
deploy/addons/
├── assets.go                 # embed.FS declarations
├── dashboard/
│   ├── dashboard-ns.yaml
│   ├── dashboard-dp.yaml.tmpl
│   └── ...
├── ingress/
│   └── ingress-deploy.yaml.tmpl
├── registry/
│   ├── registry-rc.yaml.tmpl
│   ├── registry-svc.yaml
│   └── registry-proxy.yaml.tmpl
└── ...
```

**Embed Declarations**

Each addon's files are embedded into a dedicated `embed.FS` variable ([deploy/addons/assets.go:21-181]()):

```go
// DashboardAssets assets for dashboard addon
//go:embed dashboard/*.yaml dashboard/*.tmpl
DashboardAssets embed.FS

// IngressAssets assets for ingress addon
//go:embed ingress/*.tmpl
IngressAssets embed.FS

// RegistryAssets assets for registry addon
//go:embed registry/*.tmpl registry/*.yaml
RegistryAssets embed.FS
```

**Asset Reference in Addon Definitions**

The `MustBinAsset` function ([pkg/minikube/assets/vm_assets.go]()) creates `BinAsset` objects that reference the embedded files:

```go
"registry": NewAddon([]*BinAsset{
    MustBinAsset(
        addons.RegistryAssets,              // embed.FS reference
        "registry/registry-rc.yaml.tmpl",   // source path in embed.FS
        vmpath.GuestAddonsDir,               // target directory (/etc/kubernetes/addons)
        "registry-rc.yaml",                  // target filename
        "0640"),                             // permissions
    // ... more assets
}, ...)
```

When enabled, assets are:
1. Read from the embedded filesystem
2. Rendered (if templates) with runtime data
3. Copied to the guest VM/container at `/etc/kubernetes/addons`
4. Applied to the cluster via `kubectl apply`

Sources: [deploy/addons/assets.go:21-181](), [pkg/minikube/assets/addons.go:367-389]()

## Helm-Based Addon Deployment

Some addons use Helm charts instead of raw Kubernetes manifests. The system automatically installs Helm in the cluster when needed.

**Helm Chart Structure**

```go
type HelmChart struct {
    Name       string      // Release name
    Repo       string      // Chart repository/path
    Namespace  string      // Target namespace
    Values     []string    // --set key=value pairs
    ValueFiles []string    // --values file paths
}
```

**Helm Deployment Flow**

```mermaid
flowchart TD
    Start["enableOrDisableAddonInternal(addon)"] --> CheckHelm{"addon.HelmChart != nil?"}
    CheckHelm -->|No| UseKubectl["Use kubectl deployment path"]
    CheckHelm -->|Yes| TestHelm["runner.RunCmd(test -f /usr/bin/helm)"]
    
    TestHelm --> HelmExists{"Helm installed?"}
    HelmExists -->|No| DownloadHelm["Download get-helm-3 script"]
    DownloadHelm --> InstallHelm["Execute installation script"]
    InstallHelm --> MoveHelm["Move /usr/local/bin/helm to /usr/bin/helm"]
    MoveHelm --> BuildCmd["helmUninstallOrInstall(ctx, chart, enable)"]
    
    HelmExists -->|Yes| BuildCmd
    
    BuildCmd --> CheckAction{"enable?"}
    CheckAction -->|Yes| InstallCmd["installHelmChart(ctx, chart)"]
    CheckAction -->|No| UninstallCmd["uninstallHelmChart(ctx, chart)"]
    
    InstallCmd --> BuildArgs["KUBECONFIG=... helm upgrade --install"]
    UninstallCmd --> BuildUninstallArgs["KUBECONFIG=... helm uninstall"]
    
    BuildArgs --> AddNamespace["--namespace + --create-namespace"]
    AddNamespace --> AddValues["--set for each Values entry"]
    AddValues --> AddValueFiles["--values for each ValueFiles entry"]
    AddValueFiles --> RunCmd["runner.RunCmd(helm command)"]
    
    BuildUninstallArgs --> AddUninstallNS["--namespace if specified"]
    AddUninstallNS --> RunCmd
    
    RunCmd --> Return["Return error or nil"]
```

**Helm Command Construction**

Install command example ([pkg/addons/helm.go:32-54]()):
```bash
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm upgrade --install <name> <repo> \
  --create-namespace \
  --namespace <namespace> \
  --set key1=value1 \
  --set key2=value2 \
  --values /path/to/values.yaml
```

Uninstall command example ([pkg/addons/helm.go:57-66]()):
```bash
sudo KUBECONFIG=/var/lib/minikube/kubeconfig \
  helm uninstall <name> \
  --namespace <namespace>
```

No addons currently use Helm charts in the default distribution, but the infrastructure supports third-party Helm-based addons.

Sources: [pkg/addons/helm.go:32-99](), [pkg/minikube/assets/addons.go:37-44](), [pkg/addons/addons.go:453-464]()

## Creating Custom Addons

Developers can add new addons to minikube by following this process:

### 1. Create Addon Manifests

Create a directory under `deploy/addons/<addon-name>/` with YAML manifests and/or templates:

```
deploy/addons/my-addon/
├── deployment.yaml.tmpl
├── service.yaml
└── rbac.yaml
```

### 2. Add Embed Declaration

In [deploy/addons/assets.go](), declare the embedded filesystem:

```go
// MyAddonAssets assets for my-addon addon
//go:embed my-addon/*.yaml my-addon/*.tmpl
MyAddonAssets embed.FS
```

### 3. Register in Addon Registry

Add entry to `assets.Addons` map in [pkg/minikube/assets/addons.go:116-797]():

```go
"my-addon": NewAddon([]*BinAsset{
    MustBinAsset(
        addons.MyAddonAssets,
        "my-addon/deployment.yaml.tmpl",
        vmpath.GuestAddonsDir,
        "my-addon-deployment.yaml",
        "0640"),
    MustBinAsset(
        addons.MyAddonAssets,
        "my-addon/service.yaml",
        vmpath.GuestAddonsDir,
        "my-addon-service.yaml",
        "0640"),
}, false, "my-addon", "MyCompany", "github-handle", "https://docs.url",
   map[string]string{
       "MyImage": "mycompany/myimage:v1.0@sha256:...",
   },
   map[string]string{
       "MyImage": "docker.io",
   }, nil),
```

### 4. Add Callback Configuration

Add entry to `addons.Addons` slice in [pkg/addons/config.go:44-249]():

```go
{
    name:      "my-addon",
    set:       SetBool,
    callbacks: []setFn{EnableOrDisableAddon},
},
```

### 5. Optional: Add Validations

Create validation functions in [pkg/addons/validations.go]() if the addon has prerequisites:

```go
func isMyAddonCompatible(cc *config.ClusterConfig, _, _ string, _ *run.CommandOptions) error {
    // Check prerequisites
    if !someCondition {
        return errors.New("my-addon requires X")
    }
    return nil
}
```

Then reference in the callback configuration:
```go
{
    name:        "my-addon",
    set:         SetBool,
    validations: []setFn{isMyAddonCompatible},
    callbacks:   []setFn{EnableOrDisableAddon},
}
```

### Future Enhancement

A TODO comment ([pkg/minikube/assets/addons.go:115]()) suggests making addons dynamically loadable from YAML files rather than requiring code changes. This would enable addon installation without modifying the minikube source.

Sources: [site/content/en/docs/contrib/addons.en.md:8-129](), [pkg/minikube/assets/addons.go:116-797](), [pkg/addons/config.go:44-249]()

## Summary

The minikube Addon System provides a flexible and extensible way to enhance a minikube cluster with additional functionality. Through a simple command interface, users can enable or disable various components to customize their Kubernetes development environment.

The system's architecture allows for validation of prerequisites, customization of images and registries, and proper integration with the Kubernetes API, ensuring that addons work reliably across different environments and configurations.

---

