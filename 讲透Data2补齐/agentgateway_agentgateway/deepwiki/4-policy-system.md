<!-- source: DeepWiki mcp.deepwiki.com · repo agentgateway/agentgateway · page 4 Policy System · fetched 2026-11-22 -->

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/resource.pb.go](api/resource.pb.go)
- [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go](controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go)
- [controller/api/v1alpha1/agentgateway/zz_generated.deepcopy.go](controller/api/v1alpha1/agentgateway/zz_generated.deepcopy.go)
- [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml](controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaybackends.yaml)
- [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml](controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml)
- [controller/pkg/agentgateway/plugins/backend_policies.go](controller/pkg/agentgateway/plugins/backend_policies.go)
- [controller/pkg/agentgateway/plugins/traffic_plugin.go](controller/pkg/agentgateway/plugins/traffic_plugin.go)
- [crates/agentgateway/src/proxy/httpproxy.rs](crates/agentgateway/src/proxy/httpproxy.rs)
- [crates/agentgateway/src/store/binds.rs](crates/agentgateway/src/store/binds.rs)
- [crates/agentgateway/src/types/agent.rs](crates/agentgateway/src/types/agent.rs)
- [crates/agentgateway/src/types/agent_xds.rs](crates/agentgateway/src/types/agent_xds.rs)
- [crates/agentgateway/src/types/local.rs](crates/agentgateway/src/types/local.rs)
- [crates/agentgateway/src/types/local_tests.rs](crates/agentgateway/src/types/local_tests.rs)
- [crates/protos/proto/resource.proto](crates/protos/proto/resource.proto)
- [schema/config.json](schema/config.json)
- [schema/config.md](schema/config.md)

</details>



The Policy System provides a hierarchical, flexible framework for managing traffic control, security enforcement, request/response transformations, and AI-specific behaviors. Policies can be declared either statically via configuration files or dynamically through Kubernetes Custom Resources (`AgentgatewayPolicy`) [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:29-45](). This system applies policies across multiple layers of the gateway architecture—ranging from Gateway level down to Backend—with well-defined precedence to merge conflicting rules predictably and consistently.

---

## Policy Architecture and Application

Policies are structured and applied using a layered architecture that aligns Kubernetes Custom Resources with XDS resource messages and runtime data-plane implementations [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:29-45]().

- At the Kubernetes control-plane level, `AgentgatewayPolicy` CRDs specify scoped policy rules and target references/selectors for associating policies with gateways, listeners, routes, backend endpoints, or route rules [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:29-45]().
- These CRDs translate to XDS-style `Resource::Policy` protobuf messages in the control plane (`resource.proto`), which are distributed to the data plane configuration store (`Store`) for real-time lookup [crates/protos/proto/resource.proto:162-186]().

This model defines a deterministic merge order based on policy levels or scope, where broader scopes apply first and more specific entries override or augment them:

```
Gateway < Listener < Route < Route Rule < Backend
```

### Architectural Flow Diagram: Policy Target Association (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Policy["Agentgateway Policy CRD"] --> NL_Traffic["Traffic Control"]
        NL_Policy --> NL_Backend["Backend Routing"]
        NL_Policy --> NL_Frontend["Frontend Listener"]
    end

    subgraph "CodeEntitySpace"
        NL_Policy --> CRD["agentgateway.AgentgatewayPolicy"]
        CRD --> Spec["agentgateway.AgentgatewayPolicySpec"]
        Spec --> Traffic["TrafficPolicySpec"]
        Spec --> Backend["BackendFull"]
        Spec --> Frontend["FrontendPolicySpec"]
        Spec --> XDS["api.Policy / Resource::Policy"]
    end
```
Sources:
- [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:29-45]()
- [crates/protos/proto/resource.proto:162-186]()

For extensive coverage including merge precedence rules and application phases during request handling, see the child page: [Policy Architecture and Application](#4.1).

---

## CEL Expression Engine

The gateway integrates the Common Expression Language (CEL) to enable dynamic, runtime policy evaluation including request matching, authorization checks, and conditional transformations without recompiling code.

- CEL expressions are compiled and strictly validated during resource translation using internal type parsers and validation routines.
- The `cel-fork` Rust crate implementation is used with custom extensions, allowing enhanced attribute analysis and specialized functions.

### CEL Compilation and Evaluation Architecture Diagram (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Compile["Expression Compilation"] --> NL_Eval["Runtime Evaluation"]
    end

    subgraph "CodeEntitySpace"
        NL_Compile --> Plugin["agentgateway.AgentgatewayPolicy"]
        Plugin --> Env["cel.Env"]
        Env --> Cache["Store"]
        NL_Eval --> Exec["ProxyInputs"]
    end
```
Sources:
- [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:29-38]()
- [crates/agentgateway/src/proxy/httpproxy.rs:113-134]()

For technical details on CEL parsing, compilation, attribute flags, and error handling, refer to: [CEL Expression Engine](#4.2).

---

## CEL Context and Functions

The evaluation of CEL policies depends on a comprehensive runtime context that exposes request, response, authentication, and AI-related metadata.

- The execution context aggregates nested attributes such as `request`, `response`, `jwt` claims, API keys, and LLM request/response metadata [crates/agentgateway/src/proxy/httpproxy.rs:113-134]().
- Custom CEL functions provided by the `celx` crate enable domain-specific operations like token counting, pattern matching, and attribute extraction.

Sources:
- [crates/agentgateway/src/proxy/httpproxy.rs:113-134]()

For a detailed breakdown of CEL evaluation contexts and available built-in or custom functions, see the child page: [CEL Context and Functions](#4.3).

---

## Policy Types Reference

Policies are organized into three broad categories that correspond to their application points and roles in the data plane:

- **Frontend Policies:** These govern settings at the Gateway or Listener level (e.g., TLS configurations, connection options, proxy protocol handling, network-level authentication) [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:62-67]().
- **Traffic Policies:** These govern routing, security, and traffic control at Route or Route Rule levels (e.g., JWT and API key authentication, rate limiting, timeouts, retries, CORS, filtering, buffering, and transformation) [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:68-71]().
- **Backend Policies:** These apply when connecting to upstream services or AI backends (e.g., backend TLS, AI provider parameters, MCP authentication, and prompt guards) [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml:61-80]().

### Policy Category Mapping Diagram

```mermaid
graph TD
    FrontendNL["FrontendPolicies"] --> FrontendCode["FrontendPolicySpec"]
    TrafficNL["TrafficPolicies"] --> TrafficCode["TrafficPolicySpec"]
    BackendNL["BackendPolicies"] --> BackendCode["BackendPolicySpec"]

    FrontendCode --> PolicyCRD["AgentgatewayPolicySpec"]
    TrafficCode --> PolicyCRD
    BackendCode --> PolicyCRD
```
Sources:
- [controller/api/v1alpha1/agentgateway/agentgateway_policy_types.go:54-71]()
- [controller/install/helm/agentgateway-crds/templates/agentgateway.dev_agentgatewaypolicies.yaml:61-80]()

For the full exhaustive reference of fields and struct definitions of all policy types, see the child page: [Policy Types Reference](#4.4).

---

# Summary

The Policy System is a robust, multi-level configuration and runtime evaluation framework enabling detailed traffic and AI request handling control. It combines hierarchical policy merge logic, CEL expression compilation and evaluation, and categorized policy specifications.

**Child Pages for Details:**
- [Policy Architecture and Application](#4.1)
- [CEL Expression Engine](#4.2)
- [CEL Context and Functions](#4.3)
- [Policy Types Reference](#4.4)

---

