<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 15 Kubernetes Controller · fetched 2026-11-22 -->

# Kubernetes Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [controller/pkg/agentgateway/plugins/interfaces.go](controller/pkg/agentgateway/plugins/interfaces.go)
- [controller/pkg/agentgateway/plugins/reference_indexes.go](controller/pkg/agentgateway/plugins/reference_indexes.go)
- [controller/pkg/agentgateway/plugins/registry.go](controller/pkg/agentgateway/plugins/registry.go)
- [controller/pkg/agentgateway/plugins/registry_test.go](controller/pkg/agentgateway/plugins/registry_test.go)
- [controller/pkg/agentgateway/testutils/util.go](controller/pkg/agentgateway/testutils/util.go)
- [controller/pkg/agentgateway/translator/conversion.go](controller/pkg/agentgateway/translator/conversion.go)
- [controller/pkg/agentgateway/translator/gateway_collection.go](controller/pkg/agentgateway/translator/gateway_collection.go)
- [controller/pkg/agentgateway/translator/golden_test.go](controller/pkg/agentgateway/translator/golden_test.go)
- [controller/pkg/agentgateway/translator/route_collections.go](controller/pkg/agentgateway/translator/route_collections.go)
- [controller/pkg/agentgateway/utils/utils.go](controller/pkg/agentgateway/utils/utils.go)
- [controller/pkg/syncer/syncer.go](controller/pkg/syncer/syncer.go)

</details>



This page covers the Go-based Kubernetes controller component of agentgateway: its purpose, the custom resource definitions (CRDs) it introduces, how it watches and translates Kubernetes resources, and how it delivers configuration to the Rust data plane. For details on controller design and XDS generation, see [Controller Architecture](#15.1). For Helm-based deployment procedures, see [Kubernetes Deployment](#13.4).

Sources: [controller/pkg/syncer/syncer.go:48-51](), [controller/pkg/syncer/syncer.go:50]()

---

## Purpose and Scope

The controller is a Go binary that runs inside a Kubernetes cluster and bridges Kubernetes-native resource declarations to the agentgateway data plane. Managed by `syncer.Syncer` [controller/pkg/syncer/syncer.go:50](), it watches standard Gateway API resources (`Gateway`, `HTTPRoute`, `GRPCRoute`, `TCPRoute`) alongside custom resource definitions in the `agentgateway.dev` API group, translates them into protobuf-encoded configuration, and distributes that configuration to data plane instances via xDS [controller/pkg/syncer/syncer.go:48-51](). It also manages the lifecycle of data plane `Deployment` objects through its integrated deployer logic.

The controller source lives primarily under `controller/` in the monorepo, with logic distributed between the `syncer` (resource orchestration), `translator` (conversion logic), and `plugins` (policy and backend specific logic) packages.

Sources: [controller/pkg/syncer/syncer.go:48-51](), [controller/pkg/syncer/syncer.go:50]()

---

## Custom Resources

The controller registers several primary CRDs, all in the `agentgateway.dev/v1alpha1` API version:

| Kind | Short Name | Plural | Scope | Purpose |
|---|---|---|---|---|
| `AgentgatewayPolicy` | `agpol` | `agentgatewaypolicies` | Namespaced | Attaches traffic, frontend, and backend policies to Gateway API resources [controller/pkg/agentgateway/plugins/interfaces.go:55-59]() |
| `AgentgatewayBackend` | `agbe` | `agentgatewaybackends` | Namespaced | Declares AI, MCP, or A2A backend targets [controller/pkg/agentgateway/translator/gateway_collection.go:103-113]() |
| `AgentgatewayParameters` | *(none)* | `agentgatewayparameters` | Namespaced | Customizes data plane Deployments and controller settings [controller/pkg/syncer/syncer.go:87-90]() |

The controller also utilizes upstream Gateway API and Inference Extension CRDs, such as `ReferenceGrant` and `InferencePool` [controller/pkg/agentgateway/plugins/reference_indexes.go:89-95](). For specific CRD deep dives, see [AgentgatewayPolicy CRD](#15.2), [AgentgatewayBackend CRD](#15.3), and [AgentgatewayParameters CRD](#15.4).

Sources: [controller/pkg/syncer/syncer.go:87-90](), [controller/pkg/agentgateway/plugins/reference_indexes.go:89-95](), [controller/pkg/agentgateway/plugins/interfaces.go:55-59](), [controller/pkg/agentgateway/translator/gateway_collection.go:103-113]()

---

## Architecture Overview

The controller uses `istio.io/istio/pkg/kube/krt` (Kubernetes Runtime) collections within `syncer.Syncer` to build a reactive dependency graph of resources [controller/pkg/syncer/syncer.go:48-55](), [controller/pkg/syncer/syncer.go:137-171](). This architecture allows the controller to efficiently re-translate only the affected parts of the configuration when a Kubernetes resource changes.

Title: "Controller Component Relationships"
```mermaid
flowchart TD
    subgraph K8s["Kubernetes API Server"]
        Gateway["gwv1.Gateway"]
        HTTPRoute["gwv1.HTTPRoute"]
        GRPCRoute["gwv1.GRPCRoute"]
        TCPRoute["gwv1.TCPRoute"]
        Service["corev1.Service"]
        AgentgatewayPolicy["agentgateway.AgentgatewayPolicy"]
        AgentgatewayBackend["agentgateway.AgentgatewayBackend"]
        InferencePool["inf.InferencePool"]
        ReferenceGrant["gwv1beta1.ReferenceGrant"]
    end

    subgraph GoCtrl["Controller Binary (Go)"]
        AgwCollections["plugins.AgwCollections"]
        SyncerNode["syncer.Syncer"]
        Translator["translator.GatewayClassesCollection"]
        AgwPlugin["plugins.AgwPlugin"]
        ApiClient["apiclient.Client"]
    end

    subgraph DataPlane["Data Plane"]
        Proxy["agentgateway Rust Proxy"]
    end

    Gateway --> AgwCollections
    HTTPRoute --> AgwCollections
    GRPCRoute --> AgwCollections
    TCPRoute --> AgwCollections
    Service --> AgwCollections
    AgentgatewayPolicy --> AgwCollections
    AgentgatewayBackend --> AgwCollections
    InferencePool --> AgwCollections
    ReferenceGrant --> AgwCollections

    AgwCollections -->|"Watches resources"| SyncerNode
    SyncerNode -->|"Uses plugins"| AgwPlugin
    SyncerNode -->|"Translates via"| Translator
    Translator -->|"Generates XDS config"| ApiClient
    ApiClient -->|"ADS stream"| Proxy

    AgentgatewayPolicy -.->|"TargetRefs"| HTTPRoute
    ReferenceGrant -.->|"BackendAllowed"| Service
```
Sources: [controller/pkg/syncer/syncer.go:48-80](), [controller/pkg/syncer/syncer.go:137-171](), [controller/pkg/agentgateway/plugins/reference_indexes.go:89-95]()

---

## Resource Translation Pipeline

The translation pipeline is built on `krt.Collection` objects that transform Kubernetes state into `api.Resource` Intermediate Representation (IR) via functions like `translator.ToAgwResource` and `translator.ConvertHTTPRouteToAgw` [controller/pkg/agentgateway/translator/conversion.go:41-50](), [controller/pkg/agentgateway/translator/gateway_collection.go:40-58]().

The `translator` package contains the core logic for converting Kubernetes Gateway API and custom resources into the agentgateway's internal API (`api.Resource`) format. For example, `translator.ConvertHTTPRouteToAgw` [controller/pkg/agentgateway/translator/conversion.go:41-98]() processes an `HTTPRoute` object, extracting matches, filters, timeouts, retries, and backend references to construct an `api.Route` object. Similarly, `translator.ConvertTCPRouteToAgw` [controller/pkg/agentgateway/translator/conversion.go:151-171]() handles `TCPRoute` resources, and `translator.ConvertGRPCRouteToAgw` [controller/pkg/agentgateway/translator/conversion.go:185-202]() handles `GRPCRoute` resources.

Title: "Resource Translation Pipeline"
```mermaid
flowchart LR
    subgraph K8sResources["Kubernetes Resources"]
        HTTPRoute["gwv1.HTTPRoute"]
        TCPRoute["gwv1.TCPRoute"]
        GRPCRoute["gwv1.GRPCRoute"]
        AgentgatewayPolicy["agentgateway.AgentgatewayPolicy"]
        AgentgatewayBackend["agentgateway.AgentgatewayBackend"]
        InferencePool["inf.InferencePool"]
        Service["corev1.Service"]
    end

    subgraph TranslatorLogic["Translator & Plugins"]
        ConvertHTTPRouteToAgw["translator.ConvertHTTPRouteToAgw"]
        ConvertTCPRouteToAgw["translator.ConvertTCPRouteToAgw"]
        ConvertGRPCRouteToAgw["translator.ConvertGRPCRouteToAgw"]
        ToAgwResource["translator.ToAgwResource"]
    end

    subgraph InternalIR["Internal IR (api.Resource)"]
        APIRoute["api.Route"]
        APITCPRoute["api.TCPRoute"]
        APIBackend["api.Backend"]
        AgwResource["ir.AgwResource"]
    end

    HTTPRoute --> ConvertHTTPRouteToAgw
    TCPRoute --> ConvertTCPRouteToAgw
    GRPCRoute --> ConvertGRPCRouteToAgw

    ConvertHTTPRouteToAgw --> APIRoute
    ConvertTCPRouteToAgw --> APITCPRoute
    ConvertGRPCRouteToAgw --> APIRoute

    APIRoute --> ToAgwResource
    APITCPRoute --> ToAgwResource
    APIBackend --> ToAgwResource

    ToAgwResource --> AgwResource
```
Sources: [controller/pkg/agentgateway/translator/conversion.go:41-98](), [controller/pkg/agentgateway/translator/conversion.go:151-171](), [controller/pkg/agentgateway/translator/conversion.go:185-202](), [controller/pkg/agentgateway/translator/gateway_collection.go:40-58]()

---

## XDS Generation and Delivery

The controller acts as an Aggregated Discovery Service (ADS) server, pushing translated resources to the data plane proxies. The `syncer.Syncer` orchestrates the `apiclient.Client` to maintain these connections [controller/pkg/syncer/syncer.go:53-55]().

The `plugins.AgwCollections` struct holds the primary Kubernetes informers used to populate the translation graph [controller/pkg/syncer/syncer.go:52](). Resources are translated into `api.Resource` protobuf messages which include `Bind`, `Listener`, `Route`, `TcpRoute`, `Backend`, and `Policy` types [controller/pkg/agentgateway/translator/gateway_collection.go:40-58]().

Sources: [controller/pkg/syncer/syncer.go:48-55](), [controller/pkg/syncer/syncer.go:52](), [controller/pkg/agentgateway/translator/gateway_collection.go:40-58]()

---

## Child Pages

- <a id="15.1"></a>**Controller Architecture** — Detailed controller design utilizing `istio.io/istio/pkg/kube/krt` reactive collections, resource watching loops, plugin registry structures, and XDS translation streams [controller/pkg/syncer/syncer.go:48-55](). For details, see [Controller Architecture](#15.1).
- <a id="15.2"></a>**AgentgatewayPolicy CRD** — Specification of `AgentgatewayPolicy`, targetRefs, targetSelectors, and hierarchical merge semantics across namespace boundaries [controller/pkg/agentgateway/plugins/interfaces.go:55-59](). For details, see [AgentgatewayPolicy CRD](#15.2).
- <a id="15.3"></a>**AgentgatewayBackend CRD** — Backend CRD specification for AI backend priority groups, Model Context Protocol (MCP) backends, and Gateway API Inference Extension `InferencePool` integrations [controller/pkg/agentgateway/translator/gateway_collection.go:103-113](). For details, see [AgentgatewayBackend CRD](#15.3).
- <a id="15.4"></a>**AgentgatewayParameters CRD** — Customization parameters for `GatewayClass`, controller runtime configurations, and integration with the data plane deployer [controller/pkg/syncer/syncer.go:87-90](). For details, see [AgentgatewayParameters CRD](#15.4).
- <a id="15.5"></a>**Route Delegation in Kubernetes** — HTTPRoute delegation patterns, parent-child routing relationships, cross-namespace delegation validated via `ReferenceGrant`, and policy composition along delegation chains [controller/pkg/agentgateway/translator/route_collections.go:107-120](). For details, see [Route Delegation in Kubernetes](#15.5).
- <a id="15.6"></a>**Status Reporting and JWKS Resolution** — Status syncer mechanics, policy ancestor status updates on Kubernetes objects, and controller-side JWKS fetching with SSRF protection and CA bundle resolution [controller/pkg/syncer/syncer.go:101-102](). For details, see [Status Reporting and JWKS Resolution](#15.6).
- <a id="15.7"></a>**agctl CLI** — Command-line interface for interacting with proxies and the control plane, covering proxy config dumps, debug tracing, logging level controls, catalog refreshing, and version diagnostics [controller/pkg/syncer/syncer.go:48-51](). For details, see [agctl CLI](#15.7).

---

