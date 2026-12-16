<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 8 CLI (coder command) · fetched 2026-11-13 -->

# CLI (coder command)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/root.go](cli/root.go)
- [cli/testdata/coder_--help.golden](cli/testdata/coder_--help.golden)
- [docs/reference/cli/ai-gateway/keys/create.md](docs/reference/cli/ai-gateway/keys/create.md)
- [docs/reference/cli/index.md](docs/reference/cli/index.md)
- [enterprise/cli/aigateway.go](enterprise/cli/aigateway.go)
- [enterprise/cli/aigateway_test.go](enterprise/cli/aigateway_test.go)
- [enterprise/cli/boundary.go](enterprise/cli/boundary.go)
- [enterprise/cli/boundary_test.go](enterprise/cli/boundary_test.go)
- [enterprise/cli/root.go](enterprise/cli/root.go)
- [enterprise/cli/testdata/coder_--help.golden](enterprise/cli/testdata/coder_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_--help.golden](enterprise/cli/testdata/coder_ai-gateway_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_create_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_create_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_delete_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_delete_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_list_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_list_--help.golden)

</details>



The purpose of this page is to provide a high-level overview of the serpent-based `coder` command-line interface, its root command tree, the server startup command, and standard user workflows [cli/root.go:38-49](). As a PARENT page, this document outlines the overarching architecture and points to dedicated child pages for deep technical dives.

For thorough technical details, please refer to the child pages:
- [Server Command and Startup](#8.1)
- [User Commands and CLI UI](#8.2)
- [Experimental and Scale Test Commands](#8.3)

---

## 1. Root Command Tree

The CLI's root command (`coder`) is implemented using the `serpent` framework, which streamlines the creation of commands, flags, and nested subcommands in a declarative style [cli/root.go:48]().

- Core subcommands cover broad user operations such as workspace lifecycle management, authentication, notifications, and configuration [cli/root.go:108-161]().
- The `server` command is a dedicated entrypoint to launch the Coder control plane server [enterprise/cli/testdata/coder_--help.golden:26]().
- Experimental or internal commands are organized under a hidden `exp` command group [cli/root.go:193-203]().
- Enterprise builds augment the CLI with additional commands for managing extended features like AI Gateway, licensing, and workspace proxies [enterprise/cli/root.go:20-31]().

### Core Subcommands

Typical user commands include:

- `login` / `logout`: Authenticate to or sign out from a Coder deployment [docs/reference/cli/index.md:36-37]().
- Workspace commands: `create`, `start`, `stop`, `restart`, `update`, `list`, `open`, `ssh`, `port-forward`, `logs`, `show`, and more [cli/root.go:132-152]().
- Configuration commands: `config-ssh`, `templates`, `tokens`, `publickey` [cli/root.go:126-133]().
- Administration commands: `users`, `organizations`, `secrets`, `notifications`, `sharing` [cli/root.go:117-128]().
- Utility commands: `version`, `completion`, `netcheck`, `support` [cli/root.go:111-157]().

### Experimental Commands

Hidden under the `exp` group [cli/root.go:193-203](), these commands provide:

- Scale testing (`scaletest`) [cli/root.go:167]()
- Multiparty communication protocol tools (`mcp`) [cli/root.go:170]()
- Remote PTY testing (`rpty`) [cli/root.go:172]()
- Chat and prompt experimentation [cli/root.go:169-171]()
- Synchronization and update checks [cli/root.go:173]()

### Enterprise Extensions

The Enterprise CLI enriches the base CLI with commands including:

- AI Gateway management (`ai-gateway`) [enterprise/cli/aigateway.go:15-27]()
- Agent firewall (`agent-firewall`) [enterprise/cli/root.go:22]()
- Licensing (`licenses`) [enterprise/cli/root.go:26]()
- Groups & permissions management (`groups`) [enterprise/cli/root.go:27]()
- Workspace proxy controllers (`workspace-proxy`) [enterprise/cli/root.go:24]()
- Prebuild workspace management (`prebuilds`) [enterprise/cli/root.go:28]()
- External workspace integration (`external-workspaces`) [enterprise/cli/root.go:30]()

### Diagram: CLI Root Command Structure and Code Entities

```mermaid
graph TB
  RootCmd["RootCmd (cli/root.go)"] --> CoreSubcommands["CoreSubcommands() (cli/root.go:108-161)"]
  RootCmd --> ServerCmd["Server() (cli/root.go:184)"]
  RootCmd --> ExpCmd["ExperimentalCommand() (cli/root.go:193-203)"]
  RootCmd --> EnterpriseSub["EnterpriseSubcommands() (enterprise/cli/root.go:40-43)"]

  subgraph CoreCommands ["Core Commands"]
    CoreSubcommands --> Login["login()"]
    CoreSubcommands --> Logout["logout()"]
    CoreSubcommands --> Create["Create()"]
    CoreSubcommands --> Start["start()"]
    CoreSubcommands --> SSH["ssh()"]
  end

  subgraph Experimental ["Experimental Group"]
    ExpCmd --> Scaletest["scaletestCmd() (cli/root.go:167)"]
    ExpCmd --> MCP["mcpCommand() (cli/root.go:170)"]
    ExpCmd --> Chat["chatCommand() (cli/root.go:169)"]
  end

  subgraph Enterprise ["Enterprise Extensions"]
    EnterpriseSub --> AIGateway["aiGateway() (enterprise/cli/aigateway.go:15-27)"]
    EnterpriseSub --> Licenses["licenses() (enterprise/cli/root.go:26)"]
    EnterpriseSub --> Proxies["workspaceProxy() (enterprise/cli/root.go:24)"]
  end
```
Sources: `cli/root.go:108-189`, `enterprise/cli/root.go:8-43`, `cli/testdata/coder_--help.golden:1-69`

---

## 2. Server Command: Bootstrapping the Coder Control Plane

The `server` subcommand is a specialized command that launches the `coderd` backend control plane server. It integrates a broad set of subsystems essential for the Coder backend operation:

- Reading deployment values and configuration
- TLS certificate and mTLS client authentication setup
- Embedded PostgreSQL database bootstrap and management
- OpenID Connect (OIDC) authentication provider setup
- Prometheus metrics registry for observability purposes
- Reverse tunnels and workspace connectivity setup
- Enterprise server feature initialization and graceful shutdown handling

This command is the critical entry point that starts Coder as a full backend service in either local or production environments.

For an in-depth exploration of the server command startup process and integration points, please see the child page: [Server Command and Startup](#8.1).

Sources: `enterprise/cli/testdata/coder_--help.golden:26`

---

## 3. User Workflows and CLI UI

Most users interact with Coder through its user-oriented CLI commands, which provide streamlined workflows for everyday development environment management:

- Authentication workflows with `login` and `logout` [docs/reference/cli/index.md:36-37]()
- Creating and initializing workspaces (`create`) [docs/reference/cli/index.md:54]()
- Starting, stopping, restarting, and updating existing workspaces [docs/reference/cli/index.md:54-65]()
- Connecting with workspaces over SSH or forwarded ports (`ssh`, `port-forward`) [docs/reference/cli/index.md:42,53]()
- Managing parameters, secrets, and workspace configurations [docs/reference/cli/index.md:45]()
- Accessing workspace status, logs, and statistics [docs/reference/cli/index.md:58-64]()
- Sharing workspaces with collaborators (`sharing`) [docs/reference/cli/index.md:46]()
- Notification and OAuth2 provider management [docs/reference/cli/index.md:39-40]()
- Token creation and personal access token management [docs/reference/cli/index.md:49]()

The CLI interface is enhanced with interactive prompts, intelligent parameter resolution, and options for securely storing authentication tokens (either in files or OS keyrings) to improve user experience.

For full documentation on these user commands, their CLI UI design, and supporting features like token management and support bundle creation, see the child page: [User Commands and CLI UI](#8.2).

---

## 4. Experimental and Scaling Test Commands

The CLI’s `exp` command group contains experimental subcommands intended primarily for internal testing, feature development, and scale testing [cli/root.go:165-177](). Key experimental features include:

- MCP (Multiparty Communication Protocol) testing tools [cli/root.go:170]()
- Remote PTY multiplexing demonstrations (`rpty`) [cli/root.go:172]()
- AI chat and language model mock services (LLMMock)
- Simulated chat and AI bridge scenarios for advanced agent interactions
- Load and scalability test harnesses and workloads [cli/root.go:167]()

These commands are hidden by default and subject to change without backwards compatibility.

For detailed explanation and use case coverage, see the child page: [Experimental and Scale Test Commands](#8.3).

---

## 5. Relationship Diagrams: Code Entity Space

### Diagram: User CLI Command Execution Flow

```mermaid
graph LR
  User["User CLI Invocation"] --> RootCmd["RootCmd.Command() (cli/root.go:226)"]
  RootCmd --> CreateCmd["Create() (cli/root.go:134)"]
  CreateCmd --> SDKClient["codersdk.Client (codersdk/)"]
  SDKClient --> ServerAPI["coderd HTTP Handlers (coderd/)"]
  ServerAPI --> Agent["agent.Agent"]

  subgraph CodeEntities ["Code Entity Space"]
    RootCmd
    CreateCmd
    SDKClient
    ServerAPI
    Agent
  end
```
Sources: `cli/root.go:108-161`, `cli/root.go:134`

### Diagram: Server Command Subsystems

```mermaid
graph LR
  ServerCmd["Server() (cli/root.go:184)"] --> DeploymentConfig["DeploymentValues"]
  ServerCmd --> Database["Embedded Postgres"]
  ServerCmd --> TLS["crypto/tls Setup"]
  ServerCmd --> OIDC["OIDC Provider"]
  ServerCmd --> Prometheus["Prometheus Registry"]

  subgraph ServerSubsystems ["Server Bootstrap Components"]
    DeploymentConfig
    Database
    TLS
    OIDC
    Prometheus
  end
```
Sources: `enterprise/cli/testdata/coder_--help.golden:26`, `cli/root.go:184`

---

## 6. Links to Child Pages

- [Server Command and Startup](#8.1) — cli/server.go bootstrap: deployment values, TLS, embedded Postgres, OIDC, Prometheus, tunnels, graceful shutdown; enterprise server wiring.
- [User Commands and CLI UI](#8.2) — login/logout, create/start/stop/update workspaces, parameter resolution, cliui prompts, tokens, support bundle, golden-file docs tests.
- [Experimental and Scale Test Commands](#8.3) — coder exp subcommands (mcp, rpty, prompts), scaletest harness and workloads, llmmock, chat/bridge scenarios.

---

# Summary

The `coder` CLI represents a robust, serpent-based command-line interface that enables users and administrators to manage Coder deployments, create and control development workspaces, and operate the control plane server [cli/root.go:38-49](). Its modular design facilitates extension through experimental and enterprise commands, supporting advanced scenarios from AI gateways to licensing and workspace proxies [enterprise/cli/root.go:20-31]().

For exhaustive and technical details, please consult the corresponding child pages linked above.

Sources: `cli/root.go:1-204`, `enterprise/cli/root.go:1-43`, `cli/testdata/coder_--help.golden:1-69`

---

