<!-- source: DeepWiki mcp.deepwiki.com · repo docker/mcp-gateway · page 8 Security and Authentication · fetched 2026-11-16 -->

# Security and Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/docker-mcp/commands/oauth.go](cmd/docker-mcp/commands/oauth.go)
- [cmd/docker-mcp/oauth/auth.go](cmd/docker-mcp/oauth/auth.go)
- [cmd/docker-mcp/oauth/ls.go](cmd/docker-mcp/oauth/ls.go)
- [cmd/docker-mcp/secret-management/secret/secretsengine.go](cmd/docker-mcp/secret-management/secret/secretsengine.go)
- [pkg/contextkeys/keys.go](pkg/contextkeys/keys.go)
- [pkg/desktop/auth.go](pkg/desktop/auth.go)
- [pkg/gateway/handlers.go](pkg/gateway/handlers.go)
- [pkg/interceptors/interceptors.go](pkg/interceptors/interceptors.go)
- [pkg/oauth/credhelper.go](pkg/oauth/credhelper.go)
- [pkg/oauth/notification_monitor.go](pkg/oauth/notification_monitor.go)
- [pkg/oauth/notification_monitor_test.go](pkg/oauth/notification_monitor_test.go)
- [pkg/oauth/provider.go](pkg/oauth/provider.go)

</details>



The Docker MCP Gateway implements a defense-in-depth security model that combines build-time verification, runtime isolation, credential management, and active threat detection. The gateway serves as a security boundary between AI clients and containerized MCP servers, providing OAuth authentication, secrets management, container isolation, resource limits, and policy-based access control.

**Architecture:** The security system spans multiple layers:
1.  **Container Isolation**: MCP servers run in isolated Docker containers with resource limits and restricted filesystem access.
2.  **Authentication**: Support for OAuth 2.1 with Dynamic Client Registration (DCR) for remote servers and built-in providers.
3.  **Secret Management**: Integration with Docker Desktop Secrets Engine and OS-native keychains.
4.  **Policy System**: Granular control over tool, prompt, and resource access with Allow/Block/Warn decisions.
5.  **Active Defense**: Security interceptors scan tool responses and handle automatic OAuth re-authentication.

This is a parent page providing a high-level overview. For detailed implementation, see the child pages linked in each section.

## Security Architecture Overview

The gateway's security architecture integrates multiple protection layers that activate at different stages of the MCP server lifecycle.

### Security Components

| Component | File Path | Purpose |
| :--- | :--- | :--- |
| `Provider` | [pkg/oauth/provider.go:70-79]() | Manages OAuth token lifecycle and background refresh loops. |
| `CredentialHelper` | [pkg/oauth/credhelper.go:22-24]() | Provides secure access to OAuth tokens via credential helpers or Secrets Engine. |
| `NotificationMonitor` | [pkg/oauth/notification_monitor.go:37-41]() | Subscribes to Docker Desktop's OAuth notification SSE stream. |
| `DCRProvider` | [pkg/oauth/provider.go:18-22]() | Represents a dynamically registered OAuth provider (Public client + PKCE). |
| `PolicyClient` | [pkg/gateway/handlers.go:70-86]() | Evaluates access requests against defined security policies. |
| `Interceptor` | [pkg/interceptors/interceptors.go:51-55]() | Middleware for pre/post-processing tool calls (e.g., secret blocking). |

### Security Flow: Natural Language to Code Entity

The following diagram bridges the high-level security concepts to the specific code entities responsible for enforcing them.

**Security Logic Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Auth["OAuth Authentication"]
        Secrets["Secret Management"]
        Policy["Access Control"]
        Isolation["Runtime Isolation"]
    end

    subgraph "Code Entity Space"
        Manager["pkg/oauth.Manager<br/>(DCR & Token Exchange)"]
        CredHelper["pkg/oauth.CredentialHelper<br/>(Token Storage/Retrieval)"]
        SecretEngine["pkg/secret.GetSecret<br/>(Secrets Engine Client)"]
        PolicyEval["pkg/policy.Evaluate<br/>(Policy Engine)"]
        ClientPool["pkg/gateway.clientPool<br/>(Container Lifecycle)"]
    end

    Auth --> Manager
    Auth --> CredHelper
    Secrets --> SecretEngine
    Policy --> PolicyEval
    Isolation --> ClientPool
```

**Sources:** [pkg/oauth/provider.go:70-79](), [pkg/oauth/credhelper.go:22-24](), [pkg/gateway/handlers.go:70-86](), [cmd/docker-mcp/secret-management/secret/secretsengine.go:78-112]()

## Authentication and OAuth

The gateway supports complex OAuth 2.1 flows, including Dynamic Client Registration (DCR) for remote MCP servers. It handles token storage, background refresh, and re-authentication events.

*   **OAuth Authorization Flow**: Supports both Docker Desktop (Desktop mode) and standalone (CE mode) authorization. In CE mode, it starts a local callback server to handle the OAuth redirect. For details, see [OAuth Authorization Flow](#8.2).
*   **Token Lifecycle**: The `Provider` background loop [pkg/oauth/provider.go:96-207]() manages proactive token refresh based on expiry metadata. It uses exponential backoff for failed refreshes [pkg/oauth/provider.go:132-134](). For details, see [Token Lifecycle Management](#8.3).
*   **Dynamic Client Registration (DCR)**: Allows servers to register as OAuth clients on-the-fly. This supports "lazy setup" where registration is finalized only upon user authorization. For details, see [Dynamic Client Registration (DCR)](#8.4).
*   **OAuth Interceptor**: A specialized middleware that can detect 401 Unauthorized responses from servers (like GitHub) and automatically trigger the OAuth flow. For details, see [OAuth Interceptor](#8.6).

**Sources:** [pkg/oauth/provider.go:96-207](), [cmd/docker-mcp/oauth/auth.go:42-117](), [pkg/interceptors/interceptors.go:29-31]()

## Secrets Management

The gateway integrates with the Docker Desktop Secrets Engine to store sensitive information like API keys and OAuth tokens.

*   **Secure Storage**: In Desktop mode, secrets are retrieved via a Unix socket [cmd/docker-mcp/secret-management/secret/secretsengine.go:38-40]() and stored in OS-native keychains.
*   **Resolution**: Server configurations can reference secrets which are resolved at runtime before the server process starts.
*   **CE Mode Fallback**: In standalone mode, a standard `credentialHelper` pattern is used [pkg/oauth/credhelper.go:55-95]().

For details, see [Secrets Management](#8.5).

**Sources:** [cmd/docker-mcp/secret-management/secret/secretsengine.go:25-30](), [pkg/oauth/credhelper.go:46-51]()

## Policy and Access Control

The policy system provides fine-grained control over what an AI client can do through the gateway.

*   **Evaluation**: Every tool call, prompt request, and resource access is passed through a `PolicyClient` [pkg/gateway/handlers.go:70-76]().
*   **Decisions**: Policies return decisions such as `Allow`, `Block`, or `Warn`. If denied, the gateway returns a descriptive error to the client [pkg/gateway/handlers.go:83-85]().
*   **Audit Logging**: Decisions are recorded for observability and security auditing.

For details, see [Policy System](#8.7).

**Sources:** [pkg/gateway/handlers.go:70-86](), [pkg/gateway/handlers.go:184-196]()

## Runtime Interceptors

Interceptors act as middleware for the MCP protocol, allowing the gateway to inspect and modify requests and responses.

**Interceptor Execution Flow**

```mermaid
sequenceDiagram
    participant Client as "AI Client"
    participant Middleware as "interceptors.ToMiddleware()"
    participant Next as "Next Handler / MCP Server"

    Client->>Middleware: tools/call Request
    Note over Middleware: i.When == "before"
    Middleware->>Middleware: i.runExec/runDocker/runHTTP
    
    alt Interceptor returns Result
        Middleware-->>Client: Return Interceptor Result
    else Interceptor passes through
        Middleware->>Next: Forward Request
        Next-->>Middleware: Response
        Note over Middleware: i.When == "after"
        Middleware->>Middleware: i.runExec/runDocker/runHTTP
        Middleware-->>Client: Final Response
    end
```

**Sources:** [pkg/interceptors/interceptors.go:89-144](), [pkg/interceptors/interceptors.go:146-157]()

*   **Block Secrets**: A standard middleware that scans tool outputs for sensitive patterns to prevent accidental leakage to the AI model [pkg/interceptors/interceptors.go:44-46]().
*   **Custom Interceptors**: Users can define `exec`, `docker`, or `http` based interceptors to implement custom security logic [pkg/interceptors/interceptors.go:74-77]().

For details, see [Security Model](#8.1) and [OAuth Interceptor](#8.6).

**Sources:** [pkg/interceptors/interceptors.go:21-49]()

---

