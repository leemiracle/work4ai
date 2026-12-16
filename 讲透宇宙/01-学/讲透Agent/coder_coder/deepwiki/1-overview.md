<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/docs/FRONTEND_PATTERNS.md](.claude/docs/FRONTEND_PATTERNS.md)
- [.claude/scripts/format.sh](.claude/scripts/format.sh)
- [.claude/skills/frontend-review/SKILL.md](.claude/skills/frontend-review/SKILL.md)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [coderd/exp_chats_internal_test.go](coderd/exp_chats_internal_test.go)
- [coderd/x/chatd/chatprovider/chatprovider.go](coderd/x/chatd/chatprovider/chatprovider.go)
- [coderd/x/chatd/chatprovider/chatprovider_test.go](coderd/x/chatd/chatprovider/chatprovider_test.go)
- [codersdk/deployment_internal_test.go](codersdk/deployment_internal_test.go)
- [docs/README.md](docs/README.md)
- [docs/admin/templates/extending-templates/workspace-tags.md](docs/admin/templates/extending-templates/workspace-tags.md)
- [docs/admin/templates/troubleshooting.md](docs/admin/templates/troubleshooting.md)
- [docs/images/admin/provisioner-tags.png](docs/images/admin/provisioner-tags.png)
- [docs/images/admin/templates/troubleshooting/workspace-build-timings-ui.png](docs/images/admin/templates/troubleshooting/workspace-build-timings-ui.png)
- [docs/images/agents-hero-image.png](docs/images/agents-hero-image.png)
- [docs/images/hero-image.png](docs/images/hero-image.png)
- [docs/install/operate/upgrade/esr-2.24-2.29-upgrade.md](docs/install/operate/upgrade/esr-2.24-2.29-upgrade.md)
- [docs/install/operate/upgrade/esr-2.29-2.34-upgrade.md](docs/install/operate/upgrade/esr-2.29-2.34-upgrade.md)
- [docs/install/prepare/airgap.md](docs/install/prepare/airgap.md)
- [docs/user-guides/workspace-lifecycle.md](docs/user-guides/workspace-lifecycle.md)
- [examples/templates/digitalocean-linux/README.md](examples/templates/digitalocean-linux/README.md)
- [examples/templates/docker-devcontainer/README.md](examples/templates/docker-devcontainer/README.md)
- [examples/templates/docker-devcontainer/scripts/init-docker-in-docker.sh](examples/templates/docker-devcontainer/scripts/init-docker-in-docker.sh)
- [examples/templates/docker-envbuilder/README.md](examples/templates/docker-envbuilder/README.md)
- [examples/templates/gcp-devcontainer/README.md](examples/templates/gcp-devcontainer/README.md)
- [examples/templates/kubernetes-devcontainer/README.md](examples/templates/kubernetes-devcontainer/README.md)
- [examples/templates/kubernetes-envbox/README.md](examples/templates/kubernetes-envbox/README.md)
- [examples/workspace-tags/README.md](examples/workspace-tags/README.md)
- [examples/workspace-tags/main.tf](examples/workspace-tags/main.tf)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [install.sh](install.sh)
- [mise.lock](mise.lock)
- [mise.toml](mise.toml)
- [provisioner/terraform/install.go](provisioner/terraform/install.go)
- [provisioner/terraform/testdata/generation.sha1](provisioner/terraform/testdata/generation.sha1)
- [scripts/Dockerfile.base](scripts/Dockerfile.base)
- [scripts/githooks/post-checkout](scripts/githooks/post-checkout)
- [scripts/githooks/pre-commit](scripts/githooks/pre-commit)
- [scripts/githooks/pre-push](scripts/githooks/pre-push)
- [scripts/release/main_internal_test.go](scripts/release/main_internal_test.go)
- [site/AGENTS.md](site/AGENTS.md)
- [site/CLAUDE.md](site/CLAUDE.md)
- [site/src/api/chatModelOptionsGenerated.json](site/src/api/chatModelOptionsGenerated.json)
- [site/src/hooks/useMediaQuery.ts](site/src/hooks/useMediaQuery.ts)
- [site/src/testHelpers/matchMedia.ts](site/src/testHelpers/matchMedia.ts)
- [site/src/utils/buildInfo.test.ts](site/src/utils/buildInfo.test.ts)
- [site/src/utils/buildInfo.ts](site/src/utils/buildInfo.ts)
- [site/src/utils/docs.test.ts](site/src/utils/docs.test.ts)
- [site/src/utils/docs.ts](site/src/utils/docs.ts)
- [site/src/utils/mobile.ts](site/src/utils/mobile.ts)

</details>



## Purpose and scope

Coder is a self-hosted platform for running AI coding agents and cloud development environments on infrastructure an organization controls. This parent page introduces the major repository areas and platform concepts, then points to the child pages for development workflow and architecture details. [docs/README.md:36-46]()

Sources: [docs/README.md:36-46]()

---

## What is Coder?

Coder brings together cloud development environments and AI coding agents. The control plane connects users, workspaces, provisioners, and platform services; workspace environments provide the setting in which development work happens. [README.md:36-46]()

The sections below are an orientation, not a subsystem reference. For local setup and contribution workflow, see [Getting Started & Development Workflow](#1.1). For component relationships and request flow, see [Repository Architecture Map](#1.2).

Sources: [README.md:36-46]()

---

## Repository layout and key components

The names in the left side of this diagram are system concepts; the right side gives code locations to search. `coderd` imports or references many of the platform subsystems, including the AI bridge, chat runtime, database, provisioner server, SDK, and embedded `site`. [go.mod:1-3]()

### Natural-language systems mapped to code entities

```mermaid
flowchart LR
  subgraph Systems["System names"]
    Coderd["coderd control plane"]
    Cli["coder CLI"]
    Agent["workspace agent"]
    Site["web frontend"]
    AIBridge["AI Gateway"]
    Provisioner["provisioner"]
    Enterprise["enterprise extensions"]
  end

  subgraph Entities["Code entities"]
    CoderdGo["github.com/coder/coder/v2/coderd"]
    CliServer["github.com/coder/coder/v2/cli"]
    AgentPackage["github.com/coder/coder/v2/agent"]
    SitePackage["site/src/"]
    BridgePackage["github.com/coder/coder/v2/coderd/aibridge"]
    ProvisionerPackage["github.com/coder/coder/v2/coderd/provisionerdserver and github.com/coder/coder/v2/provisionersdk"]
    EnterprisePackage["github.com/coder/coder/v2/enterprise"]
  end

  Coderd --> CoderdGo
  Cli --> CliServer
  Agent --> AgentPackage
  Site --> SitePackage
  AIBridge --> BridgePackage
  Provisioner --> ProvisionerPackage
  Enterprise --> EnterprisePackage
```

Sources: [go.mod:1-3]()

| Area | High-level role |
|---|---|
| `coderd/` | Go control plane and API server. Its composition references the database, authorization, workspace, provisioner, AI bridge, and chat subsystems. [go.mod:1-3]() |
| `cli/` | Go command-line interface, including the server command. See [Getting Started & Development Workflow](#1.1) for development guidance. |
| `agent/` | Workspace-side agent code and protocol; the control plane imports `agent/proto`. [go.mod:1-3]() |
| `site/` | Web frontend. Generated API types in `site/src/api/typesGenerated.ts` include workspace and AI Gateway data types. [site/src/api/chatModelOptionsGenerated.json:1-10]() |
| AI bridge | AI Gateway implementation appears in `coderd/aibridge` and `coderd/aibridgedserver`; its configuration and session types are represented in the generated frontend API types. [go.mod:1-3]() |
| Provisioning | `coderd/provisionerdserver` and `provisionersdk` provide server-side and SDK elements of provisioning. [go.mod:1-3]() |
| `enterprise/` | Enterprise code is a distinct repository area; the control plane imports entitlement-related functionality. [go.mod:1-3]() |

Sources: [go.mod:1-3](), [site/src/api/chatModelOptionsGenerated.json:1-10]()

---

## Key concepts

These terms provide a starting vocabulary for navigating the code. Workspace activity and deadlines are represented in database queries; authorization is wrapped around the database store; and the control-plane composition includes chat and AI bridge packages. [AGENTS.md:72-74]()

| Concept | Orientation |
|---|---|
| **Workspace** | A development environment managed through Coder. Workspace build and activity records appear in the database query layer. [docs/user-guides/workspace-lifecycle.md:1-10]() |
| **Template** | A source of workspace configuration; the cited activity query uses template settings such as `activity_bump` and TTL. [examples/templates/docker-devcontainer/README.md:1-10]() |
| **Provisioner** | A subsystem for provisioning workspace infrastructure; the control plane includes `provisionerdserver` and `provisionersdk`. [provisioner/terraform/install.go:20-31]() |
| **Workspace agent** | The agent-side component associated with a workspace; the control plane imports `agent/proto` and has an `agentapi` package. [go.mod:1-3]() |
| **AI coding agents** | The control plane imports `chatd`, `chatloop`, and `chatprovider` packages for AI chat functionality. [coderd/x/chatd/chatprovider/chatprovider.go:1-29]() |
| **RBAC and `dbauthz`** | `dbauthz` wraps the database store and checks authorization using an actor in context and an RBAC authorizer. [AGENTS.md:72-74]() |
| **AI Gateway** | AI Gateway data includes configuration, session, interception, and token-usage types. [coderd/x/chatd/chatprovider/chatprovider.go:171-176]() |
| **Prebuilt workspaces** | The database layer includes a `ClaimPrebuiltWorkspace` query; additional details belong in the workspace and provisioning sections. [examples/workspace-tags/README.md:1-10]() |

Sources: [AGENTS.md:72-74](), [docs/user-guides/workspace-lifecycle.md:1-10](), [examples/templates/docker-devcontainer/README.md:1-10](), [provisioner/terraform/install.go:20-31](), [go.mod:1-3](), [coderd/x/chatd/chatprovider/chatprovider.go:1-29](), [coderd/x/chatd/chatprovider/chatprovider.go:171-176](), [examples/workspace-tags/README.md:1-10]()

---

## How the pieces fit together

At a high level, clients use the control plane, which coordinates persistence and platform services. The `coderd` composition references API middleware, the database and its authorization wrapper, workspace agent APIs, provisioner services, AI bridge services, and chat runtime packages. [go.mod:1-3]()

### Control-plane code entities

```mermaid
flowchart LR
  subgraph Clients["Clients"]
    CLI["cli/"]
    Web["site/src/"]
  end

  subgraph ControlPlane["Control-plane code"]
    Coderd["coderd/"]
    HTTPMW["coderd/httpmw"]
    Authz["coderd/database/dbauthz"]
    Database["coderd/database"]
    AgentAPI["coderd/agentapi"]
    ProvisionerServer["coderd/provisionerdserver"]
    AIBridgeServer["coderd/aibridgedserver"]
    Chatd["coderd/x/chatd"]
  end

  CLI --> Coderd
  Web --> Coderd
  Coderd --> HTTPMW
  Coderd --> Authz
  Authz --> Database
  Coderd --> AgentAPI
  Coderd --> ProvisionerServer
  Coderd --> AIBridgeServer
  Coderd --> Chatd
```

Sources: [go.mod:1-3](), [AGENTS.md:72-74]()

---

## Links to detailed sections

This parent page links directly to its two child pages. The wider wiki covers the topics below; use the section anchors to navigate to them where available.

| Section | Topic |
|---|---|
| [Getting Started & Development Workflow](#1.1) | Local setup, development commands, code generation, and contribution guidance. |
| [Repository Architecture Map](#1.2) | How the server, CLI, agent, frontend, AI bridge, and provisioners fit together. |
| [coderd Control Plane](#2) | API server, database, authorization, authentication, and observability. |
| [Workspaces, Templates and Provisioning](#3) | Workspace lifecycle, templates, and provisioning. |
| [Workspace Agent](#4) | Workspace-side agent lifecycle, APIs, and connectivity. |
| [Coder Agents (AI Chat Backend)](#5) | Chat runtime, model providers, tools, and MCP. |
| [AI Gateway (aibridge)](#6) | AI interception, governance, deployment, and spend. |
| [Web Frontend (site/)](#7) | Frontend structure, APIs, routing, and UI areas. |
| [CLI (coder command)](#8) | CLI commands and server startup. |
| [Enterprise and Licensing](#9) | Enterprise features and licensing. |
| [Build, CI/CD and Deployment](#10) | Build, release, deployment, and testing assets. |
| [Documentation Site](#11) | Documentation structure and authoring. |
| [Glossary](#12) | Coder-specific terms and code pointers. |

Sources: [go.mod:1-3]()

---

## Summary

Coder combines a control plane, workspace environments, supporting clients, provisioning, and AI coding capabilities. The control plane is the central integration point: its code composition references the database, authorization, agent APIs, provisioners, AI bridge, and chat packages. [README.md:36-46](), [go.mod:1-3]()

For local development, continue to [Getting Started & Development Workflow](#1.1). For component boundaries and cross-process flows, continue to [Repository Architecture Map](#1.2).

Sources: [README.md:36-46](), [go.mod:1-3]()

---

