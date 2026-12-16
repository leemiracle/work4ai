<!-- source: DeepWiki mcp.deepwiki.com · repo onecli/onecli · page 8 Agent Integration (Containers & CLI) · fetched 2026-11-16 -->

# Agent Integration (Containers & CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/hooks/use-agents.ts](apps/web/src/hooks/use-agents.ts)
- [apps/web/src/lib/api/attachments.ts](apps/web/src/lib/api/attachments.ts)
- [apps/web/src/lib/api/client.test.ts](apps/web/src/lib/api/client.test.ts)
- [apps/web/src/lib/api/client.ts](apps/web/src/lib/api/client.ts)
- [apps/web/src/lib/auth/use-post-auth-redirect.ts](apps/web/src/lib/auth/use-post-auth-redirect.ts)
- [apps/web/src/lib/cli-auth/api.test.ts](apps/web/src/lib/cli-auth/api.test.ts)
- [apps/web/src/lib/cli-auth/api.ts](apps/web/src/lib/cli-auth/api.ts)
- [packages/api/src/routes/agents.ts](packages/api/src/routes/agents.ts)
- [packages/api/src/routes/container-config.ts](packages/api/src/routes/container-config.ts)
- [packages/api/src/services/agent-service.ts](packages/api/src/services/agent-service.ts)
- [packages/api/src/validations/agent.ts](packages/api/src/validations/agent.ts)

</details>



## Purpose and Scope

This page provides a high-level overview of how external agent containers, runtime orchestrators, and local developer command-line interfaces (CLIs) connect to OneCLI workspaces. OneCLI bridges external workloads into the credential-injection gateway and API control plane using workspace API keys, browser-assisted CLI auth handshakes, and container configuration contracts.

This is a **PARENT** page. It covers architectural concepts broadly and links to dedicated child pages for deep technical specifications:
- For workspace API key provisioning, rotation, and CLI device sessions, see [API Keys & CLI Auth](#8.1).
- For proxy environment variables, CA certificate injection, and runtime container wiring, see [Container Configuration](#8.2).

Sources: [packages/api/src/routes/container-config.ts:23-51](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## Architecture Overview

External agent environments interact with OneCLI through two distinct integration surfaces: **container runtimes** that execute autonomous agents via automated orchestration scripts, and **local CLIs** operated by developers interacting with workspaces from their machines. 

The API control plane exposes dedicated endpoints to provision these connections securely, mapping incoming requests to specific workspace contexts and agent identifiers.

### Diagram: Agent and CLI Integration Flow

```mermaid
graph TB
    subgraph "Execution & CLI Plane"
        CLI["Developer CLI"]
        Orchestrator["Agent Container / Runner"]
    end

    subgraph "API Control Plane (@onecli/api)"
        CliAuth["cliAuthRoutes<br/>packages/api/src/routes/cli-auth.ts"]
        ContainerConfig["containerConfigRoutes<br/>packages/api/src/routes/container-config.ts"]
        AgentResolver["resolveContainerConfigAgent()<br/>packages/services/container-config-service.ts"]
    end

    subgraph "Gateway & Proxy Plane"
        Proxy["Credential Injection Gateway<br/>packages/gateway"]
    end

    CLI -->|POST /v1/auth/cli/confirm| CliAuth
    Orchestrator -->|GET /v1/container-config| ContainerConfig
    ContainerConfig --> AgentResolver
    Orchestrator -->|Proxy Traffic| Proxy
```

Sources: [packages/api/src/routes/container-config.ts:34-51](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## 8.1 API Keys & CLI Auth

Workspace API keys provide programmatic authentication for agents and runner daemons. These keys carry permissions scoped directly to a specific workspace and are evaluated by authentication middleware on every control-plane request.

For interactive CLI usage, OneCLI implements a device-auth session handshake. Users initiate login from their terminal, which generates a short-lived device code. Visiting the web dashboard allows the user to confirm the session, associating the CLI client securely with their authenticated user profile and target workspace via `confirmCliSession` [apps/web/src/lib/cli-auth/api.ts:32-45]().

For detailed information on token provisioning, rotation, API key middleware, and the CLI session exchange protocol, see [API Keys & CLI Auth](#8.1).

Sources: [packages/api/src/routes/container-config.ts:3-7](), [apps/web/src/lib/cli-auth/api.ts:32-45]()

---

## 8.2 Container Configuration

External agent orchestrators configure sandbox containers to route outbound traffic through OneCLI's credential-injection proxy. Rather than requiring orchestrators to manage proxy URLs, CA certificates, and environment variables manually, the control plane provides an automated contract via `GET /v1/container-config` [packages/api/src/routes/container-config.ts:34-134]().

The service resolves the target agent identifier [packages/api/src/routes/container-config.ts:48-51](), verifies workspace ownership, and returns a payload containing required proxy environment variables (`HTTPS_PROXY`, `HTTP_PROXY`), the proxy's MITM CA certificate in PEM format, and container-side certificate paths.

For detailed information on proxy environment variables, certificate delivery, shell fragments, and container host mappings, see [Container Configuration](#8.2).

Sources: [packages/api/src/routes/container-config.ts:34-134]()

---

