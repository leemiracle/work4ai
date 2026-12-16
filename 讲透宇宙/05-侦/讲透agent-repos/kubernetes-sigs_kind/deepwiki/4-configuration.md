<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/kind · page 4 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/apis/config/v1alpha4/default.go](pkg/apis/config/v1alpha4/default.go)
- [pkg/apis/config/v1alpha4/doc.go](pkg/apis/config/v1alpha4/doc.go)
- [pkg/apis/config/v1alpha4/types.go](pkg/apis/config/v1alpha4/types.go)
- [pkg/apis/config/v1alpha4/yaml.go](pkg/apis/config/v1alpha4/yaml.go)
- [pkg/apis/config/v1alpha4/zz_generated.deepcopy.go](pkg/apis/config/v1alpha4/zz_generated.deepcopy.go)
- [pkg/build/nodeimage/containerd.go](pkg/build/nodeimage/containerd.go)
- [pkg/cluster/internal/kubeadm/const.go](pkg/cluster/internal/kubeadm/const.go)
- [pkg/cluster/internal/kubeadm/doc.go](pkg/cluster/internal/kubeadm/doc.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/encode.go)
- [pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go](pkg/cluster/internal/kubeconfig/internal/kubeconfig/read.go)
- [pkg/cluster/internal/providers/docker/network_integration_test.go](pkg/cluster/internal/providers/docker/network_integration_test.go)
- [pkg/internal/apis/config/convert_v1alpha4.go](pkg/internal/apis/config/convert_v1alpha4.go)
- [pkg/internal/apis/config/default.go](pkg/internal/apis/config/default.go)
- [pkg/internal/apis/config/encoding/convert.go](pkg/internal/apis/config/encoding/convert.go)
- [pkg/internal/apis/config/encoding/load.go](pkg/internal/apis/config/encoding/load.go)
- [pkg/internal/apis/config/types.go](pkg/internal/apis/config/types.go)
- [pkg/internal/apis/config/validate.go](pkg/internal/apis/config/validate.go)
- [pkg/internal/apis/config/validate_test.go](pkg/internal/apis/config/validate_test.go)
- [pkg/internal/apis/config/zz_generated.deepcopy.go](pkg/internal/apis/config/zz_generated.deepcopy.go)
- [pkg/internal/patch/doc.go](pkg/internal/patch/doc.go)
- [pkg/internal/patch/json6902patch.go](pkg/internal/patch/json6902patch.go)
- [pkg/internal/patch/kubeadm_merge.go](pkg/internal/patch/kubeadm_merge.go)
- [pkg/internal/patch/kubeyaml.go](pkg/internal/patch/kubeyaml.go)
- [pkg/internal/patch/kubeyaml_test.go](pkg/internal/patch/kubeyaml_test.go)
- [pkg/internal/patch/matchinfo.go](pkg/internal/patch/matchinfo.go)
- [pkg/internal/patch/mergepatch.go](pkg/internal/patch/mergepatch.go)
- [pkg/internal/patch/resource.go](pkg/internal/patch/resource.go)
- [pkg/internal/patch/toml.go](pkg/internal/patch/toml.go)
- [pkg/internal/patch/toml_test.go](pkg/internal/patch/toml_test.go)
- [site/content/docs/user/kind-example-config.yaml](site/content/docs/user/kind-example-config.yaml)
- [site/data/apiVersions.yaml](site/data/apiVersions.yaml)
- [site/layouts/index.redirects](site/layouts/index.redirects)

</details>



This page documents the configuration system for KIND (Kubernetes IN Docker), which allows users to customize their local Kubernetes clusters. Configuration in KIND is handled through YAML files that specify cluster properties, node characteristics, networking options, and more. For specific details about cluster configuration options, see [Cluster Configuration Options](#4.1), and for networking-specific configuration, refer to [Networking Configuration](#4.2).

## Configuration File Format and Usage

KIND uses a YAML-based configuration format following Kubernetes conventions. Configuration files require specifying both the resource type and version:

```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
# additional configuration...
```

This minimal configuration is valid, and KIND will apply defaults for unspecified settings. To use a configuration file, pass it to the `kind create cluster` command:

```bash
kind create cluster --config=config.yaml
```

If there's a conflict between CLI parameters and configuration file values, the CLI parameters typically take precedence.

Sources: [site/content/docs/user/kind-example-config.yaml:3-4](), [pkg/apis/config/v1alpha4/types.go:19-27]()

## Configuration Structure and Components

The configuration is defined by the `Cluster` struct in the `v1alpha4` API package. This struct serves as the blueprint for the YAML configuration.

### Configuration Entity Mapping

The following diagram maps the high-level configuration concepts to the specific Go types defined in the codebase.

```mermaid
classDiagram
    class Cluster {
        +string Name
        +[]Node Nodes
        +Networking Networking
        +map[string]bool FeatureGates
        +map[string]string RuntimeConfig
        +[]string KubeadmConfigPatches
        +[]PatchJSON6902 KubeadmConfigPatchesJSON6902
        +[]string ContainerdConfigPatches
        +[]string ContainerdConfigPatchesJSON6902
    }
    class Node {
        +NodeRole Role
        +string Image
        +map[string]string Labels
        +[]Mount ExtraMounts
        +[]PortMapping ExtraPortMappings
        +[]string KubeadmConfigPatches
        +[]PatchJSON6902 KubeadmConfigPatchesJSON6902
    }
    class Networking {
        +ClusterIPFamily IPFamily
        +int32 APIServerPort
        +string APIServerAddress
        +string PodSubnet
        +string ServiceSubnet
        +bool DisableDefaultCNI
        +ProxyMode KubeProxyMode
        +[]string DNSSearch
    }
    class Mount {
        +string HostPath
        +string ContainerPath
        +bool Readonly
        +string Propagation
        +bool SelinuxRelabel
    }
    class PortMapping {
        +int32 ContainerPort
        +int32 HostPort
        +string ListenAddress
        +PortMappingProtocol Protocol
    }
    class PatchJSON6902 {
        +string Group
        +string Version
        +string Kind
        +string Patch
    }

    Cluster "1" *-- "many" Node : contains
    Cluster "1" *-- "1" Networking : configures
    Node "1" *-- "many" Mount : uses
    Node "1" *-- "many" PortMapping : uses
    Cluster "1" *-- "many" PatchJSON6902 : applies
    Node "1" *-- "many" PatchJSON6902 : applies

    style Cluster stroke-width:2px
    style Node stroke-width:2px
    style Networking stroke-width:2px
    style Mount stroke-width:2px
    style PortMapping stroke-width:2px
    style PatchJSON6902 stroke-width:2px
```

Sources: [pkg/apis/config/v1alpha4/types.go:19-87](), [pkg/apis/config/v1alpha4/types.go:96-151](), [pkg/apis/config/v1alpha4/types.go:160-196](), [pkg/apis/config/v1alpha4/types.go:205-210](), [pkg/apis/config/v1alpha4/types.go:219-224]()

## Configuration Processing Flow

When a user provides a configuration file, KIND performs a multi-step transformation: it parses the versioned API (v1alpha4), applies defaults, and converts it to an internal representation used by the cluster provider.

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "encoding.Load()"
    participant P as "encoding.Parse()"
    participant D as "v1alpha4.SetDefaultsCluster()"
    participant C as "config.Convertv1alpha4()"
    participant V as "config.Validate()"

    U->>L: kind create cluster --config=cfg.yaml
    L->>P: Read raw bytes (pkg/internal/apis/config/encoding/load.go:45-48)()
    P->>P: Unmarshal to v1alpha4.TypeMeta (pkg/internal/apis/config/encoding/load.go:58-61)()
    P->>P: Unmarshal to v1alpha4.Cluster (pkg/internal/apis/config/encoding/load.go:71-74)()
    P->>D: Apply v1alpha4 defaults (pkg/apis/config/v1alpha4/default.go:24-79)()
    P->>C: Convert to internal Cluster struct (pkg/internal/apis/config/encoding/load.go:76)()
    C->>V: Validate internal config (pkg/internal/apis/config/validate.go:37-102)()
    V-->>U: Proceed to Cluster Creation
```

Sources: [pkg/internal/apis/config/encoding/load.go:35-81](), [pkg/internal/apis/config/convert_v1alpha4.go:24-48](), [pkg/internal/apis/config/validate.go:37-102](), [pkg/apis/config/v1alpha4/default.go:24-79]()

## Cluster-Wide Configuration Options

### Cluster Name
You can give your cluster a custom name in the config, though it is overridden by the `--name` flag or `KIND_CLUSTER_NAME` environment variable.
```yaml
name: my-custom-cluster
```
Sources: [pkg/apis/config/v1alpha4/types.go:23-25](), [pkg/internal/apis/config/default.go:31-33]()

### Feature Gates and Runtime Config
Enable Kubernetes feature gates or toggle API server `--runtime-config` flags directly through the cluster object.
```yaml
featureGates:
  "CSIMigration": true
runtimeConfig:
  "api/alpha": "false"
```
Sources: [pkg/apis/config/v1alpha4/types.go:38-47]()

## Networking Configuration

The `networking` field controls the cluster's IP stack and service connectivity. For details, see [Networking Configuration](#4.2).

### IP Family and Subnets
KIND supports `ipv4`, `ipv6`, and `dual` stack families. Default subnets are automatically assigned based on the family if not provided.
*   **IPv4 Default**: Pod `10.244.0.0/16`, Service `10.96.0.0/16` [pkg/internal/apis/config/default.go:64-65](), [pkg/internal/apis/config/default.go:81-82]()
*   **IPv6 Default**: Pod `fd00:10:244::/56`, Service `fd00:10:96::/112` [pkg/internal/apis/config/default.go:66-69](), [pkg/internal/apis/config/default.go:83-84]()
*   **Dual-Stack Default**: Pod `10.244.0.0/16,fd00:10:244::/56`, Service `10.96.0.0/16,fd00:10:96::/112` [pkg/internal/apis/config/default.go:70-71](), [pkg/internal/apis/config/default.go:85-86]()

Sources: [pkg/internal/apis/config/default.go:63-88]()

### API Server and CNI
The API server typically listens on `127.0.0.1` at a random port to allow multiple clusters on one host. Users can also set `disableDefaultCNI: true` to bypass the installation of `kindnetd`.

Sources: [pkg/apis/config/v1alpha4/types.go:167-191]()

## Node Configuration

Nodes are the building blocks of the cluster. Each node entry in the `nodes` list corresponds to a container. For details, see [Cluster Configuration Options](#4.1).

### Roles and Topology
Nodes can have the role `control-plane` or `worker`. If multiple control-plane nodes are defined, KIND implicitly provisions an external load balancer.
```yaml
nodes:
- role: control-plane
- role: control-plane
- role: worker
```
Sources: [pkg/apis/config/v1alpha4/types.go:27-31](), [pkg/internal/apis/config/types.go:115-123]()

### Per-Node Customization
*   **ExtraMounts**: Bind host paths to the node container. [pkg/apis/config/v1alpha4/types.go:116-118]()
*   **ExtraPortMappings**: Expose container ports to the host (essential for Ingress). [pkg/apis/config/v1alpha4/types.go:120-122]()
*   **Labels**: Apply Kubernetes labels to the node during registration. [pkg/apis/config/v1alpha4/types.go:111-112]()

Sources: [pkg/apis/config/v1alpha4/types.go:111-122]()

## Kubeadm and Containerd Customization

KIND allows deep customization of the underlying components via patches. For details, see [Cluster Configuration Options](#4.1).

### Kubeadm Patches
Users can provide `kubeadmConfigPatches` (Strategic Merge Patches) or `kubeadmConfigPatchesJSON6902` to modify the configuration generated for `kubeadm init` or `kubeadm join`.
```yaml
kubeadmConfigPatches:
- |
  apiVersion: kubelet.config.k8s.io/v1beta1
  kind: KubeletConfiguration
  evictionHard:
    nodefs.available: "0%"
kubeadmConfigPatchesJSON6902:
- group: kubeadm.k8s.io
  version: v1beta3
  kind: ClusterConfiguration
  patch: |
    - op: add
      path: /apiServer/certSANs/-
      value: my-hostname
```
Sources: [pkg/apis/config/v1alpha4/types.go:49-73](), [site/content/docs/user/kind-example-config.yaml:5-21]()

### Containerd Patches
Similarly, `containerdConfigPatches` allow merging TOML snippets into the node's containerd configuration, which is useful for configuring private registries or mirror settings. `ContainerdConfigPatchesJSON6902` provides JSON 6902 patches for containerd configuration.

Sources: [pkg/apis/config/v1alpha4/types.go:75-86]()

## Configuration Validation

KIND validates the configuration using the `Validate()` method on the internal cluster object. This ensures that:
1.  At least one `control-plane` node exists. [pkg/internal/apis/config/validate.go:91-96]()
2.  IP families match the provided subnets. [pkg/internal/apis/config/validate.go:55-58](), [pkg/internal/apis/config/validate.go:60-63]()
3.  Port mappings do not conflict. [pkg/internal/apis/config/validate.go:144-209]()
4.  Cluster names are valid for container runtimes. [pkg/internal/apis/config/validate.go:40-43]()

Sources: [pkg/internal/apis/config/validate.go:37-102](), [pkg/internal/apis/config/validate.go:144-209]()

## Child Pages
For more detailed information, please refer to:
-   [Cluster Configuration Options](#4.1) — Detailed node roles, mounts, and patches.
-   [Networking Configuration](#4.2) — IP families, subnets, and registry integration.

---

