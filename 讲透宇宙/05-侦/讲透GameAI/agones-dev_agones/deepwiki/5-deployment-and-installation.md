<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 5 Deployment and Installation · fetched 2026-11-12 -->

# Deployment and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- install/helm/agones/Chart.yaml
- install/helm/agones/templates/controller.yaml
- install/helm/agones/templates/extensions-deployment.yaml
- install/helm/agones/templates/ping.yaml
- install/helm/agones/templates/priority-class.yaml
- install/helm/agones/templates/service.yaml
- install/helm/agones/templates/service/allocation.yaml
- install/helm/agones/templates/serviceaccounts/controller.yaml
- install/helm/agones/templates/serviceaccounts/sdk.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- [site/content/en/docs/Installation/Install Agones/helm.md](site/content/en/docs/Installation/Install Agones/helm.md)
- test/e2e/allocator/pod_termination_test.go
- test/e2e/allochelper/helper_func.go
- test/e2e/extensions/high_availability_test.go
- test/e2e/extensions/main_test.go

</details>



This document covers the installation of Agones on Kubernetes clusters, including prerequisites, installation methods, and the resulting system architecture. For detailed Helm configuration options, see [Helm Installation](#5.1). For component-specific configuration, see [Component Configuration](#5.2). For production deployment considerations, see [High Availability and Scaling](#5.3).

## Purpose and Scope

This page explains how to deploy Agones to a Kubernetes cluster using either Helm charts or raw YAML manifests. It covers the installation process, the components that get deployed, namespace organization, and verification steps. The guide assumes you have a supported Kubernetes cluster and basic familiarity with `kubectl` and Helm.

## Prerequisites

Agones requires the following to install:

| Requirement | Specification |
|-------------|---------------|
| **Kubernetes Cluster** | Version 1.32, 1.33, or 1.34 (see supported versions) |
| **Helm** | Version 3.2.3 or higher (for Helm installation) |
| **kubectl** | Configured with cluster access |
| **Cluster Access** | Sufficient permissions to create namespaces, CRDs, and cluster-level resources |

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:9-12](), [CHANGELOG.md:88]()

## Installation Methods

Agones can be installed using two primary methods:

### Helm Chart Installation

The recommended installation method uses the official Helm chart:

```bash
helm repo add agones https://agones.dev/chart/stable
helm repo update
helm install my-release --namespace agones-system --create-namespace agones/agones
```

This installs Agones version `1.57.0-dev` (current development version) from the chart repository. The Helm chart handles:
- CRD installation and lifecycle management
- Service account and RBAC setup
- TLS certificate generation for webhooks
- Component deployment with default configurations

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:18-24](), [install/helm/agones/Chart.yaml:18-19]()

### YAML Manifest Installation

Alternatively, install using pre-generated YAML manifests:

```bash
kubectl apply -f https://github.com/googleforgames/agones/releases/download/v1.57.0-dev/install.yaml
```

The raw manifest at [install/yaml/install.yaml]() contains all necessary resources but provides less flexibility than Helm for configuration customization.

**Sources:** [install/yaml/install.yaml:1-10]()

### Makefile-Based Installation (Development)

For development workflows, the Makefile provides an `install` target:

```bash
make install REGISTRY=<registry> VERSION=<version>
```

This target invokes `helm upgrade --install` with development-specific settings such as:
- `IMAGE_PULL_POLICY="Always"`
- `ALWAYS_PULL_SIDECAR=true`
- `LOG_LEVEL="debug"`
- Feature gates enabled via `ALPHA_FEATURE_GATES`

**Sources:** [build/Makefile:439-473]()

## Installation Flow

```mermaid
graph TB
    subgraph "User Actions"
        HelmRepo["helm repo add agones"]
        HelmInstall["helm install my-release agones/agones"]
        YAMLApply["kubectl apply -f install.yaml"]
    end
    
    subgraph "Pre-Installation"
        CreateNS["Create agones-system namespace"]
        GenCerts["Generate TLS Certificates<br/>(if agones.controller.generateTLS=true)"]
    end
    
    subgraph "CRD Installation"
        InstallFleetCRD["Fleet CRD<br/>fleets.agones.dev"]
        InstallGSCRD["GameServer CRD<br/>gameservers.agones.dev"]
        InstallGSSCRD["GameServerSet CRD<br/>gameserversets.agones.dev"]
        InstallFASCRD["FleetAutoscaler CRD<br/>fleetautoscalers.autoscaling.agones.dev"]
        InstallGSACRD["GameServerAllocation CRD<br/>gameserverallocations.allocation.agones.dev"]
        InstallGSAPCRD["GameServerAllocationPolicy CRD<br/>gameserverallocationpolicies.multicluster.agones.dev"]
    end
    
    subgraph "RBAC Setup"
        CreateSA["ServiceAccounts:<br/>agones-controller, agones-allocator,<br/>agones-sdk"]
        CreateCR["ClusterRoles & ClusterRoleBindings"]
    end
    
    subgraph "Component Deployment"
        DeployController["Deployment: agones-controller<br/>(replicas=2)"]
        DeployExtensions["Deployment: agones-extensions<br/>(replicas=2)"]
        DeployAllocator["Deployment: agones-allocator<br/>(replicas=3)"]
        DeployPing["Deployment: agones-ping<br/>(replicas=2)"]
    end
    
    subgraph "Services & Networking"
        ControllerSvc["Service: agones-controller-service<br/>(Webhooks)"]
        AllocatorSvc["Service: agones-allocator<br/>(LoadBalancer)"]
        PingSvc["Services: agones-ping-http/udp<br/>(LoadBalancer)"]
    end
    
    subgraph "Additional Resources"
        PriorityClass["PriorityClass: agones-system"]
        PDB["PodDisruptionBudgets"]
        Secrets["Secrets: TLS certs, allocator-client-ca"]
    end
    
    HelmInstall --> CreateNS
    YAMLApply --> CreateNS
    
    CreateNS --> GenCerts
    GenCerts --> InstallFleetCRD
    
    InstallFleetCRD --> InstallGSCRD
    InstallGSCRD --> InstallGSSCRD
    InstallGSSCRD --> InstallFASCRD
    InstallFASCRD --> InstallGSACRD
    InstallGSACRD --> InstallGSAPCRD
    
    InstallGSAPCRD --> CreateSA
    CreateSA --> CreateCR
    CreateCR --> PriorityClass
    PriorityClass --> Secrets
    
    Secrets --> DeployController
    Secrets --> DeployExtensions
    Secrets --> DeployAllocator
    Secrets --> DeployPing
    
    DeployController --> ControllerSvc
    DeployExtensions --> ControllerSvc
    DeployAllocator --> AllocatorSvc
    DeployPing --> PingSvc
    
    DeployController --> PDB
    DeployExtensions --> PDB
```

**Sources:** [install/helm/agones/templates/controller.yaml:19-44](), [install/helm/agones/templates/service/allocation.yaml:144-167](), [install/yaml/install.yaml:1-52]()

## Deployed Architecture

Upon successful installation, Agones deploys the following components to the `agones-system` namespace:

```mermaid
graph TB
    subgraph "agones-system namespace"
        subgraph "Control Plane Deployments"
            Controller["agones-controller<br/>Deployment<br/>Replicas: 2<br/>Image: agones-controller:1.57.0-dev"]
            Extensions["agones-extensions<br/>Deployment<br/>Replicas: 2<br/>Image: agones-extensions:1.57.0-dev"]
            Allocator["agones-allocator<br/>Deployment<br/>Replicas: 3<br/>Image: agones-allocator:1.57.0-dev"]
            Ping["agones-ping<br/>Deployment<br/>Replicas: 2<br/>Image: agones-ping:1.57.0-dev"]
        end
        
        subgraph "Services"
            ControllerSvc["agones-controller-service<br/>ClusterIP<br/>Port 443 (webhooks)"]
            AllocatorSvc["agones-allocator<br/>LoadBalancer<br/>Port 443 (gRPC/HTTPS)"]
            AllocatorMetricsSvc["agones-allocator-metrics-service<br/>ClusterIP<br/>Port 8080"]
            PingHTTP["agones-ping-http-service<br/>LoadBalancer<br/>Port 80"]
            PingUDP["agones-ping-udp-service<br/>LoadBalancer<br/>Port 50000 (UDP)"]
        end
        
        subgraph "ServiceAccounts"
            ControllerSA["agones-controller"]
            AllocatorSA["agones-allocator"]
        end
        
        subgraph "Secrets"
            ManualCert["agones-manual-cert<br/>(Webhook TLS)"]
            AllocatorTLS["allocator-tls<br/>(Allocator server cert)"]
            AllocatorClientCA["allocator-client-ca<br/>(Client CA for mTLS)"]
            AllocatorTLSCA["allocator-tls-ca<br/>(Server CA)"]
        end
        
        subgraph "PodDisruptionBudgets"
            ControllerPDB["agones-controller-pdb<br/>minAvailable: 1"]
            ExtensionsPDB["agones-extensions-pdb<br/>minAvailable: 1"]
        end
    end
    
    subgraph "default namespace"
        SDKSA["agones-sdk<br/>ServiceAccount"]
        GSPod["GameServer Pods<br/>(User workload)"]
    end
    
    subgraph "Cluster-Scope Resources"
        PriorityClassRes["PriorityClass<br/>agones-system<br/>value: 1000000"]
        CRDs["CustomResourceDefinitions<br/>Fleet, GameServer, GameServerSet,<br/>FleetAutoscaler, GameServerAllocation,<br/>GameServerAllocationPolicy"]
        ClusterRoles["ClusterRoles & Bindings<br/>agones-controller, agones-allocator,<br/>agones-sdk"]
        APIService["APIService<br/>v1.allocation.agones.dev"]
        Webhooks["MutatingWebhookConfiguration<br/>ValidatingWebhookConfiguration"]
    end
    
    Controller --> ControllerSA
    Extensions --> ControllerSA
    Allocator --> AllocatorSA
    
    Controller --> ControllerSvc
    Extensions --> ControllerSvc
    Allocator --> AllocatorSvc
    Allocator --> AllocatorMetricsSvc
    Ping --> PingHTTP
    Ping --> PingUDP
    
    Controller --> ManualCert
    Extensions --> ManualCert
    Allocator --> AllocatorTLS
    Allocator --> AllocatorClientCA
    Allocator --> AllocatorTLSCA
    
    Controller -.->|manages| GSPod
    GSPod --> SDKSA
    
    ControllerSA -.->|uses| ClusterRoles
    AllocatorSA -.->|uses| ClusterRoles
    SDKSA -.->|uses| ClusterRoles
    
    Controller -.->|reconciles| CRDs
    Extensions -.->|validates| Webhooks
    Allocator -.->|serves| APIService
```

**Sources:** [install/yaml/install.yaml:11-52](), [install/helm/agones/templates/controller.yaml](), [install/helm/agones/templates/extensions-deployment.yaml](), [install/helm/agones/templates/service/allocation.yaml](), [install/helm/agones/values.yaml:58-220]()

## Component Responsibilities

| Component | Purpose | Default Replicas | Ports |
|-----------|---------|------------------|-------|
| `agones-controller` | Manages GameServer, Fleet, GameServerSet lifecycle; handles reconciliation loops | 2 | 8080 (HTTP metrics), 8081 (webhooks) |
| `agones-extensions` | Hosts validating/mutating webhooks for CRD validation; serves Allocation API extension | 2 | 8080 (HTTP), 8081 (webhooks) |
| `agones-allocator` | Processes GameServerAllocation requests; handles multi-cluster allocation | 3 | 8443 (gRPC/HTTPS), 8080 (metrics) |
| `agones-ping` | Health check service for testing cluster connectivity | 2 | 8080 (HTTP), 8080 (UDP) |

**Sources:** [install/helm/agones/values.yaml:58-218](), [install/helm/agones/templates/controller.yaml:109-111](), [install/helm/agones/templates/extensions-deployment.yaml:108-110](), [install/helm/agones/templates/service/allocation.yaml:239-241]()

## Namespace Organization

Agones uses a multi-namespace architecture:

```mermaid
graph LR
    subgraph "agones-system namespace"
        ControlPlane["Control Plane Components<br/>controller, extensions,<br/>allocator, ping"]
        Secrets["TLS Secrets & Certificates"]
    end
    
    subgraph "default namespace (configurable)"
        SDKServiceAccount["agones-sdk ServiceAccount"]
        GameServers["GameServer Pods<br/>(game workload + SDK sidecar)"]
    end
    
    subgraph "custom-game-namespace (optional)"
        SDKServiceAccount2["agones-sdk ServiceAccount"]
        GameServers2["GameServer Pods"]
    end
    
    ControlPlane -.->|watches & manages| GameServers
    ControlPlane -.->|watches & manages| GameServers2
    
    GameServers --> SDKServiceAccount
    GameServers2 --> SDKServiceAccount2
```

The `agones-system` namespace contains all control plane components, while GameServers can be deployed in one or more game server namespaces (default is `default`). Each game server namespace requires its own `agones-sdk` ServiceAccount for SDK sidecar authentication.

To configure additional namespaces during installation:

```bash
helm install my-release agones/agones \
  --set "gameservers.namespaces={default,xbox,ps4}" \
  --namespace agones-system
```

**Note:** Namespaces must be created before installation.

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:49-70](), [install/helm/agones/values.yaml:347-349](), [install/helm/agones/templates/serviceaccounts/sdk.yaml:15-31]()

## Service Accounts and RBAC

Agones creates three primary service accounts with cluster-scoped permissions:

### agones-controller ServiceAccount

Located in `agones-system` namespace. Permissions include:
- Create/update/delete Pods
- Manage GameServer, Fleet, GameServerSet custom resources
- Update status subresources for Fleets and GameServerSets
- Create/update coordination.k8s.io Leases (for leader election)

**Sources:** [install/helm/agones/templates/serviceaccounts/controller.yaml:33-105](), [install/yaml/install.yaml:66-135]()

### agones-allocator ServiceAccount

Located in `agones-system` namespace. Permissions include:
- Read GameServers across all namespaces
- Update GameServer allocations
- Read GameServerAllocationPolicies
- Create events for allocation tracking

**Sources:** [install/yaml/install.yaml:53-64]()

### agones-sdk ServiceAccount

Created in each game server namespace (e.g., `default`). Permissions include:
- List/patch/watch GameServers in the namespace
- Create/patch events for SDK operations

The SDK sidecar uses this account to update GameServer state (Ready, Allocated, etc.) via the Kubernetes API.

**Sources:** [install/helm/agones/templates/serviceaccounts/sdk.yaml:32-72](), [install/yaml/install.yaml:105-114]()

## TLS Certificate Management

Agones uses TLS certificates for secure communication:

```mermaid
graph TB
    subgraph "Certificate Generation (if generateTLS=true)"
        HelmHook["Helm Pre-Install Hook"]
        GenControllerCert["Generate agones-manual-cert<br/>for controller/extensions webhooks"]
        GenAllocatorCert["Generate allocator-tls<br/>for allocator server"]
        GenAllocatorCA["Generate allocator-tls-ca<br/>and allocator-client-ca"]
    end
    
    subgraph "Certificate Storage"
        ManualCertSecret["Secret: agones-manual-cert<br/>namespace: agones-system<br/>server.crt, server.key"]
        AllocatorTLSSecret["Secret: allocator-tls<br/>namespace: agones-system<br/>tls.crt, tls.key"]
        AllocatorCASecret["Secret: allocator-tls-ca<br/>namespace: agones-system<br/>tls-ca.crt"]
        ClientCASecret["Secret: allocator-client-ca<br/>namespace: agones-system<br/>ca.crt"]
    end
    
    subgraph "Certificate Usage"
        ControllerPod["agones-controller Pod"]
        ExtensionsPod["agones-extensions Pod"]
        AllocatorPod["agones-allocator Pod"]
    end
    
    subgraph "Webhook Registration"
        MutatingWH["MutatingWebhookConfiguration"]
        ValidatingWH["ValidatingWebhookConfiguration"]
        AllocationAPI["APIService<br/>v1.allocation.agones.dev"]
    end
    
    HelmHook --> GenControllerCert
    HelmHook --> GenAllocatorCert
    HelmHook --> GenAllocatorCA
    
    GenControllerCert --> ManualCertSecret
    GenAllocatorCert --> AllocatorTLSSecret
    GenAllocatorCA --> AllocatorCASecret
    GenAllocatorCA --> ClientCASecret
    
    ManualCertSecret --> ControllerPod
    ManualCertSecret --> ExtensionsPod
    ManualCertSecret --> MutatingWH
    ManualCertSecret --> ValidatingWH
    ManualCertSecret --> AllocationAPI
    
    AllocatorTLSSecret --> AllocatorPod
    ClientCASecret --> AllocatorPod
```

By default, Agones generates self-signed certificates during installation. To use custom certificates:

```bash
helm install my-release agones/agones \
  --set agones.controller.generateTLS=false \
  --set agones.controller.tlsCert="<base64-cert>" \
  --set agones.controller.tlsKey="<base64-key>" \
  --namespace agones-system
```

**Sources:** [install/helm/agones/values.yaml:71-83](), [install/yaml/install.yaml:116-178](), [site/content/en/docs/Installation/Install Agones/helm.md:175-177]()

## Configuration Values

Key Helm configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `agones.image.registry` | Container registry for all images | `us-docker.pkg.dev/agones-images/release` |
| `agones.image.tag` | Image tag for all components | `1.57.0-dev` |
| `agones.featureGates` | URL-encoded feature gate flags | `""` |
| `agones.controller.replicas` | Number of controller replicas | `2` |
| `agones.extensions.replicas` | Number of extensions replicas | `2` |
| `agones.allocator.replicas` | Number of allocator replicas | `3` |
| `agones.ping.replicas` | Number of ping replicas | `2` |
| `agones.crds.install` | Install CRDs with the chart | `true` |
| `agones.crds.cleanupOnDelete` | Delete GameServers on chart deletion | `true` |
| `gameservers.namespaces` | Namespaces where GameServers can be deployed | `[default]` |
| `gameservers.minPort` | Minimum port for GameServer allocation | `7000` |
| `gameservers.maxPort` | Maximum port for GameServer allocation | `8000` |

For the complete list of configuration options, see [Component Configuration](#5.2).

**Sources:** [install/helm/agones/values.yaml:17-361](), [site/content/en/docs/Installation/Install Agones/helm.md:89-361]()

## Installation Verification

After installation, verify that all components are running:

```bash
kubectl get pods -n agones-system
```

Expected output:
```
NAME                                 READY   STATUS    RESTARTS   AGE
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-allocator-xxxxxxxxx-xxxxx     1/1     Running   0          2m
agones-controller-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-controller-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-extensions-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-extensions-xxxxxxxxx-xxxxx    1/1     Running   0          2m
agones-ping-xxxxxxxxx-xxxxx          1/1     Running   0          2m
agones-ping-xxxxxxxxx-xxxxx          1/1     Running   0          2m
```

Verify CRDs are installed:

```bash
kubectl get crds | grep agones
```

Expected output includes:
```
fleetautoscalers.autoscaling.agones.dev
fleets.agones.dev
gameserverallocationpolicies.multicluster.agones.dev
gameserverallocations.allocation.agones.dev
gameservers.agones.dev
gameserversets.agones.dev
```

Test that the allocator service is accessible:

```bash
kubectl get svc -n agones-system agones-allocator
```

**Sources:** [test/e2e/allocator/pod_termination_test.go:40-67](), [test/e2e/extensions/high_availability_test.go:32-69]()

## Upgrading Agones

To upgrade an existing Agones installation:

```bash
helm repo update
helm upgrade my-release agones/agones --namespace agones-system
```

To upgrade with specific values preserved:

```bash
helm upgrade my-release agones/agones \
  --reuse-values \
  --set agones.image.tag=1.57.0 \
  --namespace agones-system
```

**Important:** CRD upgrades require special handling. Helm does not automatically upgrade CRDs. To upgrade CRDs:

```bash
kubectl apply -f https://github.com/googleforgames/agones/releases/download/v1.57.0/install.yaml
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:65-70](), [build/Makefile:449-473]()

## Uninstalling Agones

To uninstall Agones:

```bash
helm uninstall my-release --namespace agones-system
```

By default, this triggers a cleanup job that deletes all GameServers and their backing Pods before removing CRDs. This is controlled by `agones.crds.cleanupOnDelete=true`.

The cleanup job has a TTL configured by `agones.crds.cleanupJobTTL` (default 60 seconds), after which Kubernetes automatically removes the Job and its Pods.

To uninstall without cleanup:

```bash
helm uninstall my-release \
  --namespace agones-system \
  --no-hooks
```

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:72-78](), [install/helm/agones/values.yaml:108-113](), [build/Makefile:483-485]()

## PodDisruptionBudgets

Agones installs PodDisruptionBudgets to protect control plane availability during cluster maintenance:

| PodDisruptionBudget | Target | Policy |
|---------------------|--------|--------|
| `agones-controller-pdb` | `agones-controller` pods | `minAvailable: 1` |
| `agones-extensions-pdb` | `agones-extensions` pods | `minAvailable: 1` |
| `agones-gameserver-safe-to-evict-false` | GameServers with label `agones.dev/safe-to-evict: "false"` | `maxUnavailable: 0%` |

These ensure that during node drains or cluster autoscaling:
- At least one controller replica remains available
- At least one extensions replica remains available (for webhooks)
- GameServers marked as not safe to evict are never evicted

**Sources:** [install/yaml/install.yaml:11-52](), [install/helm/agones/templates/controller.yaml](), [install/helm/agones/values.yaml:107-108]()

## Image Pull Secrets

If using a private container registry, configure image pull secrets:

```bash
kubectl create secret docker-registry agones-pull-secret \
  --docker-server=<registry> \
  --docker-username=<username> \
  --docker-password=<password> \
  --namespace agones-system

kubectl create secret docker-registry agones-pull-secret \
  --docker-server=<registry> \
  --docker-username=<username> \
  --docker-password=<password> \
  --namespace default
```

Then install with:

```bash
helm install my-release agones/agones \
  --set agones.image.controller.pullSecret=agones-pull-secret \
  --namespace agones-system
```

The pull secret must exist in both `agones-system` (for control plane components) and game server namespaces (for SDK sidecar).

**Sources:** [site/content/en/docs/Installation/Install Agones/helm.md:148](), [install/helm/agones/templates/controller.yaml:132]()

## Node Affinity and Tolerations

For production deployments, Agones components should run on dedicated nodes. By default, Agones uses node affinity to *prefer* nodes labeled with `agones.dev/agones-system=true`:

```yaml
affinity:
  nodeAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
    - weight: 1
      preference:
        matchExpressions:
        - key: agones.dev/agones-system
          operator: Exists
```

And tolerates the taint `agones.dev/agones-system=true:NoExecute`:

```yaml
tolerations:
- key: "agones.dev/agones-system"
  operator: "Equal"
  value: "true"
  effect: "NoExecute"
```

To *require* dedicated nodes (recommended for production):

```bash
helm install my-release agones/agones \
  --set agones.requireDedicatedNodes=true \
  --namespace agones-system
```

This changes the node affinity to `requiredDuringSchedulingIgnoredDuringExecution`, ensuring Agones components only run on labeled nodes.

**Sources:** [install/helm/agones/templates/controller.yaml:74-96](), [install/helm/agones/values.yaml:55](), [site/content/en/docs/Installation/Install Agones/helm.md:29-35]()

## Priority Classes

Agones creates a `PriorityClass` named `agones-system` with value `1000000` to ensure control plane components are prioritized over game server workloads during resource contention:

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: agones-system
value: 1000000
globalDefault: false
description: "This priority class should be used for Agones service pods only."
```

All Agones control plane Pods reference this priority class via `priorityClassName: agones-system`.

**Sources:** [install/yaml/install.yaml:2-9](), [install/helm/agones/templates/priority-class.yaml:1-9](), [install/helm/agones/values.yaml:52-53]()

---

