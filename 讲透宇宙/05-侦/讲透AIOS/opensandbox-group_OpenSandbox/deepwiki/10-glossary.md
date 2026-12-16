<!-- source: DeepWiki mcp.deepwiki.com · repo opensandbox-group/OpenSandbox · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/deployment/ack.md](docs/deployment/ack.md)
- [docs/deployment/index.md](docs/deployment/index.md)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [docs/guides/multi-tenancy.md](docs/guides/multi-tenancy.md)
- [docs/public/images/osep-0019-node-agent-architecture.svg](docs/public/images/osep-0019-node-agent-architecture.svg)
- [examples/README.md](examples/README.md)
- [examples/kimi-cli/README.md](examples/kimi-cli/README.md)
- [examples/kimi-cli/main.py](examples/kimi-cli/main.py)
- [examples/qwen-code/README.md](examples/qwen-code/README.md)
- [examples/qwen-code/main.py](examples/qwen-code/main.py)
- [manifests/examples/sandboxpool-fast-sandbox.yaml](manifests/examples/sandboxpool-fast-sandbox.yaml)
- [oseps/0006-developer-console.md](oseps/0006-developer-console.md)
- [oseps/0015-pod-snapshot.md](oseps/0015-pod-snapshot.md)
- [oseps/0017-resilient-sdk-transport.md](oseps/0017-resilient-sdk-transport.md)
- [oseps/0019-node-agent-sandbox-collection.md](oseps/0019-node-agent-sandbox-collection.md)
- [oseps/0021-scalable-asynchronous-client-side-pool-warmup.md](oseps/0021-scalable-asynchronous-client-side-pool-warmup.md)
- [oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md](oseps/0026-resource-oversubscription-accounting-for-fast-sandbox.md)
- [oseps/CONTRIBUTING.md](oseps/CONTRIBUTING.md)
- [oseps/README.md](oseps/README.md)
- [sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs](sdks/sandbox/csharp/src/OpenSandbox/Models/Sandboxes.cs)
- [sdks/sandbox/javascript/src/api/lifecycle.ts](sdks/sandbox/javascript/src/api/lifecycle.ts)
- [sdks/sandbox/javascript/src/models/sandboxes.ts](sdks/sandbox/javascript/src/models/sandboxes.ts)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/Sandbox.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/converter/SandboxModelConverter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapter.kt)
- [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt](sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/factory/AdapterFactory.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxManagerTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/SandboxTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/infrastructure/adapters/service/SandboxesAdapterTest.kt)
- [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt](sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt)
- [sdks/sandbox/python/src/opensandbox/models/sandboxes.py](sdks/sandbox/python/src/opensandbox/models/sandboxes.py)
- [server/opensandbox_server/api/schema.py](server/opensandbox_server/api/schema.py)
- [server/tests/test_schema.py](server/tests/test_schema.py)
- [specs/sandbox-lifecycle.yml](specs/sandbox-lifecycle.yml)

</details>



This page defines technical terms, domain concepts, and jargon specific to the OpenSandbox codebase. It is intended for onboarding engineers to bridge the gap between architectural concepts and their concrete implementations across the server, SDKs, and data plane components.

---

## Core Domain Concepts

### Sandbox
The fundamental unit of isolation in OpenSandbox. A sandbox is a containerized environment, either a Docker container or a Kubernetes Pod, where untrusted code or agent tasks execute. It follows a strictly defined lifecycle with states such as `Pending`, `Running`, `Pausing`, `Paused`, `Resuming`, `Stopping`, `Terminated`, and `Failed`.

- **Implementation**: Sandbox lifecycle and configuration are modeled via Pydantic schemas in the lifecycle API router and API schema models [server/opensandbox_server/api/schema.py:182-192]().
- **Lifecycle API**: REST endpoints under `/sandboxes` provide CRUD operations, filtering, snapshots, pause/resume control, and metadata updates [specs/sandbox-lifecycle.yml:1-23]().
- **Service Interface**: The `SandboxService` interface manages sandbox lifecycle management, backend runtime interaction, and state transitions [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt:24-30]().

Sources:
* [server/opensandbox_server/api/schema.py:182-192]()
* [specs/sandbox-lifecycle.yml:1-23]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/services/Sandboxes.kt:24-30]()

### Windows Sandbox
A sandbox configuration variant targeting Windows workloads. Supports provisioning from Windows container images and exposes access endpoints such as RDP or VNC.

- **Implementation**: Specified via `PlatformSpec` with OS and architecture fields to indicate Windows environments [server/opensandbox_server/api/schema.py:88-100](). The `os` field can be set to `windows` [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:131-131]().

Sources:
* [server/opensandbox_server/api/schema.py:88-100]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:131-131]()

### execd (Execution Daemon)
A Go-based daemon running inside each sandbox. In line with **OSEP-0018**, `execd` runs as the sandbox init process (PID 1), providing process management, signal forwarding, and the data plane API for command execution, filesystem access, and language-specific code interpreter integrations.

- **Code Location**: Source code lives in `components/execd/` [README.md:26-30]().
- **Bootstrap**: A bootstrap shell script (`bootstrap.sh`) sets up `execd` environment, injects certificate authorities for TLS interception, and ensures proper initialization [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/ExecdModels.kt:10-10]().
- **Isolation**: Supports bubblewrap-based isolated session execution, allowing fine-grained per-command isolation inside the sandbox (see Isolation Sessions).
- **Role as Sandbox Init**: As PID 1, it cleans up zombie processes and forwards signals properly [oseps/README.md:26-26]().

Sources:
* [README.md:26-30]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/execd/ExecdModels.kt:10-10]()
* [oseps/README.md:26-26]()

### Egress Sidecar
A sidecar container or process running within the sandbox's network namespace to enforce network egress policies. It supports DNS proxying and nftables-based filtering to control outbound requests.

- **Code Location**: Implemented in `components/egress/` [README.md:38-38]().
- **Policy Enforcement**: Configured via environment variables and JSON policy payloads passed at pod/container startup [server/opensandbox_server/api/schema.py:191-192](). The `NetworkPolicy` schema defines the structure of these policies [server/opensandbox_server/api/schema.py:191-192]().
- **Credential Vault Integration**: Supports transparent MITM proxying for credential-bound TLS interception, facilitating secure use of secrets without exposing them inside sandboxes [oseps/README.md:31-31]().

Sources:
* [README.md:38-38]()
* [server/opensandbox_server/api/schema.py:191-192]()
* [oseps/README.md:31-31]()

### BatchSandbox
A Kubernetes Custom Resource Definition (CRD) and associated controller for managing batch workloads. A `BatchSandbox` represents a batch-run sandbox managed at the cluster level, supporting features like task scheduling, lifecycle reconciliation, and status updates.

- **Kubernetes CRD & Controller**: Managed by the BatchSandbox controller reconciliation loop [README.md:40-40]().
- **Primary Use**: Ideal for large-scale execution jobs on Kubernetes clusters [specs/sandbox-lifecycle.yml:1-10]().

Sources:
* [README.md:40-40]()
* [specs/sandbox-lifecycle.yml:1-10]()

### Pool
A resource pool of pre-warmed sandbox instances designed to reduce sandbox allocation latency.

- **Kubernetes Backend**: Represented as a `Pool` CRD managed by the pool controller, which maintains pre-warmed Pods ready for allocation [README.md:40-40]().
- **Client SDK**: On the client side, a pool abstraction manages lifecycle and warmup asynchronously, balancing concurrency and resource usage [oseps/README.md:13-29]().
- **Strategies**: The pool supports allocation algorithms, prewarming, and capacity metrics [README.md:36-40]().

Sources:
* [README.md:36-40]()
* [oseps/README.md:13-29]()

### Fleets / Fastlet
An architecture supporting high-performance sandbox runtimes with the Fast Sandbox (Fsb) microVMs and supporting components called Fastlets.

- **Fast Sandbox Runtime**: Uses Firecracker microVMs to achieve low startup latency and fast pause/resume of sandboxes with snapshotting [README.md:36-36]().
- **Fleets**: Collections of Fastlets (fast sandbox worker nodes) that can be centrally managed and scheduled for high-density sandbox placement and scaling [README.md:36-36]().

Sources:
* [README.md:36-36]()

### OSEP (OpenSandbox Enhancement Proposal)
A formalized design proposal mechanism defining major new features or platform architecture changes.

- **Management**: OSEPs are authored as markdown files under `oseps/` [oseps/README.md:1-32]().
- **Examples**: OSEPs cover architecture changes like Credential Vault, Fast Sandbox Runtime, lifecycle hooks, and secure access [oseps/README.md:1-32]().
- **Process**: Detailed in [oseps/CONTRIBUTING.md:1-1]().

Sources:
* [oseps/README.md:1-32]()
* [oseps/CONTRIBUTING.md:1-1]()

### Credential Vault
A secure delegation layer that enables sandboxes to use external credentials for outbound requests without exposing secrets within the sandbox process environment or files.

- **Mechanism**: Injects credential-bound TLS certificates, enabling transparent TLS interception via `mitmproxy` in the egress sidecar [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:100-100]().
- **API Spec**: Exposed via REST endpoints under `/sandboxes/{sandboxId}/credential-vault` [sdks/sandbox/javascript/src/api/lifecycle.ts:76-135]().

Sources:
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:100-100]()
* [sdks/sandbox/javascript/src/api/lifecycle.ts:76-135]()

### Secure Access
Mechanism introduced to secure sandbox ingress and endpoint access.

- **Features**: Uses signed tokens and metadata to verify inbound requests to sandbox endpoints, preventing unauthorized proxy traversal. The `OpenSandbox-Secure-Access` header and associated metadata keys are used for this purpose [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:300-300]().
- **Configuration**: Enabled via flags in sandbox lifecycle configurations and enforced in the ingress gateway proxy [oseps/README.md:19-19]().

Sources:
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:300-300]()
* [oseps/README.md:19-19]()

### Isolation Session
An isolated execution context inside a sandbox for running commands or scripts with separate namespaces, working directories, or environment variables.

- **Implementation**: Supported by `execd` using bubblewrap isolation; helps enforce security hardening by creating runtime "bubbles" per execution session [oseps/README.md:21-21]().
- **API**: Exposed via the Isolated Execution API [oseps/README.md:21-21]().

Sources:
* [oseps/README.md:21-21]()

### QEMU VMState Snapshot
A snapshot format supporting pause and resume operations for sandboxes with QEMU virtual machines.

- **Context**: Used primarily in the Fast Sandbox (Fsb) implementation to persist live VM state, beyond standard container filesystem snapshots [oseps/README.md:15-16]().
- **Integration**: Snapshot lifecycle is orchestrated by the snapshot service and Kubernetes controller [oseps/README.md:15-16]().

Sources:
* [oseps/README.md:15-16]()

### Sandbox Lifecycle Hooks
User-configurable commands executed at certain lifecycle phases of a sandbox.

- **Types**: Hooks include `preStart`, `periodic`, and others [server/tests/test_schema.py:45-75]().
- **Execution**: Runs inside the sandbox via `execd` before or during sandbox runtime states [server/tests/test_schema.py:45-75]().
- **Schema**: Defined by `LifecycleHook` and `PeriodicLifecycleHook` in Pydantic models [server/tests/test_schema.py:45-75]().

Sources:
* [server/tests/test_schema.py:45-75]()

---

## Technical Terms & Jargon

### Client-Side Sandbox Pool & Scalable Warmup
A client-side optimization managed by SDKs to maintain a pool of warm sandboxes ready for immediate use, reducing allocation delay.

- **OSEP-0005**: First introduced client-side pooling abstraction [oseps/README.md:13-13]().
- **OSEP-0021**: Adds asynchronous staged warmup to efficiently handle high concurrency without overloading the control plane [oseps/README.md:29-29]().
- **Key Code**: Involves classes such as pool reconcilers and warmup tasks [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]().

Sources:
* [oseps/README.md:13-13]()
* [oseps/README.md:29-29]()
* [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]()

### Subject (Egress Abstraction)
In the Multi-Sandbox Egress Control Plane, a "Subject" represents a distinct identity context for egress policy enforcement.

- **Examples**: A subject might be a whole sandbox Pod or an isolated session within a Pod.
- **Purpose**: Allows a single egress sidecar or shared egress service to apply distinct policies securely to multiple subjects [oseps/README.md:30-30]().

Sources:
* [oseps/README.md:30-30]()

### Resilient SDK Transport
A set of communication and retry patterns introduced to improve SDK client robustness against transient network or server errors.

- **Features**: Automatic retries, exponential backoff, and graceful error handling in SDK-to-server and SDK-to-execd HTTP transports [oseps/README.md:25-25]().
- **Impact**: Improves stability of long-lived operations like sandbox creation and command streaming [oseps/README.md:25-25]().

Sources:
* [oseps/README.md:25-25]()

### Multi-Tenancy & Fleet Profile
- **Multi-Tenancy**: Segregates sandboxes and their lifecycle management by tenant, enabling multiple clients or users to share infrastructure safely [oseps/README.md:22-22]().
- **Fleet Profile**: Supports scalable egress infrastructure by grouping sandboxes in fleets sharing common egress sidecars and policies [oseps/README.md:30-30]().

Sources:
* [oseps/README.md:22-22]()
* [oseps/README.md:30-30]()

---

## System Mapping: Natural Language to Code

### Diagram 1: Scalable Client-Side Pool Warmup Architecture
This diagram bridges the natural language concept of a client-side sandbox pool and warmup pipeline to concrete SDK entities and modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLPool["Client-Side Sandbox Pool"]
        NLWarmup["Asynchronous Staged Warmup"]
    end

    subgraph "CodeEntitySpace"
        PoolReconciler["PoolReconciler"]
        SandboxPool["SandboxPool"]
        StagedWarmupTask["StagedWarmupTask"]
        SandboxManager["SandboxManager"]
    end

    NLPool --> SandboxPool
    SandboxPool --> PoolReconciler
    NLWarmup --> StagedWarmupTask
    StagedWarmupTask --> SandboxManager
```

Sources:
* [README.md:36-40]()
* [oseps/README.md:13-29]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/SandboxManager.kt:24-24]()
* [sdks/sandbox/kotlin/sandbox/src/test/kotlin/com/alibaba/opensandbox/sandbox/pool/SandboxPoolAsyncWarmupTest.kt:24-24]()

### Diagram 2: Sandbox Creation and Egress Workload Configuration
This diagram maps the high-level concepts of sandbox request validation and egress sidecar configuration to server-side Pydantic and dataclass models.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLEgress["Egress Policy & Credential Vault"]
        NLContext["Workload Provisioning Context"]
    end

    subgraph "CodeEntitySpace"
        CreateReq["CreateSandboxRequest"]
        NetworkPolicy["NetworkPolicy"]
        CredentialProxyConfig["CredentialProxyConfig"]
        SandboxImageSpec["SandboxImageSpec"]
    end

    NLEgress --> NetworkPolicy
    NLEgress --> CredentialProxyConfig
    CreateReq --> NetworkPolicy
    CreateReq --> CredentialProxyConfig
    CreateReq --> SandboxImageSpec
```

Sources:
* [server/opensandbox_server/api/schema.py:182-192]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:199-205]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:53-53]()
* [sdks/sandbox/python/src/opensandbox/models/sandboxes.py:20-20]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context / Usage |
|---|---|---|
| **OSB** | OpenSandbox | CLI binary executable named `osb`. |
| **OSEP** | OpenSandbox Enhancement Proposal | Design proposals for major features and platform changes [oseps/README.md:1-32](). |
| **CRD** | Custom Resource Definition | Kubernetes resource types like `BatchSandbox` or `Pool` [README.md:40-40](). |
| **execd** | Execution Daemon | Sandbox init daemon handling commands and lifecycle hooks [oseps/README.md:26-26](). |
| **CRI** | Container Runtime Interface | Interface used by Node Agent to extract logs from runtimes [oseps/README.md:27-27](). |
| **TTL** | Time-to-Live | Expiration duration for sandbox or pool entries [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:270-270](). |
| **Fsb** | Fast Sandbox | Refers to the Fast Sandbox runtime using Firecracker microVMs [README.md:36-36](). |

Sources:
* [oseps/README.md:1-32]()
* [README.md:40-40]()
* [oseps/README.md:26-26]()
* [oseps/README.md:27-27]()
* [sdks/sandbox/kotlin/sandbox/src/main/kotlin/com/alibaba/opensandbox/sandbox/domain/models/sandboxes/SandboxModels.kt:270-270]()
* [README.md:36-36]()

---
# End of Glossary