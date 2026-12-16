<!-- source: DeepWiki mcp.deepwiki.com · repo uvwt/agentdock · page 4 NexusDock Integration · fetched 2026-11-16 -->

# NexusDock Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/mcp/server.go](internal/mcp/server.go)
- [internal/mcp/server_test.go](internal/mcp/server_test.go)
- [internal/nexusbridge/client.go](internal/nexusbridge/client.go)
- [internal/nexusbridge/client_test.go](internal/nexusbridge/client_test.go)
- [internal/nexusbridge/identity.go](internal/nexusbridge/identity.go)
- [internal/nexusbridge/identity_test.go](internal/nexusbridge/identity_test.go)
- [internal/publicartifacts/store.go](internal/publicartifacts/store.go)
- [internal/publicartifacts/store_test.go](internal/publicartifacts/store_test.go)

</details>



AgentDock integrates with **NexusDock**, a remote coordination service that enables cross-history learning, remote tool invocation, and secure artifact sharing. This integration allows an AgentDock instance to function as a "Node" within a larger AI ecosystem, facilitating self-evolution and centralized management of generated assets.

The connection is managed primarily through the `nexusbridge` package, which maintains a persistent WebSocket connection to the NexusDock endpoint configured in the environment.

### Integration Architecture

The following diagram illustrates how the `nexusbridge.Client` connects the local `app.Runtime` to the remote `NexusDock` service.

**NexusDock Connectivity Overview**
```mermaid
graph TD
    subgraph "AgentDock Node"
        [app.Runtime] --> |"Invoke()"| [nexusbridge.NodeAPI]
        [nexusbridge.Client] --> |"Implements"| [nexusbridge.NodeAPI]
        [nexusbridge.Client] --> |"Manages"| [publicartifacts.Store]
        [evolution.Service] --> |"Subscribes"| [app.Runtime]
    end

    subgraph "NexusDock Service (Remote)"
        [NexusDock]
    end

    [nexusbridge.Client] <== "WebSocket (JSON-RPC)" ==> [NexusDock]
    [publicartifacts.Store] -.-> |"HTTPS + HMAC Sig"| [NexusDock]

    style [nexusbridge.Client] stroke-width:2px
```
**Sources:** [internal/nexusbridge/client.go:32-56](), [internal/nexusbridge/client.go:93-165]()

---

## 4.1 Nexus Bridge & Remote Tool Invocation
The `nexusbridge.Client` handles the lifecycle of the connection to NexusDock. It uses the `NodeAPI` interface to expose local capabilities—such as tool execution and resource reading—to the remote service.

- **Connection Management:** Uses `gorilla/websocket` with an exponential backoff strategy for reconnections [internal/nexusbridge/client.go:58-78]().
- **Handshake Protocol:** Upon connection, the client sends a `MessageNodeHello` containing the `ToolContractHash`, local tool descriptors, and UI capabilities [internal/nexusbridge/client.go:125-130]().
- **Request Dispatching:** Remote `OperationToolCall` requests are unmarshaled and dispatched to the local `Runtime.Call` method [internal/nexusbridge/client.go:217-230]().
- **Safety & Resilience:** Includes panic recovery per-invocation to prevent a single faulty tool call from crashing the entire bridge [internal/nexusbridge/client.go:187-203]().

For details, see [Nexus Bridge & Remote Tool Invocation](#4.1).

**Sources:** [internal/nexusbridge/client.go:32-40](), [internal/nexusbridge/client.go:167-180]()

---

## 4.2 Public Artifacts Store
The `publicartifacts.Store` provides a mechanism for tools to share files (e.g., browser screenshots, generated reports) via secure, expiring URLs. 

- **Signed Access:** Generates URLs protected by HMAC signatures, ensuring that only authorized clients can access the files during their retention period [internal/publicartifacts/store.go:198-208]().
- **Retention Policy:** Defaults to 24 hours, with a maximum allowable retention of 7 days [internal/publicartifacts/store.go:15-18]().
- **Integrity:** Every artifact is stored with a SHA256 checksum, which is verified upon reading to detect tampering [internal/publicartifacts/store.go:176-180]().
- **Security Sandbox:** Served artifacts include strict `Content-Security-Policy` headers to prevent XSS when rendering HTML or SVG content.

For details, see [Public Artifacts Store](#4.2).

**Sources:** [internal/publicartifacts/store.go:20-38](), [internal/publicartifacts/store.go:67-105]()

---

## 4.3 Self-Evolution Architecture
AgentDock implements a three-stage evolution system designed to improve agent performance over time by learning from successful task completions.

- **Stage 1 (Local Learning):** Captures session history and successful tool patterns within a single task context.
- **Stage 2 (Task-Guided Evaluation):** Uses the `task_manage` tool to verify if the agent's actions met the defined objectives.
- **Stage 3 (Cross-History):** Leverages NexusDock to synchronize "verified" skills and patterns across different nodes and sessions.
- **Lifecycle Management:** The `evolution.Service` tracks candidates through statuses: `provisional`, `active`, `verified`, `quarantine`, and `retired`.

For details, see [Self-Evolution Architecture](#4.3).

---

## Technical Mapping: Bridge to Code

The following table maps the protocol-level operations to the internal Go entities that handle them.

| Protocol Operation | Code Entity | File Reference |
| :--- | :--- | :--- |
| `MessageNodeHello` | `bridgeHello` | [internal/nexusbridge/client.go:167]() |
| `OperationToolCall` | `c.node.Invoke` | [internal/nexusbridge/client.go:217]() |
| `OperationRuntimeRequest`| `c.dispatchRuntimeRequest` | [internal/nexusbridge/client.go:208]() |
| `MessageToolCancel` | `c.cancel` | [internal/nexusbridge/client.go:160]() |
| `ArtifactRead` | `c.artifacts.ReadChunk` | [internal/nexusbridge/client.go:240]() |

**Code Entity Association**
```mermaid
classDiagram
    class NodeAPI {
        <<interface>>
        +ToolNames()
        +ToolDescriptors()
        +Invoke(ctx, name, args)
        +AgentDockLocalContext(ctx)
    }
    class Server {
        +Invoke(ctx, name, args)
        +ToolContractHash()
    }
    class Client {
        -identity Identity
        -node NodeAPI
        +Run(ctx)
        -connect(ctx)
        -invoke(parent, socket, msg)
    }
    class Store {
        +Publish(req)
        +ReadChunk(id, offset, length)
    }

    Client ..> NodeAPI : consumes
    Server ..|> NodeAPI : implements
    Client --> Store : manages
```
**Sources:** [internal/nexusbridge/client.go:32-56](), [internal/mcp/server.go:21-26](), [internal/publicartifacts/store.go:20-25]()

---

