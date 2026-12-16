<!-- source: DeepWiki mcp.deepwiki.com · repo kubernetes-sigs/agent-sandbox · page 4 Client SDKs and Routing · fetched 2026-11-16 -->

# Client SDKs and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clients/integrations/README.md](clients/integrations/README.md)
- [clients/integrations/deepagents/README.md](clients/integrations/deepagents/README.md)
- [clients/integrations/gymnasium/README.md](clients/integrations/gymnasium/README.md)
- [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py](clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py)
- [clients/integrations/nemo-gym/README.md](clients/integrations/nemo-gym/README.md)
- [clients/integrations/openhands/README.md](clients/integrations/openhands/README.md)
- [examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb](examples/agent-sandbox-gymnasium/jupyter/rl_training.ipynb)
- [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py](examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py)
- [examples/agent-sandbox-rl/examples/rl_integration.md](examples/agent-sandbox-rl/examples/rl_integration.md)

</details>



Programmatic interaction with the `agent-sandbox` ecosystem is provided through multiple client interfaces: high-level client libraries in Python, Go, and TypeScript; specialized ecosystem adapters; generated Kubernetes clientsets; the Go `sandbox-router` reverse proxy; and the `sandboxd` gRPC/REST runtime process service. These components handle resource lifecycle management, connection routing, and OpenTelemetry context propagation across diverse runtime environments [clients/README.md:3-13]().

### Interaction Overview

The following diagram illustrates how the Client SDKs bridge the gap between user code and the Kubernetes-managed sandbox environment, utilizing the `sandbox-router` for request dispatching.

**Client-to-Sandbox Connectivity Flow**
```mermaid
graph TD
    subgraph "Client_Space"
        User_Code["User Code"] -- "uses" --> SandboxClient_Python["SandboxClient (Python)"]
        User_Code -- "uses" --> Go_SDK_Client["Go SDK Client"]
        User_Code -- "uses" --> TS_Client["TypeScript SDK"]
    end

    subgraph "Kubernetes_Control_Plane"
        Go_SDK_Client -- "manages" --> SandboxClaim_CRD["SandboxClaim CRD"]
        SandboxClient_Python -- "creates" --> SandboxClaim_CRD
    end

    subgraph "Data_Plane_Routing"
        SandboxClient_Python -- "HTTP/REST" --> sandbox_router_Go["sandbox-router (Go)"]
        Go_SDK_Client -- "HTTP/REST" --> sandbox_router_Go
        sandbox_router_Go -- "X-Sandbox-ID Routing" --> Sandbox_Pod["Sandbox Pod"]
        Sandbox_Pod -- "implements" --> sandboxd_gRPC_REST["sandboxd gRPC/REST"]
    end
```
**Sources:** [clients/python/agentic-sandbox-client/README.md:10-21](), [clients/go/README.md:11-20](), [clients/README.md:7-13]()

---

### 4.1 Python SDK (agentic-sandbox-client)

The Python SDK (`k8s-agent-sandbox`) is the primary interface for AI agents to request, interact with, and release sandboxes. It provides both synchronous `SandboxClient` and asynchronous `AsyncSandboxClient` implementations [clients/README.md:10]().

*   **Lifecycle Management**: The client manages `SandboxClaim` resources via `K8sHelper` or `AsyncK8sHelper`, resolving the underlying `Sandbox` name from the claim status even when adopted from a warm pool [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:42-132]().
*   **Connection Strategies**: Supports Gateway, Local Tunnel, In-Cluster, and Direct connection configs [clients/python/agentic-sandbox-client/README.md:12-22]().
*   **Core Interfaces**: The `Sandbox` object exposes `commands` for execution and `files` for filesystem operations [clients/python/agentic-sandbox-client/README.md:15-25]().
*   **Observability**: Integrates with OpenTelemetry for distributed tracing.

For details, see [Python SDK (agentic-sandbox-client)](#4.1).

**Sources:** [clients/python/agentic-sandbox-client/README.md:10-25](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:42-132](), [clients/README.md:10]()

---

### 4.2 Sandbox Router (Go)

The Go-based `sandbox-router` is a high-performance reverse proxy that acts as the data-plane gateway, allowing clients to use a single endpoint to reach many isolated sandbox pods using header-based routing [sandbox-router/README.md:1-23]().

*   **Routing Logic**: Uses the `X-Sandbox-ID` header and maintains a high-speed Pod-IP cache to minimize Kube-API lookups [sandbox-router/README.md:27-41]().
*   **Resolution Priority**: Resolves destinations via `X-Sandbox-Pod-IP` override, internal cache, and cluster DNS fallback [sandbox-router/README.md:37-47]().
*   **Security**: Supports `TokenReview` authentication and mTLS with certificate hot-reloading [sandbox-router/README.md:5-6]().

For details, see [Sandbox Router (Go)](#4.2).

**Sources:** [sandbox-router/README.md:1-47]()

---

### 4.3 GKE Extensions: PodSnapshot Client

The `PodSnapshotSandboxClient` is a specialized extension designed for environments supporting pod checkpointing and restoration on GKE.

*   **Functionality**: Triggers manual snapshots of running sandbox states and restores new sandboxes from those snapshots.
*   **Status Verification**: Checks whether a sandbox was restored from a snapshot using annotations like `podsnapshot.gke.io/ps-name`.

For details, see [GKE Extensions: PodSnapshot Client](#4.3).

**Sources:** [clients/README.md:7-13]()

---

### 4.4 Go SDK and Generated Clientsets

The high-level Go client SDK (`sigs.k8s.io/agent-sandbox/clients/go/sandbox`) manages sandbox lifecycles and provides commands and files APIs [clients/README.md:9]().

*   **High-Level Go Client**: Manages `SandboxClaim` provisioning, connection options, disconnect/reconnect behavior, and retry logic [docs/go_sdk_reference.md:13-71]().
*   **Generated Clientsets**: Provides auto-generated `client-go` typed clientsets, informers, and listers under `clients/k8s/` for custom Kubernetes controllers [clients/k8s/README.md:7-14]().

For details, see [Go SDK and Generated Clientsets](#4.4).

**Sources:** [clients/README.md:9](), [clients/k8s/README.md:7-14](), [docs/go_sdk_reference.md:13-71]()

---

### 4.5 sandboxd: gRPC Process Service and Filesystem REST API

`sandboxd` is the runtime daemon running inside the sandbox pod that provides execution and I/O capabilities.

*   **gRPC Process Service**: Implements process execution, streaming outputs, and PTY support.
*   **Filesystem REST API**: Provides endpoints for file operations under `/v1/files/{path}`.
*   **Discovery**: Endpoints are discovered via `SANDBOXD_GRPC_ADDR` and `SANDBOXD_REST_ADDR`.

For details, see [sandboxd: gRPC Process Service and Filesystem REST API](#4.5).

**Sources:** [clients/README.md:7-13]()

---

### 4.6 Client Integrations: MCP Server, DeepAgents, and OpenHands

Higher-level integration libraries built on top of the Python SDK support AI framework patterns [clients/README.md:11](). These integrations are located in the `clients/integrations/` directory [clients/integrations/README.md:3]().

*   **MCP Server**: Implements the Model Context Protocol to expose sandbox operations as LLM tools [clients/integrations/README.md:10]().
*   **DeepAgents**: Provides a LangChain DeepAgents execution backend (`K8sAgentSandbox`) [clients/integrations/README.md:9](). This allows `deepagents` to run in a secure, isolated Kubernetes sandbox environment [clients/integrations/deepagents/README.md:3-4](). The `K8sAgentSandbox` can be initialized from an existing claim name or from labels scope, using `SandboxClient` and `K8sAgentSandboxSettings` to specify the warmpool and namespace [clients/integrations/deepagents/README.md:14-68]().
*   **OpenHands**: Implements `AgentSandboxWorkspace` binding to `SandboxWarmPool` resources [clients/integrations/README.md:12](). This allows OpenHands conversations to run on pre-warmed Agent Sandbox pods, avoiding the overhead of cold-starting Docker containers [clients/integrations/openhands/README.md:1-15](). The `AgentSandboxWorkspace` can be configured with parameters such as `warmpool`, `namespace`, `api_key`, `endpoint_template`, and `router_url` [clients/integrations/openhands/README.md:138-152](). The `agent_sandbox_rl` package also provides adapters like `make_fleet_workspace` and `make_handle_workspace` to integrate OpenHands workspaces with a `SandboxFleet`, allowing the fleet to manage pod lifecycle [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py:15-38]().

For details, see [Client Integrations: MCP Server, DeepAgents, and OpenHands](#4.6).

**Sources:** [clients/integrations/README.md:3](), [clients/integrations/README.md:7-12](), [clients/integrations/deepagents/README.md:3-4](), [clients/integrations/deepagents/README.md:14-68](), [clients/integrations/openhands/README.md:1-15](), [clients/integrations/openhands/README.md:138-152](), [examples/agent-sandbox-rl/agent_sandbox_rl/adapters/openhands.py:15-38]()

---

### 4.7 Client Integrations: Gymnasium and NeMo-Gym

Reinforcement learning integration libraries bridging agent sandboxes with training frameworks.

*   **Gymnasium**: Wraps the Python SDK as a `gym.Env` [clients/integrations/README.md:7-11](). The `SandboxEnv` class provides a standard `gym.Env` interface, where each episode claims a fresh sandbox from a warm pool, actions are shell commands, and observations are stdout/stderr [clients/integrations/gymnasium/README.md:3-10](). Custom reward and termination functions can be defined by extending `RewardFn` and `TerminationFn` [clients/integrations/gymnasium/README.md:60-87]().
*   **NeMo-Gym**: Registers `agent_sandbox` as a sandbox provider backend for NVIDIA NeMo Gym [clients/integrations/README.md:11](). This integration allows NeMo Gym environments to acquire isolated execution sandboxes as `SandboxClaims` against `SandboxWarmPools`, enabling fast per-rollout sandbox acquisition [clients/integrations/nemo-gym/README.md:6-10](). It supports image-to-warmpool routing, where `sandbox_spec.image` is mapped to a specific warm pool [clients/integrations/nemo-gym/README.md:69-82]().

For details, see [Client Integrations: Gymnasium and NeMo-Gym](#4.7).

**Sources:** [clients/integrations/README.md:7-11](), [clients/integrations/gymnasium/README.md:3-10](), [clients/integrations/gymnasium/README.md:60-87](), [clients/integrations/nemo-gym/README.md:6-10](), [clients/integrations/nemo-gym/README.md:69-82]()

---

### 4.8 TypeScript SDK

The TypeScript client library under `clients/typescript/agentic-sandbox-client` provides programmatic access for TypeScript and JavaScript applications.

*   **APIs**: Exports `Sandbox` and `SandboxClient` interfaces mirroring Python and Go capabilities.
*   **Testing & Tooling**: Includes unit tests and lint configurations, exercised via TypeScript E2E test paths.

For details, see [TypeScript SDK](#4.8).

**Sources:** [clients/README.md:7-13]()

---

### 4.9 OpenAI Agents SDK Integration

The `clients/integrations/openai` package provides an integration for running OpenAI Agents tool calls inside sandboxes. This includes managing sessions, client options, and transport mechanisms. It also handles exposed ports and uses a `fake_k8s` test harness for development and testing.

For details, see [OpenAI Agents SDK Integration](#4.9).

**Sources:** [clients/README.md:7-13]()

---

### Code Mapping: Client Space to API Space

The following diagrams map specific code entities and classes within the SDKs and routing layers to their concrete Kubernetes resources and data plane routing mechanisms.

**SDK Entity Mapping to Kubernetes Resources**
```mermaid
classDiagram
    class K8sHelper {
        <<Python Class>>
        +create_sandbox_claim()
        +resolve_sandbox_name()
    }
    class AsyncK8sHelper {
        <<Python Class>>
        +create_sandbox_claim()
        +resolve_sandbox_name()
    }
    class SandboxClaim {
        <<K8s CRD>>
        +spec.warmPoolRef
        +status.sandbox.name
    }
    class Client {
        <<Go Struct>>
        +CreateSandbox()
        +GetSandbox()
    }
    class AgentSandboxWorkspace {
        <<Python Class>>
        +warmpool
        +namespace
        +api_key
    }
    class SandboxEnv {
        <<Python Class>>
        +client: SandboxClient
        +warmpool
        +namespace
    }

    K8sHelper ..> SandboxClaim : "Creates via CustomObjectsApi [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:111-117]"
    AsyncK8sHelper ..> SandboxClaim : "Creates via kubernetes_asyncio [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py:132-138]"
    Client ..> SandboxClaim : "Manages via generated clientset [docs/go_sdk_reference.md:18-22]"
    AgentSandboxWorkspace ..> SandboxClaim : "Claims from SandboxWarmPool [clients/integrations/openhands/README.md:138-141]"
    SandboxEnv ..> SandboxClaim : "Claims from SandboxWarmPool [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:114-117]"
```
**Sources:** [clients/python/agentic-sandbox-client/k8s_agent_sandbox/k8s_helper.py:111-117](), [clients/python/agentic-sandbox-client/k8s_agent_sandbox/async_k8s_helper.py:132-138](), [docs/go_sdk_reference.md:18-22](), [clients/integrations/openhands/README.md:138-141](), [clients/integrations/gymnasium/k8s_agent_sandbox_gymnasium/gymnasium_env.py:114-117]()

**Router Request Processing Flow to Code Entities**
```mermaid
classDiagram
    class RegisterFlags {
        <<Go Function>>
        +wires flags
    }
    class Config {
        <<Go Struct>>
        +HTTPAddr
        +ClusterDomain
        +UpstreamMaxRetries
    }
    class Proxy {
        <<Go Struct>>
        +ServeHTTP()
    }

    RegisterFlags --> Config : "populates [sandbox-router/config/flags.go:51-131]"
    Config --> Proxy : "configures options"
```
**Sources:** [sandbox-router/config/flags.go:51-131]()

---

