<!-- source: DeepWiki mcp.deepwiki.com · repo nolabs-ai/nono · page 5 Network Proxy and Credential Injection · fetched 2026-11-16 -->

# Network Proxy and Credential Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/nono-cli/src/proxy_command.rs](crates/nono-cli/src/proxy_command.rs)
- [crates/nono-proxy/README.md](crates/nono-proxy/README.md)
- [crates/nono-proxy/src/connect.rs](crates/nono-proxy/src/connect.rs)
- [crates/nono-proxy/src/external.rs](crates/nono-proxy/src/external.rs)
- [crates/nono-proxy/src/lib.rs](crates/nono-proxy/src/lib.rs)

</details>



The `nono-proxy` component is a high-performance network interceptor that provides two critical security functions: **Credential Injection** and **L7 Endpoint Policy Enforcement**. By acting as a local reverse proxy, it allows sandboxed agents to communicate with external APIs (like OpenAI or Anthropic) using "phantom tokens" while the real secrets remain securely stored outside the sandbox [crates/nono-proxy/README.md:1-8]().

### System Overview

The proxy server binds to a local ephemeral port and handles traffic in three distinct modes [crates/nono-proxy/src/lib.rs:3-16]():
1. **CONNECT tunnel (`connect`)** — Host-filtered HTTPS tunnelling where TLS is end-to-end [crates/nono-proxy/src/connect.rs:1-11]().
2. **Reverse proxy (`reverse`)** — Credential injection for API calls, forwarding requests upstream [crates/nono-proxy/src/lib.rs:9-11]().
3. **External proxy (`external`)** — Enterprise proxy passthrough chaining CONNECT requests [crates/nono-proxy/src/external.rs:1-6]().

#### Proxy Data Flow and Code Entities

The following diagram illustrates how natural language concepts map to specific code entities within the `nono-proxy` crate and how they interact during a request lifecycle.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["UserNetworkPolicy"] -- "defines" --> ["NetworkPolicyConfig"]
        ["PhantomToken"] -- "sent-by" --> ["SandboxedClient"]
        ["RealAPISecret"] -- "stored-in" --> ["CredentialStore"]
    end

    subgraph "Code-Entity-Space-(nono-proxy)"
        PC["ProxyConfig [crates/nono-proxy/src/config.rs]"]
        CS["CredentialStore [crates/nono-proxy/src/credential.rs]"]
        ConnectHandler["handle_connect [crates/nono-proxy/src/connect.rs]"]
        ExternalHandler["connect_via_proxy [crates/nono-proxy/src/external.rs]"]
    end

    ["NetworkPolicyConfig"] --> PC
    PC --> CS
    ConnectHandler --> CS
    ExternalHandler --> PC
    ["SandboxedClient"] -.-> ConnectHandler
    ["CredentialStore"] -.-> CS
```
Sources: [crates/nono-proxy/src/lib.rs:1-45](), [crates/nono-proxy/src/connect.rs:45-57](), [crates/nono-proxy/src/external.rs:34-39](), [crates/nono-proxy/README.md:1-24]()

---

### Proxy Server Architecture

The proxy server is the entry point for all sandboxed network traffic. It can be initialized via the CLI standalone command [crates/nono-cli/src/proxy_command.rs:27-46]() or embedded within the supervisor runtime [crates/nono-proxy/src/lib.rs:41-53](). It enforces session token authentication and connection dispatch [crates/nono-proxy/src/lib.rs:3-16]().

For details, see [Proxy Server Architecture](#5.1).

Sources: [crates/nono-cli/src/proxy_command.rs:27-144](), [crates/nono-proxy/src/lib.rs:1-54]()

---

### Credential Management and Injection Modes

`nono` uses the **Phantom Token Pattern** to keep secrets out of the sandbox [crates/nono-proxy/README.md:21-23](). The agent sees a session-specific "phantom" token in its environment, which the proxy validates and swaps for the real secret at egress.

For details, see [Credential Management and Injection Modes](#5.2).

Sources: [crates/nono-proxy/README.md:17-24](), [crates/nono-proxy/src/lib.rs:49-54]()

---

### Network Policy and L7 Endpoint Rules

Network access is governed by host filtering rules, enterprise proxy chaining, and cloud metadata protection [crates/nono-proxy/src/connect.rs:1-12](), [crates/nono-proxy/src/external.rs:1-6](). The proxy validates targets against allowlists and hardcoded deny lists before routing traffic [crates/nono-proxy/README.md:17-20]().

For details, see [Network Policy and L7 Endpoint Rules](#5.3).

Sources: [crates/nono-proxy/src/connect.rs:45-98](), [crates/nono-proxy/src/external.rs:176-198]()

---

### TLS Interception

To perform L7 filtering and credential injection on HTTPS traffic, the proxy supports optional TLS interception handlers and upstream connection pooling [crates/nono-proxy/src/lib.rs:37-43]().

#### Interception Logic and Code Entities

```mermaid
graph LR
    subgraph "Interception-Components"
        ExtProxy["ExternalProxyModule [crates/nono-proxy/src/external.rs]"]
        ConnectModule["ConnectModule [crates/nono-proxy/src/connect.rs]"]
        ServerModule["ServerModule [crates/nono-proxy/src/server.rs]"]
    end

    subgraph "Connection-Flow"
        Client["SandboxedClient"]
        ProxyListener["ProxyListener"]
        UpstreamAPI["API-Upstream"]
    end

    Client -- "TLS-Tunnel" --> ProxyListener
    ProxyListener -- "Dispatch" --> ConnectModule
    ConnectModule -- "Passthrough" --> ExtProxy
    ExtProxy -- "UpstreamConn" --> UpstreamAPI
```
Sources: [crates/nono-proxy/src/connect.rs:1-12](), [crates/nono-proxy/src/external.rs:1-10](), [crates/nono-proxy/src/lib.rs:40-44]()

For details, see [TLS Interception](#5.4).

Sources: [crates/nono-proxy/src/connect.rs:1-57](), [crates/nono-proxy/src/external.rs:34-104]()

---

