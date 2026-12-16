<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 4 Workspace Agent · fetched 2026-11-13 -->

# Workspace Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agent.go](agent/agent.go)
- [agent/agent_test.go](agent/agent_test.go)
- [agent/agentexec/exec_internal_test.go](agent/agentexec/exec_internal_test.go)
- [agent/agentssh/agentssh.go](agent/agentssh/agentssh.go)
- [agent/agentssh/agentssh_internal_test.go](agent/agentssh/agentssh_internal_test.go)
- [agent/agentssh/agentssh_test.go](agent/agentssh/agentssh_test.go)
- [agent/agentssh/exec_other.go](agent/agentssh/exec_other.go)
- [agent/agentssh/exec_windows.go](agent/agentssh/exec_windows.go)
- [agent/agentssh/x11.go](agent/agentssh/x11.go)
- [agent/agentssh/x11_test.go](agent/agentssh/x11_test.go)
- [agent/agenttest/client.go](agent/agenttest/client.go)
- [agent/proto/agent.pb.go](agent/proto/agent.pb.go)
- [agent/proto/agent.proto](agent/proto/agent.proto)
- [agent/proto/agent_drpc.pb.go](agent/proto/agent_drpc.pb.go)
- [agent/proto/agent_drpc_old.go](agent/proto/agent_drpc_old.go)
- [agent/reconnectingpty/server.go](agent/reconnectingpty/server.go)
- [cli/agent.go](cli/agent.go)
- [cli/testdata/coder_agent_--help.golden](cli/testdata/coder_agent_--help.golden)
- [coderd/agentapi/manifest.go](coderd/agentapi/manifest.go)
- [coderd/agentapi/manifest_test.go](coderd/agentapi/manifest_test.go)
- [coderd/devtunnel/tunnel_test.go](coderd/devtunnel/tunnel_test.go)
- [coderd/workspaceagents.go](coderd/workspaceagents.go)
- [coderd/workspaceagents_test.go](coderd/workspaceagents_test.go)
- [codersdk/agentsdk/agentsdk.go](codersdk/agentsdk/agentsdk.go)
- [codersdk/agentsdk/convert.go](codersdk/agentsdk/convert.go)
- [codersdk/agentsdk/convert_test.go](codersdk/agentsdk/convert_test.go)
- [docs/reference/api/agents.md](docs/reference/api/agents.md)
- [tailnet/proto/tailnet_drpc_old.go](tailnet/proto/tailnet_drpc_old.go)
- [tailnet/proto/version.go](tailnet/proto/version.go)

</details>



The Workspace Agent is the runtime process inside a workspace. It connects to Coder’s control plane and provides workspace-facing capabilities such as lifecycle reporting, SSH access, APIs, and networking. This parent page maps those responsibilities to their code entities; subsystem details are covered by the child pages. [agent/agent.go:131-148]()

## Purpose and Scope

`agent.Agent` is the public interface for the in-workspace agent, and `agent.New` constructs an instance from options that include its client, filesystem, logging, enabled subsystems, and feature settings. The agent’s client connects to versioned Agent and Tailnet RPC APIs; its manifest represents the workspace agent’s configuration. [agent/agent.go:87-145]() [codersdk/agentsdk/agentsdk.go:104-141]()

The agent is started through the hidden `coder agent` CLI command. Its startup path sets up logging, handles signals, and can launch a process reaper when running as the Linux init process. See [Agent Core and HTTP APIs](#4.1) for lifecycle and API details. [cli/agent.go:48-80]() [cli/agent.go:131-165]() [cli/agent.go:167-200]()

Sources: [agent/agent.go:87-148]() [codersdk/agentsdk/agentsdk.go:104-141]() [cli/agent.go:48-80]() [cli/agent.go:131-200]()

## Agent Lifecycle and Core APIs

The agent exchanges configuration and runtime information with the control plane through the agent client and the versioned RPC interfaces. The protocol defines manifest, stats, and lifecycle message types; the API version history records additions such as script completion, connection reporting, sub-agent operations, boundary logs, and context-state pushes. [agent/agent.go:131-138]() [agent/proto/agent.proto:106-128]() [agent/proto/agent.proto:162-229]() [tailnet/proto/version.go:13-117]()

`agentsdk.Manifest` carries workspace identity and configuration such as apps, scripts, metadata, environment variables, and devcontainers. Secrets are intentionally excluded from this SDK manifest type. For details about the agent lifecycle, manifest conversion, RPCs, and HTTP subsystems, see [Agent Core and HTTP APIs](#4.1). [codersdk/agentsdk/agentsdk.go:104-141]()

Sources: [agent/agent.go:131-138]() [agent/proto/agent.proto:106-128]() [agent/proto/agent.proto:162-229]() [tailnet/proto/version.go:13-117]() [codersdk/agentsdk/agentsdk.go:104-141]()

## SSH, Terminals, and Port Forwarding

The agent includes `agentssh.Server`, configured with options for connection timeouts, environment setup, connection reporting, file-transfer restrictions, local and reverse port-forwarding restrictions, and X11 support. The agent package also imports `reconnectingpty`, which is part of the terminal subsystem. [agent/agentssh/agentssh.go:82-127]() [agent/agent.go:49-56]()

The agent SSH server and terminal access are separate from the agent’s control RPC connection, but they are part of the same workspace runtime. See [SSH, Terminals and Port Forwarding](#4.2) for SSH, PTY, X11, CLI, and web-terminal details. [agent/agent.go:131-145]() [agent/agentssh/agentssh.go:129-153]()

Sources: [agent/agent.go:49-56]() [agent/agent.go:131-145]() [agent/agentssh/agentssh.go:82-153]()

## Dev Containers and Sub-agents

Devcontainer support is represented in the agent’s options and manifest: `agent.Options` includes a `Devcontainers` setting and `DevcontainerAPIOptions`, while the manifest schema carries devcontainer entries and an optional sub-agent ID. The agent package also imports `agentcontainers`. [agent/agent.go:41-42]() [agent/agent.go:115-118]() [agent/proto/agent.proto:106-128]() [agent/proto/agent.proto:144-150]()

The protocol’s version history records RPCs for creating, deleting, and listing sub-agents. See [Dev Containers and Sub-agents](#4.3) for the API and CLI integration details. [tailnet/proto/version.go:49-67]()

Sources: [agent/agent.go:41-42]() [agent/agent.go:115-118]() [agent/proto/agent.proto:106-128]() [agent/proto/agent.proto:144-150]() [tailnet/proto/version.go:49-67]()

## Networking: Tailnet, VPN, and Proxies

The agent client interface connects to both the Agent API and Tailnet API, and `agent.Agent` exposes its tailnet connection through `TailnetConn()`. The manifest includes a DERP map and a setting to disable direct connections, linking workspace configuration with the networking layer. [agent/agent.go:131-145]() [codersdk/agentsdk/agentsdk.go:130-138]()

Tailnet API versioning is tracked alongside Agent API versions; the version history includes Tailnet changes such as telemetry and resume-token support. See [Networking: Tailnet, VPN and Proxies](#4.4) for the connection, relay, VPN, and proxy architecture. [tailnet/proto/version.go:23-40]()

Sources: [agent/agent.go:131-145]() [codersdk/agentsdk/agentsdk.go:130-138]() [tailnet/proto/version.go:23-40]()

## Component Architecture Overview

Title: "Workspace Agent Components and Control-Plane Connection"

```mermaid
graph LR
  subgraph Workspace["Workspace"]
    Agent["agent.Agent"]
    SSH["agentssh.Server"]
    Containers["agentcontainers"]
    TailnetConn["tailnet.Conn"]
    Agent --> SSH
    Agent --> Containers
    Agent --> TailnetConn
  end
  Client["agent.Client"] -->|"Agent and Tailnet RPC clients"| ControlPlane["coderd"]
  Agent --> Client
```

Sources: [agent/agent.go:41-66]() [agent/agent.go:131-145]() [agent/agentssh/agentssh.go:129-153]()

## Summary

The Workspace Agent is the workspace-side runtime connecting local workspace capabilities to Coder’s control plane. Its main code boundaries are `agent.Agent`, the SDK manifest and RPC protocol, and the SSH, container, and tailnet subsystems. The child pages provide implementation detail for each boundary. [agent/agent.go:41-66]() [agent/agent.go:131-148]() [codersdk/agentsdk/agentsdk.go:104-141]()

Sources: [agent/agent.go:41-66]() [agent/agent.go:131-148]() [codersdk/agentsdk/agentsdk.go:104-141]()

## Child Pages for Details

- **[Agent Core and HTTP APIs](#4.1)** — Lifecycle, manifest and lifecycle reporting, Agent RPCs, HTTP subsystem APIs, and boundary logs.
- **[SSH, Terminals and Port Forwarding](#4.2)** — SSH, X11 and JetBrains tracking, reconnecting PTYs, CLI workflows, and web terminals.
- **[Dev Containers and Sub-agents](#4.3)** — Devcontainer APIs and CLI integration, sub-agent support, and frontend cards.
- **[Networking: Tailnet, VPN and Proxies](#4.4)** — Tailnet connections and coordination, DERP, VPN, workspace proxies, and workspace apps.

Sources: [agent/agent.go:41-66]() [agent/agentssh/agentssh.go:82-127]() [agent/proto/agent.proto:106-150]() [tailnet/proto/version.go:13-117]()

## Terminology and Code Entities Map

Title: "Workspace Agent Concepts Mapped to Code Entities"

```mermaid
graph LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Runtime["Workspace agent runtime"]
    Control["Control-plane RPC connection"]
    DevEnv["Devcontainer configuration"]
    Network["Workspace tailnet connectivity"]
  end
  subgraph CodeEntitySpace["Code Entity Space"]
    New["agent.New"]
    Client["agent.Client"]
    Manifest["agentsdk.Manifest"]
    Proto["agent/proto/agent.proto Manifest"]
    Tailnet["agent.Agent.TailnetConn"]
  end
  Runtime --- New
  Control --- Client
  DevEnv --- Manifest
  DevEnv --- Proto
  Network --- Tailnet
```

Sources: [agent/agent.go:131-148]() [codersdk/agentsdk/agentsdk.go:104-141]() [agent/proto/agent.proto:106-150]()

Title: "Workspace Access Paths Mapped to Code Entities"

```mermaid
graph LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Shell["SSH access"]
    Terminal["Persistent terminal sessions"]
    AgentAPI["Agent control and reporting"]
    Mesh["Tailnet mesh connectivity"]
  end
  subgraph CodeEntitySpace["Code Entity Space"]
    Server["agentssh.Server"]
    PTY["agent/reconnectingpty"]
    RPC["DRPCAgentClient216"]
    Conn["tailnet.Conn"]
  end
  Shell --- Server
  Terminal --- PTY
  AgentAPI --- RPC
  Mesh --- Conn
```

Sources: [agent/agentssh/agentssh.go:129-153]() [agent/agent.go:49-56]() [agent/agent.go:131-145]() [agent/agent.go:131-138]()

# End of Section 4: Workspace Agent

---

