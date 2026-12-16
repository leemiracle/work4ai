# Page: Overview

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

# Page: Getting Started & Development Workflow

# Getting Started & Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/docs/FRONTEND_PATTERNS.md](.claude/docs/FRONTEND_PATTERNS.md)
- [.claude/scripts/format.sh](.claude/scripts/format.sh)
- [.claude/skills/frontend-review/SKILL.md](.claude/skills/frontend-review/SKILL.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/filebrowser/devcontainer-feature.json](.devcontainer/filebrowser/devcontainer-feature.json)
- [.devcontainer/filebrowser/install.sh](.devcontainer/filebrowser/install.sh)
- [.devcontainer/scripts/post_create.sh](.devcontainer/scripts/post_create.sh)
- [.devcontainer/scripts/post_start.sh](.devcontainer/scripts/post_start.sh)
- [.devcontainer/tools/devcontainer-cli/package-lock.json](.devcontainer/tools/devcontainer-cli/package-lock.json)
- [.devcontainer/tools/devcontainer-cli/package.json](.devcontainer/tools/devcontainer-cli/package.json)
- [.github/workflows/eval-coder-agents.yaml](.github/workflows/eval-coder-agents.yaml)
- [.gitignore](.gitignore)
- [.mcp.json](.mcp.json)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [codersdk/deployment_internal_test.go](codersdk/deployment_internal_test.go)
- [scripts/githooks/post-checkout](scripts/githooks/post-checkout)
- [scripts/githooks/pre-commit](scripts/githooks/pre-commit)
- [scripts/githooks/pre-push](scripts/githooks/pre-push)
- [scripts/harbor-coder/README.md](scripts/harbor-coder/README.md)
- [scripts/harbor-coder/harbor_coder/__init__.py](scripts/harbor-coder/harbor_coder/__init__.py)
- [scripts/harbor-coder/harbor_coder/agent.py](scripts/harbor-coder/harbor_coder/agent.py)
- [scripts/harbor-coder/harbor_coder/bootstrap.py](scripts/harbor-coder/harbor_coder/bootstrap.py)
- [scripts/harbor-coder/harbor_coder/client.py](scripts/harbor-coder/harbor_coder/client.py)
- [scripts/harbor-coder/harbor_coder/compare.py](scripts/harbor-coder/harbor_coder/compare.py)
- [scripts/harbor-coder/harbor_coder/environment.py](scripts/harbor-coder/harbor_coder/environment.py)
- [scripts/harbor-coder/install.sh](scripts/harbor-coder/install.sh)
- [scripts/harbor-coder/pyproject.toml](scripts/harbor-coder/pyproject.toml)
- [site/AGENTS.md](site/AGENTS.md)
- [site/CLAUDE.md](site/CLAUDE.md)
- [site/src/hooks/useMediaQuery.ts](site/src/hooks/useMediaQuery.ts)
- [site/src/modules/apps/apps.test.ts](site/src/modules/apps/apps.test.ts)
- [site/src/modules/apps/apps.ts](site/src/modules/apps/apps.ts)
- [site/src/modules/apps/useAppLink.test.tsx](site/src/modules/apps/useAppLink.test.tsx)
- [site/src/modules/apps/useAppLink.ts](site/src/modules/apps/useAppLink.ts)
- [site/src/modules/resources/AppLink/AppLink.stories.tsx](site/src/modules/resources/AppLink/AppLink.stories.tsx)
- [site/src/modules/resources/AppLink/AppLink.test.tsx](site/src/modules/resources/AppLink/AppLink.test.tsx)
- [site/src/modules/resources/AppLink/AppLink.tsx](site/src/modules/resources/AppLink/AppLink.tsx)
- [site/src/testHelpers/matchMedia.ts](site/src/testHelpers/matchMedia.ts)
- [site/src/utils/buildInfo.test.ts](site/src/utils/buildInfo.test.ts)
- [site/src/utils/buildInfo.ts](site/src/utils/buildInfo.ts)
- [site/src/utils/docs.test.ts](site/src/utils/docs.test.ts)
- [site/src/utils/docs.ts](site/src/utils/docs.ts)
- [site/src/utils/mobile.ts](site/src/utils/mobile.ts)

</details>





## Purpose and scope

This page summarizes the repository’s documented development entry points, build and generation conventions, toolchain configuration, development-image settings, and contributor guidance. The available file excerpts describe the Makefile, toolchain manifests, base image, and `AGENTS.md`; they do not include the implementation of `scripts/develop.sh`, `coder-dev.sh`, or `scripts/develop/main.go`, so this page does not infer their behavior. [Makefile:1-166](), [AGENTS.md:1-74]()

Sources: [Makefile:1-166](), [AGENTS.md:1-74]()

---

## 1. Local Development Setup

`AGENTS.md` identifies `./scripts/develop.sh` as the development command. The available source does not include that script or `coder-dev.sh`, so their flags, startup sequence, and relationship to one another cannot be established here. For the pinned local toolchain, consult `mise.toml`; the repository also defines a Nix development shell in `flake.nix`. [AGENTS.md:52-68]()

Sources: [AGENTS.md:52-68]()

### 1.1 Development entry points

The prescribed development command is `./scripts/develop.sh`. The Makefile’s default target is `build-fat`, not a development-server target; it also documents `build-fat`, `build-slim`, `release`, and platform-specific artifact targets. Because the implementation of `scripts/develop.sh` and `coder-dev.sh` was not included in the supplied files, treat their exact startup behavior as implementation-specific rather than inferred from this page. [AGENTS.md:52-68](), [Makefile:1-15]()

Sources: [AGENTS.md:52-68](), [Makefile:1-15]()

### 1.2 Toolchain prerequisites

`mise.toml` pins Go `1.26.9`, Node `22.19.0`, pnpm `10.33.2`, and Bun `1.2.15`; it also specifies protocol-buffer tools and Go development utilities. The manifest enables mise lockfiles and sets a minimum mise version of `2026.5.12`.

`flake.nix` defines a Nix flake with stable, unstable, and pinned nixpkgs inputs. It selects Node 22 and pnpm 10 for the shell, and documents pinned protobuf and custom `sqlc` tooling.

Sources: []()

---

## 2. Makefile Targets and Code Generation

The root Makefile is the main entry point for builds and repository tasks. Its documented targets include `build-fat`, `build-slim`, `release`, `clean`, and platform-specific binaries and release artifacts. The default target is `build-fat`. [Makefile:1-15]()

`AGENTS.md` lists the common contributor commands: `make build`, `make build-slim`, `make test`, `make test-race`, `make lint`, `make gen`, and `make fmt`. The Makefile excerpt also shows generation infrastructure, including helper-binary targets and protection for tracked generated files. [AGENTS.md:52-68](), [Makefile:42-92](), [Makefile:158-166]()

Sources: [Makefile:1-15](), [Makefile:42-92](), [Makefile:158-166](), [AGENTS.md:52-68]()

### 2.1 Make execution and failure behavior

The Makefile uses Bash for recipes, enables `-ceu`, and sets `.ONESHELL`, so each target recipe runs in a single shell and exits on failure. When `MAKE_TIMED` is set, Make uses `scripts/lib/timed-shell.sh` and exports timing-related variables. `.DELETE_ON_ERROR` is enabled generally, while `.PRECIOUS` protects selected tracked generated files from deletion if a recipe is interrupted. [Makefile:17-40](), [Makefile:42-92]()

The `atomic_write` macro runs a generator into a temporary file under `_gen`, optionally formats that file, then moves it into place. This avoids replacing the target with partially written output if generation fails before the move. [Makefile:93-102]()

Sources: [Makefile:17-40](), [Makefile:42-92](), [Makefile:93-102]()

### 2.2 Code generation inputs and outputs

Generation is organized around declared inputs and helper binaries. For example, the Makefile builds `_gen/bin/apitypings`, `_gen/bin/auditdocgen`, and `_gen/bin/check-scopes` from their script sources and relevant repository packages. It also declares input groups for CLI documentation, docs manifests, database dumps, RBAC, and type generation. [Makefile:104-166]()

The `.PRECIOUS` list identifies representative generated artifacts: SQL query code, database mocks, protocol-buffer bindings, SDK and frontend generated types, RBAC code, CLI documentation, and API documentation. The list is useful as a map of outputs that should generally be changed through their generators rather than hand-edited. [Makefile:46-92]()

`AGENTS.md` directs developers to run `make gen` for generation. For database work, it specifically says to edit `coderd/database/queries/*.sql`, run `make gen`, update `enterprise/audit/table.go` for audit errors, and run `make gen` again. [AGENTS.md:62-74]()

Sources: [Makefile:104-166](), [Makefile:46-92](), [AGENTS.md:62-74]()

### 2.3 Testing and verification commands

The essential-command list recommends `make test` for the test suite, `make test RUN=TestName` for a named test, and `make test-race` for race detection. It also lists `make lint`, `make fmt`, `make pre-commit`, and `make pre-push`. [AGENTS.md:52-68]()

The supplied GitHub composite action shows one CI test setup: it downloads Go modules, starts PostgreSQL in a Docker container on Linux or sets up embedded PostgreSQL on non-Linux systems, then runs tests with configurable package parallelism, test parallelism, race detection, count, and test-name filters. This describes that CI action, not necessarily every local `make test` path.

Sources: [AGENTS.md:52-68]()

---

## 3. Toolchain Management (`mise` and `Nix`)

`mise.toml` is the repository’s explicit tool-version manifest. It pins language runtimes, code-generation tools, Go development tools, and infrastructure utilities. Its comments call out synchronization with the mise setup action, checksum manifest, Nix flake, dogfood image definitions, and the OCI wrapper.

The Nix flake supplies a reproducible shell and pins selected dependencies separately from its stable and unstable package sets. It explicitly aligns `protoc` with the version in `mise.toml` and builds a custom Coder `sqlc` fork.

| Tooling area | Configuration evidence |
|---|---|
| Language runtimes | Go, Node, pnpm, and Bun are pinned in `mise.toml`. |
| Protocol buffers | `protoc` and `protoc-gen-go` are pinned in `mise.toml`; the flake documents matching protobuf tooling. |
| SQL generation | The mise manifest configures the Coder `sqlc` fork; the flake defines a custom build of that fork. |
| OCI image output | The mise `[oci]` configuration specifies mount point, user, and work directory. |

Sources: []()

---

## 4. Development Containers and Dogfood Images

The `.devcontainer/devcontainer.json` file defines the development container configuration. It uses the `codercom/oss-dogfood:latest` image and includes features like Docker-in-Docker and `code-server`. It also specifies `SYS_PTRACE` capability for Go debugging. Customizations include VS Code extensions and a list of Coder apps, such as Cursor, Windsurf, Zed, and code-server, with their respective URLs, icons, and order. Mounts are configured for `/home/coder` and `/mnt/home/coder`. Post-create and post-start commands execute scripts within the `.devcontainer/scripts` directory. [.devcontainer/devcontainer.json:1-82]()

The `coder` customization in `devcontainer.json` defines several applications available within the development environment. These include:
- **Cursor Desktop**: `cursor://coder.coder-remote/openDevContainer?...` [.devcontainer/devcontainer.json:24-30]()
- **Windsurf Editor**: `windsurf://coder.coder-remote/openDevContainer?...` [.devcontainer/devcontainer.json:31-37]()
- **Zed Editor**: `zed://ssh/${localEnv:CODER_WORKSPACE_AGENT_NAME}...` [.devcontainer/devcontainer.json:38-44]()
- **code-server**: `http://${localEnv:FEATURE_CODE_SERVER_OPTION_HOST}...` [.devcontainer/devcontainer.json:48-67]()

These app definitions leverage environment variables for dynamic configuration, such as workspace owner, name, agent, and URL. They also specify `external: true` for desktop applications and include icons and display order. The `code-server` app also includes a `healthCheck` configuration. [.devcontainer/devcontainer.json:24-67]()

Sources: [.devcontainer/devcontainer.json:1-82](), [.devcontainer/devcontainer.json:24-67]()

---

## 5. Git Hooks and Pre-commit Checks

`AGENTS.md` instructs contributors to install and use the repository Git hooks and explicitly says not to bypass them with `--no-verify`. It lists `make pre-commit` and `make pre-push` as the corresponding essential checks. [AGENTS.md:40-47](), [AGENTS.md:52-68]()

The `scripts/githooks/pre-commit` script runs CI-equivalent checks locally. It classifies staged files by type and runs only relevant `make` targets. If the `Makefile` changes or `CODER_HOOK_RUN_ALL=1` is set, it falls back to the full `make pre-commit`. The hook can be opted in/out via `git config coder.pre-commit`. It also includes an allowlist of developers who opt in by default. The script unsets repo-local Git environment variables to prevent confusion in child processes and sets worktree-scoped `hooksPath` in linked worktrees. [scripts/githooks/pre-commit:1-87]()

The `scripts/githooks/pre-push` script is similar, running CI-equivalent checks locally before a push. It also supports opt-in/out via `git config coder.pre-push` and has an allowlist. It runs `make pre-push` if Go, TS, or build-system files changed, otherwise it runs `make pre-push-light`. [scripts/githooks/pre-push:1-87]()

Sources: [AGENTS.md:40-47](), [AGENTS.md:52-68](), [scripts/githooks/pre-commit:1-87](), [scripts/githooks/pre-push:1-87]()

---

## 6. Contributing Conventions & `AGENTS.md` Guidance

`AGENTS.md` sets the general implementation standard: make the smallest correct change, follow existing patterns, verify the result, and state uncertainty rather than guessing. It advises resolving routine ambiguity by inspecting relevant code, tests, documentation, and history, while asking for clarification only when essential information cannot be recovered or authorization is needed. [AGENTS.md:1-12]()

The repository guidance is scoped by task area. It points contributors to specific documents for Go, testing, database work, authorization, architecture, observability, frontend work, and documentation. Frontend changes under `site/src/` have additional guidance, including reading `FRONTEND_PATTERNS.md`; documentation changes have relevant style and content guidance. [AGENTS.md:14-38]()

For workflow, the guide says to inspect the working tree before editing, follow existing architecture, use Git hooks, prefer targeted checks while iterating, and run the broader checks required for the affected area. It also requires a `type(scope): message` format for commit and PR titles; the scope should be a real path containing every changed file, or be omitted or broadened for cross-cutting changes. [AGENTS.md:40-50]()

### Essential commands

| Task | Command |
|---|---|
| Develop | `./scripts/develop.sh` [AGENTS.md:52-58]() |
| Build | `make build` [AGENTS.md:56-58]() |
| Build slim | `make build-slim` [AGENTS.md:56-59]() |
| Test | `make test` [AGENTS.md:58-60]() |
| Test one | `make test RUN=TestName` [AGENTS.md:58-60]() |
| Race test | `make test-race` [AGENTS.md:59-61]() |
| Lint | `make lint` [AGENTS.md:60-62]() |
| Generate | `make gen` [AGENTS.md:62-64]() |
| Format | `make fmt` [AGENTS.md:62-65]() |
| Pre-commit / pre-push | `make pre-commit` / `make pre-push` [AGENTS.md:64-66]() |

For documentation, `AGENTS.md` lists `pnpm run format-docs` and `pnpm run lint-docs`. Frontend commands are delegated to `site/AGENTS.md`. [AGENTS.md:68]()

Sources: [AGENTS.md:1-12](), [AGENTS.md:14-38](), [AGENTS.md:40-50](), [AGENTS.md:52-68]()

### Repository-specific guardrails

For database changes, follow the documented query-generation sequence and audit-table update requirement. New resources must be organization-scoped, including an `organization_id` column and organization-scoped RBAC and routes. For OAuth2 behavior, the guide requires RFC-compliant errors via `httpapi.WriteOAuth2Error(...)`; public endpoints needing system access should use `dbauthz.AsSystemRestricted`. [AGENTS.md:70-74]()

Sources: [AGENTS.md:70-74]()

---

## 7. Architecture Diagrams

### 7.1 Development and build entry points

The diagram distinguishes the documented development command from the Makefile’s documented build target. It intentionally does not show internal process flow because the supplied files do not include the implementation of `scripts/develop.sh`, `coder-dev.sh`, or `scripts/develop/main.go`. [AGENTS.md:52-68](), [Makefile:1-15]()

```mermaid
flowchart LR
  contributor["Contributor"] -->|"development command"| develop["scripts/develop.sh"]
  contributor -->|"build command"| makebuild["make build"]
  contributor -->|"default Make target"| buildfat["build-fat"]
  develop -->|"implementation not included in supplied files"| unknown["Startup behavior not established here"]
  makebuild -->|"Makefile documents build targets"| makefile["Makefile"]
  buildfat -->|"default target"| makefile
```

Sources: [AGENTS.md:52-68](), [Makefile:1-15]()

### 7.2 Generation inputs and generated artifacts

The Makefile declares generator input groups, helper-binary build targets, and tracked generated outputs. `AGENTS.md` establishes `make gen` as the contributor-facing generation command and documents the SQL-query workflow. [Makefile:46-92](), [Makefile:104-166](), [AGENTS.md:62-74]()

```mermaid
flowchart LR
  makegen["make gen"] -->|"generation command"| generators["Makefile generation rules"]
  inputs["Generator inputs"] -->|"declared dependencies"| generators
  generators -->|"helper binaries"| helperbin["_gen/bin/"]
  generators -->|"generated outputs"| artifacts["Tracked generated artifacts"]
  sqlqueries["coderd/database/queries/*.sql"] -->|"database change workflow"| makegen
  makegen -->|"generated query code"| querier["coderd/database/querier.go"]
  makegen -->|"generation workflow repeats after audit update"| audit["enterprise/audit/table.go"]
```

Sources: [Makefile:46-92](), [Makefile:104-166](), [AGENTS.md:62-74]()

### 7.3 Devcontainer App Link Generation

This diagram illustrates the flow of how application links are generated and handled within the Coder UI, particularly focusing on external applications and session token management.

```mermaid
graph TD
    A[Frontend UI: AppLink.tsx] --> B{useAppLink Hook};
    B --> C[getAppHref Function];
    B --> D{isSessionTokenLinkBlocked Check};
    B --> E{API.getApiKey Mutation};
    C --> F{isExternalApp Check};
    C --> G{needsSessionToken Check};
    C --> H{SESSION_TOKEN_PLACEHOLDER Replacement};
    D -- "true" --> I[Block Link / Show Error];
    D -- "false" --> J[Allow Link / Proceed];
    E -- "onSuccess" --> K[Build Final Href with Token];
    E -- "onSuccess" --> L[Navigate: location.href];
    E -- "onError" --> M[Show Toast Error];
    A --> N[openAppInNewWindow Function];
    K --> L;
    J --> B;
    F -- "true" --> G;
    G -- "true" --> H;
    H -- "if trusted" --> K;
    H -- "if not trusted" --> I;
    B -- "onClick event" --> E;
    B -- "onClick event" --> N;
    N -- "for slim-window apps" --> O[window.open("about:blank")];
    O --> P[popup.location.href = href];

    subgraph "Frontend Modules"
        A
        B
        C
        D
        E
        N
    end

    subgraph "App Link Logic (site/src/modules/apps/apps.ts)"
        F
        G
        H
        I
        J
    end

    subgraph "API Interaction"
        E
    end

    subgraph "Browser Actions"
        L
        O
        P
    end
```
Sources: [site/src/modules/apps/apps.ts:1-225](), [site/src/modules/apps/useAppLink.ts:1-188](), [site/src/modules/resources/AppLink/AppLink.tsx:1-245](), [site/src/modules/apps/apps.test.ts:1-232](), [site/src/modules/resources/AppLink/AppLink.stories.tsx:1-279]()

---

# Page: Repository Architecture Map

# Repository Architecture Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [coderd/exp_chats_internal_test.go](coderd/exp_chats_internal_test.go)
- [coderd/x/chatd/chatprovider/chatprovider.go](coderd/x/chatd/chatprovider/chatprovider.go)
- [coderd/x/chatd/chatprovider/chatprovider_test.go](coderd/x/chatd/chatprovider/chatprovider_test.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/install/prepare/airgap.md](docs/install/prepare/airgap.md)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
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
- [site/src/api/chatModelOptionsGenerated.json](site/src/api/chatModelOptionsGenerated.json)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



## Purpose and scope

This page maps the repository’s main runtime boundaries and the code entities that connect them: the Go control plane, CLI, workspace agent, React frontend, AI Bridge, and provisioner subsystem. It focuses on the request and data paths visible in the supplied source excerpts; it does not infer implementation details from filenames whose contents were not supplied.

Sources: [coderd/coderd.go:45-120](), [coderd/apidoc/swagger.json:1-18]()

---

## 1. High-level system components

`coderd` is the control-plane service. Its imports show integrations with the database, HTTP middleware, agent APIs, provisioner server, AI Bridge, chat runtime, site package, and tailnet. The API description identifies `coderd` as the only service that communicates with Postgres. [coderd/coderd.go:45-120](), [coderd/apidoc/swagger.json:1-5]()

| System name | Code entity visible in the supplied excerpts | Role supported by the excerpts |
|---|---|---|
| Go control plane | `coderd` package and `Options` | Server package imports the platform subsystems and has an `Options` struct for startup configuration. [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173]() |
| CLI | `cli/server.go`, `cli/agent.go` | These files are present in the supplied file list, but their contents were not supplied; this page therefore does not describe their internal behavior. |
| Workspace agent | `agent.Agent`, `agentapi`, `agent/proto` | The server imports `agentapi` and `agent/proto`; the API schema includes agent-related types such as `agentsdk.AuthenticateResponse`. [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]() |
| React frontend | `site/src/api/api.ts`, `site/src/api/typesGenerated.ts` | The frontend API module constructs routes for workspace, agent, and chat watch connections; generated types include AI Bridge response/config structures. [site/src/api/typesGenerated.ts:13-30]() |
| AI Bridge | `coderd/aibridge`, `coderd/aibridgedserver` | The server imports both packages; generated API types describe AI Bridge configuration and session data. [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155]() |
| Provisioners | `coderd/provisionerdserver`, `provisionersdk` | The server imports the provisioner server and SDK; the database interface includes `AcquireProvisionerJob`. [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115](), [coderd/database/querier.go:35-41]() |
| Persistence | `database.Store`, generated `sqlcQuerier`, `dbauthz`, `dbmetrics` | The database interface is wrapped by authorization and metrics layers; generated query methods include workspace, chat, notification, and provisioner operations. [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/querier.go:14-42]() |

Sources: [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173](), [coderd/apidoc/swagger.json:1-18](), [site/src/api/typesGenerated.ts:13-87](), [coderd/database/querier.go:14-42]()

---

## 2. Data flow and request lifecycle

At the API boundary, the frontend uses named `/api/v2/...` routes for workspace, agent, and chat watches. The server’s API contract is described as connecting workspaces, provisioners, and users, with `coderd` owning Postgres communication. [coderd/apidoc/swagger.json:1-5]()

The server package imports the agent API, provisioner server, AI Bridge, chat runtime, and database packages. Those imports establish integration points, but the supplied excerpt does not show route registration or the call sites that connect each subsystem at runtime. [coderd/coderd.go:45-120]()

The database layer exposes operations for acquiring provisioner jobs and for AI Bridge key lookup/insertion. The latter uses the `ai_gateway_keys` table in generated SQL. [coderd/database/querier.go:35-42](), [coderd/database/queries.sql.go:140-160](), [coderd/database/queries.sql.go:163-181]()

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:45-120](), [coderd/database/querier.go:35-42](), [coderd/database/queries.sql.go:140-181]()

### Request and data flow across process boundaries

**Title: API, agent, provisioner, and AI Bridge boundaries**

```mermaid
flowchart LR
  Site["site/src/api/api.ts"] -->|"HTTP or WebSocket routes"| Coderd["coderd"]
  CLI["cli/server.go"] -->|"CLI process; implementation not shown"| Coderd
  Agent["agent.Agent"] -->|"agent protocol; implementation not shown"| AgentAPI["coderd/agentapi"]
  AgentAPI --> Coderd
  Coderd -->|"database.Store access"| DB["Postgres"]
  Coderd -->|"provisioner integration"| Provisioner["provisionerdserver"]
  Coderd -->|"AI Bridge integration"| Bridge["coderd/aibridge"]
  Bridge -->|"upstream provider path; implementation not shown"| Provider["AI provider"]
```

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:45-52](), [coderd/coderd.go:61-65](), [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115]()

---

## 3. Go server (`coderd`)

### Control-plane composition

`coderd/coderd.go` imports the packages that define the visible subsystem boundaries: `agentapi`, `aibridge`, `aibridgedserver`, `database`, `dbauthz`, `httpapi`, `httpmw`, `provisionerdserver`, `chatd`, `chatloop`, `chatprovider`, `site`, and `tailnet`. The server’s `Options` struct begins with access URL, workspace-app hostname, logger, database, and pubsub fields. [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173]()

The supplied excerpt does not include the server constructor or route-registration body. Accordingly, the component map identifies package integrations rather than asserting specific startup order or handler call chains.

Sources: [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173]()

### Persistence and authorization wrappers

`dbauthz.New` accepts a `database.Store`, `rbac.Authorizer`, logger, and access-control store pointer. It avoids wrapping a store twice when the wrapper name is already present. Its `querier` wrapper expects an authorization subject in the context for most methods; `authorizeContext` retrieves the actor and calls the RBAC authorizer. [coderd/database/dbauthz/dbauthz.go:106-149]()

The generated `dbmetrics.NewQueryMetrics` similarly avoids double wrapping. It registers query latency histograms and query counters, then returns a `queryMetricsStore` around the supplied store. The shown wrapper records route, method, and query labels for operations such as `Ping`.

Generated `sqlcQuerier` declares typed database operations, including `AcquireProvisionerJob`, `ActivityBumpWorkspace`, and AI Bridge session queries. The generated implementation of `GetAIGatewayKeyByHashedSecret` performs an exact query against `ai_gateway_keys`. [coderd/database/querier.go:14-54](), [coderd/database/querier.go:87-106](), [coderd/database/queries.sql.go:140-160]()

Sources: [coderd/database/dbauthz/dbauthz.go:106-149](), [coderd/database/querier.go:14-54](), [coderd/database/queries.sql.go:140-160]()

---

## 4. CLI (`coder`)

The supplied file list includes `cli/server.go` and `cli/agent.go`, but does not include their contents. The excerpt of `coderd/coderd.go` imports the `serpent` package, but does not show CLI command definitions or how those files call the server. This page therefore treats the CLI as a repository component without specifying command behavior or transport details. [coderd/coderd.go:120-122]()

Sources: [coderd/coderd.go:120-122]()

---

## 5. Workspace agent

The server imports `coderd/agentapi` and `agent/proto`, indicating explicit agent-facing integration points in the control-plane package. The supplied API schema excerpt includes `agentsdk.AuthenticateResponse`, whose `session_token` field is part of the generated reference schema. [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]()

The excerpts establish client-side paths for agent metadata and container watches, but do not show the corresponding server handlers.

Sources: [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]()

---

## 6. React frontend (`site/`)

`site/src/api/typesGenerated.ts` contains generated TypeScript definitions corresponding to SDK types. The excerpt includes `AIBridgeConfig`, `AIBridgeSession`, and related session/action models, making those structures available to frontend code. [site/src/api/typesGenerated.ts:1-3](), [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155]()

Sources: [site/src/api/typesGenerated.ts:1-3](), [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155]()

---

## 7. AI Gateway (`aibridge`)

The server imports both `coderd/aibridge` and `coderd/aibridgedserver`. The generated frontend types describe AI Bridge deployment configuration, including enablement, concurrency and rate limits, BYOK allowance, budget settings, circuit-breaker settings, and content-recording controls. [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:40-87]()

The generated session types represent session identity, initiator, providers, models, timestamps, thread count, token usage, and optional network-call summaries. `AIBridgeAgenticAction` represents an interception’s model, attribution, token usage, thinking blocks, and tool calls. [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:133-166]()

The database query excerpt shows AI Gateway key persistence and authentication lookup: `InsertAIGatewayKey` writes a name, secret prefix, hashed secret, and timestamp; `GetAIGatewayKeyByHashedSecret` looks up the stored key by hash. [coderd/database/queries.sql.go:140-160](), [coderd/database/queries.sql.go:163-181]()

Sources: [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-166](), [coderd/database/queries.sql.go:140-181]()

---

## 8. Provisioners

`coderd` imports `provisionerdserver` and `provisionersdk`. The generated database interface includes `AcquireProvisionerJob`, with a comment specifying that acquisition selects an eligible job matching provisioner types and uses `SKIP LOCKED` to avoid multiple provisioners acquiring the same job. [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115](), [coderd/database/querier.go:35-42]()

The SQL-backed `ActivityBumpWorkspace` operation updates a workspace build deadline subject to conditions including completed provisioner job state and a start transition. This demonstrates that workspace lifecycle data and provisioner job data are related in the database layer; the supplied excerpts do not show the full job execution protocol or Terraform implementation. [coderd/database/queries.sql.go:18-23](), [coderd/database/queries.sql.go:58-90](), [coderd/database/queries.sql.go:98-112]()

Sources: [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115](), [coderd/database/querier.go:35-42](), [coderd/database/queries.sql.go:18-23](), [coderd/database/queries.sql.go:58-90](), [coderd/database/queries.sql.go:98-112]()

---

## 9. Request flow and process interaction diagram

**Title: API, agent, provisioner, and AI Bridge boundaries**

```mermaid
flowchart TB
  subgraph Browser["Browser frontend"]
    Types["site/src/api/typesGenerated.ts"]
  end

  subgraph ControlPlane["Control plane"]
    Server["coderd"]
    AgentAPI["coderd/agentapi"]
    ChatD["coderd/x/chatd"]
    AIBridge["coderd/aibridge"]
    Store["database.Store"]
    Authz["dbauthz.querier"]
    SQLC["sqlcQuerier"]
  end

  Agent["agent.Agent"]
  Provisioner["provisionerdserver"]
  Postgres["Postgres"]
  Provider["AI provider"]

  Server --> Store
  Store --> Authz
  Authz --> SQLC
  SQLC --> Postgres
  Server --> Provisioner
  Server --> AIBridge
  AIBridge --> Provider
  Types -. "generated API models" .- Server
```

Sources: [site/src/api/typesGenerated.ts:1-3](), [coderd/coderd.go:45-52](), [coderd/coderd.go:61-65](), [coderd/coderd.go:83-86](), [coderd/coderd.go:105-108](), [coderd/database/dbauthz/dbauthz.go:106-132]()

---

## 10. Natural language to code entity mapping: control plane and storage

The diagram links the conceptual persistence and authorization path to named types and functions. `database.Store` is the interface wrapped by `dbauthz.New`; the generated query layer contains typed SQL operations. The available excerpts do not establish the precise construction order of these wrappers in the running server. [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/querier.go:14-42]()

**Title: Store, authorization, and generated query entities**

```mermaid
flowchart LR
  Server["coderd.Options.Database"]
  Store["database.Store"]
  AuthzNew["dbauthz.New"]
  AuthzType["dbauthz.querier"]
  Queries["sqlcQuerier"]
  SQLMethod["AcquireProvisionerJob"]
  DB["Postgres"]

  Server --> Store
  Store --> AuthzNew --> AuthzType
  AuthzType --> Queries
  Queries --> SQLMethod --> DB
```

Sources: [coderd/coderd.go:159-173](), [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/querier.go:14-42]()

---

## 11. Natural language to code entity mapping: API routes and UI clients

This mapping pairs frontend route names and paths with generated API structures and backend package names. The supplied content shows frontend route construction and server imports, but not the corresponding route-registration or handler definitions; arrows to those backend packages indicate architectural association rather than a verified call-site chain. [coderd/coderd.go:45-52](), [coderd/coderd.go:105-108]()

**Title: Frontend API names and server subsystem entities**

```mermaid
flowchart LR
  GeneratedTypes["site/src/api/typesGenerated.ts"]
  Server["coderd"]
  AgentAPI["coderd/agentapi"]
  ChatRuntime["coderd/x/chatd"]
  BridgeTypes["AIBridgeSession"]
  BridgeConfig["AIBridgeConfig"]

  GeneratedTypes --> BridgeTypes
  GeneratedTypes --> BridgeConfig
  Server -->|"imports"| AgentAPI
  Server -->|"imports"| ChatRuntime
```

Sources: [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155](), [coderd/coderd.go:45-50](), [coderd/coderd.go:105-108]()

---

## 12. Detailed component responsibilities and interactions

### Database layer

The generated `sqlcQuerier` interface declares typed methods, including provisioner-job acquisition and workspace activity updates. The generated `queries.sql.go` excerpt contains SQL and Go wrappers for workspace deadline updates and AI Gateway key operations. [coderd/database/querier.go:14-54](), [coderd/database/queries.sql.go:18-23](), [coderd/database/queries.sql.go:98-112](), [coderd/database/queries.sql.go:140-181]()

`dbauthz.New` wraps a `database.Store` with an authorization-aware `querier`. [coderd/database/dbauthz/dbauthz.go:106-132]()

Sources: [coderd/database/querier.go:14-54](), [coderd/database/queries.sql.go:18-23](), [coderd/database/queries.sql.go:98-112](), [coderd/database/queries.sql.go:140-181](), [coderd/database/dbauthz/dbauthz.go:106-132]()

### Authorization

`dbauthz.querier.authorizeContext` reads an actor from context and calls `rbac.Authorizer.Authorize` with the requested action and object. If the actor is missing, it returns `ErrNoActor`. `NotAuthorizedError` implements an unauthorized-error interface; its comment documents that HTTP layers map authorization denials to 404 responses. [coderd/database/dbauthz/dbauthz.go:34-64](), [coderd/database/dbauthz/dbauthz.go:106-149]()

For authorization by agent ID, `authorizeWorkspaceByAgentID` first attempts to use a workspace RBAC object from context; if that path fails, it fetches the workspace by agent ID and authorizes against the fetched workspace. [coderd/database/dbauthz/dbauthz.go:152-175]()

Sources: [coderd/database/dbauthz/dbauthz.go:34-64](), [coderd/database/dbauthz/dbauthz.go:106-149](), [coderd/database/dbauthz/dbauthz.go:152-175]()

### Provisioners

The database interface declares `AcquireProvisionerJob`, documenting that it acquires an eligible job for matching provisioner types and avoids duplicate acquisition through `SKIP LOCKED`. The server package imports `provisionerdserver` and `provisionersdk`. [coderd/database/querier.go:35-42](), [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115]()

Sources: [coderd/database/querier.go:35-42](), [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115]()

### Workspace agent

The server package imports `coderd/agentapi`, metadata batching, and `agent/proto`. The API reference includes agent SDK schemas. The supplied excerpts do not include the agent process implementation or server handler bodies. [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]()

Sources: [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]()

### AI Bridge

The server imports `coderd/aibridge` and `coderd/aibridgedserver`. Generated frontend types expose configuration fields for budgets, rate limits, circuit breakers, BYOK, and content recording, as well as session and interception data. The generated database queries show AI Gateway key storage and hashed-secret lookup. [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:13-30](), [coderd/database/queries.sql.go:140-181]()

Sources: [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:40-87](), [coderd/database/queries.sql.go:140-181]()

---

## 13. Component-to-code mapping

| System concept | Code entities supported by the excerpts | Boundary or data path |
|---|---|---|
| Go server | `coderd`, `Options` | Imports the server subsystems and holds configuration fields. [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173]() |
| CLI | `cli/server.go`, `cli/agent.go` | Files are listed, but contents are not supplied; behavior is not described here. |
| Workspace agent integration | `agentapi`, `agent/proto`, `agentsdk.AuthenticateResponse` | Server imports agent packages; generated schema includes an agent authentication response. [coderd/coderd.go:45-50](), [docs/reference/api/schemas.md:26-38]() |
| AI Bridge | `coderd/aibridge`, `coderd/aibridgedserver`, `AIBridgeConfig`, `AIBridgeSession` | Server imports Bridge packages; generated types expose configuration and session data. [coderd/coderd.go:49-52](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155]() |
| Provisioners | `provisionerdserver`, `provisionersdk`, `AcquireProvisionerJob` | Server imports provisioner packages; database interface exposes job acquisition. [coderd/coderd.go:83-86](), [coderd/coderd.go:114-115](), [coderd/database/querier.go:35-42]() |
| Persistence authorization | `database.Store`, `dbauthz.New`, `dbauthz.querier` | Store wrapper obtains an actor and authorizes actions against RBAC objects. [coderd/database/dbauthz/dbauthz.go:106-149]() |
| SQL access | `sqlcQuerier`, `ActivityBumpWorkspace`, AI Gateway key queries | Typed generated methods execute database operations. [coderd/database/querier.go:14-54](), [coderd/database/queries.sql.go:98-112](), [coderd/database/queries.sql.go:140-181]() |

Sources: [coderd/coderd.go:45-120](), [coderd/coderd.go:159-173](), [docs/reference/api/schemas.md:26-38](), [site/src/api/typesGenerated.ts:40-87](), [site/src/api/typesGenerated.ts:133-155](), [coderd/database/dbauthz/dbauthz.go:106-149](), [coderd/database/querier.go:14-54]()

---

## Conclusion

The supplied code shows `coderd` as the control-plane integration point, with imports for the database, agent API, provisioner, AI Bridge, chat runtime, frontend site package, and networking components. Database access is represented by generated typed queries and store wrappers for authorization. [coderd/coderd.go:45-120](), [coderd/database/dbauthz/dbauthz.go:106-149](), [coderd/database/querier.go:14-42]()

The excerpts do not include enough implementation to document CLI command behavior, agent lifecycle internals, server route registration, or the provisioner execution protocol. Those details should be traced in the corresponding source files before adding claims about their internal call sequences.

Sources: [coderd/coderd.go:45-120](), [coderd/database/dbauthz/dbauthz.go:106-149](), [coderd/database/querier.go:14-42]()

---

# Page: coderd Control Plane

# coderd Control Plane

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



## Purpose and scope

`coderd` is the service started by `coder server`: its API connects workspaces, provisioners, and users, stores its state in Postgres, and is the only service in the documented architecture that communicates with Postgres [coderd/apidoc/swagger.json:1-5](). The `coderd` package imports the database, HTTP middleware, RBAC, provisioning, agent API, AI, telemetry, and notification packages, making it the integration point for these server-side subsystems [coderd/coderd.go:47-116]().

This page maps those responsibilities at a high level. Follow the child pages for implementation details.

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:47-116]()

---

## Core API server: routing and middleware

The control plane exposes an HTTP API documented in Swagger, with routes representing API operations and schemas [coderd/apidoc/swagger.json:18-51](). The `coderd` package imports `httpmw` and the shared HTTP middleware package, alongside the API and server subsystems [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](). Its Swagger UI is configured to use `/swagger/doc.json` and send credentials through an authorization header rather than cookies [coderd/coderd.go:124-155]().

The generated API reference and SDK-facing types form part of the boundary between the server and its clients [coderd/apidoc/swagger.json:1-18](), [docs/reference/api/schemas.md:1-8](), [site/src/api/typesGenerated.ts:1-13](). For details, see [HTTP API & SDK Surface](#2.1).

Sources: [coderd/apidoc/swagger.json:1-51](), [coderd/coderd.go:73-76](), [coderd/coderd.go:110-155](), [docs/reference/api/schemas.md:1-8](), [site/src/api/typesGenerated.ts:1-13]()

---

## Persistence: database layer

The database package provides the server’s persistence interface, with generated `sqlc` query code and a generated `sqlcQuerier` interface [coderd/database/queries.sql.go:1-16](), [coderd/database/querier.go:1-14](). The query surface includes operations used by multiple subsystems, such as provisioner job acquisition, notification message acquisition, workspace activity updates, and AI Bridge reporting [coderd/database/querier.go:23-54](), [coderd/database/querier.go:85-107]().

Database wrappers add cross-cutting behavior around the store: `dbauthz` applies authorization checks, while `dbmetrics.NewQueryMetrics` instruments database calls [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](). For details, see [Database Layer](#2.2).

Sources: [coderd/database/queries.sql.go:1-16](), [coderd/database/querier.go:1-14](), [coderd/database/querier.go:23-54](), [coderd/database/querier.go:85-107](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]()

---

## Authentication, RBAC and authorization

The API surface includes session-token-protected operations, and the database schema defines API key scopes for resources and actions including workspaces, templates, users, and audit logs [coderd/apidoc/swagger.json:130-155](), [coderd/database/dbauthz/dbauthz_test.go:193-195](). The `dbauthz` store wrapper expects an authorization actor in the request context and calls the configured RBAC authorizer before permitting an action on an object [coderd/database/dbauthz/dbauthz.go:106-150]().

The API documentation also includes OAuth authorization-server metadata endpoints [coderd/apidoc/swagger.json:18-50](). For details, see [Authentication, RBAC and Authorization](#2.3).

Sources: [coderd/apidoc/swagger.json:18-50](), [coderd/apidoc/swagger.json:130-155](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbauthz/dbauthz_test.go:193-195]()

---

## Observability: telemetry, metrics, and notifications

The database metrics wrapper records query latency and counts, labeling counts with the HTTP route, method, and query name [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:76-90](). The database interface also exposes operations for notification message acquisition and AI Bridge telemetry summaries, connecting persistence-backed work to the broader observability and notification subsystems [coderd/database/querier.go:23-34](), [coderd/database/querier.go:85-90]().

The server imports Prometheus metrics, telemetry, metrics-cache, and notifications packages as part of its subsystem wiring [coderd/coderd.go:26-32](), [coderd/coderd.go:78-95](). For details, see [Observability: Telemetry, Metrics, Notifications](#2.4).

Sources: [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:76-90](), [coderd/database/querier.go:23-34](), [coderd/database/querier.go:85-90](), [coderd/coderd.go:26-32](), [coderd/coderd.go:78-95]()

---

## Subsystems and extensibility

`coderd` imports packages for workspace provisioning, agent APIs, AI Bridge, chat runtime, tailnet, notifications, telemetry, and OAuth2 provider functionality [coderd/coderd.go:47-60](), [coderd/coderd.go:76-110](). These packages share the control plane’s database-backed state and API boundary; the generated database interface, for example, includes operations spanning provisioner jobs, workspace activity, chats, and AI Bridge telemetry [coderd/database/querier.go:35-54](), [coderd/database/querier.go:85-107]().

For details on workspace and provisioning flows, see [Workspaces, Templates and Provisioning](#3). For the agent, chat, AI Gateway, and enterprise architecture, see [Workspace Agent](#4), [Coder Agents (AI Chat Backend)](#5), [AI Gateway (aibridge)](#6), and [Enterprise and Licensing](#9).

Sources: [coderd/coderd.go:47-60](), [coderd/coderd.go:76-110](), [coderd/database/querier.go:35-54](), [coderd/database/querier.go:85-107]()

---

## Diagram: HTTP requests and database authorization

This diagram maps system responsibilities to the packages and types that implement them [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/querier.go:1-14]().

```mermaid
graph TD
  Client["codersdk / API client"] --> Router["coderd HTTP API"]
  Router --> Middleware["httpmw"]
  Middleware --> Handler["coderd handlers and subsystems"]
  Handler --> AuthzStore["dbauthz.querier"]
  AuthzStore --> Authorizer["rbac.Authorizer"]
  AuthzStore --> Store["database.Store"]
  Store --> Queries["sqlcQuerier / generated queries"]
  Queries --> Postgres["Postgres"]
```

Sources: [coderd/coderd.go:73-76](), [coderd/coderd.go:110-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/querier.go:1-14](), [coderd/apidoc/swagger.json:1-5]()

---

## Diagram: database store wrappers and metrics

The `dbauthz` wrapper delegates to a `database.Store`, while `dbmetrics.NewQueryMetrics` wraps a store to instrument query calls [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/dbmetrics/querymetrics.go:32-60]().

```mermaid
graph TD
  Caller["coderd handler or subsystem"] --> Authz["dbauthz.querier"]
  Authz --> Store["database.Store"]
  Store --> Queries["sqlcQuerier"]
  Queries --> Postgres["Postgres"]
  Authz -.-> RBAC["rbac.Authorizer"]
  Metrics["dbmetrics.NewQueryMetrics"] -.-> Store
  Metrics --> QueryMetrics["queryLatencies / queryCounts"]
```

Sources: [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/querier.go:1-14]()

---

## System overview

| Area | Role in the control plane | Details |
|---|---|---|
| HTTP API and SDK | API routes, middleware, SDK surface, and generated API reference [coderd/coderd.go:73-76](), [coderd/apidoc/swagger.json:1-18]() | See [HTTP API & SDK Surface](#2.1) |
| Database | Postgres-backed store, generated queries, authorization and metrics wrappers [coderd/apidoc/swagger.json:1-5](), [coderd/database/dbauthz/dbauthz.go:106-132](), [coderd/database/dbmetrics/querymetrics.go:32-60]() | See [Database Layer](#2.2) |
| Authentication and RBAC | API key scopes and context-based authorization checks [coderd/database/dbauthz/dbauthz_test.go:193-195](), [coderd/database/dbauthz/dbauthz.go:138-150]() | See [Authentication, RBAC and Authorization](#2.3) |
| Observability and notifications | Metrics, telemetry, and notification-related server components [coderd/coderd.go:78-95](), [coderd/database/querier.go:23-34]() | See [Observability: Telemetry, Metrics, Notifications](#2.4) |
| Workspaces and provisioning | Server imports for `provisionerdserver`, `wsbuilder`, and workspace orchestration [coderd/coderd.go:83-103]() | See [Workspaces, Templates and Provisioning](#3) |
| Workspace agent | Server imports for `agentapi` [coderd/coderd.go:47-49]() | See [Workspace Agent](#4) |
| AI chat runtime | Server imports for `chatd`, `chatloop`, and `chatprovider` [coderd/coderd.go:105-108]() | See [Coder Agents (AI Chat Backend)](#5) |
| AI Gateway | Server imports for `aibridge` and `aibridgedserver` [coderd/coderd.go:49-52]() | See [AI Gateway (aibridge)](#6) |
| Enterprise | Enterprise-specific API documentation and server wiring are covered in the enterprise section [coderd/apidoc/swagger.json:18-50]() | See [Enterprise and Licensing](#9) |

Sources: [coderd/coderd.go:47-52](), [coderd/coderd.go:73-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/querier.go:23-34](), [coderd/database/dbauthz/dbauthz_test.go:193-195](), [coderd/apidoc/swagger.json:1-18]()

---

## Summary

`coderd` is the API service that connects users, workspaces, and provisioners while owning the Postgres connection in the documented architecture [coderd/apidoc/swagger.json:1-5](). Its package imports show how the HTTP API is integrated with middleware, database access, RBAC, provisioning, workspace agents, AI services, telemetry, and notifications [coderd/coderd.go:47-116](). Authorization and metrics can be applied at the database-store boundary through `dbauthz` and `dbmetrics` [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]().

For subsystem details, see [HTTP API & SDK Surface](#2.1), [Database Layer](#2.2), [Authentication, RBAC and Authorization](#2.3), and [Observability: Telemetry, Metrics, Notifications](#2.4).

Sources: [coderd/apidoc/swagger.json:1-5](), [coderd/coderd.go:47-116](), [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60]()

---

# Page: HTTP API & SDK Surface

# HTTP API & SDK Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.down.sql](coderd/database/migrations/000369_nullable_conn_log_ip.down.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.up.sql](coderd/database/migrations/000369_nullable_conn_log_ip.up.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [coderd/database/queries/users.sql](coderd/database/queries/users.sql)
- [coderd/httpapi/websocket.go](coderd/httpapi/websocket.go)
- [coderd/httpapi/websocket_internal_test.go](coderd/httpapi/websocket_internal_test.go)
- [coderd/httpmw/loggermw/logger.go](coderd/httpmw/loggermw/logger.go)
- [coderd/httpmw/loggermw/logger_full.go](coderd/httpmw/loggermw/logger_full.go)
- [coderd/httpmw/loggermw/logger_internal_test.go](coderd/httpmw/loggermw/logger_internal_test.go)
- [coderd/httpmw/loggermw/logger_slim.go](coderd/httpmw/loggermw/logger_slim.go)
- [coderd/tailnet.go](coderd/tailnet.go)
- [coderd/tailnet_internal_test.go](coderd/tailnet_internal_test.go)
- [coderd/tailnet_test.go](coderd/tailnet_test.go)
- [coderd/userauth.go](coderd/userauth.go)
- [coderd/userauth_test.go](coderd/userauth_test.go)
- [coderd/users.go](coderd/users.go)
- [coderd/users_test.go](coderd/users_test.go)
- [coderd/workspaceagents_internal_test.go](coderd/workspaceagents_internal_test.go)
- [coderd/workspaceapps/proxy.go](coderd/workspaceapps/proxy.go)
- [coderd/workspaceapps/proxy_internal_test.go](coderd/workspaceapps/proxy_internal_test.go)
- [coderd/workspaceapps/proxy_test.go](coderd/workspaceapps/proxy_test.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [codersdk/users.go](codersdk/users.go)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [docs/reference/api/users.md](docs/reference/api/users.md)
- [enterprise/audit/backends/slog_test.go](enterprise/audit/backends/slog_test.go)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [enterprise/coderd/coderdenttest/proxytest.go](enterprise/coderd/coderdenttest/proxytest.go)
- [enterprise/coderd/workspaceproxy.go](enterprise/coderd/workspaceproxy.go)
- [enterprise/coderd/workspaceproxy_test.go](enterprise/coderd/workspaceproxy_test.go)
- [enterprise/replicasync/replicasync.go](enterprise/replicasync/replicasync.go)
- [enterprise/replicasync/replicasync_test.go](enterprise/replicasync/replicasync_test.go)
- [enterprise/wsproxy/tokenprovider.go](enterprise/wsproxy/tokenprovider.go)
- [enterprise/wsproxy/wsproxy.go](enterprise/wsproxy/wsproxy.go)
- [enterprise/wsproxy/wsproxy_test.go](enterprise/wsproxy/wsproxy_test.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk.go](enterprise/wsproxy/wsproxysdk/wsproxysdk.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go](enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go)
- [httpmw/recover.go](httpmw/recover.go)
- [httpmw/recover_test.go](httpmw/recover_test.go)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)
- [testutil/fake_sink.go](testutil/fake_sink.go)
- [testutil/fake_sink_test.go](testutil/fake_sink_test.go)

</details>



## Purpose and scope

Section 2.1 describes the `coderd` HTTP API and its related client and documentation surfaces: the server’s router and Swagger UI wiring, the `httpmw` package’s role in request context and metrics, the `dbauthz` database authorization wrapper, generated SDK-facing types, and the generated API reference under `docs/reference/api`. The supplied source excerpts show the server’s dependencies and Swagger setup, but not the full route-registration block or individual `httpmw` middleware implementations; those details are therefore not inferred here. [coderd/coderd.go:26-33](), [coderd/coderd.go:73-75](), [coderd/coderd.go:124-155]()

Sources: [coderd/coderd.go]()

---

## 1. HTTP API and server wiring

`coderd` is described in the Swagger specification as the service started by `coder server`: it connects workspaces, provisioners, and users, stores state in Postgres, and is the only service that communicates with Postgres. [coderd/apidoc/swagger.json:1-18]()

The server package imports `chi` and its middleware package, alongside the `httpmw` package and API-domain packages such as `agentapi`, `aibridge`, `oauth2provider`, `provisionerdserver`, and `wsbuilder`. This identifies `coderd/coderd.go` as a central composition point for HTTP server concerns and control-plane subsystems. The provided excerpt does not include the router construction or endpoint registration statements, so it does not establish a complete route map. [coderd/coderd.go:26-33](), [coderd/coderd.go:44-117]()

The package initializes a shared Swagger UI handler in `init()`. It points the UI at `/swagger/doc.json`, installs the embedded `swaggerRequestInterceptor`, and disables credentials. The accompanying comment explains that the UI’s authorization header is intended to avoid ambiguity with same-origin cookie authentication and associated CSRF behavior. A single global handler is used because the Swagger handler has an identified data race when multiple `coderd` instances are created in tests. [coderd/coderd.go:124-155]()

**Natural-language request path mapped to code entities**

Title: "`coderd` HTTP and API documentation entry points"

```mermaid
flowchart LR
  subgraph "Natural language"
    Client["HTTP client or API consumer"]
    Operator["Operator or developer using Swagger UI"]
  end
  subgraph "Code entities"
    Server["coderd/coderd.go"]
    Chi["chi and chi middleware imports"]
    HTTPMW["coderd/httpmw"]
    Swagger["globalHTTPSwaggerHandler"]
    DocJSON["/swagger/doc.json"]
    Spec["coderd/apidoc/swagger.json"]
  end
  Client --> Server
  Server --> Chi
  Server --> HTTPMW
  Operator --> Swagger
  Swagger --> DocJSON
  DocJSON --> Spec
```

Sources: [coderd/coderd.go:26-33](), [coderd/coderd.go:73-75](), [coderd/coderd.go:124-155](), [coderd/apidoc/swagger.json:1-18]()

---

## 2. Request context, authorization, and database metrics

The supplied `httpmw` evidence shows how request metadata is consumed by database metrics: `httpmw.ExtractHTTPRoute` and `httpmw.ExtractHTTPMethod` provide labels for query counters. The excerpts do not show the middleware that populates these values or the complete middleware chain, so route-context creation and ordering cannot be specified from this material. [coderd/database/dbmetrics/querymetrics.go:18-22](), [coderd/database/dbmetrics/querymetrics.go:34-60](), [coderd/database/dbmetrics/querymetrics.go:76-89]()

`dbauthz.New` wraps a `database.Store` in a `querier`, unless the store already advertises the `dbauthz.querier` wrapper. The wrapper expects an authorization actor in the context for protected methods. Its `authorizeContext` helper obtains that actor and calls `rbac.Authorizer.Authorize` against the target object’s RBAC representation. [coderd/database/dbauthz/dbauthz.go:30-47](), [coderd/database/dbauthz/dbauthz.go:106-150]()

Authorization denials are represented by `NotAuthorizedError`, which implements the unauthorized-error interface used by HTTP layers. Its documentation states that HTTP layers map these denials to 404 responses so that denial and missing-resource cases are indistinguishable. The wrapper distinguishes this from `sql.ErrNoRows`; callers that need to distinguish cases are directed to HTTP 404 handling rather than `errors.Is(err, sql.ErrNoRows)`. [coderd/database/dbauthz/dbauthz.go:34-76]()

`dbmetrics.NewQueryMetrics` wraps a `database.Store`, avoids duplicate wrapping, and registers a query-latency histogram plus a query-count counter. The counter is labeled by HTTP route, method, and query name; the shown `Ping` and `PGLocks` methods record duration and increment those labeled counters around calls to the underlying store. [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:72-89]()

| Concern | Code entity | Observable behavior |
|---|---|---|
| Request labels | `httpmw.ExtractHTTPRoute`, `httpmw.ExtractHTTPMethod` | Supply route and method labels to query counters. [coderd/database/dbmetrics/querymetrics.go:76-89]() |
| Database authorization | `dbauthz.querier`, `authorizeContext` | Requires an actor in context and invokes the RBAC authorizer for an object. [coderd/database/dbauthz/dbauthz.go:106-150]() |
| Denial semantics | `NotAuthorizedError` | Implements unauthorized classification; HTTP layers map it to 404. [coderd/database/dbauthz/dbauthz.go:34-76]() |
| Query instrumentation | `NewQueryMetrics`, `queryMetricsStore` | Registers latency and query-count metrics and wraps store calls. [coderd/database/dbmetrics/querymetrics.go:32-60]() |

**Natural-language request processing mapped to code entities**

Title: "Request context, authorization, and database instrumentation"

```mermaid
sequenceDiagram
  participant Request as "HTTP request"
  participant Context as "context.Context"
  participant Handler as "API handler"
  participant Authz as "dbauthz.querier"
  participant RBAC as "rbac.Authorizer"
  participant Metrics as "dbmetrics.queryMetricsStore"
  participant Store as "database.Store"

  Request->>Context: "route and method metadata"
  Context->>Handler: "request context"
  Handler->>Authz: "store operation"
  Authz->>RBAC: "authorizeContext"
  RBAC-->>Authz: "authorization result"
  Authz->>Metrics: "authorized store operation"
  Metrics->>Store: "underlying query"
  Store-->>Metrics: "result and error"
  Metrics-->>Handler: "result; record query metrics"
```

Sources: [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:72-89]()

---

## 3. `codersdk` and generated frontend types

`codersdk` is imported by `coderd`, and the Swagger specification references SDK types in response schemas, including `codersdk.OAuth2AuthorizationServerMetadata` and `codersdk.AIModelPrice`. These references make SDK types part of the documented API contract. [coderd/coderd.go:105-112](), [coderd/apidoc/swagger.json:20-50](), [coderd/apidoc/swagger.json:79-88]()

The generated frontend type file identifies its source model files in comments. For example, `AIBridgeAgenticAction` and `AIBridgeSession` are attributed to `codersdk/aibridge.go`, while `AIBridgeConfig` is attributed to `codersdk/deployment.go`. The generated TypeScript shapes include readonly fields, optional fields, and nested SDK types. [site/src/api/typesGenerated.ts:1-30](), [site/src/api/typesGenerated.ts:39-87](), [site/src/api/typesGenerated.ts:133-155]()

`AIBridgeSession` illustrates the contract shape: it includes identifiers and initiator data, provider and model lists, metadata, timestamps, thread count, token-usage summary, and optional network-call and prompt fields. `AIBridgeAgenticAction` carries interception identity, model, attribution, token usage, thinking blocks, and tool calls. [site/src/api/typesGenerated.ts:13-30](), [site/src/api/typesGenerated.ts:133-155]()

| Generated TypeScript type | Declared source | Contract highlights |
|---|---|---|
| `AIBridgeAgenticAction` | `codersdk/aibridge.go` | Interception ID, model, attribution, token usage, thinking, and tool calls. [site/src/api/typesGenerated.ts:13-30]() |
| `AIBridgeConfig` | `codersdk/deployment.go` | AI Bridge settings, including enablement, concurrency, budgets, circuit-breaker configuration, and content-recording configuration. [site/src/api/typesGenerated.ts:39-87]() |
| `AIBridgeSession` | `codersdk/aibridge.go` | Session identity, providers/models, metadata, timestamps, usage summary, and optional session fields. [site/src/api/typesGenerated.ts:133-155]() |

Sources: [coderd/coderd.go](), [coderd/apidoc/swagger.json](), [site/src/api/typesGenerated.ts]()

---

## 4. Swagger specification and interactive UI

The checked-in `coderd/apidoc/swagger.json` is a Swagger 2.0 document. Its metadata names the API “Coder API,” sets the base path to `/`, and describes `coderd` as the Postgres-owning service connecting workspaces, provisioners, and users. [coderd/apidoc/swagger.json:1-18]()

`coderd/apidoc/docs.go` is generated by `swaggo/swag` and contains a Go template for the Swagger document. The template includes API metadata and path definitions, while the checked-in Swagger JSON provides a concrete serialized specification. [coderd/apidoc/docs.go:1-26](), [coderd/apidoc/swagger.json:1-19]()

The specification documents endpoint paths, methods, operation IDs, parameters, response schemas, and security requirements. For example, the model-prices endpoint documents query parameters and an array response of `codersdk.AIModelPrice`; it also carries an `x-apidocgen.skip` extension. The experimental chat desktop endpoint documents a WebSocket upgrade response and describes its raw binary stream. [coderd/apidoc/swagger.json:52-98](), [coderd/apidoc/swagger.json:157-184]()

The interactive UI is configured in `coderd/coderd.go` to load `/swagger/doc.json`. The request interceptor is embedded from `swagger_request_interceptor.js`; the UI disables browser credentials and uses the authorization-header flow described in the server comments. [coderd/coderd.go:124-155]()

Sources: [coderd/apidoc/docs.go](), [coderd/apidoc/swagger.json](), [coderd/coderd.go]()

---

## 5. Generated API reference under `docs/reference/api`

The provided schema reference file is marked as generated by `make gen` and as generated content that should not be edited manually. It presents model schemas as JSON examples followed by property tables with names, types, required status, restrictions, and descriptions. [docs/reference/api/schemas.md:1-25]()

For example, `agentsdk.AWSInstanceIdentityToken` is documented with `agent_name`, `document`, and `signature`. The property table marks `document` and `signature` as required and describes `agent_name` as optional, including its behavior when multiple agents share an instance identity. [docs/reference/api/schemas.md:8-25]()

The Swagger specification and generated schema reference serve different representations: Swagger describes HTTP operations and their request/response schemas, while `schemas.md` gives a browsable model-oriented view. The supplied files establish that both artifacts exist and are generated, but do not include the generator implementation or enough build configuration to detail the complete generation command chain beyond the `make gen` marker in the schema file. [coderd/apidoc/swagger.json:1-19](), [docs/reference/api/schemas.md:1-6]()

| Artifact | Format and role | Generation evidence |
|---|---|---|
| `coderd/apidoc/swagger.json` | Swagger 2.0 paths, operations, security, and schema references. [coderd/apidoc/swagger.json:1-19]() | Checked-in Swagger document. |
| `coderd/apidoc/docs.go` | Go template for Swagger document metadata and paths. [coderd/apidoc/docs.go:1-26]() | Header identifies it as generated by `swaggo/swag`. |
| `docs/reference/api/schemas.md` | Markdown schema examples and property tables. [docs/reference/api/schemas.md:1-25]() | Header identifies `make gen` and generated content. |

Sources: [coderd/apidoc/swagger.json](), [coderd/apidoc/docs.go](), [docs/reference/api/schemas.md]()

---

## 6. End-to-end API surface map

The diagram links user-facing API and documentation concepts to the code entities visible in the supplied files. It deliberately does not enumerate route-registration functions because those statements were not included in the excerpts. [coderd/coderd.go:26-33](), [coderd/coderd.go:124-155](), [coderd/apidoc/swagger.json:1-19](), [site/src/api/typesGenerated.ts:1-30](), [docs/reference/api/schemas.md:1-6]()

Title: "API consumers, SDK types, and reference artifacts"

```mermaid
flowchart TB
  subgraph "Natural language"
    User["API consumer"]
    Frontend["Frontend using generated API types"]
    Integrator["Integrator reading API reference"]
    Operator["Operator opening Swagger UI"]
  end
  subgraph "Code entities"
    Coderd["coderd/coderd.go"]
    RouterDeps["chi and chi middleware"]
    MiddlewarePkg["coderd/httpmw"]
    SwaggerHandler["globalHTTPSwaggerHandler"]
    SwaggerJSON["coderd/apidoc/swagger.json"]
    SwaggerTemplate["coderd/apidoc/docs.go"]
    SDK["codersdk"]
    GeneratedTypes["site/src/api/typesGenerated.ts"]
    SchemaDocs["docs/reference/api/schemas.md"]
  end
  User --> Coderd
  Coderd --> RouterDeps
  Coderd --> MiddlewarePkg
  Operator --> SwaggerHandler
  SwaggerHandler --> SwaggerJSON
  SwaggerTemplate --> SwaggerJSON
  Frontend --> GeneratedTypes
  GeneratedTypes --> SDK
  Integrator --> SchemaDocs
  SDK --> SwaggerJSON
```

Sources: [coderd/coderd.go:26-33](), [coderd/coderd.go:73-75](), [coderd/coderd.go:124-155](), [coderd/apidoc/docs.go:1-26](), [coderd/apidoc/swagger.json:1-19](), [site/src/api/typesGenerated.ts:1-30](), [docs/reference/api/schemas.md:1-6]()

---

## 7. Implementation boundaries and navigation

For request routing and server wiring, start at `coderd/coderd.go`; the provided excerpt establishes its `chi` and `httpmw` dependencies and the Swagger UI initialization, but not the complete endpoint registration code. [coderd/coderd.go:26-33](), [coderd/coderd.go:73-75](), [coderd/coderd.go:124-155]()

For authorization at the persistence boundary, inspect `dbauthz.New`, `querier`, and `authorizeContext`. For query metrics labeled by HTTP route and method, inspect `NewQueryMetrics` and the generated wrapper methods in `querymetrics.go`. [coderd/database/dbauthz/dbauthz.go:106-150](), [coderd/database/dbmetrics/querymetrics.go:32-60](), [coderd/database/dbmetrics/querymetrics.go:72-89]()

For the API contract, inspect `coderd/apidoc/swagger.json` and its generated template in `coderd/apidoc/docs.go`; for frontend-facing generated shapes, inspect `site/src/api/typesGenerated.ts`; for model-oriented reference output, inspect `docs/reference/api/schemas.md`. [coderd/apidoc/swagger.json:1-19](), [coderd/apidoc/docs.go:1-26](), [site/src/api/typesGenerated.ts:1-30](), [docs/reference/api/schemas.md:1-25]()

Sources: [coderd/coderd.go](), [coderd/database/dbauthz/dbauthz.go](), [coderd/database/dbmetrics/querymetrics.go](), [coderd/apidoc/swagger.json](), [coderd/apidoc/docs.go](), [site/src/api/typesGenerated.ts](), [docs/reference/api/schemas.md]()

---

# Page: Database Layer

# Database Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/db2sdk/db2sdk.go](coderd/database/db2sdk/db2sdk.go)
- [coderd/database/db2sdk/db2sdk_test.go](coderd/database/db2sdk/db2sdk_test.go)
- [coderd/database/dbpurge/dbpurge.go](coderd/database/dbpurge/dbpurge.go)
- [coderd/database/dbpurge/dbpurge_internal_test.go](coderd/database/dbpurge/dbpurge_internal_test.go)
- [coderd/database/dbpurge/dbpurge_test.go](coderd/database/dbpurge/dbpurge_test.go)
- [coderd/database/foreign_key_constraint.go](coderd/database/foreign_key_constraint.go)
- [coderd/database/modelqueries.go](coderd/database/modelqueries.go)
- [coderd/database/queries/apikeys.sql](coderd/database/queries/apikeys.sql)
- [coderd/database/queries/files.sql](coderd/database/queries/files.sql)
- [coderd/database/unique_constraint.go](coderd/database/unique_constraint.go)
- [coderd/searchquery/search.go](coderd/searchquery/search.go)
- [coderd/searchquery/search_test.go](coderd/searchquery/search_test.go)

</details>



The database layer provides `coderd` with a typed persistence interface over PostgreSQL. It combines generated queries and models with authorization, metrics, conversion, search, cleanup, and testing support. For cross-replica event propagation, see [Pubsub and Eventing](#2.2.1).

Sources: `coderd/apidoc/swagger.json`

## sqlc-Generated Queries and Models

`coderd/database/queries.sql.go` and `coderd/database/querier.go` are generated by `sqlc`; they expose typed query methods and parameters through the database package. The query surface spans application areas including workspace lifecycle and AI Gateway keys. The schema snapshot `coderd/database/dump.sql` is also generated, and the database package’s model types are used by the query interface.

The `sqlc.yaml` configuration file specifies how `sqlc` generates Go code from SQL schemas and queries. It defines package names, output directories, and overrides for Go types to handle custom database types like `APIKeyScopes` or `StringMap`. It also includes rules for database analysis and linting.

Sources: `coderd/database/queries.sql.go`, `coderd/database/querier.go`, `coderd/database/dump.sql`, `coderd/database/sqlc.yaml`

## Database Migrations and Schema Management

Schema changes and generated schema artifacts are part of the database layer’s code-generation workflow. The supplied schema snapshot identifies itself as generated by `make coderd/database/generate`; for migration authoring and execution details, consult the migration tooling and migration files in the repository.

The `database` package also defines `UniqueConstraint`, `ForeignKeyConstraint`, and `CheckConstraint` types, which are generated from the database schema and represent named constraints on tables. These types provide a programmatic way to refer to and manage database constraints.

Sources: `coderd/database/dump.sql`, `coderd/database/unique_constraint.go`, `coderd/database/foreign_key_constraint.go`, `coderd/database/check_constraint.go`

## Authorization Wrapper: `dbauthz`

`dbauthz.New` wraps a `database.Store` with an RBAC authorizer, avoiding a second wrapper when one is already present. The wrapper expects an authorization actor in the context for protected operations, and converts authorization denials into a dedicated error type. This puts database-level authorization alongside API-layer authorization rather than relying on callers to enforce every resource check independently.

The `database/modelqueries.go` file demonstrates how authorization filters are inserted into SQL queries. For example, `GetAuthorizedChatModelConfigs` and `GetAuthorizedTemplates` compile an `rbac.PreparedAuthorized` filter into SQL and insert it into the base query string. This ensures that only authorized records are returned.

Sources: `coderd/database/dbauthz/dbauthz.go`, `coderd/database/modelqueries.go`

## Metrics Instrumentation via `dbmetrics`

`dbmetrics.NewQueryMetrics` wraps a `database.Store` and registers query latency histograms and query counters with Prometheus. Query counts include HTTP route, method, and query name labels; wrapper detection prevents duplicate instrumentation.

Sources: `coderd/database/dbmetrics/querymetrics.go`

## Mocking, Data Generation, and Test Utilities

The database package has generated GoMock support through `dbmock`, and database tests use `dbgen` and `dbtestutil` alongside the mock package. These tools support testing database-backed code at different levels, from mocked store calls to database test setup.

Sources: `coderd/database/dbmock/dbmock.go`, `coderd/database/dbauthz/dbauthz_test.go`

## Conversion Helpers: `db2sdk`

`db2sdk` is the conversion boundary between database-layer types and SDK-facing types. It is one of the components used to keep database representations distinct from API representations. Functions like `AIProvider` convert database rows and API keys into `codersdk.AIProvider` objects, masking sensitive information. Similarly, `ExternalAuths` and `ExternalAuth` convert database `ExternalAuthLink` records into their SDK counterparts.

Sources: `coderd/database/db2sdk/db2sdk.go`

## Search Queries and `dbpurge`

Search-query parsing and database cleanup are separate supporting subsystems: `coderd/searchquery` handles search-related query work, while `coderd/database/dbpurge` handles purge tasks. The generated querier includes database operations used by cleanup workflows, such as `AutoArchiveInactiveChats`, which is documented as used by `dbpurge`.

The `coderd/searchquery` package provides functions like `AuditLogs` and `ConnectionLogs` to parse search queries from HTTP request parameters and convert them into database query parameters. These functions handle various filters, including UUIDs, strings, dates, and enums, and perform validation.

The `coderd/database/dbpurge` package implements a periodic cleanup mechanism for old database entries. It defines constants for retention periods and batch sizes for various record types, such as API keys, audit logs, connection logs, and chat data. The `New` function initializes a purger that runs `purgeTick` at a defined interval, logging errors and recording metrics for successful and failed iterations.

Sources: `coderd/database/querier.go`, `coderd/searchquery/search.go`, `coderd/database/dbpurge/dbpurge.go`, `coderd/database/dbpurge/dbpurge_test.go:67-152`

## Database Layer: Natural-Language Concepts to Code Entities

This map connects database responsibilities to the package and symbol names used in the codebase. The generated query interface, authorization wrapper, metrics wrapper, and API server’s database dependency form the main integration path.

Title: "DatabaseResponsibilitiesToCode"
```mermaid
flowchart LR
  NL["Application persistence"]
  API["coderd.Options.Database"]
  Store["database.Store"]
  SQLC["sqlcQuerier"]
  Queries["queries.sql.go"]
  Models["database models"]
  Authz["dbauthz.New"]
  Metrics["dbmetrics.NewQueryMetrics"]
  SDK["db2sdk"]
  Search["coderd/searchquery"]
  Purge["coderd/database/dbpurge"]

  NL --> API
  API --> Store
  Store --> SQLC
  SQLC --> Queries
  SQLC --> Models
  Store --> Authz
  Store --> Metrics
  Models --> SDK
  Queries --> Search
  Queries --> Purge
```
Sources: `coderd/coderd.go`, `coderd/database/querier.go`, `coderd/database/queries.sql.go`, `coderd/database/dbauthz/dbauthz.go`, `coderd/database/dbmetrics/querymetrics.go`

## Query Instrumentation and Authorization: Code Entity Flow

This diagram names the store wrappers and query interface to show how the database concerns fit together. `dbauthz.New` and `dbmetrics.NewQueryMetrics` each wrap a `database.Store`; the generated `sqlcQuerier` defines the query-method surface. The diagram is a conceptual relationship, not a claim about wrapper construction order.

Title: "StoreWrappersAndGeneratedQueries"
```mermaid
flowchart TB
  NL["Authorized and observable database access"]
  Store["database.Store"]
  Auth["dbauthz.New"]
  Metrics["dbmetrics.NewQueryMetrics"]
  Interface["sqlcQuerier"]
  SQL["queries.sql.go"]
  PostgreSQL["PostgreSQL"]

  NL --> Store
  Store --> Auth
  Store --> Metrics
  Auth --> Interface
  Metrics --> Interface
  Interface --> SQL
  SQL --> PostgreSQL
```
Sources: `coderd/database/dbauthz/dbauthz.go`, `coderd/database/dbmetrics/querymetrics.go`, `coderd/database/querier.go`, `coderd/database/queries.sql.go`

## Summary of Key Sub-Topics and Child Pages

The database layer brings together generated persistence APIs, authorization and metrics wrappers, and supporting conversion, search, cleanup, and test utilities. Cross-replica event propagation is related to this layer but covered separately; for details, see [Pubsub and Eventing](#2.2.1).

Sources: `coderd/database/querier.go`, `coderd/database/dbauthz/dbauthz.go`, `coderd/database/dbmetrics/querymetrics.go`, `coderd/coderd.go`

---

# Page: Pubsub and Eventing

# Pubsub and Eventing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/migrations/000369_nullable_conn_log_ip.down.sql](coderd/database/migrations/000369_nullable_conn_log_ip.down.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.up.sql](coderd/database/migrations/000369_nullable_conn_log_ip.up.sql)
- [coderd/database/modelqueries.go](coderd/database/modelqueries.go)
- [coderd/httpapi/websocket.go](coderd/httpapi/websocket.go)
- [coderd/httpapi/websocket_internal_test.go](coderd/httpapi/websocket_internal_test.go)
- [coderd/httpmw/loggermw/logger.go](coderd/httpmw/loggermw/logger.go)
- [coderd/httpmw/loggermw/logger_full.go](coderd/httpmw/loggermw/logger_full.go)
- [coderd/httpmw/loggermw/logger_internal_test.go](coderd/httpmw/loggermw/logger_internal_test.go)
- [coderd/httpmw/loggermw/logger_slim.go](coderd/httpmw/loggermw/logger_slim.go)
- [coderd/searchquery/search.go](coderd/searchquery/search.go)
- [coderd/searchquery/search_test.go](coderd/searchquery/search_test.go)
- [coderd/tailnet.go](coderd/tailnet.go)
- [coderd/tailnet_internal_test.go](coderd/tailnet_internal_test.go)
- [coderd/tailnet_test.go](coderd/tailnet_test.go)
- [coderd/workspaceagents_internal_test.go](coderd/workspaceagents_internal_test.go)
- [coderd/workspaceapps/proxy.go](coderd/workspaceapps/proxy.go)
- [coderd/workspaceapps/proxy_internal_test.go](coderd/workspaceapps/proxy_internal_test.go)
- [coderd/workspaceapps/proxy_test.go](coderd/workspaceapps/proxy_test.go)
- [enterprise/audit/backends/slog_test.go](enterprise/audit/backends/slog_test.go)
- [enterprise/coderd/coderdenttest/proxytest.go](enterprise/coderd/coderdenttest/proxytest.go)
- [enterprise/coderd/workspaceproxy.go](enterprise/coderd/workspaceproxy.go)
- [enterprise/coderd/workspaceproxy_test.go](enterprise/coderd/workspaceproxy_test.go)
- [enterprise/replicasync/replicasync.go](enterprise/replicasync/replicasync.go)
- [enterprise/replicasync/replicasync_test.go](enterprise/replicasync/replicasync_test.go)
- [enterprise/wsproxy/tokenprovider.go](enterprise/wsproxy/tokenprovider.go)
- [enterprise/wsproxy/wsproxy.go](enterprise/wsproxy/wsproxy.go)
- [enterprise/wsproxy/wsproxy_test.go](enterprise/wsproxy/wsproxy_test.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk.go](enterprise/wsproxy/wsproxysdk/wsproxysdk.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go](enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go)
- [httpmw/recover.go](httpmw/recover.go)
- [httpmw/recover_test.go](httpmw/recover_test.go)
- [testutil/fake_sink.go](testutil/fake_sink.go)
- [testutil/fake_sink_test.go](testutil/fake_sink_test.go)

</details>



## Purpose and scope

This page describes the codebase’s event-broadcasting paths: PostgreSQL `LISTEN`/`NOTIFY`, the NATS pubsub implementation, and enterprise replica synchronization. It also maps the Tailnet Coordinator’s pubsub integration to the code entities named in the existing implementation references. `coderd` accepts a `pubsub.Pubsub` dependency in its server options. [coderd/coderd.go:159-173]()

Sources: [coderd/coderd.go:159-173]()

---

## 1. PostgreSQL LISTEN/NOTIFY Pubsub Implementation

### 1.1 Overview

The PostgreSQL pubsub implementation uses PostgreSQL `LISTEN`/`NOTIFY` as its event transport. `PGPubsub` manages a PostgreSQL listener and subscriptions; notifications are placed into per-event `MsgQueue` instances for delivery to subscriber handlers. [coderd/database/pubsub/pubsub.go:72-238]()

Sources: [coderd/database/pubsub/pubsub.go:72-238]()

### 1.2 Architecture & Data Flow

The implementation’s flow is:

1. A PostgreSQL notification is received by `pq.Listener`.
2. `PGPubsub` routes the event and payload to the corresponding `MsgQueue`.
3. The queue delivers messages to subscribers asynchronously. [coderd/database/pubsub/pubsub.go:72-238]()

Latency measurement uses probe messages on unique channels. [coderd/database/pubsub/latency.go:1-103]()

Sources: [coderd/database/pubsub/pubsub.go:72-238](), [coderd/database/pubsub/latency.go:1-103]()

### 1.3 Key Components

| Component | Role |
|---|---|
| `PGPubsub` | Manages the PostgreSQL listener and subscriptions. [coderd/database/pubsub/pubsub.go:217-238]() |
| `MsgQueue` | Provides a fixed-size, concurrent-safe message queue; the buffer size is `BufferSize = 2048`. [coderd/database/pubsub/pubsub.go:72-185]() |
| Latency probe | Measures pubsub latency using probe messages on unique channels. [coderd/database/pubsub/latency.go:1-103]() |

Sources: [coderd/database/pubsub/pubsub.go:72-238](), [coderd/database/pubsub/latency.go:1-103]()

### 1.4 Data Flow Diagram: PostgreSQL Pubsub

```mermaid
flowchart TD
  Listener["pq.Listener"]
  PG["database.PGPubsub"]
  Queue["database.MsgQueue"]
  Handler["SubscriberCallback"]

  Listener -->|"notification"| PG
  PG -->|"enqueue event"| Queue
  Queue -->|"dispatch message"| Handler
```

Sources: [coderd/database/pubsub/pubsub.go:72-238]()

---

## 2. NATS-based Pubsub in `coderd/x/nats`

### 2.1 Overview

The NATS pubsub implementation lives in `coderd/x/nats`. Its `Pubsub` type manages NATS connections and subscriptions, and provides event publication and delivery to local subscribers. [coderd/x/nats/pubsub.go:1-169]()

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.2 Architecture & Data Flow

A `Pubsub` instance uses a connection pool to communicate with NATS. Publishing selects a connection using `pickConn`, which hashes the subject. Local subscriptions are represented by `LocalSub`; local subscribers to the same subject share a `GroupSub` and its underlying `nats.Subscription`. Messages received from NATS are dispatched asynchronously to subscriber callbacks. [coderd/x/nats/pubsub.go:1-169]()

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.3 Key Components

| Component | Role |
|---|---|
| `Options` | Configures the NATS server, connection pools, routing, TLS, and metrics. [coderd/x/nats/pubsub.go:82-163]() |
| `Pubsub` | Manages connections, subscriptions, and message dispatch. [coderd/x/nats/pubsub.go:1-169]() |
| `LocalSub` | Represents a local subscriber. [coderd/x/nats/pubsub.go:1-169]() |
| `GroupSub` | Shares the NATS subscription for local subscribers to the same subject. [coderd/x/nats/pubsub.go:1-169]() |
| `conn` | Abstracts NATS connection operations. [coderd/x/nats/pubsub.go:1-169]() |

Sources: [coderd/x/nats/pubsub.go:1-169]()

### 2.4 Data Flow Diagram: NATS Pubsub

```mermaid
flowchart LR
  Publisher["CoderApplication"]
  Pool["PubsubConnectionPool"]
  Server["NATSServer"]
  Group["GroupSub"]
  Local["LocalSub"]
  Callback["SubscriberCallback"]

  Publisher -->|"publish by subject"| Pool
  Pool -->|"publish"| Server
  Server -->|"deliver subject message"| Group
  Group -->|"dispatch"| Local
  Local -->|"invoke asynchronously"| Callback
```

Sources: [coderd/x/nats/pubsub.go:1-169]()

---

## 3. Replicasync: Replica Synchronization and Cross-Replica Event Propagation

### 3.1 Overview

The enterprise `replicasync` package coordinates replica state using the database and pubsub. Its `Manager` handles replica information and synchronization; the subsystem also performs liveness checks against peer relay network addresses. [enterprise/replicasync/replicasync.go:116-232]()

Sources: [enterprise/replicasync/replicasync.go:116-232]()

### 3.2 How It Works

At startup, a replica registers its metadata in the database. Replicas publish a `"replica"` event containing their ID, and subscribers respond by refreshing the replica list from the database through `syncReplicas`. Peer liveness is checked using HTTP `HEAD` requests to relay network addresses. [enterprise/replicasync/replicasync.go:1-232]()

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.3 Key Components

| Component | Role |
|---|---|
| `Manager` | Manages replica information, update and callback loops, and synchronized state. [enterprise/replicasync/replicasync.go:116-132]() |
| `New` | Initializes the manager, registers it in the database, and starts subscription loops. [enterprise/replicasync/replicasync.go:1-232]() |
| `syncReplicas` | Refreshes the replica list in response to replica events. [enterprise/replicasync/replicasync.go:1-232]() |

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.4 Data Flow Diagram: Replicasync Event Sync

```mermaid
sequenceDiagram
    participant Manager as "replicasync.Manager"
    participant Store as "database.Store"
    participant Pubsub as "PubsubBackend"
    participant Peers as "PeerReplicas"

    Manager->>Store: "register replica metadata"
    Manager->>Pubsub: "publish replica event with ID"
    Pubsub->>Manager: "deliver replica event"
    Manager->>Manager: "syncReplicas"
    Manager->>Peers: "HTTP HEAD liveness check"
```

Sources: [enterprise/replicasync/replicasync.go:1-232]()

### 3.5 Event-to-Code Mapping

The event name `"replica"` connects replica registration and event publication to the manager’s synchronization path. The database is the source for refreshed replica state, while pubsub signals that replicas should refresh. [enterprise/replicasync/replicasync.go:1-232]()

Sources: [enterprise/replicasync/replicasync.go:1-232]()

---

## 4. Tailnet Coordinator – Eventing Integration in Enterprise

### 4.1 Architecture Overview

The enterprise Tailnet Coordinator uses PostgreSQL pubsub to propagate peer and tunnel updates and heartbeat events across Coder instances. The coordinator’s eventing flow includes the `binder`, `tunneler`, and `handshaker` processing paths. [coderd/tailnet.go:94-99]()

Sources: [coderd/tailnet.go:94-99]()

### 4.2 Key Pubsub Roles in Coordinator

| Role | Code entity | Purpose |
|---|---|---|
| Pubsub backend | `pubsub.Pubsub` | Event-broker dependency. [coderd/tailnet.go:94-99]() |
| Publisher functions | `publishPeerUpdate`, `publishTunnelUpdate` | Emit peer and tunnel update events. [coderd/tailnet.go:94-99]() |
| Subscriber | `pgCoord.querier` | Receives pubsub events for node updates. [coderd/tailnet.go:94-99]() |
| Event processing loops | `binder`, `tunneler`, `handshaker` | Process state changes and database writes. [coderd/tailnet.go:94-99]() |

Sources: [coderd/tailnet.go:94-99]()

### 4.3 Data Flow Diagram: Tailnet Coordinator Eventing

```mermaid
flowchart LR
  Conn["ConnIO"]
  Binder["binder"]
  Tunneler["tunneler"]
  Store["database.Store"]
  Pubsub["pubsub.Pubsub"]
  Querier["pgCoord.querier"]

  Conn -->|"node update"| Binder
  Conn -->|"tunnel change"| Tunneler
  Binder -->|"write state"| Store
  Tunneler -->|"write state"| Store
  Store -->|"PostgreSQL notifications"| Pubsub
  Pubsub -->|"deliver update event"| Querier
  Querier -->|"propagate state"| Conn
```

Sources: [coderd/tailnet.go:94-99]()

---

## 5. Entity Mapping Diagrams

### 5.1 Pubsub Layer: Natural Language to Code Entities

This diagram maps the system-level concepts—PostgreSQL pubsub, NATS pubsub, replica synchronization, and the server’s pubsub dependency—to their code entities. `coderd.Options` includes a `Pubsub` field typed as `pubsub.Pubsub`. [coderd/coderd.go:159-173]()

```mermaid
flowchart LR
  subgraph "Pubsub and eventing"
    Interface["pubsub.Pubsub"]
    PG["database.PGPubsub"]
    NATS["coderd/x/nats.Pubsub"]
    Manager["replicasync.Manager"]
  end

  subgraph "Control plane"
    Options["coderd.Options.Pubsub"]
    Store["database.Store"]
  end

  PG -->|"implements"| Interface
  NATS -->|"implements"| Interface
  Options -->|"accepts dependency"| Interface
  Manager -->|"registers and refreshes replica state"| Store
  Manager -->|"publishes and subscribes"| Interface
```

Sources: [coderd/database/pubsub/pubsub.go:1-238](), [coderd/x/nats/pubsub.go:1-169](), [enterprise/replicasync/replicasync.go:1-232](), [coderd/coderd.go:159-173]()

### 5.2 Replica Event: Natural Language to Code Entities

This diagram maps the cross-replica event path to the manager, the `"replica"` event, the pubsub dependency, and the database refresh. [enterprise/replicasync/replicasync.go:1-232]()

```mermaid
sequenceDiagram
    participant ReplicaA as "replicasync.Manager"
    participant Broker as "pubsub.Pubsub"
    participant ReplicaB as "replicasync.Manager"
    participant Store as "database.Store"

    ReplicaA->>Store: "register replica metadata"
    ReplicaA->>Broker: "publish replica event"
    Broker->>ReplicaB: "deliver replica event"
    ReplicaB->>Store: "refresh replica list"
    ReplicaB->>ReplicaB: "syncReplicas"
```

Sources: [enterprise/replicasync/replicasync.go:1-232]()

---

# Page: Authentication, RBAC and Authorization

# Authentication, RBAC and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/apikey.go](coderd/apikey.go)
- [coderd/apikey/apikey.go](coderd/apikey/apikey.go)
- [coderd/apikey/apikey_test.go](coderd/apikey/apikey_test.go)
- [coderd/apikey_test.go](coderd/apikey_test.go)
- [coderd/audit/diff.go](coderd/audit/diff.go)
- [coderd/audit/request.go](coderd/audit/request.go)
- [coderd/database/queries/externalauth.sql](coderd/database/queries/externalauth.sql)
- [coderd/database/queries/users.sql](coderd/database/queries/users.sql)
- [coderd/externalauth/externalauth.go](coderd/externalauth/externalauth.go)
- [coderd/externalauth/externalauth_internal_test.go](coderd/externalauth/externalauth_internal_test.go)
- [coderd/externalauth/externalauth_test.go](coderd/externalauth/externalauth_test.go)
- [coderd/promoauth/oauth2.go](coderd/promoauth/oauth2.go)
- [coderd/promoauth/oauth2_test.go](coderd/promoauth/oauth2_test.go)
- [coderd/rbac/object_gen.go](coderd/rbac/object_gen.go)
- [coderd/rbac/policy/policy.go](coderd/rbac/policy/policy.go)
- [coderd/rbac/roles.go](coderd/rbac/roles.go)
- [coderd/rbac/roles_test.go](coderd/rbac/roles_test.go)
- [coderd/userauth.go](coderd/userauth.go)
- [coderd/userauth_test.go](coderd/userauth_test.go)
- [coderd/users.go](coderd/users.go)
- [coderd/users_test.go](coderd/users_test.go)
- [coderd/util/xhttp/xhttp.go](coderd/util/xhttp/xhttp.go)
- [coderd/util/xhttp/xhttp_test.go](coderd/util/xhttp/xhttp_test.go)
- [codersdk/apikey.go](codersdk/apikey.go)
- [codersdk/audit.go](codersdk/audit.go)
- [codersdk/rbacresources_gen.go](codersdk/rbacresources_gen.go)
- [codersdk/users.go](codersdk/users.go)
- [docs/admin/security/audit-logs.md](docs/admin/security/audit-logs.md)
- [docs/admin/templates/creating-templates.md](docs/admin/templates/creating-templates.md)
- [docs/admin/templates/managing-templates/change-management.md](docs/admin/templates/managing-templates/change-management.md)
- [docs/admin/users/sessions-tokens.md](docs/admin/users/sessions-tokens.md)
- [docs/install/index.md](docs/install/index.md)
- [docs/install/prepare/licensing.md](docs/install/prepare/licensing.md)
- [docs/install/server/cloud/aws-marketplace.md](docs/install/server/cloud/aws-marketplace.md)
- [docs/install/server/cloud/index.md](docs/install/server/cloud/index.md)
- [docs/install/server/docker.md](docs/install/server/docker.md)
- [docs/install/server/openshift.md](docs/install/server/openshift.md)
- [docs/install/server/rpm.md](docs/install/server/rpm.md)
- [docs/reference/api/members.md](docs/reference/api/members.md)
- [docs/reference/api/users.md](docs/reference/api/users.md)
- [docs/reference/feature-stages.md](docs/reference/feature-stages.md)
- [docs/tutorials/faqs.md](docs/tutorials/faqs.md)
- [docs/user-guides/workspace-access/claude-desktop.md](docs/user-guides/workspace-access/claude-desktop.md)
- [docs/user-guides/workspace-access/index.md](docs/user-guides/workspace-access/index.md)
- [docs/user-guides/workspace-access/zed.md](docs/user-guides/workspace-access/zed.md)
- [enterprise/audit/table.go](enterprise/audit/table.go)
- [site/src/api/rbacresourcesGenerated.ts](site/src/api/rbacresourcesGenerated.ts)

</details>



## Purpose and scope

This page maps Coder’s control-plane identity and access-control concepts to their main code entities. It summarizes API keys and scopes, user login, external authentication, RBAC, database authorization, and audit logging; implementation details belong in the linked child page. For Coder as an OAuth2 authorization server—including authorize, token, revoke, dynamic client registration, and MCP OAuth flows—see [OAuth2 Provider](#2.3.1).

Sources: [coderd/userauth.go:27-45](), [coderd/rbac/roles.go:19-40](), [coderd/audit/request.go:26-36]()

## Authentication overview

Coder supports password login and federated SSO through OIDC and GitHub. User authentication and login-type conversion are handled in `coderd/userauth.go`; the user administration documentation recommends an SSO provider with MFA for production deployments. API keys provide another identity mechanism for API access; their records include a `scopes` field, and the audit-action mapping includes API key login, registration, creation, modification, and deletion. [coderd/userauth.go:77-90](), [docs/admin/users/sessions-tokens.md:1-10](), [docs/admin/security/audit-logs.md:90-110](), [enterprise/audit/table.go:20-29]()

External authentication is a separate OAuth2 integration used for Git operations with providers such as GitHub and GitLab. `externalauth.Config` represents provider settings, including client credentials, token validation and revocation URLs, and refresh behavior. For details on Coder’s OAuth2 authorization-server endpoints, see [OAuth2 Provider](#2.3.1). [coderd/externalauth/externalauth.go:79-129]()

Sources: [coderd/userauth.go:77-90](), [docs/admin/users/sessions-tokens.md:1-10](), [docs/admin/security/audit-logs.md:90-110](), [enterprise/audit/table.go:20-29](), [coderd/externalauth/externalauth.go:79-129]()

### Authentication concepts mapped to code

```mermaid
flowchart LR
  subgraph NaturalLanguage ["Natural Language Space"]
    ApiKeys["API keys and scopes"]
    UserLogin["Password and OIDC login"]
    GitAuth["External provider auth for Git"]
  end
  subgraph CodeEntities ["Code Entity Space"]
    ApiKeyAudit["database.APIKey audit fields"]
    UserAuth["coderd/userauth.go"]
    ExternalAuth["externalauth.Config"]
  end
  ApiKeys --> ApiKeyAudit
  UserLogin --> UserAuth
  GitAuth --> ExternalAuth
```

Sources: [docs/admin/security/audit-logs.md:90-110](), [coderd/userauth.go:77-90](), [coderd/externalauth/externalauth.go:79-129]()

## RBAC roles and policies

RBAC roles collect permissions that govern actions on resources. `RoleIdentifier` represents a role name and optional organization scope; built-in roles include deployment-wide roles such as `owner` and organization-scoped roles such as `organization-admin`. Policies define action names—including `read`, `update`, `ssh`, and `share`—and associate them with resource types. [coderd/rbac/roles.go:19-40](), [coderd/rbac/roles.go:60-70](), [coderd/rbac/policy/policy.go:5-35](), [coderd/rbac/policy/policy.go:121-158]()

Sources: [coderd/rbac/roles.go:19-40](), [coderd/rbac/roles.go:60-70](), [coderd/rbac/policy/policy.go:5-35](), [coderd/rbac/policy/policy.go:121-158]()

### RBAC concepts mapped to code

```mermaid
flowchart LR
  subgraph NaturalLanguage ["Natural Language Space"]
    RoleAssignment["User role assignment"]
    AllowedAction["Allowed action on resource"]
  end
  subgraph CodeEntities ["Code Entity Space"]
    RoleIdentifier["rbac.RoleIdentifier"]
    Subject["rbac.Subject"]
    PolicyAction["rbac/policy.Action"]
    Resource["rbac.Object"]
    ResourceDefinitions["coderd/rbac/object_gen.go"]
  end
  RoleAssignment --> RoleIdentifier
  RoleIdentifier --> Subject
  Subject --> PolicyAction
  PolicyAction --> Resource
  ResourceDefinitions --> Resource
```

Sources: [coderd/rbac/roles.go:60-70](), [coderd/rbac/roles_test.go:27-33](), [coderd/rbac/policy/policy.go:5-35](), [coderd/rbac/object_gen.go:6-9]()

## Authorization enforcement and database boundary

Authorization is represented in the RBAC package by subjects, roles, actions, and resource objects. The authentication code imports `dbauthz`, identifying the database authorization package as part of the control-plane security boundary. The supplied code excerpts do not show the database wrapper’s enforcement flow; see [Database Layer](#2.2) for the broader database architecture. [coderd/rbac/roles_test.go:27-33](), [coderd/rbac/policy/policy.go:5-35](), [coderd/rbac/object_gen.go:6-9](), [coderd/userauth.go:27-35]()

Sources: [coderd/rbac/roles_test.go:27-33](), [coderd/rbac/policy/policy.go:5-35](), [coderd/rbac/object_gen.go:6-9](), [coderd/userauth.go:27-35]()

## Audit logging

Audit records capture actions on tracked resources, including API key lifecycle events and user, group, and workspace changes. `enterprise/audit/table.go` maps auditable resource types to actions and defines field-diff handling, including a secret-field mode that records that a value changed without exposing its contents. Request audit metadata is represented by `audit.RequestParams` and `audit.Request`; the audit-log documentation notes that the feature requires a Premium license. [enterprise/audit/table.go:15-36](), [enterprise/audit/table.go:52-72](), [coderd/audit/request.go:26-53](), [docs/admin/security/audit-logs.md:5-10]()

Sources: [enterprise/audit/table.go:15-36](), [enterprise/audit/table.go:52-72](), [coderd/audit/request.go:26-53](), [docs/admin/security/audit-logs.md:5-10]()

### Audit concepts mapped to code

```mermaid
flowchart LR
  subgraph NaturalLanguage ["Natural Language Space"]
    SecurityEvent["Security-relevant operation"]
    ChangeDiff["Tracked resource change"]
    AuditRecord["Audit log entry"]
  end
  subgraph CodeEntities ["Code Entity Space"]
    ActionMap["audit.AuditActionMap"]
    ResourceMap["audit.AuditableResources"]
    RequestAudit["audit.Request"]
    Params["audit.RequestParams"]
  end
  SecurityEvent --> ActionMap
  ChangeDiff --> ResourceMap
  ActionMap --> RequestAudit
  ResourceMap --> RequestAudit
  RequestAudit --> Params
  Params --> AuditRecord
```

Sources: [enterprise/audit/table.go:15-36](), [enterprise/audit/table.go:52-72](), [coderd/audit/request.go:26-53]()

## Related child page

- [OAuth2 Provider](#2.3.1) — Coder as an OAuth2 authorization server: authorize/token/revoke endpoints, dynamic client registration, and MCP OAuth flows.

Sources: [coderd/userauth.go:18-24]()

---

# Page: OAuth2 Provider

# OAuth2 Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/httpapi/queryparams.go](coderd/httpapi/queryparams.go)
- [coderd/httpapi/queryparams_test.go](coderd/httpapi/queryparams_test.go)
- [coderd/oauth2.go](coderd/oauth2.go)
- [coderd/oauth2_test.go](coderd/oauth2_test.go)
- [coderd/oauth2provider/authorize.go](coderd/oauth2provider/authorize.go)
- [coderd/oauth2provider/authorize_internal_test.go](coderd/oauth2provider/authorize_internal_test.go)
- [coderd/oauth2provider/authorize_test.go](coderd/oauth2provider/authorize_test.go)
- [coderd/oauth2provider/revoke.go](coderd/oauth2provider/revoke.go)
- [coderd/oauth2provider/tokens.go](coderd/oauth2provider/tokens.go)
- [coderd/oauth2provider/tokens_internal_test.go](coderd/oauth2provider/tokens_internal_test.go)
- [coderd/oauth2provider/tokens_test.go](coderd/oauth2provider/tokens_test.go)
- [codersdk/oauth2.go](codersdk/oauth2.go)

</details>



## Purpose and Scope

The `coderd/oauth2provider` package lets Coder act as an OAuth2 authorization server for registered applications. The server-facing flow includes authorization, token exchange and revocation; client management APIs expose application and secret operations, and dynamic client registration is represented in the application model. The available implementation excerpts show authorization-scope negotiation, token-scope validation, API routing, and SDK types. They do not show the full token, revocation, or dynamic registration handlers, so those parts are described only at the endpoint and data-model level. [coderd/oauth2.go:116-149](), [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/tokens.go:30-60](), [codersdk/oauth2.go:17-49]()

Sources: `coderd/oauth2.go:116-149`, `coderd/oauth2provider/authorize.go:149-167`, `coderd/oauth2provider/tokens.go:30-60`, `codersdk/oauth2.go:17-49`

---

## Core Components and Data Flow Overview

The OAuth2 implementation is split between `coderd`, which exposes HTTP handlers, and `coderd/oauth2provider`, which supplies application handlers and authorization/token logic. The management API routes delegate to package functions such as `ListApps`, `CreateApp`, and `CreateAppSecret`; the authorization GET handler delegates to `ShowAuthorizePage`. The SDK defines the application and endpoint response shapes and provides client methods for the management API. [coderd/oauth2.go:25-52](), [coderd/oauth2.go:75-101](), [coderd/oauth2.go:116-135](), [codersdk/oauth2.go:17-49](), [codersdk/oauth2.go:55-75]()

### Key HTTP Endpoints and Corresponding Handlers

| Endpoint | Role and code evidence |
|---|---|
| `GET /oauth2/authorize` | Authorization request that displays the authorization page; routed through `getOAuth2ProviderAppAuthorize` to `oauth2provider.ShowAuthorizePage`. [coderd/oauth2.go:116-135]() |
| `POST /oauth2/authorize` | Processes authorization consent; the API documentation describes the POST authorization request, while the handler implementation is outside the shown excerpt. [coderd/oauth2.go:137-149]() |
| `POST /oauth2/token` | Token endpoint is part of the provider surface. The shown token-package excerpt documents scope checks and conversion to API-key scopes, but does not include the endpoint handler or route. [coderd/oauth2provider/tokens.go:30-60](), [coderd/oauth2provider/tokens.go:96-160]() |
| `POST /oauth2/revoke` | Revocation endpoint is part of the provider surface. Its handler is `oauth2provider.RevokeToken`. [coderd/oauth2provider/revoke.go:70-71]() |
| Dynamic client registration | The SDK model marks applications as dynamically registered and exposes authorization, token, and revocation endpoint metadata. The registration handler implementation is not included in the shown file contents. [codersdk/oauth2.go:31-49]() |
| `/api/v2/oauth2-provider/apps` | Authenticated application-management endpoints include list, get, create, update, and delete operations. [coderd/oauth2.go:17-76]() |
| `/api/v2/oauth2-provider/apps/{app}/secrets` | Authenticated secret-management endpoints include list, create, and delete operations; the API documentation explicitly identifies public clients as unable to have secrets. [coderd/oauth2.go:79-114]() |

Sources: `coderd/oauth2.go:17-149`, `coderd/oauth2provider/revoke.go:70-71`, `coderd/oauth2provider/tokens.go:30-60`, `coderd/oauth2provider/tokens.go:96-160`, `codersdk/oauth2.go:31-49`

### Implementation Map: HTTP Routes to Provider Entities

This diagram maps the externally named OAuth2 operations to the route methods and package entities visible in the code. The token, revocation, and registration handler details are not present in the supplied excerpts. [coderd/oauth2.go:25-52](), [coderd/oauth2.go:116-149](), [codersdk/oauth2.go:37-49]()

```mermaid
flowchart LR
  AuthorizeGET["GET /oauth2/authorize"] --> getAuthorize["API.getOAuth2ProviderAppAuthorize"]
  getAuthorize --> ShowAuthorizePage["oauth2provider.ShowAuthorizePage"]
  AuthorizePOST["POST /oauth2/authorize"] --> postAuthorize["API authorization POST route"]
  TokenPOST["POST /oauth2/token"] --> TokenEndpoint["OAuth2 token endpoint"]
  RevokePOST["POST /oauth2/revoke"] --> RevokeToken["oauth2provider.RevokeToken"]
  RegisterPOST["Dynamic client registration"] --> RegistrationEndpoint["OAuth2 registration endpoint"]
  AppsRoute["/api/v2/oauth2-provider/apps"] --> AppsHandlers["oauth2provider.ListApps / CreateApp / UpdateApp / DeleteApp"]
  SecretsRoute["/api/v2/oauth2-provider/apps/{app}/secrets"] --> SecretHandlers["oauth2provider.GetAppSecrets / CreateAppSecret / DeleteAppSecret"]
  AppsHandlers --> AppModel["database.OAuth2ProviderApp"]
  SecretHandlers --> SecretModel["database.OAuth2ProviderAppSecret"]
```

Sources: `coderd/oauth2.go:25-52`, `coderd/oauth2.go:75-149`, `coderd/oauth2provider/revoke.go:70-71`, `codersdk/oauth2.go:17-49`

---

## OAuthApps Management and Data Models

### Application and Endpoint Models

`codersdk.OAuth2ProviderApp` represents an OAuth2 application in API responses. It includes an ID, name, ordered redirect URIs, a deprecated `callback_url` field, icon, scope, client type, and a `dynamically_registered` flag. The `Endpoints` object exposes authorization, token, and token-revocation endpoint strings; device authorization is optional. The SDK describes an empty scope as unrestricted, while a configured non-empty value containing no names grants nothing. [codersdk/oauth2.go:17-49]()

The management request types support ordered redirect URIs, with the first URI primary. `callback_url` remains a deprecated compatibility field. Creation accepts a scope string; update uses a pointer scope so omission can mean “leave unchanged,” while an empty string clears the allowlist. [codersdk/oauth2.go:92-105](), [codersdk/oauth2.go:122-139]()

The `database.OAuth2ProviderApp` type is used by authorization and token-scope code. The excerpts show its `Scope` and `ID` being used for authorization checks and logging, and its `ClientType` being distinguished between public and confidential clients in tests. The database model definition itself is not included in the supplied contents. [coderd/oauth2provider/authorize.go:160-167](), [coderd/oauth2provider/tokens.go:69-93](), [coderd/oauth2provider/tokens_internal_test.go:35-40]()

### Management API Delegation

The `coderd` API methods are thin delegators to `oauth2provider` handlers. They pass the database, access URL, auditor, and logger as needed. In particular, create/update/delete operations receive audit-related dependencies, while list/get and secret retrieval use their corresponding provider functions. [coderd/oauth2.go:25-114]()

The SDK’s `OAuth2ProviderApps`, `OAuth2ProviderApp`, `PostOAuth2ProviderApp`, `PutOAuth2ProviderApp`, and `DeleteOAuth2ProviderApp` methods call the `/api/v2/oauth2-provider/apps` routes and decode successful responses. [codersdk/oauth2.go:55-90](), [codersdk/oauth2.go:107-168]()

Sources: `codersdk/oauth2.go:17-49`, `codersdk/oauth2.go:92-168`, `coderd/oauth2.go:25-114`, `coderd/oauth2provider/authorize.go:160-167`, `coderd/oauth2provider/tokens.go:69-93`

### SDK and Management API: Code Entity Map

This diagram associates application-management concepts with the concrete SDK methods, API handler methods, and provider-package functions shown in the code. [codersdk/oauth2.go:55-168](), [coderd/oauth2.go:25-114]()

```mermaid
flowchart LR
  SDKList["Client.OAuth2ProviderApps"] --> AppsPath["GET /api/v2/oauth2-provider/apps"]
  SDKCreate["Client.PostOAuth2ProviderApp"] --> AppsPathPost["POST /api/v2/oauth2-provider/apps"]
  SDKUpdate["Client.PutOAuth2ProviderApp"] --> AppPathPut["PUT /api/v2/oauth2-provider/apps/{app}"]
  SDKDelete["Client.DeleteOAuth2ProviderApp"] --> AppPathDelete["DELETE /api/v2/oauth2-provider/apps/{app}"]
  AppsPath --> APIList["API.oAuth2ProviderApps"]
  AppsPathPost --> APICreate["API.postOAuth2ProviderApp"]
  AppPathPut --> APIUpdate["API.putOAuth2ProviderApp"]
  AppPathDelete --> APIDelete["API.deleteOAuth2ProviderApp"]
  APIList --> ListApps["oauth2provider.ListApps"]
  APICreate --> CreateApp["oauth2provider.CreateApp"]
  APIUpdate --> UpdateApp["oauth2provider.UpdateApp"]
  APIDelete --> DeleteApp["oauth2provider.DeleteApp"]
  AppModel["OAuth2ProviderApp"] --> SDKResponse["codersdk.OAuth2ProviderApp"]
```

Sources: `codersdk/oauth2.go:55-168`, `coderd/oauth2.go:25-76`

---

## Authorization Endpoint and Scope Negotiation

The authorization request supports `response_type=code`, a client ID, optional state, redirect URI, requested scopes, a PKCE challenge, and an optional RFC 8707 resource indicator. The API documentation specifies `S256` as the PKCE method and documents the authorization GET as returning an HTML page or redirecting with an OAuth2 error. [coderd/oauth2.go:116-149]()

The authorization package canonicalizes scope aliases, removes duplicates, filters retired scopes, and rejects unknown or unsupported scopes. `canonicalScopes` maps aliases such as `all` and `application_connect` to their canonical RBAC names. `requestedScopes` permits externally requestable scopes, ignores retired scopes when accompanied by supported scopes, and rejects requests that contain only retired scopes. [coderd/oauth2provider/authorize.go:51-84]()

`negotiateScope` determines the code’s granted scope. With no allowlist and no requested scope, it grants `coder:all`; with a request, it uses the request after validation. With a configured allowlist and no request, it uses the grantable entries in the allowlist. For explicit requests, the implementation checks permission coverage rather than requiring requested scope names to match allowlist entries exactly. [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/authorize_internal_test.go:103-167]()

The allowlist is interpreted against the external scope catalog. `grantableScopes` filters unsupported entries, canonicalizes aliases, and deduplicates the remaining values. `firstScopeBeyondCeiling` uses `rbac.FirstScopeNotCovered` to compare permissions conferred by scopes, allowing a composite scope such as `coder:workspaces.access` to cover a narrower permission such as `workspace:ssh`. [coderd/oauth2provider/authorize.go:95-147](), [coderd/rbac/scopes.go:154-171]()

The external catalog is intentionally curated: it includes selected low-level resource/action scopes and composite `coder:*` scopes, plus compatibility aliases. Internal-only scopes are not requestable through this catalog. [coderd/rbac/scopes_catalog.go:11-14](), [coderd/rbac/scopes_catalog.go:89-110](), [coderd/rbac/scopes_catalog.go:128-148]()

### Scope Negotiation Flow

```mermaid
flowchart TD
  Request["Authorization request scope"] --> Canonical["canonicalScopes"]
  Canonical --> Requested["requestedScopes"]
  Requested -->|Unknown or retired-only| InvalidScope["errUnknownScope"]
  Requested --> AllowlistCheck["negotiateScope"]
  AllowlistCheck --> NoAllowlist{"noScopeAllowlist"}
  NoAllowlist -->|No requested scopes| AllGrant["coder:all"]
  NoAllowlist -->|Requested scopes| RequestedGrant["Canonical requested scopes"]
  AllowlistCheck --> ConfiguredAllowlist{"Allowlist configured"}
  ConfiguredAllowlist -->|No request| Grantable["grantableScopes"]
  ConfiguredAllowlist -->|Explicit request| Coverage["firstScopeBeyondCeiling"]
  Coverage -->|Not covered| Reject["errScopeNotAllowed"]
  Coverage -->|Covered| RequestedGrant
  Grantable -->|No grantable entries| NoGrantable["errNoGrantableScope"]
  Grantable -->|Grantable entries| AllowlistGrant["Canonical allowlist grant"]
  AllGrant --> AuthorizationCode["Authorization code carries granted scope"]
  RequestedGrant --> AuthorizationCode
  AllowlistGrant --> AuthorizationCode
```

Sources: `coderd/oauth2provider/authorize.go:51-60`, `coderd/oauth2provider/authorize.go:62-84`, `coderd/oauth2provider/authorize.go:95-160`, `coderd/oauth2provider/authorize.go:160-167`

Sources: `coderd/oauth2provider/authorize.go:51-84`, `coderd/oauth2provider/authorize.go:95-167`

---

## Token Exchange and Revocation Endpoints

The shown token-package code focuses on enforcing the scope boundary when a grant is redeemed or an access token is minted:

- `checkScopeStillCovered` rechecks a code’s granted scope against the app’s current registered scope allowlist. This protects code redemption if the app’s allowlist was narrowed after authorization. The function’s comments explicitly distinguish this from refresh behavior: refresh does not perform this recheck, so a registration change does not interrupt an existing session. [coderd/oauth2provider/tokens.go:62-93]()
- `narrowAccessScope` ensures a token request can select a subset of the original grant but cannot widen it. If the request omits scope, the function uses the whole grant. [coderd/oauth2provider/tokens.go:96-138]()
- `scopeStringToAPIKeyScopes` converts the stored scope string to `database.APIKeyScopes`. It rejects empty or whitespace-only scope strings and any name not valid as an API-key scope, preventing an invalid or empty grant from turning into an unrestricted key. [coderd/oauth2provider/tokens.go:140-161]()

The token package defines shared validation errors for bad secrets, codes, tokens, failed PKCE verification, invalid resources, conflicting client credentials, and invalid or changed scopes. The shared client-authentication error messages explicitly warn against sending `client_secret` in the URL query string and detect conflicting credentials between the HTTP Authorization header and request body. The excerpt does not include the handlers that apply these checks or the token storage operations. [coderd/oauth2provider/tokens.go:30-60]()

The `POST /oauth2/revoke` endpoint is handled by `oauth2provider.RevokeToken`. This function extracts the revocation request, validates client credentials (for confidential clients), and then revokes either a refresh token or an API key. It handles various error conditions, including tokens not belonging to the client, invalid token formats, and non-revocable tokens, often returning `HTTP 200 OK` even for invalid tokens to avoid revealing token existence, as per RFC 7009. [coderd/oauth2provider/revoke.go:70-167]()

Sources: `coderd/oauth2provider/revoke.go:70-167`, `coderd/oauth2provider/tokens.go:30-60`, `coderd/oauth2provider/tokens.go:62-93`, `coderd/oauth2provider/tokens.go:96-161`

---

## MCP OAuth and Dynamic Client Registration

The application response model includes `DynamicallyRegistered`, indicating whether an app registered through Dynamic Client Registration rather than being created by an administrator. It also supplies OAuth endpoint metadata—authorization, token, and token-revocation URLs—because the SDK model notes that OAuth2 does not define a standard discovery location for these endpoints. Device authorization is optional. [codersdk/oauth2.go:31-49]()

The supplied source excerpts do not include the DCR handler or MCP OAuth client implementation. Consequently, they do not establish the DCR registration request fields, registration policy, MCP-specific handshake sequence, or persistence details. The application and endpoint fields provide the visible integration boundary: clients can learn whether registration was dynamic and obtain the authorization, token, and revocation endpoint values from the app representation. [codersdk/oauth2.go:31-49]()

Sources: `codersdk/oauth2.go:31-49`

---

## Mermaid Diagrams

### OAuth2 Authorization, Grant, and API-Key Scope Flow

The code entities in this diagram connect user authorization and scope policy to token scope validation. The token-minting endpoint’s complete handler is not present in the supplied excerpt; the diagram stops at the shown API-key-scope conversion boundary. [coderd/oauth2.go:116-149](), [coderd/oauth2provider/authorize.go:149-167](), [coderd/oauth2provider/tokens.go:62-161](), [coderd/rbac/scopes_catalog.go:128-148]()

```mermaid
flowchart LR
  Browser["OAuth2 client browser"] --> AuthorizeGET["GET /oauth2/authorize"]
  AuthorizeGET --> ShowPage["oauth2provider.ShowAuthorizePage"]
  Browser --> AuthorizePOST["POST /oauth2/authorize"]
  AuthorizePOST --> Negotiate["negotiateScope"]
  Negotiate --> Catalog["rbac.IsExternalScope"]
  Negotiate --> Coverage["rbac.FirstScopeNotCovered"]
  Negotiate --> Grant["Authorization code granted scope"]
  Grant --> RedeemCheck["checkScopeStillCovered"]
  RedeemCheck --> Narrow["narrowAccessScope"]
  Narrow --> Convert["scopeStringToAPIKeyScopes"]
  Convert --> KeyScopes["database.APIKeyScopes"]
  TokenRequest["POST /oauth2/token"] --> RedeemCheck
```

Sources: `coderd/oauth2.go:116-149`, `coderd/oauth2provider/authorize.go:149-167`, `coderd/oauth2provider/tokens.go:62-161`, `coderd/rbac/scopes_catalog.go:128-148`

### SDK, API, and OAuth2 Endpoint Metadata

This diagram maps the SDK’s application representation to the management routes and the OAuth endpoint metadata fields. It does not imply that the supplied excerpts include the DCR or MCP flow implementations. [codersdk/oauth2.go:17-49](), [codersdk/oauth2.go:55-75](), [coderd/oauth2.go:25-52]()

```mermaid
flowchart LR
  SDKApp["codersdk.OAuth2ProviderApp"] --> ClientType["ClientType"]
  SDKApp --> DynamicFlag["DynamicallyRegistered"]
  SDKApp --> EndpointMetadata["OAuth2AppEndpoints"]
  EndpointMetadata --> AuthorizationURL["Authorization"]
  EndpointMetadata --> TokenURL["Token"]
  EndpointMetadata --> RevokeURL["TokenRevoke"]
  EndpointMetadata --> DeviceURL["DeviceAuth optional"]
  SDKMethod["Client.OAuth2ProviderApps"] --> AppsRoute["GET /api/v2/oauth2-provider/apps"]
  AppsRoute --> APIMethod["API.oAuth2ProviderApps"]
  APIMethod --> ProviderMethod["oauth2provider.ListApps"]
```

Sources: `codersdk/oauth2.go:17-49`, `codersdk/oauth2.go:55-75`, `coderd/oauth2.go:25-27`

---

## References

- Authorization request API documentation and route delegation: [coderd/oauth2.go:116-149]()
- Application and secret management API delegation: [coderd/oauth2.go:25-114]()
- Scope negotiation, canonicalization, and permission coverage: [coderd/oauth2provider/authorize.go:51-167]()
- Token scope validation and API-key scope conversion: [coderd/oauth2provider/tokens.go:30-161]()
- Token revocation endpoint implementation: [coderd/oauth2provider/revoke.go:70-167]()
- External scope catalog and aliases: [coderd/rbac/scopes_catalog.go:11-14](), [coderd/rbac/scopes_catalog.go:89-148]()
- RBAC composite scope permissions: [coderd/rbac/scopes.go:127-171]()
- SDK application models and endpoint metadata: [codersdk/oauth2.go:17-49]()
- SDK application-management methods: [codersdk/oauth2.go:55-168]()

---

# Page: Observability: Telemetry, Metrics, Notifications

# Observability: Telemetry, Metrics, Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [agent/checkpoint_internal_test.go](agent/checkpoint_internal_test.go)
- [agent/stats.go](agent/stats.go)
- [agent/stats_internal_test.go](agent/stats_internal_test.go)
- [coderd/agentapi/stats.go](coderd/agentapi/stats.go)
- [coderd/agentapi/stats_test.go](coderd/agentapi/stats_test.go)
- [coderd/database/migrations/000596_template_usage_stats_session_usage.down.sql](coderd/database/migrations/000596_template_usage_stats_session_usage.down.sql)
- [coderd/database/queries/activitybump.sql](coderd/database/queries/activitybump.sql)
- [coderd/database/queries/insights.sql](coderd/database/queries/insights.sql)
- [coderd/database/queries/notifications.sql](coderd/database/queries/notifications.sql)
- [coderd/database/queries/workspaceagentstats.sql](coderd/database/queries/workspaceagentstats.sql)
- [coderd/database/session_usage_test.go](coderd/database/session_usage_test.go)
- [coderd/insights.go](coderd/insights.go)
- [coderd/insights_test.go](coderd/insights_test.go)
- [coderd/metricscache/metricscache.go](coderd/metricscache/metricscache.go)
- [coderd/metricscache/metricscache_test.go](coderd/metricscache/metricscache_test.go)
- [coderd/notifications/dispatch/smtp.go](coderd/notifications/dispatch/smtp.go)
- [coderd/notifications/dispatch/smtp/html.gotmpl](coderd/notifications/dispatch/smtp/html.gotmpl)
- [coderd/notifications/dispatch/smtp_internal_test.go](coderd/notifications/dispatch/smtp_internal_test.go)
- [coderd/notifications/dispatch/smtp_test.go](coderd/notifications/dispatch/smtp_test.go)
- [coderd/notifications/dispatch/utils_test.go](coderd/notifications/dispatch/utils_test.go)
- [coderd/notifications/dispatch/webhook.go](coderd/notifications/dispatch/webhook.go)
- [coderd/notifications/dispatch/webhook_test.go](coderd/notifications/dispatch/webhook_test.go)
- [coderd/notifications/enqueuer.go](coderd/notifications/enqueuer.go)
- [coderd/notifications/events.go](coderd/notifications/events.go)
- [coderd/notifications/fetcher.go](coderd/notifications/fetcher.go)
- [coderd/notifications/fetcher_internal_test.go](coderd/notifications/fetcher_internal_test.go)
- [coderd/notifications/manager.go](coderd/notifications/manager.go)
- [coderd/notifications/manager_test.go](coderd/notifications/manager_test.go)
- [coderd/notifications/metrics_test.go](coderd/notifications/metrics_test.go)
- [coderd/notifications/notifications_test.go](coderd/notifications/notifications_test.go)
- [coderd/notifications/notifier.go](coderd/notifications/notifier.go)
- [coderd/notifications/render/gotmpl_test.go](coderd/notifications/render/gotmpl_test.go)
- [coderd/notifications/spec.go](coderd/notifications/spec.go)
- [coderd/notifications/testdata/rendered-templates/smtp/TemplateWorkspaceDeleted_CustomAppearance.html.golden](coderd/notifications/testdata/rendered-templates/smtp/TemplateWorkspaceDeleted_CustomAppearance.html.golden)
- [coderd/notifications/testdata/rendered-templates/webhook/TemplateWorkspaceDeleted_CustomAppearance.json.golden](coderd/notifications/testdata/rendered-templates/webhook/TemplateWorkspaceDeleted_CustomAppearance.json.golden)
- [coderd/notifications/types/payload.go](coderd/notifications/types/payload.go)
- [coderd/notifications/utils_test.go](coderd/notifications/utils_test.go)
- [coderd/prometheusmetrics/insights/metricscollector.go](coderd/prometheusmetrics/insights/metricscollector.go)
- [coderd/prometheusmetrics/insights/metricscollector_test.go](coderd/prometheusmetrics/insights/metricscollector_test.go)
- [coderd/prometheusmetrics/insights/testdata/insights-metrics.json](coderd/prometheusmetrics/insights/testdata/insights-metrics.json)
- [coderd/render/markdown.go](coderd/render/markdown.go)
- [coderd/render/markdown_test.go](coderd/render/markdown_test.go)
- [coderd/telemetry/telemetry.go](coderd/telemetry/telemetry.go)
- [coderd/telemetry/telemetry_test.go](coderd/telemetry/telemetry_test.go)
- [coderd/util/maps/maps.go](coderd/util/maps/maps.go)
- [coderd/util/maps/maps_test.go](coderd/util/maps/maps_test.go)
- [coderd/workspacestats/batcher.go](coderd/workspacestats/batcher.go)
- [coderd/workspacestats/batcher_internal_test.go](coderd/workspacestats/batcher_internal_test.go)
- [coderd/workspacestats/reporter.go](coderd/workspacestats/reporter.go)
- [coderd/workspacestats/sessioncounts.go](coderd/workspacestats/sessioncounts.go)
- [coderd/workspacestats/sessioncounts_internal_test.go](coderd/workspacestats/sessioncounts_internal_test.go)
- [coderd/x/chatd/chatloop/metrics.go](coderd/x/chatd/chatloop/metrics.go)
- [coderd/x/chatd/chatloop/metrics_test.go](coderd/x/chatd/chatloop/metrics_test.go)
- [coderd/x/chatd/chatloop/stage.go](coderd/x/chatd/chatloop/stage.go)
- [coderd/x/chatd/chatloop/stage_internal_test.go](coderd/x/chatd/chatloop/stage_internal_test.go)
- [coderd/x/chatd/chattool/readme.go](coderd/x/chatd/chattool/readme.go)
- [coderd/x/chatd/chattool/readme_internal_test.go](coderd/x/chatd/chattool/readme_internal_test.go)
- [coderd/x/chatd/stage_internal_test.go](coderd/x/chatd/stage_internal_test.go)
- [coderd/x/chatd/stage_metrics_internal_test.go](coderd/x/chatd/stage_metrics_internal_test.go)
- [coderd/x/chatd/thinking_binding.go](coderd/x/chatd/thinking_binding.go)
- [coderd/x/chatd/thinking_binding_internal_test.go](coderd/x/chatd/thinking_binding_internal_test.go)
- [coderd/x/chatd/thinking_binding_test.go](coderd/x/chatd/thinking_binding_test.go)
- [codersdk/appname.go](codersdk/appname.go)
- [codersdk/appname_test.go](codersdk/appname_test.go)
- [codersdk/insights.go](codersdk/insights.go)
- [docs/admin/integrations/prometheus.md](docs/admin/integrations/prometheus.md)
- [docs/reference/api/insights.md](docs/reference/api/insights.md)
- [scripts/auditdocgen/main.go](scripts/auditdocgen/main.go)
- [scripts/auditdocgen/main_test.go](scripts/auditdocgen/main_test.go)
- [scripts/metricsdocgen/README.md](scripts/metricsdocgen/README.md)
- [scripts/metricsdocgen/generated_metrics](scripts/metricsdocgen/generated_metrics)
- [scripts/metricsdocgen/main.go](scripts/metricsdocgen/main.go)
- [scripts/metricsdocgen/main_test.go](scripts/metricsdocgen/main_test.go)
- [scripts/metricsdocgen/metrics](scripts/metricsdocgen/metrics)
- [scripts/metricsdocgen/scanner/prefix.go](scripts/metricsdocgen/scanner/prefix.go)
- [scripts/metricsdocgen/scanner/scanner.go](scripts/metricsdocgen/scanner/scanner.go)
- [scripts/metricsdocgen/scanner/scanner_test.go](scripts/metricsdocgen/scanner/scanner_test.go)

</details>



## Purpose and scope

This page describes Coder’s observability-related components: Prometheus metric export and its documentation generator, deployment telemetry reporting, insights-related metrics visible in the supplied materials, and notification events, queue processing, metrics, and delivery methods. The available sources do not include implementation files for an insights or `metricscache` subsystem, so its internal cache behavior cannot be documented here.

Sources: [docs/admin/integrations/prometheus.md:6-20](), [coderd/telemetry/telemetry.go:42-48](), [coderd/notifications/events.go:9-70]()

## 1. Prometheus Metrics and `metricsdocgen`

Coder exposes Prometheus metrics over HTTP. The endpoint is enabled with `CODER_PROMETHEUS_ENABLE` or `--prometheus-enable`; its documented default address is `localhost:2112`. Agent-stat metrics require the separate `--prometheus-collect-agent-stats` flag or `CODER_PROMETHEUS_COLLECT_AGENT_STATS` setting before they are available from the deployment. [docs/admin/integrations/prometheus.md:12-21](), [docs/admin/integrations/prometheus.md:105-112]()

The `metricsdocgen` scanner parses Go source to build metric documentation. Its configured scan roots are `agent`, `aibridge`, `coderd`, `enterprise`, `provisionerd`, and `tailnet`; it excludes test files and specified subtrees. It also searches `cli` and the scan roots for registerer wrappers so it can resolve metric name prefixes. The scanner deduplicates metrics by name, sorts them, and writes Prometheus text exposition format. [scripts/metricsdocgen/scanner/scanner.go:27-67](), [scripts/metricsdocgen/scanner/scanner.go:122-152](), [scripts/metricsdocgen/scanner/scanner.go:171-208]()

The generated metrics include counters, gauges, histograms, and summaries, with `HELP` and `TYPE` metadata. The sample output illustrates agent statistics such as connection counts and latency, plus Go runtime metrics. [scripts/metricsdocgen/scanner/scanner.go:69-85](), [scripts/metricsdocgen/metrics:1-14](), [scripts/metricsdocgen/metrics:39-53]()

Notification instrumentation is exposed through `notifications.NewMetrics(reg)`. Tests assert metrics including `coderd_notifications_dispatch_attempts_total`, `coderd_notifications_retry_count`, `coderd_notifications_queued_seconds`, `coderd_notifications_dispatcher_send_seconds`, `coderd_notifications_inflight_dispatches`, and `coderd_notifications_pending_updates`. [coderd/notifications/metrics_test.go:30-40](), [coderd/notifications/metrics_test.go:80-166]()

### Metrics documentation flow

**Diagram: Source metrics to operator-facing documentation**

```mermaid
flowchart LR
  GoSources["Go source files"] --> Scanner["metricsdocgen scanner"]
  Scanner --> Generated["scripts/metricsdocgen/generated_metrics"]
  Generated --> Docs["Prometheus metrics documentation"]
  Deployment["Coder deployment"] --> Endpoint["Prometheus HTTP endpoint"]
  Endpoint --> Prometheus["Prometheus scraper"]
```

Sources: [scripts/metricsdocgen/scanner/scanner.go:27-36](), [scripts/metricsdocgen/scanner/scanner.go:122-149](), [docs/admin/integrations/prometheus.md:12-21](), [docs/admin/integrations/prometheus.md:105-114]()

### Metric scope and operational notes

| Area | Behavior documented in the supplied sources |
|---|---|
| Prometheus listener | Enabled by flag or environment variable; documented default address is `localhost:2112`. [docs/admin/integrations/prometheus.md:12-21]() |
| Agent statistics | Deployment collection is opt-in; the documentation says the metrics are always available from the agent. [docs/admin/integrations/prometheus.md:105-112]() |
| Scanner scope | Scans the six configured roots, while prefix resolution also scans `cli`. [scripts/metricsdocgen/scanner/scanner.go:27-36](), [scripts/metricsdocgen/scanner/scanner.go:63-67]() |
| Scanner output | Deduplicates by metric name, sorts names, and writes exposition output. [scripts/metricsdocgen/scanner/scanner.go:134-149]() |
| Notifications | Tests cover dispatch counters, retry counts, queue and send durations, and dispatch/update gauges. [coderd/notifications/metrics_test.go:80-166]() |

Sources: [docs/admin/integrations/prometheus.md:12-21](), [docs/admin/integrations/prometheus.md:105-112](), [scripts/metricsdocgen/scanner/scanner.go:27-67](), [scripts/metricsdocgen/scanner/scanner.go:134-149](), [coderd/notifications/metrics_test.go:80-166]()

## 2. Telemetry Reporting

`telemetry.Options` supplies the reporter’s configuration, including a database store, logger, destination URL, deployment identity and snapshot frequency. `New` defaults a missing clock to a real clock and a zero snapshot frequency to `DefaultSnapshotFrequency` (30 minutes). It derives `/snapshot` and `/deployment` URLs, creates a `remoteReporter`, and starts its snapshotter goroutine. [coderd/telemetry/telemetry.go:42-48](), [coderd/telemetry/telemetry.go:50-76](), [coderd/telemetry/telemetry.go:78-109]()

`Reporter` defines `Report`, `Enabled`, and `Close`. `remoteReporter.Report` launches asynchronous work; `reportSync` adds the deployment ID to the snapshot, JSON-encodes it, and sends an HTTP `POST` to the snapshot URL with the `X-Coder-Version` header. Network errors and non-accepted responses are logged at debug level rather than returned to the caller. The constructor’s comment states that data is anonymized before sending. [coderd/telemetry/telemetry.go:78-80](), [coderd/telemetry/telemetry.go:117-126](), [coderd/telemetry/telemetry.go:142-176]()

`Close` is idempotent: it records a shutdown time, submits a final deployment report when telemetry is enabled, and cancels the reporter context. `RecordTelemetryStatus` reads the persisted telemetry setting and is documented to return a snapshot when telemetry changes from enabled to disabled. [coderd/telemetry/telemetry.go:178-203](), [coderd/telemetry/telemetry.go:205-218]()

### Telemetry reporting flow

**Diagram: `telemetry.New` to remote snapshot submission**

```mermaid
flowchart LR
  Options["telemetry.Options"] --> New["telemetry.New"]
  New --> Reporter["remoteReporter"]
  New --> Snapshotter["runSnapshotter"]
  Caller["Caller"] --> Report["remoteReporter.Report"]
  Report --> Sync["remoteReporter.reportSync"]
  Sync --> SnapshotURL["/snapshot HTTP POST"]
  Sync --> Version["X-Coder-Version"]
  Close["remoteReporter.Close"] --> Final["reportWithDeployment"]
  Final --> DeploymentURL["/deployment"]
```

Sources: [coderd/telemetry/telemetry.go:42-48](), [coderd/telemetry/telemetry.go:78-109](), [coderd/telemetry/telemetry.go:142-176](), [coderd/telemetry/telemetry.go:178-193]()

### Snapshot contents and persistence

The provided telemetry test constructs database records for users, organizations, API keys, provisioner jobs, templates, template versions, workspaces, workspace builds, resources, agents, apps, groups, licenses, proxies, and agent statistics. It also creates AI Bridge interception and token-usage records, demonstrating that these data types participate in the snapshot test scenario. This test excerpt does not establish the complete production snapshot schema or every conversion path. [coderd/telemetry/telemetry_test.go:61-103](), [coderd/telemetry/telemetry_test.go:110-180](), [coderd/telemetry/telemetry_test.go:183-203]()

Sources: [coderd/telemetry/telemetry_test.go:61-103](), [coderd/telemetry/telemetry_test.go:110-180](), [coderd/telemetry/telemetry_test.go:183-203]()

## 3. Insights and Metrics Cache

The available sources show agent-stat metric examples for startup-script duration, connection count and latency, reachable peers, bytes transferred, and session counts. The Prometheus guide documents that deployment-side `coderd_agentstats_*` metrics are gated by the agent-stats collection setting. [scripts/metricsdocgen/metrics:1-38](), [docs/admin/integrations/prometheus.md:105-112]()

The supplied files do not include the implementation of insights aggregation or `metricscache`; they therefore do not support claims about cache data structures, refresh intervals, query paths, or invalidation behavior. The telemetry test does show persisted workspace-agent statistics being seeded as part of a snapshot test, but that is not enough to infer the cache implementation. [coderd/telemetry/telemetry_test.go:155-163]()

| Observable data in supplied sources | Example |
|---|---|
| Agent startup and connection | Startup-script seconds, connection count, median latency. [scripts/metricsdocgen/metrics:6-14]() |
| Network and peer state | Reachable peers and RX/TX bytes. [scripts/metricsdocgen/metrics:15-20](), [scripts/metricsdocgen/metrics:36-38]() |
| Agent sessions | Counts by app or connection type. [scripts/metricsdocgen/metrics:21-34]() |
| Persisted agent statistics in telemetry test setup | Median connection latency and session counts. [coderd/telemetry/telemetry_test.go:155-163]() |

Sources: [scripts/metricsdocgen/metrics:1-38](), [docs/admin/integrations/prometheus.md:105-112](), [coderd/telemetry/telemetry_test.go:155-163]()

## 4. Notifications Subsystem

Notifications are emitted in response to internal events to alert affected users. Documented examples include workspace lifecycle events, account events, and template events; available events can vary between versions. Delivery methods include the dashboard Inbox, SMTP, and webhook.

### 4.1 Events and templates

`coderd/notifications/events.go` defines UUID constants mapped to rows in the `notification_templates` table. The constants group workspace, account, template, prebuild, notification, chat, and AI cost-control events. [coderd/notifications/events.go:5-8](), [coderd/notifications/events.go:9-70]()

| Category | Example symbol | UUID |
|---|---|---|
| Workspace | `TemplateWorkspaceDeleted` | `f517da0b-cdc9-410f-ab89-a86107c420ed` [coderd/notifications/events.go:9-22]() |
| Account | `TemplateUserAccountCreated` | `4e19c0ac-94e1-4532-9515-d1801aa283b2` [coderd/notifications/events.go:24-35]() |
| Template | `TemplateTemplateDeleted` | `29a09665-2a4c-403f-9648-54301670e7be` [coderd/notifications/events.go:37-44]() |
| AI cost control | `TemplateAIBudgetWarningUser` | `b5db9597-de2a-4dea-87e9-25cee6906b86` [coderd/notifications/events.go:63-70]() |

Sources: [coderd/notifications/events.go:5-70]()

### 4.2 Manager and dispatch lifecycle

The notification manager test exercises a store-backed round trip: it creates a manager with handlers, enqueues messages through `NewStoreEnqueuer`, runs the manager, and checks that dispatch results are reflected in message status. In the tested scenario, successful messages reach `sent` status and failed dispatches reach `temporary_failure` status. [coderd/notifications/notifications_test.go:63-88](), [coderd/notifications/notifications_test.go:92-127]()

The metrics tests configure a manager with short fetch, retry, and store-sync intervals, register SMTP and Inbox handlers, enqueue a notification, and assert metric series for dispatch attempts, retries, queue duration, dispatcher send duration, in-flight dispatches, pending updates, and synchronized updates. [coderd/notifications/metrics_test.go:30-69](), [coderd/notifications/metrics_test.go:73-166]()

Sources: [coderd/notifications/notifications_test.go:63-127](), [coderd/notifications/metrics_test.go:30-69](), [coderd/notifications/metrics_test.go:73-166]()

### 4.3 Enqueuing and delivery methods

`NewStoreEnqueuer` is used in the tests to enqueue notifications for a user from a template identifier and template data. The notification configuration selects a delivery method; the test wires handlers by `database.NotificationMethod` and includes an Inbox handler alongside the selected SMTP or fake handler. [coderd/notifications/notifications_test.go:71-88](), [coderd/notifications/notifications_test.go:90-98](), [coderd/notifications/notifications_test.go:148-177]()

The administration guide documents SMTP and webhook as configurable global delivery methods, with dashboard Inbox enabled by default. SMTP requires a sender address and smarthost; the guide also documents optional authentication and TLS settings. The supplied notification test constructs an SMTP handler with `dispatch.NewSMTPHandler` and verifies delivery through a mock SMTP server. [coderd/notifications/notifications_test.go:138-159](), [coderd/notifications/notifications_test.go:179-190]()

### Notification event-to-dispatch flow

**Diagram: Enqueue, manager processing, and handler dispatch**

```mermaid
flowchart LR
  Event["Internal notification event"] --> Enqueue["notifications.NewStoreEnqueuer.Enqueue()"]
  Enqueue --> Store["database.Store"]
  Store -- "Acquired by fetcher" --> Manager["notifications.NewManager"]
  Manager -- "Starts goroutines" --> Run["Manager.Run()"]
  Run -- "Dispatches to" --> HandlerMap["Manager.WithHandlers()"]
  HandlerMap -- "SMTP method" --> SMTP["dispatch.NewSMTPHandler()"]
  HandlerMap -- "Webhook method" --> Webhook["dispatch.NewWebhookHandler()"]
  HandlerMap -- "Inbox method" --> Inbox["Inbox handler"]
  HandlerMap -- "Updates" --> Status["Notification message status"]
  Manager -- "Reports to" --> Metrics["notifications.NewMetrics()"]
```

Sources: [coderd/notifications/events.go:9-70](), [coderd/notifications/notifications_test.go:63-98](), [coderd/notifications/notifications_test.go:148-177](), [coderd/notifications/metrics_test.go:30-69]()

### 4.4 Retry and instrumentation signals

The metrics tests define dispatch outcomes for success, temporary failure, and permanent failure. They check that retries contribute to `coderd_notifications_retry_count`, while `coderd_notifications_dispatch_attempts_total` is labeled by method, template ID, and result. Queue and send duration histograms are tested as non-zero after dispatch; the tests note that in-flight and pending-update gauges require dedicated timing-sensitive assertions. [coderd/notifications/metrics_test.go:80-115](), [coderd/notifications/metrics_test.go:116-164]()

The round-trip test verifies that dispatch results are synchronized back to persistent notification message status. SMTP testing uses a mock server and checks that the expected sender and recipient appear in the delivered message. [coderd/notifications/notifications_test.go:108-127](), [coderd/notifications/notifications_test.go:179-190]()

Sources: [coderd/notifications/metrics_test.go:80-164](), [coderd/notifications/notifications_test.go:108-127](), [coderd/notifications/notifications_test.go:179-190]()

---

# Page: Workspaces, Templates and Provisioning

# Workspaces, Templates and Provisioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/autobuild/lifecycle_executor.go](coderd/autobuild/lifecycle_executor.go)
- [coderd/autobuild/lifecycle_executor_test.go](coderd/autobuild/lifecycle_executor_test.go)
- [coderd/coderdtest/coderdtest.go](coderd/coderdtest/coderdtest.go)
- [coderd/database/queries/provisionerjobs.sql](coderd/database/queries/provisionerjobs.sql)
- [coderd/database/queries/workspaces.sql](coderd/database/queries/workspaces.sql)
- [coderd/provisionerjobs.go](coderd/provisionerjobs.go)
- [coderd/provisionerjobs_test.go](coderd/provisionerjobs_test.go)
- [coderd/workspacebuilds.go](coderd/workspacebuilds.go)
- [coderd/workspacebuilds_test.go](coderd/workspacebuilds_test.go)
- [coderd/workspaces.go](coderd/workspaces.go)
- [coderd/workspaces_test.go](coderd/workspaces_test.go)
- [codersdk/provisionerdaemons.go](codersdk/provisionerdaemons.go)
- [codersdk/workspacebuilds.go](codersdk/workspacebuilds.go)
- [codersdk/workspaces.go](codersdk/workspaces.go)
- [docs/reference/api/builds.md](docs/reference/api/builds.md)
- [docs/reference/api/organizations.md](docs/reference/api/organizations.md)
- [docs/reference/api/templates.md](docs/reference/api/templates.md)
- [docs/reference/api/workspaces.md](docs/reference/api/workspaces.md)
- [enterprise/coderd/workspaces_test.go](enterprise/coderd/workspaces_test.go)

</details>





## Purpose and scope

This page summarizes how workspace and template concepts relate to build records, provisioning jobs, and scheduled lifecycle actions. It is an overview; implementation details are covered in the child pages linked below. The SDK models a workspace as a template deployment, and the API exposes workspace metadata and build records through separate handlers. [codersdk/workspaces.go:30-32]() [coderd/workspaces.go:63-73]() [coderd/workspacebuilds.go:43-56]()

Sources: [codersdk/workspaces.go:30-32](), [coderd/workspaces.go:63-73](), [coderd/workspacebuilds.go:43-56]()

---

## Workspace Lifecycle Overview

A workspace is associated with an owner, organization, and template; its SDK representation includes the latest build, health, scheduling fields, and whether it is a prebuild. [codersdk/workspaces.go:30-82]() Workspace builds record a transition such as `start`, `stop`, or `delete`; the workspace-build API returns build data together with related job and template-version information. [codersdk/workspaces.go:120-127]() [coderd/workspacebuilds.go:51-107]()

The control plane provides handlers for workspace metadata and build records. The workspace list query joins workspace data to the latest build and uses build status and transition to derive workspace status filters. [coderd/workspaces.go:63-73]() [coderd/workspaces.go:171-195]() [coderd/database/queries/workspaces.sql:100-121]() [coderd/database/queries/workspaces.sql:167-212]()

**Diagram: Workspace lifecycle concepts mapped to code entities**

```mermaid
graph LR
  Workspace["Workspace"]
  SDKModel["codersdk.Workspace"]
  WorkspaceAPI["API.workspace (GET /api/v2/workspaces/{workspace})"]
  Build["Workspace build"]
  BuildModel["codersdk.WorkspaceBuild"]
  BuildAPI["API.workspaceBuild (GET /api/v2/workspacebuilds/{workspacebuild})"]
  Query["GetWorkspaces (coderd/database/queries/workspaces.sql)"]
  Transition["start / stop / delete"]

  Workspace --> SDKModel
  Workspace --> WorkspaceAPI
  Workspace --> Build
  Build --> BuildModel
  Build --> BuildAPI
  Build --> Transition
  Query --> Workspace
```

The diagram connects user-facing workspace and build concepts to SDK models, API handlers, and the `GetWorkspaces` database query. [codersdk/workspaces.go:30-32]() [codersdk/workspaces.go:120-127]() [coderd/workspaces.go:63-73]() [coderd/workspacebuilds.go:43-56]() [coderd/database/queries/workspaces.sql:100-121]()

Sources: [codersdk/workspaces.go:30-32](), [codersdk/workspaces.go:120-127](), [coderd/workspaces.go:63-73](), [coderd/workspaces.go:171-195](), [coderd/workspacebuilds.go:43-56](), [coderd/database/queries/workspaces.sql:100-121](), [coderd/database/queries/workspaces.sql:167-212]()

For details, see [Workspace & Build APIs](#3.1).

---

## Templates and Template Versions

Workspace creation uses a template or a specific template version, but not both; when the request specifies a template ID, the active template version is used. [docs/reference/api/workspaces.md:22-26]() The workspace SDK model carries template identity and active-version information, while build records are associated with a template version. [codersdk/workspaces.go:42-50]() [coderd/workspacebuilds.go:65-80]()

The template API reference describes organization-scoped template listing and fields such as active version, provisioning type, and scheduling settings. [docs/reference/api/templates.md:8-24]() For details on template APIs, versions, composition, and examples, see [Templates and Template Builder](#3.2).

**Diagram: Template selection and workspace build entities**

```mermaid
graph LR
  Template["Template"]
  TemplateAPI["GET /api/v2/organizations/{organization}/templates"]
  Version["Template version"]
  CreateRequest["codersdk.CreateWorkspaceRequest"]
  Workspace["codersdk.Workspace"]
  Build["Workspace build"]
  Job["Provisioner job"]

  TemplateAPI --> Template
  Template --> Version
  CreateRequest -->|"template_id or template_version_id"| Version
  Version --> Build
  Build --> Job
  Workspace --> Build
```

This diagram maps template selection to the request and build entities documented by the API and represented in the workspace-build handler. [docs/reference/api/templates.md:8-24]() [docs/reference/api/workspaces.md:22-26]() [coderd/workspacebuilds.go:65-80]()

Sources: [docs/reference/api/workspaces.md:22-26](), [codersdk/workspaces.go:42-50](), [coderd/workspacebuilds.go:65-80](), [docs/reference/api/templates.md:8-24]()

---

## Provisioner Subsystem Overview

Workspace builds are linked to provisioner jobs: the workspace-build API loads job and template-version data when preparing a build response. [coderd/workspacebuilds.go:65-80]() The API’s workspace and build packages import `provisionerjobs` and `provisionerdserver`, reflecting the control plane’s connection to job storage and provisioner dispatch. [coderd/workspaces.go:23-46]() [coderd/workspacebuilds.go:23-38]()

The repository’s test harness can start an in-memory provisioner daemon and includes the `provisioner/echo` implementation and `provisionersdk` protocol packages. [coderd/coderdtest/coderdtest.go:103-108]() [coderd/coderdtest/coderdtest.go:159-166]() For implementation details, see [Provisioner Subsystem](#3.3).

**Diagram: Provisioning concepts mapped to code entities**

```mermaid
graph LR
  WorkspaceBuild["Workspace build"]
  ProvisionerJobs["database/provisionerjobs"]
  Dispatch["provisionerdserver"]
  Runner["provisionerd"]
  Protocol["provisionersdk/proto"]
  Echo["provisioner/echo"]

  WorkspaceBuild --> ProvisionerJobs
  ProvisionerJobs --> Dispatch
  Dispatch --> Runner
  Runner --> Protocol
  Runner --> Echo
```

The diagram shows the code entities associated with workspace-build job data and the provisioner components visible in the API packages and test harness. [coderd/workspacebuilds.go:23-38]() [coderd/workspacebuilds.go:65-80]() [coderd/coderdtest/coderdtest.go:103-108]()

Sources: [coderd/workspaces.go:23-46](), [coderd/workspacebuilds.go:23-38](), [coderd/workspacebuilds.go:65-80](), [coderd/coderdtest/coderdtest.go:103-108](), [coderd/coderdtest/coderdtest.go:159-166]()

---

## Autobuild and Lifecycle Management

`autobuild.Executor` handles scheduled workspace start and stop actions. It consumes ticks, runs lifecycle work, records execution duration, and can send per-run transition and error statistics. [coderd/autobuild/lifecycle_executor.go:37-68]() [coderd/autobuild/lifecycle_executor.go:109-135]() Before automated work, it checks for a provisioner daemon that is active and suitable for the organization and requested tags. [coderd/autobuild/lifecycle_executor.go:137-168]()

For details on the executor, schedules, quotas, and workspace/build APIs, see [Workspace & Build APIs](#3.1).

Sources: [coderd/autobuild/lifecycle_executor.go:37-68](), [coderd/autobuild/lifecycle_executor.go:109-135](), [coderd/autobuild/lifecycle_executor.go:137-168]()

---

## Prebuilt Workspaces

The workspace SDK model identifies prebuilt workspaces with `IsPrebuild` and describes the transition from a prebuild to a regular workspace after it is claimed. [codersdk/workspaces.go:76-82]() Prebuild presets, reconciliation, claiming, membership, and metrics are covered in [Prebuilt Workspaces](#3.4).

Sources: [codersdk/workspaces.go:76-82]()

---

## Summary Table: Concepts and Key Code Locations

| Concept | Role in the lifecycle | Key code location |
|---|---|---|
| Workspace | Template deployment with owner, organization, build, health, and schedule fields. [codersdk/workspaces.go:30-82]() | `codersdk.Workspace` [codersdk/workspaces.go:30-32]() |
| Workspace build | Records a workspace transition and is returned with related job and template-version data. [codersdk/workspaces.go:120-127]() [coderd/workspacebuilds.go:65-107]() | `API.workspaceBuild` [coderd/workspacebuilds.go:51-56]() |
| Template | Workspace creation can select a template or a template version. [docs/reference/api/workspaces.md:22-26]() | Templates API reference [docs/reference/api/templates.md:8-24]() |
| Provisioner job | Build response data includes its associated job and template version. [coderd/workspacebuilds.go:65-80]() | `provisionerjobs` [coderd/workspacebuilds.go:23-38]() |
| Autobuild executor | Processes lifecycle ticks and reports transitions, errors, and duration. [coderd/autobuild/lifecycle_executor.go:109-135]() | `autobuild.Executor` [coderd/autobuild/lifecycle_executor.go:37-68]() |
| Prebuilt workspace | A workspace model marked by `IsPrebuild`, which changes after claiming. [codersdk/workspaces.go:76-82]() | `codersdk.Workspace.IsPrebuild` [codersdk/workspaces.go:76-82]() |

Sources: [codersdk/workspaces.go:30-82](), [codersdk/workspaces.go:120-127](), [docs/reference/api/workspaces.md:22-26](), [docs/reference/api/templates.md:8-24](), [coderd/workspacebuilds.go:23-38](), [coderd/workspacebuilds.go:65-107](), [coderd/autobuild/lifecycle_executor.go:37-68](), [coderd/autobuild/lifecycle_executor.go:109-135]()

---

## Navigation to Child Pages

- For workspace and build handlers, `wsbuilder`, dynamic parameters, lifecycle execution, schedules, and quotas, see [Workspace & Build APIs](#3.1).
- For template and template-version APIs, template composition, and examples, see [Templates and Template Builder](#3.2).
- For job dispatch, provisioner runners and protocols, and provisioning implementations, see [Provisioner Subsystem](#3.3).
- For prebuild presets, reconciliation, claiming, membership, and metrics, see [Prebuilt Workspaces](#3.4).

Sources: [coderd/workspaces.go:63-73](), [coderd/workspacebuilds.go:43-56](), [coderd/autobuild/lifecycle_executor.go:109-135](), [codersdk/workspaces.go:76-82]()

---

# Page: Workspace & Build APIs

# Workspace & Build APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archive/fs/zip.go](archive/fs/zip.go)
- [coderd/autobuild/lifecycle_executor.go](coderd/autobuild/lifecycle_executor.go)
- [coderd/autobuild/lifecycle_executor_test.go](coderd/autobuild/lifecycle_executor_test.go)
- [coderd/coderdtest/coderdtest.go](coderd/coderdtest/coderdtest.go)
- [coderd/coderdtest/dynamicparameters.go](coderd/coderdtest/dynamicparameters.go)
- [coderd/coderdtest/stream.go](coderd/coderdtest/stream.go)
- [coderd/database/queries/provisionerjobs.sql](coderd/database/queries/provisionerjobs.sql)
- [coderd/database/queries/workspaces.sql](coderd/database/queries/workspaces.sql)
- [coderd/dynamicparameters/error.go](coderd/dynamicparameters/error.go)
- [coderd/dynamicparameters/presets.go](coderd/dynamicparameters/presets.go)
- [coderd/dynamicparameters/render.go](coderd/dynamicparameters/render.go)
- [coderd/dynamicparameters/rendermock/rendermock.go](coderd/dynamicparameters/rendermock/rendermock.go)
- [coderd/dynamicparameters/resolver.go](coderd/dynamicparameters/resolver.go)
- [coderd/dynamicparameters/resolver_test.go](coderd/dynamicparameters/resolver_test.go)
- [coderd/dynamicparameters/static.go](coderd/dynamicparameters/static.go)
- [coderd/dynamicparameters/tags.go](coderd/dynamicparameters/tags.go)
- [coderd/dynamicparameters/tags_internal_test.go](coderd/dynamicparameters/tags_internal_test.go)
- [coderd/files/cache.go](coderd/files/cache.go)
- [coderd/files/cache_internal_test.go](coderd/files/cache_internal_test.go)
- [coderd/files/cache_test.go](coderd/files/cache_test.go)
- [coderd/files/closer.go](coderd/files/closer.go)
- [coderd/httpapi/httperror/doc.go](coderd/httpapi/httperror/doc.go)
- [coderd/httpapi/httperror/wsbuild.go](coderd/httpapi/httperror/wsbuild.go)
- [coderd/parameters.go](coderd/parameters.go)
- [coderd/parameters_test.go](coderd/parameters_test.go)
- [coderd/provisionerjobs.go](coderd/provisionerjobs.go)
- [coderd/provisionerjobs_test.go](coderd/provisionerjobs_test.go)
- [coderd/util/lazy/valuewitherror.go](coderd/util/lazy/valuewitherror.go)
- [coderd/util/lazy/valuewitherror_test.go](coderd/util/lazy/valuewitherror_test.go)
- [coderd/workspacebuilds.go](coderd/workspacebuilds.go)
- [coderd/workspacebuilds_test.go](coderd/workspacebuilds_test.go)
- [coderd/workspaces.go](coderd/workspaces.go)
- [coderd/workspaces_test.go](coderd/workspaces_test.go)
- [coderd/wsbuilder/wsbuilder.go](coderd/wsbuilder/wsbuilder.go)
- [coderd/wsbuilder/wsbuilder_test.go](coderd/wsbuilder/wsbuilder_test.go)
- [codersdk/parameters.go](codersdk/parameters.go)
- [codersdk/provisionerdaemons.go](codersdk/provisionerdaemons.go)
- [codersdk/workspacebuilds.go](codersdk/workspacebuilds.go)
- [codersdk/workspaces.go](codersdk/workspaces.go)
- [docs/reference/api/builds.md](docs/reference/api/builds.md)
- [docs/reference/api/organizations.md](docs/reference/api/organizations.md)
- [docs/reference/api/templates.md](docs/reference/api/templates.md)
- [docs/reference/api/workspaces.md](docs/reference/api/workspaces.md)
- [enterprise/coderd/dynamicparameters_test.go](enterprise/coderd/dynamicparameters_test.go)
- [enterprise/coderd/parameters_test.go](enterprise/coderd/parameters_test.go)
- [enterprise/coderd/testdata/parameters/dynamic/main.tf](enterprise/coderd/testdata/parameters/dynamic/main.tf)
- [enterprise/coderd/testdata/parameters/dynamicimmutable/main.tf](enterprise/coderd/testdata/parameters/dynamicimmutable/main.tf)
- [enterprise/coderd/testdata/parameters/immutable/main.tf](enterprise/coderd/testdata/parameters/immutable/main.tf)
- [enterprise/coderd/testdata/parameters/none/main.tf](enterprise/coderd/testdata/parameters/none/main.tf)
- [enterprise/coderd/workspaces_test.go](enterprise/coderd/workspaces_test.go)

</details>



## 1. Overview and Purpose

This page covers the workspace and workspace-build HTTP handlers, the `wsbuilder.Builder` abstraction for constructing builds, dynamic-parameter integration, the autobuild lifecycle executor, and the scheduling and usage-check interfaces visible in the supplied source. Workspace and build responses are assembled from database records and related data, then converted to SDK types. [coderd/workspaces.go:73-169](), [coderd/workspacebuilds.go:51-108](), [coderd/wsbuilder/wsbuilder.go:44-97]()

Sources: [coderd/workspaces.go:73-169](), [coderd/workspacebuilds.go:51-108](), [coderd/wsbuilder/wsbuilder.go:44-97]()

## 2. Workspace HTTP Handlers

### 2.1 `API.workspace` Handler

`API.workspace` handles `GET /api/v2/workspaces/{workspace}`. It obtains the workspace and API key from request middleware, then parses `include_deleted` and `include_related`. If `include_related` is omitted, the handler requests all related data for backward compatibility; if present, it parses the requested related-data selection. [coderd/workspaces.go:63-75](), [coderd/workspaces.go:78-115]()

A deleted workspace returns HTTP 410 unless `include_deleted` is true. After loading data through `api.singleWorkspaceData`, the handler maps unauthorized template access to HTTP 403 and a missing requested build to HTTP 404. It then converts the workspace and writes the SDK response. [coderd/workspaces.go:95-133](), [coderd/workspaces.go:136-169]()

**Diagram: Workspace metadata request mapped to handler entities**

```mermaid
flowchart TD
  Request["GET /api/v2/workspaces/{workspace}"] --> Handler["API.workspace"]
  Handler --> Middleware["httpmw.WorkspaceParam"]
  Handler --> Related["wsrelated.All or wsrelated.Parse"]
  Handler --> Load["API.singleWorkspaceData"]
  Load --> Convert["convertWorkspace"]
  Convert --> Response["codersdk.Workspace"]
  Handler --> Deleted{"workspace.Deleted and include_deleted false"}
  Deleted -->|Yes| Gone["HTTP 410 Gone"]
  Deleted -->|No| Load
  Load --> Access{"Load error"}
  Access -->|Unauthorized template| Forbidden["HTTP 403 Forbidden"]
  Access -->|Build not found| NotFound["HTTP 404 Not Found"]
  Access -->|Other error| Internal["HTTP 500 Internal Server Error"]
```

Sources: [coderd/workspaces.go:63-75](), [coderd/workspaces.go:78-169]()

### 2.2 `API.workspaces` Handler

`API.workspaces` handles `GET /api/v2/workspaces`. It parses pagination, reads the `q` query parameter, and delegates query parsing and filter construction to `searchquery.Workspaces`. Invalid search expressions produce a bad-request response with validation errors. The endpoint’s documented search keys include owner, template, name, status, agent presence, dormant state, last-used bounds, health, and agent metadata. [coderd/workspaces.go:171-199]()

The list handler’s authorization path is covered by a test that asserts one `ResourceWorkspace` read-authorizer preparation per request; the test identifies the database authorization wrapper as the layer that performs the authorized workspace retrieval. [coderd/workspaces_test.go:58-100]()

Sources: [coderd/workspaces.go:171-199](), [coderd/workspaces_test.go:58-100]()

### 2.3 Build Handlers

`API.workspaceBuild` handles `GET /api/v2/workspacebuilds/{workspacebuild}`. It reads the build and workspace from request middleware, loads the build’s related data, and requires both a provisioner job and template version before calling `convertWorkspaceBuild`. It returns an internal error if loading or conversion fails, and a not-found response if either required record is absent. [coderd/workspacebuilds.go:43-108]()

`API.workspaceBuilds` handles `GET /api/v2/workspaces/{workspace}/builds`. It parses pagination and an optional RFC3339 `since` timestamp. The handler uses a database transaction to validate `after_id` and retrieve builds, then loads related data and converts the resulting build collection. [coderd/workspacebuilds.go:110-190](), [coderd/workspacebuilds.go:195-219]()

| Endpoint | Handler | Behavior visible in the supplied source |
|---|---|---|
| `GET /api/v2/workspacebuilds/{workspacebuild}` | `API.workspaceBuild` | Loads a build and its related job and template-version data, then converts it to the SDK representation. [coderd/workspacebuilds.go:43-108]() |
| `GET /api/v2/workspaces/{workspace}/builds` | `API.workspaceBuilds` | Supports pagination and `since`; validates `after_id` and retrieves builds inside a transaction. [coderd/workspacebuilds.go:110-190]() |

Sources: [coderd/workspacebuilds.go:43-108](), [coderd/workspacebuilds.go:110-219]()

## 3. Workspace Build Logic: `wsbuilder`

The `wsbuilder` package describes `Builder` as the common business-logic component for inserting a new workspace build. Its option methods return configured builder values, allowing callers to specify aspects of a build before invoking the build operation. [coderd/wsbuilder/wsbuilder.go:1-3](), [coderd/wsbuilder/wsbuilder.go:44-52]()

### 3.1 `Builder` Type

`Builder` holds the target `database.Workspace` and transition, version and provisioner-state targets, build parameters and secrets, initiator and reason, and a `UsageChecker`. It also keeps request/build context, a `database.Store`, a file-cache closer, and cached template, prior-build, parameter-rendering, and workspace-tag data. [coderd/wsbuilder/wsbuilder.go:53-97]()

The version target has three documented modes: the zero value uses the last build’s version, `ActiveVersion` selects the template’s active version, and `VersionID` selects a specific version. The state target supports using the last build’s state by default, sending explicit state with `State`, or omitting state with `Orphan`. [coderd/wsbuilder/wsbuilder.go:118-146](), [coderd/wsbuilder/wsbuilder.go:148-176]()

The visible fluent options also include `LogLevel`, `DeploymentValues`, and `Experiments`. The `Experiments` option copies the supplied slice before storing it. [coderd/wsbuilder/wsbuilder.go:178-197]()

| Concern | Builder field or option | Meaning documented in source |
|---|---|---|
| Workspace and transition | `workspace`, `trans` | Workspace receiving the build and its transition. [coderd/wsbuilder/wsbuilder.go:53-57]() |
| Template version | `version`, `VersionID`, `ActiveVersion` | Use the previous build’s version, the active version, or a specified version. [coderd/wsbuilder/wsbuilder.go:118-131](), [coderd/wsbuilder/wsbuilder.go:148-164]() |
| Provisioner state | `state`, `State`, `Orphan` | Use prior state by default, supply explicit state, or omit state. [coderd/wsbuilder/wsbuilder.go:133-146](), [coderd/wsbuilder/wsbuilder.go:166-176]() |
| Inputs and identity | `richParameterValues`, `secrets`, `initiator`, `reason` | Build inputs and the identity/reason associated with the build. [coderd/wsbuilder/wsbuilder.go:64-69]() |
| Usage policy | `usageChecker` | Interface used for build-usage checks. [coderd/wsbuilder/wsbuilder.go:53-68](), [coderd/wsbuilder/wsbuilder.go:99-116]() |
| Rendering/cache state | `parameterRender`, template and prior-build caches | Dependencies and cached data held during build construction. [coderd/wsbuilder/wsbuilder.go:75-91]() |

Sources: [coderd/wsbuilder/wsbuilder.go:44-97](), [coderd/wsbuilder/wsbuilder.go:118-197]()

### 3.2 Build Configuration and Usage Checks

`UsageChecker` defines `CheckBuildUsage`, which receives a context, store, template version, and transition, and returns a `UsageCheckResponse` containing a permission result and message. `NoopUsageChecker` implements the interface and permits the build. The supplied source excerpt establishes this interface and default implementation; it does not show the full `Builder.Build` implementation or its complete execution sequence. [coderd/wsbuilder/wsbuilder.go:99-116]()

`Builder` includes `richParameterValues`, `secrets`, a `dynamicparameters.Renderer`, and cached template-version parameter data. These fields show the parameter-rendering boundary within the builder, but the supplied excerpt does not include the renderer’s detailed validation or resolution behavior. [coderd/wsbuilder/wsbuilder.go:64-90]()

Sources: [coderd/wsbuilder/wsbuilder.go:64-90](), [coderd/wsbuilder/wsbuilder.go:99-116]()

## 4. Dynamic Parameters

The builder imports `coderd/dynamicparameters` and stores a `dynamicparameters.Renderer` alongside rich parameter values and cached template-version parameter data. This connects parameter rendering to build construction. The supplied source excerpts do not expose the renderer implementation, endpoint behavior for dynamic parameters, or detailed parameter validation rules. [coderd/wsbuilder/wsbuilder.go:21-40](), [coderd/wsbuilder/wsbuilder.go:64-90]()

The workspace-creation API reference shows request fields for `rich_parameter_values`, secrets, template or template-version selection, and a template-version preset. It documents that a create request specifies either a template ID or a template-version ID, not both; a template ID selects the template’s active version. [docs/reference/api/workspaces.md:20-53]()

Sources: [coderd/wsbuilder/wsbuilder.go:21-40](), [coderd/wsbuilder/wsbuilder.go:64-90](), [docs/reference/api/workspaces.md:20-53]()

## 5. Autobuild Lifecycle Executor

### 5.1 `autobuild.Executor` Structure

`autobuild.Executor` is documented as automatically starting or stopping workspaces. Its dependencies include a `database.Store`, pubsub, file cache, template-schedule and authorization stores, an auditor, a build-usage checker, a tick channel, a notifications enqueuer, and workspace-builder metrics. `NewExecutor` initializes the executor with an autostart-scoped authorization context and registers the `coderd_lifecycle_autobuild_execution_duration_seconds` histogram. [coderd/autobuild/lifecycle_executor.go:37-57](), [coderd/autobuild/lifecycle_executor.go:70-100]()

`hasValidProvisioner` queries provisioner daemons for the workspace’s organization and requested tags. It considers a daemon valid when it has a `LastSeenAt` value whose age at the evaluated time is no greater than `provisionerdserver.StaleInterval`. [coderd/autobuild/lifecycle_executor.go:137-168]()

Sources: [coderd/autobuild/lifecycle_executor.go:37-100](), [coderd/autobuild/lifecycle_executor.go:137-168]()

### 5.2 Run Lifecycle

`Run` starts a background worker that waits for either context cancellation or a value from the tick channel. For each tick, it calls `runOnce`, observes the elapsed execution duration, optionally sends the resulting `Stats` to the configured stats channel, and logs run statistics. It exits when the context is canceled or the tick channel is closed. [coderd/autobuild/lifecycle_executor.go:102-135]()

`Stats` records transitions and errors keyed by workspace UUID, plus elapsed time. `runOnce` initializes those maps and truncates the tick time to the minute; the visible source also notes that workspace TTL is stored at workspace level while a build deadline is stored at build level. [coderd/autobuild/lifecycle_executor.go:63-68](), [coderd/autobuild/lifecycle_executor.go:170-184]()

**Diagram: Tick execution mapped to lifecycle code entities**

```mermaid
flowchart TD
  Tick["Executor.tick"] --> Run["Executor.Run"]
  Run --> Once["Executor.runOnce"]
  Once --> Provisioner["Executor.hasValidProvisioner"]
  Once --> Stats["autobuild.Stats"]
  Run --> Metric["autobuildExecutionDuration"]
  Run --> Optional["Executor.statsCh"]
  Once --> Store["database.Store"]
  Provisioner --> Daemons["GetProvisionerDaemonsByOrganization"]
```

Sources: [coderd/autobuild/lifecycle_executor.go:63-71](), [coderd/autobuild/lifecycle_executor.go:102-135](), [coderd/autobuild/lifecycle_executor.go:137-184]()

The lifecycle-executor tests exercise scheduled autostart by creating a workspace with an autostart schedule, stopping it, advancing the ticker, and asserting that the resulting transition is a start with an autostart build reason. A separate test exercises multiple executors sharing a database and pubsub and expects only one transition for the tick. [coderd/autobuild/lifecycle_executor_test.go:46-90](), [coderd/autobuild/lifecycle_executor_test.go:92-163]()

Sources: [coderd/autobuild/lifecycle_executor_test.go:46-90](), [coderd/autobuild/lifecycle_executor_test.go:92-163]()

## 6. Schedules and Quotas

### 6.1 Scheduling

The workspace API package imports `schedule` and `schedule/cron`, and the workspace-creation API request exposes an `autostart_schedule` field. The executor accepts ticks and runs lifecycle processing for each tick. The supplied excerpts establish these integration points, but do not show the full schedule parsing, autostop selection, or deadline-calculation implementation. [coderd/workspaces.go:33-45](), [coderd/autobuild/lifecycle_executor.go:102-135](), [docs/reference/api/workspaces.md:27-53]()

Sources: [coderd/workspaces.go:33-45](), [coderd/autobuild/lifecycle_executor.go:102-135](), [docs/reference/api/workspaces.md:27-53]()

### 6.2 Usage Checks

`wsbuilder.UsageChecker` is the build-usage policy interface. A check receives the template version and transition and returns whether the operation is permitted, with an optional message. `NoopUsageChecker` returns `Permitted: true`; the supplied excerpts do not show the enterprise implementation or the full call site where a configured checker is invoked. [coderd/wsbuilder/wsbuilder.go:99-116]()

The lifecycle executor also stores a pointer to a `wsbuilder.UsageChecker`, showing that the checker is available to lifecycle-triggered build processing. The provided executor excerpt does not show how that dependency is consumed later in the execution path. [coderd/autobuild/lifecycle_executor.go:37-55]()

Sources: [coderd/wsbuilder/wsbuilder.go:99-116](), [coderd/autobuild/lifecycle_executor.go:37-55]()

## 7. Data Flow Summary

A workspace metadata request enters `API.workspace`, loads workspace and selected related data, and converts the result to an SDK workspace. A build lookup enters one of the build handlers and converts build data after loading associated records. The `wsbuilder` package provides the shared build-construction abstraction, while the autobuild executor runs lifecycle processing on ticks. [coderd/workspaces.go:73-169](), [coderd/workspacebuilds.go:51-108](), [coderd/workspacebuilds.go:122-219](), [coderd/wsbuilder/wsbuilder.go:44-52](), [coderd/autobuild/lifecycle_executor.go:102-135]()

**Diagram: API and lifecycle concepts mapped to code entities**

```mermaid
flowchart LR
  Client["codersdk client"] --> WorkspaceAPI["API.workspace"]
  Client --> BuildAPI["API.workspaceBuild"]
  Client --> BuildsAPI["API.workspaceBuilds"]
  WorkspaceAPI --> Related["wsrelated"]
  WorkspaceAPI --> Convert["convertWorkspace"]
  BuildAPI --> BuildData["API.workspaceBuildsData"]
  BuildAPI --> BuildConvert["API.convertWorkspaceBuild"]
  BuildsAPI --> Store["database.Store"]
  BuildsAPI --> BuildCollection["API.convertWorkspaceBuilds"]
  Lifecycle["autobuild.Executor"] --> Tick["Executor.tick"]
  Tick --> RunOnce["Executor.runOnce"]
  RunOnce --> Checker["wsbuilder.UsageChecker"]
  RunOnce --> Builder["wsbuilder.Builder"]
```

Sources: [coderd/workspaces.go:73-169](), [coderd/workspacebuilds.go:51-108](), [coderd/workspacebuilds.go:122-219](), [coderd/wsbuilder/wsbuilder.go:44-52](), [coderd/autobuild/lifecycle_executor.go:37-55](), [coderd/autobuild/lifecycle_executor.go:102-135]()

## 8. Key Code Entities and Their Relations

The API handlers, builder, and lifecycle executor are separate code entities with distinct responsibilities. The builder’s declared role is common build-insertion business logic; the executor’s declared role is automatic workspace start/stop processing. [coderd/workspaces.go:63-73](), [coderd/workspacebuilds.go:43-51](), [coderd/wsbuilder/wsbuilder.go:1-3](), [coderd/autobuild/lifecycle_executor.go:37-38]()

**Diagram: Core types and declared relationships**

```mermaid
classDiagram
  class API {
    +workspace(rw, r)
    +workspaces(rw, r)
    +workspaceBuild(rw, r)
    +workspaceBuilds(rw, r)
  }

  class Builder {
    +VersionID(v) Builder
    +ActiveVersion() Builder
    +State(state) Builder
    +Orphan() Builder
  }

  class Executor {
    +Run()
    +runOnce(t) Stats
    +hasValidProvisioner(ctx, tx, t, ws, tags) bool
  }

  class UsageChecker {
    +CheckBuildUsage(ctx, store, templateVersion, transition) UsageCheckResponse
  }

  API --> Builder : build construction package
  Builder --> UsageChecker : stores checker
  Executor --> UsageChecker : stores checker pointer
  API --> Store : reads workspace and build data
  Executor --> Store : checks provisioner availability
```

Sources: [coderd/workspaces.go:63-73](), [coderd/workspaces.go:171-199](), [coderd/workspacebuilds.go:43-51](), [coderd/workspacebuilds.go:110-122](), [coderd/wsbuilder/wsbuilder.go:44-52](), [coderd/wsbuilder/wsbuilder.go:99-116](), [coderd/autobuild/lifecycle_executor.go:37-71](), [coderd/autobuild/lifecycle_executor.go:137-168]()

## 9. Important Notes

- Workspace listing uses `searchquery.Workspaces` to construct filters, and a regression test guards against preparing the `ResourceWorkspace` read authorizer more than once for a list request. [coderd/workspaces.go:184-199](), [coderd/workspaces_test.go:58-100]()
- The workspace query uses a lateral subquery to select the latest build by descending `build_number`, and uses its job status and transition when applying workspace status filters. [coderd/database/queries/workspaces.sql:100-158](), [coderd/database/queries/workspaces.sql:167-212]()
- The build-list handler validates an `after_id` record and retrieves the page inside a database transaction. [coderd/workspacebuilds.go:146-190]()

Sources: [coderd/workspaces.go:184-199](), [coderd/workspaces_test.go:58-100](), [coderd/database/queries/workspaces.sql:100-158](), [coderd/database/queries/workspaces.sql:167-212](), [coderd/workspacebuilds.go:146-190]()

## 10. References

| Topic | Relevant files and symbols |
|---|---|
| Workspace API handlers | `API.workspace`, `API.workspaces` [coderd/workspaces.go:63-73](), [coderd/workspaces.go:171-199]() |
| Workspace build handlers | `API.workspaceBuild`, `API.workspaceBuilds` [coderd/workspacebuilds.go:43-51](), [coderd/workspacebuilds.go:110-122]() |
| Workspace build construction | `wsbuilder.Builder`, `UsageChecker` [coderd/wsbuilder/wsbuilder.go:44-52](), [coderd/wsbuilder/wsbuilder.go:99-116]() |
| Autobuild lifecycle | `Executor`, `NewExecutor`, `Run`, `runOnce` [coderd/autobuild/lifecycle_executor.go:37-71](), [coderd/autobuild/lifecycle_executor.go:102-184]() |
| Workspace list query | `GetWorkspaces` [coderd/database/queries/workspaces.sql:100-158](), [coderd/database/queries/workspaces.sql:167-246]() |
| Public workspace API reference | Workspace creation endpoint [docs/reference/api/workspaces.md:8-53]() |

Sources: [coderd/workspaces.go:63-73](), [coderd/workspaces.go:171-199](), [coderd/workspacebuilds.go:43-51](), [coderd/workspacebuilds.go:110-122](), [coderd/wsbuilder/wsbuilder.go:44-52](), [coderd/autobuild/lifecycle_executor.go:37-71](), [coderd/database/queries/workspaces.sql:100-158](), [docs/reference/api/workspaces.md:8-53]()

---

# Page: Templates and Template Builder

# Templates and Template Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/templatepush.go](cli/templatepush.go)
- [cli/templatepush_test.go](cli/templatepush_test.go)
- [cli/testdata/coder_templates_push_--help.golden](cli/testdata/coder_templates_push_--help.golden)
- [coderd/coderdtest/users.go](coderd/coderdtest/users.go)
- [coderd/database/queries/groupmembers.sql](coderd/database/queries/groupmembers.sql)
- [coderd/database/queries/groups.sql](coderd/database/queries/groups.sql)
- [coderd/database/queries/organizationmembers.sql](coderd/database/queries/organizationmembers.sql)
- [coderd/database/queries/templates.sql](coderd/database/queries/templates.sql)
- [coderd/database/queries/templateversionvariables.sql](coderd/database/queries/templateversionvariables.sql)
- [coderd/members.go](coderd/members.go)
- [coderd/members_test.go](coderd/members_test.go)
- [coderd/templatebuilder/bases.go](coderd/templatebuilder/bases.go)
- [coderd/templatebuilder/bases/aws-linux/README.md](coderd/templatebuilder/bases/aws-linux/README.md)
- [coderd/templatebuilder/bases/aws-linux/base.json](coderd/templatebuilder/bases/aws-linux/base.json)
- [coderd/templatebuilder/bases/docker/README.md](coderd/templatebuilder/bases/docker/README.md)
- [coderd/templatebuilder/bases/docker/base.json](coderd/templatebuilder/bases/docker/base.json)
- [coderd/templatebuilder/bases/docker/main.tf.tmpl](coderd/templatebuilder/bases/docker/main.tf.tmpl)
- [coderd/templatebuilder/bases/kubernetes/README.md](coderd/templatebuilder/bases/kubernetes/README.md)
- [coderd/templatebuilder/bases/kubernetes/base.json](coderd/templatebuilder/bases/kubernetes/base.json)
- [coderd/templatebuilder/bases/kubernetes/main.tf.tmpl](coderd/templatebuilder/bases/kubernetes/main.tf.tmpl)
- [coderd/templatebuilder/bases/quickstart/README.md](coderd/templatebuilder/bases/quickstart/README.md)
- [coderd/templatebuilder/bases/quickstart/base.json](coderd/templatebuilder/bases/quickstart/base.json)
- [coderd/templatebuilder/bases/quickstart/install-languages.sh.tftpl](coderd/templatebuilder/bases/quickstart/install-languages.sh.tftpl)
- [coderd/templatebuilder/bases/quickstart/main.tf.tmpl](coderd/templatebuilder/bases/quickstart/main.tf.tmpl)
- [coderd/templatebuilder/bases_internal_test.go](coderd/templatebuilder/bases_internal_test.go)
- [coderd/templatebuilder/bases_test.go](coderd/templatebuilder/bases_test.go)
- [coderd/templatebuilder/compose.go](coderd/templatebuilder/compose.go)
- [coderd/templatebuilder/compose_internal_test.go](coderd/templatebuilder/compose_internal_test.go)
- [coderd/templatebuilder/compose_test.go](coderd/templatebuilder/compose_test.go)
- [coderd/templatebuilder/prerequisites.go](coderd/templatebuilder/prerequisites.go)
- [coderd/templatebuilder/prerequisites_test.go](coderd/templatebuilder/prerequisites_test.go)
- [coderd/templatebuilder/render.go](coderd/templatebuilder/render.go)
- [coderd/templatebuilder/render_test.go](coderd/templatebuilder/render_test.go)
- [coderd/templatebuilder/testdata/docker.tf.golden](coderd/templatebuilder/testdata/docker.tf.golden)
- [coderd/templatebuilder/testdata/kubernetes.tf.golden](coderd/templatebuilder/testdata/kubernetes.tf.golden)
- [coderd/templatebuilder/testdata/quickstart.tf.golden](coderd/templatebuilder/testdata/quickstart.tf.golden)
- [coderd/templates.go](coderd/templates.go)
- [coderd/templates_test.go](coderd/templates_test.go)
- [coderd/templateversions.go](coderd/templateversions.go)
- [coderd/templateversions_test.go](coderd/templateversions_test.go)
- [codersdk/groups.go](codersdk/groups.go)
- [codersdk/templates.go](codersdk/templates.go)
- [codersdk/templatevariables.go](codersdk/templatevariables.go)
- [codersdk/templateversions.go](codersdk/templateversions.go)
- [docs/admin/users/index.md](docs/admin/users/index.md)
- [enterprise/coderd/groups.go](enterprise/coderd/groups.go)
- [enterprise/coderd/groups_test.go](enterprise/coderd/groups_test.go)
- [enterprise/coderd/templates.go](enterprise/coderd/templates.go)
- [enterprise/coderd/templates_test.go](enterprise/coderd/templates_test.go)
- [scripts/apitypings/main.go](scripts/apitypings/main.go)
- [scripts/apitypings/main_test.go](scripts/apitypings/main_test.go)
- [scripts/apitypings/testdata/enums/enums.ts](scripts/apitypings/testdata/enums/enums.ts)
- [site/src/pages/HealthPage/DERPRegionPage.stories.tsx](site/src/pages/HealthPage/DERPRegionPage.stories.tsx)
- [testutil/names.go](testutil/names.go)

</details>



## Purpose and Scope

This page covers template and template-version APIs, the Terraform Template Builder composition flow, and how example templates fit into that flow. It focuses on the `coderd` handlers, the `codersdk` request types, template authorization in the database layer, and `coderd/templatebuilder`’s rendering and validation behavior. [coderd/templates.go:40-55](), [coderd/templateversions.go:49-107](), [codersdk/templates.go:145-163](), [coderd/templatebuilder/compose.go:17-126]()

Sources: `coderd/templates.go:40-55`, `coderd/templateversions.go:49-107`, `codersdk/templates.go:145-163`, `coderd/templatebuilder/compose.go:17-126`

---

## Template and Template Version APIs (Backend)

A template stores workspace-provisioning configuration and settings; a template version is associated with a provisioner job. The version GET handler retrieves that job and returns its status and related information with the version. [coderd/templates.go:40-55](), [coderd/templateversions.go:57-107]()

### Template Handlers (`coderd/templates.go`)

- `API.template` reads the template supplied by `httpmw.TemplateParam` and serializes the converted template as an HTTP 200 response. [coderd/templates.go:40-55]()
- `API.deleteTemplate` records an audit request, checks for workspaces associated with the template, and marks the template deleted. It allows deletion if remaining workspaces belong to `database.PrebuildsSystemUserID`; other workspaces prevent deletion. After deletion, it attempts to notify template administrators. [coderd/templates.go:65-143]()
- `API.postTemplateByOrganization` is the handler for creating a template in an organization. Its API annotation identifies `POST /api/v2/organizations/{organization}/templates` and documents a `codersdk.CreateTemplateRequest` body. [coderd/templates.go:170-194]()

The template list query uses `GetAuthorizedTemplates`, which compiles an authorization filter using `regosql.TemplateConverter` and inserts it into the template query. [coderd/database/queries/templates.sql:11-108]()

### Template Version Handlers (`coderd/templateversions.go`)

- `API.templateVersion` retrieves a version through `httpmw.TemplateVersionParam`, looks up its provisioner job and queue position, and returns an internal error if the job cannot be fetched. For pending jobs, it looks up provisioner daemons matching the job’s organization and tags. It also fetches parameter schemas and derives a warning when schemas exist. [coderd/templateversions.go:49-107]()
- `API.patchTemplateVersion` reads a `codersdk.PatchTemplateVersionRequest` and constructs database update parameters for the version’s name and message. When renaming a version attached to a template, it checks for a name conflict within that template inside a transaction before updating and reloading the version. [coderd/templateversions.go:109-189]()

### Version creation data

`codersdk.CreateTemplateVersionRequest` supports a name and message, an optional template association, a file storage method and file ID or an example ID, a provisioner type, provisioner tags, and user variable values. The SDK provisioner type enum includes `echo` and `terraform`; the storage method shown is `file`. [codersdk/templateversions.go:20-42](), [codersdk/templateversions.go:125-143]()

`CreateTemplateRequest` requires a template name and an initial `VersionID`; the request type’s comment explains that creation requires an in-progress or completed job as the initial version so users can validate that the template works. [codersdk/templates.go:145-163]()

### Template API data flow

**Diagram: Template and version API paths mapped to code entities**

```mermaid
flowchart LR
  Client["codersdk.Client"] --> TemplateRoute["GET /api/v2/templates/{template}"]
  Client --> VersionRoute["GET /api/v2/templateversions/{templateversion}"]
  TemplateRoute --> TemplateHandler["API.template"]
  VersionRoute --> VersionHandler["API.templateVersion"]
  TemplateHandler --> TemplateParam["httpmw.TemplateParam"]
  TemplateHandler --> ConvertTemplate["api.convertTemplate"]
  VersionHandler --> VersionParam["httpmw.TemplateVersionParam"]
  VersionHandler --> Jobs["GetProvisionerJobsByIDsWithQueuePosition"]
  VersionHandler --> Daemons["GetProvisionerDaemonsByOrganization"]
  VersionHandler --> Schemas["GetParameterSchemasByJobID"]
  Jobs --> VersionResponse["convertTemplateVersion"]
  Daemons --> VersionResponse
  Schemas --> VersionResponse
```

Sources: `coderd/templates.go:40-55`, `coderd/templateversions.go:49-107`

### Template authorization and listing

The custom database query interface includes `GetAuthorizedTemplates`. Its implementation compiles a prepared authorization policy into SQL, inserts that filter into `getTemplatesWithFilter`, and scans the matching rows into `Template` values. [coderd/database/queries/templates.sql:11-108]()

A test guards against preparing the `ResourceTemplate` authorizer twice during a template list request. It asserts that one list request prepares it exactly once for the requesting user. [coderd/templates_test.go:37-71]()

Sources: `coderd/database/queries/templates.sql:11-108`, `coderd/templates_test.go:37-71`

---

## Template Builder Composition Engine

`coderd/templatebuilder` composes a selected base template with optional Terraform modules. Its input is a `ComposeRequest`; its output contains rendered Terraform, an optional base README, and any additional files from the base directory. [coderd/templatebuilder/compose.go:17-55]()

### Core Composition (`coderd/templatebuilder/compose.go`)

- `Compose` normalizes the registry URL, applies the default registry base when the normalized value is empty, renders the base, and collects base extra files. If no modules are selected, it returns the formatted base Terraform and composed README without rendering modules. [coderd/templatebuilder/compose.go:57-84]()
- When modules are selected, `Compose` extracts `coder_agent` resource names from the rendered base, rejects a base with no agent resource, loads the module catalog, and validates the selected modules against the base OS and modules already included by the base. It then renders module blocks and returns the formatted result. [coderd/templatebuilder/compose.go:86-126]()
- `renderBase` creates the base render context, sets the registry base, merges variable values, and renders `main.tf.tmpl`. [coderd/templatebuilder/compose.go:149-169]()
- `mergeBaseVariables` uses the base’s declared variables, excludes computed and sensitive variables from caller-supplied values, rejects unknown keys, validates supplied values, applies simple JSON defaults, and converts caller values to HCL literals. [coderd/templatebuilder/compose.go:171-214]()
- `composedReadme` strips prerequisite markers from the base README before returning it. `formatHCL` applies canonical HCL formatting when the source is non-empty. [coderd/templatebuilder/compose.go:128-147]()

The composition request’s `ComposeModule.AgentName` selects the base `coder_agent` that a module attaches to; when it is empty, the base’s default agent is used. [coderd/templatebuilder/compose.go:29-39]()

### Composition pipeline

**Diagram: `ComposeRequest` through `Compose` to rendered files**

```mermaid
flowchart TD
  Request["ComposeRequest"]
  Normalize["NormalizeTemplateBuilderRegistryURL"]
  RenderBase["renderBase"]
  MergeVars["mergeBaseVariables"]
  RenderTemplate["RenderBaseTemplate"]
  ExtraFiles["BaseExtraFiles"]
  AgentNames["ExtractAgentResourceNames"]
  Catalog["loadCatalogMap"]
  Validate["validateModules"]
  RenderModules["renderModules"]
  Result["ComposeResult"]

  Request --> Normalize
  Normalize --> RenderBase
  RenderBase --> MergeVars
  MergeVars --> RenderTemplate
  RenderBase --> ExtraFiles
  RenderTemplate --> AgentNames
  AgentNames --> Validate
  Catalog --> Validate
  Validate --> RenderModules
  RenderTemplate --> Result
  ExtraFiles --> Result
  RenderModules --> Result
```

Sources: `coderd/templatebuilder/compose.go:17-55`, `coderd/templatebuilder/compose.go:57-126`, `coderd/templatebuilder/compose.go:149-214`

### Composition behavior exercised by tests

The composition tests cover a base-only result, a base with a module and variable override, agent selection and invalid agent names, base-variable requirements, and extra files for cloud-oriented bases. [coderd/templatebuilder/compose_test.go:22-166]()

For example, the tests verify that a `docker` base combined with the `code-server` module produces module Terraform referencing `coder_agent.main.id`; they also verify that a caller-provided `port` value is rendered into the module block. [coderd/templatebuilder/compose_test.go:42-65]()

The tests verify that a base variable such as `project_id` is required for `gcp-linux` unless supplied, and that the supplied value appears as a Terraform variable default. [coderd/templatebuilder/compose_test.go:118-156]()

### Composition input and output

| Type or field | Role |
|---|---|
| `ComposeRequest.BaseTemplateID` | Identifies the base template to render. [coderd/templatebuilder/compose.go:17-27]() |
| `ComposeRequest.BaseVariableValues` | Supplies user values for base-template variables. [coderd/templatebuilder/compose.go:17-27]() |
| `ComposeRequest.RegistryURL` | Supplies the module registry base URL. [coderd/templatebuilder/compose.go:17-27]() |
| `ComposeRequest.Modules` | Lists the modules to include. [coderd/templatebuilder/compose.go:17-27]() |
| `ComposeModule.AgentName` | Names the base agent a module attaches to; empty selects the base default. [coderd/templatebuilder/compose.go:29-39]() |
| `ComposeModule.Variables` | Supplies values for module variables that are not sensitive or computed. [coderd/templatebuilder/compose.go:29-39]() |
| `ComposeResult.MainTF` | Rendered base Terraform. [coderd/templatebuilder/compose.go:41-55]() |
| `ComposeResult.ModulesTF` | Rendered module blocks, empty when no modules are selected. [coderd/templatebuilder/compose.go:41-55]() |
| `ComposeResult.Readme` | Base README content prepared for delivery. [coderd/templatebuilder/compose.go:41-55]() |
| `ComposeResult.ExtraFiles` | Non-template files from the base directory, keyed by relative path. [coderd/templatebuilder/compose.go:41-55]() |

Sources: `coderd/templatebuilder/compose.go:17-55`

---

## Example Templates & Directory Layout

The supplied code shows a Template Builder base catalog with identifiers such as `docker`, `aws-linux`, `gcp-linux`, `gcp-windows`, and `azure-linux`. The composition tests use these IDs and verify base-specific Terraform output and extra files. [coderd/templatebuilder/compose_test.go:25-40](), [coderd/templatebuilder/compose_test.go:67-166]()

The repository also contains an `examples` package used by the template-version tests. Those tests create versions from uploaded tar archives, and the version request type also supports an `ExampleID` as an alternative to a file ID. [coderd/templateversions_test.go:20-38](), [codersdk/templateversions.go:125-138]()

The base-template test cases demonstrate the boundary between a base and its optional modules: the base renders `main.tf`, while selected modules produce separate module Terraform; bases can also contribute files such as cloud-init templates. [coderd/templatebuilder/compose_test.go:25-65](), [coderd/templatebuilder/compose_test.go:106-166]()

### Base and module composition mapped to code entities

**Diagram: Base identifiers, module selection, and rendered artifacts**

```mermaid
flowchart LR
  BaseID["BaseTemplateID: docker, aws-linux, gcp-linux"]
  BaseRender["renderBase"]
  MainTF["ComposeResult.MainTF"]
  AgentExtract["ExtractAgentResourceNames"]
  ModuleInput["ComposeModule: ID, AgentName, Variables"]
  Catalog["loadCatalogMap"]
  Validation["validateModules"]
  ModuleRender["renderModules"]
  ModulesTF["ComposeResult.ModulesTF"]
  Files["BaseExtraFiles"]
  Readme["composedReadme"]

  BaseID --> BaseRender
  BaseRender --> MainTF
  MainTF --> AgentExtract
  ModuleInput --> Validation
  AgentExtract --> Validation
  Catalog --> Validation
  Validation --> ModuleRender
  ModuleRender --> ModulesTF
  BaseID --> Files
  BaseID --> Readme
```

Sources: `coderd/templatebuilder/compose.go:57-126`, `coderd/templatebuilder/compose.go:128-169`, `coderd/templatebuilder/compose_test.go:25-166`

### Template version creation from an example or archive

**Diagram: SDK version request mapped to the tested creation flow**

```mermaid
sequenceDiagram
  participant Caller as "codersdk.Client"
  participant Request as "CreateTemplateVersionRequest"
  participant API as "POST /api/v2/organizations/{organization}/templateversions"
  participant Job as "Provisioner job"

  Caller->>Request: "Set StorageMethod, FileID or ExampleID, Provisioner"
  Caller->>API: "Create template version"
  API->>Job: "Create asynchronous provisioner work"
  API-->>Caller: "Return TemplateVersion"
```

Sources: `codersdk/templateversions.go:125-143`, `coderd/templateversions_test.go:116-154`, `coderd/templateversions_test.go:156-187`

---

## Key Classes, Functions, and Endpoints

| Entity / function | Responsibility |
|---|---|
| `API.template` | Returns a template selected by `httpmw.TemplateParam`. [coderd/templates.go:40-55]() |
| `API.deleteTemplate` | Audits and marks a template deleted after checking associated workspaces. [coderd/templates.go:65-143]() |
| `API.postTemplateByOrganization` | Handles template creation within an organization. [coderd/templates.go:170-194]() |
| `API.templateVersion` | Returns a template version with provisioner job, matching provisioner, and parameter-schema information. [coderd/templateversions.go:49-107]() |
| `API.patchTemplateVersion` | Updates version name or message and enforces per-template name uniqueness. [coderd/templateversions.go:109-189]() |
| `GetAuthorizedTemplates` | Applies a prepared template authorization filter to the template listing query. [coderd/database/queries/templates.sql:11-108]() |
| `templatebuilder.Compose` | Composes a base and selected modules into Terraform output and related files. [coderd/templatebuilder/compose.go:57-126]() |
| `renderBase` | Merges base-variable values and renders the base Terraform template. [coderd/templatebuilder/compose.go:149-169]() |
| `mergeBaseVariables` | Validates and combines declared defaults with caller-supplied base values. [coderd/templatebuilder/compose.go:171-214]()

Sources: `coderd/templates.go:40-194`, `coderd/templateversions.go:49-189`, `coderd/database/queries/templates.sql:11-108`, `coderd/templatebuilder/compose.go:57-214`

---

# Page: Provisioner Subsystem

# Provisioner Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/testdata/coder_provisioner_list_--output_json.golden](cli/testdata/coder_provisioner_list_--output_json.golden)
- [coderd/aibridgedserver/register.go](coderd/aibridgedserver/register.go)
- [coderd/provisionerdserver/provisionerdserver.go](coderd/provisionerdserver/provisionerdserver.go)
- [coderd/provisionerdserver/provisionerdserver_test.go](coderd/provisionerdserver/provisionerdserver_test.go)
- [coderd/provisionerdserver/upload_file_test.go](coderd/provisionerdserver/upload_file_test.go)
- [coderd/util/xio/limitwriter.go](coderd/util/xio/limitwriter.go)
- [codersdk/drpcsdk/transport.go](codersdk/drpcsdk/transport.go)
- [provisioner/echo/serve.go](provisioner/echo/serve.go)
- [provisioner/terraform/executor.go](provisioner/terraform/executor.go)
- [provisioner/terraform/install_test.go](provisioner/terraform/install_test.go)
- [provisioner/terraform/modules.go](provisioner/terraform/modules.go)
- [provisioner/terraform/modules_internal_test.go](provisioner/terraform/modules_internal_test.go)
- [provisioner/terraform/provision.go](provisioner/terraform/provision.go)
- [provisioner/terraform/provision_test.go](provisioner/terraform/provision_test.go)
- [provisioner/terraform/resources.go](provisioner/terraform/resources.go)
- [provisioner/terraform/resources_test.go](provisioner/terraform/resources_test.go)
- [provisioner/terraform/serve.go](provisioner/terraform/serve.go)
- [provisioner/terraform/serve_internal_test.go](provisioner/terraform/serve_internal_test.go)
- [provisioner/terraform/testdata/fake_cancel.sh](provisioner/terraform/testdata/fake_cancel.sh)
- [provisioner/terraform/testdata/fake_cancel_hang.sh](provisioner/terraform/testdata/fake_cancel_hang.sh)
- [provisioner/terraform/testdata/fake_text_file_busy.sh](provisioner/terraform/testdata/fake_text_file_busy.sh)
- [provisioner/terraform/testdata/modules-source-caching/.terraform/modules/modules.json](provisioner/terraform/testdata/modules-source-caching/.terraform/modules/modules.json)
- [provisioner/terraform/testdata/resources/devcontainer-resources/converted_state.plan.golden](provisioner/terraform/testdata/resources/devcontainer-resources/converted_state.plan.golden)
- [provisioner/terraform/testdata/resources/devcontainer-resources/converted_state.state.golden](provisioner/terraform/testdata/resources/devcontainer-resources/converted_state.state.golden)
- [provisioner/terraform/testdata/resources/devcontainer-resources/devcontainer-resources.tfplan.json](provisioner/terraform/testdata/resources/devcontainer-resources/devcontainer-resources.tfplan.json)
- [provisioner/terraform/testdata/resources/devcontainer-resources/devcontainer-resources.tfstate.json](provisioner/terraform/testdata/resources/devcontainer-resources/devcontainer-resources.tfstate.json)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/converted_state.plan.golden](provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/converted_state.plan.golden)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/converted_state.state.golden](provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/converted_state.state.golden)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/multiple-agents-multiple-envs.tfplan.json](provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/multiple-agents-multiple-envs.tfplan.json)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/multiple-agents-multiple-envs.tfstate.json](provisioner/terraform/testdata/resources/multiple-agents-multiple-envs/multiple-agents-multiple-envs.tfstate.json)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-scripts/converted_state.plan.golden](provisioner/terraform/testdata/resources/multiple-agents-multiple-scripts/converted_state.plan.golden)
- [provisioner/terraform/testdata/resources/multiple-agents-multiple-scripts/converted_state.state.golden](provisioner/terraform/testdata/resources/multiple-agents-multiple-scripts/converted_state.state.golden)
- [provisionerd/proto/provisionerd.pb.go](provisionerd/proto/provisionerd.pb.go)
- [provisionerd/proto/provisionerd.proto](provisionerd/proto/provisionerd.proto)
- [provisionerd/proto/version.go](provisionerd/proto/version.go)
- [provisionerd/provisionerd.go](provisionerd/provisionerd.go)
- [provisionerd/provisionerd_test.go](provisionerd/provisionerd_test.go)
- [provisionerd/runner/init.go](provisionerd/runner/init.go)
- [provisionerd/runner/runner.go](provisionerd/runner/runner.go)
- [provisionersdk/cleanup_test.go](provisionersdk/cleanup_test.go)
- [provisionersdk/proto/dataupload.go](provisionersdk/proto/dataupload.go)
- [provisionersdk/proto/dataupload_test.go](provisionersdk/proto/dataupload_test.go)
- [provisionersdk/proto/provisioner.pb.go](provisionersdk/proto/provisioner.pb.go)
- [provisionersdk/proto/provisioner.proto](provisionersdk/proto/provisioner.proto)
- [provisionersdk/serve.go](provisionersdk/serve.go)
- [provisionersdk/serve_test.go](provisionersdk/serve_test.go)
- [provisionersdk/session.go](provisionersdk/session.go)
- [provisionersdk/tfpath/tfpath.go](provisionersdk/tfpath/tfpath.go)
- [provisionersdk/tfpath/tfpath_test.go](provisionersdk/tfpath/tfpath_test.go)
- [site/e2e/provisionerGenerated.ts](site/e2e/provisionerGenerated.ts)

</details>



## Purpose and scope

The provisioner subsystem connects control-plane job dispatch to provisioner-daemon sessions and Terraform execution. This page covers the server-side session model, job and protocol boundaries, Terraform lifecycle and resource mappings, and the daemon/key area identified by the repository’s file layout. The supplied code excerpts give implementation detail for `provisionerdserver` and Terraform initialization, but do not include the runner, protocol definitions, Echo implementation, or daemon/key handlers; those components are identified without inferring their internal behavior.

Sources: [coderd/provisionerdserver/provisionerdserver.go:107-195](), [provisioner/terraform/provision.go:33-169](), [provisioner/terraform/resources.go:28-166]()

## 1. Provisionerd Server: Job Dispatch and Session Lifecycle

`coderd/provisionerdserver` implements the provisioner-daemon DRPC server and session-lifecycle hooks. Its `Server` interface embeds `proto.DRPCProvisionerDaemonServer` and adds `TerminateSession()`. The concrete `server` holds session identity and cancellation state, organization and key IDs, daemon provisioner types and tags, database and pubsub dependencies, and an `Acquirer` used for job acquisition. [coderd/provisionerdserver/provisionerdserver.go:107-138](), [coderd/provisionerdserver/provisionerdserver.go:188-195]()

The server tracks active jobs by UUID under `jobMu`. The implementation comment says the in-tree daemon runs jobs serially, so one active entry is expected, although the protocol does not enforce serial execution. A termination request received while a job is active is recorded in `terminationPending` and performed after the last active job finishes. [coderd/provisionerdserver/provisionerdserver.go:147-155]()

### Session and daemon liveness

`Options` carries the authenticated provisioner key ID and an optional `SessionCancel` callback. The callback is required when the key can be deleted, allowing the session to be terminated in that case. `Options` also exposes heartbeat interval and function overrides, primarily for testing. The server defines a one-minute default heartbeat interval and a 90-second stale interval; these constants describe daemon liveness timing, while the supplied excerpt does not show the heartbeat RPC implementation. [coderd/provisionerdserver/provisionerdserver.go:63-105]()

Daemon tags are represented by `Tags`, a `map[string]string`. `Valid` rejects null bytes in either keys or values, and `ToJSON` serializes tags as JSON. The null-byte restriction supports canonical tag-key construction elsewhere in the file. [coderd/provisionerdserver/provisionerdserver.go:160-186]()

### Server-to-code entity map

This diagram connects the subsystem’s operational roles to concrete symbols visible in the supplied code. The excerpt establishes the server interface and state model; the runner and protocol are named by repository paths but their implementations were not included.

**Diagram: Provisioner session components and code entities**

```mermaid
flowchart LR
    daemon["Provisioner daemon"]
    runner["provisionerd/runner/runner.go"]
    server["provisionerdserver.server"]
    iface["provisionerdserver.Server"]
    acquirer["provisionerdserver.Acquirer"]
    store["database.Store"]
    proto["proto.DRPCProvisionerDaemonServer"]
    daemon --> runner
    runner --> proto
    proto --> iface
    iface --> server
    server --> acquirer
    server --> store
```

Sources: [coderd/provisionerdserver/provisionerdserver.go:107-155](), [coderd/provisionerdserver/provisionerdserver.go:188-195](), [provisionerd/runner/runner.go]()

### Job dispatch flow

`server` contains an `Acquirer` field and active-job bookkeeping, establishing the server-side boundary for acquisition and lifecycle tracking. The available excerpt does not include the acquisition method bodies or database query sequence, so the diagram shows only the supported relationship between daemon session, server, acquirer, and store rather than asserting unshown call details. [coderd/provisionerdserver/provisionerdserver.go:119-124](), [coderd/provisionerdserver/provisionerdserver.go:147-155]()

**Diagram: Job-dispatch ownership boundary**

```mermaid
sequenceDiagram
    participant daemon as "Provisioner daemon"
    participant server as "provisionerdserver.server"
    participant acquirer as "provisionerdserver.Acquirer"
    participant store as "database.Store"
    daemon->>server: "DRPC session"
    server->>acquirer: "job acquisition boundary"
    acquirer->>store: "job persistence boundary"
    server->>server: "activeJobs and terminationPending"
```

Sources: [coderd/provisionerdserver/provisionerdserver.go:119-124](), [coderd/provisionerdserver/provisionerdserver.go:147-155]()

## 2. Provisionerd Runner and Execution

`provisionerd/runner/runner.go` is the runner package associated with daemon-side execution, and `provisionerdserver.server` documents that the in-tree daemon runs jobs serially. The `Runner` struct manages the execution of an `AcquiredJob`, handling updates, failures, and completion. It uses `context.Context` for graceful and forceful cancellation, and a `sync.Mutex` and `sync.Cond` for thread-safe access to job state and log buffering. [provisionerd/runner/runner.go:47-85](), [provisionerd/runner/runner.go:148-169]()

The `Runner`'s `Run()` method executes the job, starting a trace span and incrementing a Prometheus gauge for concurrent jobs. It sets up goroutines for job execution and heartbeats, and uses `r.cond` to wait for job completion or failure. [provisionerd/runner/runner.go:181-188]()

Sources: [provisionerd/runner/runner.go:47-85](), [provisionerd/runner/runner.go:148-169](), [provisionerd/runner/runner.go:181-188](), [coderd/provisionerdserver/provisionerdserver.go:147-152]()

## 3. Provisionersdk Protocol and Communication

The protocol definition is located at `provisionersdk/proto/provisioner.proto`; the generated Go protocol is located at `provisionersdk/proto/provisioner.pb.go`. The control-plane server imports both `provisionersdk` and its protocol package, while `provisionerdserver.Server` embeds the daemon DRPC server interface from `provisionerd/proto`. The `.proto` file defines various messages for template variables, rich parameters, presets, resources, agents, apps, scripts, and logging, along with enums for `ParameterFormType`, `LogLevel`, `AppSharingLevel`, `ScriptDependencyRequirement`, `AppOpenIn`, `WorkspaceTransition`, `PrebuiltWorkspaceBuildStage`, `GraphSource`, `TimingState`, and `DataUploadType`. [coderd/provisionerdserver/provisionerdserver.go:49-55](), [coderd/provisionerdserver/provisionerdserver.go:188-195](), [provisionersdk/proto/provisioner.proto:1-623](), [provisionerd/proto/provisionerd.proto]()

The Terraform implementation uses `provisionersdk.Session` and protocol request/response types. For example, `Init` accepts a session and `InitRequest`, then returns an `InitComplete`; this demonstrates the SDK boundary without relying on unprovided protocol details. [provisioner/terraform/provision.go:74-76](), [provisioner/terraform/provision.go:163-168]()

Sources: [coderd/provisionerdserver/provisionerdserver.go:49-55](), [coderd/provisionerdserver/provisionerdserver.go:188-195](), [provisioner/terraform/provision.go:74-76](), [provisioner/terraform/provision.go:163-168](), [provisionersdk/proto/provisioner.proto:1-623]()

## 4. Terraform Provisioner

The Terraform provisioner is implemented in `provisioner/terraform`. Its `provision.go` file defines provisioner lifecycle operations, and `resources.go` defines mappings from Terraform resource attributes into Coder-facing structures. [provisioner/terraform/provision.go:1-29](), [provisioner/terraform/resources.go:1-26]()

### Installation and version alignment

The base image installs Terraform 1.16.7, and its Dockerfile comment requires keeping that version in sync with `minTerraformVersion` and `maxTerraformVersion` in `provisioner/terraform/install.go`. The install implementation itself was not included in the supplied contents. [scripts/Dockerfile.base:7-8](), [scripts/Dockerfile.base:30-34](), [provisioner/terraform/install.go]()

The repository’s `mise.toml` also pins Terraform to 1.16.7. This provides a second visible version declaration; the Dockerfile explicitly calls out the Terraform install constraints as a synchronization point. [mise.toml:62-62](), [scripts/Dockerfile.base:7-8]()

Sources: [scripts/Dockerfile.base:7-8](), [scripts/Dockerfile.base:30-34](), [mise.toml:62-62](), [provisioner/terraform/install.go]()

### Init lifecycle

`(*server).Init` starts a trace span and establishes graceful and forceful cancellation contexts through `setupContexts`. It creates an executor for the init timing stage, checks the minimum Terraform version, logs Terraform environment variables, extracts the template source archive, and removes stale Terraform plugins before running executor initialization. [provisioner/terraform/provision.go:33-72](), [provisioner/terraform/provision.go:74-103]()

The graceful context is derived from the parent session context. A separate kill context is based on `context.Background()` so process termination can be controlled independently. When graceful cancellation occurs, a timer eventually triggers forceful cancellation unless the kill context has already ended. Closing `canceledOrComplete` also cancels the graceful context. [provisioner/terraform/provision.go:33-71]()

After Terraform initialization, `Init` attempts to read modules from disk for telemetry. Module-file archiving is optional: `OmitModuleFiles` skips it, and archive failures are logged rather than made fatal. The response returns timing data, discovered modules, and any archived module files. [provisioner/terraform/provision.go:130-168]()

### Plan/Apply lifecycle

`(*server).Plan` and `(*server).Apply` follow the same trace and cancellation setup pattern as `Init`. They construct an executor for their respective timing stages, check the minimum Terraform version, and log Terraform environment variables. `Plan` handles early exit for destroy operations without state. The `executor` struct in `provisioner/terraform/executor.go` is responsible for executing Terraform commands, managing environment variables, and handling command output. It ensures that Terraform commands are executed with proper cancellation and logging. [provisioner/terraform/provision.go:171-186](), [provisioner/terraform/executor.go:34-45]()

The `executor`'s `command` method creates an `exec.Cmd` that stops when `killCtx` ends. It implements a mechanism to interrupt Terraform commands twice before forcefully killing the process, allowing for graceful shutdown of provider plugins. [provisioner/terraform/executor.go:66-89]()

`execWriteOutput` and `execParseJSON` are used to execute Terraform commands, writing output to provided writers or parsing JSON output, respectively. They ensure that environment variables are sanitized and logs are written in the correct order. [provisioner/terraform/executor.go:92-145](), [provisioner/terraform/executor.go:148-187]()

### Terraform-to-Coder resource mapping

`resources.go` defines typed attribute mappings for Coder Terraform resources. `agentAttributes` maps `coder_agent` fields such as operating system, architecture, directory, token, environment, scripts, metadata, display apps, and resource monitoring. `agentAppAttributes` maps `coder_app` fields including agent ID, slug, display name, URL, sharing, healthchecks, ordering, and presentation options. [provisioner/terraform/resources.go:28-62](), [provisioner/terraform/resources.go:96-118]()

Other declared mappings include devcontainer attributes, agent environment and script attributes, healthcheck attributes, and resource metadata. The excerpt shows `State` carrying resource and parameter collections, but does not include the parsing functions that populate these structures. [provisioner/terraform/resources.go:64-95](), [provisioner/terraform/resources.go:120-161](), [provisioner/terraform/resources.go:163-166]()

### Terraform execution and resource mapping

**Diagram: Terraform lifecycle and resource mapping entities**

```mermaid
flowchart LR
    request["provisionersdk.InitRequest"]
    session["provisionersdk.Session"]
    init["terraform.server.Init"]
    contexts["setupContexts"]
    executor["terraform.executor"]
    archive["ExtractArchive"]
    modules["getModules"]
    result["proto.InitComplete"]
    resources["resources.go attribute mappings"]
    request --> init
    session --> init
    init --> contexts
    init --> executor
    init --> archive
    init --> modules
    modules --> result
    executor --> result
    result --> resources
```

Sources: [provisioner/terraform/provision.go:33-72](), [provisioner/terraform/provision.go:74-103](), [provisioner/terraform/provision.go:130-168](), [provisioner/terraform/resources.go:28-62](), [provisioner/terraform/resources.go:96-118]()

## 5. Echo Provisioner

The Echo provisioner is implemented in `provisioner/echo/serve.go`. It provides a basic provisioner that echoes back requests, primarily used for testing and debugging the provisioner SDK. The `Serve` function in `provisioner/echo/serve.go` sets up a DRPC server that handles `provisionersdk.ServeOptions`. [provisioner/echo/serve.go]()

Sources: [provisioner/echo/serve.go]()

## 6. Provisioner Daemons, Authentication, and Keys

The control-plane server’s `Options` and internal `server` carry a provisioner `KeyID`. The `ErrProvisionerKeyDeleted` error is defined for job acquisition when the key used to authenticate the daemon no longer exists. `SessionCancel` is documented as required for deletable provisioner keys, connecting key deletion to session lifecycle. [coderd/provisionerdserver/provisionerdserver.go:77-88](), [coderd/provisionerdserver/provisionerdserver.go:115-116](), [coderd/provisionerdserver/provisionerdserver.go:165-167]()

The repository identifies daemon-serving and key-management code in `enterprise/coderd/provisionerdaemons.go`, `coderd/httpmw/provisionerdaemon.go`, and the corresponding SDK and CLI files. Their contents were not provided, so endpoint paths, authentication middleware behavior, key scope, and CLI commands are not specified here. [enterprise/coderd/provisionerdaemons.go](), [coderd/httpmw/provisionerdaemon.go](), [codersdk/provisionerdaemons.go]()

Sources: [coderd/provisionerdserver/provisionerdserver.go:77-88](), [coderd/provisionerdserver/provisionerdserver.go:115-116](), [coderd/provisionerdserver/provisionerdserver.go:165-167](), [enterprise/coderd/provisionerdaemons.go](), [coderd/httpmw/provisionerdaemon.go](), [codersdk/provisionerdaemons.go]()

## Code Entity Map: Provisioner Subsystem Core Components

This map associates subsystem responsibilities with concrete package and symbol names. The server interface and Terraform lifecycle are visible in the provided excerpts; runner, Echo, and daemon route implementation details are represented by their repository file paths only. [coderd/provisionerdserver/provisionerdserver.go:188-195](), [provisioner/terraform/provision.go:74-103](), [provisioner/terraform/provision.go:171-186]()

**Diagram: Provisioner subsystem code entities**

```mermaid
flowchart TB
    jobs["coderd provisioner jobs"]
    daemonAPI["enterprise/coderd/provisionerdaemons.go"]
    middleware["coderd/httpmw/provisionerdaemon.go"]
    server["coderd/provisionerdserver.server"]
    serverInterface["coderd/provisionerdserver.Server"]
    runner["provisionerd/runner/runner.go"]
    daemonProto["provisionerd/proto.DRPCProvisionerDaemonServer"]
    sdk["provisionersdk"]
    tf["provisioner/terraform.server"]
    echo["provisioner/echo.server"]
    jobs --> server
    daemonAPI --> middleware
    middleware --> server
    server --> serverInterface
    serverInterface --> daemonProto
    runner --> daemonProto
    runner --> sdk
    sdk --> tf
    sdk --> echo
```

Sources: [coderd/provisionerdserver/provisionerdserver.go:107-155](), [coderd/provisionerdserver/provisionerdserver.go:188-195](), [provisionerd/runner/runner.go](), [provisionerd/proto/provisionerd.proto](), [provisionersdk/proto/provisioner.proto](), [provisioner/terraform/provision.go:74-103](), [enterprise/coderd/provisionerdaemons.go](), [coderd/httpmw/provisionerdaemon.go](), [provisioner/echo/serve.go]()

---

# Page: Prebuilt Workspaces

# Prebuilt Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/docs/DOCS_STYLE_GUIDE.md](.claude/docs/DOCS_STYLE_GUIDE.md)
- [.claude/skills/write-docs/SKILL.md](.claude/skills/write-docs/SKILL.md)
- [.vale.ini](.vale.ini)
- [coderd/database/migrations/000363_workspace_build_initiator_index.down.sql](coderd/database/migrations/000363_workspace_build_initiator_index.down.sql)
- [coderd/database/migrations/000363_workspace_build_initiator_index.up.sql](coderd/database/migrations/000363_workspace_build_initiator_index.up.sql)
- [coderd/database/queries/prebuilds.sql](coderd/database/queries/prebuilds.sql)
- [coderd/prebuilds/api.go](coderd/prebuilds/api.go)
- [coderd/prebuilds/global_snapshot.go](coderd/prebuilds/global_snapshot.go)
- [coderd/prebuilds/noop.go](coderd/prebuilds/noop.go)
- [coderd/prebuilds/preset_snapshot.go](coderd/prebuilds/preset_snapshot.go)
- [coderd/prebuilds/preset_snapshot_test.go](coderd/prebuilds/preset_snapshot_test.go)
- [docs/.style/README.md](docs/.style/README.md)
- [docs/.style/content-guidelines.md](docs/.style/content-guidelines.md)
- [docs/.style/style-guide/README.md](docs/.style/style-guide/README.md)
- [docs/.style/style-guide/accessibility-and-inclusion.md](docs/.style/style-guide/accessibility-and-inclusion.md)
- [docs/.style/style-guide/audience-and-scope.md](docs/.style/style-guide/audience-and-scope.md)
- [docs/.style/style-guide/capitalization-and-punctuation.md](docs/.style/style-guide/capitalization-and-punctuation.md)
- [docs/.style/style-guide/editor-setup.md](docs/.style/style-guide/editor-setup.md)
- [docs/.style/style-guide/formatting.md](docs/.style/style-guide/formatting.md)
- [docs/.style/style-guide/numbers-units-and-dates.md](docs/.style/style-guide/numbers-units-and-dates.md)
- [docs/.style/style-guide/procedural-writing.md](docs/.style/style-guide/procedural-writing.md)
- [docs/.style/style-guide/voice-and-tone.md](docs/.style/style-guide/voice-and-tone.md)
- [docs/.style/style-guide/word-choice.md](docs/.style/style-guide/word-choice.md)
- [docs/.style/styles/Coder/AcronymPeriods.yml](docs/.style/styles/Coder/AcronymPeriods.yml)
- [docs/.style/styles/Coder/AmbiguousWords.yml](docs/.style/styles/Coder/AmbiguousWords.yml)
- [docs/.style/styles/Coder/BrandNames.yml](docs/.style/styles/Coder/BrandNames.yml)
- [docs/.style/styles/Coder/ImperativeNegation.yml](docs/.style/styles/Coder/ImperativeNegation.yml)
- [docs/.style/styles/Coder/LGBTQ.yml](docs/.style/styles/Coder/LGBTQ.yml)
- [docs/.style/styles/Coder/README.md](docs/.style/styles/Coder/README.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/admin/templates/extending-templates/prebuilt-workspaces.md](docs/admin/templates/extending-templates/prebuilt-workspaces.md)
- [docs/tutorials/best-practices/scale-coder.md](docs/tutorials/best-practices/scale-coder.md)
- [enterprise/cli/create_test.go](enterprise/cli/create_test.go)
- [enterprise/coderd/prebuilds/claim.go](enterprise/coderd/prebuilds/claim.go)
- [enterprise/coderd/prebuilds/claim_test.go](enterprise/coderd/prebuilds/claim_test.go)
- [enterprise/coderd/prebuilds/metricscollector.go](enterprise/coderd/prebuilds/metricscollector.go)
- [enterprise/coderd/prebuilds/metricscollector_test.go](enterprise/coderd/prebuilds/metricscollector_test.go)
- [enterprise/coderd/prebuilds/reconcile.go](enterprise/coderd/prebuilds/reconcile.go)
- [enterprise/coderd/prebuilds/reconcile_test.go](enterprise/coderd/prebuilds/reconcile_test.go)
- [provisionersdk/provisionertags.go](provisionersdk/provisionertags.go)
- [provisionersdk/provisionertags_test.go](provisionersdk/provisionertags_test.go)

</details>



## 3.4.1 Purpose and Scope

Prebuilt workspaces (“prebuilds”) are an automatically maintained pool of workspaces associated with template preset configurations. When a developer creates a workspace matching a preset, Coder can assign an existing prebuild rather than waiting for a fresh provision. This page covers preset configuration, reconciliation, claiming, membership, and observability. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:5-20]()

The implementation points described here are the enterprise `StoreReconciler`, the SQL queries used to discover and claim prebuilds, and the prebuild metrics registration visible in the provided source. [enterprise/coderd/prebuilds/reconcile.go:43-71](), [coderd/database/queries/prebuilds.sql:1-34]()

Sources: [docs/admin/templates/extending-templates/prebuilt-workspaces.md:5-20](), [enterprise/coderd/prebuilds/reconcile.go:43-71](), [coderd/database/queries/prebuilds.sql:1-34]()

---

## 3.4.2 Prebuild Presets and Configuration

A template preset can declare a prebuild pool, including the desired number of instances and an optional expiration policy. The template administrator supplies the preset parameters; those parameters establish the base configuration for each prebuild. Parameters not set by the preset can remain customizable when a user claims a workspace. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:22-30](), [docs/admin/templates/extending-templates/prebuilt-workspaces.md:38-61]()

The feature requires a Premium license and the `coder/coder` Terraform provider version `>= 2.4.1`. Publishing a template version with prebuild configuration causes Coder to provision and maintain the configured pool through its reconciliation loop. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:32-40](), [docs/admin/templates/extending-templates/prebuilt-workspaces.md:59-61]()

The database query `GetTemplatePresetsWithPrebuilds` selects template versions and presets whose `desired_instances` is not null. Its result includes template and organization identity, whether the version is active, desired instance count, scheduling timezone, TTL, and prebuild status fields. [coderd/database/queries/prebuilds.sql:90-117]()

| Configuration concept | Meaning |
|---|---|
| Preset parameters | Define the prebuild’s base configuration; these are immutable after the prebuild is provisioned. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:24-30]() |
| `instances` / `desired_instances` | The target pool size configured on the preset and represented in the database query. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:38-59](), [coderd/database/queries/prebuilds.sql:104-104]() |
| `expiration_policy.ttl` / `invalidate_after_secs` | The age threshold for an unclaimed prebuild; expired instances are eligible for cleanup by reconciliation. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:40-61](), [coderd/database/queries/prebuilds.sql:106-106]() |
| Scheduling | A time-based configuration for scaling the number of instances up or down. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:113-119]() |

Sources: [docs/admin/templates/extending-templates/prebuilt-workspaces.md:22-61](), [docs/admin/templates/extending-templates/prebuilt-workspaces.md:105-119](), [coderd/database/queries/prebuilds.sql:90-117]()

---

## 3.4.3 Reconciliation Loop: Implementation and Data Flow

### Core Component: `StoreReconciler`

`enterprise/coderd/prebuilds.StoreReconciler` implements the `prebuilds.ReconciliationOrchestrator` interface. It holds the database store, prebuild configuration, pubsub, file cache, logger, clock, notification enqueuer, build usage checker, tracing dependencies, concurrency limit, and metric collectors. [enterprise/coderd/prebuilds/reconcile.go:43-73]()

`NewStoreReconciler` computes preset reconciliation concurrency from the configured maximum database connections. It uses half the pool size, with a minimum of one worker and a maximum of five. If the supplied connection count is non-positive, it returns one. [enterprise/coderd/prebuilds/reconcile.go:93-147](), [enterprise/coderd/prebuilds/reconcile.go:149-170]()

| Entity | Role |
|---|---|
| `StoreReconciler` | Owns reconciliation dependencies and lifecycle state, including `running`, `stopped`, and a cancellation function. [enterprise/coderd/prebuilds/reconcile.go:43-71]() |
| `NewStoreReconciler` | Computes concurrency, builds the reconciler, and registers the prebuild metrics collector and reconciliation-duration histogram when a Prometheus registerer is supplied. [enterprise/coderd/prebuilds/reconcile.go:93-147]() |
| `calculateReconciliationConcurrency` | Bounds preset reconciliation concurrency to avoid exhausting the database connection pool. [enterprise/coderd/prebuilds/reconcile.go:149-170]() |
| `Run` | Establishes the reconciliation interval, applies orchestrator authorization to its context, and guards against starting an already-running or stopped reconciler. [enterprise/coderd/prebuilds/reconcile.go:172-200]() |

### Reconciliation Loop Behavior

`Run(ctx)` uses `cfg.ReconciliationInterval`; if the configured value is non-positive, it falls back to five minutes. It creates a child context with prebuild-orchestrator authorization and manages the reconciler’s running state under a mutex. [enterprise/coderd/prebuilds/reconcile.go:172-200]()

The SQL layer provides queries used to describe reconciliation state. `GetTemplatePresetsWithPrebuilds` identifies configured preset pools, while `GetRunningPrebuiltWorkspaces` selects successful, non-deleted workspaces owned by the prebuilds system user and reports whether their root agents are ready. [coderd/database/queries/prebuilds.sql:90-117](), [coderd/database/queries/prebuilds.sql:119-147]()

`CountInProgressPrebuilds` groups pending or running prebuild builds by template, version, transition, and preset. The query limits these counts to active template versions. The provided source does not include the full `CountInProgressPrebuilds` query.

The supplied excerpt of `Run` ends before its ticker-processing logic, so the precise call sequence for snapshotting presets and executing reconciliation actions is not detailed here. [enterprise/coderd/prebuilds/reconcile.go:172-210]()

### Concurrency Control

`calculateReconciliationConcurrency` returns one worker when the maximum database connections are non-positive; otherwise it uses half the pool size, clamped to the inclusive range 1–5. This bounds the concurrency used for preset reconciliation. [enterprise/coderd/prebuilds/reconcile.go:149-170]()

### Diagram: Reconciliation Inputs and Code Entities

```mermaid
flowchart TD
    Run["StoreReconciler.Run"] --> Config["cfg.ReconciliationInterval"]
    Run --> Auth["dbauthz.AsPrebuildsOrchestrator"]
    Run --> LoopState["StoreReconciler.running"]
    Presets["GetTemplatePresetsWithPrebuilds"] --> PresetState["template_version_presets"]
    Running["GetRunningPrebuiltWorkspaces"] --> Ready["ready_agents"]
    InProgress["CountInProgressPrebuilds"] --> PresetState
    PresetState --> Reconcile["StoreReconciler"]
    Ready --> Reconcile
    InProgress --> Reconcile
```

Sources: [enterprise/coderd/prebuilds/reconcile.go:43-71](), [enterprise/coderd/prebuilds/reconcile.go:172-200](), [coderd/database/queries/prebuilds.sql:90-117](), [coderd/database/queries/prebuilds.sql:119-147]()

---

## 3.4.4 Claiming Prebuilt Workspaces

Claiming transfers an eligible prebuilt workspace to the requesting user. A workspace is eligible for claiming when its latest build is a successful start, its template version is active, its current preset matches the requested preset, it is marked ready, and its template has not been deleted. [coderd/database/queries/prebuilds.sql:1-88]()

### `ClaimPrebuiltWorkspace` SQL Query

The `ClaimPrebuiltWorkspace` query atomically updates the selected workspace’s owner and name, along with lifecycle fields supplied for the new owner. It sets `last_used_at` to the claim time and clears `dormant_at` and `deleting_at` to avoid carrying stale lifecycle state into the claimed workspace. [coderd/database/queries/prebuilds.sql:1-18]()

The candidate selection joins `workspaces`, `templates`, `workspace_builds`, and `provisioner_jobs`; it filters by preset, readiness, active template version, successful start transition, and non-deleted template. `LIMIT 1 FOR NO KEY UPDATE OF pw SKIP LOCKED` prevents concurrent requests from selecting the same prebuild. The query returns the claimed workspace ID and name. [coderd/database/queries/prebuilds.sql:19-88]()

| Claim behavior | Implementation detail |
|---|---|
| Candidate ownership | The query selects from `workspaces` where `owner_id` is the prebuilds system user. [coderd/database/queries/prebuilds.sql:38-38]() |
| Preset match | Candidate `template_version_preset_id` must equal the requested preset ID. [coderd/database/queries/prebuilds.sql:54-62]() |
| Readiness and build state | The latest build must be a successful `start`, and the prebuild must have at least one agent, all of which are `ready`. [coderd/database/queries/prebuilds.sql:49-50](), [coderd/database/queries/prebuilds.sql:64-78]() |
| Concurrency safety | Row locking with `SKIP LOCKED` keeps concurrent claims from choosing the same prebuild. [coderd/database/queries/prebuilds.sql:86-86]() |
| Post-claim lifecycle | The update applies owner, name, scheduling, TTL, last-used, dormant, and deletion fields. [coderd/database/queries/prebuilds.sql:2-18]() |

The claim tests exercise successful claims, the absence of eligible prebuilds, and propagated claim errors. They also cover claims in the default and non-default organization scenarios. [enterprise/coderd/prebuilds/claim_test.go:85-124](), [enterprise/coderd/prebuilds/claim_test.go:126-160]()

### Diagram: Claim Selection and Ownership Transfer

```mermaid
sequenceDiagram
    participant Creator as "Workspace create flow"
    participant SQL as "ClaimPrebuiltWorkspace"
    participant DB as "workspaces and related tables"
    Creator->>SQL: "preset_id and new owner details"
    SQL->>DB: "select eligible row with FOR NO KEY UPDATE SKIP LOCKED"
    DB-->>SQL: "one ready matching prebuild or no row"
    SQL->>DB: "update owner, name, and lifecycle fields"
    DB-->>Creator: "workspace id and name"
```

Sources: [coderd/database/queries/prebuilds.sql:1-88](), [enterprise/coderd/prebuilds/claim_test.go:85-160]()

---

## 3.4.5 Membership Management

Prebuild workspaces are initially owned by an unprivileged system pseudo-user named `prebuilds`. The user belongs to the `Everyone` group and can be added to additional groups if required. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:67-73]()

When a prebuild is claimed, ownership transfers from the `prebuilds` user to the requesting user. The claim query updates the workspace’s `owner_id` as part of the same update that changes its name and lifecycle fields. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:88-95](), [coderd/database/queries/prebuilds.sql:1-18]()

The available source excerpt does not show a membership-reconciliation implementation, so this section describes the documented pseudo-user membership and the ownership transfer rather than additional group-management behavior. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:67-73](), [coderd/database/queries/prebuilds.sql:1-18]()

Sources: [docs/admin/templates/extending-templates/prebuilt-workspaces.md:67-73](), [docs/admin/templates/extending-templates/prebuilt-workspaces.md:88-95](), [coderd/database/queries/prebuilds.sql:1-18]()

---

## 3.4.6 Metrics and Observability

When `NewStoreReconciler` receives a non-nil Prometheus registerer, it creates and registers a `MetricsCollector`. It also registers the histogram `coderd_prebuilds_reconciliation_duration_seconds`, which measures the duration of reconciliation cycles. Failure to register the collector is logged but is not treated as fatal. [enterprise/coderd/prebuilds/reconcile.go:129-144]()

The `StoreReconciler` stores the collector separately from its reconciliation-duration histogram. The provided source does not include the implementation of `MetricsCollector`, so the metric names and collection details beyond the histogram should be verified in `enterprise/coderd/prebuilds/metricscollector.go`. [enterprise/coderd/prebuilds/reconcile.go:66-71](), [enterprise/coderd/prebuilds/reconcile.go:129-144]()

### Diagram: Reconciler Metric Registration

```mermaid
flowchart LR
    Constructor["NewStoreReconciler"] --> Check["registerer != nil"]
    Check --> Collector["NewMetricsCollector"]
    Collector --> Register["registerer.Register"]
    Check --> Factory["promauto.With(registerer)"]
    Factory --> Histogram["coderd_prebuilds_reconciliation_duration_seconds"]
```

Sources: [enterprise/coderd/prebuilds/reconcile.go:43-71](), [enterprise/coderd/prebuilds/reconcile.go:129-144]()

---

## 3.4.7 Summary Diagram: System Components and Key Code Entities

The diagram maps the prebuild concepts to code entities: preset pool discovery and ready-workspace state are represented by SQL queries; the reconciler is the enterprise orchestration component; and claiming is implemented by the `ClaimPrebuiltWorkspace` query. [enterprise/coderd/prebuilds/reconcile.go:43-71](), [coderd/database/queries/prebuilds.sql:1-88](), [coderd/database/queries/prebuilds.sql:90-147]()

```mermaid
flowchart TD
    subgraph Pool_management
        Presets["GetTemplatePresetsWithPrebuilds"]
        Ready["GetRunningPrebuiltWorkspaces"]
        Progress["CountInProgressPrebuilds"]
        Reconciler["StoreReconciler"]
        Presets --> Reconciler
        Ready --> Reconciler
        Progress --> Reconciler
    end

    subgraph Claiming
        Claim["ClaimPrebuiltWorkspace"]
        Workspace["workspaces"]
        Claim --> Workspace
    end

    Reconciler --> Pool["prebuild workspace pool"]
    Pool --> Claim
```

Sources: [enterprise/coderd/prebuilds/reconcile.go:43-71](), [coderd/database/queries/prebuilds.sql:1-88](), [coderd/database/queries/prebuilds.sql:90-147]()

---

## 3.4.8 Additional Notes

Prebuilt workspaces have a reconciliation loop for prebuild-specific scheduling features such as TTL and scheduling; they do not follow the regular workspace autostart and autostop scheduling features. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:19-20]()

A stopped, unclaimed prebuild is not destroyed by the reconciliation loop, allowing an administrator to keep it stopped for investigation. [docs/admin/templates/extending-templates/prebuilt-workspaces.md:101-103]()

The reconciliation tests include cases where no presets or no configured prebuilds produce no reconciliation jobs. They also cover cases such as inactive template versions and prebuilds that are already running or queued. [enterprise/coderd/prebuilds/reconcile_test.go:44-94](), [enterprise/coderd/prebuilds/reconcile_test.go:160-197]()

Sources: [docs/admin/templates/extending-templates/prebuilt-workspaces.md:19-20](), [docs/admin/templates/extending-templates/prebuilt-workspaces.md:101-103](), [enterprise/coderd/prebuilds/reconcile_test.go:44-94](), [enterprise/coderd/prebuilds/reconcile_test.go:160-197]()

---

## References and Sources

Sources: [docs/admin/templates/extending-templates/prebuilt-workspaces.md:5-119](), [enterprise/coderd/prebuilds/reconcile.go:43-200](), [enterprise/coderd/prebuilds/reconcile_test.go:44-197](), [enterprise/coderd/prebuilds/claim_test.go:85-160](), [coderd/database/queries/prebuilds.sql:1-147]()

---

# Page: Workspace Agent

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

# Page: Agent Core and HTTP APIs

# Agent Core and HTTP APIs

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
- [agent/boundary_logs_test.go](agent/boundary_logs_test.go)
- [agent/proto/agent.pb.go](agent/proto/agent.pb.go)
- [agent/proto/agent.proto](agent/proto/agent.proto)
- [agent/proto/agent_drpc.pb.go](agent/proto/agent_drpc.pb.go)
- [agent/proto/agent_drpc_old.go](agent/proto/agent_drpc_old.go)
- [agent/reconnectingpty/server.go](agent/reconnectingpty/server.go)
- [cli/agent.go](cli/agent.go)
- [cli/testdata/coder_agent_--help.golden](cli/testdata/coder_agent_--help.golden)
- [coderd/agentapi/api.go](coderd/agentapi/api.go)
- [coderd/agentapi/boundary_logs.go](coderd/agentapi/boundary_logs.go)
- [coderd/agentapi/boundary_logs_test.go](coderd/agentapi/boundary_logs_test.go)
- [coderd/agentapi/manifest.go](coderd/agentapi/manifest.go)
- [coderd/agentapi/manifest_test.go](coderd/agentapi/manifest_test.go)
- [coderd/boundary_logs_test.go](coderd/boundary_logs_test.go)
- [coderd/devtunnel/tunnel_test.go](coderd/devtunnel/tunnel_test.go)
- [coderd/workspaceagents.go](coderd/workspaceagents.go)
- [coderd/workspaceagents_test.go](coderd/workspaceagents_test.go)
- [coderd/workspaceagentsrpc.go](coderd/workspaceagentsrpc.go)
- [coderd/workspaceagentsrpc_internal_test.go](coderd/workspaceagentsrpc_internal_test.go)
- [codersdk/agentsdk/agentsdk.go](codersdk/agentsdk/agentsdk.go)
- [codersdk/agentsdk/convert.go](codersdk/agentsdk/convert.go)
- [codersdk/agentsdk/convert_test.go](codersdk/agentsdk/convert_test.go)
- [docs/reference/api/agents.md](docs/reference/api/agents.md)
- [docs/reference/cli/agent-firewall.md](docs/reference/cli/agent-firewall.md)
- [enterprise/cli/testdata/coder_agent-firewall_--help.golden](enterprise/cli/testdata/coder_agent-firewall_--help.golden)
- [scripts/clidocgen/command.tpl](scripts/clidocgen/command.tpl)
- [scripts/clidocgen/gen.go](scripts/clidocgen/gen.go)
- [scripts/docshtmlcheck/README.md](scripts/docshtmlcheck/README.md)
- [scripts/docshtmlcheck/main.go](scripts/docshtmlcheck/main.go)
- [scripts/docshtmlcheck/main_test.go](scripts/docshtmlcheck/main_test.go)
- [tailnet/proto/tailnet_drpc_old.go](tailnet/proto/tailnet_drpc_old.go)
- [tailnet/proto/version.go](tailnet/proto/version.go)

</details>



## Purpose and Scope

This page describes the workspace agent’s construction and lifecycle, its manifest and reporting contract, the agent-side `agentsdk` client and control-plane `agentapi` RPC server, and the HTTP subsystem surface represented in the supplied files. It focuses on the agent core, the WebSocket RPC transport, file API behavior, and the available boundary-log integration points. [agent/agent.go:87-148]() [codersdk/agentsdk/agentsdk.go:39-68]() [coderd/agentapi/api.go:44-69]() [coderd/workspaceagentsrpc.go:34-41]()

The workspace agent runs in a workspace and connects to `coderd` to exchange configuration and operational data. Its `Options` expose integration points for filesystem access, execution, Tailnet, logging, subsystems, and feature controls. [agent/agent.go:87-128]() [agent/agent.go:131-146]()

Sources: [agent/agent.go:87-148]() [codersdk/agentsdk/agentsdk.go:39-68]() [coderd/agentapi/api.go:44-69]() [coderd/workspaceagentsrpc.go:34-41]()

---

## 1. Agent Core Lifecycle: `agent.Agent`

### 1.1 Agent Construction and Options

`agent.New(options Options) Agent` supplies defaults before constructing the agent: an OS-backed `afero.Fs`, system environment information, temporary/log/script-data directories, metadata and banner refresh intervals, a real clock, a Prometheus registry, an executor, and a stats reporting interval. [agent/agent.go:148-199]()

`Options` is the configuration boundary for the agent. It includes the `Client` used for control-plane connectivity; filesystem and execution dependencies; logging and environment settings; Tailnet and DERP options; enabled subsystems; transfer restrictions; devcontainer and Git options; socket-server configuration; and context configuration. [agent/agent.go:87-128]()

The returned `Agent` interface exposes `HTTPDebug()`, a possibly nil `TailnetConn()`, and `Close()`. [agent/agent.go:141-146]()

Sources: [agent/agent.go:87-199]()

### 1.2 Agent Startup and Shutdown

The hidden `coder agent` CLI command creates a cancellable context, configures logging sinks, and uses a flight recorder for agent logs. Its Linux PID 1 path can spawn a reaper unless disabled; the normal agent process writes a rotating `coder-agent.log` and handles stop signals for graceful shutdown. [cli/agent.go:48-97]() [cli/agent.go:131-165]() [cli/agent.go:167-200]()

The agent is constructed with `agent.New` after CLI configuration is assembled; the supplied startup excerpt establishes defaults and dependencies but does not show the remainder of the constructor or its full startup sequence. [agent/agent.go:148-199]() The test `TestAgent_ImmediateClose` waits for startup notification and then closes the agent, exercising close during startup. [agent/agent_test.go:82-128]()

Sources: [cli/agent.go:48-97]() [cli/agent.go:131-200]() [agent/agent.go:148-199]() [agent/agent_test.go:82-128]()

### 1.3 Logging and Flight Recorder

The CLI defines a default flight-recorder capacity of 1,000 entries. It attaches the recorder to the agent logger, normally at Info level, so below-level entries can be retained without continuously emitting debug logs. [cli/agent.go:43-46]() [cli/agent.go:167-185]()

The disconnect test verifies the intended diagnostic behavior: a debug entry held by the recorder is emitted to the sink after the agent loses its control-plane connection. [agent/agent_test.go:162-207]()

**Diagram: CLI entry point and agent construction**

```mermaid
flowchart LR
  cli_workspaceAgent["cli.workspaceAgent()"] --> logger_FlightRecorder["logger.FlightRecorder()"]
  cli_workspaceAgent --> agent_New["agent.New(options)"]
  agent_New --> agent_Interface["agent.Agent"]
  agent_Interface --> HTTPDebug["HTTPDebug()"]
  agent_Interface --> TailnetConn["TailnetConn()"]
  agent_Interface --> Close["Close()"]
```

Sources: [cli/agent.go:43-46]() [cli/agent.go:48-97]() [cli/agent.go:167-200]() [agent/agent.go:141-148]()

---

## 2. Manifest and Lifecycle Reporting

### 2.1 Manifest Representation

`agentsdk.Manifest` is the agent-facing view of its configuration. It carries agent, workspace, owner, and build identity; environment variables and working-directory information; DERP and connection settings; apps; metadata; scripts; and devcontainers. The struct intentionally excludes secret values so that manifest serialization and logging do not carry secret material. [codersdk/agentsdk/agentsdk.go:104-141]()

The protobuf `Manifest` includes corresponding fields and also has a repeated `WorkspaceSecret` field. Secret values are represented separately from the Go `agentsdk.Manifest`; the SDK defines `WorkspaceSecret.Value` as omitted from JSON serialization. [agent/proto/agent.proto:106-142]() [codersdk/agentsdk/agentsdk.go:104-150]()

The protobuf contract also defines app health and sharing information, script metadata and dependencies, and metadata descriptions. [agent/proto/agent.proto:12-48]() [agent/proto/agent.proto:50-104]()

Sources: [codersdk/agentsdk/agentsdk.go:104-150]() [agent/proto/agent.proto:12-48]() [agent/proto/agent.proto:50-142]()

### 2.2 Lifecycle and Stats Reporting

The agent RPC protocol defines `Stats` and `UpdateStats` messages, including connection counts, traffic counters, latency, session counts, and metrics. [agent/proto/agent.proto:162-223]() The protobuf also defines lifecycle state messages; the supplied excerpt shows the lifecycle enum beginning with `CREATED` and `STARTING`. [agent/proto/agent.proto:225-229]()

On the server side, `workspaceAgentRPC` reads the requested API version, defaulting an omitted version to `2.0`, and validates it against `proto.CurrentVersion`. Its `role` query parameter controls connection monitoring: an omitted role or `role=agent` enables monitoring for backward compatibility. [coderd/workspaceagentsrpc.go:41-72]()

**Diagram: manifest and reporting contract**

```mermaid
flowchart LR
  agentsdk_Manifest["agentsdk.Manifest"] --> ProtoFromManifest["agentsdk.ProtoFromManifest"]
  ProtoFromManifest --> agent_proto_Manifest["agent.proto Manifest"]
  agentsdk_WorkspaceSecret["agentsdk.WorkspaceSecret"] --> agent_proto_WorkspaceSecret["agent.proto WorkspaceSecret"]
  agent_proto_Manifest --> DRPC_Agent_Protocol["DRPC agent protocol"]
  agent_proto_Stats["agent.proto Stats"] --> UpdateStatsRequest["agent.proto UpdateStatsRequest"]
  UpdateStatsRequest --> DRPC_Agent_Protocol
  agent_proto_Lifecycle["agent.proto Lifecycle"] --> DRPC_Agent_Protocol
```

Sources: [codersdk/agentsdk/agentsdk.go:104-150]() [agent/proto/agent.proto:106-142]() [agent/proto/agent.proto:162-229]() [agent/agenttest/client.go:48-79]()

---

## 3. Agent API Integration: `agentsdk` and Control Plane `agentapi`

### 3.1 `agentsdk` Client

`agentsdk.Client` wraps a `codersdk.Client` with agent-specific behavior and embeds a `RefreshableSessionTokenProvider`. `agentsdk.New` installs the provider through `SessionTokenSetup`, allowing setup to depend on the `codersdk.Client` that will use it. [codersdk/agentsdk/agentsdk.go:39-68]()

The client also provides agent-scoped HTTP operations. For example, `GitSSHKey` requests `/api/v2/workspaceagents/me/gitsshkey`, checks for an OK response, and decodes the response as JSON. [codersdk/agentsdk/agentsdk.go:70-89]()

The agent’s `Client` interface requires `ConnectRPC216WithRole`, a DERP map rewriter, and a refreshable session-token provider. [agent/agent.go:131-139]()

Sources: [codersdk/agentsdk/agentsdk.go:39-89]() [agent/agent.go:131-139]()

### 3.2 Control Plane: `agentapi` RPC Server

`agentapi.API` implements the generated `agentproto.DRPCAgentServer` interface and groups its RPC handlers into embedded APIs, including manifest, stats, lifecycle, apps, metadata, logs, scripts, connection logs, sub-agent, boundary-log, and context APIs. [coderd/agentapi/api.go:44-69]()

`agentapi.New` initializes the API and its manifest handler from connection options, including workspace/build identifiers and database access. It also initializes cached workspace fields, with special handling for prebuild workspaces. [coderd/agentapi/api.go:141-170]()

The server exposes a restricted Tailnet service wrapper: the shown wrapper forwards `PostTelemetry`, `StreamDERPMaps`, and `Coordinate` to the underlying Tailnet service. [coderd/agentapi/api.go:71-91]()

### 3.3 WebSocket and Yamux Transport

The control-plane handler `workspaceAgentRPC` accepts the WebSocket at `/api/v2/workspaceagents/me/rpc`, adapts it as a binary network connection, and starts a Yamux server over that connection. [coderd/workspaceagentsrpc.go:34-41]() [coderd/workspaceagentsrpc.go:95-119]()

After loading the workspace and agent from request context, the handler constructs `agentapi.API` with connection-scoped identifiers and control-plane dependencies such as the database, pubsub, stats reporter, metadata batcher, Tailnet coordinator, and update callbacks. [coderd/workspaceagentsrpc.go:77-93]() [coderd/workspaceagentsrpc.go:145-182]()

**Diagram: WebSocket transport mapped to code entities**

```mermaid
flowchart LR
  agentsdk_Client["agentsdk.Client"] --> GET_RPC_Endpoint["GET /api/v2/workspaceagents/me/rpc"]
  GET_RPC_Endpoint --> workspaceAgentRPC["coderd.workspaceAgentRPC"]
  workspaceAgentRPC --> websocket_Accept["websocket.Accept"]
  websocket_Accept --> yamux_Server["yamux.Server"]
  yamux_Server --> agentapi_New["agentapi.New"]
  agentapi_New --> agentapi_API["agentapi.API"]
  agentapi_API --> ManifestAPI["ManifestAPI"]
  agentapi_API --> StatsAPI["StatsAPI"]
  agentapi_API --> LifecycleAPI["LifecycleAPI"]
  agentapi_API --> BoundaryLogsAPI["BoundaryLogsAPI"]
  agentapi_API --> ContextAPI["ContextAPI"]
  agentapi_API --> agentTailnetService["agentTailnetService"]
```

Sources: [codersdk/agentsdk/agentsdk.go:63-68]() [coderd/workspaceagentsrpc.go:34-41]() [coderd/workspaceagentsrpc.go:95-119]() [coderd/workspaceagentsrpc.go:145-182]() [coderd/agentapi/api.go:44-91]() [coderd/agentapi/api.go:141-163]()

---

## 4. HTTP APIs for Agent Subsystems

### 4.1 Subsystem APIs and File Handling

The agent exposes various HTTP APIs for interacting with its subsystems. The main router, `apiHandler`, mounts routes for files, Git, processes, tool calls, desktop, MCP, and context configuration. [agent/agent.go:201-204]()

The `agentfiles.API` implementation defines HTTP handlers for file reads and line-based file reads. `HandleReadFile` parses `path`, `offset`, and `limit`, rejects invalid or excess query parameters, then delegates to `streamFile`. [coderd/workspaceagents.go:64-99]()

`streamFile` requires an absolute path, opens the file through the configured filesystem, maps missing and permission errors to HTTP status codes, rejects directories, and streams a byte range selected by offset and limit. It chooses a MIME type from the extension and falls back to `application/octet-stream`. [agent/agent.go:201-204]()

`HandleReadFileLines` parses limits for file size, line length, response lines, and response bytes, then returns the result of `readFileLines` as JSON. The implementation validates absolute paths, reports missing or inaccessible files, rejects directories, and enforces the configured maximum file size. [agent/agent.go:201-204]()

The agent’s `Options` expose subsystem configuration for Git, devcontainers, execution, and context. The supplied excerpts establish these integration points, but do not include enough handler or router implementation to document their HTTP routes or request/response behavior. [agent/agent.go:108-123]()

`agentapi.API` includes `BoundaryLogsAPI` and `ContextAPI` handlers on the control-plane RPC side. A boundary-log proxy package is also wired into the CLI’s agent configuration imports; the supplied excerpts do not show its protocol or data flow. [coderd/agentapi/api.go:47-62]() [cli/agent.go:29-35]()

**Diagram: file API request path and verified subsystem boundaries**

```mermaid
flowchart LR
  HTTPRequest["HTTP request"]
  HTTPRequest --> agent_apiHandler["agent.apiHandler"]
  agent_apiHandler --> filesAPI_Routes["a.filesAPI.Routes()"]
  filesAPI_Routes --> HandleReadFile["HandleReadFile"]
  HandleReadFile --> QueryParamParser["QueryParamParser"]
  QueryParamParser --> streamFile["streamFile"]
  streamFile --> api_filesystem["api.filesystem"]
  api_filesystem --> HTTPByteRangeResponse["HTTP byte-range response"]
  filesAPI_Routes --> HandleReadFileLines["HandleReadFileLines"]
  HandleReadFileLines --> readFileLines["readFileLines"]
  readFileLines --> api_filesystem
  agent_apiHandler --> gitAPI_Routes["a.gitAPI.Routes()"]
  agent_apiHandler --> processAPI_Routes["a.processAPI.Routes()"]
  agent_apiHandler --> contextConfigAPI_Routes["a.contextConfigAPI.Routes()"]
  agent_Options["agent.Options"]
  agent_Options --> GitAPIOptions["GitAPIOptions"]
  agent_Options --> Execer["Execer"]
  agent_Options --> ContextConfig["ContextConfig"]
  agent_Options --> agentdesktop_subsystem["agentdesktop subsystem"]
```

Sources: [agent/agent.go:201-204]() [coderd/workspaceagents.go:64-99]() [agent/agent.go:108-123]() [agent/agent.go:57-59]() [coderd/agentapi/api.go:47-62]() [cli/agent.go:29-35]()

### 4.2 Boundary Logs

The agent includes a `boundarylogproxy` package, which is imported by the CLI. [cli/agent.go:30]() This proxy is responsible for handling boundary logs, which are logs generated by processes running within the workspace that need to be forwarded to the control plane. The `agentapi.API` on the control plane includes a `BoundaryLogsAPI` handler to receive these logs. [coderd/agentapi/api.go:60]()

The `agent.apiHandler` also includes `agentchat.Middleware` and `a.toolCalls.Middleware`, indicating that chat-related and tool-call-related HTTP requests are processed, potentially generating boundary logs. [agent/agent.go:201-204]()

Sources: [cli/agent.go:30]() [coderd/agentapi/api.go:60]() [agent/agent.go:201-204]()

---

## 5. Summary Table of Key Code Entities

| Component | Package/path | Role |
|---|---|---|
| `Agent` and `New` | `agent/agent.go` | Agent interface, options, and constructor defaults. [agent/agent.go:87-199]() |
| `Options` | `agent/agent.go` | Agent dependencies, feature settings, and subsystem configuration. [agent/agent.go:87-128]() |
| `Manifest` | `codersdk/agentsdk/agentsdk.go` | Agent-visible configuration without secret values. [codersdk/agentsdk/agentsdk.go:104-150]() |
| Agent protocol | `agent/proto/agent.proto` | Protobuf messages for manifest, stats, lifecycle, apps, and secrets. [agent/proto/agent.proto:12-48]() [agent/proto/agent.proto:106-229]() |
| `Client` | `codersdk/agentsdk/agentsdk.go` | Agent-scoped wrapper around `codersdk.Client`. [codersdk/agentsdk/agentsdk.go:39-89]() |
| `API` | `coderd/agentapi/api.go` | Control-plane implementation of the agent dRPC server. [coderd/agentapi/api.go:44-69]() |
| `workspaceAgentRPC` | `coderd/workspaceagentsrpc.go` | WebSocket/Yamux endpoint that creates the per-connection agent API. [coderd/workspaceagentsrpc.go:34-41]() [coderd/workspaceagentsrpc.go:95-119]() |
| `agentfiles.API` handlers | `agent/agent.go` | File and line-based file read handlers. [agent/agent.go:201-204]() |
| `apiHandler` | `agent/agent.go` | Main HTTP router for agent subsystems. [agent/agent.go:201-204]() |
| `boundarylogproxy` | `agent/boundarylogproxy` | Package for handling and forwarding boundary logs. [cli/agent.go:30]() |

Sources: [agent/agent.go:87-199]() [codersdk/agentsdk/agentsdk.go:39-150]() [agent/proto/agent.proto:12-229]() [coderd/agentapi/api.go:44-69]() [coderd/workspaceagentsrpc.go:34-41]() [coderd/workspaceagentsrpc.go:95-119]() [agent/agent.go:201-204]() [cli/agent.go:30]()

---

# Page: SSH, Terminals and Port Forwarding

# SSH, Terminals and Port Forwarding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/pnpm-install/action.yml](.github/actions/pnpm-install/action.yml)
- [.github/actions/setup-mise/action.yml](.github/actions/setup-mise/action.yml)
- [.github/dependabot.yaml](.github/dependabot.yaml)
- [.github/workflows/dependabot.yaml](.github/workflows/dependabot.yaml)
- [cli/agent_test.go](cli/agent_test.go)
- [cli/configssh.go](cli/configssh.go)
- [cli/configssh_internal_test.go](cli/configssh_internal_test.go)
- [cli/configssh_other.go](cli/configssh_other.go)
- [cli/configssh_test.go](cli/configssh_test.go)
- [cli/configssh_windows.go](cli/configssh_windows.go)
- [cli/exp_rpty.go](cli/exp_rpty.go)
- [cli/exp_rpty_test.go](cli/exp_rpty_test.go)
- [cli/open.go](cli/open.go)
- [cli/open_internal_test.go](cli/open_internal_test.go)
- [cli/open_test.go](cli/open_test.go)
- [cli/portforward.go](cli/portforward.go)
- [cli/portforward_internal_test.go](cli/portforward_internal_test.go)
- [cli/portforward_test.go](cli/portforward_test.go)
- [cli/resetpassword_test.go](cli/resetpassword_test.go)
- [cli/root_test.go](cli/root_test.go)
- [cli/server_createadminuser.go](cli/server_createadminuser.go)
- [cli/server_createadminuser_test.go](cli/server_createadminuser_test.go)
- [cli/speedtest.go](cli/speedtest.go)
- [cli/ssh.go](cli/ssh.go)
- [cli/ssh_internal_test.go](cli/ssh_internal_test.go)
- [cli/ssh_test.go](cli/ssh_test.go)
- [cli/testdata/coder_config-ssh_--help.golden](cli/testdata/coder_config-ssh_--help.golden)
- [cli/testdata/coder_open_--help.golden](cli/testdata/coder_open_--help.golden)
- [cli/testdata/coder_open_app_--help.golden](cli/testdata/coder_open_app_--help.golden)
- [cli/testdata/coder_ssh_--help.golden](cli/testdata/coder_ssh_--help.golden)
- [cli/vscodessh.go](cli/vscodessh.go)
- [docs/reference/cli/config-ssh.md](docs/reference/cli/config-ssh.md)
- [docs/reference/cli/ssh.md](docs/reference/cli/ssh.md)
- [enterprise/cli/proxyserver_test.go](enterprise/cli/proxyserver_test.go)
- [enterprise/cli/server_test.go](enterprise/cli/server_test.go)
- [site/e2e/tests/deployment/general.spec.ts](site/e2e/tests/deployment/general.spec.ts)
- [site/e2e/tests/deployment/security.spec.ts](site/e2e/tests/deployment/security.spec.ts)
- [site/src/components/TableLoader/TableLoader.stories.tsx](site/src/components/TableLoader/TableLoader.stories.tsx)
- [site/src/index.css](site/src/index.css)
- [site/src/modules/terminal/WorkspaceTerminal.tsx](site/src/modules/terminal/WorkspaceTerminal.tsx)
- [site/src/modules/terminal/WorkspaceTerminalAlerts.tsx](site/src/modules/terminal/WorkspaceTerminalAlerts.tsx)
- [site/src/pages/AgentsPage/components/ChatAccessDeniedAlert.tsx](site/src/pages/AgentsPage/components/ChatAccessDeniedAlert.tsx)
- [site/src/pages/AgentsPage/components/TerminalPanel.stories.tsx](site/src/pages/AgentsPage/components/TerminalPanel.stories.tsx)
- [site/src/pages/AgentsPage/components/TerminalPanel.tsx](site/src/pages/AgentsPage/components/TerminalPanel.tsx)
- [site/src/pages/AgentsPage/components/WorkspaceUploadPreview.stories.tsx](site/src/pages/AgentsPage/components/WorkspaceUploadPreview.stories.tsx)
- [site/src/pages/AgentsPage/components/WorkspaceUploadPreview.tsx](site/src/pages/AgentsPage/components/WorkspaceUploadPreview.tsx)
- [site/src/pages/AgentsPage/context/TerminalClientSessionContext.tsx](site/src/pages/AgentsPage/context/TerminalClientSessionContext.tsx)
- [site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.test.ts](site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.test.ts)
- [site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.ts](site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.ts)
- [site/src/pages/AgentsPage/utils/chatInputContent.test.ts](site/src/pages/AgentsPage/utils/chatInputContent.test.ts)
- [site/src/pages/AgentsPage/utils/chatInputContent.ts](site/src/pages/AgentsPage/utils/chatInputContent.ts)
- [site/src/pages/TerminalPage/TerminalPage.test.tsx](site/src/pages/TerminalPage/TerminalPage.test.tsx)
- [site/src/pages/TerminalPage/TerminalPage.tsx](site/src/pages/TerminalPage/TerminalPage.tsx)
- [site/src/utils/terminal.test.ts](site/src/utils/terminal.test.ts)
- [site/src/utils/terminal.ts](site/src/utils/terminal.ts)
- [testutil/net.go](testutil/net.go)

</details>



## Purpose and scope

This page describes the workspace access paths visible in the supplied code excerpts: the CLI’s `ssh` command and SSH configuration generation, the web terminal’s page and component, and the relationship between those entry points and the workspace agent. The supplied excerpts do not show the implementation of `agent/agentssh`, port-forwarding commands or APIs, or `cli/open.go`; those internals are therefore identified as code areas to inspect rather than described speculatively. [cli/ssh.go:38-46]() [cli/configssh.go:29-70]() [site/src/pages/TerminalPage/TerminalPage.tsx:13-25]()

Sources: [cli/ssh.go:38-46](), [cli/configssh.go:29-70](), [site/src/pages/TerminalPage/TerminalPage.tsx:13-25]()

---

## 1. SSH agent server (`agentssh`)

### Purpose and code boundary

The CLI imports `agent/agentssh`, and the SSH command’s usage text distinguishes `coder ssh` from the standard SSH client: users needing full SSH functionality are directed to `coder config-ssh`. The supplied excerpt does not include the `agent/agentssh` implementation, so it does not establish the server’s authentication, session, PTY, forwarding, or reconnect behavior. [cli/ssh.go:38-40]() [cli/ssh.go:147-157]()

| Code area | What the supplied excerpt establishes |
|---|---|
| `cli/ssh.go` | Defines the `ssh` CLI command, its arguments, selected flags, retry helpers, and some connection setup. [cli/ssh.go:56-76]() [cli/ssh.go:123-157]() [cli/ssh.go:216-229]() |
| `agent/agentssh` | Is imported by the CLI; the server implementation is not included in the supplied excerpts. [cli/ssh.go:38-40]() |
| `cli/ssh_test.go` | Exercises CLI SSH behavior, including workspace-name forms and connection logging. [cli/ssh_test.go:82-135]() [cli/ssh_test.go:138-179]() |

Sources: [cli/ssh.go:38-40](), [cli/ssh.go:56-76](), [cli/ssh.go:123-157](), [cli/ssh_test.go:82-135]()

### CLI-to-agent relationship

`RootCmd.ssh()` defines `coder ssh <workspace> [command]`. Its handler initializes a Coder API client and a `workspacesdk.Client`, derives the requested remote command from arguments after the workspace name, and captures a client session ID for telemetry correlation. The excerpt shows the beginning of connection setup but not the complete dialing or SSH-session flow. [cli/ssh.go:123-157]() [cli/ssh.go:216-229]()

The CLI’s workspace-name completion queries the current user’s workspaces, retrieves template-version resources, and offers either a workspace name or `workspace.agent` choices depending on how many agents are present. This is completion behavior; it does not by itself establish how the server resolves SSH hostnames. [cli/ssh.go:171-215]()

**Diagram: CLI entry point and known agent boundary**

```mermaid
flowchart LR
    User["User"]
    SSHCmd["RootCmd.ssh"]
    SDK["codersdk.Client"]
    WorkspaceSDK["workspacesdk.New"]
    AgentSSH["agent/agentssh"]
    Workspace["Workspace agent"]

    User --> SSHCmd
    SSHCmd --> SDK
    SSHCmd --> WorkspaceSDK
    WorkspaceSDK --> AgentSSH
    AgentSSH --> Workspace
```

Sources: [cli/ssh.go:38-46](), [cli/ssh.go:216-229]()

The diagram shows the CLI’s imports and initialization boundary, not the omitted transport calls or the implementation of the `agent/agentssh` server. [cli/ssh.go:38-46]() [cli/ssh.go:216-229]()

Sources: [cli/ssh.go:38-46](), [cli/ssh.go:216-229]()

---

## 2. CLI SSH command and configuration

### `coder ssh`

`RootCmd.ssh()` registers the command as `ssh <workspace> [command]` and requires at least one argument for the workspace name. Its help text says that it does not have full parity with standard SSH and recommends `coder config-ssh` when full SSH functionality is needed. [cli/ssh.go:123-170]()

The command’s declared options include stdio and TTY controls, agent and GPG forwarding, remote forwards, environment variables, workspace polling, and container selection. The handler initializes the API and workspace SDK clients, joins arguments after the workspace into a remote command string, and obtains a session ID from context. [cli/ssh.go:123-146]() [cli/ssh.go:216-229]()

Transient connection retries are implemented by `retryWithInterval`. `isRetryableError` treats connection errors and SDK errors with HTTP status 500 or greater as retryable, while excluding cancellation and deadline-exceeded errors. The retry helper stops on success, a non-retryable error, exhaustion of attempts, or context cancellation. [cli/ssh.go:76-121]()

| Concern | Code symbol or behavior |
|---|---|
| Command registration | `RootCmd.ssh()` registers `ssh <workspace> [command]`. [cli/ssh.go:123-157]() |
| Argument validation | Middleware rejects invocations without a workspace argument. [cli/ssh.go:158-170]() |
| Completion | Completion queries the user’s workspaces and their template-version resources. [cli/ssh.go:171-215]() |
| Remote command | The handler joins arguments following the workspace into a command string. [cli/ssh.go:216-229]() |
| Retry policy | `isRetryableError` and `retryWithInterval` define retry classification and loop behavior. [cli/ssh.go:76-121]() |
| Session correlation | The handler reads the client session ID from invocation context. [cli/ssh.go:216-220]() |

Sources: [cli/ssh.go:76-121](), [cli/ssh.go:123-229]()

### `coder config-ssh`

`cli/configssh.go` defines `sshConfigOptions`, which holds SSH options and configuration-generation settings such as host prefix or suffix, wildcard behavior, and proxy-command handling. The file defines markers for the managed section and a header warning that the section is managed by Coder. [cli/configssh.go:29-70]()

`addOptions` delegates each option to `addOption`. That method parses an option using `codersdk.ParseSSHConfigOption`, ignores keys already marked removed, appends non-empty values, and records empty values as removals. [cli/configssh.go:72-106]()

`writeToBuffer` prepares escaped values for the Coder binary and global configuration path, builds command flags, and serializes host blocks. With `noWildcard`, it generates individual host blocks from `workspaceNames`; otherwise it can generate a wildcard host block. The shown prefix block writes a `ProxyCommand` that invokes the Coder binary with `ssh --stdio`. [cli/configssh.go:125-203]()

| Setting or method | Role |
|---|---|
| `sshConfigOptions` | Holds generation options, including prefix/suffix, explicit-host behavior, SSH options, and workspace names. [cli/configssh.go:44-70]() |
| `addOptions` / `addOption` | Parse options and represent empty values as removals. [cli/configssh.go:72-106]() |
| `writeToBuffer` | Escapes command paths and writes SSH host configuration into a buffer. [cli/configssh.go:125-159]() |
| `noWildcard` | Selects individual host blocks using `workspaceNames` in the shown prefix-generation branch. [cli/configssh.go:161-203]() |
| `ProxyCommand` | Routes standard SSH through `coder ssh --stdio` in the shown prefix-generation branches. [cli/configssh.go:161-203]() |

Sources: [cli/configssh.go:29-70](), [cli/configssh.go:72-106](), [cli/configssh.go:125-203]()

**Diagram: User-facing SSH configuration mapped to code entities**

```mermaid
flowchart LR
    User["User runs coder config-ssh"]
    Options["sshConfigOptions"]
    Parse["addOptions and addOption"]
    Serialize["writeToBuffer"]
    Host["Host block"]
    Proxy["ProxyCommand coder ssh --stdio"]
    OpenSSH["OpenSSH client"]

    User --> Options
    Options --> Parse
    Parse --> Serialize
    Serialize --> Host
    Host --> Proxy
    OpenSSH --> Host
```

Sources: [cli/configssh.go:29-70](), [cli/configssh.go:72-106](), [cli/configssh.go:125-203]()

The user guide documents the workflow of logging in, running `coder config-ssh`, and then connecting to a generated `coder.<workspaceName>` host. It also describes `--dry-run` and `--no-wildcard` as user-facing options. [docs/reference/cli/config-ssh.md]()

Sources: [docs/reference/cli/config-ssh.md]()

### Remote command argument semantics

The user guide explains that arguments after `--` are joined into one command string, consistent with the SSH exec request being a single string. Because the local shell removes its own quoting before the CLI receives the arguments, shell quotes are not preserved as nested remote quoting. The documented alternatives include sending a script through stdin or invoking a script file. [docs/reference/cli/ssh.md]()

Sources: [docs/reference/cli/ssh.md]()

---

## 3. Reconnecting PTY and web terminal

### Web terminal page and session identity

`TerminalPage` resolves the workspace and optional agent from route parameters and queries `workspaceByOwnerAndName`. It reads a `reconnect` query parameter or generates a UUID, then writes that token back into the URL when needed. Separately, it creates a session ID for correlating logs, requests, and telemetry; the code comments distinguish this per-page session ID from the URL-persisted reconnection token. [site/src/pages/TerminalPage/TerminalPage.tsx:27-63]() [site/src/pages/TerminalPage/TerminalPage.tsx:140-154]()

The page reports workspace usage with `usageApp: "reconnecting-pty"` and the current connection status, workspace ID, and agent ID. This identifies the usage-reporting label in the page; the supplied excerpt does not show the agent-side PTY persistence mechanism. [site/src/pages/TerminalPage/TerminalPage.tsx:90-100]()

Sources: [site/src/pages/TerminalPage/TerminalPage.tsx:27-63](), [site/src/pages/TerminalPage/TerminalPage.tsx:90-100](), [site/src/pages/TerminalPage/TerminalPage.tsx:140-154]()

### `WorkspaceTerminal`

`WorkspaceTerminal` accepts an `agentId`, connection-status and error callbacks, a `reconnectionToken`, and a `sessionId`. It holds references to the terminal wrapper, fit addon, and WebSocket, and exposes a `refit` method through its imperative handle. [site/src/modules/terminal/WorkspaceTerminal.tsx:36-68]() [site/src/modules/terminal/WorkspaceTerminal.tsx:77-120]() [site/src/modules/terminal/WorkspaceTerminal.tsx:173-206]()

When visible, the component creates an xterm `Terminal`, configures its font and terminal options, optionally loads a WebGL or canvas renderer, and loads a `FitAddon`. The supplied excerpt does not include the later connection setup, message protocol, or reconnection loop, so those details cannot be established here. [site/src/modules/terminal/WorkspaceTerminal.tsx:208-243]()

The component also implements clipboard copy/paste handling and checks terminal dimensions before returning them. Its `refit` method avoids fitting a zero-sized mount node and calls the fit addon twice to address a documented first-fit overflow issue. [site/src/modules/terminal/WorkspaceTerminal.tsx:121-170]() [site/src/modules/terminal/WorkspaceTerminal.tsx:173-198]()

### Web terminal data flow

**Diagram: Page state and terminal component entities**

```mermaid
flowchart TD
    Browser["Browser"]
    Page["TerminalPage"]
    WorkspaceQuery["workspaceByOwnerAndName"]
    UsageQuery["workspaceUsage"]
    Terminal["WorkspaceTerminal"]
    Xterm["Terminal"]
    WebSocket["websocket-ts Websocket"]

    Browser --> Page
    Page --> WorkspaceQuery
    Page --> UsageQuery
    Page --> Terminal
    Terminal --> Xterm
    Terminal --> WebSocket
```

Sources: [site/src/pages/TerminalPage/TerminalPage.tsx:4-25](), [site/src/pages/TerminalPage/TerminalPage.tsx:27-100](), [site/src/modules/terminal/WorkspaceTerminal.tsx:18-34](), [site/src/modules/terminal/WorkspaceTerminal.tsx:208-243]()

The diagram associates the page’s imports and component state with the terminal implementation’s visible dependencies. The supplied excerpt imports `Websocket` and stores a WebSocket reference, but does not show the code that constructs or uses the connection. [site/src/modules/terminal/WorkspaceTerminal.tsx:18-23]() [site/src/modules/terminal/WorkspaceTerminal.tsx:101-104]()

Sources: [site/src/modules/terminal/WorkspaceTerminal.tsx:18-23](), [site/src/modules/terminal/WorkspaceTerminal.tsx:101-104]()

### User-facing behavior

The workspace-access guide describes the web terminal as browser-based and identifies xterm.js and WebSocket technology. It lists persistent sessions, Unicode support, and clickable URLs as user-facing features. [site/src/pages/AgentsPage/components/TerminalPanel.tsx:19-24]()

Sources: [site/src/pages/AgentsPage/components/TerminalPanel.tsx:19-24]()

---

## 4. X11 and JetBrains tracking

The supplied excerpts do not include X11 tracking or JetBrains-specific SSH implementation. The CLI imports `agent/agentssh`, but that import alone does not show whether or how the package handles either feature. The workspace-access guide documents JetBrains Gateway as a supported way to connect to workspaces, but does not describe SSH tracking internals. [cli/ssh.go:38-40]()

Sources: [cli/ssh.go:38-40]()

---

## 5. Port forwarding

Port-forwarding implementation details are not present in the supplied file excerpts. The web terminal page does show one related integration: when a terminal link is opened, `handleWebLink` passes the URI, the preferred wildcard hostname, agent name, workspace name, and username to `openMaybePortForwardedURL`. This establishes that terminal link handling can use a port-forward-aware URL helper; it does not establish the CLI `portforward` command or the server-side port-sharing protocol. [site/src/pages/TerminalPage/TerminalPage.tsx:22-24]() [site/src/pages/TerminalPage/TerminalPage.tsx:102-112]()

Sources: [site/src/pages/TerminalPage/TerminalPage.tsx:22-24](), [site/src/pages/TerminalPage/TerminalPage.tsx:102-112]()

**Diagram: Terminal links and the port-forward URL helper**

```mermaid
flowchart LR
    Link["Terminal link"]
    Handler["TerminalPage.handleWebLink"]
    Helper["openMaybePortForwardedURL"]
    Hostname["proxy.preferredWildcardHostname"]
    Workspace["workspace and agent names"]

    Link --> Handler
    Handler --> Helper
    Hostname --> Helper
    Workspace --> Helper
```

Sources: [site/src/pages/TerminalPage/TerminalPage.tsx:22-24](), [site/src/pages/TerminalPage/TerminalPage.tsx:102-112]()

---

## 6. CLI `open` command

The supplied excerpts include `cli/open_test.go` but not `cli/open.go`, so the command’s implementation cannot be described in detail. The tests show that `open vscode` cases check generated URL parameters for the Coder URL, owner, workspace, agent, folder, and optional token. They also cover relative and absolute paths and operation from inside a workspace environment. [cli/open_test.go:36-47]() [cli/open_test.go:61-120]() [cli/open_test.go:144-167]()

Sources: [cli/open_test.go:36-47](), [cli/open_test.go:61-120](), [cli/open_test.go:144-167]()

---

## 7. End-to-end code map

**Diagram: Natural-language access paths mapped to code entities**

```mermaid
flowchart LR
    User["Workspace user"]
    CLI["RootCmd.ssh"]
    Retry["retryWithInterval"]
    Config["sshConfigOptions"]
    Writer["writeToBuffer"]
    Proxy["ProxyCommand coder ssh --stdio"]
    Page["TerminalPage"]
    Terminal["WorkspaceTerminal"]
    Usage["workspaceUsage"]
    PortURL["openMaybePortForwardedURL"]
    AgentSSH["agent/agentssh"]
    ExpRpty["exp rpty"]

    User --> CLI
    CLI --> Retry
    User --> Config
    Config --> Writer
    Writer --> Proxy
    Proxy --> CLI
    User --> Page
    Page --> Terminal
    Page --> Usage
    Page --> PortURL
    CLI -.-> AgentSSH
    User --> ExpRpty
```

Sources: [cli/ssh.go:38-40](), [cli/ssh.go:76-121](), [cli/ssh.go:123-229](), [cli/configssh.go:44-70](), [cli/configssh.go:125-203](), [site/src/pages/TerminalPage/TerminalPage.tsx:22-25](), [site/src/pages/TerminalPage/TerminalPage.tsx:90-112](), [site/src/modules/terminal/WorkspaceTerminal.tsx:36-68](), [cli/exp_rpty.go:1-16]()

The dotted relationship indicates only that `cli/ssh.go` imports `agent/agentssh`; the supplied code does not show the call path into its server. [cli/ssh.go:38-40]()

Sources: [cli/ssh.go:38-40]()

---

## 8. Core commands and files

| Area | Code pointer | What is established by the supplied excerpts |
|---|---|---|
| CLI SSH | `cli/ssh.go` | Command registration, argument validation, completion, retry helpers, and the beginning of connection setup. [cli/ssh.go:76-121]() [cli/ssh.go:123-229]() |
| SSH configuration | `cli/configssh.go` | Option parsing and serialization of managed host blocks, including shown `ProxyCommand` generation. [cli/configssh.go:29-70]() [cli/configssh.go:72-106]() [cli/configssh.go:125-203]() |
| SSH CLI tests | `cli/ssh_test.go` | SSH command tests, workspace-name forms, and connection-log assertions. [cli/ssh_test.go:82-135]() [cli/ssh_test.go:138-179]() |
| SSH configuration tests | `cli/configssh_test.go` | Configuration generation setup and validation tests, including unsafe server configuration cases. [cli/configssh_test.go:62-90]() [cli/configssh_test.go:175-230]() |
| Web terminal page | `site/src/pages/TerminalPage/TerminalPage.tsx` | Workspace and agent selection, reconnection-token URL handling, usage reporting, and port-forward-aware link handling. [site/src/pages/TerminalPage/TerminalPage.tsx:27-63]() [site/src/pages/TerminalPage/TerminalPage.tsx:90-112]() [site/src/pages/TerminalPage/TerminalPage.tsx:140-154]() |
| Web terminal component | `site/src/modules/terminal/WorkspaceTerminal.tsx` | Terminal props, terminal setup, renderer selection, fit behavior, and clipboard handling. [site/src/modules/terminal/WorkspaceTerminal.tsx:36-68]() [site/src/modules/terminal/WorkspaceTerminal.tsx:121-198]() [site/src/modules/terminal/WorkspaceTerminal.tsx:208-243]() |
| Port-forward URL handling | `site/src/pages/TerminalPage/TerminalPage.tsx` | `handleWebLink` calls `openMaybePortForwardedURL`; the helper implementation is not included. [site/src/pages/TerminalPage/TerminalPage.tsx:102-112]() |
| `open` command | `cli/open_test.go` | Tests assert URL fields and folder/token behavior; the implementation file is not included. [cli/open_test.go:144-167]() |
| `exp rpty` command | `cli/exp_rpty.go` | Registers the experimental reconnecting PTY command. [cli/exp_rpty.go:1-16]() |
| `exp rpty` tests | `cli/exp_rpty_test.go` | Tests the experimental reconnecting PTY command, including command execution and container support. [cli/exp_rpty_test.go:26-89]() [cli/exp_rpty_test.go:104-164]() |

Sources: [cli/ssh.go:76-121](), [cli/ssh.go:123-229](), [cli/configssh.go:29-203](), [cli/ssh_test.go:82-179](), [cli/configssh_test.go:62-90](), [cli/configssh_test.go:175-230](), [site/src/pages/TerminalPage/TerminalPage.tsx:27-154](), [site/src/modules/terminal/WorkspaceTerminal.tsx:36-243](), [cli/open_test.go:144-167](), [cli/exp_rpty.go:1-16](), [cli/exp_rpty_test.go:26-89](), [cli/exp_rpty_test.go:104-164]()

---

# Page: Dev Containers and Sub-agents

# Dev Containers and Sub-agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/agentcontainers/acmock/acmock.go](agent/agentcontainers/acmock/acmock.go)
- [agent/agentcontainers/acmock/doc.go](agent/agentcontainers/acmock/doc.go)
- [agent/agentcontainers/api.go](agent/agentcontainers/api.go)
- [agent/agentcontainers/api_test.go](agent/agentcontainers/api_test.go)
- [agent/agentcontainers/devcontainer.go](agent/agentcontainers/devcontainer.go)
- [agent/agentcontainers/devcontainercli.go](agent/agentcontainers/devcontainercli.go)
- [agent/agentcontainers/devcontainercli_test.go](agent/agentcontainers/devcontainercli_test.go)
- [agent/agentcontainers/subagent.go](agent/agentcontainers/subagent.go)
- [agent/agentcontainers/subagent_test.go](agent/agentcontainers/subagent_test.go)
- [agent/agentcontainers/testdata/devcontainercli/parse/up.golden](agent/agentcontainers/testdata/devcontainercli/parse/up.golden)
- [agent/agentfiles/files.go](agent/agentfiles/files.go)
- [agent/agentfiles/files_test.go](agent/agentfiles/files_test.go)
- [agent/api.go](agent/api.go)
- [coderd/mcp/testdata/workspace_tools/read_file.json.golden](coderd/mcp/testdata/workspace_tools/read_file.json.golden)
- [codersdk/toolsdk/workspacetools/descriptions.go](codersdk/toolsdk/workspacetools/descriptions.go)
- [codersdk/toolsdk/workspacetools/files.go](codersdk/toolsdk/workspacetools/files.go)
- [codersdk/workspaceagents.go](codersdk/workspaceagents.go)
- [codersdk/workspacesdk/acp_test.go](codersdk/workspacesdk/acp_test.go)
- [codersdk/workspacesdk/agentconn.go](codersdk/workspacesdk/agentconn.go)
- [codersdk/workspacesdk/agentconn_test.go](codersdk/workspacesdk/agentconn_test.go)
- [codersdk/workspacesdk/agentconnmock/agentconnmock.go](codersdk/workspacesdk/agentconnmock/agentconnmock.go)
- [site/src/components/Latency/Latency.stories.tsx](site/src/components/Latency/Latency.stories.tsx)
- [site/src/components/Logs/LogLine.tsx](site/src/components/Logs/LogLine.tsx)
- [site/src/components/Logs/Logs.tsx](site/src/components/Logs/Logs.tsx)
- [site/src/components/PageHeader/FullWidthPageHeader.tsx](site/src/components/PageHeader/FullWidthPageHeader.tsx)
- [site/src/components/Paywall/PaywallSmall.tsx](site/src/components/Paywall/PaywallSmall.tsx)
- [site/src/components/Tabs/Tabs.stories.tsx](site/src/components/Tabs/Tabs.stories.tsx)
- [site/src/components/Tabs/Tabs.test.tsx](site/src/components/Tabs/Tabs.test.tsx)
- [site/src/components/Tabs/Tabs.tsx](site/src/components/Tabs/Tabs.tsx)
- [site/src/components/Tabs/utils/useKebabMenu.test.tsx](site/src/components/Tabs/utils/useKebabMenu.test.tsx)
- [site/src/components/Tabs/utils/useKebabMenu.ts](site/src/components/Tabs/utils/useKebabMenu.ts)
- [site/src/modules/resources/AgentDevcontainerCard.stories.tsx](site/src/modules/resources/AgentDevcontainerCard.stories.tsx)
- [site/src/modules/resources/AgentDevcontainerCard.tsx](site/src/modules/resources/AgentDevcontainerCard.tsx)
- [site/src/modules/resources/AgentLogs/AgentLogLine.test.tsx](site/src/modules/resources/AgentLogs/AgentLogLine.test.tsx)
- [site/src/modules/resources/AgentLogs/AgentLogLine.tsx](site/src/modules/resources/AgentLogs/AgentLogLine.tsx)
- [site/src/modules/resources/AgentLogs/AgentLogs.stories.tsx](site/src/modules/resources/AgentLogs/AgentLogs.stories.tsx)
- [site/src/modules/resources/AgentLogs/AgentLogs.tsx](site/src/modules/resources/AgentLogs/AgentLogs.tsx)
- [site/src/modules/resources/AgentRow.stories.tsx](site/src/modules/resources/AgentRow.stories.tsx)
- [site/src/modules/resources/AgentRow.test.tsx](site/src/modules/resources/AgentRow.test.tsx)
- [site/src/modules/resources/AgentRow.tsx](site/src/modules/resources/AgentRow.tsx)
- [site/src/modules/resources/DownloadSelectedAgentLogsButton.tsx](site/src/modules/resources/DownloadSelectedAgentLogsButton.tsx)
- [site/src/modules/workspaces/WorkspaceBuildLogs/WorkspaceBuildLogs.tsx](site/src/modules/workspaces/WorkspaceBuildLogs/WorkspaceBuildLogs.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/CreateWorkspaceTool.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/CreateWorkspaceTool.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/LogNotice.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/LogNotice.tsx)
- [site/src/pages/AgentsPage/context/ChatWorkspaceContext.tsx](site/src/pages/AgentsPage/context/ChatWorkspaceContext.tsx)
- [site/src/pages/WorkspaceBuildPage/WorkspaceBuildPage.tsx](site/src/pages/WorkspaceBuildPage/WorkspaceBuildPage.tsx)
- [site/src/pages/WorkspaceBuildPage/WorkspaceBuildPageView.stories.tsx](site/src/pages/WorkspaceBuildPage/WorkspaceBuildPageView.stories.tsx)
- [site/src/pages/WorkspaceBuildPage/WorkspaceBuildPageView.tsx](site/src/pages/WorkspaceBuildPage/WorkspaceBuildPageView.tsx)
- [site/src/pages/WorkspacePage/WorkspaceBuildLogsSection.tsx](site/src/pages/WorkspacePage/WorkspaceBuildLogsSection.tsx)
- [tailnet/conn_test.go](tailnet/conn_test.go)

</details>



## Purpose and scope

This page describes the workspace-agent dev container integration: the `agentcontainers.API` state and dependencies, the `DevcontainerCLI` abstraction, how the agent exposes the container API, the relationship between dev containers and sub-agents, and the frontend card that presents them. The implementation evidence available here includes the API’s fields and options, CLI configuration types, agent route registration, workspace-agent connection methods, and frontend mutation and display logic. [agent/agentcontainers/api.go:43-107]() [agent/agentcontainers/devcontainercli.go:21-105]() [agent/api.go:18-65]() [codersdk/workspacesdk/agentconn.go:114-124]() [site/src/modules/resources/AgentDevcontainerCard.tsx:50-164]()

Sources: `agent/agentcontainers/api.go`, `agent/agentcontainers/devcontainercli.go`, `agent/api.go`, `codersdk/workspacesdk/agentconn.go`, `site/src/modules/resources/AgentDevcontainerCard.tsx`

---

## 1. `agentcontainers` API: Managing Dev Containers and Sub-agents

### Core component: `API`

`agentcontainers.API` owns container-related operations in the workspace agent. Its dependencies include a `ContainerCLI`, a `DevcontainerCLI`, an `agentexec.Execer`, a filesystem, a watcher, and a WebSocket watcher. Its state includes cached container results and errors; known dev containers and names; config-file modification times; recreate success and error times; and injected sub-agent processes. [agent/agentcontainers/api.go:57-107]()

The API also carries project-discovery and autostart settings, workspace and owner names, a parent-agent identifier, and an agent directory. Synchronization is represented by a read-write mutex, goroutine wait group, update channels, and completion channels for watcher, updater, discovery, and initial update work. [agent/agentcontainers/api.go:59-107]()

| Concern | Code entity | Role |
|---|---|---|
| Container operations | `ccli ContainerCLI` | Container-runtime abstraction held by `API`. [agent/agentcontainers/api.go:71-75]() |
| Dev container lifecycle/configuration | `dccli DevcontainerCLI` | Devcontainer CLI abstraction held by `API`. [agent/agentcontainers/api.go:73-76]() |
| Agent command execution | `execer agentexec.Execer` | Execution dependency held by `API`. [agent/agentcontainers/api.go:68-71]() |
| Sub-agent connection | `subAgentClient atomic.Pointer[SubAgentClient]` | Atomically stored sub-agent client reference. [agent/agentcontainers/api.go:77-80]() |
| Per-folder process tracking | `injectedSubAgentProcs map[string]subAgentProcess` | Tracks sub-agent process records by workspace folder. [agent/agentcontainers/api.go:99-114]() |
| Cached container output | `containers` and `containersErr` | Stores the result and error from the last list operation. [agent/agentcontainers/api.go:90-99]() |
| Configuration tracking | `knownDevcontainers`, `configFileModifiedTimes` | Stores known dev containers by workspace folder and modification times by config path. [agent/agentcontainers/api.go:97-101]() |

The package exposes functional options for replacing dependencies and configuring behavior. `WithClock`, `WithExecer`, `WithContainerCLI`, and `WithDevcontainerCLI` configure implementations; `WithContainerLabelIncludeFilter` adds a label/value pair to the include filter. The API’s default update interval and operation timeout constants are 10 and 15 seconds, respectively. [agent/agentcontainers/api.go:43-45]() [agent/agentcontainers/api.go:116-178]()

`WithCommandEnv` wraps the supplied command-environment function and removes parent-agent variables for the agent name, URL, token, auth, and dev container feature/discovery settings before returning the environment. [agent/agentcontainers/api.go:134-157]()

Sources: `agent/agentcontainers/api.go`

### Agent API exposure and feature gating

The workspace agent registers its container routes under `/api/v0/containers` only when `a.devcontainers` is enabled. If dev containers are disabled while the agent manifest has a non-empty `ParentID`, the route responds with HTTP 403 and a message that dev container integration inside other dev containers is unsupported. Otherwise, the disabled-feature response points to `CODER_AGENT_DEVCONTAINERS_ENABLE=true`. [agent/api.go:50-65]()

This route-level behavior is distinct from the API’s internal management state: the agent’s router decides whether to mount `a.containerAPI.Routes()`, while `agentcontainers.API` holds the operational dependencies and state. [agent/api.go:18-20]() [agent/api.go:50-65]() [agent/agentcontainers/api.go:57-107]()

Sources: `agent/api.go`, `agent/agentcontainers/api.go`

### Code entity map

**Diagram: Agent route and API entity map**

```mermaid
flowchart LR
  Router["agent.apiHandler"] --> Gate["a.devcontainers"]
  Gate -->| "enabled" | Mount["/api/v0/containers"]
  Mount --> Routes["a.containerAPI.Routes()"]
  Routes --> API["agentcontainers.API"]
  API --> CCLI["ContainerCLI"]
  API --> DCLI["DevcontainerCLI"]
  API --> SAC["SubAgentClient"]
  Gate -->| "disabled" | Denied["HTTP 403"]
```

Sources: `agent/api.go:18-20`, `agent/api.go:50-65`, `agent/agentcontainers/api.go:57-80`

Sources: `agent/api.go`, `agent/agentcontainers/api.go`

---

## 2. Devcontainer CLI integration

### `DevcontainerCLI` interface

`DevcontainerCLI` defines three operations: `Up` accepts a workspace folder and config path and returns an ID; `Exec` accepts a workspace folder, config path, command, and arguments; and `ReadConfig` accepts a workspace folder, config path, and environment and returns a `DevcontainerConfig`. Each operation accepts its corresponding optional configuration functions. [agent/agentcontainers/devcontainercli.go:101-106]()

The concrete `devcontainerCLI` stores a logger and an `agentexec.Execer`. The interface separates the API’s lifecycle/configuration needs from the concrete command-execution implementation. [agent/agentcontainers/devcontainercli.go:210-213]() [agent/agentcontainers/devcontainercli.go:101-106]()

### Configuration model and feature options

`DevcontainerConfig` represents the CLI’s `read-configuration` output using `MergedConfiguration`, `Configuration`, and `Workspace` fields. The merged configuration includes Coder customizations and features; the unmerged configuration includes Coder customizations; and the workspace carries `WorkspaceFolder`. [agent/agentcontainers/devcontainercli.go:21-39]() [agent/agentcontainers/devcontainercli.go:81-99]()

`CoderCustomization` contains `DisplayApps`, `Apps`, `Name`, `Ignore`, and `AutoStart` fields. `DevcontainerFeatures.OptionsAsEnvs` turns feature option maps into sorted environment-variable strings: it derives the feature name from the last path component, strips a version suffix, replaces hyphens with underscores, and emits `FEATURE_<FEATURE>_OPTION_<OPTION>` names. [agent/agentcontainers/devcontainercli.go:41-79]() [agent/agentcontainers/devcontainercli.go:85-95]()

### CLI options

The CLI wrapper uses functional options to assemble operation configuration. `WithRemoveExistingContainer` adds `--remove-existing-container` to `Up`; `WithUpOutput` supplies stdout and stderr writers. For `Exec`, `WithExecContainerID` adds `--container-id`, `WithRemoteEnv` adds `--remote-env` arguments, and `WithExecOutput` supplies output writers. The option-application helpers default output streams to `io.Discard` before applying non-nil options. [agent/agentcontainers/devcontainercli.go:108-169]() [agent/agentcontainers/devcontainercli.go:180-208]()

Sources: `agent/agentcontainers/devcontainercli.go`

### Code entity map

**Diagram: CLI types and configuration flow**

```mermaid
flowchart LR
  API["agentcontainers.API"] --> DCLI["DevcontainerCLI"]
  DCLI --> Up["Up"]
  DCLI --> Exec["Exec"]
  DCLI --> ReadConfig["ReadConfig"]
  ReadConfig --> Config["DevcontainerConfig"]
  Config --> Merged["MergedConfiguration"]
  Merged --> Features["DevcontainerFeatures"]
  Features --> Options["OptionsAsEnvs"]
  Config --> Custom["CoderCustomization"]
  DCLI --> Impl["devcontainerCLI"]
  Impl --> Execer["agentexec.Execer"]
```

Sources: `agent/agentcontainers/api.go:57-76`, `agent/agentcontainers/devcontainercli.go:21-39`, `agent/agentcontainers/devcontainercli.go:41-105`, `agent/agentcontainers/devcontainercli.go:210-213`

Sources: `agent/agentcontainers/api.go`, `agent/agentcontainers/devcontainercli.go`

---

## 3. Sub-agent relationship and connection surface

The API defines `subAgentProcess` with a `SubAgent`, container ID, context, and cancel function. The `API` tracks these records by workspace folder and holds an atomic pointer to a `SubAgentClient`. These declarations establish the state used to represent injected sub-agent processes and the client reference, but do not by themselves specify the full injection protocol or lifecycle sequence. [agent/agentcontainers/api.go:77-80]() [agent/agentcontainers/api.go:99-114]()

The workspace-agent connection abstraction exposes container and dev container operations through `workspacesdk.AgentConn`: `ListContainers`, `WatchContainers`, `DeleteDevcontainer`, and `RecreateDevcontainer`. This is the SDK-side connection surface for callers communicating with a workspace agent; it is separate from the agent-local `agentcontainers.API` implementation. [codersdk/workspacesdk/agentconn.go:114-124]()

**Diagram: Natural-language concepts mapped to code entities**

```mermaid
flowchart LR
  Parent["Parent workspace agent"] --> API["agentcontainers.API"]
  API --> Processes["injectedSubAgentProcs"]
  Processes --> Record["subAgentProcess"]
  Record --> Agent["SubAgent"]
  API --> Client["subAgentClient"]
  Client --> ClientType["SubAgentClient"]
  SDK["workspacesdk.AgentConn"] --> List["ListContainers"]
  SDK --> Watch["WatchContainers"]
  SDK --> Delete["DeleteDevcontainer"]
  SDK --> Recreate["RecreateDevcontainer"]
```

Sources: `agent/agentcontainers/api.go:57-80`, `agent/agentcontainers/api.go:99-114`, `codersdk/workspacesdk/agentconn.go:114-124`

Sources: `agent/agentcontainers/api.go`, `codersdk/workspacesdk/agentconn.go`

---

## 4. Frontend dev container cards

### `AgentDevcontainerCard`

`AgentDevcontainerCard` receives a parent agent, sub-agent list, dev container, workspace, template, and wildcard hostname. It finds a matching sub-agent by comparing the dev container’s `agent.id` with a sub-agent ID. The component treats a missing match as an absent/removed sub-agent for purposes of its card state. [site/src/modules/resources/AgentDevcontainerCard.tsx:50-76]()

When a match exists, the component organizes the sub-agent’s apps and filters displayed app identifiers for browser-only mode. The VS Code button is eligible when the dev container has a container and the filtered app list includes `vscode` or `vscode_insiders`. Apps are shown only when the dev container is not deleting or starting, the sub-agent is connected, and there are apps to display. [site/src/modules/resources/AgentDevcontainerCard.tsx:77-91]() [site/src/modules/resources/AgentDevcontainerCard.tsx:153-164]()

### Mutations and cache behavior

The component creates a delete mutation using `deleteWorkspaceAgentDevcontainer` and a React Query client. Its rebuild mutation calls `API.recreateDevContainer` with the parent-agent and dev-container IDs. Before rebuilding, `onMutate` cancels the relevant container query, snapshots the prior data, and optimistically changes the matching dev container to `starting` with a null container. If rebuilding fails, `onError` restores the snapshot when available and displays an error toast. [site/src/modules/resources/AgentDevcontainerCard.tsx:69-71]() [site/src/modules/resources/AgentDevcontainerCard.tsx:93-151]()

The card derives transition state from `starting`, `stopping`, and `deleting` statuses, and separately determines whether to show sub-agent apps or placeholders. Its rendered container uses a destructive border style when `devcontainer.error` is present. [site/src/modules/resources/AgentDevcontainerCard.tsx:153-178]()

### Parent row integration

`AgentRow` imports `AgentDevcontainerCard` and `useAgentContainers`, establishing the card and container-query hook as part of the workspace-agent resource UI. [site/src/modules/resources/AgentRow.tsx:63-77]()

Sources: `site/src/modules/resources/AgentDevcontainerCard.tsx`, `site/src/modules/resources/AgentRow.tsx`

### Frontend-to-agent flow

**Diagram: Card action and agent connection entities**

```mermaid
flowchart LR
  Row["AgentRow"] --> Hook["useAgentContainers"]
  Row --> Card["AgentDevcontainerCard"]
  Card --> QueryKey["workspaceAgentContainersKey"]
  Card --> Rebuild["API.recreateDevContainer"]
  Rebuild --> Parent["parentAgent.id"]
  Rebuild --> Container["devcontainer.id"]
  Card --> Match["subAgents.find"]
  Match --> AgentID["devcontainer.agent.id"]
  Card --> Delete["deleteWorkspaceAgentDevcontainer"]
  SDK["workspacesdk.AgentConn"] --> AgentOps["RecreateDevcontainer"]
  SDK --> ContainerOps["ListContainers"]
```

Sources: `site/src/modules/resources/AgentRow.tsx:63-77`, `site/src/modules/resources/AgentDevcontainerCard.tsx:7-16`, `site/src/modules/resources/AgentDevcontainerCard.tsx:71-105`, `codersdk/workspacesdk/agentconn.go:114-124`

Sources: `site/src/modules/resources/AgentRow.tsx`, `site/src/modules/resources/AgentDevcontainerCard.tsx`, `codersdk/workspacesdk/agentconn.go`

---

## Data flow summary

The agent router conditionally mounts `/api/v0/containers` based on the dev container feature flag. The mounted route set is supplied by `a.containerAPI.Routes()`. Within the agent’s container-management API, `API` holds the container and devcontainer CLI dependencies and tracks container and sub-agent-related state. The SDK connection interface exposes list/watch and delete/recreate operations, while the frontend card uses its parent-agent and dev-container IDs for rebuild and delete mutations. [agent/api.go:50-65]() [agent/agentcontainers/api.go:57-107]() [codersdk/workspacesdk/agentconn.go:114-124]() [site/src/modules/resources/AgentDevcontainerCard.tsx:93-105]()

**Diagram: Dev container request and state boundaries**

```mermaid
flowchart LR
  User["Workspace UI user"] --> Card["AgentDevcontainerCard"]
  Card --> Mutation["API.recreateDevContainer"]
  Mutation --> Conn["workspacesdk.AgentConn"]
  Conn --> Agent["Workspace agent"]
  Agent --> Router["agent.apiHandler"]
  Router --> Gate["a.devcontainers"]
  Gate -->| "enabled" | Route["/api/v0/containers"]
  Route --> ContainerAPI["a.containerAPI.Routes()"]
  ContainerAPI --> State["agentcontainers.API"]
  State --> CLI["DevcontainerCLI"]
  State --> Runtime["ContainerCLI"]
  State --> SubAgent["SubAgentClient"]
```

Sources: `site/src/modules/resources/AgentDevcontainerCard.tsx:93-105`, `codersdk/workspacesdk/agentconn.go:114-124`, `agent/api.go:18-20`, `agent/api.go:50-65`, `agent/agentcontainers/api.go:57-80`

Sources: `site/src/modules/resources/AgentDevcontainerCard.tsx`, `codersdk/workspacesdk/agentconn.go`, `agent/api.go`, `agent/agentcontainers/api.go`

---

## Summary

- `agentcontainers.API` owns container-related agent state and holds dependencies for container operations, devcontainer CLI operations, filesystem watching, execution, and sub-agent connection tracking. [agent/agentcontainers/api.go:57-107]()
- `DevcontainerCLI` abstracts `Up`, `Exec`, and `ReadConfig`; configuration types represent merged settings, Coder customizations, features, and the workspace folder. [agent/agentcontainers/devcontainercli.go:21-39]() [agent/agentcontainers/devcontainercli.go:81-106]()
- The agent mounts `/api/v0/containers` only when dev containers are enabled; disabled cases return HTTP 403, including an explicit denial for nested dev container integration. [agent/api.go:50-65]()
- `workspacesdk.AgentConn` declares container listing/watching and dev container deletion/recreation operations, while `AgentDevcontainerCard` matches a sub-agent to a dev container and implements rebuild cache updates and error rollback. [codersdk/workspacesdk/agentconn.go:114-124]() [site/src/modules/resources/AgentDevcontainerCard.tsx:71-76]() [site/src/modules/resources/AgentDevcontainerCard.tsx:93-151]()

Sources: `agent/agentcontainers/api.go`, `agent/agentcontainers/devcontainercli.go`, `agent/api.go`, `codersdk/workspacesdk/agentconn.go`, `site/src/modules/resources/AgentDevcontainerCard.tsx`

---

## Relevant code entities

| Entity | Location | Responsibility |
|---|---|---|
| `API` | `agent/agentcontainers/api.go` | Agent-local container operations, dependencies, and cached state. [agent/agentcontainers/api.go:57-107]() |
| `DevcontainerCLI` | `agent/agentcontainers/devcontainercli.go` | Abstraction for `Up`, `Exec`, and `ReadConfig`. [agent/agentcontainers/devcontainercli.go:101-106]() |
| `DevcontainerConfig` | `agent/agentcontainers/devcontainercli.go` | CLI configuration result model. [agent/agentcontainers/devcontainercli.go:21-28]() |
| `CoderCustomization` | `agent/agentcontainers/devcontainercli.go` | Coder-specific customization fields, including apps, name, ignore, and autostart. [agent/agentcontainers/devcontainercli.go:85-95]() |
| `subAgentProcess` | `agent/agentcontainers/api.go` | Sub-agent process record with container ID and cancellation context. [agent/agentcontainers/api.go:109-114]() |
| `AgentConn` | `codersdk/workspacesdk/agentconn.go` | SDK connection methods for listing/watching containers and deleting/recreating dev containers. [codersdk/workspacesdk/agentconn.go:114-124]() |
| `AgentDevcontainerCard` | `site/src/modules/resources/AgentDevcontainerCard.tsx` | Frontend card, app display, and dev container mutations. [site/src/modules/resources/AgentDevcontainerCard.tsx:50-105]() |
| `AgentRow` | `site/src/modules/resources/AgentRow.tsx` | Workspace-agent resource component importing the card and container hook. [site/src/modules/resources/AgentRow.tsx:63-77]() |

Sources: `agent/agentcontainers/api.go`, `agent/agentcontainers/devcontainercli.go`, `codersdk/workspacesdk/agentconn.go`, `site/src/modules/resources/AgentDevcontainerCard.tsx`, `site/src/modules/resources/AgentRow.tsx`

---

# Page: Networking: Tailnet, VPN and Proxies

# Networking: Tailnet, VPN and Proxies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/filebrowser/devcontainer-feature.json](.devcontainer/filebrowser/devcontainer-feature.json)
- [.devcontainer/filebrowser/install.sh](.devcontainer/filebrowser/install.sh)
- [.devcontainer/scripts/post_create.sh](.devcontainer/scripts/post_create.sh)
- [.devcontainer/scripts/post_start.sh](.devcontainer/scripts/post_start.sh)
- [.devcontainer/tools/devcontainer-cli/package-lock.json](.devcontainer/tools/devcontainer-cli/package-lock.json)
- [.devcontainer/tools/devcontainer-cli/package.json](.devcontainer/tools/devcontainer-cli/package.json)
- [archive/fs/tar.go](archive/fs/tar.go)
- [cli/whoami_test.go](cli/whoami_test.go)
- [coderd/database/migrations/000369_nullable_conn_log_ip.down.sql](coderd/database/migrations/000369_nullable_conn_log_ip.down.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.up.sql](coderd/database/migrations/000369_nullable_conn_log_ip.up.sql)
- [coderd/httpapi/websocket.go](coderd/httpapi/websocket.go)
- [coderd/httpapi/websocket_internal_test.go](coderd/httpapi/websocket_internal_test.go)
- [coderd/httpmw/loggermw/logger.go](coderd/httpmw/loggermw/logger.go)
- [coderd/httpmw/loggermw/logger_full.go](coderd/httpmw/loggermw/logger_full.go)
- [coderd/httpmw/loggermw/logger_internal_test.go](coderd/httpmw/loggermw/logger_internal_test.go)
- [coderd/httpmw/loggermw/logger_slim.go](coderd/httpmw/loggermw/logger_slim.go)
- [coderd/tailnet.go](coderd/tailnet.go)
- [coderd/tailnet_internal_test.go](coderd/tailnet_internal_test.go)
- [coderd/tailnet_test.go](coderd/tailnet_test.go)
- [coderd/workspaceagents_internal_test.go](coderd/workspaceagents_internal_test.go)
- [coderd/workspaceapps/proxy.go](coderd/workspaceapps/proxy.go)
- [coderd/workspaceapps/proxy_internal_test.go](coderd/workspaceapps/proxy_internal_test.go)
- [coderd/workspaceapps/proxy_test.go](coderd/workspaceapps/proxy_test.go)
- [codersdk/client.go](codersdk/client.go)
- [codersdk/client_internal_test.go](codersdk/client_internal_test.go)
- [codersdk/workspacesdk/workspacesdk.go](codersdk/workspacesdk/workspacesdk.go)
- [codersdk/wsjson/decoder.go](codersdk/wsjson/decoder.go)
- [codersdk/wsjson/encoder.go](codersdk/wsjson/encoder.go)
- [enterprise/audit/backends/slog_test.go](enterprise/audit/backends/slog_test.go)
- [enterprise/coderd/coderdenttest/proxytest.go](enterprise/coderd/coderdenttest/proxytest.go)
- [enterprise/coderd/workspaceproxy.go](enterprise/coderd/workspaceproxy.go)
- [enterprise/coderd/workspaceproxy_test.go](enterprise/coderd/workspaceproxy_test.go)
- [enterprise/replicasync/replicasync.go](enterprise/replicasync/replicasync.go)
- [enterprise/replicasync/replicasync_test.go](enterprise/replicasync/replicasync_test.go)
- [enterprise/wsproxy/tokenprovider.go](enterprise/wsproxy/tokenprovider.go)
- [enterprise/wsproxy/wsproxy.go](enterprise/wsproxy/wsproxy.go)
- [enterprise/wsproxy/wsproxy_test.go](enterprise/wsproxy/wsproxy_test.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk.go](enterprise/wsproxy/wsproxysdk/wsproxysdk.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go](enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go)
- [httpmw/recover.go](httpmw/recover.go)
- [httpmw/recover_test.go](httpmw/recover_test.go)
- [site/src/modules/apps/apps.test.ts](site/src/modules/apps/apps.test.ts)
- [site/src/modules/apps/apps.ts](site/src/modules/apps/apps.ts)
- [site/src/modules/apps/useAppLink.test.tsx](site/src/modules/apps/useAppLink.test.tsx)
- [site/src/modules/apps/useAppLink.ts](site/src/modules/apps/useAppLink.ts)
- [site/src/modules/resources/AppLink/AppLink.stories.tsx](site/src/modules/resources/AppLink/AppLink.stories.tsx)
- [site/src/modules/resources/AppLink/AppLink.test.tsx](site/src/modules/resources/AppLink/AppLink.test.tsx)
- [site/src/modules/resources/AppLink/AppLink.tsx](site/src/modules/resources/AppLink/AppLink.tsx)
- [tailnet/configmaps.go](tailnet/configmaps.go)
- [tailnet/configmaps_internal_test.go](tailnet/configmaps_internal_test.go)
- [tailnet/conn.go](tailnet/conn.go)
- [tailnet/controllers.go](tailnet/controllers.go)
- [tailnet/controllers_test.go](tailnet/controllers_test.go)
- [tailnet/derp.go](tailnet/derp.go)
- [testutil/fake_sink.go](testutil/fake_sink.go)
- [testutil/fake_sink_test.go](testutil/fake_sink_test.go)
- [vpn/client.go](vpn/client.go)
- [vpn/client_test.go](vpn/client_test.go)
- [vpn/serdes.go](vpn/serdes.go)
- [vpn/speaker.go](vpn/speaker.go)
- [vpn/speaker_internal_test.go](vpn/speaker_internal_test.go)
- [vpn/tunnel.go](vpn/tunnel.go)
- [vpn/tunnel_internal_test.go](vpn/tunnel_internal_test.go)
- [vpn/version.go](vpn/version.go)
- [vpn/version_test.go](vpn/version_test.go)
- [vpn/vpn.pb.go](vpn/vpn.pb.go)
- [vpn/vpn.proto](vpn/vpn.proto)

</details>



## Purpose and scope

This section follows workspace networking from tailnet control protocols and WireGuard connections through workspace dialing, VPN tunneling, workspace proxies, and application links. The provided code excerpts show the tailnet controller interfaces, connection construction, server-side tailnet setup, workspace SDK connection-information requests, VPN tunnel message handling, and frontend app-link behavior. [tailnet/controllers.go:32-43](), [tailnet/conn.go:91-107](), [coderd/tailnet.go:56-74](), [codersdk/workspacesdk/workspacesdk.go:153-189](), [vpn/tunnel.go:39-56](), [site/src/modules/apps/apps.ts:130-167]()

Sources: [tailnet/controllers.go:32-43](), [tailnet/conn.go:91-107](), [coderd/tailnet.go:56-74](), [codersdk/workspacesdk/workspacesdk.go:153-189](), [vpn/tunnel.go:39-56](), [site/src/modules/apps/apps.ts:130-167]()

---

## 1. Tailnet: connections, coordinator, and controllers

### Controller structure

`tailnet.Controller` connects to the control plane through a `ControlProtocolDialer` and delegates protocol work to subcontrollers. The interfaces cover coordination, DERP map updates, resume tokens, telemetry, and workspace updates. A successful dial returns protocol clients and an `io.Closer` for their underlying connection. [tailnet/controllers.go:32-53](), [tailnet/controllers.go:60-142]()

`BasicCoordinationController` adapts a `CoordinatorClient` to a `Coordinatee`. Its documented responsibilities include sending local node updates, applying peer node updates to the coordinatee, and optionally acknowledging that peer updates are ready for handshakes. `NewCoordination` creates the coordination worker and installs a node callback on the coordinatee; the callback converts a node using `NodeToProto` and reports conversion failures to the coordination object. [tailnet/controllers.go:144-175](), [tailnet/controllers.go:174-199]()

`ControlProtocolDialer.Dial` accepts a `ResumeTokenController`; when one is supplied, the dialer is expected to query it and use an available token while establishing the control connection. [tailnet/controllers.go:87-93](), [tailnet/controllers.go:124-142]()

Sources: [tailnet/controllers.go:32-53](), [tailnet/controllers.go:60-85](), [tailnet/controllers.go:87-142](), [tailnet/controllers.go:144-199]()

### Tailnet connection

`tailnet.NewConn` constructs the data-plane connection and requires at least one address prefix. Its `Options` include the DERP map and headers, endpoint-blocking and WebSocket settings, telemetry, DNS configuration, routing, a TUN device, and WireGuard monitoring. [tailnet/conn.go:91-139](), [tailnet/conn.go:161-183]()

Package initialization disables Tailscale network namespaces and peer trimming by default. The comments explain that Coder commonly uses short-lived, point-to-point connections rather than a persistent general-purpose tailnet. Supplying a TUN device changes the namespace configuration and enables Coder soft isolation. [tailnet/conn.go:67-89](), [tailnet/conn.go:161-177]()

Sources: [tailnet/conn.go:67-89](), [tailnet/conn.go:91-139](), [tailnet/conn.go:161-183]()

### Controller-to-connection flow

**Diagram: Tailnet controller interfaces and connection**

```mermaid
flowchart LR
    Dialer["ControlProtocolDialer"]
    Clients["ControlProtocolClients"]
    Controller["Controller"]
    Coord["CoordinationController"]
    Basic["BasicCoordinationController"]
    Coordinatee["Coordinatee"]
    Conn["tailnet.Conn"]
    DERP["DERPController"]
    Updates["WorkspaceUpdatesController"]

    Dialer --> Clients
    Clients --> Controller
    Controller --> Coord
    Controller --> DERP
    Controller --> Updates
    Coord --> Basic
    Basic --> Coordinatee
    Coordinatee --> Conn
```

Sources: [tailnet/controllers.go:32-43](), [tailnet/controllers.go:60-85](), [tailnet/controllers.go:104-142](), [tailnet/controllers.go:144-175](), [tailnet/conn.go:161-183]()

---

## 2. PostgreSQL-backed coordinator

The supplied excerpts do not include the PostgreSQL coordinator implementation or its tests. The controller interfaces shown here establish the client-facing coordination boundary: `CoordinatorClient` exchanges `CoordinateRequest` and `CoordinateResponse` messages, and `CoordinationController.New` binds that protocol client to a `Coordinatee`. [tailnet/controllers.go:60-73]()

The available controller tests exercise coordination using a mock coordinator and an in-memory protocol client. They show a `TunnelSrcCoordController` registering a destination, passing the resulting coordinator client into the controller, and waiting for the coordination worker to finish when the stream closes. These tests do not establish the behavior or persistence model of a PostgreSQL-backed coordinator. [tailnet/controllers_test.go:41-66]()

Sources: [tailnet/controllers.go:60-73](), [tailnet/controllers_test.go:41-66]()

### Coordination boundary and test flow

**Diagram: Coordinator protocol boundary represented by available code**

```mermaid
flowchart LR
    MockCoordinator["tailnettest.NewMockCoordinator"]
    InMemoryClient["NewInMemoryCoordinatorClient"]
    CoordinatorClient["CoordinatorClient"]
    CoordinationController["TunnelSrcCoordController"]
    Coordinatee["fakeCoordinatee"]
    CoordinateProtocol["proto.CoordinateRequest / proto.CoordinateResponse"]

    MockCoordinator --> InMemoryClient
    InMemoryClient --> CoordinatorClient
    CoordinatorClient --> CoordinationController
    CoordinationController --> Coordinatee
    CoordinationController --> CoordinateProtocol
```

Sources: [tailnet/controllers.go:60-73](), [tailnet/controllers_test.go:41-66]()

---

## 3. DERP relaying and proxy mesh

DERP map updates cross the control-plane boundary through `DERPClient` and are applied by a `DERPController`. `tailnet.Options` supports a DERP map, per-connection headers, an optional TLS configuration, and `DERPForceWebSockets`. `BlockEndpoints` disables direct peer endpoints so connections use DERP instead. [tailnet/controllers.go:75-85](), [tailnet/conn.go:91-107]()

`coderd.NewServerTailnet` creates a server-side `tailnet.Conn`. When an embedded DERP server is present, it installs an embedded-region dialer before configuring the basic DERP controller. The ordering is intentional: the local dialer should be available before the DERP map is applied. [coderd/tailnet.go:56-74](), [coderd/tailnet.go:85-99]()

The server’s tailnet HTTP transport disables environment proxy configuration and replaces its `DialContext` with `tn.dialContext`. The transport is therefore configured to use the server tailnet’s dialing path rather than the process’s ordinary HTTP proxy settings. [coderd/tailnet.go:41-52](), [coderd/tailnet.go:102-112](), [coderd/tailnet.go:142-160]()

The supplied excerpts do not include the implementation of the enterprise DERP mesh or workspace-proxy DERP configuration, so they do not support a more detailed account of mesh topology or proxy-to-proxy relay behavior.

Sources: [tailnet/controllers.go:75-85](), [tailnet/conn.go:91-107](), [coderd/tailnet.go:41-52](), [coderd/tailnet.go:56-99](), [coderd/tailnet.go:102-160]()

### Server tailnet DERP setup

**Diagram: `NewServerTailnet` setup and DERP configuration**

```mermaid
flowchart LR
    EmbeddedDERP["derp.Server"]
    NewServerTailnet["NewServerTailnet"]
    NewConn["tailnet.NewConn"]
    EmbeddedDialer["embeddedDERPRegionDialer"]
    Controller["tailnet.NewController"]
    DERPController["NewBasicDERPController"]
    ServerTailnet["ServerTailnet"]
    HTTPTransport["tailnetTransport"]
    DialContext["tn.dialContext"]

    NewServerTailnet --> NewConn
    EmbeddedDERP --> EmbeddedDialer
    EmbeddedDialer --> NewConn
    NewServerTailnet --> Controller
    Controller --> DERPController
    DERPController --> NewConn
    NewServerTailnet --> ServerTailnet
    ServerTailnet --> HTTPTransport
    HTTPTransport --> DialContext
```

Sources: [coderd/tailnet.go:56-74](), [coderd/tailnet.go:85-99](), [coderd/tailnet.go:102-112](), [coderd/tailnet.go:142-160]()

---

## 4. Workspace SDK: connection information and dialing

### Connection information

`workspacesdk.Client` exposes generic and agent-specific connection-information requests. The generic request uses `/api/v2/workspaceagents/connection`; the agent-specific request uses `/api/v2/workspaceagents/{agentID}/connection`. Both decode an `AgentConnectionInfo` containing a DERP map, a DERP WebSocket preference, a direct-connection setting, and an optional hostname suffix. [codersdk/workspacesdk/workspacesdk.go:145-189]()

The SDK aliases the agent networking ports defined by `tailnet` and reserves ports 1–8 for Coder use. `AgentMinimumListeningPort` is 9, and `AgentIgnoredListeningPorts` includes reserved ports and common non-HTTP service ports so they are excluded when looking for workspace applications. [codersdk/workspacesdk/workspacesdk.go:42-60](), [codersdk/workspacesdk/workspacesdk.go:69-127]()

`DialAgentOptions` includes endpoint blocking, a packet-capture callback, telemetry enablement, and a client session ID for correlating network telemetry. [codersdk/workspacesdk/workspacesdk.go:191-211]()

Sources: [codersdk/workspacesdk/workspacesdk.go:42-60](), [codersdk/workspacesdk/workspacesdk.go:69-127](), [codersdk/workspacesdk/workspacesdk.go:145-189](), [codersdk/workspacesdk/workspacesdk.go:191-211]()

### Connection setup path

The workspace SDK excerpt identifies the HTTP methods used to retrieve connection information and the options available for dialing. The detailed `DialAgent` implementation is outside the supplied excerpt, so this section does not infer its dialing sequence. The following diagram connects the visible SDK entities to the tailnet data-plane types without implying an unshown call path. [codersdk/workspacesdk/workspacesdk.go:145-161](), [codersdk/workspacesdk/workspacesdk.go:163-189](), [codersdk/workspacesdk/workspacesdk.go:191-211](), [tailnet/conn.go:91-107]()

**Diagram: Workspace connection-information entities**

```mermaid
flowchart LR
    SDKClient["workspacesdk.Client"]
    GenericRequest["AgentConnectionInfoGeneric"]
    AgentRequest["AgentConnectionInfo"]
    Info["AgentConnectionInfo"]
    DialOptions["DialAgentOptions"]
    TailnetOptions["tailnet.Options"]
    TailnetConn["tailnet.NewConn"]

    SDKClient --> GenericRequest
    SDKClient --> AgentRequest
    GenericRequest --> Info
    AgentRequest --> Info
    Info --> TailnetOptions
    DialOptions --> TailnetOptions
    TailnetOptions --> TailnetConn
```

Sources: [codersdk/workspacesdk/workspacesdk.go:145-161](), [codersdk/workspacesdk/workspacesdk.go:163-189](), [codersdk/workspacesdk/workspacesdk.go:191-211](), [tailnet/conn.go:91-107]()

---

## 5. VPN tunnel and speaker

### Tunnel lifecycle and messages

`vpn.Tunnel` embeds a generic speaker and an updater. `NewTunnel` constructs the speaker with tunnel and manager roles, initializes updater state, applies options, starts the speaker, and launches request and network-status loops. [vpn/tunnel.go:39-56](), [vpn/tunnel.go:58-101]()

The request loop handles manager messages that are unary RPCs. `handleRPC` dispatches peer-update, start, stop, and wake requests. Start and stop responses report success or an error string; a wake request attempts to rebind the connection. [vpn/tunnel.go:103-120](), [vpn/tunnel.go:121-182]()

`NetworkStack` groups an optional WireGuard monitor, TUN device, router, and DNS configurator. `UseOSNetworkingStack` configures the tunnel to obtain the stack using `GetNetworkingStack`. [vpn/tunnel.go:184-201]()

Sources: [vpn/tunnel.go:39-56](), [vpn/tunnel.go:58-101](), [vpn/tunnel.go:103-182](), [vpn/tunnel.go:184-201]()

### Starting and applying network settings

`ApplyNetworkSettings` sends a tunnel-to-manager unary RPC and returns an error if the RPC fails or the manager reports failure. The `start` method checks that the request includes a Coder URL and API token before continuing. [vpn/tunnel.go:209-238]()

The supplied tunnel excerpt does not include the remainder of `start`, so it does not establish the complete sequence for creating the tailnet connection or configuring operating-system networking.

Sources: [vpn/tunnel.go:209-238]()

### Manager-to-tunnel message flow

**Diagram: VPN manager RPC dispatch**

```mermaid
flowchart LR
    Manager["Manager"]
    Speaker["speaker"]
    Tunnel["vpn.Tunnel"]
    RequestLoop["requestLoop"]
    Handler["handleRPC"]
    Start["ManagerMessage_Start"]
    Stop["ManagerMessage_Stop"]
    Wake["ManagerMessage_Wake"]
    PeerUpdate["ManagerMessage_GetPeerUpdate"]
    NetworkSettings["ApplyNetworkSettings"]

    Manager --> Speaker
    Speaker --> Tunnel
    Tunnel --> RequestLoop
    RequestLoop --> Handler
    Handler --> Start
    Handler --> Stop
    Handler --> Wake
    Handler --> PeerUpdate
    NetworkSettings --> Speaker
    Speaker --> Manager
```

Sources: [vpn/tunnel.go:39-56](), [vpn/tunnel.go:58-101](), [vpn/tunnel.go:103-182](), [vpn/tunnel.go:209-224]()

---

## 6. Server tailnet, workspace proxies, and apps

### Server-side agent access

`coderd.NewServerTailnet` constructs the server’s `tailnet.Conn`, configures DERP and coordination controllers, and starts the controller. The `ServerTailnet` type implements `workspaceapps.AgentProvider`; its HTTP transport uses `tn.dialContext` for connections. [coderd/tailnet.go:54-74](), [coderd/tailnet.go:85-112](), [coderd/tailnet.go:142-163]()

This links workspace-app request handling to the server-side tailnet provider at the interface level. The supplied excerpt does not include the `dialContext` implementation or the full app proxying handler path. [coderd/tailnet.go:54-65](), [coderd/tailnet.go:142-163]()

Sources: [coderd/tailnet.go:54-74](), [coderd/tailnet.go:85-112](), [coderd/tailnet.go:142-163]()

### Workspace proxies

The file list identifies enterprise workspace-proxy and app-proxy implementation files, but their contents were not supplied. Consequently, the available excerpts do not establish workspace-proxy registration, request forwarding, proxy selection, or DERP-mesh behavior.

The frontend does expose proxy-derived URL configuration to application links: `AppLink` reads `preferredWildcardHostname` from `useProxy`, while `useAppLink` passes `preferredPathAppURL` and the wildcard hostname into `getAppHref`. [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/apps/useAppLink.ts:59-67]()

Sources: [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/apps/useAppLink.ts:59-67]()

### Workspace Apps

The frontend’s `AppLink` component renders a workspace app using `useAppLink`, and uses the proxy context’s preferred wildcard hostname to determine whether a subdomain app can be opened. Initializing or unhealthy health states affect the icon and tooltip; missing wildcard configuration can disable a subdomain app link. [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/resources/AppLink/AppLink.tsx:68-93]()

`getAppHref` constructs links according to app type. External apps return their configured URL, with a session-token placeholder replaced only when the app requires a token and its destination is trusted. Command apps link to the workspace terminal using the app slug. Subdomain apps use the proxy-derived host; other internal apps use a path-based `/apps/{slug}/` URL. [site/src/modules/apps/apps.ts:130-167]()

External URLs that use `$SESSION_TOKEN` are restricted to trusted destinations. `needsSessionToken` excludes HTTP URLs, and `isSessionTokenDestinationTrusted` validates that the link targets a known handler and deployment URL. [site/src/modules/apps/apps.ts:10-12](), [site/src/modules/apps/apps.ts:180-225]()

For token-backed external apps, `useAppLink` defers key generation until click. It blocks untrusted destinations, calls `API.getApiKey()` for an allowed click, and builds the final app URL with the newly minted key. [site/src/modules/apps/useAppLink.ts:38-67](), [site/src/modules/apps/useAppLink.ts:111-149]()

`AppLink` disables links when the app URL is invalid or the token destination is blocked, and displays an explanatory tooltip. Token-backed links with no final URL are rendered as buttons so a tokenless custom-protocol URL is not exposed as a navigable anchor. [site/src/modules/resources/AppLink/AppLink.tsx:117-144](), [site/src/modules/resources/AppLink/AppLink.tsx:173-205]()

Sources: [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/resources/AppLink/AppLink.tsx:68-93](), [site/src/modules/resources/AppLink/AppLink.tsx:117-144](), [site/src/modules/resources/AppLink/AppLink.tsx:173-205](), [site/src/modules/apps/apps.ts:10-12](), [site/src/modules/apps/apps.ts:130-167](), [site/src/modules/apps/apps.ts:180-225](), [site/src/modules/apps/useAppLink.ts:38-67](), [site/src/modules/apps/useAppLink.ts:111-149]()

### App-link token and navigation flow

**Diagram: Workspace App Link generation and trust checks**

```mermaid
flowchart TD
    AppLink["AppLink"]
    UseAppLink["useAppLink"]
    ExternalCheck["isExternalApp"]
    TokenCheck["needsSessionToken"]
    TrustCheck["isSessionTokenLinkBlocked"]
    KeyMutation["API.getApiKey"]
    BuildHref["getAppHref"]
    Navigate["location.href"]
    InternalHref["path / subdomain / terminal URL"]
    Blocked["SESSION_TOKEN_LINK_BLOCKED_MESSAGE"]

    AppLink --> UseAppLink
    UseAppLink --> ExternalCheck
    ExternalCheck --> TokenCheck
    TokenCheck --> TrustCheck
    TrustCheck -->| "blocked" | Blocked
    TrustCheck -->| "trusted" | KeyMutation
    KeyMutation --> BuildHref
    BuildHref --> Navigate
    ExternalCheck -->| "internal app" | InternalHref
```

Sources: [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/resources/AppLink/AppLink.tsx:117-144](), [site/src/modules/apps/useAppLink.ts:38-67](), [site/src/modules/apps/useAppLink.ts:111-149](), [site/src/modules/apps/apps.ts:130-167](), [site/src/modules/apps/apps.ts:180-225]()

### System-to-code map

**Diagram: Workspace access concepts mapped to code entities**

```mermaid
flowchart LR
    WorkspaceDialing["Workspace dialing"]
    SDKClient["workspacesdk.Client"]
    ConnectionInfo["AgentConnectionInfo"]
    DialOptions["DialAgentOptions"]
    Tailnet["tailnet.Conn"]
    ServerAccess["Server-side agent access"]
    ServerTailnet["coderd.ServerTailnet"]
    AgentProvider["workspaceapps.AgentProvider"]
    AppLinking["Workspace app links"]
    AppLink["AppLink"]
    LinkHook["useAppLink"]
    URLBuilder["getAppHref"]
    ProxyContext["useProxy"]
    TokenTrust["isSessionTokenDestinationTrusted"]

    WorkspaceDialing --> SDKClient
    SDKClient --> ConnectionInfo
    SDKClient --> DialOptions
    ConnectionInfo --> Tailnet
    ServerAccess --> ServerTailnet
    ServerTailnet --> AgentProvider
    AppLinking --> AppLink
    AppLink --> LinkHook
    LinkHook --> URLBuilder
    AppLink --> ProxyContext
    URLBuilder --> TokenTrust
```

Sources: [codersdk/workspacesdk/workspacesdk.go:145-189](), [codersdk/workspacesdk/workspacesdk.go:191-211](), [tailnet/conn.go:91-107](), [coderd/tailnet.go:54-65](), [coderd/tailnet.go:102-112](), [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/apps/useAppLink.ts:38-67](), [site/src/modules/apps/apps.ts:130-167](), [site/src/modules/apps/apps.ts:202-225]()

---

## References and code locations

| Concept | Key files and lines |
|---|---|
| Tailnet control protocol interfaces and controllers | [tailnet/controllers.go:32-85](), [tailnet/controllers.go:87-142](), [tailnet/controllers.go:144-199]() |
| Tailnet connection options and construction | [tailnet/conn.go:67-89](), [tailnet/conn.go:91-139](), [tailnet/conn.go:161-183]() |
| Server-side tailnet and DERP setup | [coderd/tailnet.go:41-52](), [coderd/tailnet.go:56-99](), [coderd/tailnet.go:102-163]() |
| Workspace SDK connection information | [codersdk/workspacesdk/workspacesdk.go:145-189]() |
| Workspace SDK dialing options and ports | [codersdk/workspacesdk/workspacesdk.go:42-60](), [codersdk/workspacesdk/workspacesdk.go:69-127](), [codersdk/workspacesdk/workspacesdk.go:191-211]() |
| VPN tunnel and manager RPC handling | [vpn/tunnel.go:39-101](), [vpn/tunnel.go:103-182](), [vpn/tunnel.go:209-238]() |
| Frontend app URL construction and token trust | [site/src/modules/apps/apps.ts:130-167](), [site/src/modules/apps/apps.ts:180-225]() |
| Frontend app-link token flow and rendering | [site/src/modules/apps/useAppLink.ts:38-67](), [site/src/modules/apps/useAppLink.ts:111-149](), [site/src/modules/resources/AppLink/AppLink.tsx:46-55](), [site/src/modules/resources/AppLink/AppLink.tsx:117-144]() |

Sources: [tailnet/controllers.go:32-199](), [tailnet/conn.go:67-183](), [coderd/tailnet.go:41-163](), [codersdk/workspacesdk/workspacesdk.go:42-211](), [vpn/tunnel.go:39-238](), [site/src/modules/apps/apps.ts:10-12](), [site/src/modules/apps/apps.ts:130-225](), [site/src/modules/apps/useAppLink.ts:38-149](), [site/src/modules/resources/AppLink/AppLink.tsx:46-205]()

---

# Page: Coder Agents (AI Chat Backend)

# Coder Agents (AI Chat Backend)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/chats.sql](coderd/database/queries/chats.sql)
- [coderd/exp_chats.go](coderd/exp_chats.go)
- [coderd/exp_chats_test.go](coderd/exp_chats_test.go)
- [coderd/mcp.go](coderd/mcp.go)
- [coderd/mcp_internal_test.go](coderd/mcp_internal_test.go)
- [coderd/mcp_test.go](coderd/mcp_test.go)
- [coderd/x/chatd/chatd.go](coderd/x/chatd/chatd.go)
- [coderd/x/chatd/chatd_internal_test.go](coderd/x/chatd/chatd_internal_test.go)
- [coderd/x/chatd/chatd_test.go](coderd/x/chatd/chatd_test.go)
- [coderd/x/chatd/quickgen.go](coderd/x/chatd/quickgen.go)
- [coderd/x/chatd/quickgen_internal_test.go](coderd/x/chatd/quickgen_internal_test.go)
- [coderd/x/chatd/title_override_internal_test.go](coderd/x/chatd/title_override_internal_test.go)
- [codersdk/chats.go](codersdk/chats.go)
- [codersdk/mcp.go](codersdk/mcp.go)
- [docs/ai-coder/agents/architecture.md](docs/ai-coder/agents/architecture.md)
- [docs/ai-coder/agents/getting-started.md](docs/ai-coder/agents/getting-started.md)
- [docs/ai-coder/agents/index.md](docs/ai-coder/agents/index.md)
- [docs/ai-coder/agents/licensing-usage.md](docs/ai-coder/agents/licensing-usage.md)
- [docs/ai-coder/agents/models.md](docs/ai-coder/agents/models.md)
- [docs/ai-coder/agents/platform-controls/git-providers.md](docs/ai-coder/agents/platform-controls/git-providers.md)
- [docs/ai-coder/agents/platform-controls/index.md](docs/ai-coder/agents/platform-controls/index.md)
- [docs/ai-coder/agents/platform-controls/mcp-servers.md](docs/ai-coder/agents/platform-controls/mcp-servers.md)
- [docs/ai-coder/agents/platform-controls/template-optimization.md](docs/ai-coder/agents/platform-controls/template-optimization.md)
- [docs/ai-coder/agents/tasks-to-chats-migration.md](docs/ai-coder/agents/tasks-to-chats-migration.md)
- [docs/manifest.json](docs/manifest.json)
- [docs/reference/api/chats.md](docs/reference/api/chats.md)

</details>



## Purpose and scope

Coder Agents is the control-plane chat runtime for AI coding sessions. This page maps its main responsibilities and how they connect; implementation details are covered by the child pages. The runtime’s main pieces are the chat state machine, HTTP API, background worker, and stream loop. [coderd/x/chatd/ARCHITECTURE.md:1-8]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:1-8]()

---

## 1. Runtime at a glance

The `chatd.Server` handles background processing of pending chats. The broader runtime uses a core state machine to constrain changes to chat execution state, while HTTP handlers provide chat operations and a stream loop combines persisted messages with live message parts. The server imports the `chatloop`, `chatstate`, `chatprovider`, and `chattool` packages, which divide generation, state, provider, and tool responsibilities. [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-166]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

**Diagram: Chat runtime responsibilities mapped to code entities**

```mermaid
flowchart LR
  User["Natural language chat request"] --> API["coderd/exp_chats.go"]
  API --> Server["chatd.Server"]
  Server --> State["chatstate"]
  Server --> Loop["chatloop"]
  Loop --> Provider["chatprovider"]
  Loop --> Tools["chattool"]
  Server --> Stream["GET /api/v2/chats/{chat}/stream"]
  Stream --> Client["Chat client"]
```

Sources: [coderd/exp_chats.go:1-75]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-166]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 2. State, ownership, and persistence

The state machine distinguishes execution state—such as status, message history, queued messages, worker ownership, and retry information—from metadata such as title, labels, workspace binding, and model configuration. Chat statuses include `waiting`, `running`, `error`, `requires_action`, and `interrupting`; the SDK defines these values as `ChatStatus`. [coderd/x/chatd/ARCHITECTURE.md:20-50]()[codersdk/chats.go:119-128]()

Chat execution is persisted in the database, and runtime components use the state machine to make valid transitions. The chat schema also tracks version and retry fields that support coordination and stale-work rejection. [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/ARCHITECTURE.md:26-50]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/ARCHITECTURE.md:20-50]()[codersdk/chats.go:119-128]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 3. Generation, providers, and tools

The chat worker acquires chats, calls an LLM API, executes tools, handles interrupts and tool-result waits, and commits outcomes through the state machine. The main runtime wires together `chatloop`, `chatprompt`, `chatprovider`, and `chattool`; provider routing and tool behavior are separate concerns within that flow. [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/chatd.go:44-53]()

The runtime also contains `quickgen` support for smaller structured generation tasks, including title generation, with retry and provider-compatibility handling. [coderd/x/chatd/quickgen.go:64-90]()

**Diagram: User intent to execution components**

```mermaid
flowchart LR
  Intent["Natural language prompt"] --> Endpoint["coderd/exp_chats.go"]
  Endpoint --> Worker["chatd.Server"]
  Worker --> Prompt["chatprompt"]
  Prompt --> Generation["chatloop"]
  Generation --> Model["chatprovider"]
  Generation --> ToolCatalog["chattool"]
  ToolCatalog --> Workspace["Workspace or external tool action"]
  Model --> Result["Assistant response"]
  ToolCatalog --> Result
```

Sources: [coderd/exp_chats.go:59-68]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()

For details, see [Generation Loop, Compaction and Error Handling](#5.2), [Model Providers and Routing](#5.3), and [Tools, MCP and Sub-agents](#5.4).

---

## 4. APIs and live updates

The chat API exposes operations for programmatic agent sessions, including listing chats through `GET /api/v2/chats`. The API documentation also describes a WebSocket endpoint for connecting to a chat workspace desktop. [docs/reference/api/chats.md:1-23]()[docs/reference/api/chats.md:40-52]()

For live chat streaming, the architecture describes a stream loop that combines database-committed messages with message parts emitted by the worker. It listens for pubsub updates, fetches persisted messages, and connects to the replica that owns the chat to relay streaming parts. [coderd/x/chatd/ARCHITECTURE.md:6-8]()

Sources: [docs/reference/api/chats.md:1-23]()[docs/reference/api/chats.md:40-52]()[coderd/x/chatd/ARCHITECTURE.md:6-8]()

For details, see [chatd Runtime and State Machine](#5.1).

---

## 5. Model routing and AI Gateway attribution

Chatd associates AI Gateway requests with a synthetic API key resolved from the chat owner. The architecture documentation describes the key’s deterministic token name, its use for attribution, and safeguards around its lifetime and scope. [coderd/x/chatd/ARCHITECTURE.md:10-18]()

Provider selection and model-call resolution are handled through the `chatprovider` package; the `chatd.Server` also receives a model configuration context function. [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:164-168]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:10-18]()[coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:164-168]()

For details, see [Model Providers and Routing](#5.3).

---

## 6. Child pages

- [chatd Runtime and State Machine](#5.1) — Server lifecycle, execution and ownership states, queued messages, workers, streaming, and API behavior.
- [Generation Loop, Compaction and Error Handling](#5.2) — Generation, prompt construction, context compaction, retries, error classification, and metrics.
- [Model Providers and Routing](#5.3) — Provider abstraction, configuration and key resolution, gateway routing, and model-call options.
- [Tools, MCP and Sub-agents](#5.4) — Built-in tools, MCP integration, toolsdk, and delegated sub-agent chats.

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/x/chatd/chatd.go:44-53]()

---

## 7. Code entity map

| Responsibility | Code entity |
|---|---|
| Background processing | `chatd.Server` in `coderd/x/chatd/chatd.go` |
| State transitions | `chatstate` package, identified as the state-machine implementation in the architecture overview |
| Generation | `chatloop` package |
| Prompt construction | `chatprompt` package |
| Model integration | `chatprovider` package |
| Tool execution | `chattool` package |
| HTTP API | `coderd/exp_chats.go` |
| Client API types and methods | `codersdk/chats.go` |
| Runtime architecture | `coderd/x/chatd/ARCHITECTURE.md` |

Sources: [coderd/x/chatd/chatd.go:44-53]()[coderd/x/chatd/chatd.go:155-168]()[coderd/x/chatd/ARCHITECTURE.md:3-8]()[coderd/exp_chats.go:59-68]()[codersdk/chats.go:119-128]()

---

# Page: chatd Runtime and State Machine

# chatd Runtime and State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/chats.sql](coderd/database/queries/chats.sql)
- [coderd/exp_chats.go](coderd/exp_chats.go)
- [coderd/exp_chats_test.go](coderd/exp_chats_test.go)
- [coderd/x/chatd/active_turn_debug.go](coderd/x/chatd/active_turn_debug.go)
- [coderd/x/chatd/active_turn_debug_internal_test.go](coderd/x/chatd/active_turn_debug_internal_test.go)
- [coderd/x/chatd/agentadmission_internal_test.go](coderd/x/chatd/agentadmission_internal_test.go)
- [coderd/x/chatd/agentcapacity_regression_internal_test.go](coderd/x/chatd/agentcapacity_regression_internal_test.go)
- [coderd/x/chatd/chatd.go](coderd/x/chatd/chatd.go)
- [coderd/x/chatd/chatd_internal_test.go](coderd/x/chatd/chatd_internal_test.go)
- [coderd/x/chatd/chatd_retry_test.go](coderd/x/chatd/chatd_retry_test.go)
- [coderd/x/chatd/chatd_test.go](coderd/x/chatd/chatd_test.go)
- [coderd/x/chatd/chatstate/concurrency_test.go](coderd/x/chatd/chatstate/concurrency_test.go)
- [coderd/x/chatd/chatstate/machine.go](coderd/x/chatd/chatstate/machine.go)
- [coderd/x/chatd/chatstate/machine_test.go](coderd/x/chatd/chatstate/machine_test.go)
- [coderd/x/chatd/generation_internal_test.go](coderd/x/chatd/generation_internal_test.go)
- [coderd/x/chatd/generation_retry_internal_test.go](coderd/x/chatd/generation_retry_internal_test.go)
- [coderd/x/chatd/helpers_test.go](coderd/x/chatd/helpers_test.go)
- [coderd/x/chatd/hook_server.go](coderd/x/chatd/hook_server.go)
- [coderd/x/chatd/hooks_internal_test.go](coderd/x/chatd/hooks_internal_test.go)
- [coderd/x/chatd/quickgen.go](coderd/x/chatd/quickgen.go)
- [coderd/x/chatd/quickgen_debug_internal_test.go](coderd/x/chatd/quickgen_debug_internal_test.go)
- [coderd/x/chatd/quickgen_internal_test.go](coderd/x/chatd/quickgen_internal_test.go)
- [coderd/x/chatd/runner.go](coderd/x/chatd/runner.go)
- [coderd/x/chatd/runner_test.go](coderd/x/chatd/runner_test.go)
- [coderd/x/chatd/stream_late_part_internal_test.go](coderd/x/chatd/stream_late_part_internal_test.go)
- [coderd/x/chatd/stream_loop.go](coderd/x/chatd/stream_loop.go)
- [coderd/x/chatd/stream_loop_internal_test.go](coderd/x/chatd/stream_loop_internal_test.go)
- [coderd/x/chatd/stream_retry_state_internal_test.go](coderd/x/chatd/stream_retry_state_internal_test.go)
- [coderd/x/chatd/tasks.go](coderd/x/chatd/tasks.go)
- [coderd/x/chatd/tasks_test.go](coderd/x/chatd/tasks_test.go)
- [coderd/x/chatd/title_override_internal_test.go](coderd/x/chatd/title_override_internal_test.go)
- [coderd/x/chatd/turn_trace_internal_test.go](coderd/x/chatd/turn_trace_internal_test.go)
- [codersdk/chats.go](codersdk/chats.go)
- [docs/reference/api/chats.md](docs/reference/api/chats.md)

</details>



## Purpose and scope

This page describes `chatd` as the chat runtime within `coderd`: its server role, the persistent execution and ownership state it coordinates, message queueing, the worker and streaming components, and the experimental chat API. The state-machine description is grounded in the runtime architecture specification; the available source excerpts do not expose the implementation details of every transition or HTTP handler. [coderd/x/chatd/chatd.go:155-171](), [coderd/x/chatd/ARCHITECTURE.md:1-8]()

Sources: [coderd/x/chatd/chatd.go:155-171](), [coderd/x/chatd/ARCHITECTURE.md:1-8]()

---

## 1. `chatd.Server` Lifecycle and Responsibilities

`chatd.Server` is documented as the component responsible for background processing of pending chats. Its fields include a context and cancellation function, a worker wait group, and separate in-flight work synchronization (`inflight`, `inflightMu`, and `inflightClosed`). It also holds the database store, logger, and model-configuration context function. [coderd/x/chatd/chatd.go:155-171]()

The runtime defines defaults for pending-chat acquisition, stale in-flight recovery, heartbeats, and the maximum batch size. These are configuration defaults, not a complete description of the acquisition algorithm: the available excerpt does not show the methods that start or stop the server, poll for chats, or shut down its goroutines. [coderd/x/chatd/chatd.go:62-103]()

| Runtime concern | Symbol or default | Documented value or role |
|---|---|---|
| Pending-chat acquisition cadence | `DefaultPendingChatAcquireInterval` | `30s` between attempts to acquire pending chats. [coderd/x/chatd/chatd.go:62-66]() |
| In-flight stale threshold | `DefaultInFlightChatStaleAfter` | `30s` before a running chat is considered stale and should be recovered. [coderd/x/chatd/chatd.go:67-69]() |
| Chat heartbeat cadence | `DefaultChatHeartbeatInterval` | `9s` between heartbeat updates while processing a chat. [coderd/x/chatd/chatd.go:81-83]() |
| Acquisition batch limit | `DefaultMaxChatsPerAcquire` | Up to `10` chats per `processOnce` call by default. [coderd/x/chatd/chatd.go:98-103]() |
| Workspace agent dial | `defaultDialTimeout` | `30s`; the comment says it matches other server-side `AgentConn` callers. [coderd/x/chatd/chatd.go:70-80]() |

The `chatd` package imports and holds dependencies for the generation loop, state machine, tools, provider integration, message-part buffering, and workspace connections. This locates those subsystems in the runtime’s dependency graph; it does not by itself specify their call order. [coderd/x/chatd/chatd.go:43-59](), [coderd/x/chatd/chatd.go:164-170]()

Sources: [coderd/x/chatd/chatd.go:43-59](), [coderd/x/chatd/chatd.go:62-103](), [coderd/x/chatd/chatd.go:155-171]()

---

## 2. Core Chat Execution and Ownership State Machine

The architecture specification separates a chat’s **execution state** from its **metadata**. Execution state is the persisted information that affects which transition or agent-loop action may happen next, or that a transition directly changes. The specification says the core state machine is implemented in `chatstate/machine.go` and is used by runtime components such as HTTP endpoints and the chat worker. [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/ARCHITECTURE.md:20-50]()

### 2.1 Execution States and Persistent Fields

The documented execution state includes the chat’s status and archive marker; message history and revisions; queued user messages and their position and creator; worker and runner ownership; the last error and retry data; version fields used to reject stale work; and a pending-action deadline. [coderd/x/chatd/ARCHITECTURE.md:24-36]()

The SDK defines these chat status values: `waiting`, `running`, `error`, `requires_action`, `interrupting`, and `paused`. `ChatStatusPaused` indicates a turn finished at a queued message under edit, where the chat continues when the edit ends or the message is promoted or deleted. [codersdk/chats.go:119-132]()

| Persistent execution data | Role in the state model |
|---|---|
| `chats.status`, `chats.archived` | Status and archive marker are part of execution state. [coderd/x/chatd/ARCHITECTURE.md:26-30]() |
| `chat_messages` history and `revision` | Committed conversation history, including revisions, is part of execution state. [coderd/x/chatd/ARCHITECTURE.md:30-31]() |
| `chat_queued_messages` | Queued user messages, including position and creator, can affect the next agent-loop action. [coderd/x/chatd/ARCHITECTURE.md:30-31](), [coderd/x/chatd/ARCHITECTURE.md:50-50]() |
| `worker_id`, `runner_id` | Ownership fields identify the worker/runner state tracked for the chat. [coderd/x/chatd/ARCHITECTURE.md:32-35]() |
| `last_error`, `retry_state` | Error and retry information are persisted as execution state; `retry_state` includes retry timing information. [coderd/x/chatd/ARCHITECTURE.md:33-35]() |
| Version and deadline fields | `snapshot_version`, `history_version`, `queue_version`, `generation_attempt`, `retry_state_version`, and `requires_action_deadline_at` participate in execution state. [coderd/x/chatd/ARCHITECTURE.md:35-36]() |

The specification distinguishes metadata such as title, labels, pin order, workspace and project binding, model configuration, plan mode, and file links from execution state. Those values are associated with a chat but are not, by that definition, inputs to the core transition decision. [coderd/x/chatd/ARCHITECTURE.md:38-50]()

Sources: [coderd/x/chatd/ARCHITECTURE.md:20-50](), [codersdk/chats.go:119-132]()

### 2.2 Ownership and Stale Work

Ownership is represented in execution state by `worker_id` and `runner_id`. The runtime defines a `30s` stale threshold for running chats and documents that such chats should be recovered after that age. The provided excerpts do not specify the database predicates, locking strategy, or exact recovery transition, so those mechanics should be read from the state-machine and worker implementation. [coderd/x/chatd/ARCHITECTURE.md:32-35](), [coderd/x/chatd/chatd.go:67-69]()

**Diagram: Chat status and ownership data in the runtime state model**

```mermaid
flowchart LR
    ChatStatus["Chat status: waiting / running / error / requires_action / interrupting / paused"] --> ExecutionState["Execution state"]
    ChatArchive["chats.archived"] --> ExecutionState
    Messages["chat_messages: history and revision"] --> ExecutionState
    Queue["chat_queued_messages: position and created_by"] --> ExecutionState
    Ownership["worker_id and runner_id"] --> ExecutionState
    Retry["last_error and retry_state"] --> ExecutionState
    Versions["snapshot_version, history_version, queue_version, generation_attempt, retry_state_version"] --> ExecutionState
    Deadline["requires_action_deadline_at"] --> ExecutionState
    ExecutionState --> Machine["chatstate/machine.go"]
    Machine --> Runtime["HTTP endpoints and chat worker"]
```

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/ARCHITECTURE.md:24-36](), [codersdk/chats.go:119-132]()

---

## 3. Queueing and Message Handling

Queued messages are part of execution state because they can change what the agent loop does next. The architecture specification gives the example of the loop otherwise finishing a user message: if a queued message exists, the loop processes that message rather than stopping. [coderd/x/chatd/ARCHITECTURE.md:30-31](), [coderd/x/chatd/ARCHITECTURE.md:50-50]()

The test helper `insertTestChatQueuedMessageWithReasoningEffort` inserts a queued message through `database.Store.InsertChatQueuedMessage`. Its parameters include chat ID, JSON content, optional model configuration ID, and optional reasoning effort. This is test code illustrating the persisted input shape, rather than documentation of the production HTTP handler’s full validation or ordering behavior. [coderd/exp_chats_test.go:158-191]()

The architecture specification identifies `revision` on message history and `position` and `created_by` on queued messages as state-relevant fields. It also lists `history_version` and `queue_version` among the chat’s version fields. These values form part of the state the machine uses to govern committed changes and reject stale work. [coderd/x/chatd/ARCHITECTURE.md:30-36]()

**Diagram: Message input and committed execution-state entities**

```mermaid
flowchart LR
    ClientMessage["User message"] --> QueuedMessage["chat_queued_messages"]
    QueuedMessage --> QueueFields["position and created_by"]
    QueueFields --> ExecutionState["chat execution state"]
    ExecutionState --> ChatWorker["chat worker"]
    ChatWorker --> ChatMessages["chat_messages"]
    ChatMessages --> HistoryFields["history and revision"]
    HistoryFields --> ExecutionState
    QueueVersion["queue_version"] --> ExecutionState
    HistoryVersion["history_version"] --> ExecutionState
    ExecutionState --> StateMachine["chatstate/machine.go"]
```

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/ARCHITECTURE.md:30-36](), [coderd/x/chatd/ARCHITECTURE.md:50-50](), [coderd/exp_chats_test.go:158-191]()

---

## 4. Worker Acquisition and Execution

The architecture describes a chat worker inside every `coderd` replica. The worker acquires chats, calls the LLM API, executes tools, handles interrupts and tool-result waits, and commits completed outcomes through the core state machine. The server defines a default acquisition batch size of `10`, an acquisition interval of `30s`, and a stale-running threshold of `30s`. [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/chatd.go:62-69](), [coderd/x/chatd/chatd.go:98-103]()

The `chatd` package imports `chatloop`, `chatstate`, `chattool`, `chatprovider`, and `messagepartbuffer`; `Server` also holds a `database.Store`. These names identify the main runtime boundaries visible in the supplied source excerpt. The precise worker task functions and transition calls are not included in that excerpt. [coderd/x/chatd/chatd.go:43-59](), [coderd/x/chatd/chatd.go:164-170]()

The `runner` type manages the execution of tasks for a specific chat. It subscribes to chat state updates via pubsub, processes these updates, and spawns tasks (`taskKindGeneration`, `taskKindInterrupt`, `taskKindRequiresActionTimeout`, `taskKindAbandon`) based on the chat's current status and ownership. Each task runs in its own goroutine with a dedicated context. [coderd/x/chatd/runner.go:36-54](), [coderd/x/chatd/runner.go:88-123](), [coderd/x/chatd/runner.go:171-188](), [coderd/x/chatd/runner.go:190-214]()

**Diagram: Natural-language worker responsibilities mapped to code entities**

```mermaid
flowchart LR
    Replica["coderd replica"] --> Server["chatd.Server"]
    Server --> Store["database.Store"]
    Server --> Machine["chatstate"]
    Server --> Loop["chatloop"]
    Loop --> Provider["chatprovider"]
    Loop --> Tools["chattool"]
    Server --> Parts["messagepartbuffer"]
    Machine --> Store
    Loop --> Store
    Server --> RunnerManager["runnerManager"]
    RunnerManager --> Runner["runner"]
    Runner --> Pubsub["coderdpubsub"]
    Runner --> Task["taskKind (generation, interrupt, etc.)"]
```

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/chatd.go:43-59](), [coderd/x/chatd/chatd.go:155-170](), [coderd/x/chatd/runner.go:36-54](), [coderd/x/chatd/runner.go:88-123](), [coderd/x/chatd/runner.go:171-188](), [coderd/x/chatd/runner.go:190-214]()

---

## 5. Streaming Loop: WebSocket API and Event Streaming

`GET /api/v2/chats/{chat}/stream` is powered by a stream loop that combines committed database messages with message parts emitted by the active worker. The architecture specification says the loop receives pubsub notifications when chat state changes, fetches messages from the database, and connects to the `coderd` replica that currently owns the chat to relay streaming parts to the client. [coderd/x/chatd/ARCHITECTURE.md:8-8]()

This separates durable history from live generation output: committed messages are read from the database, while in-progress parts are relayed from the owning replica. `stream_loop.go` is identified as the implementation file in the supplied file list, but its contents were not provided; this page therefore does not infer its batching, reconnection, or event ordering details. [coderd/x/chatd/ARCHITECTURE.md:8-8]()

**Diagram: Stream loop data paths and implementation entities**

```mermaid
flowchart LR
    Client["GET /api/v2/chats/{chat}/stream"] --> StreamLoop["stream_loop.go"]
    Pubsub["pubsub notifications"] --> StreamLoop
    StreamLoop --> Store["database messages"]
    Store --> Committed["committed chat messages"]
    Owner["coderd replica owning the chat"] --> Parts["streaming message parts"]
    Parts --> StreamLoop
    Committed --> StreamLoop
    StreamLoop --> Client
```

Sources: [coderd/x/chatd/ARCHITECTURE.md:8-8]()

---

## 6. `/exp_chats` HTTP and WebSocket API Surface

The API architecture assigns the HTTP surface responsibility for creating chats, sending and editing messages, updating metadata, managing the queue, interrupting active work, and submitting tool results. The API is consumed by clients, usually through the browser. [coderd/x/chatd/ARCHITECTURE.md:5-8]()

The generated Chats reference documents programmatic chat-session endpoints and includes `GET /api/v2/chats` for listing chats and `GET /api/experimental/chats/{chat}/stream/desktop` for a raw binary WebSocket stream of the chat workspace desktop. The reference marks the desktop endpoint experimental. [docs/reference/api/chats.md:1-4](), [docs/reference/api/chats.md:11-24](), [docs/reference/api/chats.md:40-51]()

The `coderd/exp_chats.go` source excerpt shows shared HTTP error helpers. `writeChatError` maps lifecycle-hook denial and dispatch errors to typed chat responses, while `maybeWriteChatError` writes an error response only when given a non-nil error. `maybeWriteChatUsageLimitError` classifies errors and returns a conflict response for usage-limit errors. [coderd/exp_chats.go:126-159](), [coderd/exp_chats.go:190-201]()

| API or helper | Purpose visible in the supplied source |
|---|---|
| `GET /api/v2/chats` | Lists chats through the programmatic Chats API. [docs/reference/api/chats.md:40-51]() |
| `GET /api/v2/chats/{chat}/stream` | Live stream combining committed messages and worker-emitted parts. [coderd/x/chatd/ARCHITECTURE.md:8-8]() |
| `GET /api/experimental/chats/{chat}/stream/desktop` | Raw binary WebSocket stream of the chat workspace desktop; marked experimental. [docs/reference/api/chats.md:11-24]() |
| `writeChatError` | Formats selected hook-denial and hook-dispatch failures as typed chat responses; otherwise delegates to the generic response writer. [coderd/exp_chats.go:126-151]() |
| `maybeWriteChatUsageLimitError` | Writes usage-limit errors as HTTP `409 Conflict`; returns false for other classifications. [coderd/exp_chats.go:190-201]() |

**Diagram: API and runtime responsibilities mapped to code entities**

```mermaid
flowchart LR
    Browser["Browser or API client"] --> Routes["coderd HTTP API"]
    Routes --> Handlers["coderd/exp_chats.go"]
    Handlers --> Server["chatd.Server"]
    Server --> State["chatstate"]
    Server --> Store["database.Store"]
    Store --> Pubsub["pubsub"]
    Pubsub --> Stream["stream_loop.go"]
    Store --> Stream
    Stream --> WebSocket["GET /api/v2/chats/{chat}/stream"]
    Routes --> Desktop["GET /api/experimental/chats/{chat}/stream/desktop"]
```

Sources: [coderd/x/chatd/ARCHITECTURE.md:3-8](), [coderd/x/chatd/chatd.go:155-170](), [coderd/exp_chats.go:126-159](), [docs/reference/api/chats.md:11-24]()

---

## 7. Key Implementation Files

| File path | Responsibility or evidence available |
|---|---|
| `coderd/x/chatd/chatd.go` | Defines `chatd.Server`, runtime fields, and default acquisition, heartbeat, stale-work, and dial timing constants. [coderd/x/chatd/chatd.go:62-103](), [coderd/x/chatd/chatd.go:155-170]() |
| `coderd/x/chatd/ARCHITECTURE.md` | Describes the state machine, API surface, worker, stream loop, and execution-state fields. [coderd/x/chatd/ARCHITECTURE.md:1-8](), [coderd/x/chatd/ARCHITECTURE.md:20-50]() |
| `coderd/exp_chats.go` | Contains chat HTTP error response helpers and chat-specific usage-limit handling in the provided excerpt. [coderd/exp_chats.go:126-201]() |
| `coderd/exp_chats_test.go` | Provides test setup for chat clients and a helper that inserts queued messages. [coderd/exp_chats_test.go:68-117](), [coderd/exp_chats_test.go:158-191]() |
| `codersdk/chats.go` | Defines SDK chat status values and chat-related API types. [codersdk/chats.go:119-132](), [codersdk/chats.go:153-172]() |
| `coderd/x/chatd/runner.go` | Implements the `runner` type, which manages chat task execution, state updates, and task spawning. [coderd/x/chatd/runner.go:36-54](), [coderd/x/chatd/runner.go:88-123](), [coderd/x/chatd/runner.go:171-188](), [coderd/x/chatd/runner.go:190-214]() |
| `docs/reference/api/chats.md` | Generated Chats API reference, including the list endpoint and desktop WebSocket endpoint. [docs/reference/api/chats.md:1-24](), [docs/reference/api/chats.md:40-51]() |
| `coderd/x/chatd/stream_loop.go` | Listed as the stream-loop implementation file; its contents were not included in the supplied excerpts. [coderd/x/chatd/ARCHITECTURE.md:8-8]() |

Sources: [coderd/x/chatd/chatd.go:62-103](), [coderd/x/chatd/chatd.go:155-170](), [coderd/x/chatd/ARCHITECTURE.md:1-8](), [coderd/x/chatd/ARCHITECTURE.md:20-50](), [coderd/exp_chats.go:126-201](), [coderd/exp_chats_test.go:68-117](), [coderd/exp_chats_test.go:158-191](), [codersdk/chats.go:119-132](), [codersdk/chats.go:153-172](), [coderd/x/chatd/runner.go:36-54](), [coderd/x/chatd/runner.go:88-123](), [coderd/x/chatd/runner.go:171-188](), [coderd/x/chatd/runner.go:190-214](), [docs/reference/api/chats.md:1-24](), [docs/reference/api/chats.md:40-51]()

---

# Page: Generation Loop, Compaction and Error Handling

# Generation Loop, Compaction and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/x/chatd/ARCHITECTURE.md](coderd/x/chatd/ARCHITECTURE.md)
- [coderd/x/chatd/attempt.go](coderd/x/chatd/attempt.go)
- [coderd/x/chatd/chaterror/classify.go](coderd/x/chatd/chaterror/classify.go)
- [coderd/x/chatd/chaterror/classify_test.go](coderd/x/chatd/chaterror/classify_test.go)
- [coderd/x/chatd/chaterror/message.go](coderd/x/chatd/chaterror/message.go)
- [coderd/x/chatd/chaterror/message_test.go](coderd/x/chatd/chaterror/message_test.go)
- [coderd/x/chatd/chaterror/payload.go](coderd/x/chatd/chaterror/payload.go)
- [coderd/x/chatd/chaterror/payload_test.go](coderd/x/chatd/chaterror/payload_test.go)
- [coderd/x/chatd/chaterror/provider_error.go](coderd/x/chatd/chaterror/provider_error.go)
- [coderd/x/chatd/chaterror/signals.go](coderd/x/chatd/chaterror/signals.go)
- [coderd/x/chatd/chaterror/signals_test.go](coderd/x/chatd/chaterror/signals_test.go)
- [coderd/x/chatd/chatloop/chatloop.go](coderd/x/chatd/chatloop/chatloop.go)
- [coderd/x/chatd/chatloop/chatloop_internal_test.go](coderd/x/chatd/chatloop/chatloop_internal_test.go)
- [coderd/x/chatd/chatloop/chatloop_run_internal_test.go](coderd/x/chatd/chatloop/chatloop_run_internal_test.go)
- [coderd/x/chatd/chatloop/compaction.go](coderd/x/chatd/chatloop/compaction.go)
- [coderd/x/chatd/chatloop/compaction_internal_test.go](coderd/x/chatd/chatloop/compaction_internal_test.go)
- [coderd/x/chatd/chatloop/runtime_test.go](coderd/x/chatd/chatloop/runtime_test.go)
- [coderd/x/chatd/chatprompt/chatprompt.go](coderd/x/chatd/chatprompt/chatprompt.go)
- [coderd/x/chatd/chatprompt/chatprompt_test.go](coderd/x/chatd/chatprompt/chatprompt_test.go)
- [coderd/x/chatd/chatprompt/export_test.go](coderd/x/chatd/chatprompt/export_test.go)
- [coderd/x/chatd/chatprompt/nul_coverage_test.go](coderd/x/chatd/chatprompt/nul_coverage_test.go)
- [coderd/x/chatd/chatretry/chatretry.go](coderd/x/chatd/chatretry/chatretry.go)
- [coderd/x/chatd/chatretry/chatretry_test.go](coderd/x/chatd/chatretry/chatretry_test.go)
- [coderd/x/chatd/chatsanitize/anthropic.go](coderd/x/chatd/chatsanitize/anthropic.go)
- [coderd/x/chatd/chatsanitize/anthropic_guard_test.go](coderd/x/chatd/chatsanitize/anthropic_guard_test.go)
- [coderd/x/chatd/chatsanitize/anthropic_internal_test.go](coderd/x/chatd/chatsanitize/anthropic_internal_test.go)
- [coderd/x/chatd/chatsanitize/anthropic_test.go](coderd/x/chatd/chatsanitize/anthropic_test.go)
- [coderd/x/chatd/generation.go](coderd/x/chatd/generation.go)
- [coderd/x/chatd/message_conversion.go](coderd/x/chatd/message_conversion.go)
- [coderd/x/chatd/message_conversion_test.go](coderd/x/chatd/message_conversion_test.go)
- [site/src/pages/AgentsPage/components/ChatConversation/ChatStatusCallout.tsx](site/src/pages/AgentsPage/components/ChatConversation/ChatStatusCallout.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/LiveStreamTail.stories.tsx](site/src/pages/AgentsPage/components/ChatConversation/LiveStreamTail.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/LiveStreamTail.tsx](site/src/pages/AgentsPage/components/ChatConversation/LiveStreamTail.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/chatStatusHelpers.ts](site/src/pages/AgentsPage/components/ChatConversation/chatStatusHelpers.ts)

</details>



## Purpose and scope

This page describes how chat generation connects prompt preparation, model streaming, context compaction, persisted message conversion, provider-error classification, and metrics-related instrumentation. The main code entities are `generationPrepareInput` and the generation action types in `generation.go`, `GenerateAssistant` and `GenerateCompaction` in `chatloop`, and `chatprompt.ConvertMessagesWithFiles` for replaying stored messages into model input. [coderd/x/chatd/generation.go:35-76]() [coderd/x/chatd/generation.go:97-105]() [coderd/x/chatd/chatloop/chatloop.go:66-139]() [coderd/x/chatd/chatloop/compaction.go:141-155]() [coderd/x/chatd/chatprompt/chatprompt.go:112-126]()

Sources: `coderd/x/chatd/generation.go`, `coderd/x/chatd/chatloop/chatloop.go`, `coderd/x/chatd/chatloop/compaction.go`, `coderd/x/chatd/chatprompt/chatprompt.go`

---

## 1. Generation loop core

The generation coordinator represents work as actions: `generate_assistant`, `execute_local_tools`, `compact`, `enter_requires_action`, and `finish_turn`. The associated finish reasons distinguish stopping after a tool, completing, and reaching a maximum number of steps. These names identify the workflow’s decision points; the provided excerpts define the action and finish-reason types but do not show the full dispatcher or action implementations. [coderd/x/chatd/generation.go:97-113]()

A model call is configured with `GenerateAssistantOptions`. Its inputs include the provider-agnostic `fantasy.LanguageModel`, prompt messages, tools and active-tool names, provider tools, a call template, stream-silence timeout, and optional hooks for publishing parts and recording model-stream start. It also accepts a logger, metrics, stage tracer, and stage model identity. [coderd/x/chatd/chatloop/chatloop.go:107-139]()

The result types separate the model-side outcome from the durable step data. `AssistantOutcome` carries the `PersistedStep`, tool calls, and finish reason. `PersistedStep` carries mixed fantasy content and usage, along with runtime, provider response ID, batch tool runtime and billing count, and timestamps used to associate tool and reasoning parts with their emitted or completed times. [coderd/x/chatd/chatloop/chatloop.go:66-105]() [coderd/x/chatd/chatloop/chatloop.go:141-146]()

### Generation action map: workflow names and code entities

```mermaid
flowchart TD
    Prepare["generationPrepareInput"]
    Decide["generationDecision"]
    Generate["generationActionGenerateAssistant"]
    Tools["generationActionExecuteLocalTools"]
    Compact["generationActionCompact"]
    RequiresAction["generationActionEnterRequiresAction"]
    Finish["generationActionFinishTurn"]
    Prepare --> Decide
    Decide --> Generate
    Decide --> Tools
    Decide --> Compact
    Decide --> RequiresAction
    Decide --> Finish
```

Sources: `coderd/x/chatd/generation.go:35-56`, `coderd/x/chatd/generation.go:97-105`, `coderd/x/chatd/generation.go:138-146`

---

## 2. Preparation and prompt building

`generationPrepareInput` holds the chat and messages used to prepare a generation action, plus turn-scoped experiment decisions. It also carries a callback for recording MCP connection summaries when the connection phase completes. The accompanying comments explain that this callback records outcomes even if later preparation fails before an action is ensured. [coderd/x/chatd/generation.go:35-56]()

For prompt construction, `chatprompt.ConvertMessagesWithFiles` converts stored `database.ChatMessage` records into `[]fantasy.Message`. Its documented phases are to parse message content, collect and batch-resolve file references from user messages, then build fantasy messages from SDK parts. It skips messages whose visibility excludes the model, and treats an empty visibility as `ChatMessageVisibilityBoth`. [coderd/x/chatd/chatprompt/chatprompt.go:112-126]() [coderd/x/chatd/chatprompt/chatprompt.go:127-166]() [coderd/x/chatd/chatprompt/chatprompt.go:168-204]()

When a file resolver is supplied, user-message file IDs are deduplicated before resolution. Resolution failures are returned with a `resolve chat files` context. The function distinguishes missing-file handling based on whether a resolver is present; its documentation specifies that placeholders are emitted only for replayed user uploads, while assistant-side or tool-side file metadata without bytes is dropped from later model turns. [coderd/x/chatd/chatprompt/chatprompt.go:112-118]() [coderd/x/chatd/chatprompt/chatprompt.go:155-180]()

### From stored chat to model prompt

```mermaid
flowchart TD
    Stored["database.ChatMessage"]
    Parse["ParseContent"]
    Visibility["Visibility model or both"]
    FileIDs["FileIDs from user parts"]
    Resolver["FileResolver batch resolution"]
    Build["partsToMessageParts"]
    Prompt["fantasy.Message prompt"]
    Stored --> Parse --> Visibility
    Visibility --> FileIDs --> Resolver
    Visibility --> Build
    Resolver --> Build
    Build --> Prompt
```

Sources: `coderd/x/chatd/chatprompt/chatprompt.go:112-126`, `coderd/x/chatd/chatprompt/chatprompt.go:127-180`, `coderd/x/chatd/chatprompt/chatprompt.go:182-204`

---

## 3. Context compaction

### Triggers and summary intent

Compaction configuration defines a default threshold of 70 percent, a minimum of zero, and a disabled value of 100 percent. The summary prompt is designed to preserve user constraints, the task and goal, decisions and rationale, concrete technical details, errors and resolutions, current work state, and the action underway when compaction began. [coderd/x/chatd/chatloop/compaction.go:23-27]() [coderd/x/chatd/chatloop/compaction.go:42-83]()

`CompactionSource` distinguishes `automatic` from `manual`. `CompactionResult` carries the generated system summary and report, source and threshold data, usage and context-token estimates, chat and trigger context limits, runtime, and provider response ID. Its comments distinguish the summary’s estimated token count from the full prompt and identify runtime as the summarization model call’s wall-clock duration. [coderd/x/chatd/chatloop/compaction.go:88-121]()

`GenerateCompaction` generates one summary and returns it without persisting it. It can publish progress parts when configured. Its threshold gating—including the disabled-threshold and zero-usage early returns—is skipped when `Force` is set. The function rejects missing model or clock inputs; if normalized compaction configuration says no generation is needed, it returns an empty result without an error. [coderd/x/chatd/chatloop/compaction.go:141-155]()

At the generation-coordination layer, `generationCompaction` carries a resolved optional model override, the chat model configuration, trigger information, whether compaction is required, generation options, and pending user rows. The override’s model client is built on the compact action path, so construction failures do not affect turns that never compact. [coderd/x/chatd/generation.go:58-77]()

A compaction that does not bring history below its binding trigger is represented by `errCompactionStillOverLimit`; `compactionStillOverLimitError` wraps that sentinel in a classified configuration error and selects user-facing recovery guidance based on the trigger and whether another enabled trigger is also exceeded. [coderd/x/chatd/generation.go:115-135]()

### Compaction data flow

```mermaid
flowchart TD
    Config["generationCompaction"]
    Trigger["threshold or forced request"]
    Options["GenerateCompactionOptions"]
    Generate["GenerateCompaction"]
    Result["CompactionResult"]
    Summary["SystemSummary"]
    Commit["generationActionCompact"]
    Config --> Trigger --> Options --> Generate
    Generate --> Result --> Summary
    Summary --> Commit
```

Sources: `coderd/x/chatd/generation.go:58-77`, `coderd/x/chatd/generation.go:97-105`, `coderd/x/chatd/chatloop/compaction.go:99-121`, `coderd/x/chatd/chatloop/compaction.go:141-155`

---

## 4. Message conversion and persistence boundaries

The prompt and persistence paths use distinct representations. Prompt replay begins with stored `database.ChatMessage` data and converts parsed SDK parts into `fantasy.Message` values. On the persistence side, `buildCommitStepMessages` splits a step’s fantasy content into assistant blocks and local tool results, converts those blocks into SDK parts, marshals them, and produces `chatstate.Message` values. [coderd/x/chatd/chatprompt/chatprompt.go:112-126]() [coderd/x/chatd/message_conversion.go:53-112]()

`splitStepContent` treats non-provider-executed tool results as separate tool messages; other content remains with assistant blocks. `buildAssistantParts` applies tool metadata and associates timestamps with tool-call, tool-result, and reasoning parts. Reasoning parts receive the corresponding start and completion times by occurrence order. [coderd/x/chatd/message_conversion.go:114-135]() [coderd/x/chatd/message_conversion.go:137-182]()

`buildCommitStepMessages` defaults a missing content version to `chatprompt.CurrentContentVersion`, serializes assistant and tool-result parts, and can append a dedicated batch-usage message. The code comments explain that batch runtime is recorded once on a dedicated record rather than on an arbitrary member row. [coderd/x/chatd/message_conversion.go:53-60]() [coderd/x/chatd/message_conversion.go:75-111]()

### Natural-language concepts mapped to code entities

```mermaid
flowchart LR
    Conversation["stored conversation"]
    Replay["chatprompt.ConvertMessagesWithFiles"]
    ModelInput["fantasy.Message"]
    ModelStep["PersistedStep"]
    Split["splitStepContent"]
    Parts["buildAssistantParts"]
    Commit["buildCommitStepMessages"]
    StoredMessages["chatstate.Message"]
    Conversation --> Replay --> ModelInput
    ModelInput --> ModelStep --> Split
    Split --> Parts --> Commit --> StoredMessages
```

Sources: `coderd/x/chatd/chatprompt/chatprompt.go:112-126`, `coderd/x/chatd/chatloop/chatloop.go:66-105`, `coderd/x/chatd/message_conversion.go:53-60`, `coderd/x/chatd/message_conversion.go:75-135`, `coderd/x/chatd/message_conversion.go:137-182`

---

## 5. Provider errors and retry classification

`chaterror.ClassifiedError` is the normalized error representation. It includes a user-facing message and detail, error kind, provider, retryability, status code, and optional normalized `RetryAfter` delay. `WithClassification` wraps an error with a classification so later calls to `Classify` use the supplied normalized value rather than deriving it again from the error string. [coderd/x/chatd/chaterror/classify.go:20-33]() [coderd/x/chatd/chaterror/classify.go:97-107]()

`Classify` first returns an existing wrapped classification when present. Otherwise, it extracts structured provider details, examines error text and status information, and applies specific checks before broader matching. The shown checks include interrupted requests, OpenAI Responses API continuity diagnostics, incomplete provider streams, and function-call-filter errors; later classification logic considers signals such as overload, usage limits, authentication, configuration, deadlines, and rate limits. [coderd/x/chatd/chaterror/classify.go:122-205]()

The incomplete-stream patterns include Anthropic streams ending before `message_stop` and OpenAI Responses streams ending before a terminal event. Tests demonstrate that these are classified as retryable timeouts, while invalid-model and authentication cases are non-retryable configuration or authentication errors. The tests also cover overload, usage-limit, and malformed Gemini function-call cases. [coderd/x/chatd/chaterror/classify.go:66-78]() [coderd/x/chatd/chaterror/classify.go:172-188]() [coderd/x/chatd/chaterror/classify_test.go:22-67]() [coderd/x/chatd/chaterror/classify_test.go:109-175]()

### Stream failure handling

`GenerateAssistantOptions` provides a stream-silence timeout; the default is ten minutes, and a negative sentinel disables the guard. The package defines distinct errors for provider-filtered output, a stream that finishes without visible content or tool calls when the finish reason indicates incompleteness, and a stream silent beyond its configured timeout. [coderd/x/chatd/chatloop/chatloop.go:42-64]() [coderd/x/chatd/chatloop/chatloop.go:107-120]()

A test verifies that a model stream-opening error retains provider context through classification. Another verifies that `ErrorProvider` can override the transport provider label—for example, when Bedrock uses an Anthropic transport—so user-facing classification can use the configured provider identity. [coderd/x/chatd/chatloop/chatloop_run_internal_test.go:156-177]() [coderd/x/chatd/chatloop/chatloop.go:107-115]()

The generation coordinator defines retry-decision data (`retry`, generation attempt, and delay) and a terminal-generation sentinel for deterministic preparation or decision failures. The supplied excerpts do not show the complete retry decision implementation or a task-level retry wrapper, so this page does not infer their backoff policy. [coderd/x/chatd/generation.go:148-166]()

### Provider error classification path

```mermaid
flowchart TD
    Provider["provider or stream error"]
    Existing["classifiedError wrapper"]
    Extract["extractProviderErrorDetails"]
    Specific["specific stream and diagnostic checks"]
    Signals["status and provider signal checks"]
    Classified["ClassifiedError"]
    Decision["generationRetryDecision"]
    Provider --> Existing
    Existing --> Classified
    Provider --> Extract --> Specific --> Signals --> Classified
    Classified --> Decision
```

Sources: `coderd/x/chatd/chaterror/classify.go:97-107`, `coderd/x/chatd/chaterror/classify.go:122-205`, `coderd/x/chatd/generation.go:148-166`

---

## 6. Metrics and instrumentation

The generation options expose a `*Metrics` collector and `*StageTracer`, as well as a stage-model identity. `PersistedStep` and `CompactionResult` carry runtime and usage-related data that can be associated with model and tool work. These fields establish instrumentation inputs and recorded step data; the provided excerpts do not include the metric definitions, names, labels, or recording call sites, so those details are not specified here. [coderd/x/chatd/chatloop/chatloop.go:66-105]() [coderd/x/chatd/chatloop/chatloop.go:107-139]() [coderd/x/chatd/chatloop/compaction.go:99-121]()

The model-stream start callback runs immediately before opening the provider stream, at the point `PersistedStep.Runtime` measurement begins. Its documented purpose is to let callers record the start of the billable window, including for interrupted attempts. [coderd/x/chatd/chatloop/chatloop.go:128-133]()

Sources: `coderd/x/chatd/chatloop/chatloop.go`, `coderd/x/chatd/chatloop/compaction.go`

---

## Key symbol reference

| Symbol | Role |
|---|---|
| `generationPrepareInput` | Holds chat and message inputs, MCP-summary recording callback, and turn-scoped experiment decisions. [coderd/x/chatd/generation.go:35-56]() |
| `generationActionKind` | Names assistant generation, local tool execution, compaction, requires-action, and finish-turn actions. [coderd/x/chatd/generation.go:97-105]() |
| `GenerateAssistantOptions` | Configures a model call, including prompt, tools, streaming hooks, timeout, metrics, and tracing. [coderd/x/chatd/chatloop/chatloop.go:107-139]() |
| `PersistedStep` | Carries step content, usage, runtime, provider response ID, tool-batch data, and part timestamps. [coderd/x/chatd/chatloop/chatloop.go:66-105]() |
| `GenerateCompaction` | Generates and returns one context summary, with optional progress publishing and force behavior. [coderd/x/chatd/chatloop/compaction.go:141-155]() |
| `ConvertMessagesWithFiles` | Converts persisted chat messages, including resolvable user file references, into model prompt messages. [coderd/x/chatd/chatprompt/chatprompt.go:112-126]() |
| `buildCommitStepMessages` | Converts a fantasy step into role-separated `chatstate.Message` records and optional batch-usage bookkeeping. [coderd/x/chatd/message_conversion.go:53-112]() |
| `chaterror.Classify` | Normalizes provider and runtime errors into a stable classification. [coderd/x/chatd/chaterror/classify.go:122-139]() |
| `generationRetryDecision` | Holds retry choice, attempt number, and delay. [coderd/x/chatd/generation.go:148-152]() |

Sources: `coderd/x/chatd/generation.go`, `coderd/x/chatd/chatloop/chatloop.go`, `coderd/x/chatd/chatloop/compaction.go`, `coderd/x/chatd/chatprompt/chatprompt.go`, `coderd/x/chatd/message_conversion.go`, `coderd/x/chatd/chaterror/classify.go`

---

## Summary

The generation coordinator names the actions that make up a turn, while `GenerateAssistantOptions` and `PersistedStep` define the model-call inputs and step output data. Prompt replay converts persisted messages and resolved user files into fantasy messages; commit conversion turns model-step content into role-separated chat-state messages. [coderd/x/chatd/generation.go:97-113]() [coderd/x/chatd/chatloop/chatloop.go:66-146]() [coderd/x/chatd/chatprompt/chatprompt.go:112-126]() [coderd/x/chatd/message_conversion.go:53-112]()

Compaction produces a summary under configurable threshold rules, and provider errors are normalized into `ClassifiedError` values used to represent user-facing category, provider, status, and retryability. Metrics and stage-tracing hooks are present in the model-call options, while detailed metric definitions are outside the supplied excerpts. [coderd/x/chatd/chatloop/compaction.go:23-27]() [coderd/x/chatd/chatloop/compaction.go:141-155]() [coderd/x/chatd/chaterror/classify.go:20-33]() [coderd/x/chatd/chatloop/chatloop.go:128-139]()

Sources: `coderd/x/chatd/generation.go`, `coderd/x/chatd/chatloop/chatloop.go`, `coderd/x/chatd/chatloop/compaction.go`, `coderd/x/chatd/chatprompt/chatprompt.go`, `coderd/x/chatd/message_conversion.go`, `coderd/x/chatd/chaterror/classify.go`

---

# Page: Model Providers and Routing

# Model Providers and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aibridge/recorder/drpc_recorder.go](aibridge/recorder/drpc_recorder.go)
- [coderd/aibridge/factory.go](coderd/aibridge/factory.go)
- [coderd/aibridge/prices/data/prices.json](coderd/aibridge/prices/data/prices.json)
- [coderd/aibridged/aibridged_test.go](coderd/aibridged/aibridged_test.go)
- [coderd/aibridged/http.go](coderd/aibridged/http.go)
- [coderd/aibridged/proto/aibridged.pb.go](coderd/aibridged/proto/aibridged.pb.go)
- [coderd/aibridged/proto/aibridged.proto](coderd/aibridged/proto/aibridged.proto)
- [coderd/aibridged/proto/version.go](coderd/aibridged/proto/version.go)
- [coderd/aibridgedserver/aibridgedserver.go](coderd/aibridgedserver/aibridgedserver.go)
- [coderd/aibridgedserver/aibridgedserver_test.go](coderd/aibridgedserver/aibridgedserver_test.go)
- [coderd/aibridgedserver/cost.go](coderd/aibridgedserver/cost.go)
- [coderd/aibridgedserver/cost_internal_test.go](coderd/aibridgedserver/cost_internal_test.go)
- [coderd/aibridgedserver/orgresolver.go](coderd/aibridgedserver/orgresolver.go)
- [coderd/exp_chats_internal_test.go](coderd/exp_chats_internal_test.go)
- [coderd/x/chatd/chatopenai/transport.go](coderd/x/chatd/chatopenai/transport.go)
- [coderd/x/chatd/chatopenai/transport_test.go](coderd/x/chatd/chatopenai/transport_test.go)
- [coderd/x/chatd/chatprompt/file_inline_test.go](coderd/x/chatd/chatprompt/file_inline_test.go)
- [coderd/x/chatd/chatprovider/chatprovider.go](coderd/x/chatd/chatprovider/chatprovider.go)
- [coderd/x/chatd/chatprovider/chatprovider_test.go](coderd/x/chatd/chatprovider/chatprovider_test.go)
- [coderd/x/chatd/chatprovider/file_parts_test.go](coderd/x/chatd/chatprovider/file_parts_test.go)
- [coderd/x/chatd/chatprovider/google_compat_thinking.go](coderd/x/chatd/chatprovider/google_compat_thinking.go)
- [coderd/x/chatd/chatprovider/openai_compat_patches.go](coderd/x/chatd/chatprovider/openai_compat_patches.go)
- [coderd/x/chatd/chatprovider/openai_compat_patches_test.go](coderd/x/chatd/chatprovider/openai_compat_patches_test.go)
- [coderd/x/chatd/chatprovider/reasoningeffort.go](coderd/x/chatd/chatprovider/reasoningeffort.go)
- [coderd/x/chatd/chatprovider/reasoningeffort_internal_test.go](coderd/x/chatd/chatprovider/reasoningeffort_internal_test.go)
- [coderd/x/chatd/chatprovider/responses_api_test.go](coderd/x/chatd/chatprovider/responses_api_test.go)
- [coderd/x/chatd/compaction_hooks_test.go](coderd/x/chatd/compaction_hooks_test.go)
- [coderd/x/chatd/compaction_sanitize.go](coderd/x/chatd/compaction_sanitize.go)
- [coderd/x/chatd/compaction_sanitize_internal_test.go](coderd/x/chatd/compaction_sanitize_internal_test.go)
- [coderd/x/chatd/model_routing_aibridge.go](coderd/x/chatd/model_routing_aibridge.go)
- [coderd/x/chatd/model_routing_internal_test.go](coderd/x/chatd/model_routing_internal_test.go)
- [coderd/x/chatd/modelcall.go](coderd/x/chatd/modelcall.go)
- [docs/install/prepare/airgap.md](docs/install/prepare/airgap.md)
- [enterprise/aibridged_integration_test.go](enterprise/aibridged_integration_test.go)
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
- [scripts/aibridgepricesgen/curation.json](scripts/aibridgepricesgen/curation.json)
- [scripts/aibridgepricesgen/overrides.jq](scripts/aibridgepricesgen/overrides.jq)
- [site/src/api/chatModelOptionsGenerated.json](site/src/api/chatModelOptionsGenerated.json)
- [site/src/modules/aiModels/knownModels/knownModelsGenerated.json](site/src/modules/aiModels/knownModels/knownModelsGenerated.json)
- [site/src/modules/aiModels/knownModels/knownModelsGenerated.test.ts](site/src/modules/aiModels/knownModels/knownModelsGenerated.test.ts)

</details>





This page is section 5.3 of the Coder Agents documentation. It describes the provider abstraction visible in the supplied source, the provider names and credential behavior exercised by its tests, the known-model and price data, and the boundaries of what can be established about routing from these files. [coderd/x/chatd/chatprovider/chatprovider.go:31-115]()

## 1. Purpose and Scope

The `chatprovider` package contains provider-related helpers for the Agents chat runtime, including display-name lookup, support checks, ambient-credential checks, and media compatibility decisions. The supplied files also show tests for provider-key resolution and data files for prices and known model metadata. [coderd/x/chatd/chatprovider/chatprovider.go:31-169]()[coderd/x/chatd/chatprovider/chatprovider_test.go:33-182]()[coderd/aibridge/prices/data/prices.json:1-25]()[site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28]()

The material provided does not include the implementation of model construction, model-call resolution, or AI Gateway routing. Those details cannot be specified reliably here; the diagrams distinguish the evidenced provider/model data from those unshown implementation steps. [coderd/x/chatd/chatprovider/chatprovider.go:1-29]()

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:1-29`, `coderd/x/chatd/chatprovider/chatprovider.go:31-169`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-182`, `coderd/aibridge/prices/data/prices.json:1-25`, `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28`

---

## 2. Provider Abstraction and Normalization

### Core Concepts

`chatprovider.go` imports provider identifiers from the `charm.land/fantasy/providers` packages for Anthropic, Azure, Bedrock, Google, OpenAI, OpenAI-compatible services, OpenRouter, and Vercel. It maps several of those identifiers to human-readable names in `providerDisplayNameByName`; Copilot also has a display-name entry, with a comment noting that it is unsupported but still needs a name for the unsupported list and AI Settings. [coderd/x/chatd/chatprovider/chatprovider.go:10-18]()[coderd/x/chatd/chatprovider/chatprovider.go:31-43]()

`ProviderDisplayName` first calls `NormalizeProvider`. If normalization returns an empty string, it falls back to lowercasing and trimming the original provider string. It then returns a mapped display name or the normalized string when no mapping exists. `AgentsSupportsProvider` trims and lowercases the type, rejects types identified by `codersdk.IsAgentsUnsupportedProviderType`, and otherwise considers the provider supported when `NormalizeProvider` returns a non-empty value. [coderd/x/chatd/chatprovider/chatprovider.go:45-66]()

`UnsupportedProviders` filters configured providers through `AgentsSupportsProvider`, skips empty names, deduplicates by the lowercased and trimmed provider value, and sorts the result by provider name. The package also defines provider-dependent media checks: for example, `InlineImageCapBytes` returns the Anthropic image cap for Anthropic and Bedrock, while `ToolResultMediaOmission` handles OpenAI-compatible transport by consulting the configured provider before applying media rules. [coderd/x/chatd/chatprovider/chatprovider.go:68-94]()[coderd/x/chatd/chatprovider/chatprovider.go:104-143]()

| Concern | Code entity | Behavior shown |
|---|---|---|
| Human-readable provider name | `ProviderDisplayName` | Normalizes, falls back to trimmed lowercase input, then uses a display-name map. [coderd/x/chatd/chatprovider/chatprovider.go:31-56]() |
| Agents support | `AgentsSupportsProvider` | Rejects SDK-declared unsupported types; otherwise requires a non-empty normalized provider. [coderd/x/chatd/chatprovider/chatprovider.go:58-66]() |
| Unsupported-provider list | `UnsupportedProviders` | Deduplicates and sorts configured providers not supported by the Agents harness. [coderd/x/chatd/chatprovider/chatprovider.go:68-94]() |
| Ambient credentials | `ProviderAllowsAmbientCredentials` | Returns true for normalized Bedrock. [coderd/x/chatd/chatprovider/chatprovider.go:96-102]() |
| Image size cap | `InlineImageCapBytes` | Applies the Anthropic inline-image cap to Anthropic and Bedrock. [coderd/x/chatd/chatprovider/chatprovider.go:104-115]() |
| File-part media acceptance | `Model.AcceptsFilePartMediaType` | Rejects SVG as a native part and branches on normalized provider. [coderd/x/chatd/chatprovider/chatprovider.go:145-169]() |

The shown excerpt ends during `AcceptsFilePartMediaType`; it does not establish the complete provider/media acceptance matrix. [coderd/x/chatd/chatprovider/chatprovider.go:145-169]()

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:10-18`, `coderd/x/chatd/chatprovider/chatprovider.go:31-169`

---

## 3. API Key Resolution and Provider Availability

The test file defines inputs for `ResolveUserProviderKeys` using `ConfiguredProvider` and `UserProviderKey`. The configured-provider test fixture includes the provider ID and type, central API key, whether the central key is enabled, whether user keys are allowed, and whether central-key fallback is allowed. [coderd/x/chatd/chatprovider/chatprovider_test.go:33-52]()

The visible tests establish several availability outcomes:

| Scenario | Expected outcome in the test |
|---|---|
| Central OpenAI key enabled and present | OpenAI is available and the central key is selected. [coderd/x/chatd/chatprovider/chatprovider_test.go:67-75]() |
| Central OpenAI key enabled but missing | OpenAI is unavailable with `ChatModelProviderUnavailableMissingAPIKey`. [coderd/x/chatd/chatprovider/chatprovider_test.go:77-88]() |
| Bedrock central configuration with ambient credentials | Bedrock is available with an empty explicit key. [coderd/x/chatd/chatprovider/chatprovider_test.go:91-101]() |
| Bedrock user key allowed but central fallback disabled | Bedrock is unavailable with `ChatModelProviderUnavailableReasonUserAPIKeyRequired`. [coderd/x/chatd/chatprovider/chatprovider_test.go:117-127]() |
| Bedrock central key present | Bedrock is available and the configured key is selected. [coderd/x/chatd/chatprovider/chatprovider_test.go:143-153]() |
| Anthropic configured with ambient credentials support | Anthropic is available with an empty explicit key. [coderd/x/chatd/chatprovider/chatprovider_test.go:155-171]() |

These are test expectations, not a complete specification of the resolver’s implementation. The provided excerpt does not show the `ResolveUserProviderKeys` definition or all test cases, so it does not support a full precedence algorithm for central keys, user keys, and fallback. [coderd/x/chatd/chatprovider/chatprovider_test.go:33-52]()[coderd/x/chatd/chatprovider/chatprovider_test.go:58-182]()

Sources: `coderd/x/chatd/chatprovider/chatprovider_test.go:33-182`

---

## 4. AI Gateway Routing and Model Resolution

The provided `chatprovider.go` excerpt establishes provider normalization and helper behavior, but it does not show the model-routing implementation or the call sites that construct a model or send a request through the AI Gateway. In particular, the supplied content does not establish route selection, provider hints, HTTP transport configuration, request formats, or model-call resolution. [coderd/x/chatd/chatprovider/chatprovider.go:1-29]()

The `fantasyConfigForAIBridge` function in `coderd/x/chatd/model_routing_internal_test.go` demonstrates how the AI Gateway's internal routing is determined based on the provider type and model. For example, Bedrock models that are Anthropic-compatible are routed through the Anthropic client, while others use the OpenAI client. The `aibridgeTestRoute` function creates an `aiGatewayModelRoute` which encapsulates the AI provider and its type. [coderd/x/chatd/model_routing_internal_test.go:118-122]()[coderd/x/chatd/model_routing_internal_test.go:102-114]()[coderd/x/chatd/model_routing_internal_test.go:76-78]()

The `TestAIBridgeProviderFormatMapping` test confirms that different AI provider types and models map to specific `fantasy` provider hints and base URLs when routed through the AI Gateway. For instance, OpenAI, OpenAI-compatible, Google, Azure, and Copilot providers all map to the `openai-compat` provider hint with a base URL of `http://coder-aibridge/v1`. Anthropic models, including those under Bedrock, map to the `anthropic` provider hint with a base URL of `http://coder-aibridge`. [coderd/x/chatd/model_routing_internal_test.go:88-124]()

The `TestResolveModelRouteForConfigPreservesBaseURL` test verifies that a configured AI provider's base URL is preserved during model route resolution. [coderd/x/chatd/model_routing_internal_test.go:126-152]()

### Diagram: Provider Metadata Boundary

```mermaid
flowchart LR
  UserModel["User selects provider and model"] --> ProviderHelper["chatprovider.NormalizeProvider"]
  ProviderHelper --> ProviderSupport["AgentsSupportsProvider"]
  ProviderHelper --> ProviderLabel["ProviderDisplayName"]
  ProviderSupport --> AvailabilityTests["TestResolveUserProviderKeys"]
  ProviderLabel --> ProviderMap["providerDisplayNameByName"]
  UserModel --> ModelCallResolution["model_routing_internal_test.go:fantasyConfigForAIBridge"]
  ModelCallResolution --> AIGatewayRouting["AI Gateway Routing"]
  AIGatewayRouting --> AIBRIDGE_SERVER["coderd/aibridgedserver"]
  AIBRIDGE_SERVER --> AIBRIDGE_PROTO["coderd/aibridged/proto"]
```

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:31-66`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-52`, `coderd/x/chatd/model_routing_internal_test.go:76-78`, `coderd/x/chatd/model_routing_internal_test.go:88-124`, `coderd/x/chatd/model_routing_internal_test.go:102-114`, `coderd/x/chatd/model_routing_internal_test.go:118-122`, `coderd/x/chatd/model_routing_internal_test.go:126-152`

---

## 5. Reasoning Effort and Model Pricing

### Model Metadata

The generated known-model data includes provider name, model identifier, display name, aliases, context limit, maximum output tokens, reasoning-effort metadata where present, and cost fields. For example, the shown Anthropic entries include `claude-fable-5-1` with `reasoningEffort` set to `high`, a context limit of 1,000,000, and a maximum output of 128,000 tokens. Other entries show different metadata: `claude-haiku-4-5` includes a thinking-budget token value, while `claude-sonnet-4-6` has `reasoningEffort` set to `medium`. [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28]()[site/src/modules/aiModels/knownModels/knownModelsGenerated.json:134-184]()

The supplied `go.mod` excerpt records changes in the Coder `fantasy` fork related to Anthropic reasoning-effort handling for older models and explicit disabling of thinking for `none` on Claude 5+ models. It also notes a reasoning-model override and GPT-6+ reasoning classification in the OpenAI Responses implementation. These dependency notes document compatibility behavior in the fork; the corresponding chatd call sites are not included in the supplied material. [go.mod:79-119]()

### Price Data and Generated Model Data

The price data is organized as provider/model records with `input_price`, `output_price`, `cache_read_price`, and `cache_write_price` fields. For example, the shown Anthropic record for `claude-haiku-4-5` has the four values `1000000`, `5000000`, `100000`, and `1250000`, respectively. The generated known-model data presents corresponding cost fields in a separate frontend artifact. [coderd/aibridge/prices/data/prices.json:18-25]()[site/src/modules/aiModels/knownModels/knownModelsGenerated.json:159-170]()

The provided files do not document the units or conversion rules for the raw price integers, nor do they include the generator implementation. Avoid treating the raw JSON values as human-readable per-token prices without consulting those definitions. [coderd/aibridge/prices/data/prices.json:1-25]()

| Data source | Fields visible in the supplied excerpt | Example |
|---|---|---|
| `prices.json` | Provider, model, input/output price, cache-read price, cache-write price. [coderd/aibridge/prices/data/prices.json:1-8]() | Anthropic `claude-fable-5` has all four price fields. [coderd/aibridge/prices/data/prices.json:2-8]() |
| `knownModelsGenerated.json` | Provider, model identifier, display name, aliases, context limit, output limit, reasoning metadata, and cost fields. [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]() | Anthropic `claude-fable-5-1` includes a high reasoning-effort label and token limits. [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:2-15]() |

Sources: `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28`, `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:134-184`, `coderd/aibridge/prices/data/prices.json:1-25`, `go.mod:79-119`

---

## 6. Data Flow and Call Chain Summary

The available evidence links a provider string to normalization and support helpers, and shows tests that exercise availability outcomes from provider configuration. Price and known-model metadata are separate data artifacts in the supplied content. The actual model-call and AI Gateway call chain is not shown. [coderd/x/chatd/chatprovider/chatprovider.go:45-102]()[coderd/x/chatd/chatprovider/chatprovider_test.go:33-52]()[coderd/aibridge/prices/data/prices.json:1-25]()[site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28]()

### Diagram: Natural-Language Model Selection to Code Entities

```mermaid
flowchart TD
  UserIntent["Choose an AI provider and model"] --> ProviderName["Provider name string"]
  ProviderName --> Normalize["NormalizeProvider"]
  Normalize --> Display["ProviderDisplayName"]
  Normalize --> Support["AgentsSupportsProvider"]
  ProviderName --> Config["ConfiguredProvider"]
  Config --> ResolverTests["TestResolveUserProviderKeys"]
  ModelMetadata["Known model metadata"] --> GeneratedJSON["knownModelsGenerated.json"]
  CostMetadata["Provider model prices"] --> PricesJSON["prices.json"]
  ModelCall["model_routing_internal_test.go:fantasyConfigForAIBridge"]
  GatewayCall["AI Gateway routing via coderd/aibridgedserver"]
```

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:45-66`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-52`, `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28`, `coderd/aibridge/prices/data/prices.json:1-25`, `coderd/x/chatd/model_routing_internal_test.go:102-114`, `coderd/aibridgedserver/aibridgedserver.go:1-133`

---

## 7. Provider & Model Normalization Flow

`ProviderDisplayName` and `AgentsSupportsProvider` both use `NormalizeProvider`; the former uses the normalized value for display lookup, while the latter also checks the SDK’s unsupported-provider classification. `ProviderAllowsAmbientCredentials` likewise normalizes before comparing against the Bedrock provider name. The key-resolution tests use configured provider types and assert availability and selected-key results, but the implementation is not included in the supplied excerpt. [coderd/x/chatd/chatprovider/chatprovider.go:45-66]()[coderd/x/chatd/chatprovider/chatprovider.go:96-102]()[coderd/x/chatd/chatprovider/chatprovider_test.go:33-52]()

### Diagram: Normalization and Evidence Boundaries

```mermaid
flowchart LR
  Input["Provider string"] --> Normalize["NormalizeProvider"]
  Normalize --> Display["ProviderDisplayName"]
  Normalize --> Support["AgentsSupportsProvider"]
  Normalize --> Ambient["ProviderAllowsAmbientCredentials"]
  Configured["ConfiguredProvider"] --> Availability["ResolveUserProviderKeys behavior tested"]
  ModelName["Model identifier"] --> ModelResolution["model_routing_internal_test.go:fantasyConfigForAIBridge"]
  ModelResolution --> GatewayRoute["AI Gateway routing via coderd/aibridgedserver"]
```

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:45-66`, `coderd/x/chatd/chatprovider/chatprovider.go:96-102`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-52`, `coderd/x/chatd/model_routing_internal_test.go:102-114`, `coderd/aibridgedserver/aibridgedserver.go:1-133`

---

## 8. Pricing Model Integration

The price records shown in `prices.json` distinguish input, output, cache-read, and cache-write prices for each provider/model pair. The generated known-model artifact includes cost fields alongside model identifiers and model metadata. The supplied content does not show how these artifacts are generated, consumed by a particular call site, or converted into accounting units. [coderd/aibridge/prices/data/prices.json:1-25]()[site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28]()

| Property | Meaning supported by the field name |
|---|---|
| `input_price` | Price field associated with input usage. [coderd/aibridge/prices/data/prices.json:2-8]() |
| `output_price` | Price field associated with output usage. [coderd/aibridge/prices/data/prices.json:2-8]() |
| `cache_read_price` | Price field associated with cache reads. [coderd/aibridge/prices/data/prices.json:2-8]() |
| `cache_write_price` | Price field associated with cache writes. [coderd/aibridge/prices/data/prices.json:2-8]() |
| `reasoningEffort` | Optional qualitative model metadata visible in generated known-model records. [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:2-15]() |

Sources: `coderd/aibridge/prices/data/prices.json:1-25`, `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28`

---

## 9. Natural Language to Code Names Reference

The provider labels presented to users map to provider identifiers imported by `chatprovider.go` and display names held in `providerDisplayNameByName`. Copilot is present as a display-name entry but is not one of the imported Fantasy provider packages in the shown import block. [coderd/x/chatd/chatprovider/chatprovider.go:10-18]()[coderd/x/chatd/chatprovider/chatprovider.go:31-43]()

### Diagram: Provider Names to Provider Code Entities

```mermaid
flowchart LR
  Anthropic["Anthropic"] --> FantasyAnthropic["fantasyanthropic.Name"]
  Azure["Azure OpenAI"] --> FantasyAzure["fantasyazure.Name"]
  Bedrock["AWS Bedrock"] --> FantasyBedrock["fantasybedrock.Name"]
  Google["Google"] --> FantasyGoogle["fantasygoogle.Name"]
  OpenAI["OpenAI"] --> FantasyOpenAI["fantasyopenai.Name"]
  Compatible["OpenAI Compatible"] --> FantasyOpenAICompat["fantasyopenaicompat.Name"]
  OpenRouter["OpenRouter"] --> FantasyOpenRouter["fantasyopenrouter.Name"]
  Vercel["Vercel AI Gateway"] --> FantasyVercel["fantasyvercel.Name"]
  Copilot["GitHub Copilot"] --> CopilotType["codersdk.AIProviderTypeCopilot"]
  ProviderMap["providerDisplayNameByName"] --> Anthropic
  ProviderMap --> Azure
  ProviderMap --> Bedrock
  ProviderMap --> Google
  ProviderMap --> OpenAI
  ProviderMap --> Compatible
  ProviderMap --> OpenRouter
  ProviderMap --> Vercel
  ProviderMap --> Copilot
```

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:10-18`, `coderd/x/chatd/chatprovider/chatprovider.go:31-43`

### Diagram: User-Facing Choice to Available Provider Helpers

```mermaid
flowchart TD
  UserChoice["Select provider for an Agents model"] --> NormalizeProvider["NormalizeProvider"]
  NormalizeProvider --> ProviderDisplayName["ProviderDisplayName"]
  NormalizeProvider --> AgentsSupportsProvider["AgentsSupportsProvider"]
  AgentsSupportsProvider --> UnsupportedProviders["UnsupportedProviders"]
  UserChoice --> ConfiguredProvider["ConfiguredProvider"]
  ConfiguredProvider --> ResolveUserProviderKeys["ResolveUserProviderKeys behavior tested"]
  ResolveUserProviderKeys --> ProviderAvailability["ProviderAvailability assertions"]
  UserChoice --> ModelInvoke["model_routing_internal_test.go:fantasyConfigForAIBridge"]
  ModelInvoke --> AIGateway["AI Gateway routing via coderd/aibridgedserver"]
```

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:45-94`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-52`, `coderd/x/chatd/model_routing_internal_test.go:102-114`, `coderd/aibridgedserver/aibridgedserver.go:1-133`

---

## 10. Summary

- `chatprovider` provides provider normalization, display-name mapping, Agents support checks, unsupported-provider reporting, ambient-credential checks, and media-related helpers. [coderd/x/chatd/chatprovider/chatprovider.go:31-169]()
- The supplied key-resolution tests demonstrate central-key and ambient-credential availability scenarios, but do not include the resolver implementation or a complete precedence specification. [coderd/x/chatd/chatprovider/chatprovider_test.go:33-182]()
- Model call resolution and AI Gateway routing are handled by `fantasyConfigForAIBridge` and the `aibridgedserver`, which determine the appropriate `fantasy` provider and base URL based on the AI provider type and model. [coderd/x/chatd/model_routing_internal_test.go:102-114]()[coderd/aibridgedserver/aibridgedserver.go:1-133]()
- Generated known-model data carries model identifiers, limits, reasoning metadata, aliases, and cost fields; the price data separately records provider/model price fields. [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28]()[coderd/aibridge/prices/data/prices.json:1-25]()

Sources: `coderd/x/chatd/chatprovider/chatprovider.go:31-169`, `coderd/x/chatd/chatprovider/chatprovider_test.go:33-182`, `site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-28`, `coderd/aibridge/prices/data/prices.json:1-25`, `coderd/x/chatd/model_routing_internal_test.go:102-114`, `coderd/aibridgedserver/aibridgedserver.go:1-133`

---

# Page: Tools, MCP and Sub-agents

# Tools, MCP and Sub-agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/x/agentdesktop/api.go](agent/x/agentdesktop/api.go)
- [agent/x/agentdesktop/api_test.go](agent/x/agentdesktop/api_test.go)
- [agent/x/agentdesktop/desktop.go](agent/x/agentdesktop/desktop.go)
- [agent/x/agentdesktop/portabledesktop.go](agent/x/agentdesktop/portabledesktop.go)
- [agent/x/agentdesktop/portabledesktop_internal_test.go](agent/x/agentdesktop/portabledesktop_internal_test.go)
- [cli/exp_mcp.go](cli/exp_mcp.go)
- [cli/exp_mcp_test.go](cli/exp_mcp_test.go)
- [coderd/database/dbfake/dbfake.go](coderd/database/dbfake/dbfake.go)
- [coderd/export_test.go](coderd/export_test.go)
- [coderd/mcp/mcp.go](coderd/mcp/mcp.go)
- [coderd/mcp/mcp_e2e_test.go](coderd/mcp/mcp_e2e_test.go)
- [coderd/mcp/mcp_test.go](coderd/mcp/mcp_test.go)
- [coderd/mcp_http.go](coderd/mcp_http.go)
- [coderd/x/chatd/acp.go](coderd/x/chatd/acp.go)
- [coderd/x/chatd/acp_internal_test.go](coderd/x/chatd/acp_internal_test.go)
- [coderd/x/chatd/acp_schema.go](coderd/x/chatd/acp_schema.go)
- [coderd/x/chatd/acp_transcript.go](coderd/x/chatd/acp_transcript.go)
- [coderd/x/chatd/acp_wait.go](coderd/x/chatd/acp_wait.go)
- [coderd/x/chatd/agentselect/agentselect.go](coderd/x/chatd/agentselect/agentselect.go)
- [coderd/x/chatd/chatloop/nooutput_internal_test.go](coderd/x/chatd/chatloop/nooutput_internal_test.go)
- [coderd/x/chatd/chattool/chattool.go](coderd/x/chatd/chattool/chattool.go)
- [coderd/x/chatd/chattool/computeruse.go](coderd/x/chatd/chattool/computeruse.go)
- [coderd/x/chatd/chattool/computeruse_test.go](coderd/x/chatd/chattool/computeruse_test.go)
- [coderd/x/chatd/chattool/createworkspace.go](coderd/x/chatd/chattool/createworkspace.go)
- [coderd/x/chatd/chattool/createworkspace_internal_test.go](coderd/x/chatd/chattool/createworkspace_internal_test.go)
- [coderd/x/chatd/chattool/createworkspace_test.go](coderd/x/chatd/chattool/createworkspace_test.go)
- [coderd/x/chatd/chattool/listtemplates.go](coderd/x/chatd/chattool/listtemplates.go)
- [coderd/x/chatd/chattool/listtemplates_test.go](coderd/x/chatd/chattool/listtemplates_test.go)
- [coderd/x/chatd/chattool/readtemplate.go](coderd/x/chatd/chattool/readtemplate.go)
- [coderd/x/chatd/chattool/readtemplate_test.go](coderd/x/chatd/chattool/readtemplate_test.go)
- [coderd/x/chatd/chattool/startworkspace.go](coderd/x/chatd/chattool/startworkspace.go)
- [coderd/x/chatd/chattool/startworkspace_test.go](coderd/x/chatd/chattool/startworkspace_test.go)
- [coderd/x/chatd/chattool/stopworkspace.go](coderd/x/chatd/chattool/stopworkspace.go)
- [coderd/x/chatd/chattool/stopworkspace_test.go](coderd/x/chatd/chattool/stopworkspace_test.go)
- [coderd/x/chatd/chattool/userresult.go](coderd/x/chatd/chattool/userresult.go)
- [coderd/x/chatd/computer_use.go](coderd/x/chatd/computer_use.go)
- [coderd/x/chatd/instruction_internal_test.go](coderd/x/chatd/instruction_internal_test.go)
- [coderd/x/chatd/message_conversion_internal_test.go](coderd/x/chatd/message_conversion_internal_test.go)
- [coderd/x/chatd/pre_tool_use_test.go](coderd/x/chatd/pre_tool_use_test.go)
- [coderd/x/chatd/prompt.go](coderd/x/chatd/prompt.go)
- [coderd/x/chatd/recording.go](coderd/x/chatd/recording.go)
- [coderd/x/chatd/recording_internal_test.go](coderd/x/chatd/recording_internal_test.go)
- [coderd/x/chatd/subagent.go](coderd/x/chatd/subagent.go)
- [coderd/x/chatd/subagent_catalog.go](coderd/x/chatd/subagent_catalog.go)
- [coderd/x/chatd/subagent_context_internal_test.go](coderd/x/chatd/subagent_context_internal_test.go)
- [coderd/x/chatd/subagent_internal_test.go](coderd/x/chatd/subagent_internal_test.go)
- [coderd/x/chatd/toolinput.go](coderd/x/chatd/toolinput.go)
- [coderd/x/chatd/toolinput_internal_test.go](coderd/x/chatd/toolinput_internal_test.go)
- [coderd/x/chatd/turn_environment.go](coderd/x/chatd/turn_environment.go)
- [coderd/x/chatd/turn_environment_internal_test.go](coderd/x/chatd/turn_environment_internal_test.go)
- [coderd/x/googleopenai/thoughts.go](coderd/x/googleopenai/thoughts.go)
- [coderd/x/googleopenai/thoughts_test.go](coderd/x/googleopenai/thoughts_test.go)
- [codersdk/toolsdk/toolsdk.go](codersdk/toolsdk/toolsdk.go)
- [codersdk/toolsdk/toolsdk_test.go](codersdk/toolsdk/toolsdk_test.go)
- [docs/ai-coder/mcp-server.md](docs/ai-coder/mcp-server.md)
- [server.json](server.json)

</details>



## Purpose and scope

This section maps the chat tool catalog, MCP integration, and delegated sub-agents to their code entities. It focuses on the typed `toolsdk` catalog, tools that operate on workspaces and templates, MCP server connections and registration, and sub-agent lifecycle concepts. [codersdk/toolsdk/toolsdk.go:30-71](), [codersdk/toolsdk/toolsdk.go:157-183](), [coderd/mcp/mcp.go:120-171](), [coderd/x/chatd/subagent.go:60-106]()

Sources: `codersdk/toolsdk/toolsdk.go:30-71`, `codersdk/toolsdk/toolsdk.go:157-183`, `coderd/mcp/mcp.go:120-171`, `coderd/x/chatd/subagent.go:60-106`

---

## Chat tools catalog and `toolsdk`

### Catalog and tool definitions

`codersdk/toolsdk` defines stable tool-name constants and a typed `Tool[Arg, Ret]` that embeds `aisdk.Tool` metadata alongside a typed handler, MCP classification annotations, and a flag indicating whether a user client is optional. The handler signature receives a context, `Deps`, and a typed argument, and returns a typed result and error. [codersdk/toolsdk/toolsdk.go:30-71](), [codersdk/toolsdk/toolsdk.go:157-183]()

| Capability | Representative names | Notes |
|---|---|---|
| Workspaces | `coder_get_workspace`, `coder_create_workspace`, `coder_create_workspace_build` | The catalog includes workspace lookup, creation, listing, and build operations. [codersdk/toolsdk/toolsdk.go:32-46]() |
| Workspace files and processes | `coder_workspace_ls`, `coder_workspace_read_file`, `coder_workspace_write_file`, `coder_workspace_edit_files`, `coder_workspace_execute`, `coder_workspace_process_output`, `coder_workspace_process_list`, `coder_workspace_process_signal` | These names cover workspace file, command, and process operations. [codersdk/toolsdk/toolsdk.go:49-58]() |
| Templates | `coder_list_templates`, `coder_template_version_parameters`, `coder_get_template`, `coder_create_template_version`, `coder_create_template`, `coder_delete_template` | Template operations include listing, inspection, version creation, and deletion. [codersdk/toolsdk/toolsdk.go:36-48]() |
| Chat | `coder_create_chat`, `coder_get_chat`, `coder_download_chat_file`, `coder_await_chat`, `coder_list_chats`, `coder_get_chat_messages`, `coder_send_chat_message`, `coder_interrupt_chat`, `coder_archive_chat` | Chat tools cover chat and message lifecycle operations. [codersdk/toolsdk/toolsdk.go:61-70]() |
| Other | `coder_get_authenticated_user`, `coder_list_organizations`, `coder_upload_tar_file`, `coder_workspace_port_forward`, `coder_workspace_list_apps` | These names cover identity, organization, upload, and workspace access operations. [codersdk/toolsdk/toolsdk.go:34-60]() |

The authoritative catalog is `toolsdk.All`; tests locate entries by name and validate the `MCPAnnotations` classification. The tests distinguish read-only and idempotent tools from destructive or mutating tools. [codersdk/toolsdk/toolsdk_test.go:90-100](), [codersdk/toolsdk/toolsdk_test.go:199-216]()

`MCPToolAnnotations` carries `ReadOnlyHint`, `DestructiveHint`, `IdempotentHint`, and `OpenWorldHint`. The comments identify it as the shared source of truth translated by both the coderd-hosted MCP server and CLI MCP server. [codersdk/toolsdk/toolsdk.go:165-183]()

### Dependencies and workspace-agent access

`NewDeps` builds the dependency bundle used by tool handlers. When a Coder SDK client is supplied and no custom agent-connection function is configured, it creates a `workspacesdk` client and uses `DialAgent` as the default connection path. A nil Coder client is permitted for tools that do not require user authentication. [codersdk/toolsdk/toolsdk.go:73-99]()

`openAgentConn` handles workspace-bound operations: it requires an authenticated client, normalizes the workspace input, resolves the workspace and agent, waits for the agent (including startup scripts) to become ready, then dials and wraps the connection. `WithAgentConnFunc` permits overriding how those connections are opened. [codersdk/toolsdk/toolsdk.go:108-155]()

### Chat-specific workspace tools

The chat-specific `create_workspace` tool is implemented separately from the general `toolsdk` catalog. It requires a template ID, serializes creation using an optional mutex, checks whether the chat already has a workspace, and uses an owner authorization context for database lookups. Its documented behavior is idempotent when the chat already has a building or running workspace. [coderd/x/chatd/chattool/createworkspace.go:84-90](), [coderd/x/chatd/chattool/createworkspace.go:110-167]()

`StartWorkspace` similarly serializes with create/stop operations. It loads the chat’s workspace, checks the latest build and job, waits when a build is in progress, and otherwise can issue a start transition. [coderd/x/chatd/chattool/startworkspace.go:41-63](), [coderd/x/chatd/chattool/startworkspace.go:65-101](), [coderd/x/chatd/chattool/startworkspace.go:155-176]()

The catalog names `coder_workspace_execute`, file operations, and process operations, but the provided code excerpt does not show their handler implementations. The specific computer-use tool registration is likewise not present in the provided excerpts; the visible computer-use evidence is the sub-agent system prompt described below. [codersdk/toolsdk/toolsdk.go:49-58](), [coderd/x/chatd/subagent.go:70-84]()

Sources: `codersdk/toolsdk/toolsdk.go:30-71`, `codersdk/toolsdk/toolsdk.go:73-99`, `codersdk/toolsdk/toolsdk.go:108-183`, `codersdk/toolsdk/toolsdk_test.go:90-100`, `codersdk/toolsdk/toolsdk_test.go:199-216`, `coderd/x/chatd/chattool/createworkspace.go:84-167`, `coderd/x/chatd/chattool/startworkspace.go:41-101`, `coderd/x/chatd/chattool/startworkspace.go:155-176`, `coderd/x/chatd/subagent.go:70-84`

---

## MCP client and server registration

### MCP server modes

Coder’s MCP documentation distinguishes a local CLI server using stdio from a remote HTTP server exposed by a deployment. The local mode is intended for local AI tools and IDE integrations; the remote mode uses HTTP and supports OAuth2 authentication. [docs/ai-coder/mcp-server.md:5-19]()

The CLI command tree registers `coder exp mcp` with `configure` and `server` children. The configuration command includes Claude Desktop, Claude Code, and Cursor subcommands. [cli/exp_mcp.go:25-55]()

The provided documentation identifies the remote endpoint as `/api/experimental/mcp/http` and describes it as stateless Streamable HTTP. It also states that the endpoint exposes tools, not MCP resources or prompts. [docs/ai-coder/mcp-server.md:84-90]()

### Chat-side MCP client

`coderdmcp.Server` is the boundary representation used by the chat MCP client. It carries an ID, slug, URL, transport, static headers, per-user authentication choice, optional forwarded Coder headers and signing secret, tool allow/deny lists, and a model-intent flag. The comments specify that org-configured servers and inline servers are converted to this form before entering `mcpclient`; the client does not read database rows directly. [coderd/mcp/mcp.go:120-148]()

The client supports Streamable HTTP and SSE transport values, and distinguishes no per-user credential, OAuth2 user-token authentication, and OIDC user-token authentication. [coderd/mcp/mcp.go:150-171]()

`coderdmcp.ServerFromConfig` converts a `database.MCPServerConfig` into the client representation. The shown implementation copies identifying, URL, forwarding, signing, allow/deny, and intent fields, defaults an empty transport to Streamable HTTP, and returns an error for an unsupported transport. [coderd/mcp/mcp.go:173-195]()

Connection policy includes a 10-second per-server connection/initialization timeout and a 60-second tool-call timeout. `ConnectOutcome` classifies connection attempts as connected, timeout, error, or no tools; `ConnectSummary` records the configuration ID, slug, outcome, duration, tool count, and a redacted, bounded error string. [coderd/mcp/mcp.go:58-105]()

Tool names assembled from a server slug and remote tool name use `__` as the separator. The source notes that remote tool names containing `__` can make the textual name ambiguous, although invocation uses the original remote name. `truncateToolName` caps the assembled name at `aidmcp.MaxToolNameLen`. [coderd/mcp/mcp.go:38-56]()

### MCP connections in a generation step

`turnEnvironment` is the per-generation-step snapshot of chat data, model call, prompt, tools, and compaction inputs. It also holds a cleanup function; `Close` invokes it to release MCP connections and workspace state opened for the step. [coderd/x/chatd/turn_environment.go:43-89]()

During `buildTurnEnvironment`, the server loads prompt messages and effective MCP server configurations concurrently. When inline MCP is enabled, inline servers are loaded as well; internal in-process MCP servers are loaded when the chat uses MCP and such servers are configured. The excerpt shows these loads as inputs to environment preparation, followed by model-call resolution. [coderd/x/chatd/turn_environment.go:140-219]()

`effectiveMCPServerConfigs` starts from the chat’s selected server IDs. Explore sub-agent chats retain that selected configuration set. Other chats additionally load owner-readable Force On configurations, append those not already selected, and fail if loading the forced set fails. [coderd/x/chatd/turn_environment.go:103-138]()

### MCP server registration and client setup

The available code excerpts show the CLI configuration path and the chat-side conversion and loading boundaries, but do not include the implementation of the MCP configuration API handlers. The remote endpoint, OAuth2 prerequisites, and endpoint behavior are documented in the MCP server guide. [cli/exp_mcp.go:25-55](), [docs/ai-coder/mcp-server.md:84-105]()

The CLI’s Claude Desktop configuration command determines the user config directory, reads any existing JSON configuration, writes a `mcpServers.coder` entry pointing to the current executable with `exp mcp server` arguments, and saves the file with restrictive permissions. [cli/exp_mcp.go:57-108]()

Sources: `coderd/mcp/mcp.go:38-105`, `coderd/mcp/mcp.go:120-195`, `coderd/x/chatd/turn_environment.go:43-89`, `coderd/x/chatd/turn_environment.go:103-138`, `coderd/x/chatd/turn_environment.go:140-219`, `cli/exp_mcp.go:25-55`, `cli/exp_mcp.go:57-108`, `docs/ai-coder/mcp-server.md:5-19`, `docs/ai-coder/mcp-server.md:84-105`

---

## Sub-agent spawning and catalogs

### Sub-agent tool and lifecycle concepts

Coder Agents supports sub-agent delegation. The root agent can spawn child agents to work on independent tasks in parallel. Each sub-agent gets its own context window, which keeps individual conversations focused and avoids the quality degradation that occurs as context windows grow large. [coderd/x/chatd/subagent.go:60-106]()

The sub-agent implementation defines argument structures for waiting, messaging, interrupting, and listing agents. Its constants include a default five-minute wait timeout, a 200 ms polling interval, a five-second fallback polling interval, and default and maximum list limits of 10 and 50. [coderd/x/chatd/subagent.go:60-106]()

Sub-agent model selection supports general delegated-child and explore contexts. `personalModelOverrideContextForSubagent` maps those contexts to the corresponding personal model override contexts and reports an error for an unknown context. The model-resolution path reads the owner’s override from the database and handles absent or unsupported overrides with the deployment-default behavior described in the implementation. [coderd/x/chatd/subagent.go:108-135](), [coderd/x/chatd/subagent.go:137-192]()

### Computer-use sub-agent

The computer-use sub-agent system prompt instructs the model to use a `computer` tool to inspect and interact with a desktop, verify actions using returned screenshots, and report the outcome. This is prompt-level behavior visible in the supplied source; the tool implementation and registration are not included in the excerpts. [coderd/x/chatd/subagent.go:70-84]()

### Catalogs and test coverage boundary

The provided file listing identifies `subagent_catalog.go` as an additional source file, but its contents are not included. Accordingly, this page can describe the sub-agent lifecycle types and model-override mapping shown in `subagent.go`, but cannot enumerate the catalog’s exact tool names or claim details about its construction. [coderd/x/chatd/subagent.go:34-47](), [coderd/x/chatd/subagent.go:86-135]()

Sources: `coderd/x/chatd/subagent.go:34-47`, `coderd/x/chatd/subagent.go:60-106`, `coderd/x/chatd/subagent.go:70-84`, `coderd/x/chatd/subagent.go:108-192`

---

## Data flow: chat request to tool execution

**Diagram: Chat generation inputs and tool boundaries**

```mermaid
flowchart TD
  User["User request"]
  Chat["chatd generation step"]
  Environment["buildTurnEnvironment"]
  Prompt["GetChatMessagesForPromptByChatID"]
  Configs["effectiveMCPServerConfigs"]
  ServerConfig["database.MCPServerConfig"]
  ClientServer["coderdmcp.Server"]
  Toolsdk["toolsdk.Tool and HandlerFunc"]
  Workspace["openAgentConn"]
  Agent["workspacesdk.AgentConn"]
  Subagent["subagent.go delegation tools"]

  User --> Chat
  Chat --> Environment
  Environment --> Prompt
  Environment --> Configs
  Configs --> ServerConfig
  ServerConfig --> ClientServer
  Chat --> Toolsdk
  Toolsdk --> Workspace
  Workspace --> Agent
  Chat --> Subagent
```

This mapping associates chat-generation concepts with their implementation names: `buildTurnEnvironment` loads prompt rows and effective MCP configurations; `coderdmcp.ServerFromConfig` converts a database MCP configuration to `coderdmcp.Server`; `toolsdk.Tool` binds tool metadata to a typed handler; and `openAgentConn` opens a workspace-agent session. [coderd/x/chatd/turn_environment.go:140-219](), [coderd/mcp/mcp.go:173-195](), [codersdk/toolsdk/toolsdk.go:157-175](), [codersdk/toolsdk/toolsdk.go:116-155]()

Sources: `coderd/x/chatd/turn_environment.go:140-219`, `coderd/mcp/mcp.go:173-195`, `codersdk/toolsdk/toolsdk.go:116-175`

---

## Data flow: MCP registration to generation environment

**Diagram: MCP configuration conversion and generation-time selection**

```mermaid
flowchart LR
  ConfigRow["database.MCPServerConfig"]
  Convert["coderdmcp.ServerFromConfig"]
  ClientServer["coderdmcp.Server"]
  Selection["chat.MCPServerIDs"]
  Effective["effectiveMCPServerConfigs"]
  Forced["forcedMCPServerConfigsForOwner"]
  Environment["buildTurnEnvironment"]
  Cleanup["turnEnvironment.Close"]

  ConfigRow --> Convert
  Convert --> ClientServer
  Selection --> Effective
  Forced --> Effective
  Effective --> Environment
  ClientServer --> Environment
  Environment --> Cleanup
```

The diagram separates persisted configuration from the client-facing server representation. At generation preparation, selected configurations are combined with the owner-readable forced set except for Explore sub-agent mode; `turnEnvironment.Close` runs the environment cleanup function for MCP connections and workspace state opened during the step. [coderd/mcp/mcp.go:120-148](), [coderd/mcp/mcp.go:173-195](), [coderd/x/chatd/turn_environment.go:85-89](), [coderd/x/chatd/turn_environment.go:103-138]()

Sources: `coderd/mcp/mcp.go:120-148`, `coderd/mcp/mcp.go:173-195`, `coderd/x/chatd/turn_environment.go:85-89`, `coderd/x/chatd/turn_environment.go:103-138`

---

## CLI MCP commands

`RootCmd.mcpCommand` registers the `mcp` command with `configure` and `server` children. `mcpConfigure` adds client-specific configuration commands, including Claude Desktop, Claude Code, and Cursor. [cli/exp_mcp.go:25-55]()

The shown Claude Desktop handler writes a config entry that launches the Coder executable with `exp mcp server`. The Claude Code handler configures a project-specific server entry using the same command arguments and can write system-prompt content to `CLAUDE.md`. [cli/exp_mcp.go:57-108](), [cli/exp_mcp.go:111-175]()

The local server uses stdio according to the MCP server guide. The supplied CLI excerpt shows command registration and client configuration, but not the implementation of the `mcpServer` handler itself. [docs/ai-coder/mcp-server.md:17-27](), [cli/exp_mcp.go:25-55]()

Sources: `cli/exp_mcp.go:25-55`, `cli/exp_mcp.go:57-108`, `cli/exp_mcp.go:111-175`, `docs/ai-coder/mcp-server.md:17-27`

---

## System names mapped to code entities

**Diagram: Natural-language capabilities to implementation symbols**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural language space"]
    WorkspaceOps["Manage workspaces"]
    TemplateOps["Inspect and manage templates"]
    ChatOps["Manage chats and messages"]
    ExternalTools["Use external MCP tools"]
    Desktop["Delegate desktop interaction"]
  end

  subgraph CodeEntitySpace["Code entity space"]
    WorkspaceNames["ToolNameCreateWorkspace<br/>ToolNameWorkspaceExecute<br/>ToolNameWorkspaceEditFiles"]
    TemplateNames["ToolNameListTemplates<br/>ToolNameGetTemplate<br/>ToolNameCreateTemplateVersion"]
    ChatNames["ToolNameCreateChat<br/>ToolNameSendChatMessage<br/>ToolNameAwaitChat"]
    MCPTypes["coderdmcp.Server<br/>coderdmcp.ServerFromConfig<br/>buildTurnEnvironment"]
    Delegate["computerUseSubagentSystemPrompt<br/>interruptAgentArgs<br/>waitAgentArgs"]
  end

  WorkspaceOps --> WorkspaceNames
  TemplateOps --> TemplateNames
  ChatOps --> ChatNames
  ExternalTools --> MCPTypes
  Desktop --> Delegate
```

The tool-name constants are defined in `codersdk/toolsdk`; MCP configuration conversion and generation-time loading are in `coderd/mcp/mcp.go` and `turn_environment.go`; the visible computer-use prompt and sub-agent argument types are in `subagent.go`. [codersdk/toolsdk/toolsdk.go:32-70](), [coderd/mcp/mcp.go:120-195](), [coderd/x/chatd/turn_environment.go:103-138](), [coderd/x/chatd/subagent.go:70-106]()

Sources: `codersdk/toolsdk/toolsdk.go:32-70`, `coderd/mcp/mcp.go:120-195`, `coderd/x/chatd/turn_environment.go:103-138`, `coderd/x/chatd/subagent.go:70-106`

---

## Summary

`toolsdk` defines typed tool metadata, handlers, MCP annotations, and dependency setup; workspace-bound operations can obtain an agent connection through `openAgentConn`. [codersdk/toolsdk/toolsdk.go:73-99](), [codersdk/toolsdk/toolsdk.go:108-183]()

The chat generation environment loads the chat’s effective MCP configurations alongside prompt inputs, converts persisted configuration into `coderdmcp.Server` values at the client boundary, and provides cleanup for step-scoped connections and workspace state. [coderd/x/chatd/turn_environment.go:43-89](), [coderd/x/chatd/turn_environment.go:103-219](), [coderd/mcp/mcp.go:120-195]()

Sub-agent code defines delegation-related arguments, model override mapping, wait limits, and the computer-use prompt. The supplied excerpts do not include the full sub-agent catalog or the MCP registration API handler implementations. [coderd/x/chatd/subagent.go:60-135](), [coderd/x/chatd/subagent.go:70-84]()

Sources: `codersdk/toolsdk/toolsdk.go:73-183`, `coderd/x/chatd/turn_environment.go:43-219`, `coderd/mcp/mcp.go:120-195`, `coderd/x/chatd/subagent.go:60-135`

---

# Page: AI Gateway (aibridge)

# AI Gateway (aibridge)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aibridge/bridge.go](aibridge/bridge.go)
- [aibridge/bridge_internal_test.go](aibridge/bridge_internal_test.go)
- [aibridge/bridge_test.go](aibridge/bridge_test.go)
- [aibridge/config/config.go](aibridge/config/config.go)
- [aibridge/inflight.go](aibridge/inflight.go)
- [aibridge/inflight_internal_test.go](aibridge/inflight_internal_test.go)
- [aibridge/intercept/keyfailover_test.go](aibridge/intercept/keyfailover_test.go)
- [aibridge/intercept/openai_errors.go](aibridge/intercept/openai_errors.go)
- [aibridge/intercept/openai_errors_test.go](aibridge/intercept/openai_errors_test.go)
- [aibridge/internal/integrationtest/agent_firewall_internal_test.go](aibridge/internal/integrationtest/agent_firewall_internal_test.go)
- [aibridge/internal/integrationtest/keypool_failover_internal_test.go](aibridge/internal/integrationtest/keypool_failover_internal_test.go)
- [aibridge/internal/testutil/mockprovider.go](aibridge/internal/testutil/mockprovider.go)
- [aibridge/passthrough.go](aibridge/passthrough.go)
- [aibridge/passthrough_internal_test.go](aibridge/passthrough_internal_test.go)
- [aibridge/provider/anthropic.go](aibridge/provider/anthropic.go)
- [aibridge/provider/anthropic_internal_test.go](aibridge/provider/anthropic_internal_test.go)
- [aibridge/provider/copilot.go](aibridge/provider/copilot.go)
- [aibridge/provider/copilot_internal_test.go](aibridge/provider/copilot_internal_test.go)
- [aibridge/provider/disabled.go](aibridge/provider/disabled.go)
- [aibridge/provider/openai.go](aibridge/provider/openai.go)
- [aibridge/provider/openai_internal_test.go](aibridge/provider/openai_internal_test.go)
- [aibridge/provider/provider.go](aibridge/provider/provider.go)
- [aibridge/recorder/async_recorder.go](aibridge/recorder/async_recorder.go)
- [aibridge/routing/limits.go](aibridge/routing/limits.go)
- [aibridge/routing/routes.go](aibridge/routing/routes.go)
- [coderd/aibridged/export_test.go](coderd/aibridged/export_test.go)
- [coderd/aibridged/pool.go](coderd/aibridged/pool.go)
- [coderd/aibridged/pool_drain_test.go](coderd/aibridged/pool_drain_test.go)
- [coderd/aibridged/pool_test.go](coderd/aibridged/pool_test.go)
- [coderd/x/chatd/chattool/skill.go](coderd/x/chatd/chattool/skill.go)
- [coderd/x/chatd/chattool/skill_test.go](coderd/x/chatd/chattool/skill_test.go)
- [docs/admin/integrations/nix.md](docs/admin/integrations/nix.md)
- [docs/ai-coder/agent-relay/claude-code.md](docs/ai-coder/agent-relay/claude-code.md)
- [docs/ai-coder/agent-relay/cursor.md](docs/ai-coder/agent-relay/cursor.md)
- [docs/ai-coder/agent-relay/index.md](docs/ai-coder/agent-relay/index.md)
- [docs/ai-coder/agents/acp-subagents.md](docs/ai-coder/agents/acp-subagents.md)
- [docs/ai-coder/agents/bring-your-own-mcp-servers.md](docs/ai-coder/agents/bring-your-own-mcp-servers.md)
- [docs/ai-coder/agents/extending-agents.md](docs/ai-coder/agents/extending-agents.md)
- [docs/ai-coder/agents/projects.md](docs/ai-coder/agents/projects.md)
- [docs/ai-coder/ai-governance.md](docs/ai-coder/ai-governance.md)
- [docs/ai-coder/best-practices.md](docs/ai-coder/best-practices.md)
- [docs/ai-coder/index.md](docs/ai-coder/index.md)
- [docs/images/guides/ai-agents/acp-context-popup.png](docs/images/guides/ai-agents/acp-context-popup.png)
- [docs/images/guides/ai-agents/acp-delegation.png](docs/images/guides/ai-agents/acp-delegation.png)
- [docs/images/guides/ai-agents/agent-relay-stack.png](docs/images/guides/ai-agents/agent-relay-stack.png)
- [docs/images/guides/ai-agents/agent-relay-workflow.png](docs/images/guides/ai-agents/agent-relay-workflow.png)
- [docs/manifest/ai-coder/agents.yml](docs/manifest/ai-coder/agents.yml)
- [docs/reference/glossary.md](docs/reference/glossary.md)

</details>



## Purpose and scope

The **AI Gateway**, known in the codebase as `aibridge`, provides a governed path for AI client requests to reach configured providers. It supports embedded operation in `coderd` and an optional standalone deployment; this parent page summarizes how interception, deployment, provider configuration, and usage governance fit together. [docs/ai-coder/ai-governance.md:11]()

For implementation and operational details, see [Interception Pipeline](#6.1), [aibridged Service and Deployment](#6.2), and [Providers, Pricing and Spend](#6.3).

Sources: [docs/ai-coder/ai-governance.md:11]()

## 6.1 Interception Pipeline

The gateway accepts requests in OpenAI-compatible formats, including Chat Completions and Responses, and the Anthropic Messages format. Provider adapters create interceptors for supported routes; the Anthropic adapter, for example, selects a streaming or blocking Messages interceptor based on the request. [aibridge/provider/anthropic.go:147-190]()

Interceptors mediate upstream calls and can record prompts, token usage, and tool invocations. They also support centralized provider credentials and BYOK flows; key-pool failover is one part of centralized credential handling. [aibridge/provider/anthropic.go:193-203]()

**Diagram: Client request to provider interception**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Client["AI client"]
    Endpoint["Coder AI Gateway endpoint"]
    Upstream["Configured AI provider"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    ProviderI["provider.Provider interface"]
    AnthropicP["provider.Anthropic"]
    CreateInterceptorM["Anthropic.CreateInterceptor()"]
    StreamingI["messages.NewStreamingInterceptor()"]
    BlockingI["messages.NewBlockingInterceptor()"]
    RecorderI["recorder.Recorder interface"]
    KeyPoolS["keypool.Pool"]
  end

  Client --> Endpoint
  Endpoint --> AnthropicP
  AnthropicP -- "implements" --> ProviderI
  AnthropicP --> CreateInterceptorM
  CreateInterceptorM -- "if stream" --> StreamingI
  CreateInterceptorM -- "if not stream" --> BlockingI
  StreamingI --> Upstream
  BlockingI --> Upstream
  StreamingI --> RecorderI
  BlockingI --> RecorderI
  StreamingI --> KeyPoolS
  BlockingI --> KeyPoolS
```

Sources: [aibridge/provider/anthropic.go:28-37](), [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/anthropic.go:193-203](), [aibridge/provider/provider.go:70-129]()

For details, see [Interception Pipeline](#6.1).

Sources: [aibridge/provider/anthropic.go:147-203]()

## 6.2 aibridged Service and Deployment

By default, the gateway runs inside `coderd` and brokers requests to configured providers. A standalone gateway is an alternative when AI traffic needs dedicated compute, independent scaling, or a separate network endpoint. Both embedded and standalone instances fetch provider configuration from Coder. [docs/ai-coder/ai-governance.md:11]()

The `aibridge.RequestBridge` is the core HTTP handler for the AI Gateway. It is responsible for masquerading as AI providers' APIs, intercepting requests and responses to provide a centralized governance layer. [aibridge/bridge.go:34-37]() It uses an `InflightGate` to manage concurrent requests and graceful shutdown. [aibridge/bridge.go:51-52](), [aibridge/inflight.go:19-20]()

The `coderd/aibridged` package manages a pool of `aibridge.RequestBridge` instances, caching them by session key and initiator ID. [coderd/aibridged/pool.go:38-40]() This pool allows for efficient reuse of gateway instances and supports dynamic updates to provider configurations via `ReplaceProviders`. [coderd/aibridged/pool.go:45-46]()

Client tools can connect by configuring an API base URL, or through an AI Gateway Proxy when a tool does not support base URL configuration. The standalone endpoint uses a different path prefix from the `coderd` endpoint. [docs/reference/glossary.md:52-57]()

**Diagram: Deployment choices and client routing**

```mermaid
flowchart LR
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Tool["AI coding tool"]
    Embedded["Embedded gateway"]
    Standalone["Standalone gateway"]
    ControlPlane["Coder control plane"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CoderdProcess["coderd process"]
    AIGatewayRoute["/api/v2/ai-gateway"]
    AibridgeproxydProcess["aibridgeproxyd process"]
    ProviderConfigAPI["AI Provider Configuration API"]
    RequestBridgeS["aibridge.RequestBridge struct"]
    CachedBridgePoolS["aibridged.CachedBridgePool struct"]
  end

  Tool -- "HTTP request" --> AIGatewayRoute
  AIGatewayRoute --> CoderdProcess
  CoderdProcess --> CachedBridgePoolS
  CachedBridgePoolS --> RequestBridgeS
  Tool -- "HTTP request (proxy)" --> AibridgeproxydProcess
  AibridgeproxydProcess --> CoderdProcess
  CoderdProcess --> ProviderConfigAPI
  AibridgeproxydProcess --> ProviderConfigAPI
```

Sources: [docs/ai-coder/ai-governance.md:11](), [docs/reference/glossary.md:52-57](), [aibridge/bridge.go:34-37](), [aibridge/bridge.go:51-52](), [aibridge/inflight.go:19-20](), [coderd/aibridged/pool.go:38-40](), [coderd/aibridged/pool.go:45-46]()

For details, see [aibridged Service and Deployment](#6.2).

Sources: [docs/ai-coder/ai-governance.md:11](), [docs/reference/glossary.md:52-57]()

## 6.3 Providers, Pricing and Spend

Administrators manage deployment-scoped providers through the dashboard or AI Providers API. Supported provider types map to either the OpenAI API format or the Anthropic API format; provider configuration changes take effect without restarting `coderd`.

The `provider.Provider` interface defines the contract for AI providers, including methods for `Type()`, `Name()`, `BaseURL()`, `BridgedRoutes()`, `PassthroughRoutes()`, and `CreateInterceptor()`. [aibridge/provider/provider.go:70-129]() Implementations like `provider.OpenAI`, `provider.Anthropic`, and `provider.Copilot` handle specific API interactions and credential resolution. [aibridge/provider/openai.go:38-60](), [aibridge/provider/anthropic.go:31-35](), [aibridge/provider/copilot.go:41-65]()

The gateway records prompts, token usage, tool invocations, and model reasoning for monitoring and auditing. Its metrics include interception counts, prompt and token totals, and key-pool state; provider pricing and spend reporting are covered in the child page. [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58]()

| Area | Overview |
|---|---|
| Provider management | Deployment-scoped configuration through the dashboard or API. |
| API formats | OpenAI-compatible Chat Completions and Responses, and Anthropic Messages. |
| Usage records | Prompts, token usage, tool invocations, and model reasoning. [docs/ai-coder/ai-governance.md:37-40]() |
| Monitoring | Metrics for interceptions, prompts, tokens, providers, and key pools. [docs/ai-coder/ai-governance.md:55-58]() |
| Spend and budgets | See the child page for pricing, budgets, and spend-reporting details. |

Sources: [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58](), [aibridge/provider/provider.go:70-129](), [aibridge/provider/openai.go:38-60](), [aibridge/provider/anthropic.go:31-35](), [aibridge/provider/copilot.go:41-65]()

For details, see [Providers, Pricing and Spend](#6.3).

Sources: [docs/ai-coder/ai-governance.md:37-40](), [docs/ai-coder/ai-governance.md:55-58]()

## Links to Child Pages for Detailed Technical Information

- [Interception Pipeline](#6.1) — `aibridge` routing, provider adapters, interceptors, recording, and key pools.
- [aibridged Service and Deployment](#6.2) — embedded and standalone deployment, service operation, and gateway keys.
- [Providers, Pricing and Spend](#6.3) — provider APIs, pricing, budgets, and usage and spend reporting.

Sources: [docs/ai-coder/ai-governance.md:11]()

---

# Page: Interception Pipeline

# Interception Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aibridge/bridge.go](aibridge/bridge.go)
- [aibridge/bridge_internal_test.go](aibridge/bridge_internal_test.go)
- [aibridge/bridge_test.go](aibridge/bridge_test.go)
- [aibridge/config/config.go](aibridge/config/config.go)
- [aibridge/inflight.go](aibridge/inflight.go)
- [aibridge/inflight_internal_test.go](aibridge/inflight_internal_test.go)
- [aibridge/intercept/chatcompletions/base.go](aibridge/intercept/chatcompletions/base.go)
- [aibridge/intercept/chatcompletions/base_internal_test.go](aibridge/intercept/chatcompletions/base_internal_test.go)
- [aibridge/intercept/chatcompletions/blocking.go](aibridge/intercept/chatcompletions/blocking.go)
- [aibridge/intercept/chatcompletions/streaming.go](aibridge/intercept/chatcompletions/streaming.go)
- [aibridge/intercept/chatcompletions/streaming_internal_test.go](aibridge/intercept/chatcompletions/streaming_internal_test.go)
- [aibridge/intercept/keyfailover_test.go](aibridge/intercept/keyfailover_test.go)
- [aibridge/intercept/messages/base.go](aibridge/intercept/messages/base.go)
- [aibridge/intercept/messages/base_internal_test.go](aibridge/intercept/messages/base_internal_test.go)
- [aibridge/intercept/messages/blocking.go](aibridge/intercept/messages/blocking.go)
- [aibridge/intercept/messages/streaming.go](aibridge/intercept/messages/streaming.go)
- [aibridge/intercept/openai_errors.go](aibridge/intercept/openai_errors.go)
- [aibridge/intercept/openai_errors_test.go](aibridge/intercept/openai_errors_test.go)
- [aibridge/intercept/responses/base.go](aibridge/intercept/responses/base.go)
- [aibridge/intercept/responses/base_internal_test.go](aibridge/intercept/responses/base_internal_test.go)
- [aibridge/intercept/responses/blocking.go](aibridge/intercept/responses/blocking.go)
- [aibridge/intercept/responses/streaming.go](aibridge/intercept/responses/streaming.go)
- [aibridge/internal/integrationtest/agent_firewall_internal_test.go](aibridge/internal/integrationtest/agent_firewall_internal_test.go)
- [aibridge/internal/integrationtest/bridge_internal_test.go](aibridge/internal/integrationtest/bridge_internal_test.go)
- [aibridge/internal/integrationtest/keypool_failover_internal_test.go](aibridge/internal/integrationtest/keypool_failover_internal_test.go)
- [aibridge/internal/integrationtest/responses_internal_test.go](aibridge/internal/integrationtest/responses_internal_test.go)
- [aibridge/internal/testutil/mockprovider.go](aibridge/internal/testutil/mockprovider.go)
- [aibridge/passthrough.go](aibridge/passthrough.go)
- [aibridge/passthrough_internal_test.go](aibridge/passthrough_internal_test.go)
- [aibridge/provider/anthropic.go](aibridge/provider/anthropic.go)
- [aibridge/provider/anthropic_internal_test.go](aibridge/provider/anthropic_internal_test.go)
- [aibridge/provider/bedrock.go](aibridge/provider/bedrock.go)
- [aibridge/provider/bedrock_internal_test.go](aibridge/provider/bedrock_internal_test.go)
- [aibridge/provider/bedrock_provider.go](aibridge/provider/bedrock_provider.go)
- [aibridge/provider/copilot.go](aibridge/provider/copilot.go)
- [aibridge/provider/copilot_internal_test.go](aibridge/provider/copilot_internal_test.go)
- [aibridge/provider/disabled.go](aibridge/provider/disabled.go)
- [aibridge/provider/openai.go](aibridge/provider/openai.go)
- [aibridge/provider/openai_internal_test.go](aibridge/provider/openai_internal_test.go)
- [aibridge/provider/provider.go](aibridge/provider/provider.go)
- [aibridge/recorder/async_recorder.go](aibridge/recorder/async_recorder.go)
- [aibridge/recorder/types.go](aibridge/recorder/types.go)
- [aibridge/routing/limits.go](aibridge/routing/limits.go)
- [aibridge/routing/routes.go](aibridge/routing/routes.go)
- [coderd/aibridged/export_test.go](coderd/aibridged/export_test.go)
- [coderd/aibridged/pool.go](coderd/aibridged/pool.go)
- [coderd/aibridged/pool_drain_test.go](coderd/aibridged/pool_drain_test.go)
- [coderd/aibridged/pool_test.go](coderd/aibridged/pool_test.go)

</details>



## Purpose and Scope

This page describes the `aibridge` request-interception path: provider adapters select an interceptor for a supported API route; the interceptor prepares and forwards the request, relays the response, and records usage. It covers OpenAI Chat Completions, OpenAI Responses, and Anthropic Messages, including streaming and blocking modes, credential handling, keypool failover, and MCP tool calls. [aibridge/provider/anthropic.go:130-190](), [aibridge/provider/copilot.go:85-90](), [aibridge/intercept/chatcompletions/base.go:35-55](), [aibridge/intercept/messages/base.go:123-148](), [aibridge/intercept/responses/base.go:46-65]()

Sources: [aibridge/provider/anthropic.go:130-190](), [aibridge/provider/copilot.go:85-90](), [aibridge/intercept/chatcompletions/base.go:35-55](), [aibridge/intercept/messages/base.go:123-148](), [aibridge/intercept/responses/base.go:46-65]()

---

## 1. Architecture Overview

### 1.1 The RequestBridge: Entry Point and Router

The bridge is the HTTP-facing entry point for provider routes. The provider mux separates bridged routes, which create and run an interceptor, from passthrough routes, which are forwarded without the API-specific interception described here. The bridge also wires common dependencies such as recording and MCP proxying. [aibridge/bridge.go:34-130](), [aibridge/bridge.go:143-192]()

A provider adapter implements the provider-facing routing and interception decisions. For example, Anthropic exposes `/v1/messages` as a bridged route and declares additional passthrough routes; Copilot exposes chat completions, Responses, and Messages routes. [aibridge/provider/anthropic.go:130-145](), [aibridge/provider/copilot.go:28-35](), [aibridge/provider/copilot.go:85-98]()

**Diagram: HTTP routing from bridge to provider interceptor**

```mermaid
flowchart TD
  Client["HTTP client"]
  Bridge["aibridge.RequestBridge"]
  Mux["routing.ProviderMux"]
  Adapter["provider.Provider adapter"]
  Create["CreateInterceptor"]
  Interceptor["intercept.Interceptor"]
  Pass["Passthrough route"]
  Upstream["Provider upstream"]
  Recorder["recorder.Recorder"]
  MCP["mcp.ServerProxier"]

  Client --> Bridge
  Bridge --> Mux
  Mux -->|"bridged route"| Adapter
  Adapter --> Create
  Create --> Interceptor
  Interceptor --> Upstream
  Interceptor --> Recorder
  Interceptor --> MCP
  Mux -->|"passthrough route"| Pass
  Pass --> Upstream
```

Sources: [aibridge/bridge.go:34-130](), [aibridge/bridge.go:143-192](), [aibridge/provider/anthropic.go:130-190](), [aibridge/provider/copilot.go:85-98]()

### 1.2 Provider Adapters

Provider adapters map a provider’s route prefix and route paths to the appropriate request parser and interceptor constructor. `Anthropic.CreateInterceptor` accepts the Messages route, reads and parses its body, resolves a credential, and chooses a streaming or blocking Messages interceptor based on the request payload. [aibridge/provider/anthropic.go:147-190]()

`Copilot.CreateInterceptor` resolves a per-request bearer credential, then switches among `/chat/completions`, `/responses`, and `/v1/messages`. It uses the OpenAI-compatible Chat Completions and Responses interceptors for their respective APIs and the Messages interceptors for the Anthropic-style route. Each branch selects streaming or blocking mode from the parsed request. [aibridge/provider/copilot.go:132-207]()

| Adapter behavior | Example implementation |
|---|---|
| Route prefix and bridged routes | `Anthropic.RoutePrefix`, `Anthropic.BridgedRoutes` [aibridge/provider/anthropic.go:130-136]() |
| Passthrough routes | `Anthropic.PassthroughRoutes` [aibridge/provider/anthropic.go:138-145]() |
| Messages parsing and mode selection | `Anthropic.CreateInterceptor` [aibridge/provider/anthropic.go:147-190]() |
| Multiple API route selection | `Copilot.CreateInterceptor` [aibridge/provider/copilot.go:132-207]() |
| BYOK-only behavior and no key pool | `Copilot.KeyPool`, `Copilot.KeyFailoverConfig` [aibridge/provider/copilot.go:100-113]() |

Sources: [aibridge/provider/anthropic.go:130-190](), [aibridge/provider/copilot.go:85-113](), [aibridge/provider/copilot.go:132-207]()

---

## 2. Interceptor Types

Interceptors implement the request-processing behavior for a particular API shape and response mode. The supplied implementation includes blocking and streaming types for Chat Completions and Messages; the Responses interceptor base holds the shared state used by its mode-specific implementations. [aibridge/intercept/chatcompletions/blocking.go:31-90](), [aibridge/intercept/chatcompletions/streaming.go:34-93](), [aibridge/intercept/messages/blocking.go:30-67](), [aibridge/intercept/messages/streaming.go:35-91](), [aibridge/intercept/responses/base.go:46-65]()

| API shape | Blocking type | Streaming type | Shared base |
|---|---|---|---|
| Chat Completions | `chatcompletions.BlockingInterception` [aibridge/intercept/chatcompletions/blocking.go:31-90]() | `chatcompletions.StreamingInterception` [aibridge/intercept/chatcompletions/streaming.go:34-93]() | `chatcompletions.interceptionBase` [aibridge/intercept/chatcompletions/base.go:35-55]() |
| Messages | `messages.BlockingInterception` [aibridge/intercept/messages/blocking.go:30-67]() | `messages.StreamingInterception` [aibridge/intercept/messages/streaming.go:35-91]() | `messages.interceptionBase` [aibridge/intercept/messages/base.go:123-148]() |
| Responses | `responses.BlockingInterception` (mode-specific implementation) | `responses.StreamingInterception` (mode-specific implementation) | `responses.responsesInterceptionBase` [aibridge/intercept/responses/base.go:46-65]() |

The shared bases carry interception identity, parsed request state, configuration, credential, original client headers, logger and tracer, recorder, and MCP proxy. The Messages base additionally carries optional Bedrock runtime state and whether the request uses the small/fast model. [aibridge/intercept/chatcompletions/base.go:35-55](), [aibridge/intercept/messages/base.go:123-148](), [aibridge/intercept/responses/base.go:46-65]()

`Setup` injects the logger, recorder, and MCP proxy into the shared base. Each API base exposes the interception ID and credential; trace attributes include request path, interception ID, initiator, provider, model, and whether the request is streaming. [aibridge/intercept/chatcompletions/base.go:121-157](), [aibridge/intercept/messages/base.go:150-163](), [aibridge/intercept/responses/base.go:146-177]()

Sources: [aibridge/intercept/chatcompletions/base.go:35-55](), [aibridge/intercept/chatcompletions/base.go:121-157](), [aibridge/intercept/chatcompletions/blocking.go:31-90](), [aibridge/intercept/chatcompletions/streaming.go:34-93](), [aibridge/intercept/messages/base.go:123-163](), [aibridge/intercept/messages/blocking.go:30-67](), [aibridge/intercept/messages/streaming.go:35-91](), [aibridge/intercept/responses/base.go:46-65](), [aibridge/intercept/responses/base.go:146-177]()

---

## 3. Data Flow in Interception

### 3.1 Request Processing Flow

1.  **Route selection:** the adapter recognizes a bridged API path and parses the request payload. Anthropic parses Messages requests; Copilot selects a parser and interceptor by route. [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/copilot.go:132-207]()
2.  **Credential resolution:** the adapter resolves a credential before constructing the interceptor. Anthropic’s implementation documents BYOK headers and centralized keypool credentials; Copilot extracts the per-user bearer token and has no key pool. [aibridge/provider/anthropic.go:193-203](), [aibridge/provider/copilot.go:100-113](), [aibridge/provider/copilot.go:209-214]()
3.  **Interceptor setup:** the bridge supplies shared runtime dependencies through `Setup`; the interceptor records its identity, model, and streaming mode in trace attributes. [aibridge/intercept/chatcompletions/base.go:129-157](), [aibridge/intercept/messages/base.go:150-163]()
4.  **Request preparation:** interceptors may inject MCP tools and extract the most recent user prompt. Chat Completions disables parallel tool calls when injectable tools are present. [aibridge/intercept/chatcompletions/base.go:174-192](), [aibridge/intercept/chatcompletions/blocking.go:107-112](), [aibridge/intercept/messages/streaming.go:113-122]()
5.  **Upstream client configuration:** the API-specific base configures the SDK service, provider base URL, and request middleware. Client headers are sanitized and rebuilt with provider authentication; optional API-dump middleware can be installed. [aibridge/intercept/chatcompletions/base.go:57-118](), [aibridge/intercept/responses/base.go:82-144]()
6.  **Response handling:** blocking interceptors await a completed response; streaming interceptors send events while processing upstream output. [aibridge/intercept/chatcompletions/blocking.go:90-105](), [aibridge/intercept/chatcompletions/streaming.go:105-140](), [aibridge/intercept/messages/blocking.go:67-98](), [aibridge/intercept/messages/streaming.go:91-145]()
7.  **Tool loop:** when an upstream response requests a tool managed by `mcp.ServerProxier`, the interceptor invokes it, records the call, appends its result to the next request, and continues the interaction. [aibridge/intercept/chatcompletions/blocking.go:151-207](), [aibridge/intercept/messages/blocking.go:167-215](), [aibridge/intercept/chatcompletions/streaming.go:93-104](), [aibridge/intercept/messages/streaming.go:82-90]()
8.  **Usage recording:** prompt, token, and tool records are associated with the interception and upstream message or response IDs. [aibridge/intercept/chatcompletions/blocking.go:136-167](), [aibridge/intercept/messages/blocking.go:143-189](), [aibridge/intercept/messages/base.go:165-188]()

Sources: [aibridge/provider/anthropic.go:147-203](), [aibridge/provider/copilot.go:100-113](), [aibridge/provider/copilot.go:132-214](), [aibridge/intercept/chatcompletions/base.go:57-118](), [aibridge/intercept/chatcompletions/base.go:129-192](), [aibridge/intercept/chatcompletions/blocking.go:90-207](), [aibridge/intercept/chatcompletions/streaming.go:93-140](), [aibridge/intercept/messages/base.go:150-188](), [aibridge/intercept/messages/blocking.go:67-215](), [aibridge/intercept/messages/streaming.go:82-145](), [aibridge/intercept/responses/base.go:82-144]()

### 3.2 Token Pooling and Failover

A credential may represent a centralized pool or a BYOK credential. The streaming Chat Completions and Messages implementations detect centralized-pool credentials, obtain a key through `NextKey`, and defer recording the total key-attempt count. On pool exhaustion, they translate the keypool error for the client; a streaming response can carry the error as an event when streaming has already begun. [aibridge/intercept/chatcompletions/streaming.go:156-190](), [aibridge/intercept/messages/streaming.go:149-186]()

The blocking Messages implementation similarly accounts for attempts and distinguishes keypool exhaustion from other upstream errors. Its upstream request is rebuilt for each loop iteration so the body reflects tool results appended during agentic continuation. [aibridge/intercept/messages/blocking.go:100-140]()

Copilot is an explicit exception: it is always BYOK, returns no `keypool.Pool`, and supplies an empty failover configuration. [aibridge/provider/copilot.go:41-47](), [aibridge/provider/copilot.go:100-113]()

**Diagram: credentials, key attempts, and upstream calls**

```mermaid
sequenceDiagram
  participant Client as "HTTP client"
  participant Adapter as "provider adapter"
  participant Interceptor as "StreamingInterception or BlockingInterception"
  participant Credential as "credential.Credential"
  participant Pool as "keypool.Pool"
  participant Upstream as "Provider upstream"
  participant Recorder as "recorder.Recorder"

  Client->>Adapter: "API request"
  Adapter->>Credential: "ResolveCredential"
  Adapter->>Interceptor: "Create mode-specific interceptor"
  Interceptor->>Credential: "AsCentralizedPool"
  alt "Centralized pool credential"
    Interceptor->>Pool: "NextKey"
    Pool-->>Interceptor: "key or keypool.Error"
  else "BYOK credential"
    Interceptor->>Upstream: "Call with BYOK authentication"
  end
  Interceptor->>Upstream: "Send request"
  Upstream-->>Interceptor: "Response or stream"
  Interceptor->>Recorder: "Record usage and attempts"
  Interceptor-->>Client: "Response or stream events"
```

Sources: [aibridge/provider/anthropic.go:193-203](), [aibridge/provider/copilot.go:100-113](), [aibridge/intercept/chatcompletions/streaming.go:156-190](), [aibridge/intercept/messages/blocking.go:100-140](), [aibridge/intercept/messages/streaming.go:149-186]()

---

## 4. Streaming vs Blocking Interceptors

### 4.1 Streaming Interceptors

Streaming interceptors relay partial output through an event stream while continuing to process upstream events. The Messages implementation uses an event stream and documents the Anthropic event sequence: `message_start`, content block events, `message_delta`, and `message_stop`. [aibridge/intercept/messages/streaming.go:72-90](), [aibridge/intercept/messages/streaming.go:124-140]()

Chat Completions includes usage in the stream request, starts the event sender, and constrains the response to one choice to keep stream processing manageable. Both Chat Completions and Messages can loop for managed tool invocations and key failover; they accumulate key attempts for the interception. [aibridge/intercept/chatcompletions/streaming.go:105-163](), [aibridge/intercept/messages/streaming.go:149-186]()

### 4.2 Blocking Interceptors

Blocking interceptors wait for a complete upstream response before returning it. The Chat Completions implementation records prompt and token usage, identifies tool calls, and invokes managed tools before deciding whether another upstream request is needed. [aibridge/intercept/chatcompletions/blocking.go:90-173]()

The Messages implementation records prompt and token usage, accumulates usage across tool continuations, captures model thoughts, and processes tool-use blocks before completing the request. [aibridge/intercept/messages/blocking.go:67-98](), [aibridge/intercept/messages/blocking.go:143-215]()

**Diagram: mode-specific processing paths**

```mermaid
flowchart TD
  Request["Parsed API request"]
  Select["Select streaming or blocking"]
  Stream["StreamingInterception"]
  Block["BlockingInterception"]
  Event["eventstream.EventStream"]
  Wait["Wait for complete upstream response"]
  Tool["Check and invoke managed tools"]
  Record["Record prompt, token, and tool usage"]
  ReplyStream["Relay stream events"]
  ReplyBlock["Return completed response"]

  Request --> Select
  Select --> Stream
  Select --> Block
  Stream --> Event
  Event --> Tool
  Tool -->|"continuation or completion"| ReplyStream
  Block --> Wait
  Wait --> Tool
  Tool -->|"continuation or completion"| Record
  Record --> ReplyBlock
  ReplyStream --> Record
```

Sources: [aibridge/intercept/chatcompletions/blocking.go:90-173](), [aibridge/intercept/chatcompletions/streaming.go:105-163](), [aibridge/intercept/messages/blocking.go:67-98](), [aibridge/intercept/messages/blocking.go:143-215](), [aibridge/intercept/messages/streaming.go:72-90](), [aibridge/intercept/messages/streaming.go:124-186]()

---

## 5. Recording Token Usage, Prompts, Tools, and Thoughts

The interceptor bases hold a `recorder.Recorder`, populated by `Setup`. The Messages base’s `recordTokenUsage` constructs a `TokenUsageRecord` associated with the interception ID and message ID. It includes service-tier metadata when present and captures additional token categories such as web-search requests and ephemeral cache input tokens. [aibridge/intercept/messages/base.go:146-148](), [aibridge/intercept/messages/base.go:165-188]()

Blocking Chat Completions records the extracted prompt once, token usage for responses, and tool usage records. A tool record distinguishes client-provided tools from tools invoked through the MCP proxy and can include invocation errors. [aibridge/intercept/chatcompletions/blocking.go:136-167](), [aibridge/intercept/chatcompletions/blocking.go:195-207]()

Blocking Messages records prompt and token usage, captures model thoughts, and distinguishes tools handled by the client from managed tools. Integration tests exercise streaming and non-streaming Messages requests and verify prompt, token, and tool records. [aibridge/intercept/messages/blocking.go:143-189](), [aibridge/internal/integrationtest/bridge_internal_test.go:54-56](), [aibridge/internal/integrationtest/bridge_internal_test.go:119-145]()

Responses integration tests likewise verify blocking response records, including prompt text, tool-call fields, token counts, cached tokens, reasoning tokens, and service-tier metadata. [aibridge/internal/integrationtest/responses_internal_test.go:37-52](), [aibridge/internal/integrationtest/responses_internal_test.go:55-97](), [aibridge/internal/integrationtest/responses_internal_test.go:100-143]()

Sources: [aibridge/intercept/messages/base.go:146-188](), [aibridge/intercept/chatcompletions/blocking.go:136-167](), [aibridge/intercept/chatcompletions/blocking.go:195-207](), [aibridge/intercept/messages/blocking.go:143-189](), [aibridge/internal/integrationtest/bridge_internal_test.go:54-56](), [aibridge/internal/integrationtest/bridge_internal_test.go:119-145](), [aibridge/internal/integrationtest/responses_internal_test.go:37-52](), [aibridge/internal/integrationtest/responses_internal_test.go:55-97](), [aibridge/internal/integrationtest/responses_internal_test.go:100-143]()

---

## 6. The Keypool: Centralized API Key Management

Interceptors work with credentials through `credential.Credential`. When that credential is a centralized pool, streaming interceptors obtain keys through the pool-backed credential and record the accumulated number of attempts when the interception completes. [aibridge/intercept/chatcompletions/streaming.go:156-176](), [aibridge/intercept/messages/streaming.go:149-177]()

A pool-exhaustion error is mapped to a client-facing error. In streaming mode, the interceptor checks whether events have already started before choosing how to relay the error. Blocking Messages handles keypool errors separately from ordinary API errors. [aibridge/intercept/chatcompletions/streaming.go:174-190](), [aibridge/intercept/messages/streaming.go:175-186](), [aibridge/intercept/messages/blocking.go:117-140]()

Copilot does not use this mechanism: its adapter is always BYOK and returns a nil key pool. [aibridge/provider/copilot.go:41-47](), [aibridge/provider/copilot.go:100-113]()

Sources: [aibridge/intercept/chatcompletions/streaming.go:156-190](), [aibridge/intercept/messages/streaming.go:149-186](), [aibridge/intercept/messages/blocking.go:100-140](), [aibridge/provider/copilot.go:41-47](), [aibridge/provider/copilot.go:100-113]()

---

## 7. Upstream Request Construction and Provider-Specific Behavior

The API-specific base structs build SDK services and middleware. Chat Completions and Responses use OpenAI SDK services; Messages uses Anthropic SDK types and also supports a Bedrock runtime. [aibridge/intercept/chatcompletions/base.go:57-80](), [aibridge/intercept/responses/base.go:82-106](), [aibridge/intercept/messages/base.go:80-95]()

For ordinary upstream requests, BYOK credentials are configured on the SDK client; centralized credentials are injected per attempt in the failover flow. When client headers are available, middleware rebuilds outgoing headers with sanitized client headers, the selected provider auth header, configured actor-header names, and actor context. Optional API-dump middleware is added when configured. [aibridge/intercept/chatcompletions/base.go:72-96](), [aibridge/intercept/responses/base.go:97-121]()

Bedrock Mantle requests use a model-specific base URL and either bearer authentication for BYOK or SigV4 signing for centralized credentials. The PRM attribution marker is added before signing. Responses implements related Bedrock Mantle URL and authentication handling; Messages has a `BedrockRuntime` carrying Bedrock configuration and AWS credentials. [aibridge/intercept/chatcompletions/base.go:60-70](), [aibridge/intercept/chatcompletions/base.go:98-118](), [aibridge/intercept/responses/base.go:82-105](), [aibridge/intercept/responses/base.go:123-143](), [aibridge/intercept/messages/base.go:80-95]()

Sources: [aibridge/intercept/chatcompletions/base.go:57-118](), [aibridge/intercept/messages/base.go:80-95](), [aibridge/intercept/responses/base.go:82-143]()

---

## 8. Code Entities at a Glance

**Diagram: API names mapped to interceptor entities**

```mermaid
flowchart LR
  Client["Natural-language client"]
  Bridge["aibridge.RequestBridge"]
  Anthropic["provider.Anthropic"]
  Copilot["provider.Copilot"]
  MessagesRoute["/v1/messages"]
  ChatRoute["/chat/completions"]
  ResponsesRoute["/responses"]
  MsgBlocking["messages.BlockingInterception"]
  MsgStreaming["messages.StreamingInterception"]
  ChatBlocking["chatcompletions.BlockingInterception"]
  ChatStreaming["chatcompletions.StreamingInterception"]
  RespBase["responses.responsesInterceptionBase"]
  Recorder["recorder.Recorder"]
  MCP["mcp.ServerProxier"]
  Pool["credential.AsCentralizedPool and keypool.Pool"]

  Client --> Bridge
  Bridge --> Anthropic
  Bridge --> Copilot
  Anthropic --> MessagesRoute
  Copilot --> MessagesRoute
  Copilot --> ChatRoute
  Copilot --> ResponsesRoute
  MessagesRoute --> MsgBlocking
  MessagesRoute --> MsgStreaming
  ChatRoute --> ChatBlocking
  ChatRoute --> ChatStreaming
  ResponsesRoute --> RespBase
  MsgBlocking --> Recorder
  MsgStreaming --> Recorder
  ChatBlocking --> Recorder
  ChatStreaming --> Recorder
  RespBase --> Recorder
  MsgBlocking --> MCP
  MsgStreaming --> MCP
  ChatBlocking --> MCP
  ChatStreaming --> MCP
  MsgStreaming --> Pool
  ChatStreaming --> Pool
```

Sources: [aibridge/provider/anthropic.go:130-190](), [aibridge/provider/copilot.go:85-90](), [aibridge/provider/copilot.go:132-207](), [aibridge/intercept/chatcompletions/blocking.go:31-42](), [aibridge/intercept/chatcompletions/streaming.go:34-58](), [aibridge/intercept/messages/blocking.go:30-53](), [aibridge/intercept/messages/streaming.go:35-58](), [aibridge/intercept/responses/base.go:46-65]()

| Code entity | Role |
|---|---|
| `provider.Anthropic.CreateInterceptor` | Parses `/v1/messages`, resolves credentials, and selects a Messages interceptor. [aibridge/provider/anthropic.go:147-190]() |
| `provider.Copilot.CreateInterceptor` | Selects the interceptor for Chat Completions, Responses, or Messages. [aibridge/provider/copilot.go:132-207]() |
| `intercept.Interceptor` | Interceptor abstraction returned by provider adapters. [aibridge/provider/anthropic.go:183-190]() |
| `chatcompletions.interceptionBase` | Shared Chat Completions request, credential, tracing, recording, and MCP state. [aibridge/intercept/chatcompletions/base.go:35-55]() |
| `messages.interceptionBase` | Shared Messages state, including optional Bedrock runtime. [aibridge/intercept/messages/base.go:123-148]() |
| `responses.responsesInterceptionBase` | Shared Responses request, credential, tracing, recording, and MCP state. [aibridge/intercept/responses/base.go:46-65]() |
| `recorder.Recorder` | Recorder dependency injected during interceptor setup. [aibridge/intercept/messages/base.go:146-163]() |
| `mcp.ServerProxier` | Tool listing, lookup, and invocation dependency used by interceptors. [aibridge/intercept/chatcompletions/base.go:174-192](), [aibridge/intercept/messages/streaming.go:82-90]() |
| `credential.AsCentralizedPool` | Distinguishes centralized pool credentials in streaming interception. [aibridge/intercept/chatcompletions/streaming.go:156-176](), [aibridge/intercept/messages/streaming.go:149-177]() |
| `eventstream.EventStream` | Event relay used by streaming interceptors. [aibridge/intercept/messages/streaming.go:124-140]() |

Sources: [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/copilot.go:132-207](), [aibridge/intercept/chatcompletions/base.go:35-55](), [aibridge/intercept/messages/base.go:123-163](), [aibridge/intercept/responses/base.go:46-65](), [aibridge/intercept/messages/streaming.go:82-90](), [aibridge/intercept/messages/streaming.go:124-140]()

---

## Conclusion

The interception path connects provider-specific routes to API-shaped interceptors, which configure upstream SDK calls, relay blocking responses or streams, and record prompt, token, and tool activity. MCP-managed tools can cause additional upstream iterations; centralized credentials can use keypool failover, while BYOK requests use their supplied credentials. [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/copilot.go:132-207](), [aibridge/intercept/messages/blocking.go:143-215](), [aibridge/intercept/messages/streaming.go:149-186]()

Sources: [aibridge/provider/anthropic.go:147-190](), [aibridge/provider/copilot.go:132-207](), [aibridge/intercept/messages/blocking.go:143-215](), [aibridge/intercept/messages/streaming.go:149-186]()

---

# Page: aibridged Service and Deployment

# aibridged Service and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aibridge/recorder/drpc_recorder.go](aibridge/recorder/drpc_recorder.go)
- [cli/aibridged.go](cli/aibridged.go)
- [cli/aibridged_internal_test.go](cli/aibridged_internal_test.go)
- [cli/server_aibridge_internal_test.go](cli/server_aibridge_internal_test.go)
- [coderd/ai_providers.go](coderd/ai_providers.go)
- [coderd/ai_providers_test.go](coderd/ai_providers_test.go)
- [coderd/aibridge/factory.go](coderd/aibridge/factory.go)
- [coderd/aibridged.go](coderd/aibridged.go)
- [coderd/aibridged/aibridged_test.go](coderd/aibridged/aibridged_test.go)
- [coderd/aibridged/http.go](coderd/aibridged/http.go)
- [coderd/aibridged/proto/aibridged.pb.go](coderd/aibridged/proto/aibridged.pb.go)
- [coderd/aibridged/proto/aibridged.proto](coderd/aibridged/proto/aibridged.proto)
- [coderd/aibridged/proto/version.go](coderd/aibridged/proto/version.go)
- [coderd/aibridgedserver/aibridgedserver.go](coderd/aibridgedserver/aibridgedserver.go)
- [coderd/aibridgedserver/aibridgedserver_test.go](coderd/aibridgedserver/aibridgedserver_test.go)
- [coderd/aibridgedserver/cost.go](coderd/aibridgedserver/cost.go)
- [coderd/aibridgedserver/cost_internal_test.go](coderd/aibridgedserver/cost_internal_test.go)
- [coderd/aibridgedserver/orgresolver.go](coderd/aibridgedserver/orgresolver.go)
- [coderd/x/chatd/compaction_hooks_test.go](coderd/x/chatd/compaction_hooks_test.go)
- [coderd/x/chatd/model_routing_aibridge.go](coderd/x/chatd/model_routing_aibridge.go)
- [coderd/x/chatd/model_routing_internal_test.go](coderd/x/chatd/model_routing_internal_test.go)
- [coderd/x/chatd/modelcall.go](coderd/x/chatd/modelcall.go)
- [codersdk/aiproviders.go](codersdk/aiproviders.go)
- [codersdk/aiproviders_bedrock.go](codersdk/aiproviders_bedrock.go)
- [codersdk/aiproviders_test.go](codersdk/aiproviders_test.go)
- [enterprise/aibridged_integration_test.go](enterprise/aibridged_integration_test.go)
- [enterprise/aibridgeproxyd/aibridgeproxyd.go](enterprise/aibridgeproxyd/aibridgeproxyd.go)
- [enterprise/aibridgeproxyd/aibridgeproxyd_test.go](enterprise/aibridgeproxyd/aibridgeproxyd_test.go)
- [enterprise/cli/aibridgeproxyd.go](enterprise/cli/aibridgeproxyd.go)
- [enterprise/coderd/aibridgeserve.go](enterprise/coderd/aibridgeserve.go)

</details>



## Purpose and scope

This page describes how the AI Gateway is hosted and connected to `coderd`: the embedded `aibridged` pool and its dRPC server, `aibridgedserver` recording and cost accounting, the standalone `ai-gateway start` CLI deployment, and the `aibridgeproxyd` HTTPS proxy. [cli/aibridged.go:28-70](), [coderd/aibridgedserver/aibridgedserver.go:65-128](), [enterprise/cli/aibridgeproxyd.go:24-42]()

Sources: [cli/aibridged.go:28-70](), [coderd/aibridgedserver/aibridgedserver.go:65-128](), [enterprise/cli/aibridgeproxyd.go:24-42]()

---

## 1. Overview

The AI Gateway data plane is built around `aibridged.Server`, which uses a pool and dRPC clients to serve bridge requests. In the embedded deployment, the daemon creates an in-memory dRPC connection to `coderd`; `aibridgedserver.Server` implements the backend dRPC service and accesses the database for recording, authorization, and cost attribution. [cli/aibridged.go:50-70](), [cli/aibridged.go:86-90](), [coderd/aibridgedserver/aibridgedserver.go:65-128]()

There are three related deployment forms:

- **Embedded AI Gateway:** `NewAIBridgeDaemon` constructs the daemon, connects it to the API with `CreateInMemoryAIBridgeServer`, and subscribes to provider changes. [cli/aibridged.go:50-70](), [cli/aibridged.go:86-111]()
- **Standalone AI Gateway:** the `ai-gateway start` CLI command starts a separate gateway process and connects it to `coderd` using gateway credentials. [enterprise/cli/aigatewaystart.go:103-124]()
- **AI Gateway proxy:** `aibridgeproxyd.Server` provides an HTTPS MITM proxy that intercepts provider traffic and forwards requests to an AI Gateway endpoint. [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151](), [enterprise/cli/aibridgeproxyd.go:38-42]()

Sources: [cli/aibridged.go:50-111](), [enterprise/cli/aigatewaystart.go:103-124](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151](), [enterprise/cli/aibridgeproxyd.go:38-42]()

### Natural-language-to-code map

The following diagram maps deployment roles to the implementation identifiers that provide them. [cli/aibridged.go:50-111](), [coderd/aibridgedserver/aibridgedserver.go:65-128](), [enterprise/cli/aibridgeproxyd.go:24-42]()

```mermaid
flowchart LR
    User["AI client"] --> Gateway["ai-gateway start"]
    Gateway --> Daemon["aibridged.Server"]
    Daemon --> Pool["aibridged pool"]
    Daemon --> InMemory["CreateInMemoryAIBridgeServer"]
    InMemory --> RPC["aibridgedserver.Server"]
    RPC --> Store["database.Store"]
    ProxyClient["Client using HTTPS proxy"] --> Proxy["aibridgeproxyd.Server"]
    Proxy --> GatewayEndpoint["/api/v2/ai-gateway"]
```

Sources: [cli/aibridged.go:50-111](), [coderd/aibridgedserver/aibridgedserver.go:65-128](), [enterprise/cli/aibridgeproxyd.go:24-42]()

---

## 2. `coderd` / `aibridged` pool and dRPC server

The `aibridged` package supplies the daemon and dRPC client/pool boundary. `NewAIBridgeDaemon` constructs an `aibridged.Server` with a client factory that calls `coderAPI.CreateInMemoryAIBridgeServer`; its pool options are derived from the gateway configuration. [cli/aibridged.go:28-47](), [cli/aibridged.go:70-93]()

The backend implements the dRPC server interface: `aibridgedserver.Server` is declared to satisfy `aibridged.DRPCServer`. Its dependencies include a store interface for recorder writes, cost-attribution queries, API-key and user reads, provider configuration reads, and transactions. [coderd/aibridgedserver/aibridgedserver.go:65-102]()

| Component | Responsibility |
|---|---|
| `aibridged.Server` | Daemon-side pool and dRPC client; constructed by `NewAIBridgeDaemon`. [cli/aibridged.go:50-93]() |
| `aibridged.DRPCServer` | Backend service interface implemented by `aibridgedserver.Server`. [coderd/aibridgedserver/aibridgedserver.go:65-66]() |
| `aibridgedserver.Server` | Backend dependencies and state for database access, pubsub, lifecycle, budget policy, clock, notifications, and metrics. [coderd/aibridgedserver/aibridgedserver.go:104-128]() |
| `providerRPCReloader` | Fetches provider configuration over dRPC, builds a provider snapshot, and publishes it to the daemon. [cli/aibridged.go:114-147]() |

Sources: [cli/aibridged.go:28-47](), [cli/aibridged.go:50-93](), [cli/aibridged.go:114-147](), [coderd/aibridgedserver/aibridgedserver.go:65-128]()

### dRPC communication and request flow

In the embedded arrangement, the daemon’s client factory creates the in-memory RPC connection to the API. The server-side implementation has a store interface that covers interception and usage recording as well as the reads needed to authorize and price usage. [cli/aibridged.go:86-90](), [coderd/aibridgedserver/aibridgedserver.go:65-102]()

```mermaid
flowchart LR
    subgraph "AI Gateway daemon"
        Pool["aibridged.Server pool"]
        Client["aibridged.DRPCClient"]
    end
    subgraph "coderd backend"
        API["coderd.API"]
        InMemory["CreateInMemoryAIBridgeServer"]
        RPC["aibridgedserver.Server"]
        Store["store interface"]
        Budget["budget.ResolveUserEffectiveGroup"]
    end
    Pool --> Client
    Client -->|"in-memory dRPC"| InMemory
    InMemory --> RPC
    RPC --> Store
    RPC --> Budget
    API --> InMemory
```

Sources: [cli/aibridged.go:70-93](), [coderd/aibridgedserver/aibridgedserver.go:65-102]()

### Provider hot reload

Provider changes are signaled through pubsub. `NewAIBridgeDaemon` chooses the supplied pubsub or defaults to `coderAPI.Pubsub`, constructs the daemon before subscribing, and creates a `NewProviderRPCReloader` using the daemon’s client and replacement function. A subscription failure closes the daemon and fails startup, because the gateway otherwise could serve a stale provider snapshot. [cli/aibridged.go:76-111]()

`providerRPCReloader.Reload` obtains a client, calls `GetAIProviders`, builds provider objects with `BuildProvidersFromProto`, and passes the new snapshot to `replaceProviders`. If fetching or publishing fails, the existing snapshot is retained rather than replaced with an empty set. [cli/aibridged.go:128-164]()

```mermaid
sequenceDiagram
    participant PubSub as "ai_providers pubsub"
    participant Reload as "providerRPCReloader.Reload"
    participant Client as "aibridged.ClientFunc"
    participant RPC as "GetAIProviders"
    participant Build as "BuildProvidersFromProto"
    participant Replace as "Server.ReplaceProviders"
    PubSub->>Reload: "provider change event"
    Reload->>Client: "get client"
    Client-->>Reload: "dRPC client"
    Reload->>RPC: "fetch provider set"
    RPC-->>Reload: "provider response"
    Reload->>Build: "build provider snapshot"
    Build-->>Reload: "providers and outcomes"
    Reload->>Replace: "publish snapshot"
```

Sources: [cli/aibridged.go:99-111](), [cli/aibridged.go:128-164]()

---

## 3. `aibridgedserver` cost accounting

`aibridgedserver.Server` holds the configured budget policy and period, database store, clock, and optional cost-control metrics. The store interface includes reads for the interception, configured provider, model price, user budget overrides, group budgets, and spend, as well as the insert operation for token-usage records. [coderd/aibridgedserver/aibridgedserver.go:67-102](), [coderd/aibridgedserver/aibridgedserver.go:104-128]()

`validateTokenUsage` checks input, output, cache-read, and cache-write token counts. Each count must be between zero and `maxAllowedTokenUsage`, inclusive; otherwise it returns an out-of-range error. [coderd/aibridgedserver/cost.go:19-22](), [coderd/aibridgedserver/cost.go:44-62]()

`resolveTokenUsageCost` first resolves the user’s effective budget group, independently of whether model pricing succeeds. It then resolves the configured provider by name and looks up a price using the configured provider type, requested model, provider-reported model, and provider ID. If the user has no effective group or no provider/model price can be resolved, the corresponding values remain unset and are recorded as SQL `NULL`; other lookup errors are returned. [coderd/aibridgedserver/cost.go:64-86](), [coderd/aibridgedserver/cost.go:87-155]()

The database query stores token counts alongside the effective group, prices, computed cost, provider model, and priced model. [coderd/database/queries/aibridge.sql:43-51]()

| Function or data | Role |
|---|---|
| `validateTokenUsage` | Bounds each reported token category before accounting. [coderd/aibridgedserver/cost.go:44-62]() |
| `tokenUsageCost` | Carries attribution and price fields; invalid SQL nullable fields represent `NULL`, distinct from zero. [coderd/aibridgedserver/cost.go:64-77]() |
| `resolveTokenUsageCost` | Resolves effective group and prices for an interception, then computes the cost. [coderd/aibridgedserver/cost.go:79-155]() |
| `InsertAIBridgeTokenUsage` | Persists token usage and its cost-attribution snapshot. [coderd/database/queries/aibridge.sql:43-51]() |

Sources: [coderd/aibridgedserver/aibridgedserver.go:67-128](), [coderd/aibridgedserver/cost.go:19-155](), [coderd/database/queries/aibridge.sql:43-51]()

### Cost computation and persistence flow

```mermaid
flowchart TD
    Request["proto.RecordTokenUsageRequest"] --> Validate["validateTokenUsage"]
    Validate --> Group["budget.ResolveUserEffectiveGroup"]
    Group --> Provider["GetAIProviderByName"]
    Provider --> Price["GetAIModelPriceForProvider"]
    Price --> Resolve["resolveTokenUsageCost"]
    Resolve --> Insert["InsertAIBridgeTokenUsage"]
    Insert --> Table["aibridge_token_usages"]
```

Sources: [coderd/aibridgedserver/cost.go:44-62](), [coderd/aibridgedserver/cost.go:87-155](), [coderd/database/queries/aibridge.sql:43-51]()

### Recording tables

The SQL query set persists interceptions, token usage, user prompts, tool usage, and model thoughts. Interceptions are updated with an end time and, for centralized credentials, a credential hint that becomes available at completion. [coderd/aibridged/proto/aibridged.proto:9-19](), [coderd/aibridged/proto/aibridged.proto:88-149]()

Sources: [coderd/aibridged/proto/aibridged.proto:9-19](), [coderd/aibridged/proto/aibridged.proto:88-149]()

---

## 4. CLI `ai-gateway start` command

The enterprise CLI provides an `ai-gateway start` command for running a standalone AI Gateway process. Its startup code accepts gateway-key configuration through `--key` or `--key-file`, configures an HTTP listener with optional TLS, and establishes a network connection to `coderd`. [enterprise/cli/aigatewaystart.go:53-55](), [enterprise/cli/aigatewaystart.go:103-145]()

The standalone process uses the gateway key to authenticate its connection to the control plane. The command also configures operational services such as metrics, tracing, and logging as part of startup. [enterprise/cli/aigatewaystart.go:114-124](), [enterprise/cli/aigatewaystart.go:163-182]()

| Startup concern | CLI implementation |
|---|---|
| Gateway credential input | `--key` and `--key-file` configuration. [enterprise/cli/aigatewaystart.go:53-55](), [enterprise/cli/aigatewaystart.go:135-138]() |
| Network connection | Connects the standalone gateway to `coderd`. [enterprise/cli/aigatewaystart.go:114-124]() |
| Listener TLS | Optional listener TLS configuration. [enterprise/cli/aigatewaystart.go:142-145]() |
| Instrumentation | Metrics, tracing, and logging setup. [enterprise/cli/aigatewaystart.go:163-182]() |

Sources: [enterprise/cli/aigatewaystart.go:53-55](), [enterprise/cli/aigatewaystart.go:103-182]()

### Standalone deployment path

```mermaid
flowchart LR
    Client["AI client"] --> Listener["ai-gateway start listener"]
    Listener --> Gateway["aibridged.Server"]
    Gateway --> Network["network dRPC connection"]
    Network --> Coder["coderd backend"]
    Key["--key or --key-file"] --> Gateway
```

Sources: [enterprise/cli/aigatewaystart.go:103-145]()

---

## 5. Standalone `aibridgeproxyd` and gateway keys

`aibridgeproxyd.Server` is an HTTPS MITM proxy. Its state includes the HTTP proxy server, listener, TLS configuration, AI Gateway URL, provider-router snapshot, allowed CONNECT ports, MITM CA certificate, allowed private ranges, optional request dumper, and metrics. [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151]()

The proxy recognizes provider hosts such as `api.anthropic.com`, `api.openai.com`, and `api.individual.githubcopilot.com`. It maintains a host-to-provider routing snapshot. The implementation also defines blocked private and reserved IP ranges, with an option for operators to allow specific ranges. [enterprise/aibridgeproxyd/aibridgeproxyd.go:35-40](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:79-116](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:153-173]()

The proxy daemon is wired into the enterprise API by `newAIBridgeProxyDaemon`. It configures the listener, certificates, gateway target, upstream proxy options, metrics, and provider refresh function; it subscribes to provider reload events and registers the proxy HTTP handler on the API. The returned closer stops both the subscription and server. [enterprise/cli/aibridgeproxyd.go:24-42](), [enterprise/cli/aibridgeproxyd.go:61-101]()

`resolveAIGatewayProxyTarget` uses an explicitly configured target when present; otherwise it joins the API access URL with the AI Gateway root path. `refreshProxyProviders` reads provider rows with disabled providers included, then classifies each row for proxy routing. [enterprise/cli/aibridgeproxyd.go:104-140]()

| Proxy concern | Implementation |
|---|---|
| Proxy lifecycle and routing state | `aibridgeproxyd.Server`. [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151]() |
| Known provider hosts | `HostAnthropic`, `HostOpenAI`, `HostCopilot`. [enterprise/aibridgeproxyd/aibridgeproxyd.go:35-40]() |
| Provider snapshot refresh | `refreshProxyProviders` and `classifyProviderRow`. [enterprise/cli/aibridgeproxyd.go:117-174]() |
| Target URL | `resolveAIGatewayProxyTarget`. [enterprise/cli/aibridgeproxyd.go:104-115]() |
| API registration and shutdown | `newAIBridgeProxyDaemon` and `aiBridgeProxyDaemon.Close`. [enterprise/cli/aibridgeproxyd.go:24-42](), [enterprise/cli/aibridgeproxyd.go:87-101]() |

Sources: [enterprise/aibridgeproxyd/aibridgeproxyd.go:35-40](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:79-116](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-173](), [enterprise/cli/aibridgeproxyd.go:24-42](), [enterprise/cli/aibridgeproxyd.go:61-174]()

### Proxy and gateway data path

```mermaid
flowchart LR
    Client["AI provider client"] -->|"CONNECT and proxy authorization"| Proxy["aibridgeproxyd.Server"]
    Proxy -->|"provider routing snapshot"| Router["providerRouter"]
    Proxy -->|"forward to gateway target"| Target["/api/v2/ai-gateway"]
    Target --> Gateway["aibridged handler"]
    Gateway --> Backend["aibridgedserver.Server"]
    Backend --> Store["database.Store"]
```

Sources: [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-173](), [enterprise/cli/aibridgeproxyd.go:104-115](), [enterprise/coderd/aibridgeserve.go:88-123](), [coderd/aibridgedserver/aibridgedserver.go:65-102]()

### Gateway key authorization

The dRPC backend defines authorization errors for invalid or unknown keys, expired keys, unknown or deleted users, inactive users, system users, ambiguous key inputs, and invalid workspace attribution. [coderd/aibridgedserver/aibridgedserver.go:43-63]()

The authorization tests exercise key-format and secret validation, expiry, user existence and status, and system-user rejection. These tests document the expected authorization cases for gateway credentials. [coderd/aibridgedserver/aibridgedserver_test.go:66-159]()

Sources: [coderd/aibridgedserver/aibridgedserver.go:43-63](), [coderd/aibridgedserver/aibridgedserver_test.go:66-159]()

---

## 6. Summary of key code entities

| System role | Code entity | Responsibility |
|---|---|---|
| Embedded daemon | `NewAIBridgeDaemon` | Creates the in-memory daemon and subscribes to provider reload events. [cli/aibridged.go:50-111]() |
| Daemon/pool | `aibridged.Server` | Serves the daemon-side pool and client role. [cli/aibridged.go:86-93]() |
| Provider reload | `providerRPCReloader.Reload` | Fetches provider configuration over dRPC and publishes a replacement snapshot. [cli/aibridged.go:128-164]() |
| Backend RPC service | `aibridgedserver.Server` | Implements `aibridged.DRPCServer` and holds backend dependencies. [coderd/aibridgedserver/aibridgedserver.go:65-128]() |
| Cost attribution | `resolveTokenUsageCost` | Resolves group and provider pricing and prepares cost-attribution fields. [coderd/aibridgedserver/cost.go:64-155]() |
| Cost persistence | `InsertAIBridgeTokenUsage` | Stores token counts, prices, cost, and attribution data. [coderd/database/queries/aibridge.sql:43-51]() |
| Standalone gateway | `ai-gateway start` | Starts a separate gateway process with network and gateway-key configuration. [enterprise/cli/aigatewaystart.go:103-145]() |
| MITM proxy | `aibridgeproxyd.Server` | Intercepts and forwards provider traffic through an AI Gateway target. [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151]() |
| Proxy provider reload | `refreshProxyProviders` | Reads and classifies configured providers for the proxy router. [enterprise/cli/aibridgeproxyd.go:117-174]() |

Sources: [cli/aibridged.go:50-164](), [coderd/aibridgedserver/aibridgedserver.go:65-128](), [coderd/aibridgedserver/cost.go:64-155](), [coderd/database/queries/aibridge.sql:43-51](), [enterprise/cli/aigatewaystart.go:103-145](), [enterprise/aibridgeproxyd/aibridgeproxyd.go:118-151](), [enterprise/cli/aibridgeproxyd.go:117-174]()

---

# Page: Providers, Pricing and Spend

# Providers, Pricing and Spend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/aibridge/prices/data/prices.json](coderd/aibridge/prices/data/prices.json)
- [coderd/x/chatd/chatopenai/transport.go](coderd/x/chatd/chatopenai/transport.go)
- [coderd/x/chatd/chatopenai/transport_test.go](coderd/x/chatd/chatopenai/transport_test.go)
- [coderd/x/chatd/chatprompt/file_inline_test.go](coderd/x/chatd/chatprompt/file_inline_test.go)
- [coderd/x/chatd/chatprovider/file_parts_test.go](coderd/x/chatd/chatprovider/file_parts_test.go)
- [coderd/x/chatd/chatprovider/google_compat_thinking.go](coderd/x/chatd/chatprovider/google_compat_thinking.go)
- [coderd/x/chatd/chatprovider/openai_compat_patches.go](coderd/x/chatd/chatprovider/openai_compat_patches.go)
- [coderd/x/chatd/chatprovider/openai_compat_patches_test.go](coderd/x/chatd/chatprovider/openai_compat_patches_test.go)
- [coderd/x/chatd/chatprovider/reasoningeffort.go](coderd/x/chatd/chatprovider/reasoningeffort.go)
- [coderd/x/chatd/chatprovider/reasoningeffort_internal_test.go](coderd/x/chatd/chatprovider/reasoningeffort_internal_test.go)
- [coderd/x/chatd/chatprovider/responses_api_test.go](coderd/x/chatd/chatprovider/responses_api_test.go)
- [coderd/x/chatd/compaction_sanitize.go](coderd/x/chatd/compaction_sanitize.go)
- [coderd/x/chatd/compaction_sanitize_internal_test.go](coderd/x/chatd/compaction_sanitize_internal_test.go)
- [docs/ai-coder/ai-gateway/ai-gateway-proxy/setup.md](docs/ai-coder/ai-gateway/ai-gateway-proxy/setup.md)
- [docs/ai-coder/ai-gateway/audit.md](docs/ai-coder/ai-gateway/audit.md)
- [docs/ai-coder/ai-gateway/auth.md](docs/ai-coder/ai-gateway/auth.md)
- [docs/ai-coder/ai-gateway/clients/copilot.md](docs/ai-coder/ai-gateway/clients/copilot.md)
- [docs/ai-coder/ai-gateway/clients/index.md](docs/ai-coder/ai-gateway/clients/index.md)
- [docs/ai-coder/ai-gateway/index.md](docs/ai-coder/ai-gateway/index.md)
- [docs/ai-coder/ai-gateway/mcp.md](docs/ai-coder/ai-gateway/mcp.md)
- [docs/ai-coder/ai-gateway/monitoring.md](docs/ai-coder/ai-gateway/monitoring.md)
- [docs/ai-coder/ai-gateway/providers.md](docs/ai-coder/ai-gateway/providers.md)
- [docs/ai-coder/ai-gateway/reference.md](docs/ai-coder/ai-gateway/reference.md)
- [docs/ai-coder/ai-gateway/setup.md](docs/ai-coder/ai-gateway/setup.md)
- [scripts/aibridgepricesgen/curation.json](scripts/aibridgepricesgen/curation.json)
- [scripts/aibridgepricesgen/overrides.jq](scripts/aibridgepricesgen/overrides.jq)
- [site/src/modules/aiModels/knownModels/knownModelsGenerated.json](site/src/modules/aiModels/knownModels/knownModelsGenerated.json)
- [site/src/modules/aiModels/knownModels/knownModelsGenerated.test.ts](site/src/modules/aiModels/knownModels/knownModelsGenerated.test.ts)
- [site/src/pages/AIBridgePage/CostBadge.tsx](site/src/pages/AIBridgePage/CostBadge.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPage.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPage.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimelineSkeleton.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimelineSkeleton.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimelineSkeleton.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimelineSkeleton.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.stories.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.stories.tsx)
- [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx](site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx)
- [site/src/pages/AIBridgePage/TokenBadges.stories.tsx](site/src/pages/AIBridgePage/TokenBadges.stories.tsx)
- [site/src/pages/AIBridgePage/TokenBadges.tsx](site/src/pages/AIBridgePage/TokenBadges.tsx)

</details>



## Purpose and scope

This page describes the AI provider configuration APIs, the process of generating the price book, and the reporting of budgets and spend (sessions, threads, token usage) within the Coder AI Gateway. The available sources provide details on how provider information is managed, how model pricing data is curated and generated, and how this data is presented in the user interface for spend reporting. While the frontend display of spend is well-documented, the implementation details of backend budget enforcement and specific spend aggregation queries are not fully covered by the provided files.

Sources: [coderd/aibridge/prices/data/prices.json:1-8](), [scripts/aibridgepricesgen/overrides.jq:1-7](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:189-199]()

---

## 1. AI Provider Configuration

### Overview

The AI Gateway manages AI provider configurations, which are deployment-scoped and stored in the database. These configurations are accessible via the dashboard at `https://<your-coder-host>/ai/settings/providers` or through the [AI Providers API](../../reference/api/aiproviders.md). Environment variables, CLI flags, and YAML configurations for providers are no longer supported and are ignored if present [docs/ai-coder/ai-gateway/providers.md:14-19]().

The AI Gateway supports various provider types, each mapping to either the OpenAI or Anthropic API format [docs/ai-coder/ai-gateway/providers.md:54-69]():

*   `openai`: For native OpenAI or OpenAI-compatible endpoints.
*   `anthropic`: For native Anthropic or Anthropic-compatible brokers.
*   `bedrock`: For Anthropic models hosted on AWS Bedrock, using AWS authentication.
*   `copilot`: For GitHub Copilot, authenticating via each user's GitHub OAuth token.
*   `azure`, `google`, `openrouter`, `vercel`, `openai-compat`: Supported as OpenAI-compatible endpoints.

### Provider Management

Providers are configured through the Coder dashboard or the AI Providers API. Changes take effect immediately without requiring `coderd` restarts [docs/ai-coder/ai-gateway/setup.md:35-37]().

**Dashboard Configuration Steps:**
1.  Navigate to **Admin settings** > **AI** > **Providers** [docs/ai-coder/ai-gateway/setup.md:40-42]().
2.  Select **Add provider** [docs/ai-coder/ai-gateway/setup.md:43]().
3.  Choose the provider type, enter a unique lowercase name, the upstream endpoint, and credentials [docs/ai-coder/ai-gateway/setup.md:44-46]().
4.  Save the provider [docs/ai-coder/ai-gateway/setup.md:47]().

Each configured provider gets its own AI Gateway route at `/api/v2/ai-gateway/<provider-name>/` [docs/ai-coder/ai-gateway/setup.md:48](). Provider names must be unique, lowercase, and hyphen-separated [docs/ai-coder/ai-gateway/setup.md:51-52]().

### Provider-name normalization and curation

The `scripts/aibridgepricesgen/overrides.jq` script handles transformations of upstream model data. It renames `amazon-bedrock` to `bedrock` and `github-copilot` to `copilot`, with checks to ensure the upstream names exist [scripts/aibridgepricesgen/overrides.jq:87-100]().

The `scripts/aibridgepricesgen/curation.json` file provides additional metadata for models, such as `modelIdentifier`, `aliases`, `displayName`, `reasoningEffort`, and `thinkingBudgetTokens`. For example, Anthropic models like `claude-haiku-4-5` and `claude-sonnet-4-5` have aliases and `thinkingBudgetTokens` defined here [scripts/aibridgepricesgen/curation.json:53-62]().

Sources: [coderd/aibridge/prices/data/prices.json:1-8](), [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15](), [scripts/aibridgepricesgen/overrides.jq:87-100](), [scripts/aibridgepricesgen/curation.json:1-62](), [docs/ai-coder/ai-gateway/providers.md:14-19](), [docs/ai-coder/ai-gateway/providers.md:54-69](), [docs/ai-coder/ai-gateway/setup.md:35-37](), [docs/ai-coder/ai-gateway/setup.md:40-47](), [docs/ai-coder/ai-gateway/setup.md:48](), [docs/ai-coder/ai-gateway/setup.md:51-52](), [scripts/aibridgepricesgen/curation.json:53-62]()

---

## 2. Price Book Generation and Model Pricing

### Pricing catalog

The price book is stored in `coderd/aibridge/prices/data/prices.json`. This JSON array contains entries for various models, specifying their `provider`, `model`, `input_price`, `output_price`, `cache_read_price`, and `cache_write_price`. These prices are denominated in micro-dollars. For example, `claude-fable-5` from Anthropic has an `input_price` of 10,000,000 micro-dollars and an `output_price` of 50,000,000 micro-dollars [coderd/aibridge/prices/data/prices.json:3-6](). Similar entries exist for Azure models [coderd/aibridge/prices/data/prices.json:156-159]().

### Generation inputs and guarded overrides

The price book and model metadata are generated from an upstream `models.dev api.json` payload. The `scripts/aibridgepricesgen/overrides.jq` script applies patches to this raw data before it is consumed by the `aibridgepricesgen` utility. These overrides include:
*   **Context window corrections**: For example, `claude-sonnet-4-5`'s context limit is corrected to 200,000 tokens [scripts/aibridgepricesgen/overrides.jq:9-16]().
*   **Output token limit corrections**: `gemini-4-argon`'s output limit is adjusted to 65,536 tokens [scripts/aibridgepricesgen/overrides.jq:18-28]().
*   **Injected models**: Models like `claude-mythos-5` and `claude-mythos-5-1` are injected based on the pricing and specifications of `claude-fable-5` and `claude-fable-5-1` respectively, as they are not listed on `models.dev` but are documented by Anthropic [scripts/aibridgepricesgen/overrides.jq:30-60]().
*   **Zero-price utility models**: GitHub Copilot's utility models (e.g., `gpt-4o-mini`, `gpt-4o`, `gpt-4.1`) are assigned zero prices as they are not billed [scripts/aibridgepricesgen/overrides.jq:62-85]().

Each override includes checks to ensure the upstream data matches expectations, preventing silent failures if the upstream API changes [scripts/aibridgepricesgen/overrides.jq:12-16]().

### Generated model metadata

The `site/src/modules/aiModels/knownModels/knownModelsGenerated.json` file contains generated model metadata, grouped by provider. Each model entry includes:
*   `provider`: The AI provider (e.g., `anthropic`, `azure`).
*   `modelIdentifier`: The unique identifier for the model.
*   `displayName`: A human-readable name for the model.
*   `aliases`: Alternative names for the model.
*   `contextLimit`: The maximum number of tokens the model can process in a single request.
*   `maxOutputTokens`: The maximum number of tokens the model can generate as output.
*   `reasoningEffort`: An indicator of the model's reasoning capability (e.g., `high`, `medium`).
*   `inputCost`, `outputCost`, `cacheReadCost`, `cacheWriteCost`: Costs per million tokens, in dollars [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]().

For example, `claude-fable-5-1` from Anthropic has a `contextLimit` of 1,000,000, `maxOutputTokens` of 128,000, `reasoningEffort` of `high`, `inputCost` of 10, and `outputCost` of 50 [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:4-14]().

| Artifact | Role |
|---|---|
| `prices.json` | Stores provider/model price records (input, output, cache-read, cache-write) in micro-dollars. [coderd/aibridge/prices/data/prices.json:1-8]() |
| `overrides.jq` | Applies guarded transformations to the upstream model snapshot before generation. [scripts/aibridgepricesgen/overrides.jq:1-7]() |
| `curation.json` | Provides curated provider/model metadata, such as aliases and reasoning settings. [scripts/aibridgepricesgen/curation.json:1-16]() |
| `knownModelsGenerated.json` | Contains generated provider-grouped model capability and cost metadata (in dollars per million tokens). [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]() |

Sources: [coderd/aibridge/prices/data/prices.json:1-24](), [coderd/aibridge/prices/data/prices.json:155-184](), [scripts/aibridgepricesgen/overrides.jq:1-7](), [scripts/aibridgepricesgen/overrides.jq:9-28](), [scripts/aibridgepricesgen/overrides.jq:30-60](), [scripts/aibridgepricesgen/overrides.jq:62-85](), [scripts/aibridgepricesgen/curation.json:1-16](), [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]()

---

## 3. Budgets and Spend Reporting

### Overview

The AI Gateway provides detailed reporting on AI usage, including token usage, model reasoning, and tool invocations. This data is tied to an "interception," which maps back to the authenticated Coder identity, enabling attribution of spend and behavior [docs/ai-coder/ai-gateway/monitoring.md:8-9](). The system records the last user prompt, token usage, model reasoning, and every tool invocation for each intercepted request [docs/ai-coder/ai-gateway/monitoring.md:8]().

The frontend UI, specifically the `SessionThreadsPageView` component, is responsible for displaying this spend-related information. It presents a session summary and a detailed timeline of events within a session.

### Session Reporting Fields

The `SessionThreadsPageView` component [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:1-10]() receives `AIBridgeSessionThreadsResponse` and `AIBridgeThread` data. It then renders a `SessionSummaryTable` [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:1-10]() and a `SessionTimeline` [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10]().

The `SessionSummaryTable` displays the following key metrics for a session [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:54-72]():
*   `sessionId`: Unique identifier for the session.
*   `startTime`, `endTime`: Start and end times of the session.
*   `initiator`: The user who initiated the session.
*   `client`: The client application used (e.g., VS Code, JetBrains).
*   `providers`: A list of AI providers used in the session.
*   `inputTokens`, `outputTokens`: Number of input and output tokens used.
*   `cacheReadTokens`, `cacheWriteTokens`: Number of tokens read from and written to cache.
*   `costMicros`: Approximate cost of the session in micro-dollars.
*   `hasUnpricedUsage`: Indicates if any usage in the session could not be priced.
*   `threadCount`: Total number of threads within the session.
*   `toolCallCount`: Total number of tool calls made.
*   `tokenUsageMetadata`: Additional metadata related to token usage.
*   `networkCalls`: Summary of network calls, including total, blocked, and top domains.

The `TokenBadges` component [site/src/pages/AIBridgePage/TokenBadges.tsx:75-113]() visualizes input, output, and cache token counts, providing detailed information and metadata via tooltips. The `CostBadge` component [site/src/pages/AIBridgePage/CostBadge.tsx:1-10]() displays the approximate cost.

### Session Details and Threads

A "session" is defined as a set of threads or interceptions logically grouped by a client-issued session key. An "interception" is a single intercepted request/response pair [docs/ai-coder/ai-gateway/audit.md:11-18](). A "thread" represents a multi-part human-and-agent interaction, typically involving an initial prompt and subsequent agentic loops [docs/ai-coder/ai-gateway/audit.md:16]().

The `SessionTimeline` component provides a chronological view of events within a session, including prompts, tool calls, and network calls [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10](). It uses sub-components like `PromptTable` [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx:1-10](), `ToolCallTable` [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx:1-10](), `AgenticLoopTable` [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx:1-10](), and `NetworkCallsTable` to display specific event types.

### Monitoring and Metrics

AI Gateway exports Prometheus metrics for monitoring. These metrics include `coder_ai_gateway_interceptions_total` (intercepted requests), `coder_ai_gateway_tokens_total` (tokens used), and `coder_ai_gateway_prompts_total` (prompts issued by users) [docs/ai-coder/ai-gateway/monitoring.md:34-40](). These metrics can be used to track usage patterns, costs, and tool adoption [docs/ai-coder/ai-gateway/monitoring.md:18]().

Data retention for AI Gateway records (prompts, token usage, tool invocations) is configurable, with a default of 60 days. This can be adjusted using `--ai-gateway-retention` or `CODER_AI_GATEWAY_RETENTION` [docs/ai-coder/ai-gateway/setup.md:118-125]().

Sources: [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:66-75](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:171-207](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:189-199](), [docs/ai-coder/ai-gateway/audit.md:11-18](), [docs/ai-coder/ai-gateway/audit.md:16](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10](), [site/src/pages/AIBridgePage/TokenBadges.tsx:75-113](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.stories.tsx:150-167](), [docs/ai-coder/ai-gateway/monitoring.md:8-9](), [docs/ai-coder/ai-gateway/monitoring.md:34-40](), [docs/ai-coder/ai-gateway/monitoring.md:18](), [docs/ai-coder/ai-gateway/setup.md:118-125]()

---

## 4. Data Flow and Integration

### Provider and price metadata flow

The generation process for provider and price metadata involves several steps, starting from an upstream source and applying transformations to produce the final artifacts used by the system.

**Diagram: Model catalog generation — natural-language concepts to code entities**

```mermaid
flowchart LR
  Upstream["models.dev api.json"] --> Overrides["scripts/aibridgepricesgen/overrides.jq"]
  Curation["scripts/aibridgepricesgen/curation.json"] --> Generator["aibridgepricesgen"]
  Overrides --> Generator
  Generator --> PriceBook["coderd/aibridge/prices/data/prices.json"]
  Generator --> KnownModels["site/src/modules/aiModels/knownModels/knownModelsGenerated.json"]
```

The `aibridgepricesgen` utility consumes the `models.dev api.json` payload, which is first piped through `scripts/aibridgepricesgen/overrides.jq` for patching. Additionally, `scripts/aibridgepricesgen/curation.json` provides curated metadata. The output of this process includes `coderd/aibridge/prices/data/prices.json` (the price book) and `site/src/modules/aiModels/knownModels/knownModelsGenerated.json` (the known models catalog) [scripts/aibridgepricesgen/overrides.jq:1-7]().

Sources: [scripts/aibridgepricesgen/overrides.jq:1-7](), [scripts/aibridgepricesgen/curation.json:1-16](), [coderd/aibridge/prices/data/prices.json:1-8](), [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]()

### Session reporting flow

The `SessionThreadsPageView` component serves as the central point for displaying AI Gateway session and thread information. It orchestrates the presentation of summarized and detailed views of AI interactions.

**Diagram: Spend-reporting UI — natural-language concepts to code entities**

```mermaid
flowchart TD
  SessionData["AIBridgeSessionThreadsResponse"] --> SessionThreadsPageView["site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx"]
  ThreadData["AIBridgeThread[]"] --> SessionThreadsPageView

  SessionThreadsPageView --> SessionSummaryTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx"]
  SessionThreadsPageView --> SessionTimeline["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx"]

  SessionSummaryTable --> TokenBadges["site/src/pages/AIBridgePage/TokenBadges.tsx"]
  SessionSummaryTable --> CostBadge["site/src/pages/AIBridgePage/CostBadge.tsx"]

  SessionTimeline --> PromptTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx"]
  SessionTimeline --> ToolCallTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx"]
  SessionTimeline --> AgenticLoopTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx"]
  SessionTimeline --> NetworkCallsTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/NetworkCallsTable.tsx"]
```

The `SessionThreadsPageView` component receives `AIBridgeSessionThreadsResponse` and `AIBridgeThread` data. It then passes relevant data to `SessionSummaryTable` for displaying high-level session metrics, including token usage and cost, which are further detailed by `TokenBadges` and `CostBadge`. For a granular view, data is passed to `SessionTimeline`, which uses `PromptTable`, `ToolCallTable`, `AgenticLoopTable`, and `NetworkCallsTable` to render the chronological sequence of events within a session [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:171-207]().

Sources: [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:171-207](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10](), [site/src/pages/AIBridgePage/TokenBadges.tsx:1-10](), [site/src/pages/AIBridgePage/CostBadge.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/NetworkCallsTable.tsx:1-10]()

---

## 5. Key Code References

| Area | Key files / locations | Description |
|---|---|---|
| Price catalog | [coderd/aibridge/prices/data/prices.json:1-24]() | JSON file containing provider/model price fields (micro-dollars). |
| Price-generation overrides | [scripts/aibridgepricesgen/overrides.jq:1-7]() | JQ script for patching upstream model data before price generation. |
| Provider-name mapping | [scripts/aibridgepricesgen/overrides.jq:87-100]() | Logic for renaming upstream provider keys (e.g., `amazon-bedrock` to `bedrock`). |
| Model curation | [scripts/aibridgepricesgen/curation.json:1-62]() | JSON file providing curated model metadata like aliases and reasoning effort. |
| Generated model catalog | [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]() | Generated JSON file with model capabilities and costs (dollars per million tokens). |
| Session threads page view | [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:1-10]() | React component for displaying overall session and thread details. |
| Session summary table | [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:1-10]() | React component displaying high-level session metrics, including token usage and cost. |
| Session timeline | [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10]() | React component for a chronological view of events within a session. |
| Token badges | [site/src/pages/AIBridgePage/TokenBadges.tsx:1-10]() | React component for visualizing input, output, and cache token counts. |
| AI Provider configuration docs | [docs/ai-coder/ai-gateway/providers.md:1-10]() | Documentation on how to configure AI providers in AI Gateway. |
| AI Session audit docs | [docs/ai-coder/ai-gateway/audit.md:1-10]() | Documentation explaining concepts of sessions, threads, and agentic loops. |
| AI Gateway setup docs | [docs/ai-coder/ai-gateway/setup.md:1-10]() | Documentation on enabling and configuring AI Gateway. |
| AI Gateway monitoring docs | [docs/ai-coder/ai-gateway/monitoring.md:1-10]() | Documentation on Prometheus metrics for AI Gateway. |

Sources: [coderd/aibridge/prices/data/prices.json:1-24](), [scripts/aibridgepricesgen/overrides.jq:1-7](), [scripts/aibridgepricesgen/overrides.jq:87-100](), [scripts/aibridgepricesgen/curation.json:1-62](), [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10](), [site/src/pages/AIBridgePage/TokenBadges.tsx:1-10](), [docs/ai-coder/ai-gateway/providers.md:1-10](), [docs/ai-coder/ai-gateway/audit.md:1-10](), [docs/ai-coder/ai-gateway/setup.md:1-10](), [docs/ai-coder/ai-gateway/monitoring.md:1-10]()

---

## 6. Appendix: Natural Language to Code Entity Association Diagrams

### Diagram 1: Model pricing and metadata

This diagram illustrates the data flow for generating the model pricing and metadata. It shows how upstream data is processed through overrides and curation to produce the final price book and known models catalog.

```mermaid
flowchart TD
  Upstream["models.dev api.json"] --> Overrides["scripts/aibridgepricesgen/overrides.jq"]
  Curation["scripts/aibridgepricesgen/curation.json"] --> Generator["aibridgepricesgen"]
  Overrides --> Generator
  Generator --> Prices["coderd/aibridge/prices/data/prices.json"]
  Generator --> Models["site/src/modules/aiModels/knownModels/knownModelsGenerated.json"]
```

Sources: [scripts/aibridgepricesgen/overrides.jq:1-7](), [scripts/aibridgepricesgen/curation.json:1-16](), [coderd/aibridge/prices/data/prices.json:1-8](), [site/src/modules/aiModels/knownModels/knownModelsGenerated.json:1-15]()

### Diagram 2: Session spend-reporting UI

This diagram outlines the frontend components responsible for displaying AI Gateway session and spend information. It shows the hierarchy and data flow from the main page view to individual detail components.

```mermaid
flowchart TD
  SessionData["AIBridgeSessionThreadsResponse"] --> SessionThreadsPageView["site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx"]
  ThreadData["AIBridgeThread[]"] --> SessionThreadsPageView

  SessionThreadsPageView --> SessionSummaryTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx"]
  SessionThreadsPageView --> SessionTimeline["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx"]

  SessionSummaryTable --> TokenBadges["site/src/pages/AIBridgePage/TokenBadges.tsx"]
  SessionSummaryTable --> CostBadge["site/src/pages/AIBridgePage/CostBadge.tsx"]

  SessionTimeline --> PromptTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx"]
  SessionTimeline --> ToolCallTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx"]
  SessionTimeline --> AgenticLoopTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx"]
  SessionTimeline --> NetworkCallsTable["site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/NetworkCallsTable.tsx"]
```

Sources: [site/src/pages/AIBridgePage/SessionThreadsPage/SessionThreadsPageView.tsx:171-207](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionSummaryTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx:1-10](), [site/src/pages/AIBridgePage/TokenBadges.tsx:1-10](), [site/src/pages/AIBridgePage/CostBadge.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/PromptTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/ToolCallTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/AgenticLoopTable.tsx:1-10](), [site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/NetworkCallsTable.tsx:1-10]()

---

# Page: Web Frontend (site/)

# Web Frontend (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinedocs/lib/coderGithubAlert.ts](offlinedocs/lib/coderGithubAlert.ts)
- [offlinedocs/package.json](offlinedocs/package.json)
- [offlinedocs/pnpm-lock.yaml](offlinedocs/pnpm-lock.yaml)
- [offlinedocs/pnpm-workspace.yaml](offlinedocs/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/apidocgen/package.json](scripts/apidocgen/package.json)
- [scripts/apidocgen/pnpm-lock.yaml](scripts/apidocgen/pnpm-lock.yaml)
- [scripts/apidocgen/pnpm-workspace.yaml](scripts/apidocgen/pnpm-workspace.yaml)
- [scripts/modeloptionsgen/main.go](scripts/modeloptionsgen/main.go)
- [site/.knip.jsonc](site/.knip.jsonc)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)
- [site/scripts/check-compiler.mjs](site/scripts/check-compiler.mjs)
- [site/scripts/check-compiler.test.mjs](site/scripts/check-compiler.test.mjs)
- [site/src/api/chatModelOptions.ts](site/src/api/chatModelOptions.ts)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts](site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts)
- [site/vite.config.mts](site/vite.config.mts)

</details>



## Purpose and Scope

The `site/` directory contains Coder’s React and TypeScript web dashboard. This page maps the frontend’s build and validation setup to the dashboard’s major feature areas; the child pages cover implementation details. [site/package.json:1-38]()

Sources: [site/package.json:1-38]()

---

## Build Tooling and Environment

The frontend uses Vite for development and production builds, with React and Tailwind CSS plugins. The Vite configuration also sets up TypeScript checking, optional profiling builds, and separate output entries for the application and service worker. [site/vite.config.mts:1-10](), [site/vite.config.mts:12-38](), [site/vite.config.mts:49-83]()

The `site/` package declares pnpm as its package manager and provides scripts for development, builds, tests, and checks. Its lint pipeline combines Biome, Oxlint, TypeScript checking, circular-dependency checking, React Compiler diagnostics, and Knip. For details, see [Frontend Build, Tooling and Theming](#7.1). [site/package.json:7-37]()

Sources: [site/vite.config.mts:1-10](), [site/vite.config.mts:12-38](), [site/vite.config.mts:49-83](), [site/package.json:7-37]()

---

## Routing and Layout

The frontend package depends on React Router and TanStack React Query, which are part of the broader routing and server-state layer. The supplied files do not show the route definitions or dashboard layout, so this page leaves those implementation details to [API Client, Queries and Routing](#7.2). [site/package.json:93-100]()

Sources: [site/package.json:93-100]()

---

## API Layer and Data Fetching

The package includes Axios and TanStack React Query, indicating the libraries available for HTTP communication and client-side server-state management. Generated API types, the API wrapper, query factories, and routing are covered in [API Client, Queries and Routing](#7.2). [site/package.json:61-68](), [site/package.json:94-100]()

Sources: [site/package.json:61-68](), [site/package.json:94-100]()

---

## Feature Areas Overview

The frontend’s package dependencies include libraries used for varied interactive experiences, including Lexical, Monaco, xterm, and noVNC. The detailed organization of these experiences belongs in the feature-area child pages. [site/package.json:55-67]()

| Area | What to explore |
|---|---|
| Agents UI | Chat experience, input, conversation timeline, and tool renderers. See [Agents UI (Chat Experience)](#7.3). |
| Workspaces and templates | Workspace management and template editing. See [Workspace and Template UI](#7.4). |
| Administration and shared UI | Settings, AI configuration, and reusable components. See [Admin, AI Settings and Shared Components](#7.5). |

Sources: [site/package.json:55-67]()

---

## Frontend Build and Feature Relationship

The diagram connects user-facing feature areas to named frontend tooling and package entities. It is an orientation map, not a depiction of route wiring. [site/package.json:7-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:49-83]()

```mermaid
flowchart LR
  package["site/package.json"] --> scripts["build / dev / test / lint"]
  scripts --> vite["site/vite.config.mts"]
  vite --> react["react()"]
  vite --> tailwind["tailwindcss()"]
  vite --> checker["checker({ typescript: true })"]
  vite --> output["site/out"]
  package --> areas["Dashboard feature areas"]
  areas --> agents["Agents UI — see #7.3"]
  areas --> workspaces["Workspace and Template UI — see #7.4"]
  areas --> admin["Admin and Shared Components — see #7.5"]
```

Sources: [site/package.json:7-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:49-83]()

---

## Natural Language to Code Entity Map

This map associates the concepts of frontend development and validation with the package scripts and configuration names used in the codebase. [site/package.json:8-37](), [site/vite.config.mts:31-47](), [site/vite.config.mts:187-210]()

```mermaid
flowchart TB
  development["Run the dashboard locally"] --> dev["site/package.json: dev"]
  production["Build dashboard assets"] --> build["site/package.json: build"]
  build --> vitebuild["vite build"]
  quality["Check frontend code"] --> lint["site/package.json: lint"]
  lint --> biome["lint:check"]
  lint --> oxlint["lint:oxlint"]
  lint --> types["lint:types"]
  lint --> compiler["lint:compiler"]
  testing["Run frontend tests"] --> test["site/package.json: test"]
  test --> vitest["Vitest unit project"]
  vitest --> config["site/vite.config.mts: test.projects"]
```

Sources: [site/package.json:8-37](), [site/vite.config.mts:187-210]()

---

## Child Pages

- [Frontend Build, Tooling and Theming](#7.1) — Vite configuration, pnpm, compiler checks, linting, theming, icons, and embedding.
- [API Client, Queries and Routing](#7.2) — API wrapper, generated types, React Query, router, dashboard layout, and navigation.
- [Agents UI (Chat Experience)](#7.3) — Chat page and views, editor and attachments, timeline, tool renderers, store, sidebar, and filters.
- [Workspace and Template UI](#7.4) — Workspace and template pages, lists, filters, build timings, creation, and version editing.
- [Admin, AI Settings and Shared Components](#7.5) — Deployment and organization settings, AI configuration, AI Bridge views, license banner, and shared components.

Sources: [site/package.json:8-37](), [site/vite.config.mts:31-38](), [site/vite.config.mts:187-210]()

---

# Page: Frontend Build, Tooling and Theming

# Frontend Build, Tooling and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [biome.jsonc](biome.jsonc)
- [coderd/cachecompress/LICENSE](coderd/cachecompress/LICENSE)
- [coderd/cachecompress/compress.go](coderd/cachecompress/compress.go)
- [coderd/cachecompress/compress_internal_test.go](coderd/cachecompress/compress_internal_test.go)
- [docs/images/k8s.svg](docs/images/k8s.svg)
- [docs/user-guides/user-secrets.md](docs/user-guides/user-secrets.md)
- [offlinedocs/lib/coderGithubAlert.ts](offlinedocs/lib/coderGithubAlert.ts)
- [offlinedocs/package.json](offlinedocs/package.json)
- [offlinedocs/pnpm-lock.yaml](offlinedocs/pnpm-lock.yaml)
- [offlinedocs/pnpm-workspace.yaml](offlinedocs/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/apidocgen/package.json](scripts/apidocgen/package.json)
- [scripts/apidocgen/pnpm-lock.yaml](scripts/apidocgen/pnpm-lock.yaml)
- [scripts/apidocgen/pnpm-workspace.yaml](scripts/apidocgen/pnpm-workspace.yaml)
- [scripts/modeloptionsgen/main.go](scripts/modeloptionsgen/main.go)
- [site/.knip.jsonc](site/.knip.jsonc)
- [site/.oxlintrc.jsonc](site/.oxlintrc.jsonc)
- [site/bin.go](site/bin.go)
- [site/biome.jsonc](site/biome.jsonc)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)
- [site/scripts/check-compiler.mjs](site/scripts/check-compiler.mjs)
- [site/scripts/check-compiler.test.mjs](site/scripts/check-compiler.test.mjs)
- [site/site.go](site/site.go)
- [site/site_test.go](site/site_test.go)
- [site/src/api/chatModelOptions.ts](site/src/api/chatModelOptions.ts)
- [site/src/api/queries/userSecrets.ts](site/src/api/queries/userSecrets.ts)
- [site/src/components/MultiSelectCombobox/MultiSelectCombobox.stories.tsx](site/src/components/MultiSelectCombobox/MultiSelectCombobox.stories.tsx)
- [site/src/components/MultiSelectCombobox/MultiSelectCombobox.tsx](site/src/components/MultiSelectCombobox/MultiSelectCombobox.tsx)
- [site/src/modules/workspaces/DynamicParameter/DynamicParameter.stories.tsx](site/src/modules/workspaces/DynamicParameter/DynamicParameter.stories.tsx)
- [site/src/modules/workspaces/DynamicParameter/DynamicParameter.test.tsx](site/src/modules/workspaces/DynamicParameter/DynamicParameter.test.tsx)
- [site/src/modules/workspaces/DynamicParameter/DynamicParameter.tsx](site/src/modules/workspaces/DynamicParameter/DynamicParameter.tsx)
- [site/src/pages/AIBridgePage/JsonPrettyPrinter.stories.tsx](site/src/pages/AIBridgePage/JsonPrettyPrinter.stories.tsx)
- [site/src/pages/AIBridgePage/JsonPrettyPrinter.tsx](site/src/pages/AIBridgePage/JsonPrettyPrinter.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/SecretDialog.tsx](site/src/pages/UserSettingsPage/SecretsPage/SecretDialog.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/SecretsPage.tsx](site/src/pages/UserSettingsPage/SecretsPage/SecretsPage.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/SecretsPageView.stories.tsx](site/src/pages/UserSettingsPage/SecretsPage/SecretsPageView.stories.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/SecretsPageView.tsx](site/src/pages/UserSettingsPage/SecretsPage/SecretsPageView.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/SecretsTable.tsx](site/src/pages/UserSettingsPage/SecretsPage/SecretsTable.tsx)
- [site/src/pages/UserSettingsPage/SecretsPage/secretForm.test.ts](site/src/pages/UserSettingsPage/SecretsPage/secretForm.test.ts)
- [site/src/pages/UserSettingsPage/SecretsPage/secretForm.ts](site/src/pages/UserSettingsPage/SecretsPage/secretForm.ts)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts](site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts)
- [site/src/theme/deprecatedIcons.ts](site/src/theme/deprecatedIcons.ts)
- [site/src/theme/externalImages.ts](site/src/theme/externalImages.ts)
- [site/src/theme/icons.json](site/src/theme/icons.json)
- [site/static/error.html](site/static/error.html)
- [site/static/icon/amp.svg](site/static/icon/amp.svg)
- [site/static/icon/anthropic.svg](site/static/icon/anthropic.svg)
- [site/static/icon/apple.svg](site/static/icon/apple.svg)
- [site/static/icon/centos.svg](site/static/icon/centos.svg)
- [site/static/icon/delta.svg](site/static/icon/delta.svg)
- [site/static/icon/devcontainers.svg](site/static/icon/devcontainers.svg)
- [site/static/icon/devin.svg](site/static/icon/devin.svg)
- [site/static/icon/gemini-monochrome.svg](site/static/icon/gemini-monochrome.svg)
- [site/static/icon/k8s.svg](site/static/icon/k8s.svg)
- [site/static/icon/linear.svg](site/static/icon/linear.svg)
- [site/static/icon/nixos-rainbow.svg](site/static/icon/nixos-rainbow.svg)
- [site/static/icon/nixos-trans.svg](site/static/icon/nixos-trans.svg)
- [site/static/icon/opencode.svg](site/static/icon/opencode.svg)
- [site/static/icon/openrouter.svg](site/static/icon/openrouter.svg)
- [site/static/icon/sourcegraph-amp.svg](site/static/icon/sourcegraph-amp.svg)
- [site/static/icon/xum.svg](site/static/icon/xum.svg)
- [site/static/oauth2allow.html](site/static/oauth2allow.html)
- [site/vite.config.mts](site/vite.config.mts)

</details>



## Purpose and scope

This page describes the `site/` frontend’s build and development configuration, package management, React Compiler checks, lint and type-check commands, theme-aware image handling, and the Go `site` HTTP handler’s relationship to frontend assets. The available source excerpts document the Vite build and serving configuration, the Tailwind entry stylesheet, and the full asset-filesystem construction path. [site/vite.config.mts:1-38]() [site/package.json:1-40]() [site/site.go:47-59]() [site/site.go:93-143]()

Sources: [site/vite.config.mts:1-38](), [site/package.json:1-40](), [site/site.go:47-59](), [site/site.go:93-143]()

---

## 1. Overview

The frontend package is named `@coder/coder`, is private, and pins `pnpm@12.16.1` as its package manager. Its scripts use Vite for development and production builds, Biome for checks and formatting, and a composite `lint` command that runs Biome, Oxlint, TypeScript, circular-dependency analysis, React Compiler checks, and Knip. [site/package.json:1-24]()

Vite combines Tailwind’s Vite plugin, the React plugin, Babel with the React Compiler preset, and a TypeScript checker. The build has an HTML entry and a separate service-worker entry; it emits the service worker as `serviceWorker.js` and places other entry bundles under `assets/`. [site/vite.config.mts:1-10]() [site/vite.config.mts:31-38]() [site/vite.config.mts:49-83]()

The icon catalog is a JSON list of filenames, while `externalImages.ts` defines theme-specific filter modes and default mode parameters for selected built-in icon URLs. The Go `site` package embeds two small HTML pages directly; its main static-file handler receives a filesystem through `Options.SiteFS`. [site/src/theme/icons.json:1-161]() [site/src/theme/externalImages.ts:1-54]() [site/src/theme/externalImages.ts:91-108]() [site/site.go:47-59]() [site/site.go:74-91]()

Sources: [site/package.json:1-40](), [site/vite.config.mts:1-10](), [site/vite.config.mts:31-38](), [site/vite.config.mts:49-83](), [site/src/theme/icons.json:1-161](), [site/src/theme/externalImages.ts:1-54](), [site/src/theme/externalImages.ts:91-108](), [site/site.go:47-59](), [site/site.go:74-91]()

---

## 2. Vite Configuration and Build

### 2.1 Build tool and output

`site/vite.config.mts` defines the Vite configuration with `defineConfig` from `vitest/config`. Its plugin list includes `tailwindcss()`, `react()`, Babel configured with the React Compiler preset, and `vite-plugin-checker` with TypeScript checking enabled. [site/vite.config.mts:1-10]() [site/vite.config.mts:31-38]() [site/vite.config.mts:49-50]()

The build uses `site/static` as `publicDir` and writes to `site/out`. `emptyOutDir` is disabled so the build does not remove the existing `/bin` folder and `GITKEEP` files. Source maps are enabled only for profiling builds; setting `CODER_REACT_PROFILING=true` enables profiling mode and source maps. In profiling mode, `react-dom/client` is aliased to `react-dom/profiling`. [site/vite.config.mts:12-16]() [site/vite.config.mts:49-58]() [site/vite.config.mts:178-186]()

The Rollup-compatible build configuration has two inputs: `index.html` and `src/serviceWorker.ts`. The service worker is emitted as `serviceWorker.js`; other entry bundles use hashed filenames under `assets/`. Code-splitting groups are explicitly named for Monaco, xterm, emoji-mart, and Radix UI. [site/vite.config.mts:59-83]()

When `STATS` is set, the config adds the visualizer plugin and writes a gzip-size report to `./stats/index.html`. The build script sets `NODE_ENV=production` before invoking `vite build`; the `stats` script sets `STATS=true` and runs that build. [site/vite.config.mts:40-47]() [site/package.json:8-9]() [site/package.json:36-36]()

| Concern | Configuration or entry point | Effect |
|---|---|---|
| CSS framework integration | `tailwindcss()` | Adds the Tailwind Vite plugin. [site/vite.config.mts:31-38]() |
| React and compiler transform | `react()` and Babel `compilerPreset` | Applies the React plugin and compiler preset. [site/vite.config.mts:31-38]() |
| Type checking during Vite use | `checker({ typescript: true })` | Enables TypeScript checking through the Vite checker plugin. [site/vite.config.mts:31-38]() |
| Build destination | `outDir: .../out` | Writes build output to `site/out`. [site/vite.config.mts:49-58]() |
| Static public files | `publicDir: .../static` | Uses `site/static` as Vite’s public directory. [site/vite.config.mts:49-55]() |
| Large dependency chunks | `monaco`, `xterm`, `emoji-mart`, `radix-ui` | Names code-splitting groups for those dependencies. [site/vite.config.mts:73-80]() |

Sources: [site/vite.config.mts:1-16](), [site/vite.config.mts:31-47](), [site/vite.config.mts:49-83](), [site/vite.config.mts:178-186](), [site/package.json:8-9](), [site/package.json:36-36]()

### 2.2 Development server and backend proxy

The development server listens on port `8080` by default, or on the numeric value of `PORT` when provided. It returns a fixed CSRF cookie in development; the configuration comments explain that the production Go server generates this cookie, while Vite uses a static value to replicate the behavior locally. [site/vite.config.mts:90-103]()

Unless `VITEST` is set, Vite proxies requests to `CODER_HOST` or, by default, `http://localhost:3000`. The proxy includes `/api` with WebSocket support, plus routes for `/swagger`, `/healthz`, and `/serviceWorker.js`; a catch-all `"//"` proxy is also configured. The `/api` proxy can forward `CODER_SESSION_TOKEN` as the `Coder-Session-Token` header. For development WebSocket requests it also sets the `origin` header to the configured Coder host and logs socket errors. [site/vite.config.mts:104-165]()

When `VITEST` is set, the proxy is disabled. The configuration comments state that this avoids test runs keeping the Node process alive through retry sockets when no `coderd` is running. The dependency optimizer explicitly pre-bundles `@tanstack/react-query-devtools` to avoid a late dependency re-optimization during a Vite session. [site/vite.config.mts:104-109]() [site/vite.config.mts:168-177]()

Sources: [site/vite.config.mts:90-103](), [site/vite.config.mts:104-165](), [site/vite.config.mts:168-177]()

---

## 3. pnpm Workspaces and Dependency Management

`site/package.json` declares the frontend as `@coder/coder`, marks it private, and pins the package manager to `pnpm@12.16.1`. The supplied `site/pnpm-lock.yaml` uses lockfile version 9 and enables automatic peer-dependency installation. The available excerpts identify the `site` package and its lockfile; they do not show the repository’s workspace declaration, so this page does not infer workspace membership from those files alone. [site/package.json:1-7]() [site/pnpm-lock.yaml:1-6]()

The package defines the `#/*` import alias as `./src/*`. Its dependencies include React and React DOM 19, React Router 7, TanStack React Query 5 through the `react-query` alias, and Lucide React icons. The package manifest also lists Tailwind CSS, the Tailwind Vite plugin, Vite, TypeScript, Biome, Oxlint, Knip, and the React Compiler Babel plugin among development dependencies. [site/package.json:39-41]() [site/package.json:42-117]() [site/package.json:119-179]()

The lockfile records resolved package versions and dependency relationships for the site importer. For example, it records React and React DOM 19.3.1 and the `react-query` alias resolving to `@tanstack/react-query` 5.82.0. [site/pnpm-lock.yaml:176-188]() [site/pnpm-lock.yaml:213-215]()

Sources: [site/package.json:1-7](), [site/package.json:39-41](), [site/package.json:42-117](), [site/package.json:119-179](), [site/pnpm-lock.yaml:1-6](), [site/pnpm-lock.yaml:176-188](), [site/pnpm-lock.yaml:213-215]()

---

## 4. React Compiler Checks and Linting

### 4.1 React Compiler integration and checks

The Vite configuration creates `compilerPreset` with `reactCompilerPreset()`, then narrows its Rolldown filter to four source areas: `src/modules/aiModels/`, `src/pages/AgentsPage/`, `src/pages/AIBridgePage/`, and `src/pages/TemplateBuilder/`. A comment explicitly says to keep this filter in sync with `targetDirs` in `scripts/check-compiler.mjs`. Babel applies the resulting preset as part of the Vite plugin list. [site/vite.config.mts:17-29]() [site/vite.config.mts:31-38]()

The package’s `lint` script runs `lint:compiler`, which executes `node scripts/check-compiler.mjs`. The script itself is not included in the supplied file contents, so its validation details and how it compares compiler output cannot be established here. [site/package.json:16-18]()

Sources: [site/vite.config.mts:17-38](), [site/package.json:16-18]()

### 4.2 Linting, formatting, and type checking

The package’s quality checks are composed from distinct commands. `check` runs `biome check --error-on-warnings .`; `format` writes formatting changes, while `format:check` checks formatting without writing. The `lint` script chains Biome linting, Oxlint, TypeScript, circular-dependency analysis, the compiler check, and Knip. [site/package.json:8-24]()

| Command | Configured operation |
|---|---|
| `pnpm check` | Runs Biome checks and treats warnings as errors. [site/package.json:8-12]() |
| `pnpm lint:check` | Runs Biome linting with warnings treated as errors. [site/package.json:16-19]() |
| `pnpm lint:oxlint` | Runs Oxlint with warnings denied. [site/package.json:16-20]() |
| `pnpm lint:types` | Runs `tsc -p .`. [site/package.json:21-24]() |
| `pnpm lint:circular-deps` | Runs `dpdm` against `./src/App.tsx`. [site/package.json:20-22]() |
| `pnpm lint:compiler` | Runs `scripts/check-compiler.mjs`. [site/package.json:16-18]() |
| `pnpm lint:knip` | Runs Knip directly; the composite `lint` command also invokes `knip`. [site/package.json:16-24]() |
| `pnpm test` | Runs Vitest’s `unit` project. [site/package.json:32-35]() |

The root `biome.jsonc` enables Git-based VCS integration and excludes lockfiles and `static/*.html` from its file set. Its rules assign some concerns to Oxlint instead—for example, selected accessibility and correctness checks are disabled in Biome where the configuration says Oxlint owns the corresponding rule. It also enables Tailwind CSS directives in the CSS parser. [biome.jsonc:1-13]() [biome.jsonc:15-40]() [biome.jsonc:101-107]()

Oxlint enables the TypeScript, Unicorn, Oxc, React, JSX accessibility, and Vitest plugins. Its supplied rules include accessibility checks, React hook rules, correctness checks, security rules such as `no-eval` and `no-script-url`, and style rules. The package invokes it with `--deny-warnings`. [site/.oxlintrc.jsonc:1-4]() [site/.oxlintrc.jsonc:5-35]() [site/.oxlintrc.jsonc:64-116]() [site/package.json:16-20]()

Sources: [site/package.json:8-24](), [site/package.json:32-35](), [biome.jsonc:1-13](), [biome.jsonc:15-40](), [biome.jsonc:101-107](), [site/.oxlintrc.jsonc:1-4](), [site/.oxlintrc.jsonc:5-35](), [site/.oxlintrc.jsonc:64-116]()

---

## 5. Theming: Tailwind CSS and Icons

### 5.1 Tailwind CSS integration

The frontend’s Vite plugin list includes `@tailwindcss/vite`, and the package lists `tailwindcss` and `@tailwindcss/vite` as development dependencies. Biome’s CSS parser is configured to allow Tailwind directives. The main CSS entrypoint `site/src/index.css` imports `tailwindcss` and `tw-animate-css`, and applies `@tailwindcss/typography` as a plugin. It defines custom variants for `dark` and `hover`, and declares a theme with custom properties for fonts, icon sizes, text sizes, radii, and a comprehensive set of color variables for content, surfaces, borders, overlays, inputs, rings, highlights, syntax, and Git status. It also defines keyframe animations for spinners and progress bars. [site/vite.config.mts:1-5]() [site/vite.config.mts:31-38]() [site/package.json:119-179]() [biome.jsonc:101-107]()

Sources: [site/vite.config.mts:1-5](), [site/vite.config.mts:31-38](), [site/package.json:119-179](), [biome.jsonc:101-107]()

### 5.2 Icon catalog and theme-aware external images

`site/src/theme/icons.json` is a filename catalog of built-in icons, including SVG and PNG entries. The provided portion includes provider, editor, operating-system, and infrastructure names such as `anthropic.svg`, `github.svg`, `vscode`-related icons, `aws.svg`, and `k8s.svg`. [site/src/theme/icons.json:1-40]() [site/src/theme/icons.json:41-90]() [site/src/theme/icons.json:91-161]()

`ExternalImageModeStyles` defines four modes: `monochrome`, `fullcolor`, `whiteWithColor`, and `blackWithColor`. The dark-theme defaults brighten monochrome images and invert black artwork where needed; the light-theme defaults darken monochrome images and invert white artwork where needed. Full-color images are left unchanged in both theme sets. [site/src/theme/externalImages.ts:1-30]() [site/src/theme/externalImages.ts:33-53]()

`parseImageParameters` reads image URL query parameters and selects a mode. The optional `brightness` parameter is accepted only when it matches the numeric multiplier pattern in `multiplier`; `parseInvertFilterParameters` appends a brightness filter only when the chosen mode has base styles. `getExternalImageStylesFromUrl` safely returns no special styles for missing or invalid URLs, uses query parameters when present, and otherwise consults `defaultParametersForBuiltinIcons` for same-origin built-in icon paths. [site/src/theme/externalImages.ts:55-89]() [site/src/theme/externalImages.ts:91-143]()

The default map associates selected `/icon/...` paths with a mode, such as `monochrome`, `whiteWithColor`, or `blackWithColor`; some entries also specify brightness. Those defaults apply only when the URL has no explicit search string and its path is present in the map. [site/src/theme/externalImages.ts:110-143]() [site/src/theme/externalImages.ts:145-196]()

| Theme concern | Code entity | Role |
|---|---|---|
| Available built-in image names | `icons.json` | Lists icon filenames. [site/src/theme/icons.json:1-161]() |
| Theme filter definitions | `forDarkThemes`, `forLightThemes` | Supplies CSS filters for the supported image modes. [site/src/theme/externalImages.ts:33-53]() |
| URL parameter handling | `parseImageParameters` | Chooses a mode from image query parameters. [site/src/theme/externalImages.ts:91-108]() |
| Built-in icon defaults | `defaultParametersForBuiltinIcons` | Supplies default modes for listed built-in icon paths. [site/src/theme/externalImages.ts:145-196]() |

Sources: [site/src/theme/icons.json:1-161](), [site/src/theme/externalImages.ts:1-30](), [site/src/theme/externalImages.ts:33-53](), [site/src/theme/externalImages.ts:55-89](), [site/src/theme/externalImages.ts:91-143](), [site/src/theme/externalImages.ts:145-196]()

---

## 6. Go `site` Handler and Frontend Assets

### 6.1 Initialization and asset serving

The Go package `site` embeds `static/error.html` and `static/oauth2allow.html` as strings. Its comments distinguish these small embedded pages from the larger site filesystem: `Options` accepts a `SiteFS fs.FS`, and `New` parses HTML files from that filesystem, initializes a binary handler, and registers `/bin/` and the remaining filesystem through an HTTP file server. The shown code therefore documents the handler’s filesystem interface and the two embedded HTML files, but does not establish how the production frontend build is packaged into or supplied as `SiteFS`. [site/site.go:47-59]() [site/site.go:74-91]() [site/site.go:93-129]()

During initialization, `New` serializes `BuildInfo` to JSON and HTML-escapes it for later use, then attempts to parse `install.sh` from `SiteFS`. An install-script parse failure is logged as a warning rather than returned as an error. [site/site.go:130-142]()

`Handler.ServeHTTP` processes secure headers, derives the requested file path, and builds template state containing a request CSRF token, build information, and the documentation URL. It first tries to serve a matching HTML template. Subsequent routing serves binaries directly, serves existing assets and icons with immutable caching when `ShouldCacheFile` permits, and handles the preprocessed `install.sh` response. [site/site.go:163-180]() [site/site.go:183-209]()

Sources: [site/site.go:47-59](), [site/site.go:74-91](), [site/site.go:93-142](), [site/site.go:163-209]()

---

## 7. Architecture Diagrams

### Diagram: Frontend build and tooling mapped to code entities

The diagram associates build, package, quality-check, and icon-handling concepts with the concrete configuration files and named functions in the repository. [site/vite.config.mts:17-38]() [site/package.json:8-24]() [biome.jsonc:1-13]() [site/.oxlintrc.jsonc:1-4]() [site/src/theme/externalImages.ts:91-108]()

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Build["Vite build and plugins"]
    Compiler["React Compiler target areas"]
    Package["pnpm package scripts and dependencies"]
    Biome["Biome checks and formatting"]
    Oxlint["Oxlint rules"]
    ThemeImages["Theme-aware icon image styles"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    ViteConfig["site/vite.config.mts"]
    CompilerPreset["compilerPreset"]
    PackageJson["site/package.json"]
    BiomeConfig["biome.jsonc"]
    OxlintConfig["site/.oxlintrc.jsonc"]
    ParseImage["parseImageParameters"]
    ExternalStyles["forDarkThemes and forLightThemes"]
  end

  Build --> ViteConfig
  Compiler --> CompilerPreset
  CompilerPreset --> ViteConfig
  Package --> PackageJson
  Biome --> BiomeConfig
  Oxlint --> OxlintConfig
  ThemeImages --> ParseImage
  ParseImage --> ExternalStyles
```

Sources: [site/vite.config.mts:17-38](), [site/package.json:8-24](), [biome.jsonc:1-13](), [site/.oxlintrc.jsonc:1-4](), [site/src/theme/externalImages.ts:33-53](), [site/src/theme/externalImages.ts:91-108]()

### Diagram: Vite development requests and Go site handler

This diagram connects Vite’s development proxy configuration to its backend target and maps the Go handler’s initialization and request-serving flow to `Options`, `New`, and `Handler.ServeHTTP`. The Vite proxy is a development configuration; the Go handler’s `SiteFS` source is not shown in the supplied excerpt. [site/vite.config.mts:90-165]() [site/site.go:74-91]() [site/site.go:93-142]() [site/site.go:163-209]()

```mermaid
graph TD
  Browser["Browser"]
  ViteServer["Vite development server"]
  ProxyApi["Vite proxy /api"]
  ProxyStatic["Vite proxies /swagger /healthz /serviceWorker.js"]
  CoderHost["CODER_HOST or localhost:3000"]
  Options["site.Options with SiteFS"]
  New["site.New"]
  Handler["site.Handler"]
  ServeHTTP["Handler.ServeHTTP"]
  Templates["HTML template handling"]
  FileServer["http.FileServer with OnlyFiles"]
  Assets["assets and icon paths"]
  Bin["/bin/ handler"]

  Browser --> ViteServer
  ViteServer --> ProxyApi
  ViteServer --> ProxyStatic
  ProxyApi --> CoderHost
  ProxyStatic --> CoderHost
  Options --> New
  New --> Handler
  Handler --> ServeHTTP
  ServeHTTP --> Templates
  ServeHTTP --> FileServer
  FileServer --> Assets
  ServeHTTP --> Bin
```

Sources: [site/vite.config.mts:90-165](), [site/site.go:74-91](), [site/site.go:93-142](), [site/site.go:163-209]()

---

## Key Files and Locations

| Aspect | File | Role |
|---|---|---|
| Vite and Vitest configuration | `site/vite.config.mts` | Defines plugins, compiler filtering, build entries, output, dev server proxies, dependency optimization, and test configuration. [site/vite.config.mts:1-38]() [site/vite.config.mts:49-83]() [site/vite.config.mts:90-177]() |
| Frontend package scripts and dependencies | `site/package.json` | Declares the package manager, scripts, import alias, dependencies, and development dependencies. [site/package.json:1-24]() [site/package.json:39-41]() [site/package.json:42-179]() |
| Frontend dependency lockfile | `site/pnpm-lock.yaml` | Records lockfile settings and resolved dependencies for the site importer. [site/pnpm-lock.yaml:1-18]() |
| Biome rules | `biome.jsonc` | Configures file inclusion, lint rules, restricted imports, and Tailwind CSS directive parsing. [biome.jsonc:1-13]() [biome.jsonc:15-40]() [biome.jsonc:101-107]() |
| Oxlint rules | `site/.oxlintrc.jsonc` | Configures Oxlint plugins and lint rules, including accessibility, correctness, security, and style rules. [site/.oxlintrc.jsonc:1-35]() [site/.oxlintrc.jsonc:64-116]() |
| React Compiler check command | `site/package.json` | Runs `scripts/check-compiler.mjs` as `lint:compiler`. [site/package.json:16-18]() |
| Icon catalog | `site/src/theme/icons.json` | Lists built-in icon filenames. [site/src/theme/icons.json:1-161]() |
| Theme-aware image styles | `site/src/theme/externalImages.ts` | Defines theme modes, query parsing, and defaults for built-in icon paths. [site/src/theme/externalImages.ts:1-53]() [site/src/theme/externalImages.ts:91-196]() |
| Go site handler | `site/site.go` | Embeds two HTML pages and initializes the handler that serves templates, binaries, and files from `SiteFS`. [site/site.go:47-59]() [site/site.go:93-142]() [site/site.go:163-209]()
| Tailwind CSS entrypoint | `site/src/index.css` | Imports Tailwind, defines custom variants, and declares theme variables for fonts, sizes, radii, colors, and animations. |

Sources: [site/vite.config.mts:1-38](), [site/vite.config.mts:49-83](), [site/vite.config.mts:90-177](), [site/package.json:1-24](), [site/package.json:39-179](), [site/pnpm-lock.yaml:1-18](), [biome.jsonc:1-40](), [biome.jsonc:101-107](), [site/.oxlintrc.jsonc:1-116](), [site/src/theme/icons.json:1-161](), [site/src/theme/externalImages.ts:1-196](), [site/site.go:47-59](), [site/site.go:93-142](), [site/site.go:163-209]()

---

# Page: API Client, Queries and Routing

# API Client, Queries and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/permissions.json](site/permissions.json)
- [site/src/api/api.ts](site/src/api/api.ts)
- [site/src/api/queries/chats.test.ts](site/src/api/queries/chats.test.ts)
- [site/src/api/queries/chats.ts](site/src/api/queries/chats.ts)
- [site/src/components/AnimatedIcons/Check.tsx](site/src/components/AnimatedIcons/Check.tsx)
- [site/src/components/Badge/PresetBadges.stories.tsx](site/src/components/Badge/PresetBadges.stories.tsx)
- [site/src/components/Badge/PresetBadges.tsx](site/src/components/Badge/PresetBadges.tsx)
- [site/src/components/CodeExample/CodeExample.stories.tsx](site/src/components/CodeExample/CodeExample.stories.tsx)
- [site/src/components/CodeExample/CodeExample.tsx](site/src/components/CodeExample/CodeExample.tsx)
- [site/src/components/ContextMenu/ContextMenu.tsx](site/src/components/ContextMenu/ContextMenu.tsx)
- [site/src/components/CopyButton/CopyButton.tsx](site/src/components/CopyButton/CopyButton.tsx)
- [site/src/components/Logs/LogLine.stories.tsx](site/src/components/Logs/LogLine.stories.tsx)
- [site/src/components/Popover/Popover.tsx](site/src/components/Popover/Popover.tsx)
- [site/src/hooks/useClickable.ts](site/src/hooks/useClickable.ts)
- [site/src/hooks/useClipboard.test.tsx](site/src/hooks/useClipboard.test.tsx)
- [site/src/hooks/useClipboard.ts](site/src/hooks/useClipboard.ts)
- [site/src/modules/dashboard/Navbar/DeploymentDropdown.tsx](site/src/modules/dashboard/Navbar/DeploymentDropdown.tsx)
- [site/src/modules/dashboard/Navbar/MobileMenu.stories.tsx](site/src/modules/dashboard/Navbar/MobileMenu.stories.tsx)
- [site/src/modules/dashboard/Navbar/MobileMenu.tsx](site/src/modules/dashboard/Navbar/MobileMenu.tsx)
- [site/src/modules/dashboard/Navbar/Navbar.tsx](site/src/modules/dashboard/Navbar/Navbar.tsx)
- [site/src/modules/dashboard/Navbar/NavbarView.stories.tsx](site/src/modules/dashboard/Navbar/NavbarView.stories.tsx)
- [site/src/modules/dashboard/Navbar/NavbarView.tsx](site/src/modules/dashboard/Navbar/NavbarView.tsx)
- [site/src/modules/dashboard/Navbar/UserDropdown/UserDropdown.stories.tsx](site/src/modules/dashboard/Navbar/UserDropdown/UserDropdown.stories.tsx)
- [site/src/modules/dashboard/Navbar/UserDropdown/UserDropdown.tsx](site/src/modules/dashboard/Navbar/UserDropdown/UserDropdown.tsx)
- [site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownAISpend.tsx](site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownAISpend.tsx)
- [site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownContent.test.tsx](site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownContent.test.tsx)
- [site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownContent.tsx](site/src/modules/dashboard/Navbar/UserDropdown/UserDropdownContent.tsx)
- [site/src/modules/management/AISettingsSidebar.test.tsx](site/src/modules/management/AISettingsSidebar.test.tsx)
- [site/src/modules/management/AISettingsSidebar.tsx](site/src/modules/management/AISettingsSidebar.tsx)
- [site/src/modules/management/AISettingsSidebarView.stories.tsx](site/src/modules/management/AISettingsSidebarView.stories.tsx)
- [site/src/modules/management/AISettingsSidebarView.tsx](site/src/modules/management/AISettingsSidebarView.tsx)
- [site/src/modules/permissions/index.ts](site/src/modules/permissions/index.ts)
- [site/src/modules/permissions/organizations.ts](site/src/modules/permissions/organizations.ts)
- [site/src/modules/resources/AgentExternal.stories.tsx](site/src/modules/resources/AgentExternal.stories.tsx)
- [site/src/pages/AISettingsPage/AISettingsIndexRedirect.test.tsx](site/src/pages/AISettingsPage/AISettingsIndexRedirect.test.tsx)
- [site/src/pages/AISettingsPage/AISettingsIndexRedirect.tsx](site/src/pages/AISettingsPage/AISettingsIndexRedirect.tsx)
- [site/src/pages/AgentsPage/AgentCreatePage/AgentCreatePage.test.tsx](site/src/pages/AgentsPage/AgentCreatePage/AgentCreatePage.test.tsx)
- [site/src/pages/AgentsPage/AgentCreatePage/AgentCreatePage.tsx](site/src/pages/AgentsPage/AgentCreatePage/AgentCreatePage.tsx)
- [site/src/pages/AgentsPage/AgentsPageLayout.stories.tsx](site/src/pages/AgentsPage/AgentsPageLayout.stories.tsx)
- [site/src/pages/AgentsPage/AgentsPageLayout.test.tsx](site/src/pages/AgentsPage/AgentsPageLayout.test.tsx)
- [site/src/pages/AgentsPage/AgentsPageLayout.tsx](site/src/pages/AgentsPage/AgentsPageLayout.tsx)
- [site/src/pages/AgentsPage/components/ChatActionsMenuItems.test.ts](site/src/pages/AgentsPage/components/ChatActionsMenuItems.test.ts)
- [site/src/pages/AgentsPage/components/ChatActionsMenuItems.tsx](site/src/pages/AgentsPage/components/ChatActionsMenuItems.tsx)
- [site/src/pages/AgentsPage/components/ChatTopBar.stories.tsx](site/src/pages/AgentsPage/components/ChatTopBar.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatTopBar.tsx](site/src/pages/AgentsPage/components/ChatTopBar.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.stories.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.test.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.test.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/ChatsSidebar.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/ChatsPanel.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/ChatsPanel.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectActionsMenuItems.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectActionsMenuItems.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolderChats.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolderChats.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolders.test.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolders.test.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolders.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/ProjectFolders.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/projectGrouping.test.ts](site/src/pages/AgentsPage/components/ChatsSidebar/chats/projectGrouping.test.ts)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/projectGrouping.ts](site/src/pages/AgentsPage/components/ChatsSidebar/chats/projectGrouping.ts)
- [site/src/pages/AgentsPage/components/ChatsSidebar/filters/FilterPopover.stories.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/filters/FilterPopover.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/filters/FilterPopover.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/filters/FilterPopover.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/settings/SettingsNavItem.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/settings/SettingsNavItem.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/settings/SettingsPanel.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/settings/SettingsPanel.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/sidebarView.test.ts](site/src/pages/AgentsPage/components/ChatsSidebar/sidebarView.test.ts)
- [site/src/pages/AgentsPage/components/ChatsSidebar/sidebarView.ts](site/src/pages/AgentsPage/components/ChatsSidebar/sidebarView.ts)
- [site/src/pages/AgentsPage/components/ChatsSidebar/tree/ChatTreeContext.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/tree/ChatTreeContext.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/tree/ChatTreeNode.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/tree/ChatTreeNode.tsx)
- [site/src/pages/AgentsPage/components/ProjectPage/ProjectChatRow.tsx](site/src/pages/AgentsPage/components/ProjectPage/ProjectChatRow.tsx)
- [site/src/pages/AgentsPage/components/ProjectPage/ProjectChatsList.test.tsx](site/src/pages/AgentsPage/components/ProjectPage/ProjectChatsList.test.tsx)
- [site/src/pages/AgentsPage/components/ProjectPage/ProjectChatsListView.stories.tsx](site/src/pages/AgentsPage/components/ProjectPage/ProjectChatsListView.stories.tsx)
- [site/src/pages/AgentsPage/utils/agentSidebarFilters.test.ts](site/src/pages/AgentsPage/utils/agentSidebarFilters.test.ts)
- [site/src/pages/AgentsPage/utils/composerHighlight.ts](site/src/pages/AgentsPage/utils/composerHighlight.ts)
- [site/src/pages/CreateTokenPage/CreateTokenForm.tsx](site/src/pages/CreateTokenPage/CreateTokenForm.tsx)
- [site/src/pages/CreateTokenPage/CreateTokenPage.stories.tsx](site/src/pages/CreateTokenPage/CreateTokenPage.stories.tsx)
- [site/src/pages/CreateTokenPage/CreateTokenPage.test.tsx](site/src/pages/CreateTokenPage/CreateTokenPage.test.tsx)
- [site/src/pages/CreateTokenPage/utils.test.tsx](site/src/pages/CreateTokenPage/utils.test.tsx)
- [site/src/pages/CreateTokenPage/utils.ts](site/src/pages/CreateTokenPage/utils.ts)
- [site/src/router.tsx](site/src/router.tsx)
- [site/src/testHelpers/entities.ts](site/src/testHelpers/entities.ts)
- [site/src/utils/budget.test.ts](site/src/utils/budget.test.ts)
- [site/src/utils/budget.ts](site/src/utils/budget.ts)

</details>



## Purpose and scope

This page describes the frontend’s API boundary, generated API types, React Query query factories and caches, route composition, and dashboard navigation. It focuses on the API and chat-query implementations visible in the provided files, plus the router’s imports and the navbar’s rendered navigation and actions. [site/src/api/api.ts:1-39](), [site/src/api/queries/chats.ts:1-24](), [site/src/router.tsx:1-30](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:1-31]()

Sources: [site/src/api/api.ts:1-39](), [site/src/api/queries/chats.ts:1-24](), [site/src/router.tsx:1-30](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:1-31]()

---

## 1. API Client and `ApiMethods` Wrapper

### Purpose and overview

`site/src/api/api.ts` is intended as a reusable, “pseudo-SDK” API file. Its header notes that it is imported by external projects, including the Coder VS Code extension and Backstage plugin, and warns against aliased imports so those consumers are not dependent on the frontend’s alias configuration. [site/src/api/api.ts:1-20]()

The file imports Axios and generated types, and defines API utilities and streaming helpers. The shown excerpt does not include the `ApiMethods` class or the complete REST-method implementation, so this section documents only the client behavior visible in the provided lines. [site/src/api/api.ts:22-39]()

### Generated types and shared API utilities

The client imports individual generated types and the `TypesGen` namespace from `./typesGenerated`. These types are used in streaming helper signatures, such as `TypesGen.ServerSentEvent`, `TypesGen.ChatStreamEvent[]`, and `TypesGen.ProvisionerJobLog`. [site/src/api/api.ts:31-39](), [site/src/api/api.ts:52-58](), [site/src/api/api.ts:71-88](), [site/src/api/api.ts:175-203]()

`SessionTokenCookie` is exported as the string `coder_session_token`. The shown chat watch helpers read a session token through `API.getSessionToken()` and place it in the stream URL’s query parameters when available. [site/src/api/api.ts:41-46](), [site/src/api/api.ts:71-99]()

`getURLWithSearchParams(basePath, options)` builds a query string from defined, non-empty option values; if no options are supplied or no values remain, it returns the base path unchanged. `withDefaultFeatures(fs)` fills each unspecified generated entitlement feature with `enabled: false` and `entitlement: "not_entitled"`, then returns the result as the complete generated feature type. [site/src/api/api.ts:136-153](), [site/src/api/api.ts:155-173]()

### Streaming APIs

The client constructs `OneWayWebSocket` instances for several API streams. The helpers shown include agent metadata, workspace updates, chat streams and chat-watch events, agent containers, and inbox notifications. [site/src/api/api.ts:48-134]()

| Helper | Stream route or behavior |
|---|---|
| `watchAgentMetadata(agentId)` | Opens `/api/v2/workspaceagents/{agentId}/watch-metadata-ws`. [site/src/api/api.ts:52-58]() |
| `watchWorkspace(workspaceId)` | Opens `/api/v2/workspaces/{workspaceId}/watch-ws`. [site/src/api/api.ts:63-69]() |
| `watchChat(chatId, afterMessageId)` | Opens `/api/v2/chats/{chatId}/stream`; includes `after_id` when a positive message ID is provided and includes the session token when available. [site/src/api/api.ts:71-88]() |
| `watchChats()` | Opens `/api/v2/chats/watch` and adds the session token as a search parameter when available. [site/src/api/api.ts:90-100]() |
| `watchAgentContainers(agentId)` | Opens `/api/v2/workspaceagents/{agentId}/containers/watch`. [site/src/api/api.ts:115-121]() |
| `watchInboxNotifications(params)` | Opens `/api/v2/notifications/inbox/watch`, optionally passing `read_status`. [site/src/api/api.ts:123-134]()

Other helpers use raw `WebSocket` connections: `watchChatGit(chatId)` opens the chat Git stream, and `watchChatDesktop(chatId)` opens the experimental desktop stream and sets `binaryType` to `arraybuffer` for the binary RFB protocol. [site/src/api/api.ts:102-113]()

`watchBuildLogsByTemplateVersionId(versionId, options)` opens a WebSocket to the template-version logs route with `follow=true` and an optional `after` cursor. It parses each message as a generated provisioner log, calls the supplied error callback on socket errors, and calls the optional completion callback when the socket closes. [site/src/api/api.ts:175-216]()

Sources: [site/src/api/api.ts:1-39](), [site/src/api/api.ts:41-58](), [site/src/api/api.ts:63-100](), [site/src/api/api.ts:102-134](), [site/src/api/api.ts:136-173](), [site/src/api/api.ts:175-216]()

---

## 2. React Query: Query Factories and Cache Management

### Purpose and overview

The chat-query module uses `react-query` query-option factories and a `QueryClient` to define server-state keys, fetch functions, and cache-update helpers. It imports `API` from the API client and generated chat types from `typesGenerated`. [site/src/api/queries/chats.ts:1-24]()

### Cache key families

Chat keys are grouped by purpose: collection lists, project lists, workspace-scoped lists, individual chat entities, files, analytics, and configuration. `chatEntityKey(chatId)` extends the entity-family prefix with a chat ID. Keeping related keys under stable prefixes allows helpers to target multiple cached variants rather than one specific filter combination. [site/src/api/queries/chats.ts:26-56]()

| Key or family | Purpose visible in the implementation |
|---|---|
| `chatListFamilyKey` | Prefix for chat collection list queries. [site/src/api/queries/chats.ts:26-30]() |
| `chatProjectListFamilyKey` | Separate prefix for project-scoped chat lists. [site/src/api/queries/chats.ts:32-40]() |
| `chatsByWorkspaceFamilyKey` | Prefix for workspace-scoped chat queries. [site/src/api/queries/chats.ts:42-45]() |
| `chatEntitiesFamilyKey` / `chatEntityKey(chatId)` | Prefix and per-chat key for chat entities. [site/src/api/queries/chats.ts:47-50]() |
| `chatFilesKey`, `chatAnalyticsKey`, `chatConfigKey` | Additional chat-related cache key roots. [site/src/api/queries/chats.ts:52-56]() |

### Query factories and canonical inputs

`chatsByWorkspace(workspaceIds)` canonicalizes the input by removing duplicate IDs and sorting the remaining IDs. It then returns query options whose key contains the canonical ID list and whose query function calls `API.experimental.getChatsByWorkspace(sorted, signal)`. The query is disabled when the resulting list is empty. [site/src/api/queries/chats.ts:167-181]()

Chat-list filter types distinguish archive state, PR statuses, read status, chat statuses, and sources. The status-order constants intentionally exclude `interrupting` from the filter order while including it in the status-group order; compile-time assertions check that the generated `ChatStatus` type is covered by the respective orderings. [site/src/api/queries/chats.ts:58-109]()

`canonicalizeChatListPRStatuses` and `canonicalizeChatListStatuses` discard values not in their supported sets, deduplicate selected values, and return them in a shared, fixed order. The module documents stable ordering as useful for URL serialization. [site/src/api/queries/chats.ts:116-165]()

### Infinite-query cache updates

`updateInfiniteChatsCache(queryClient, updater)` applies an updater to every page in cached queries matching the chat-list and project-list family prefixes. It returns the prior cache value when pages are absent and preserves the overall cache reference when no page reference changed. [site/src/api/queries/chats.ts:183-202]()

`prependToInfiniteChatsCache(queryClient, chat)` is documented to prepend a chat to the first page of matching infinite chat queries while preventing duplicates across pages and skipping lists whose archive or status filters exclude the chat. [site/src/api/queries/chats.ts:204-214]()

### Live updates in the Agents layout

`AgentsPageLayout` reads route and query state, obtains a `QueryClient`, and creates an infinite chat-list query using the current archive, PR-status, chat-status, unread, and source filters. The resulting query is supplied by `infiniteChats(...)`. [site/src/pages/AgentsPage/AgentsPageLayout.tsx:139-188]()

The layout also imports chat-cache helpers for applying watched chat events, invalidating relevant query families, and updating or prepending cached chats. Its imports identify the cache operations used by the layout; the excerpt provided does not show their call sites or the complete event-processing flow. [site/src/pages/AgentsPage/AgentsPageLayout.tsx:17-44]()

### Query tests

The chat-query tests create a `QueryClient` with retries disabled, infinite garbage-collection time, no refetch on window focus, and `offlineFirst` network mode. They also seed and read infinite-query cache data using the expected `pages` and `pageParams` shape. [site/src/api/queries/chats.test.ts:173-243]()

Sources: [site/src/api/queries/chats.ts:1-56](), [site/src/api/queries/chats.ts:58-109](), [site/src/api/queries/chats.ts:116-181](), [site/src/api/queries/chats.ts:183-214](), [site/src/pages/AgentsPage/AgentsPageLayout.tsx:17-44](), [site/src/pages/AgentsPage/AgentsPageLayout.tsx:139-188](), [site/src/api/queries/chats.test.ts:173-243]()

---

## 3. Router Configuration and Layout (`site/src/router.tsx`)

### Purpose and overview

The router module imports React Router primitives including `createBrowserRouter`, `createRoutesFromChildren`, `Route`, `Outlet`, and `ScrollRestoration`. It also imports the global error boundary, authentication gate, loader, and dashboard layout components. [site/src/router.tsx:1-16]()

### Route components and code splitting

The module declares lazy-loaded page components with `React.lazy()`. Its comment describes the intended targets as secondary pages—such as pages outside the main navigation—and pages with heavier dependencies. Examples in the shown portion include `NotFoundPage`, deployment settings layouts, user settings pages, workspace pages, and template pages. [site/src/router.tsx:32-115]()

The router imports several non-lazy page and layout components directly, including `LoginPage`, `SetupPage`, `TemplatesPage`, `WorkspacesPage`, and `TemplateLayout`. The excerpt provided shows these imports but does not include the route tree that uses them. [site/src/router.tsx:17-30]()

`RequireAuth` and `GlobalErrorBoundary` are imported into the router module, as are `DashboardLayout` and `Outlet`. Their presence establishes the components available to the route configuration, but the supplied lines do not show the route nesting or exact authentication boundary placement. [site/src/router.tsx:11-16]()

Sources: [site/src/router.tsx:1-30](), [site/src/router.tsx:32-115]()

---

## 4. Dashboard Layout and Navbar

### Dashboard frame

`DashboardLayout` is imported by the router as a dashboard-level layout component. The supplied router excerpt does not include the route tree or the implementation of `DashboardLayout`, so its exact outlet and provider behavior cannot be established from the available lines. [site/src/router.tsx:11-16]()

### Navbar navigation and actions

`NavbarView` receives the user, build information, support links, sign-out callback, admin permissions, chat-creation capability, license visibility, and optional proxy context through its props. [site/src/modules/dashboard/Navbar/NavbarView.tsx:21-31]()

The navbar links the product logo to `/workspaces`. Its desktop navigation includes Workspaces and Templates, and conditionally includes Agents when `canCreateChat` is true. The Workspaces item also treats paths beginning with `/@` as active. [site/src/modules/dashboard/Navbar/NavbarView.tsx:72-76](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:153-194]()

Other navbar actions are conditional or delegated to child components: support links are filtered by `location === "navbar"`; the proxy menu appears when proxy context is provided; and the admin settings dropdown appears when `canViewAdminSettings(adminPermissions)` is true. [site/src/modules/dashboard/Navbar/NavbarView.tsx:95-116](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:196-198]()

The notification inbox receives API methods for fetching notifications, marking all as read, and marking one notification as read. The desktop user dropdown receives user/build information, non-navbar support links, sign-out handling, and license visibility; a mobile menu is rendered at the mobile breakpoint. [site/src/modules/dashboard/Navbar/NavbarView.tsx:118-147]()

Sources: [site/src/router.tsx:11-16](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:21-31](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:39-76](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:95-147](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:153-198]()

---

## 5. Diagrams

### Diagram 1: Frontend concepts mapped to code entities

```mermaid
flowchart LR
  ApiConcept["API client and stream helpers"] --> ApiFile["site/src/api/api.ts"]
  ApiTypes["Generated API request and response types"] --> TypesFile["site/src/api/typesGenerated"]
  QueryConcept["Chat query factories and cache keys"] --> ChatsFile["site/src/api/queries/chats.ts"]
  AgentsLayout["Agents page query consumer"] --> AgentsFile["site/src/pages/AgentsPage/AgentsPageLayout.tsx"]
  RouteConcept["React Router configuration"] --> RouterFile["site/src/router.tsx"]
  DashboardConcept["Dashboard navbar"] --> NavbarFile["site/src/modules/dashboard/Navbar/NavbarView.tsx"]
```

Sources: [site/src/api/api.ts:31-39](), [site/src/api/queries/chats.ts:1-24](), [site/src/pages/AgentsPage/AgentsPageLayout.tsx:17-44](), [site/src/router.tsx:1-16](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:1-31]()

### Diagram 2: Chat list data path and cache update boundaries

```mermaid
flowchart TD
  SidebarFilters["AgentsPageLayout sidebar filters"] --> InfiniteChats["infiniteChats filter options"]
  InfiniteChats --> QueryCache["React Query chat list cache"]
  WorkspaceFactory["chatsByWorkspace workspace IDs"] --> WorkspaceQuery["API.experimental.getChatsByWorkspace"]
  WorkspaceQuery --> QueryCache
  WatchedEvents["watchChats stream helper"] --> AgentsLayout["AgentsPageLayout"]
  AgentsLayout --> CacheHelpers["merge and invalidate chat cache helpers"]
  CacheHelpers --> QueryCache
  QueryCache --> ChatUI["Agents page and chat sidebar UI"]
  ApiFile["site/src/api/api.ts watchChats"] --> WatchedEvents
```

Sources: [site/src/api/api.ts:90-100](), [site/src/api/queries/chats.ts:167-181](), [site/src/api/queries/chats.ts:183-214](), [site/src/pages/AgentsPage/AgentsPageLayout.tsx:17-44](), [site/src/pages/AgentsPage/AgentsPageLayout.tsx:139-188]()

### Diagram 3: Route and dashboard navigation entities

```mermaid
flowchart LR
  BrowserRouter["createBrowserRouter and route configuration"] --> RouterModule["site/src/router.tsx"]
  RouterModule --> DashboardLayout["DashboardLayout import"]
  RouterModule --> RequireAuth["RequireAuth import"]
  RouterModule --> GlobalErrorBoundary["GlobalErrorBoundary import"]
  NavbarView["NavbarView"] --> WorkspacesRoute["/workspaces"]
  NavbarView --> TemplatesRoute["/templates"]
  NavbarView --> AgentsRoute["/agents when canCreateChat"]
  NavbarView --> Inbox["NotificationsInbox API callbacks"]
  NavbarView --> AdminDropdown["AdminSettingsDropdown"]
  NavbarView --> MobileMenu["MobileMenu"]
```

Sources: [site/src/router.tsx:1-16](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:72-76](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:95-147](), [site/src/modules/dashboard/Navbar/NavbarView.tsx:153-194]()

---

## Sources

- [site/src/api/api.ts:1-39]()
- [site/src/api/api.ts:41-58]()
- [site/src/api/api.ts:63-100]()
- [site/src/api/api.ts:102-134]()
- [site/src/api/api.ts:136-173]()
- [site/src/api/api.ts:175-216]()
- [site/src/api/queries/chats.ts:1-56]()
- [site/src/api/queries/chats.ts:58-109]()
- [site/src/api/queries/chats.ts:116-181]()
- [site/src/api/queries/chats.ts:183-214]()
- [site/src/api/queries/chats.test.ts:173-243]()
- [site/src/pages/AgentsPage/AgentsPageLayout.tsx:17-44]()
- [site/src/pages/AgentsPage/AgentsPageLayout.tsx:139-188]()
- [site/src/router.tsx:1-30]()
- [site/src/router.tsx:32-115]()
- [site/src/modules/dashboard/Navbar/NavbarView.tsx:21-31]()
- [site/src/modules/dashboard/Navbar/NavbarView.tsx:39-76]()
- [site/src/modules/dashboard/Navbar/NavbarView.tsx:95-147]()
- [site/src/modules/dashboard/Navbar/NavbarView.tsx:153-198]()

---

# Page: Agents UI (Chat Experience)

# Agents UI (Chat Experience)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/x/chatd/chattool/editfiles.go](coderd/x/chatd/chattool/editfiles.go)
- [coderd/x/chatd/chattool/editfiles_test.go](coderd/x/chatd/chattool/editfiles_test.go)
- [coderd/x/chatd/chattool/execute.go](coderd/x/chatd/chattool/execute.go)
- [coderd/x/chatd/chattool/execute_test.go](coderd/x/chatd/chattool/execute_test.go)
- [coderd/x/chatd/chattool/planpath.go](coderd/x/chatd/chattool/planpath.go)
- [coderd/x/chatd/chattool/planpathmessage.go](coderd/x/chatd/chattool/planpathmessage.go)
- [coderd/x/chatd/chattool/planpathresolve.go](coderd/x/chatd/chattool/planpathresolve.go)
- [coderd/x/chatd/chattool/proposeplan.go](coderd/x/chatd/chattool/proposeplan.go)
- [coderd/x/chatd/chattool/proposeplan_test.go](coderd/x/chatd/chattool/proposeplan_test.go)
- [coderd/x/chatd/chattool/toolcall.go](coderd/x/chatd/chattool/toolcall.go)
- [coderd/x/chatd/chattool/writefile.go](coderd/x/chatd/chattool/writefile.go)
- [coderd/x/chatd/chattool/writefile_test.go](coderd/x/chatd/chattool/writefile_test.go)
- [site/src/components/StatusBadge/StatusBadge.tsx](site/src/components/StatusBadge/StatusBadge.tsx)
- [site/src/modules/workspaces/WorkspaceDormantBadge/WorkspaceDormantBadge.tsx](site/src/modules/workspaces/WorkspaceDormantBadge/WorkspaceDormantBadge.tsx)
- [site/src/pages/AISettingsPage/LifecyclePage/components/LifecycleSettingLayout.tsx](site/src/pages/AISettingsPage/LifecyclePage/components/LifecycleSettingLayout.tsx)
- [site/src/pages/AgentsPage/components/AgentChatInput.stories.tsx](site/src/pages/AgentsPage/components/AgentChatInput.stories.tsx)
- [site/src/pages/AgentsPage/components/AgentChatInput.test.tsx](site/src/pages/AgentsPage/components/AgentChatInput.test.tsx)
- [site/src/pages/AgentsPage/components/AgentChatInput.tsx](site/src/pages/AgentsPage/components/AgentChatInput.tsx)
- [site/src/pages/AgentsPage/components/AgentCreateForm.stories.tsx](site/src/pages/AgentsPage/components/AgentCreateForm.stories.tsx)
- [site/src/pages/AgentsPage/components/AgentCreateForm.tsx](site/src/pages/AgentsPage/components/AgentCreateForm.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.stories.tsx](site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.test.tsx](site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.test.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx](site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimelineLiveWorkingBlocks.stories.tsx](site/src/pages/AgentsPage/components/ChatConversation/ConversationTimelineLiveWorkingBlocks.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimelineWorkingBlocks.stories.tsx](site/src/pages/AgentsPage/components/ChatConversation/ConversationTimelineWorkingBlocks.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/MessageActions.tsx](site/src/pages/AgentsPage/components/ChatConversation/MessageActions.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/MessageAttachmentCard.tsx](site/src/pages/AgentsPage/components/ChatConversation/MessageAttachmentCard.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/MessageBlocks.tsx](site/src/pages/AgentsPage/components/ChatConversation/MessageBlocks.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/TurnAttachments.tsx](site/src/pages/AgentsPage/components/ChatConversation/TurnAttachments.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/chatStore.createStore.test.ts](site/src/pages/AgentsPage/components/ChatConversation/chatStore.createStore.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/chatStore.test.tsx](site/src/pages/AgentsPage/components/ChatConversation/chatStore.test.tsx)
- [site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts](site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/messageHelpers.test.ts](site/src/pages/AgentsPage/components/ChatConversation/messageHelpers.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/messageHelpers.ts](site/src/pages/AgentsPage/components/ChatConversation/messageHelpers.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/messageParsing.test.ts](site/src/pages/AgentsPage/components/ChatConversation/messageParsing.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/messageParsing.ts](site/src/pages/AgentsPage/components/ChatConversation/messageParsing.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/storyFixtures.ts](site/src/pages/AgentsPage/components/ChatConversation/storyFixtures.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/streamState.test.ts](site/src/pages/AgentsPage/components/ChatConversation/streamState.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/streamState.ts](site/src/pages/AgentsPage/components/ChatConversation/streamState.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/timelineRows.test.ts](site/src/pages/AgentsPage/components/ChatConversation/timelineRows.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/timelineRows.ts](site/src/pages/AgentsPage/components/ChatConversation/timelineRows.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/types.ts](site/src/pages/AgentsPage/components/ChatConversation/types.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts](site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/workingBlockGrouping.test.ts](site/src/pages/AgentsPage/components/ChatConversation/workingBlockGrouping.test.ts)
- [site/src/pages/AgentsPage/components/ChatConversation/workingBlockGrouping.ts](site/src/pages/AgentsPage/components/ChatConversation/workingBlockGrouping.ts)
- [site/src/pages/AgentsPage/components/ChatElements/tools/DiffFileHeader.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/DiffFileHeader.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ExecuteTool.stories.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ExecuteTool.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ExecuteTool.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ExecuteTool.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ProcessOutputTool.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ProcessOutputTool.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/TerminalOutput.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/TerminalOutput.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/Tool.stories.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/Tool.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ToolIcon.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ToolIcon.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ToolLabel.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ToolLabel.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/ToolResultImage.tsx](site/src/pages/AgentsPage/components/ChatElements/tools/ToolResultImage.tsx)
- [site/src/pages/AgentsPage/components/ChatElements/tools/toolVisibility.test.ts](site/src/pages/AgentsPage/components/ChatElements/tools/toolVisibility.test.ts)
- [site/src/pages/AgentsPage/components/ChatElements/tools/toolVisibility.ts](site/src/pages/AgentsPage/components/ChatElements/tools/toolVisibility.ts)
- [site/src/pages/AgentsPage/components/ChatElements/tools/utils.test.ts](site/src/pages/AgentsPage/components/ChatElements/tools/utils.test.ts)
- [site/src/pages/AgentsPage/components/ChatElements/tools/utils.ts](site/src/pages/AgentsPage/components/ChatElements/tools/utils.ts)
- [site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.stories.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.test.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.test.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/ChatMessageInput.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/SkillChip.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/SkillChip.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/SkillInvocationNode.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/SkillInvocationNode.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerMenu.stories.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerMenu.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerMenu.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerMenu.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerPlugin.tsx](site/src/pages/AgentsPage/components/ChatMessageInput/SkillsTriggerPlugin.tsx)
- [site/src/pages/AgentsPage/components/ChatMessageInput/skillClipboard.ts](site/src/pages/AgentsPage/components/ChatMessageInput/skillClipboard.ts)
- [site/src/pages/AgentsPage/components/ChatMessageInput/storyHelpers.ts](site/src/pages/AgentsPage/components/ChatMessageInput/storyHelpers.ts)
- [site/src/pages/AgentsPage/components/ChatPageContent.stories.tsx](site/src/pages/AgentsPage/components/ChatPageContent.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatPageContent.test.tsx](site/src/pages/AgentsPage/components/ChatPageContent.test.tsx)
- [site/src/pages/AgentsPage/components/ChatPageContent.tsx](site/src/pages/AgentsPage/components/ChatPageContent.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/chats/UserSidebarFooter.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/chats/UserSidebarFooter.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/tabs/SidebarTabView.stories.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/tabs/SidebarTabView.stories.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/tabs/SidebarTabView.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/tabs/SidebarTabView.tsx)
- [site/src/pages/AgentsPage/components/ContextAlert.tsx](site/src/pages/AgentsPage/components/ContextAlert.tsx)
- [site/src/pages/AgentsPage/components/ContextResourceAccordion.test.tsx](site/src/pages/AgentsPage/components/ContextResourceAccordion.test.tsx)
- [site/src/pages/AgentsPage/components/ContextResourceAccordion.tsx](site/src/pages/AgentsPage/components/ContextResourceAccordion.tsx)
- [site/src/pages/AgentsPage/components/ContextResourceTree.tsx](site/src/pages/AgentsPage/components/ContextResourceTree.tsx)
- [site/src/pages/AgentsPage/components/ContextUsageIndicator.stories.tsx](site/src/pages/AgentsPage/components/ContextUsageIndicator.stories.tsx)
- [site/src/pages/AgentsPage/components/ContextUsageIndicator.test.tsx](site/src/pages/AgentsPage/components/ContextUsageIndicator.test.tsx)
- [site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx](site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/CommentableDiffViewer.tsx](site/src/pages/AgentsPage/components/DiffViewer/CommentableDiffViewer.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/DiffViewer.stories.tsx](site/src/pages/AgentsPage/components/DiffViewer/DiffViewer.stories.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/DiffViewer.tsx](site/src/pages/AgentsPage/components/DiffViewer/DiffViewer.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/LocalDiffPanel.tsx](site/src/pages/AgentsPage/components/DiffViewer/LocalDiffPanel.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/RemoteDiffPanel.tsx](site/src/pages/AgentsPage/components/DiffViewer/RemoteDiffPanel.tsx)
- [site/src/pages/AgentsPage/components/DiffViewer/diffCacheKey.test.ts](site/src/pages/AgentsPage/components/DiffViewer/diffCacheKey.test.ts)
- [site/src/pages/AgentsPage/components/DiffViewer/diffCacheKey.ts](site/src/pages/AgentsPage/components/DiffViewer/diffCacheKey.ts)
- [site/src/pages/AgentsPage/components/DiffViewer/extractDiffContent.test.ts](site/src/pages/AgentsPage/components/DiffViewer/extractDiffContent.test.ts)
- [site/src/pages/AgentsPage/components/DiffViewer/parseDiff.test.ts](site/src/pages/AgentsPage/components/DiffViewer/parseDiff.test.ts)
- [site/src/pages/AgentsPage/components/DiffViewer/parseDiff.ts](site/src/pages/AgentsPage/components/DiffViewer/parseDiff.ts)
- [site/src/pages/AgentsPage/components/DiffViewer/useActiveFileTracking.ts](site/src/pages/AgentsPage/components/DiffViewer/useActiveFileTracking.ts)
- [site/src/pages/AgentsPage/components/GitPanel/GitPanel.stories.tsx](site/src/pages/AgentsPage/components/GitPanel/GitPanel.stories.tsx)
- [site/src/pages/AgentsPage/components/GitPanel/GitPanel.test.tsx](site/src/pages/AgentsPage/components/GitPanel/GitPanel.test.tsx)
- [site/src/pages/AgentsPage/components/GitPanel/GitPanel.tsx](site/src/pages/AgentsPage/components/GitPanel/GitPanel.tsx)
- [site/src/pages/AgentsPage/components/QueuedMessagesList.stories.tsx](site/src/pages/AgentsPage/components/QueuedMessagesList.stories.tsx)
- [site/src/pages/AgentsPage/components/QueuedMessagesList.tsx](site/src/pages/AgentsPage/components/QueuedMessagesList.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugAttemptAccordion.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugAttemptAccordion.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugPanel.stories.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugPanel.stories.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugPanelPrimitives.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugPanelPrimitives.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugRunCard.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugRunCard.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugStepCard.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugStepCard.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugStepCardTooling.tsx](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/DebugStepCardTooling.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/debugPanelUtils.test.ts](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/debugPanelUtils.test.ts)
- [site/src/pages/AgentsPage/components/RightPanel/DebugPanel/debugPanelUtils.ts](site/src/pages/AgentsPage/components/RightPanel/DebugPanel/debugPanelUtils.ts)
- [site/src/pages/AgentsPage/components/RightPanel/RightPanelAddTabControl.stories.tsx](site/src/pages/AgentsPage/components/RightPanel/RightPanelAddTabControl.stories.tsx)
- [site/src/pages/AgentsPage/components/RightPanel/RightPanelAddTabControl.tsx](site/src/pages/AgentsPage/components/RightPanel/RightPanelAddTabControl.tsx)
- [site/src/pages/AgentsPage/components/SvgRingProgress.tsx](site/src/pages/AgentsPage/components/SvgRingProgress.tsx)
- [site/src/pages/AgentsPage/components/UsageIndicator.stories.tsx](site/src/pages/AgentsPage/components/UsageIndicator.stories.tsx)
- [site/src/pages/AgentsPage/components/UsageIndicator.tsx](site/src/pages/AgentsPage/components/UsageIndicator.tsx)
- [site/src/pages/AgentsPage/components/WorkspacePill.stories.tsx](site/src/pages/AgentsPage/components/WorkspacePill.stories.tsx)
- [site/src/pages/AgentsPage/components/WorkspacePill.tsx](site/src/pages/AgentsPage/components/WorkspacePill.tsx)
- [site/src/pages/AgentsPage/hooks/useGitWatcher.test.ts](site/src/pages/AgentsPage/hooks/useGitWatcher.test.ts)
- [site/src/pages/AgentsPage/hooks/useGitWatcher.ts](site/src/pages/AgentsPage/hooks/useGitWatcher.ts)
- [site/src/pages/AgentsPage/utils/compactionTriggers.test.ts](site/src/pages/AgentsPage/utils/compactionTriggers.test.ts)
- [site/src/pages/AgentsPage/utils/compactionTriggers.ts](site/src/pages/AgentsPage/utils/compactionTriggers.ts)
- [site/src/pages/AgentsPage/utils/diffCommentSelection.test.ts](site/src/pages/AgentsPage/utils/diffCommentSelection.test.ts)
- [site/src/pages/AgentsPage/utils/diffCommentSelection.ts](site/src/pages/AgentsPage/utils/diffCommentSelection.ts)
- [site/src/pages/AgentsPage/utils/rightPanelTabStorage.ts](site/src/pages/AgentsPage/utils/rightPanelTabStorage.ts)
- [site/src/pages/AgentsPage/utils/rightPanelTabs.test.ts](site/src/pages/AgentsPage/utils/rightPanelTabs.test.ts)
- [site/src/pages/AgentsPage/utils/rightPanelTabs.ts](site/src/pages/AgentsPage/utils/rightPanelTabs.ts)
- [site/src/testHelpers/chatEntities.ts](site/src/testHelpers/chatEntities.ts)
- [site/src/utils/reconnectingWebSocket.test.ts](site/src/utils/reconnectingWebSocket.test.ts)
- [site/src/utils/reconnectingWebSocket.ts](site/src/utils/reconnectingWebSocket.ts)

</details>



This page documents the **Agents UI chat experience** within the Coder web frontend (`site/`). It covers the implementation details of the chat page/view, including the input editor with attachments, the conversation timeline, various tool renderers, chat store management, sidebar controls, and filtering capabilities.

The chat UI connects the user to AI-powered coding agents, enabling conversational interactions backed by internal APIs, data stores, and action handlers. The implementation is primarily React and TypeScript-based with strong integration to React Query for data fetching and state synchronization.

---

## 1. Purpose and Scope

Agents UI provides the chat experience page—a core feature enabling users to interact with AI coding agents via chat. This includes:

- A full chat page and view (`AgentChatPage`, `AgentChatPageView`) [site/src/pages/AgentsPage/components/ChatPageContent.tsx:134-152]()
- A rich input editor supporting text, attachments, slash commands, and model selection (`AgentChatInput`) [site/src/pages/AgentsPage/components/AgentChatInput.tsx:134-185]()
- A dynamic conversation timeline displaying chat messages and AI outputs (`ChatPageTimeline`) [site/src/pages/AgentsPage/components/ChatPageContent.tsx:134-152]()
- Renderers for interactive chat message content and tool outputs (`Tool`) [site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx:75-117]()
- A dedicated chat store managing message state, stream status, and optimistic updates (`useChatStore`) [site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts:100-114]()
- Sidebar navigation panels for managing chats, applying filters, and viewing summaries
- Support for concurrency, editing, pagination, and error handling

Sources:
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [75-117]()
- `site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts` [100-114]()

---

## 2. Architecture Overview

The Agents chat UI is organized into several interrelated React components and hooks. The main entry point is the `ChatPageContent` component [site/src/pages/AgentsPage/components/ChatPageContent.tsx:134-152](), which fetches chat metadata and messages, manages global state, and composes the page UI. This page then delegates rendering to `AgentChatPageView`, which internally coordinates:

- `AgentChatInput`: the chat message editor and attachment interface [site/src/pages/AgentsPage/components/AgentChatInput.tsx:134-185]()
- `ChatPageTimeline`: the message timeline component displaying conversation history [site/src/pages/AgentsPage/components/ChatPageContent.tsx:134-152]()
- Sidebar panels for navigation, git changes, debugging, and port previews
- Status bars and tool panels for managing chat tools and controls

Data is fetched and synchronized primarily through React Query hooks accessing APIs under the `#api` namespace, including chat entity queries (`openChat`, `chatMessagesForInfiniteScroll`), models (`chatModels`), MCP server configs (`mcpServerConfigs`), and workspace details (`workspaceById`).

State management within the chat view is scoped to the chat conversation using a dedicated **chat store** powered by Zustand (`useChatStore`), supporting:
- Messages and their editing state
- Stream states for live AI responses
- Optimistic updates and queued messages reconciliation
- Subagent status overrides

### High-Level Component Diagram

```mermaid
flowchart TD
  UI["AgentsUI"]

  UI --> ACP["ChatPageContent"]

  ACP --> ACHInput["AgentChatInput"]
  ACP --> CPTimeline["ChatPageTimeline"]
  ACP --> Sidebar["Sidebar"]
  ACP --> RPanel["RightPanel"]

  CPTimeline --> MsgRenderer["ConversationTimeline"]
  MsgRenderer --> ToolRenderer["Tool"]
  ACHInput --> FileUploads["useWorkspaceFileUploads"]

  ACP -.-> ChatStore["useChatStore"]
  ACP -.-> API["API"]
  ACP -.-> QueryHooks["ReactQuery"]
```

Sources:
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/api/api.ts` []()

---

## 3. Natural Language to Code Entity Space: Core UI Components

To bridge user-facing concepts with the exact codebase identifiers, the mapping between natural language requirements and TypeScript/React entities is detailed below.

```mermaid
graph TB
  subgraph NaturalLanguageSpace["Natural Language Space"]
    NL_ChatPage["Chat Page and Layout"]
    NL_Input["Input Editor & Attachments"]
    NL_Timeline["Conversation Timeline"]
    NL_Tools["Tool Call Renderers"]
    NL_Store["Chat State Store"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    CE_ChatPageContent["ChatPageContent"]
    CE_AgentChatInput["AgentChatInput"]
    CE_ChatPageTimeline["ChatPageTimeline"]
    CE_ConversationTimeline["ConversationTimeline"]
    CE_Tool["Tool"]
    CE_UseChatStore["useChatStore"]
  end

  NL_ChatPage --> CE_ChatPageContent
  NL_Input --> CE_AgentChatInput
  NL_Timeline --> CE_ChatPageTimeline
  NL_Timeline --> CE_ConversationTimeline
  NL_Tools --> CE_Tool
  NL_Store --> CE_UseChatStore
```

Sources:
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx` [109-154]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [75-117]()
- `site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts` [100-114]()

---

## 4. Agent Chat Page and View

### 4.1 ChatPageContent Component

- Located in `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- Uses React Query hooks (`useQuery`, `useInfiniteQuery`) to fetch:
  - Chat metadata via `openChat(agentId)` API call
  - Chat messages with infinite scroll through `chatMessagesForInfiniteScroll`
  - Workspace details based on `workspace_id` in chat metadata (`workspaces`) [site/src/pages/AgentsPage/components/ChatPageContent.tsx:11-12]()
  - Chat models available for the organization (`organizationChatModelOverrides`) [site/src/pages/AgentsPage/components/ChatPageContent.tsx:7-8]()
  - AI provider configurations (`chatProviderConfigs`) and MCP server configs (`mcpServerConfigs`)
- Implements polling strategies parametrized by chat state and workspace binding status:
  - Active chat polling interval set by `getOpenChatPollInterval`
  - If the agent binding to workspace is unresolved, polls every 30 seconds to retry binding (`AGENT_BINDING_REPAIR_POLL_MS`)
- Maintains React local state for selected model and reasoning effort configurations, sidebar panel visibility, and right panel tabs.
- Provides handlers for chat control actions:
  - `handleInterrupt` for cancelling live AI message streaming (`interruptChat`)
  - `handleDeleteQueuedMessage`, `handlePromoteQueuedMessage` to manage queued messages (`deleteChatQueuedMessage`, `promoteChatQueuedMessage`)
  - Pagination through `onFetchMoreMessages`
  - Workspace changes via `updateChatWorkspace`

### 4.2 AgentChatPageView Component

- The `ChatPageContent` component itself acts as the main UI view, receiving data and handler props.
- Composes into:
  - `AgentChatInput`: user input editor for prompts, attachments, model and workspace selection [site/src/pages/AgentsPage/components/AgentChatInput.tsx:134-185]()
  - `ChatPageTimeline`: renders chronological message history with full message, tool, and streaming support [site/src/pages/AgentsPage/components/ChatPageContent.tsx:134-152]()
  - Sidebar: hosts tab views for chats, filters, search, and summary
  - Right Panel: toggles function panels such as Git changes, debug logs, desktop previews, port previews
- Handles conditional rendering for error states, queued capacity callouts, and model catalogs.

Sources:
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [11-12]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [7-8]()

---

## 5. Chat Input Editor and Attachments

### 5.1 AgentChatInput

- Found in `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- Core user input area for chat messages with rich capabilities:
  - Lexical-based rich text editor (`ChatMessageInput`) supporting plain text, markdown, and slash commands [site/src/pages/AgentsPage/components/AgentChatInput.tsx:89-91]()
  - File attachment support (`AttachmentPreview`, `WorkspaceUploadPreview`) with progress, error, and retry states [site/src/pages/AgentsPage/components/AgentChatInput.tsx:83-86]()
  - Model selector dropdown (`ModelSelector`) to pick AI model configurations dynamically [site/src/pages/AgentsPage/components/AgentChatInput.tsx:53-56]()
  - Reasoning effort selector and plan mode toggle (`onPlanModeToggle`) [site/src/pages/AgentsPage/components/AgentChatInput.tsx:160-163]()
  - Optional workspace picker dropdown (`WorkspacePill`) to attach running workspaces [site/src/pages/AgentsPage/components/AgentChatInput.tsx:170-177]()
  - Send button and streaming controls (`onInterrupt`) [site/src/pages/AgentsPage/components/AgentChatInput.tsx:164-167]()
- Exposes imperative handles (`ChatMessageInputRef`) to parent components for programmatic focus and content manipulation.

### 5.2 File Attachment Handling

- Attachments fall into two classes:
  - Regular attachments sent directly as chat message parts
  - Workspace-routed files requiring upload or referencing in the associated workspace for code access or tool consumption (`useWorkspaceFileUploads`, `useFileAttachments`) [site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.ts:21-24](), [site/src/pages/AgentsPage/hooks/useFileAttachments.ts:18-21]()
- Input disables submission if workspace uploads are pending to prevent race conditions.

Sources:
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [117-189]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [89-91]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [83-86]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [53-56]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [160-163]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [170-177]()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [164-167]()
- `site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.ts` [21-24]()
- `site/src/pages/AgentsPage/hooks/useFileAttachments.ts` [18-21]()

---

## 6. Conversation Timeline and Tool Renderers

### 6.1 ChatPageTimeline & ConversationTimeline

- Component exported from `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]() and structured in `site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx` [109-154]()
- Renders conversation messages and chat agent responses as a vertically scrollable list (`ChatMessageScroller`, `ConversationTimeline`)
- Integrates with `MessageScroller` for performant infinite scrolling, with auto-scroll and manual paging for older messages [site/src/vendor/message-scroller/index.ts:9-10]()
- Displays different message roles (user, assistant, system) with distinct UI bubbles and formatting
- Supports inline streaming updates that append text and output blocks live as AI generates responses via `useChatStore` selectors (`selectMessagesByID`, `selectQueuedMessages`, `selectStreamState`) [site/src/pages/AgentsPage/components/ChatPageContent.tsx:50-57]()
- Allows editing of user messages and displays updated content with visual indicators (`onEditUserMessage`) [site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx:128-129]()
- Shows system notices, lifecycle hook messages, and tool calls embedded in messages

### 6.2 Tool Renderers

- Implemented via `Tool` component in `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [75-117]()
- Dispatches tool results and arguments to specialized renderers based on tool name (e.g., `ExecuteTool`, `EditFilesTool`, `ReadFileTool`, `ComputerTool`, `AskUserQuestionTool`, `SubagentTool`) [site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx:6-64]()
- Displays human-readable intents (`modelIntent`), execution status, tool outputs, diff views (`@pierre/diffs/react`), and interactive feedback controls like `onSendAskUserQuestionResponse` [site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx:101-102]()

### 6.3 Context Usage Indicator

- Implemented in `site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx` [40-54]()
- Visualizes token utilization, context limits, input/output token metrics, reasoning tokens, and compaction thresholds [site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx:40-50]()
- Provides a popover breakdown of pinned workspace context resources (instruction files, skills, MCP configs and servers) [site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx:56-87]()

Sources:
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx` [109-154]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [75-117]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [6-64]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [101-102]()
- `site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx` [40-54]()
- `site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx` [40-50]()
- `site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx` [56-87]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [50-57]()
- `site/src/vendor/message-scroller/index.ts` [9-10]()

---

## 7. Chat Store

- Implemented with Zustand in `site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts` and wrapped via `useChatStore` in `site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts` [100-114]()
- Centralized state management for chat conversation data, including:
  - Storage of messages (committed and queued)
  - Stream state management for live incremental output from AI agents
  - Editing message state (tracking message being edited and content)
  - Subagent status overrides for reflecting real-time subagent states in the UI
  - Retry and reconnect states for robust streaming behavior
- Exposes actions for adding, editing, deleting, and reconciling messages, handling live stream chunks, and managing optimistic UI updates for queued messages.
- Multiple selectors implemented for efficient granular subscription by React components (`selectChatStatus`, `selectHasStreamState`, `selectMessagesByID`).

Sources:
- `site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts` []()
- `site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts` [100-114]()

---

## 8. Sidebar, Filters, and Right Panels

- Sidebar area provides chat conversation navigation and filters (`ChatsSidebar`, `SidebarTabView`)
- Right Panel offers additional context and tool views (`RightPanel`, `GitPanel`, `DebugPanel`, `DesktopPanel`, `PortPreviewPanel`)
- Panels and sidebars interact through React context and UI state handlers for open/close toggling, saving preferences persistently via storage helpers (`rightPanelTabStorage.ts`, `sidebarTabStorage.ts`).

Sources:
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` []()

---

## 9. Data Flow: From API to UI Interaction

```mermaid
sequenceDiagram
  participant UI as ChatPageContent
  participant Store as useChatStore
  participant API as API
  participant Server as coderd
  participant Query as ReactQuery

  UI->>API: openChat(agentId)
  API->>Server: GET /api/v2/chats/{agentId}
  Server-->>API: Chat metadata
  API-->>UI: Chat data

  UI->>Query: useInfiniteQuery(chatMessagesForInfiniteScroll)
  Query->>API: GET /api/v2/chats/{chatId}/messages
  API->>Server: Fetch messages
  Server-->>API: Messages
  API-->>Query: Cache messages

  UI->>Store: Set active messages
  Store-->>UI: Render timeline

  UI->>API: createChatMessage(content)
  API->>Server: POST /api/v2/chats/{chatId}/messages
  Server-->>API: New message response
  API->>Query: Optimistic update
  Query-->>UI: Updated message list

  Server->>UI: Stream WebSocket events (/stream)
  UI->>Store: Append streamed content
  Store-->>UI: Render live chat bubble
```

Sources:
- `site/src/api/api.ts` []()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` []()
- `site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts` []()

---

# References and Sources

- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [134-185]()
- `site/src/pages/AgentsPage/components/ChatPageContent.tsx` [134-152]()
- `site/src/pages/AgentsPage/components/ChatConversation/chatStore.ts` []()
- `site/src/pages/AgentsPage/components/ChatConversation/useChatStore.ts` [100-114]()
- `site/src/pages/AgentsPage/components/ChatConversation/ConversationTimeline.tsx` [109-154]()
- `site/src/pages/AgentsPage/components/ChatElements/tools/Tool.tsx` [75-117]()
- `site/src/pages/AgentsPage/components/ContextUsageIndicator.tsx` [40-54]()
- `site/src/api/api.ts` []()
- `site/src/pages/AgentsPage/components/AgentChatInput.tsx` [89-91]()
- `site/src/pages/AgentsPage/hooks/useWorkspaceFileUploads.ts` [21-24]()
- `site/src/pages/AgentsPage/hooks/useFileAttachments.ts` [18-21]()
- `site/src/vendor/message-scroller/index.ts` [9-10]()

---

# Page: Workspace and Template UI

# Workspace and Template UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/autobuild/lifecycle_executor_internal_test.go](coderd/autobuild/lifecycle_executor_internal_test.go)
- [coderd/templatebuilder_handler.go](coderd/templatebuilder_handler.go)
- [coderd/templatebuilder_handler_test.go](coderd/templatebuilder_handler_test.go)
- [codersdk/templatebuilder.go](codersdk/templatebuilder.go)
- [docs/reference/api/templatebuilder.md](docs/reference/api/templatebuilder.md)
- [site/src/api/queries/templateBuilder.ts](site/src/api/queries/templateBuilder.ts)
- [site/src/api/queries/templates.ts](site/src/api/queries/templates.ts)
- [site/src/api/queries/workspaceBuilds.ts](site/src/api/queries/workspaceBuilds.ts)
- [site/src/api/queries/workspaces.ts](site/src/api/queries/workspaces.ts)
- [site/src/components/FullPageLayout/Topbar.tsx](site/src/components/FullPageLayout/Topbar.tsx)
- [site/src/components/MultiUserSelect/MultiUserSelect.tsx](site/src/components/MultiUserSelect/MultiUserSelect.tsx)
- [site/src/components/Select/Select.stories.tsx](site/src/components/Select/Select.stories.tsx)
- [site/src/components/Select/Select.tsx](site/src/components/Select/Select.tsx)
- [site/src/components/Table/Table.stories.tsx](site/src/components/Table/Table.stories.tsx)
- [site/src/components/Table/Table.tsx](site/src/components/Table/Table.tsx)
- [site/src/components/Timeline/Timeline.tsx](site/src/components/Timeline/Timeline.tsx)
- [site/src/components/Timeline/TimelineDateRow.tsx](site/src/components/Timeline/TimelineDateRow.tsx)
- [site/src/hooks/useClickableTableRow.ts](site/src/hooks/useClickableTableRow.ts)
- [site/src/hooks/useTime.ts](site/src/hooks/useTime.ts)
- [site/src/modules/dashboard/Navbar/proxyUtils.tsx](site/src/modules/dashboard/Navbar/proxyUtils.tsx)
- [site/src/modules/permissions/workspaces.ts](site/src/modules/permissions/workspaces.ts)
- [site/src/modules/templates/useWatchVersionLogs.ts](site/src/modules/templates/useWatchVersionLogs.ts)
- [site/src/modules/users/UserHelpPopovers.tsx](site/src/modules/users/UserHelpPopovers.tsx)
- [site/src/modules/workspaces/WorkspaceMoreActions/WorkspaceMoreActions.tsx](site/src/modules/workspaces/WorkspaceMoreActions/WorkspaceMoreActions.tsx)
- [site/src/modules/workspaces/WorkspaceStatusIndicator/WorkspaceStatusIndicator.stories.tsx](site/src/modules/workspaces/WorkspaceStatusIndicator/WorkspaceStatusIndicator.stories.tsx)
- [site/src/modules/workspaces/WorkspaceStatusIndicator/WorkspaceStatusIndicator.tsx](site/src/modules/workspaces/WorkspaceStatusIndicator/WorkspaceStatusIndicator.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/Bar.tsx](site/src/modules/workspaces/WorkspaceTiming/Chart/Bar.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/Blocks.tsx](site/src/modules/workspaces/WorkspaceTiming/Chart/Blocks.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/Chart.tsx](site/src/modules/workspaces/WorkspaceTiming/Chart/Chart.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/XAxis.tsx](site/src/modules/workspaces/WorkspaceTiming/Chart/XAxis.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/YAxis.tsx](site/src/modules/workspaces/WorkspaceTiming/Chart/YAxis.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/Chart/utils.ts](site/src/modules/workspaces/WorkspaceTiming/Chart/utils.ts)
- [site/src/modules/workspaces/WorkspaceTiming/ResourcesChart.tsx](site/src/modules/workspaces/WorkspaceTiming/ResourcesChart.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/ScriptsChart.tsx](site/src/modules/workspaces/WorkspaceTiming/ScriptsChart.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/StagesChart.tsx](site/src/modules/workspaces/WorkspaceTiming/StagesChart.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.stories.tsx](site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.stories.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx](site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx)
- [site/src/modules/workspaces/WorkspaceTiming/storybookData.ts](site/src/modules/workspaces/WorkspaceTiming/storybookData.ts)
- [site/src/modules/workspaces/WorkspaceUpdateDialogs.tsx](site/src/modules/workspaces/WorkspaceUpdateDialogs.tsx)
- [site/src/modules/workspaces/actions.ts](site/src/modules/workspaces/actions.ts)
- [site/src/modules/workspaces/health.test.ts](site/src/modules/workspaces/health.test.ts)
- [site/src/modules/workspaces/health.ts](site/src/modules/workspaces/health.ts)
- [site/src/pages/AIBridgePage/AIBridgeHelpPopover.tsx](site/src/pages/AIBridgePage/AIBridgeHelpPopover.tsx)
- [site/src/pages/AgentsPage/components/ChatsSidebar/dialogs/RenameChatDialog.tsx](site/src/pages/AgentsPage/components/ChatsSidebar/dialogs/RenameChatDialog.tsx)
- [site/src/pages/AuditPage/AuditHelpPopover.tsx](site/src/pages/AuditPage/AuditHelpPopover.tsx)
- [site/src/pages/ConnectionLogPage/ConnectionLogHelpPopover.tsx](site/src/pages/ConnectionLogPage/ConnectionLogHelpPopover.tsx)
- [site/src/pages/CreateUserPage/CreateUserForm.stories.tsx](site/src/pages/CreateUserPage/CreateUserForm.stories.tsx)
- [site/src/pages/CreateUserPage/CreateUserForm.tsx](site/src/pages/CreateUserPage/CreateUserForm.tsx)
- [site/src/pages/CreateUserPage/CreateUserPage.tsx](site/src/pages/CreateUserPage/CreateUserPage.tsx)
- [site/src/pages/CreateWorkspacePage/CreateWorkspacePage.test.tsx](site/src/pages/CreateWorkspacePage/CreateWorkspacePage.test.tsx)
- [site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx](site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx)
- [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.stories.tsx](site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.stories.tsx)
- [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx](site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx)
- [site/src/pages/CreateWorkspacePage/SelectedTemplate.tsx](site/src/pages/CreateWorkspacePage/SelectedTemplate.tsx)
- [site/src/pages/CreateWorkspacePage/permissions.ts](site/src/pages/CreateWorkspacePage/permissions.ts)
- [site/src/pages/DeploymentSettingsPage/LicensesSettingsPage/DividerWithText.tsx](site/src/pages/DeploymentSettingsPage/LicensesSettingsPage/DividerWithText.tsx)
- [site/src/pages/StarterTemplatePage/StarterTemplatePageView.tsx](site/src/pages/StarterTemplatePage/StarterTemplatePageView.tsx)
- [site/src/pages/TemplateBuilder/BaseInfraSelectStep.tsx](site/src/pages/TemplateBuilder/BaseInfraSelectStep.tsx)
- [site/src/pages/TemplateBuilder/BaseTemplateParametersStep.tsx](site/src/pages/TemplateBuilder/BaseTemplateParametersStep.tsx)
- [site/src/pages/TemplateBuilder/ConfigurationField.tsx](site/src/pages/TemplateBuilder/ConfigurationField.tsx)
- [site/src/pages/TemplateBuilder/ModuleCard.stories.tsx](site/src/pages/TemplateBuilder/ModuleCard.stories.tsx)
- [site/src/pages/TemplateBuilder/ModuleCard.test.tsx](site/src/pages/TemplateBuilder/ModuleCard.test.tsx)
- [site/src/pages/TemplateBuilder/ModuleCard.tsx](site/src/pages/TemplateBuilder/ModuleCard.tsx)
- [site/src/pages/TemplateBuilder/ModuleConfiguration.stories.tsx](site/src/pages/TemplateBuilder/ModuleConfiguration.stories.tsx)
- [site/src/pages/TemplateBuilder/ModuleConfiguration.tsx](site/src/pages/TemplateBuilder/ModuleConfiguration.tsx)
- [site/src/pages/TemplateBuilder/ModuleSelectStep.stories.tsx](site/src/pages/TemplateBuilder/ModuleSelectStep.stories.tsx)
- [site/src/pages/TemplateBuilder/ModuleSelectStep.tsx](site/src/pages/TemplateBuilder/ModuleSelectStep.tsx)
- [site/src/pages/TemplateBuilder/ModuleSettingsStep.tsx](site/src/pages/TemplateBuilder/ModuleSettingsStep.tsx)
- [site/src/pages/TemplateBuilder/SelectionSummary.stories.tsx](site/src/pages/TemplateBuilder/SelectionSummary.stories.tsx)
- [site/src/pages/TemplateBuilder/SelectionSummary.tsx](site/src/pages/TemplateBuilder/SelectionSummary.tsx)
- [site/src/pages/TemplateBuilder/TemplateBuilderAvatarData.tsx](site/src/pages/TemplateBuilder/TemplateBuilderAvatarData.tsx)
- [site/src/pages/TemplateBuilder/TemplateBuilderHeader.tsx](site/src/pages/TemplateBuilder/TemplateBuilderHeader.tsx)
- [site/src/pages/TemplateBuilder/TemplateBuilderPage.tsx](site/src/pages/TemplateBuilder/TemplateBuilderPage.tsx)
- [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx](site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx)
- [site/src/pages/TemplateBuilder/TemplateCard.stories.tsx](site/src/pages/TemplateBuilder/TemplateCard.stories.tsx)
- [site/src/pages/TemplateBuilder/TemplateCard.tsx](site/src/pages/TemplateBuilder/TemplateCard.tsx)
- [site/src/pages/TemplateBuilder/TemplateConfiguration.stories.tsx](site/src/pages/TemplateBuilder/TemplateConfiguration.stories.tsx)
- [site/src/pages/TemplateBuilder/TemplateConfiguration.tsx](site/src/pages/TemplateBuilder/TemplateConfiguration.tsx)
- [site/src/pages/TemplateBuilder/TemplateCustomizationsStep.tsx](site/src/pages/TemplateBuilder/TemplateCustomizationsStep.tsx)
- [site/src/pages/TemplateBuilder/hooks/useFuzzySearch.ts](site/src/pages/TemplateBuilder/hooks/useFuzzySearch.ts)
- [site/src/pages/TemplateBuilder/moduleFieldPlaceholders.test.ts](site/src/pages/TemplateBuilder/moduleFieldPlaceholders.test.ts)
- [site/src/pages/TemplateBuilder/moduleFieldPlaceholders.ts](site/src/pages/TemplateBuilder/moduleFieldPlaceholders.ts)
- [site/src/pages/TemplateBuilder/steps.test.ts](site/src/pages/TemplateBuilder/steps.test.ts)
- [site/src/pages/TemplateBuilder/steps.ts](site/src/pages/TemplateBuilder/steps.ts)
- [site/src/pages/TemplateBuilder/wizardState.test.ts](site/src/pages/TemplateBuilder/wizardState.test.ts)
- [site/src/pages/TemplateBuilder/wizardState.ts](site/src/pages/TemplateBuilder/wizardState.ts)
- [site/src/pages/TemplatePage/TemplateDocsPage/TemplateDocsPage.tsx](site/src/pages/TemplatePage/TemplateDocsPage/TemplateDocsPage.tsx)
- [site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPage.test.tsx](site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPage.test.tsx)
- [site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPage.tsx](site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPage.tsx)
- [site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPageView.tsx](site/src/pages/TemplatePage/TemplateEmbedPage/TemplateEmbedPageView.tsx)
- [site/src/pages/TemplatePage/TemplateLayout.tsx](site/src/pages/TemplatePage/TemplateLayout.tsx)
- [site/src/pages/TemplatePage/TemplatePageHeader.stories.tsx](site/src/pages/TemplatePage/TemplatePageHeader.stories.tsx)
- [site/src/pages/TemplatePage/TemplatePageHeader.tsx](site/src/pages/TemplatePage/TemplatePageHeader.tsx)
- [site/src/pages/TemplateSettingsPage/TemplateParametersPage/TemplateParametersPageView.tsx](site/src/pages/TemplateSettingsPage/TemplateParametersPage/TemplateParametersPageView.tsx)
- [site/src/pages/TemplateVersionEditorPage/MonacoEditor.stories.tsx](site/src/pages/TemplateVersionEditorPage/MonacoEditor.stories.tsx)
- [site/src/pages/TemplateVersionEditorPage/MonacoEditor.tsx](site/src/pages/TemplateVersionEditorPage/MonacoEditor.tsx)
- [site/src/pages/TemplateVersionEditorPage/PublishTemplateVersionDialog.tsx](site/src/pages/TemplateVersionEditorPage/PublishTemplateVersionDialog.tsx)
- [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.stories.tsx](site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.stories.tsx)
- [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx](site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx)
- [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditorPage.test.tsx](site/src/pages/TemplateVersionEditorPage/TemplateVersionEditorPage.test.tsx)
- [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditorPage.tsx](site/src/pages/TemplateVersionEditorPage/TemplateVersionEditorPage.tsx)
- [site/src/pages/TemplatesPage/TemplatesFilter.tsx](site/src/pages/TemplatesPage/TemplatesFilter.tsx)
- [site/src/pages/TemplatesPage/TemplatesPage.tsx](site/src/pages/TemplatesPage/TemplatesPage.tsx)
- [site/src/pages/TemplatesPage/TemplatesPageView.stories.tsx](site/src/pages/TemplatesPage/TemplatesPageView.stories.tsx)
- [site/src/pages/TemplatesPage/TemplatesPageView.tsx](site/src/pages/TemplatesPage/TemplatesPageView.tsx)
- [site/src/pages/WorkspacePage/AgentAlert.stories.tsx](site/src/pages/WorkspacePage/AgentAlert.stories.tsx)
- [site/src/pages/WorkspacePage/AgentAlert.tsx](site/src/pages/WorkspacePage/AgentAlert.tsx)
- [site/src/pages/WorkspacePage/AppStatuses.stories.tsx](site/src/pages/WorkspacePage/AppStatuses.stories.tsx)
- [site/src/pages/WorkspacePage/AppStatuses.tsx](site/src/pages/WorkspacePage/AppStatuses.tsx)
- [site/src/pages/WorkspacePage/Workspace.stories.tsx](site/src/pages/WorkspacePage/Workspace.stories.tsx)
- [site/src/pages/WorkspacePage/Workspace.tsx](site/src/pages/WorkspacePage/Workspace.tsx)
- [site/src/pages/WorkspacePage/WorkspaceActions/Buttons.tsx](site/src/pages/WorkspacePage/WorkspaceActions/Buttons.tsx)
- [site/src/pages/WorkspacePage/WorkspaceActions/DebugButton.tsx](site/src/pages/WorkspacePage/WorkspaceActions/DebugButton.tsx)
- [site/src/pages/WorkspacePage/WorkspaceActions/RetryButton.tsx](site/src/pages/WorkspacePage/WorkspaceActions/RetryButton.tsx)
- [site/src/pages/WorkspacePage/WorkspaceActions/WorkspaceActions.stories.tsx](site/src/pages/WorkspacePage/WorkspaceActions/WorkspaceActions.stories.tsx)
- [site/src/pages/WorkspacePage/WorkspaceActions/WorkspaceActions.tsx](site/src/pages/WorkspacePage/WorkspaceActions/WorkspaceActions.tsx)
- [site/src/pages/WorkspacePage/WorkspaceBuildFailedAlert.test.tsx](site/src/pages/WorkspacePage/WorkspaceBuildFailedAlert.test.tsx)
- [site/src/pages/WorkspacePage/WorkspaceBuildFailedAlert.tsx](site/src/pages/WorkspacePage/WorkspaceBuildFailedAlert.tsx)
- [site/src/pages/WorkspacePage/WorkspaceNotifications/Notifications.tsx](site/src/pages/WorkspacePage/WorkspaceNotifications/Notifications.tsx)
- [site/src/pages/WorkspacePage/WorkspaceNotifications/WorkspaceNotifications.stories.tsx](site/src/pages/WorkspacePage/WorkspaceNotifications/WorkspaceNotifications.stories.tsx)
- [site/src/pages/WorkspacePage/WorkspaceNotifications/WorkspaceNotifications.tsx](site/src/pages/WorkspacePage/WorkspaceNotifications/WorkspaceNotifications.tsx)
- [site/src/pages/WorkspacePage/WorkspacePage.test.tsx](site/src/pages/WorkspacePage/WorkspacePage.test.tsx)
- [site/src/pages/WorkspacePage/WorkspaceReadyPage.tsx](site/src/pages/WorkspacePage/WorkspaceReadyPage.tsx)
- [site/src/pages/WorkspacePage/WorkspaceScheduleControls.tsx](site/src/pages/WorkspacePage/WorkspaceScheduleControls.tsx)
- [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx](site/src/pages/WorkspacePage/WorkspaceTopbar.tsx)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.stories.tsx](site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.stories.tsx)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.test.tsx](site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.test.tsx)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.tsx](site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPage.tsx)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPageView.tsx](site/src/pages/WorkspaceSettingsPage/WorkspaceParametersPage/WorkspaceParametersPageView.tsx)
- [site/src/pages/WorkspacesPage/BatchStopConfirmation.tsx](site/src/pages/WorkspacesPage/BatchStopConfirmation.tsx)
- [site/src/pages/WorkspacesPage/WorkspaceHelpPopover.tsx](site/src/pages/WorkspacesPage/WorkspaceHelpPopover.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesEmpty.tsx](site/src/pages/WorkspacesPage/WorkspacesEmpty.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesPage.stories.tsx](site/src/pages/WorkspacesPage/WorkspacesPage.stories.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesPage.tsx](site/src/pages/WorkspacesPage/WorkspacesPage.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesPageView.stories.tsx](site/src/pages/WorkspacesPage/WorkspacesPageView.stories.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesPageView.test.tsx](site/src/pages/WorkspacesPage/WorkspacesPageView.test.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx](site/src/pages/WorkspacesPage/WorkspacesPageView.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesTable.tsx](site/src/pages/WorkspacesPage/WorkspacesTable.tsx)
- [site/src/pages/WorkspacesPage/batchActions.ts](site/src/pages/WorkspacesPage/batchActions.ts)
- [site/src/testHelpers/parameters.ts](site/src/testHelpers/parameters.ts)
- [site/src/testHelpers/websockets.test.ts](site/src/testHelpers/websockets.test.ts)
- [site/src/testHelpers/websockets.ts](site/src/testHelpers/websockets.ts)
- [site/src/utils/OneWayWebSocket.test.ts](site/src/utils/OneWayWebSocket.test.ts)
- [site/src/utils/filetree.test.ts](site/src/utils/filetree.test.ts)
- [site/src/utils/filetree.ts](site/src/utils/filetree.ts)
- [site/src/utils/uuid.ts](site/src/utils/uuid.ts)
- [site/src/utils/workspace.test.ts](site/src/utils/workspace.test.ts)
- [site/src/utils/workspace.tsx](site/src/utils/workspace.tsx)

</details>



This page documents the implementation details of the Workspace and Template user interfaces within the Coder web frontend (`site/`). It covers the main workspace list (including table, filters, and batch actions), the workspace detail page and topbar, build timing visualizations, workspace creation forms, templates listing, and the template version editor. These components are primarily built using React and TypeScript, interacting with backend APIs via React Query and custom hooks.

---

## Workspace List and Filters

### Overview

The workspace list presents a paginated, filterable table of user workspaces. It supports selection checkboxes for batch actions (start, stop, update, delete) and reflects workspace-related metadata such as template usage and current build status.

### Implementation

- The main page component is `WorkspacesPage` (`site/src/pages/WorkspacesPage/WorkspacesPage.tsx`), which manages URL search parameters, filtering, pagination, and batch actions.
- Fetches workspace data with the `workspaces` query (`site/src/api/queries/workspaces.ts`), applying filters and pagination as seen in `WorkspacesPageView` (`site/src/pages/WorkspacesPage/WorkspacesPageView.tsx`) [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx:33-56]().
- Fetches templates and workspace permissions by organization to conditionally enable workspace creation [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx:73-77]().
- The `WorkspacesTable` component (`site/src/pages/WorkspacesPage/WorkspacesTable.tsx`) renders the core table listing workspaces with checkboxes, workspace names, templates, and statuses [site/src/pages/WorkspacesPage/WorkspacesTable.tsx:100-170]().
- Batch actions are handled by `DropdownMenu` in `WorkspacesPageView` [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx:125-176](), triggering mutations like `startWorkspace`, `stopWorkspace`, `deleteWorkspace` from `site/src/api/queries/workspaces.ts` [site/src/pages/WorkspacesPage/WorkspacesTable.tsx:25-26]().

### Data Flow

```mermaid
flowchart TD
  A["User Interaction (Filter, Pagination)"] --> B["WorkspacesPage (site/src/pages/WorkspacesPage/WorkspacesPage.tsx)"];
  B -->|Fetch| C["workspaces API query"];
  B -->|Fetch| D["templates API query"];
  B -->|Fetch| E["workspacePermissions API query"];
  B --> F["WorkspacesPageView (site/src/pages/WorkspacesPage/WorkspacesPageView.tsx)"];
  F --> G["WorkspacesTable (site/src/pages/WorkspacesPage/WorkspacesTable.tsx)"];
  F --> H["WorkspacesFilter (site/src/pages/WorkspacesPage/filter/WorkspacesFilter.tsx)"];
  F --> I["PaginationWidgetBase (site/src/components/PaginationWidget/PaginationWidgetBase.tsx)"];
  G -->|Mutations (startWorkspace, stopWorkspace, deleteWorkspace)| C;
  C -->|On Success| B;
```
Sources: `site/src/pages/WorkspacesPage/WorkspacesPage.tsx`, `site/src/pages/WorkspacesPage/WorkspacesPageView.tsx` [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx:1-216](), `site/src/pages/WorkspacesPage/WorkspacesTable.tsx` [site/src/pages/WorkspacesPage/WorkspacesTable.tsx:1-211](), `site/src/api/queries/workspaces.ts`

---

## Workspace Page and Topbar

### Overview

The workspace page provides detailed information and user controls for managing a single workspace instance. This includes breadcrumb navigation, status indicators, credit quotas, and lifecycle action handlers.

### Implementation

- `WorkspaceTopbar` (`site/src/pages/WorkspacePage/WorkspaceTopbar.tsx`) encapsulates the top navigation bar with action buttons, status indicators, and breadcrumbs [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx:63-120]().
- Uses React Query to fetch workspace quotas (`workspaceQuota`) and organizational context [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx:85-92]().
- Lifecycle action handlers (start, stop, restart, update, cancel, debug) are passed as props to control workspace states [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx:52-60]().
- The `Workspace` component (`site/src/pages/WorkspacePage/Workspace.tsx`) orchestrates the layout, including the `WorkspaceTopbar`, `ResourcesSidebar`, `HistorySidebar`, and various alerts and progress indicators [site/src/pages/WorkspacePage/Workspace.tsx:106-158]().

### Data Flow

```mermaid
flowchart TD
  WSPage["Workspace (site/src/pages/WorkspacePage/Workspace.tsx)"] --> WTBar["WorkspaceTopbar (site/src/pages/WorkspacePage/WorkspaceTopbar.tsx)"];
  WSPage --> Sidebars["ResourcesSidebar & HistorySidebar"];
  WSPage --> Logs["WorkspaceBuildLogs & ProvisioningAlerts"];
  
  WTBar -->|Query| QuotaAPI["workspaceQuota API (site/src/api/queries/workspaceQuota.ts)"];
  WTBar -->|Actions| Mutations["Workspace lifecycle mutations (start/stop/restart/update/cancel/retry/debug)"];
```
Sources: `site/src/pages/WorkspacePage/WorkspaceTopbar.tsx` [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx:1-207](), `site/src/pages/WorkspacePage/Workspace.tsx` [site/src/pages/WorkspacePage/Workspace.tsx:1-190]()

---

## Build Timings Visualization

### Overview

The build timings UI component visualizes the workspace provisioning workflow and its various stages, showing execution times, resources involved, and error highlighting.

### Implementation

- Rendered by the `WorkspaceTimings` component in `site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx`.
- Uses subcomponents such as `StagesChart`, `ScriptsChart`, and `ResourcesChart` to display timelines for provisioner stages, agent scripts, and agent connections.
- Merges and sorts timeline events to produce an intuitive breakdown.

Sources: `site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx` [site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx:1-217]()

---

## Creating a Workspace

### Overview

Workspace creation provides a dynamic form to name the workspace, select dynamic parameters from a template version, handle presets/autofill, and satisfy external authentication requirements.

### Implementation

- The form is implemented in `CreateWorkspacePageView` (`site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx`) [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:83-114]().
- Uses `formik` to manage form state and validation schemas generated via `useValidationSchemaForDynamicParameters` [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:143-169]().
- Automatically generates and suggests unique workspace names using `generateWorkspaceName` [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:115-121]().
- Manages external authentication polling states before permitting submission [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:58-60]().
- The `CreateWorkspacePage` (`site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx`) component handles the overall logic, including fetching template versions, managing the websocket connection for dynamic parameters, and submitting the workspace creation request.

### Data Flow

```mermaid
flowchart TD
  UserInput["User Form Input"] --> FormikForm["CreateWorkspacePageView (site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx)"];
  FormikForm -->|DynamicParameters| DynamicParameterComponents;
  FormikForm -->|Validation| YupSchema;
  Presets --> FormikForm;
  AutofillParams --> FormikForm;
  ExternalAuthStatus --> FormikForm;
  FormikForm -->|onSubmit| API["createWorkspace API call"];
  API -->|Response| UIUpdate;
```
Sources: `site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx` [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:1-191](), `site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx`

---

## Templates Listing and Template Version Editor

### Templates List

- `TemplatesPageView` (`site/src/pages/TemplatesPage/TemplatesPageView.tsx`) renders a filterable table of templates displaying names, descriptions, organizations, and active user counts [site/src/pages/TemplatesPage/TemplatesPageView.tsx:165-229]().
- Highlights parameter compatibility modes and deprecated states with alerts [site/src/pages/TemplatesPage/TemplatesPageView.tsx:56-100]().
- The `TemplatesFilter` component (`site/src/pages/TemplatesPage/TemplatesFilter.tsx`) provides filtering capabilities.

### Template Builder Wizard

The Template Builder Wizard provides a guided experience for creating new templates.

- The main component is `TemplateBuilderPageView` (`site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx`) [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx:69-80]().
- It uses a `wizardReducer` to manage the state of the wizard, including selected base infrastructure, modules, and customizations [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx:81-85]().
- Navigation between steps is managed by `searchParams` and `setSearchParams`, allowing browser back/forward functionality [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx:98-128]().
- Key steps include:
    - `BaseInfraSelectStep`: For selecting the base template [site/src/pages/TemplateBuilder/BaseInfraSelectStep.tsx]().
    - `BaseTemplateParametersStep`: For configuring parameters of the selected base template [site/src/pages/TemplateBuilder/BaseTemplateParametersStep.tsx]().
    - `ModuleSelectStep`: For adding and configuring modules [site/src/pages/TemplateBuilder/ModuleSelectStep.tsx]().
    - `ModuleSettingsStep`: For detailed configuration of individual modules [site/src/pages/TemplateBuilder/ModuleSettingsStep.tsx]().
    - `TemplateCustomizationsStep`: For final template customizations [site/src/pages/TemplateBuilder/TemplateCustomizationsStep.tsx]().
- The `SelectionSummary` component (`site/src/pages/TemplateBuilder/SelectionSummary.tsx`) provides a sidebar navigation and overview of the current selections, acting as a "back-stack" for completed steps [site/src/pages/TemplateBuilder/SelectionSummary.tsx:45-64]().

### Template Version Editor

- `TemplateVersionEditor` (`site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx`) offers an editing interface for template version files [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx:107-134]().
- Integrates a Monaco editor, file tree management utilities (`createFile`, `removeFile`, `updateFile`) [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx:56-74](), and build/publish workflows.
- Supports keyboard shortcuts (Ctrl+Enter to trigger preview builds) and tracks dirty states [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx:141-177]().

Sources: `site/src/pages/TemplatesPage/TemplatesPageView.tsx` [site/src/pages/TemplatesPage/TemplatesPageView.tsx:1-228](), `site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx` [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx:1-211](), `site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx` [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx:1-209](), `site/src/pages/TemplateBuilder/SelectionSummary.tsx` [site/src/pages/TemplateBuilder/SelectionSummary.tsx:1-241]()

---

## Code Entity to Natural Language Mapping Diagram

```mermaid
graph TB
  subgraph Workspace_UI
    WP["WorkspacesPage (site/src/pages/WorkspacesPage/WorkspacesPage.tsx)"]
    WPV["WorkspacesPageView (site/src/pages/WorkspacesPage/WorkspacesPageView.tsx)"]
    WT["WorkspacesTable (site/src/pages/WorkspacesPage/WorkspacesTable.tsx)"]
    WF["WorkspacesFilter (site/src/pages/WorkspacesPage/filter/WorkspacesFilter.tsx)"]
    WPB["WorkspacesButton (site/src/pages/WorkspacesPage/WorkspacesButton.tsx)"]
  end

  subgraph Workspace_Detail
    W["Workspace (site/src/pages/WorkspacePage/Workspace.tsx)"]
    WTBar["WorkspaceTopbar (site/src/pages/WorkspacePage/WorkspaceTopbar.tsx)"]
    WTL["WorkspaceTimings (site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx)"]
    WSA["WorkspaceActions (site/src/pages/WorkspacePage/WorkspaceActions/WorkspaceActions.tsx)"]
    WPN["WorkspaceNotifications (site/src/pages/WorkspacePage/WorkspaceNotifications/WorkspaceNotifications.tsx)"]
  end

  subgraph Create_Workspace
    CWP["CreateWorkspacePage (site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx)"]
    CWP_VIEW["CreateWorkspacePageView (site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx)"]
    DP["DynamicParameter (site/src/modules/workspaces/DynamicParameter/DynamicParameter.tsx)"]
  end

  subgraph Templates_UI
    TP["TemplatesPageView (site/src/pages/TemplatesPage/TemplatesPageView.tsx)"]
    TF["TemplatesFilter (site/src/pages/TemplatesPage/TemplatesFilter.tsx)"]
    TVE["TemplateVersionEditor (site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx)"]
    TBP["TemplateBuilderPageView (site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx)"]
    SS["SelectionSummary (site/src/pages/TemplateBuilder/SelectionSummary.tsx)"]
    BIS["BaseInfraSelectStep (site/src/pages/TemplateBuilder/BaseInfraSelectStep.tsx)"]
    BTPS["BaseTemplateParametersStep (site/src/pages/TemplateBuilder/BaseTemplateParametersStep.tsx)"]
    MSS["ModuleSelectStep (site/src/pages/TemplateBuilder/ModuleSelectStep.tsx)"]
    MS["ModuleSettingsStep (site/src/pages/TemplateBuilder/ModuleSettingsStep.tsx)"]
    TCS["TemplateCustomizationsStep (site/src/pages/TemplateBuilder/TemplateCustomizationsStep.tsx)"]
  end

  WP --> WPV
  WPV --> WT
  WPV --> WF
  WPV --> WPB
  WT -->|Batch Actions| APIWorkspaces["workspaces API (site/src/api/queries/workspaces.ts)"]
  W --> WTBar
  W --> WTL
  W --> WSA
  W --> WPN
  WTBar -->|Query| QuotaAPI["workspaceQuota API"]
  WTBar -->|Actions| APIWorkspaces
  CWP --> CWP_VIEW
  CWP_VIEW --> DP
  CWP_VIEW -->|onSubmit| APIWorkspaces
  TP --> TF
  TP -->|template list| APITemplates["templates API (site/src/api/queries/templates.ts)"]
  TVE -->|file management| APITemplateFiles["template files API"]
  TVE -->|publish/preview| APIBuilds["template version build API"]
  TBP --> SS
  TBP --> BIS
  TBP --> BTPS
  TBP --> MSS
  TBP --> MS
  TBP --> TCS
  TBP -->|onCreateTemplate| APITemplates
```
Sources: `site/src/pages/WorkspacesPage/WorkspacesPage.tsx`, `site/src/pages/WorkspacesPage/WorkspacesPageView.tsx` [site/src/pages/WorkspacesPage/WorkspacesPageView.tsx:1-216](), `site/src/pages/WorkspacesPage/WorkspacesTable.tsx` [site/src/pages/WorkspacesPage/WorkspacesTable.tsx:1-211](), `site/src/pages/WorkspacePage/WorkspaceTopbar.tsx` [site/src/pages/WorkspacePage/WorkspaceTopbar.tsx:1-207](), `site/src/pages/WorkspacePage/Workspace.tsx` [site/src/pages/WorkspacePage/Workspace.tsx:1-190](), `site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx` [site/src/modules/workspaces/WorkspaceTiming/WorkspaceTimings.tsx:1-217](), `site/src/pages/CreateWorkspacePage/CreateWorkspacePage.tsx`, `site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx` [site/src/pages/CreateWorkspacePage/CreateWorkspacePageView.tsx:1-191](), `site/src/pages/TemplatesPage/TemplatesPageView.tsx` [site/src/pages/TemplatesPage/TemplatesPageView.tsx:1-228](), `site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx` [site/src/pages/TemplateVersionEditorPage/TemplateVersionEditor.tsx:1-211](), `site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx` [site/src/pages/TemplateBuilder/TemplateBuilderPageView.tsx:1-209](), `site/src/pages/TemplateBuilder/SelectionSummary.tsx` [site/src/pages/TemplateBuilder/SelectionSummary.tsx:1-241](), `site/src/pages/TemplateBuilder/BaseInfraSelectStep.tsx`, `site/src/pages/TemplateBuilder/BaseTemplateParametersStep.tsx`, `site/src/pages/TemplateBuilder/ModuleSelectStep.tsx`, `site/src/pages/TemplateBuilder/ModuleSettingsStep.tsx`, `site/src/pages/TemplateBuilder/TemplateCustomizationsStep.tsx`

---

# Page: Admin, AI Settings and Shared Components

# Admin, AI Settings and Shared Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/audit_internal_test.go](coderd/audit_internal_test.go)
- [coderd/testdata/insights/template/disabled_week_deployment_wide.json.golden](coderd/testdata/insights/template/disabled_week_deployment_wide.json.golden)
- [site/.storybook/vitest.setup.ts](site/.storybook/vitest.setup.ts)
- [site/e2e/tests/organizationGroups.spec.ts](site/e2e/tests/organizationGroups.spec.ts)
- [site/src/api/queries/groups.ts](site/src/api/queries/groups.ts)
- [site/src/api/queries/organizations.ts](site/src/api/queries/organizations.ts)
- [site/src/components/Alert/Alert.test.tsx](site/src/components/Alert/Alert.test.tsx)
- [site/src/components/Alert/Alert.tsx](site/src/components/Alert/Alert.tsx)
- [site/src/components/Badge/Badge.stories.tsx](site/src/components/Badge/Badge.stories.tsx)
- [site/src/components/Badge/Badge.tsx](site/src/components/Badge/Badge.tsx)
- [site/src/components/CollapsibleSummary/CollapsibleSummary.stories.tsx](site/src/components/CollapsibleSummary/CollapsibleSummary.stories.tsx)
- [site/src/components/CollapsibleSummary/CollapsibleSummary.tsx](site/src/components/CollapsibleSummary/CollapsibleSummary.tsx)
- [site/src/components/DropdownMenu/DropdownMenu.tsx](site/src/components/DropdownMenu/DropdownMenu.tsx)
- [site/src/components/DropdownMenu/menuClasses.ts](site/src/components/DropdownMenu/menuClasses.ts)
- [site/src/components/ErrorBoundary/GlobalErrorBoundary.tsx](site/src/components/ErrorBoundary/GlobalErrorBoundary.tsx)
- [site/src/components/Filter/Filter.tsx](site/src/components/Filter/Filter.tsx)
- [site/src/components/Filter/FilterCombobox/FilterCombobox.stories.tsx](site/src/components/Filter/FilterCombobox/FilterCombobox.stories.tsx)
- [site/src/components/Filter/FilterCombobox/FilterCombobox.test.tsx](site/src/components/Filter/FilterCombobox/FilterCombobox.test.tsx)
- [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx](site/src/components/Filter/FilterCombobox/FilterCombobox.tsx)
- [site/src/components/Filter/FilterCombobox/filterQuery.test.ts](site/src/components/Filter/FilterCombobox/filterQuery.test.ts)
- [site/src/components/Filter/FilterCombobox/filterQuery.ts](site/src/components/Filter/FilterCombobox/filterQuery.ts)
- [site/src/components/Filter/FilterCombobox/primitives.tsx](site/src/components/Filter/FilterCombobox/primitives.tsx)
- [site/src/components/Filter/FilterCombobox/queries.ts](site/src/components/Filter/FilterCombobox/queries.ts)
- [site/src/components/Filter/FilterCombobox/types.ts](site/src/components/Filter/FilterCombobox/types.ts)
- [site/src/components/Filter/FilterCombobox/useFilterCombobox.ts](site/src/components/Filter/FilterCombobox/useFilterCombobox.ts)
- [site/src/components/HelpPopover/HelpPopover.tsx](site/src/components/HelpPopover/HelpPopover.tsx)
- [site/src/components/LinearProgress/LinearProgress.stories.tsx](site/src/components/LinearProgress/LinearProgress.stories.tsx)
- [site/src/components/LinearProgress/LinearProgress.tsx](site/src/components/LinearProgress/LinearProgress.tsx)
- [site/src/components/Link/Link.test.tsx](site/src/components/Link/Link.test.tsx)
- [site/src/components/Link/Link.tsx](site/src/components/Link/Link.tsx)
- [site/src/components/MultiUserSelect/MultiUserSelect.stories.tsx](site/src/components/MultiUserSelect/MultiUserSelect.stories.tsx)
- [site/src/components/Paywall/PaywallPremium.stories.tsx](site/src/components/Paywall/PaywallPremium.stories.tsx)
- [site/src/components/SettingsHeader/SettingsHeader.tsx](site/src/components/SettingsHeader/SettingsHeader.tsx)
- [site/src/components/TableEmpty/TableEmpty.stories.tsx](site/src/components/TableEmpty/TableEmpty.stories.tsx)
- [site/src/components/TableEmpty/TableEmpty.tsx](site/src/components/TableEmpty/TableEmpty.tsx)
- [site/src/hooks/useUnsavedChangesPrompt.ts](site/src/hooks/useUnsavedChangesPrompt.ts)
- [site/src/modules/aiModels/ModelConfigFields.tsx](site/src/modules/aiModels/ModelConfigFields.tsx)
- [site/src/modules/aiModels/providerStates.test.ts](site/src/modules/aiModels/providerStates.test.ts)
- [site/src/modules/aiModels/providerStates.ts](site/src/modules/aiModels/providerStates.ts)
- [site/src/modules/dashboard/Navbar/ProxyMenu.stories.tsx](site/src/modules/dashboard/Navbar/ProxyMenu.stories.tsx)
- [site/src/modules/dashboard/Navbar/ProxyMenu.tsx](site/src/modules/dashboard/Navbar/ProxyMenu.tsx)
- [site/src/modules/management/DeploymentSidebarView.tsx](site/src/modules/management/DeploymentSidebarView.tsx)
- [site/src/modules/provisioners/Provisioner.tsx](site/src/modules/provisioners/Provisioner.tsx)
- [site/src/modules/provisioners/ProvisionerTag.tsx](site/src/modules/provisioners/ProvisionerTag.tsx)
- [site/src/modules/roles/RoleSelector.stories.tsx](site/src/modules/roles/RoleSelector.stories.tsx)
- [site/src/modules/roles/RoleSelector.tsx](site/src/modules/roles/RoleSelector.tsx)
- [site/src/modules/roles/RoleSelectorDialog.tsx](site/src/modules/roles/RoleSelectorDialog.tsx)
- [site/src/modules/roles/index.ts](site/src/modules/roles/index.ts)
- [site/src/modules/workspaces/status.ts](site/src/modules/workspaces/status.ts)
- [site/src/pages/AIBridgePage/TokenBadges.test.tsx](site/src/pages/AIBridgePage/TokenBadges.test.tsx)
- [site/src/pages/AISettingsPage/MCPServersPage/components/MCPServerFormFieldPrimitives.tsx](site/src/pages/AISettingsPage/MCPServersPage/components/MCPServerFormFieldPrimitives.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.stories.tsx](site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.stories.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.test.tsx](site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.test.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.tsx](site/src/pages/AISettingsPage/ModelsPage/ModelsPageView.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ChatModelSharingDialog.stories.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ChatModelSharingDialog.stories.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ChatModelSharingDialog.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ChatModelSharingDialog.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.stories.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.stories.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelFormFields.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelFormFields.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelFormHeader.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelFormHeader.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelFormProviderSelect.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelFormProviderSelect.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelRow.stories.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelRow.stories.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/components/ModelRow.tsx](site/src/pages/AISettingsPage/ModelsPage/components/ModelRow.tsx)
- [site/src/pages/AISettingsPage/ModelsPage/testFixtures.ts](site/src/pages/AISettingsPage/ModelsPage/testFixtures.ts)
- [site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPage.tsx](site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPage.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPageView.stories.tsx](site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPageView.stories.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPageView.tsx](site/src/pages/AISettingsPage/ProvidersPage/AddProviderPage/AddProviderPageView.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/ProvidersPageView.stories.tsx](site/src/pages/AISettingsPage/ProvidersPage/ProvidersPageView.stories.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/ProvidersPageView.tsx](site/src/pages/AISettingsPage/ProvidersPage/ProvidersPageView.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.stories.tsx](site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.stories.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.test.tsx](site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.test.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.tsx](site/src/pages/AISettingsPage/ProvidersPage/UpdateProviderPage/UpdateProviderPageView.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.stories.tsx](site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.stories.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx](site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderRow.stories.tsx](site/src/pages/AISettingsPage/ProvidersPage/components/ProviderRow.stories.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderRow.tsx](site/src/pages/AISettingsPage/ProvidersPage/components/ProviderRow.tsx)
- [site/src/pages/AISettingsPage/ProvidersPage/components/addableProviderTypes.ts](site/src/pages/AISettingsPage/ProvidersPage/components/addableProviderTypes.ts)
- [site/src/pages/AISettingsPage/ProvidersPage/components/providerFormApiMap.test.ts](site/src/pages/AISettingsPage/ProvidersPage/components/providerFormApiMap.test.ts)
- [site/src/pages/AISettingsPage/ProvidersPage/components/providerFormApiMap.ts](site/src/pages/AISettingsPage/ProvidersPage/components/providerFormApiMap.ts)
- [site/src/pages/AgentsPage/components/UserCompactionThresholdSettings.stories.tsx](site/src/pages/AgentsPage/components/UserCompactionThresholdSettings.stories.tsx)
- [site/src/pages/AgentsPage/components/UserCompactionThresholdSettings.tsx](site/src/pages/AgentsPage/components/UserCompactionThresholdSettings.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/AuditLogDescription.stories.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/AuditLogDescription.stories.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/AuditLogDescription.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/AuditLogDescription.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/BuildAuditDescription.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogDescription/BuildAuditDescription.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/AuditLogDiff.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/AuditLogDiff.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/auditUtils.test.ts](site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/auditUtils.test.ts)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/auditUtils.ts](site/src/pages/AuditPage/AuditLogRow/AuditLogDiff/auditUtils.ts)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogRow.stories.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogRow.stories.tsx)
- [site/src/pages/AuditPage/AuditLogRow/AuditLogRow.tsx](site/src/pages/AuditPage/AuditLogRow/AuditLogRow.tsx)
- [site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogDescription/ConnectionLogDescription.stories.tsx](site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogDescription/ConnectionLogDescription.stories.tsx)
- [site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogDescription/ConnectionLogDescription.tsx](site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogDescription/ConnectionLogDescription.tsx)
- [site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogRow.tsx](site/src/pages/ConnectionLogPage/ConnectionLogRow/ConnectionLogRow.tsx)
- [site/src/pages/CreateTemplatePage/BuildLogsDrawer.stories.tsx](site/src/pages/CreateTemplatePage/BuildLogsDrawer.stories.tsx)
- [site/src/pages/CreateTemplatePage/BuildLogsDrawer.tsx](site/src/pages/CreateTemplatePage/BuildLogsDrawer.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.stories.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.stories.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.test.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.test.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerDialog.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerItem.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerItem.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerSettings.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AnnouncementBannerSettings.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPage.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPage.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPageView.stories.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPageView.stories.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPageView.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/AppearanceSettingsPageView.tsx)
- [site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/BannerColorPicker.tsx](site/src/pages/DeploymentSettingsPage/AppearanceSettingsPage/BannerColorPicker.tsx)
- [site/src/pages/DeploymentSettingsPage/Fieldset.tsx](site/src/pages/DeploymentSettingsPage/Fieldset.tsx)
- [site/src/pages/DeploymentSettingsPage/NotificationsPage/NotificationEvents.tsx](site/src/pages/DeploymentSettingsPage/NotificationsPage/NotificationEvents.tsx)
- [site/src/pages/GroupsPage/AICostControl.tsx](site/src/pages/GroupsPage/AICostControl.tsx)
- [site/src/pages/GroupsPage/CreateGroupPage.tsx](site/src/pages/GroupsPage/CreateGroupPage.tsx)
- [site/src/pages/GroupsPage/CreateGroupPageView.stories.tsx](site/src/pages/GroupsPage/CreateGroupPageView.stories.tsx)
- [site/src/pages/GroupsPage/CreateGroupPageView.tsx](site/src/pages/GroupsPage/CreateGroupPageView.tsx)
- [site/src/pages/GroupsPage/GroupMembersPage.tsx](site/src/pages/GroupsPage/GroupMembersPage.tsx)
- [site/src/pages/GroupsPage/GroupPage.stories.tsx](site/src/pages/GroupsPage/GroupPage.stories.tsx)
- [site/src/pages/GroupsPage/GroupPage.tsx](site/src/pages/GroupsPage/GroupPage.tsx)
- [site/src/pages/GroupsPage/GroupSettingsPage.tsx](site/src/pages/GroupsPage/GroupSettingsPage.tsx)
- [site/src/pages/GroupsPage/GroupSettingsPageView.stories.tsx](site/src/pages/GroupsPage/GroupSettingsPageView.stories.tsx)
- [site/src/pages/GroupsPage/GroupSettingsPageView.tsx](site/src/pages/GroupsPage/GroupSettingsPageView.tsx)
- [site/src/pages/GroupsPage/GroupsPage.tsx](site/src/pages/GroupsPage/GroupsPage.tsx)
- [site/src/pages/GroupsPage/GroupsPageView.stories.tsx](site/src/pages/GroupsPage/GroupsPageView.stories.tsx)
- [site/src/pages/GroupsPage/GroupsPageView.tsx](site/src/pages/GroupsPage/GroupsPageView.tsx)
- [site/src/pages/GroupsPage/UserAIBudgetOverrideDialog.stories.tsx](site/src/pages/GroupsPage/UserAIBudgetOverrideDialog.stories.tsx)
- [site/src/pages/GroupsPage/UserAIBudgetOverrideDialog.tsx](site/src/pages/GroupsPage/UserAIBudgetOverrideDialog.tsx)
- [site/src/pages/HealthPage/AccessURLPage.tsx](site/src/pages/HealthPage/AccessURLPage.tsx)
- [site/src/pages/HealthPage/Content.tsx](site/src/pages/HealthPage/Content.tsx)
- [site/src/pages/HealthPage/DERPPage.tsx](site/src/pages/HealthPage/DERPPage.tsx)
- [site/src/pages/HealthPage/DERPRegionPage.tsx](site/src/pages/HealthPage/DERPRegionPage.tsx)
- [site/src/pages/HealthPage/DatabasePage.tsx](site/src/pages/HealthPage/DatabasePage.tsx)
- [site/src/pages/HealthPage/MuteWarningsButton.tsx](site/src/pages/HealthPage/MuteWarningsButton.tsx)
- [site/src/pages/HealthPage/ProvisionerDaemonsPage.tsx](site/src/pages/HealthPage/ProvisionerDaemonsPage.tsx)
- [site/src/pages/HealthPage/WebsocketPage.tsx](site/src/pages/HealthPage/WebsocketPage.tsx)
- [site/src/pages/HealthPage/WorkspaceProxyPage.tsx](site/src/pages/HealthPage/WorkspaceProxyPage.tsx)
- [site/src/pages/LoginPage/OAuthSignInForm.tsx](site/src/pages/LoginPage/OAuthSignInForm.tsx)
- [site/src/pages/OrganizationSettingsPage/OrganizationMembersPage.test.tsx](site/src/pages/OrganizationSettingsPage/OrganizationMembersPage.test.tsx)
- [site/src/pages/OrganizationSettingsPage/OrganizationMembersPage.tsx](site/src/pages/OrganizationSettingsPage/OrganizationMembersPage.tsx)
- [site/src/pages/OrganizationSettingsPage/OrganizationMembersPageView.stories.tsx](site/src/pages/OrganizationSettingsPage/OrganizationMembersPageView.stories.tsx)
- [site/src/pages/OrganizationSettingsPage/OrganizationMembersPageView.tsx](site/src/pages/OrganizationSettingsPage/OrganizationMembersPageView.tsx)
- [site/src/pages/OrganizationSettingsPage/OrganizationMembersTable.tsx](site/src/pages/OrganizationSettingsPage/OrganizationMembersTable.tsx)
- [site/src/pages/TemplatePage/TemplateInsightsPage/IntervalMenu.tsx](site/src/pages/TemplatePage/TemplateInsightsPage/IntervalMenu.tsx)
- [site/src/pages/TemplatePage/TemplateInsightsPage/TemplateInsightsPage.stories.tsx](site/src/pages/TemplatePage/TemplateInsightsPage/TemplateInsightsPage.stories.tsx)
- [site/src/pages/TemplatePage/TemplateInsightsPage/TemplateInsightsPage.tsx](site/src/pages/TemplatePage/TemplateInsightsPage/TemplateInsightsPage.tsx)
- [site/src/pages/TemplatePage/TemplateInsightsPage/WeekPicker.tsx](site/src/pages/TemplatePage/TemplateInsightsPage/WeekPicker.tsx)
- [site/src/pages/TemplateVersionEditorPage/ProvisionerTagsPopover.tsx](site/src/pages/TemplateVersionEditorPage/ProvisionerTagsPopover.tsx)
- [site/src/pages/TemplateVersionPage/TemplateVersionPageView.tsx](site/src/pages/TemplateVersionPage/TemplateVersionPageView.tsx)
- [site/src/pages/UserSettingsPage/SecurityPage/SecurityPageView.stories.tsx](site/src/pages/UserSettingsPage/SecurityPage/SecurityPageView.stories.tsx)
- [site/src/pages/UserSettingsPage/SecurityPage/SingleSignOnSection.tsx](site/src/pages/UserSettingsPage/SecurityPage/SingleSignOnSection.tsx)
- [site/src/pages/UsersPage/UsersPage.stories.tsx](site/src/pages/UsersPage/UsersPage.stories.tsx)
- [site/src/pages/UsersPage/UsersPage.tsx](site/src/pages/UsersPage/UsersPage.tsx)
- [site/src/pages/UsersPage/UsersPageView.stories.tsx](site/src/pages/UsersPage/UsersPageView.stories.tsx)
- [site/src/pages/UsersPage/UsersPageView.tsx](site/src/pages/UsersPage/UsersPageView.tsx)
- [site/src/pages/UsersPage/UsersTable.stories.tsx](site/src/pages/UsersPage/UsersTable.stories.tsx)
- [site/src/pages/UsersPage/UsersTable.tsx](site/src/pages/UsersPage/UsersTable.tsx)
- [site/src/pages/UsersPage/storybookData/groups.ts](site/src/pages/UsersPage/storybookData/groups.ts)
- [site/src/pages/WorkspacePage/WorkspaceBuildProgress.tsx](site/src/pages/WorkspacePage/WorkspaceBuildProgress.tsx)
- [site/src/pages/WorkspacesPage/BatchUpdateModalForm.stories.tsx](site/src/pages/WorkspacesPage/BatchUpdateModalForm.stories.tsx)
- [site/src/pages/WorkspacesPage/BatchUpdateModalForm.tsx](site/src/pages/WorkspacesPage/BatchUpdateModalForm.tsx)
- [site/src/pages/WorkspacesPage/WorkspacesButton.tsx](site/src/pages/WorkspacesPage/WorkspacesButton.tsx)
- [site/src/pages/WorkspacesPage/filter/WorkspacesFilter.stories.tsx](site/src/pages/WorkspacesPage/filter/WorkspacesFilter.stories.tsx)
- [site/src/pages/WorkspacesPage/filter/WorkspacesFilter.test.tsx](site/src/pages/WorkspacesPage/filter/WorkspacesFilter.test.tsx)
- [site/src/pages/WorkspacesPage/filter/WorkspacesFilter.tsx](site/src/pages/WorkspacesPage/filter/WorkspacesFilter.tsx)
- [site/src/pages/WorkspacesPage/filter/categoryOptions.test.ts](site/src/pages/WorkspacesPage/filter/categoryOptions.test.ts)
- [site/src/pages/WorkspacesPage/filter/categoryOptions.tsx](site/src/pages/WorkspacesPage/filter/categoryOptions.tsx)
- [site/src/testHelpers/handlers.ts](site/src/testHelpers/handlers.ts)
- [site/src/testHelpers/users.ts](site/src/testHelpers/users.ts)
- [site/src/utils/currency.ts](site/src/utils/currency.ts)
- [site/src/utils/formUtils.test.ts](site/src/utils/formUtils.test.ts)
- [site/src/utils/formUtils.ts](site/src/utils/formUtils.ts)

</details>





This page documents detailed implementation aspects, data flows, and key UI components for the admin, AI settings, and shared UI elements in the Coder frontend codebase (`site/`). It covers deployment and organization settings focusing on groups, roles, and IdP sync, AI provider/model and Model Control Plane (MCP) settings, AI Bridge session views, license banners, and shared component libraries such as filters, comboboxes, badges, and dialogs.

---

## 1. Deployment and Organization Settings: Groups and Roles

### Overview

Coder supports organizational multi-tenancy, enabling management of users, groups, roles, and permissions to control access and usage inside an organization or deployment. The Groups and Roles admin UI provides the ability to create, view, update, and delete groups, manage group memberships, configure IdP group/role sync settings, and monitor AI budgets [site/src/pages/GroupsPage/GroupsPageView.tsx:104-123]().

### Key Components and Functionality

- **GroupPage (`site/src/pages/GroupsPage/GroupPage.tsx`)**  
  Core page for managing an individual group, loading group metadata, members, and permissions asynchronously using React Query [site/src/pages/GroupsPage/GroupPage.tsx:68-84](). It conditionally renders tabs for members listing and group settings if the user has update permissions [site/src/pages/GroupsPage/GroupPage.tsx:178-193]().  
  Features:  
  - Fetches group details and permissions (excluding member data in the main query) [site/src/pages/GroupsPage/GroupPage.tsx:68-84]().  
  - Uses paginated queries to fetch group members [site/src/pages/GroupsPage/GroupPage.tsx:71-73]().  
  - Supports adding members with a multi-user select dialog (`AddUsersDialog`) [site/src/pages/GroupsPage/GroupPage.tsx:137-146]().  
  - Allows group deletion with confirmation dialogs [site/src/pages/GroupsPage/GroupPage.tsx:212-227]().  
  - Conditionally enables UI elements based on permissions (`canUpdateGroup`) [site/src/pages/GroupsPage/GroupPage.tsx:134-158]().

- **GroupMembersPage (`site/src/pages/GroupsPage/GroupMembersPage.tsx`)**  
  Presents the list of users in the group with advanced AI spend and budget information if AI Bridge features are enabled [site/src/pages/GroupsPage/GroupMembersPage.tsx:77-90](). It queries:  
  - AI spend for the logged-in user via `meAISpend` [site/src/pages/GroupsPage/GroupMembersPage.tsx:78-81]().  
  - Group AI budget via `groupAIBudget` [site/src/pages/GroupsPage/GroupMembersPage.tsx:82-85]().  
  - AI spend for each member in the group via `groupMembersAISpend` [site/src/pages/GroupsPage/GroupMembersPage.tsx:86-90]().  
  Enables removing members and setting user-specific AI budget overrides [site/src/pages/GroupsPage/GroupMembersPage.tsx:71-75]().

- **GroupsPageView (`site/src/pages/GroupsPage/GroupsPageView.tsx`)**  
  Displays a table of all groups with columns for name, user count, and AI spend budgets [site/src/pages/GroupsPage/GroupsPageView.tsx:145-174](). It uses `joinGroupsSpend` to correlate group summary data with organization AI spend metadata [site/src/pages/GroupsPage/GroupsPageView.tsx:59-74]().  
  It respects feature flags and entitlements, rendering a `PremiumPaywall` if groups are disabled [site/src/pages/GroupsPage/GroupsPageView.tsx:125-137]().

- **IdP Sync Settings (`site/src/api/queries/organizations.ts`)**  
  Supports retrieving and updating group and role identity provider synchronization mappings through `groupIdpSyncSettings`, `patchGroupSyncSettings`, and `roleIdpSyncSettings` API endpoints [site/src/api/queries/organizations.ts:209-238]().

### Data Flow

- React Query is employed with designated query keys and API wrapper functions (`group`, `groupMembers`, `groupPermissions`) for fetching data [site/src/pages/GroupsPage/GroupPage.tsx:68-84]().  
- Mutations such as adding/removing members and deleting groups trigger cache invalidation to refresh data [site/src/api/queries/organizations.ts:39-44]().  
- AI budgets and spend data augment member and group listings, joined client-side before rendering [site/src/pages/GroupsPage/GroupsPageView.tsx:59-74]().

### Diagram: Groups & Roles Management Data Flow

```mermaid
flowchart TD
  GroupPageUI["GroupPage.tsx"]
  MembersUI["GroupMembersPage.tsx"]
  GroupsView["GroupsPageView.tsx"]
  API["API Methods: API.getGroup / API.getGroupMembers / API.getOrganizationPaginatedMembers"]
  QueryClient["React Query Client"]

  GroupPageUI -->|fetch group info| API
  GroupPageUI -->|fetch permissions| API
  GroupPageUI -->|fetch members list| API
  GroupPageUI -->|add members / delete group mutations| API
  MembersUI -->|fetch group members AI spend| API
  MembersUI -->|fetch user & group AI budgets| API
  GroupsView -->|joinGroupsSpend| QueryClient
  API -.-> QueryClient
  QueryClient -.-> GroupPageUI
  QueryClient -.-> MembersUI
  QueryClient -.-> GroupsView
```

Sources:  
- `site/src/pages/GroupsPage/GroupPage.tsx:60-227`
- `site/src/pages/GroupsPage/GroupMembersPage.tsx:57-125`
- `site/src/pages/GroupsPage/GroupsPageView.tsx:55-192`
- `site/src/api/queries/organizations.ts:203-238`

---

## 2. AI Providers, Models, and MCP Settings

### Overview

The AI Settings pages provide configuration for AI gateway providers, models, and Model Control Plane (MCP) governance. Providers can be OpenAI, Anthropic, AWS Bedrock, Azure, Google, and others. The settings UI supports setting protocols, credentials, API keys, endpoints, and enables governance features via MCP.

### Implementation Details

- **ModelForm (`site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.tsx`)**  
  Manages adding and updating chat models, handling model identifiers, context limits, pricing lookups, and default model assignments [site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.stories.tsx:43-202](). It alerts users when replacing default models or leaving with unsaved changes.
- **ProviderForm (`site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx`)**  
  Manages the provider CRUD form using Formik for state and Yup for validation. It dynamically adapts fields and validation depending on provider type and editing state. Features:  
  - Provider type selection controls related fields such as base URL, protocol, and model IDs.  
  - Authentication method fields change depending on provider (e.g., API key, AWS access keys).  
  - Validation includes regex for AWS Bedrock URLs to extract region and validate hostnames [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx:66-71]().  
  - Supports masking saved credentials (`SAVED_CREDENTIAL_MASK`) [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx:74](), updating only when changed.  

### Data Flow and Validation

- The form state lifecycle is handled by Formik (`useFormik`) [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx:1]().  
- When provider type changes, default values and placeholders update dynamically [site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx:145-170]().  
- On submit, validated form data is sent to backend API to persist changes.

### Diagram: AI Provider Configuration Form to API

```mermaid
flowchart TD
  User["User Input - ProviderForm.tsx"]
  FormikState["Formik Form State"]
  YupValidation["Yup Schema Validation"]
  APIUpdate["API Provider Update Endpoint API.updateProvider"]

  User --> FormikState
  FormikState --> YupValidation
  YupValidation --> FormikState
  FormikState -->|onSubmit| APIUpdate
  APIUpdate -->|persist| BackendDB["Backend Database"]
  BackendDB -->|reload| User
```

Sources:  
- `site/src/pages/AISettingsPage/ModelsPage/components/ModelForm.stories.tsx:43-202`
- `site/src/pages/AISettingsPage/ProvidersPage/components/ProviderForm.tsx:1-196`

---

## 3. AI Bridge Session Views and Cost Control

### Overview

AI Bridge acts as the AI governance gateway, providing auditing, budgeting, and monitoring around AI calls. The session views and group spend metrics allow inspection of AI interaction sessions and threads with detail on calls, prompts, tools, and logs.

### Key Components

- **SessionTimeline (`site/src/pages/AIBridgePage/SessionThreadsPage/SessionTimeline/SessionTimeline.tsx`)**  
  Displays an AI Bridge session thread timeline with detailed expandable sections for network calls, AI prompts, tool calls, and internal agent loops. It supports interactive expansions, collapsible sections, and inline metadata presentation.  
- **AIBudgetUsage & Group Budgets (`site/src/pages/GroupsPage/GroupsPageView.tsx`)**  
  Displays approximate AI spend compared to the group's AI budget for the active period, utilizing `GroupWithSpend` joins and status tooltip indicators [site/src/pages/GroupsPage/GroupsPageView.tsx:55-74]().

### Data Flow and UX

- Data representing thread logs and session details are passed as props with detailed AI Bridge logging objects.  
- React `useState` manages toggles for expand/collapse and detail visibility.  

### Diagram: AI Bridge Session Timeline Component Structure

```mermaid
graph TD
  SessionTimeline["SessionTimeline.tsx"]
  ExpandableText["ExpandableText Component"]
  AgenticLoopTable["AgenticLoopTable Component"]
  NetworkCallsTable["NetworkCallsTable Component"]
  PromptTable["PromptTable Component"]
  ToolCallTable["ToolCallTable Component"]

  SessionTimeline --> ExpandableText
  SessionTimeline --> AgenticLoopTable
  SessionTimeline --> NetworkCallsTable
  SessionTimeline --> PromptTable
  SessionTimeline --> ToolCallTable
```

Sources:  
- `site/src/pages/GroupsPage/GroupsPageView.tsx:55-192`

---

## 4. License Banner and Deployment Status

### Overview

The deployment and license banners provide persistent status feedback and usage insight for operators.

- The **DeploymentBannerView** is a sticky footer shown on the dashboard that reports deployment health status, workspace counts, network activity, and latency information.
- The **License Banner** (not explicitly shown in provided files but implied by "license banner" in the prompt) typically displays information about the current license, such as expiration dates or feature limitations, often with warnings if the license is invalid or expiring.

### Implementation Highlights

- Uses React hooks (`useState`, `useEffect`) to poll deployment status and workspace data.  
- Visualizes health problems using alert icons with links to the dedicated health checking page.  
- Displays workspace counts across lifecycle states (pending, starting, running, stopped, failed).  

Sources:  
- `site/src/api/queries/organizations.ts:1-238`

---

## 5. Shared UI Components: Filter, Combobox, Dialog, and Badges

### 5.1 FilterCombobox and Primitives

- **FilterCombobox (`site/src/components/Filter/FilterCombobox/FilterCombobox.tsx`)**:  
  A sophisticated filter input combining a text box with chips representing active filters and a command-palette style dropdown menu [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:103-110]().  
  It supports categories of filters, inline filtering options, debounced fetching of options, error handling, and keyboard and pointer interactions including flyout menus on hover or keyboard navigation [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:96-102]().  

- **Primitives (`site/src/components/Filter/FilterCombobox/primitives.tsx`)**:  
  Provides low-level building blocks based on the `cmdk` library (command menus) and Radix UI's Popover primitives for positioning and dismissals.  
  Facilities include a controlled highlight state via refs and integration of keyboard and mouse pointer events to provide a smooth navigation and accessibility experience.

- Key state managed includes open/close state, input text, active filter category, highlighted selection, and chip management via `useFilterCombobox` [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:111-144]().  
- The input component can display error messages below, and supports keyboard navigation keys like arrow keys, home/end, and custom Ctrl+key combos.

### 5.2 Badges and Styling Primitives (`site/src/components/Badge/Badge.tsx`)

- Uses `class-variance-authority` (cva) to define component variants (`default`, `outline`, `dashed`, `warning`, `destructive`, `green`, `purple`, `magenta`, `info`) and sizing options (`sm`, `md`) [site/src/components/Badge/Badge.tsx:9-42]().  
- Supports compound variants to handle interactive hover styling over distinct variants [site/src/components/Badge/Badge.tsx:48-64]().

### 5.3 Dialogs and Confirmation Screens

- Usage of **Dialog Components** (e.g., `DeleteDialog`, `ConfirmDialog`) is widespread in admin areas like groups or provider updates.  
- These dialogs are implemented with Radix primitives, support proper accessibility with roles and keyboard handling, and have consistent styling and footers with confirm/cancel buttons.

### Data Flow and User Interaction

- The FilterCombobox raises change events (`onChange`) when the filter query changes, allowing parent components to control applied filters [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:83-86]().  
- Async calls fetch available filter options per category with loading and error states visible inside the dropdown [site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:117-121]().  

### Diagram: FilterCombobox Component State and Interaction

```mermaid
flowchart TD
  User["User Input / Navigation"]
  FilterCombobox["FilterCombobox.tsx"]
  useFilterCombobox["useFilterCombobox Hook"]
  innerState["State: open, inputValue, activeCategory, chips"]
  QueryUpdate["onChange callback updates query string"]

  User --> FilterCombobox
  FilterCombobox --> useFilterCombobox
  useFilterCombobox --> innerState
  User --> innerState
  innerState --> QueryUpdate
  QueryUpdate --> FilterCombobox
```

Sources:  
- `site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:83-144`
- `site/src/components/Badge/Badge.tsx:5-75`

---

## 6. Summary Diagram: Mapping Natural Language Features to Code Artifacts

```mermaid
graph TD
  subgraph AdminAIandShared["Admin, AI Settings & Shared UI"]
    Groups["Groups & Roles Management"]
    AIProviders["AI Providers & MCP Settings"]
    AIBridgeSessions["AI Bridge Session Views"]
    DeploymentBanner["Deployment & License Banner"]
    SharedUI["Shared Components: Filter, Combobox, Badge, Dialog"]
  end

  subgraph CodeEntities["Code Entities"]
    GroupPage["GroupPage.tsx"]
    GroupMembersPage["GroupMembersPage.tsx"]
    GroupsPageView["GroupsPageView.tsx"]
    ProviderForm["ProviderForm.tsx"]
    SessionTimeline["SessionTimeline.tsx"]
    FilterCombobox["FilterCombobox.tsx"]
    Badge["Badge.tsx"]
  end

  Groups -->|implemented in| GroupPage
  Groups --> GroupMembersPage
  Groups --> GroupsPageView
  AIProviders --> ProviderForm
  AIBridgeSessions --> SessionTimeline
  DeploymentBanner --> GroupsPageView
  SharedUI --> FilterCombobox
  SharedUI --> Badge
```

Sources:  
- `site/src/pages/GroupsPage/GroupPage.tsx:60-227`
- `site/src/components/Badge/Badge.tsx:9-72`
- `site/src/components/Filter/FilterCombobox/FilterCombobox.tsx:83-144`

---

# Page: CLI (coder command)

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

# Page: Server Command and Startup

# Server Command and Startup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/root.go](cli/root.go)
- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_--help.golden](cli/testdata/coder_--help.golden)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [coderd/database/queries/connectionlogs.sql](coderd/database/queries/connectionlogs.sql)
- [codersdk/connectionlog.go](codersdk/connectionlog.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/admin/monitoring/connection-logs.md](docs/admin/monitoring/connection-logs.md)
- [docs/admin/monitoring/health-check.md](docs/admin/monitoring/health-check.md)
- [docs/admin/monitoring/index.md](docs/admin/monitoring/index.md)
- [docs/admin/monitoring/logs.md](docs/admin/monitoring/logs.md)
- [docs/admin/monitoring/metrics.md](docs/admin/monitoring/metrics.md)
- [docs/admin/monitoring/notifications/slack.md](docs/admin/monitoring/notifications/slack.md)
- [docs/admin/monitoring/notifications/teams.md](docs/admin/monitoring/notifications/teams.md)
- [docs/admin/monitoring/trace-connections.md](docs/admin/monitoring/trace-connections.md)
- [docs/admin/networking/high-availability.md](docs/admin/networking/high-availability.md)
- [docs/admin/networking/troubleshooting.md](docs/admin/networking/troubleshooting.md)
- [docs/admin/networking/wildcard-access-url.md](docs/admin/networking/wildcard-access-url.md)
- [docs/admin/security/database-encryption.md](docs/admin/security/database-encryption.md)
- [docs/admin/security/index.md](docs/admin/security/index.md)
- [docs/admin/security/secrets.md](docs/admin/security/secrets.md)
- [docs/admin/setup/index.md](docs/admin/setup/index.md)
- [docs/admin/templates/extending-templates/modules.md](docs/admin/templates/extending-templates/modules.md)
- [docs/admin/templates/extending-templates/provider-authentication.md](docs/admin/templates/extending-templates/provider-authentication.md)
- [docs/manifest/admin/monitoring.yml](docs/manifest/admin/monitoring.yml)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [docs/reference/cli/ai-gateway/keys/create.md](docs/reference/cli/ai-gateway/keys/create.md)
- [docs/reference/cli/index.md](docs/reference/cli/index.md)
- [docs/tutorials/best-practices/security-best-practices.md](docs/tutorials/best-practices/security-best-practices.md)
- [docs/tutorials/best-practices/speed-up-templates.md](docs/tutorials/best-practices/speed-up-templates.md)
- [enterprise/cli/aigateway.go](enterprise/cli/aigateway.go)
- [enterprise/cli/aigateway_test.go](enterprise/cli/aigateway_test.go)
- [enterprise/cli/boundary.go](enterprise/cli/boundary.go)
- [enterprise/cli/boundary_test.go](enterprise/cli/boundary_test.go)
- [enterprise/cli/root.go](enterprise/cli/root.go)
- [enterprise/cli/server_dbcrypt_test.go](enterprise/cli/server_dbcrypt_test.go)
- [enterprise/cli/testdata/coder_--help.golden](enterprise/cli/testdata/coder_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_--help.golden](enterprise/cli/testdata/coder_ai-gateway_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_create_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_create_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_delete_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_delete_--help.golden)
- [enterprise/cli/testdata/coder_ai-gateway_keys_list_--help.golden](enterprise/cli/testdata/coder_ai-gateway_keys_list_--help.golden)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [enterprise/coderd/connectionlog.go](enterprise/coderd/connectionlog.go)
- [enterprise/coderd/connectionlog_test.go](enterprise/coderd/connectionlog_test.go)
- [enterprise/dbcrypt/cliutil.go](enterprise/dbcrypt/cliutil.go)
- [enterprise/dbcrypt/cliutil_test.go](enterprise/dbcrypt/cliutil_test.go)
- [enterprise/dbcrypt/dbcrypt.go](enterprise/dbcrypt/dbcrypt.go)
- [enterprise/dbcrypt/dbcrypt_internal_test.go](enterprise/dbcrypt/dbcrypt_internal_test.go)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



This page details the implementation of the `server` command bootstrap located in `cli/server.go` of the Coder CLI. This file boots the API server environment, configuring and wiring critical subsystems including deployment values, TLS, embedded Postgres database, OIDC authentication, Prometheus metrics, dev tunnels, graceful shutdown, and enterprise server wiring. It is a core leaf package responsible for initializing and orchestrating the control plane API server process in Coder's architecture.

---

## Purpose and Scope

The `cli/server.go` file implements the startup flow of the `server` command that initializes the main Coder API server process (`coderd`). This file handles:

- Loading and injecting deployment configuration values.
- TLS configuration and certificate generation or loading.
- Initialization of embedded Postgres for local development.
- OIDC OpenID Connect authentication setup and validation.
- Prometheus metrics and OpenTelemetry tracing setup.
- Dev tunnel (`WGTunnel`) bootstrap for workspace connectivity.
- Signal handling and graceful shutdown of the server.
- Enterprise extensions injection to build on top of the AGPL server core.

Sources: [cli/server.go:1-195]()

---

## Key Components and Data Flow

### 1. Deployment Values Loading

The server command begins by loading deployment configuration values (`DeploymentValues`) from the CLI context and environment. These values configure aspects such as:

- Database connection strings and embedded Postgres options.
- OIDC provider configuration.
- TLS certificates and keys.
- Prometheus and telemetry options.
- Tunnel configurations and enterprise feature flags.

These deployment values flow into the construction of the API server handlers and middlewares, enabling dynamic and declarative server setup.

Sources: [cli/server.go:1-195]()

### 2. TLS Setup and Certificate Management

TLS is configured either by using provided certificates or by generating ephemeral self-signed certificates for development, ensuring secure HTTPS connections to the API server.

- The server attempts to load specified TLS certificates from the deployment values.
- If certificates are absent and the environment is development, it generates self-signed certificates using elliptic curves (ECDSA P256).
- TLS config is carefully constructed for use by the HTTP server in `coderd`.

Sources: [cli/server.go:1-195]()

### 3. Embedded Postgres Initialization

For local developer convenience, an embedded Postgres database instance is optionally launched if configured in deployment values.

- Uses the `fergusstrange/embedded-postgres` library.
- Embedded Postgres is used primarily for local runs where an external DB is not desired.
- Database URL is updated with embedded Postgres connection parameters.
- The embedded Postgres lifecycle is tied to the server process lifetime to start and stop cleanly.

Sources: [cli/server.go:39-195]()

### 4. OIDC Authentication Setup

OIDC (OpenID Connect) is configured using the deployment values specifying issuer URLs, client IDs, and other auth parameters.

- The server validates OIDC links via `oidcAuthLinks` to ensure user identities remain consistent after provider changes.
- A new OIDC config is created with issuer URL and client ID, allowing the API server to provide OAuth login flows.
- The server supports auto-repair of OIDC user links as a non-fatal background operation.

Sources: [cli/server.go:124-174]()

### 5. Prometheus Metrics and Tracing

The server integrates Prometheus metrics and OpenTelemetry tracing instrumentation.

- Registers default Prometheus collectors for runtime and build info.
- Starts metrics HTTP handler with Prometheus endpoint `/metrics`.
- Sets up OpenTelemetry tracer provider, propagators, and context hooks.
- Enables telemetry collection for server and request-level monitoring.

Sources: [cli/server.go:42-45](), [coderd/coderd.go:29-33]()

### 6. Dev Tunnel (`WGTunnel`) and Networking

The server initializes dev tunnel components which facilitate secure SSH tunnels from developer workspaces and CLI:

- Uses `wgtunnel/tunnelsdk` for establishing tunnels.
- Configured based on deployment values.
- Integrated with Tailnet (Tailscale) connection coordination for networking features.

Sources: [cli/server.go:56](), [cli/server.go:119]()

### 7. Graceful Shutdown and Signal Handling

To provide a reliable lifecycle, the server establishes signal handlers for graceful shutdown:

- Listens for termination signals (`SIGINT`, `SIGTERM`).
- Cancels main processing context to initiate shutdown sequences.
- Stops embedded Postgres, tunnels, HTTP servers cleanly.
- Logs the shutdown sequences for operational clarity.

Sources: [cli/server.go:32-195]()

### 8. Enterprise Server Wiring

The server command conditionally wraps the core API server with enterprise-specific enhancements:

- Uses `enterprise/coderd/coderd.go` to create an enterprise `API` wrapping the AGPL Coder server.
- Injects enterprise subsystems including licensing, SCIM, IDP sync, database encryption, prebuilds, usage reporting, audit logging, and tailnet extensions.
- Tracks replica synchronization and DERP mesh configurations for high availability.

Sources: [cli/server.go:1-195]()

---

## Major Functions and Interfaces

| Symbol | Description | Location |
|---|---|---|
| `oidcAuthLinks` | Checks and repairs broken OIDC user links from provider changes; logs errors instead of failing. | `cli/server.go` |
| `createOIDCConfig` | Builds and validates OIDC provider configuration from deployment values. | `cli/server.go` |
| `New` | Constructs an Enterprise `coderd` instance, layering enterprise features on open source server. | `coderd/coderd.go` |
| `aiBridgeRoutes` | Registers AI Bridge and AI Gateway HTTP route handlers with feature gating middleware. | `coderd/aibridge/routes.go` |
| `AIGatewayDataPlaneMiddleware` | Middleware chain for concurrency, rate limiting, and BYOK gatekeeping of AI Gateway traffic. | `coderd/aibridge/routes.go` |
| `postToken` | HTTP handler for creating new session token API keys with scope validation and audit logging. | `coderd/httpapi/apikey.go` |

Sources: [cli/server.go](), [coderd/coderd.go](), [coderd/database/queries.sql.go](), [coderd/apidoc/docs.go](), [coderd/apidoc/swagger.json](), [docs/reference/api/schemas.md](), [coderd/database/dbauthz/dbauthz.go](), [coderd/database/dbauthz/dbauthz_test.go](), [coderd/database/querier.go](), [coderd/coderd.go](), [coderd/database/dbmock/dbmock.go](), [coderd/database/dbmetrics/querymetrics.go](), [codersdk/deployment.go]()

---

## System and Code Entity Relationships

### Diagram 1: Core Server Bootstrap Mapping Natural Language to Code Entities

```mermaid
graph TD
  ServerCmd["cli/server.go Server Command"] --> LoadValues["LoadDeploymentValues"]
  ServerCmd --> TLSConfig["ConfigureTLSAndCerts"]
  ServerCmd --> EmbeddedDB["InitEmbeddedPostgres"]
  ServerCmd --> OIDCSetup["oidcAuthLinksAndCreateConfig"]
  ServerCmd --> MetricsSetup["PrometheusMetricsAndOTelTracing"]
  ServerCmd --> TunnelSetup["InitWGTunnelAndTailnet"]
  ServerCmd --> SignalHandler["HandleGracefulShutdownSignals"]
  ServerCmd --> EnterpriseWiring["coderd/coderd.go New"]

  EnterpriseWiring --> EnterpriseAPI["EnterpriseAPIInstance"]
  OIDCSetup --> OIDCProvider["github.com/coreos/go-oidc Provider"]
  MetricsSetup --> PromSDK["prometheus/client_golang & OpenTelemetry SDK"]
  TunnelSetup --> TailnetPkg["tailnet pkg & DERP Mesh derp"]
```

Sources: [cli/server.go:1-195](), [coderd/coderd.go:1-173]()

---

### Diagram 2: Enterprise Server Subsystems Integration Flow

```mermaid
graph LR
  EnterpriseAPI["coderd/coderd.go New"] --> DBEncrypt["dbcrypt Database Encryption"]
  EnterpriseAPI --> RBACAuth["rbac Authorizer"]
  EnterpriseAPI --> IDPSync["idpsync Synchronization"]
  EnterpriseAPI --> AuditLogs["audit Backend"]
  EnterpriseAPI --> LicenseEngine["Entitlements Engine"]
  EnterpriseAPI --> PrebuildsLoop["prebuilds Reconciliation Loop"]
  EnterpriseAPI --> AIBridgeAPI["aibridge HTTP APIs"]
  EnterpriseAPI --> ReplicaSync["replicasync & DERP Mesh"]
  EnterpriseAPI --> ProvisionerSrv["provisionerdserver Integration"]

  DBEncrypt --> PostgresDB["Postgres Database"]
  AuditLogs --> AuditStream["Audit Events Streamed"]
  LicenseEngine --> Entitlements["Feature Entitlements"]
  AIBridgeAPI --> AIGateway["AI Usage Tracking & Governance"]
```

Sources: [coderd/coderd.go:1-173](), [codersdk/deployment.go:1-206]()

---

## Detailed Notes on `oidcAuthLinks` Function

The `oidcAuthLinks` function in `cli/server.go` performs validation and optional repair of OIDC user links:

- Executes under restricted system authorization context.
- Resolves the OIDC issuer URL for canonical endpoint discovery.
- Calls `authlink.AnalyzeOIDCLinks` on the database to identify broken or mismatched OIDC links caused by provider changes.
- Logs detailed information about mismatches and fixes.
- Repairs links conditionally based on the deployment setting `OIDC.AutoRepairLinks`.
- Any errors during repair are logged but do not halt server startup.

Sources: [cli/server.go:124-174]()

---

## Prometheus and OpenTelemetry Initialization

- Registers default Go runtime and build info metrics collectors via `prometheus`.
- Sets up HTTP server endpoint `/metrics` using `promhttp.Handler()` for exposure.
- Initializes OpenTelemetry tracer provider and propagators.
- Integration includes HTTP request tracing middleware enabling distributed tracing across services.

Sources: [cli/server.go:42-45](), [coderd/coderd.go:29-33]()

---

## Enterprise API Server Instantiation (`New` function)

The `New` function in `coderd/coderd.go` builds the enhanced API instance:

- Accepts an extensive `Options` struct with fields for database, logger, authorization, license keys, entitlements, IDP sync, audit, prebuilds, tailnet, and usage.
- Wraps the base AGPL server (`coderd`) with enterprise capabilities:
  - Database encryption (`dbcrypt`).
  - RBAC enforcement using `rbac` middleware.
  - SCIM and IDP synchronization subsystems.
  - Audit logging backend and event stream processing.
  - License entitlement checking and feature gating.
  - Prebuild workspace reconciliation and management.
  - AI Bridge routing, concurrency, rate-limiting, and BYOK.
  - DERP mesh TLS configuration shared between replicas.
  - Provisionerd and `provisionersdk` integration.

Sources: [coderd/coderd.go:1-173]()

---

## Summary

The `cli/server.go` file orchestrates all essential startup logic to bring the Coder API server online securely and observably. It centrally manages configuration, secure transport, authentication, embedded databases, metrics, dev tunnels, lifecycle hooks, and enterprise feature injection.

Sources: [cli/server.go:1-195](), [coderd/coderd.go:1-173]()

---

## References

- [cli/server.go:1-195]()
- [coderd/coderd.go:1-173]()
- [coderd/database/queries.sql.go:1-182]()
- [coderd/apidoc/docs.go:1-195]()
- [coderd/apidoc/swagger.json:1-263]()
- [docs/reference/api/schemas.md:1-149]()
- [coderd/database/dbauthz/dbauthz.go:1-200]()
- [coderd/database/dbauthz/dbauthz_test.go:1-195]()
- [coderd/database/querier.go:1-108]()
- [coderd/database/dbmock/dbmock.go:1-167]()
- [coderd/database/dbmetrics/querymetrics.go:1-159]()
- [codersdk/deployment.go:1-206]()

---

# Page: User Commands and CLI UI

# User Commands and CLI UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/pnpm-install/action.yml](.github/actions/pnpm-install/action.yml)
- [.github/actions/setup-mise/action.yml](.github/actions/setup-mise/action.yml)
- [.github/dependabot.yaml](.github/dependabot.yaml)
- [.github/workflows/dependabot.yaml](.github/workflows/dependabot.yaml)
- [cli/agent_test.go](cli/agent_test.go)
- [cli/configssh.go](cli/configssh.go)
- [cli/configssh_internal_test.go](cli/configssh_internal_test.go)
- [cli/configssh_other.go](cli/configssh_other.go)
- [cli/configssh_test.go](cli/configssh_test.go)
- [cli/configssh_windows.go](cli/configssh_windows.go)
- [cli/create.go](cli/create.go)
- [cli/create_test.go](cli/create_test.go)
- [cli/delete.go](cli/delete.go)
- [cli/parameter.go](cli/parameter.go)
- [cli/parameterresolver.go](cli/parameterresolver.go)
- [cli/resetpassword_test.go](cli/resetpassword_test.go)
- [cli/restart.go](cli/restart.go)
- [cli/restart_test.go](cli/restart_test.go)
- [cli/root_test.go](cli/root_test.go)
- [cli/server_createadminuser.go](cli/server_createadminuser.go)
- [cli/server_createadminuser_test.go](cli/server_createadminuser_test.go)
- [cli/start.go](cli/start.go)
- [cli/start_test.go](cli/start_test.go)
- [cli/stop.go](cli/stop.go)
- [cli/support.go](cli/support.go)
- [cli/support_test.go](cli/support_test.go)
- [cli/testdata/coder_config-ssh_--help.golden](cli/testdata/coder_config-ssh_--help.golden)
- [cli/testdata/coder_create_--help.golden](cli/testdata/coder_create_--help.golden)
- [cli/testdata/coder_delete_--help.golden](cli/testdata/coder_delete_--help.golden)
- [cli/testdata/coder_restart_--help.golden](cli/testdata/coder_restart_--help.golden)
- [cli/testdata/coder_start_--help.golden](cli/testdata/coder_start_--help.golden)
- [cli/testdata/coder_stop_--help.golden](cli/testdata/coder_stop_--help.golden)
- [cli/testdata/coder_support_bundle_--help.golden](cli/testdata/coder_support_bundle_--help.golden)
- [cli/testdata/coder_update_--help.golden](cli/testdata/coder_update_--help.golden)
- [cli/update.go](cli/update.go)
- [cli/update_test.go](cli/update_test.go)
- [cli/workspace_template_version_test.go](cli/workspace_template_version_test.go)
- [coderd/debug.go](coderd/debug.go)
- [coderd/debug_test.go](coderd/debug_test.go)
- [coderd/healthcheck/healthcheck.go](coderd/healthcheck/healthcheck.go)
- [coderd/healthcheck/healthcheck_test.go](coderd/healthcheck/healthcheck_test.go)
- [codersdk/debug.go](codersdk/debug.go)
- [docs/admin/templates/extending-templates/jetbrains-airgapped.md](docs/admin/templates/extending-templates/jetbrains-airgapped.md)
- [docs/admin/templates/extending-templates/jetbrains-preinstall.md](docs/admin/templates/extending-templates/jetbrains-preinstall.md)
- [docs/admin/templates/extending-templates/process-priority.md](docs/admin/templates/extending-templates/process-priority.md)
- [docs/reference/cli/config-ssh.md](docs/reference/cli/config-ssh.md)
- [docs/reference/cli/create.md](docs/reference/cli/create.md)
- [docs/reference/cli/delete.md](docs/reference/cli/delete.md)
- [docs/reference/cli/restart.md](docs/reference/cli/restart.md)
- [docs/reference/cli/start.md](docs/reference/cli/start.md)
- [docs/reference/cli/stop.md](docs/reference/cli/stop.md)
- [docs/reference/cli/update.md](docs/reference/cli/update.md)
- [docs/support/support-bundle.md](docs/support/support-bundle.md)
- [docs/user-guides/workspace-access/jetbrains/gateway.md](docs/user-guides/workspace-access/jetbrains/gateway.md)
- [docs/user-guides/workspace-access/jetbrains/index.md](docs/user-guides/workspace-access/jetbrains/index.md)
- [docs/user-guides/workspace-access/jetbrains/toolbox.md](docs/user-guides/workspace-access/jetbrains/toolbox.md)
- [docs/user-guides/workspace-access/vscode.md](docs/user-guides/workspace-access/vscode.md)
- [enterprise/cli/proxyserver_test.go](enterprise/cli/proxyserver_test.go)
- [enterprise/cli/server_test.go](enterprise/cli/server_test.go)
- [enterprise/cli/start_test.go](enterprise/cli/start_test.go)
- [enterprise/cli/testdata/coder_external-workspaces_create_--help.golden](enterprise/cli/testdata/coder_external-workspaces_create_--help.golden)
- [support/support.go](support/support.go)
- [support/support_test.go](support/support_test.go)

</details>





The `coder` CLI is a `serpent`-based command-line interface designed to interact with Coder deployments (`[cli/root.go:21-25]()`). Its user commands cover authentication (`login`/`logout`), workspace lifecycle operations (`create`, `start`, `stop`, `update`), parameter resolution, interactive `cliui` prompts, token management, support bundle generation, network diagnostics (`ping`), and test suites including golden-file documentation tests.

This page details the implementation, data flow, key functions, and classes backing user commands and the CLI UI.

---

## 1. Overview and Architecture

The Coder CLI uses the `serpent` framework to define command hierarchies and parse invocation flags (`[cli/root.go:25-30]()`). It interacts with Coder deployments via the `codersdk` Go client package. 

Core subsystems include:
- **Command Routing & Execution**: Root command trees defined in `[cli/root.go:108-189]()`.
- **Interactive Terminal UI (`cliui`)**: Built atop Bubble Tea to render prompts, select menus, confirmation dialogs, and progress indicators (`[cli/cliui/agent.go:45-121]()`).
- **Parameter Resolution**: Dynamically resolves and prompts for template parameters, including conditional dependencies (`[cli/create.go:45-52]()`, `[cli/start.go:21-26]()`).
- **Workspace Diagnostics**: Commands like `ping` (`[cli/ping.go:80-96]()`) and `support bundle` (`[cli/support.go:35-189]()`) query agent state, tailnet telemetry, and server health.

Title: CLI Request Flow Architecture
```mermaid
graph TD
  User["User Input"]
  Serpent["serpent.Command (cli/root.go)"]
  SDK["codersdk.Client"]
  Server["coderd Server API"]

  User --> Serpent
  Serpent --> SDK
  SDK --> Server
```
Sources: `[cli/root.go:21-189]`, `[cli/create.go:36-67]`

---

## 2. Command Registration and Routing

The root CLI command is initialized in `[cli/root.go:108-189]()`. The `RootCmd` struct exposes core subcommands via `CoreSubcommands()` and enterprise or experimental features via optional modules.

Title: Command Routing Hierarchy
```mermaid
graph TD
  RootCmd["RootCmd (cli/root.go)"]
  Core["CoreSubcommands()"]
  Exp["AGPLExperimental()"]
  Cmd["*serpent.Command"]

  RootCmd --> Core
  RootCmd --> Exp
  Core --> Cmd
  Exp --> Cmd
```
Sources: `[cli/root.go:108-189]`

---

## 3. Authentication: Login, Logout, and First-User Setup

Authentication flows are handled in `[cli/login.go:32-232]()`.

- **`coder login <accessURL>`**: Resolves the deployment URL, checks if a first user exists via `client.HasFirstUser(ctx)`, and handles initial administrator setup interactively if unconfigured (`[cli/login.go:217-232]()`).
- **First-User Prompting**: If no initial user exists, helper functions prompt for username (`[cli/login.go:42-59]`), name (`[cli/login.go:61-74]`), and a password with confirmation matching (`[cli/login.go:76-101]()`).
- **Credential Storage**: Session tokens are stored securely using operating system keyrings on macOS and Windows, or plaintext files on Linux via the `sessionstore` package (`[cli/login.go:117-123]()`).
- **`coder logout`**: Revokes tokens and clears local storage credentials.

Sources: `[cli/login.go:32-232]`

---

## 4. Workspace Lifecycle Commands

### Create (`[cli/create.go:36-205]()`)
The `create` command supports creating workspaces for the authenticated user or another user (with administrative permissions):
- Parses optional workspace identifiers (`<username>/<workspace_name>`) (`[cli/create.go:70-75]()`).
- Prompts for workspace name if omitted, verifying uniqueness via `client.WorkspaceByOwnerAndName` and validating names with `codersdk.NameValid` (`[cli/create.go:77-95]()`).
- Selects templates interactively with sorting by active user counts and organization contexts (`[cli/create.go:121-180]()`).
- Supports cloning parameter values from source workspaces (`[cli/create.go:105-119]()`).

### Update (`[cli/update.go:35-115]()`)
The `update` command updates a workspace to a new template version or modifies its parameters.
- **Template Version Update**: A workspace can be updated to the active template version or a specific version using `--template-version` (`[cli/update.go:40-41]()`).
- **Parameter Update**: Parameters can be updated using `--parameter` flags (`[cli/update.go:42]()`).
- **Confirmation**: The command prompts for confirmation before proceeding, especially if the workspace is running, unless `-y` is provided (`[cli/update.go:50-51]()`).
- **Workflow**: If a workspace is running and needs to be updated to a new template version, the CLI will first stop the workspace with the old version and then start it with the new version (`[cli/update_test.go:83-97]()`). If the workspace is already stopped, it will simply apply the update (`[cli/update_test.go:130-151]()`).

### Start and Stop (`[cli/start.go:19-159]()`, `[cli/stop.go:20-50]()`)
- **`coder start <workspace>`**: Resolves target workspace, handles pending/running/starting states, and performs automatic cleanup stops if a previous start build failed (`[cli/start.go:58-124]()`).
- It streams build logs via `cliui.WorkspaceBuild` and waits for agent connectivity unless `--no-wait` is specified (`[cli/start.go:138-151]()`).
- **`coder stop <workspace>`**: Stops a running workspace. It resolves the target workspace and creates a `WorkspaceTransitionStop` build request (`[cli/stop.go:40-50]()`). It also supports a `--no-wait` flag (`[cli/stop.go:30-31]()`).

### Agent Wait State Machine (`[cli/cliui/agent.go:37-157]()`)
When starting or connecting to a workspace, `cliui.Agent` executes an `agentWaiter` state machine:
- Polls agent status (`Connecting`, `Timeout`, `Connected`, `Disconnected`) via `AgentOptions.Fetch` (`[cli/cliui/agent.go:62-91]()`).
- Manages startup scripts, non-blocking modes, and timeout warnings (`[cli/cliui/agent.go:192-210]()`).

Title: Agent Waiter State Machine
```mermaid
graph TD
  Start["AgentWaiter Start"] --> CheckState{Agent Status}
  CheckState -->|Connecting / Timeout| WaitForConn["waitForConnection()"]
  CheckState -->|Connected| HandleConn["handleConnected()"]
  CheckState -->|Disconnected| WaitReconn["waitForReconnection()"]
  WaitForConn --> CheckState
  HandleConn --> Done["Ready / Complete"]
  WaitReconn --> CheckState
```
Sources: `[cli/cliui/agent.go:37-157]`, `[cli/start.go:19-159]`, `[cli/create.go:36-205]`, `[cli/update.go:35-115]`, `[cli/stop.go:20-50]`

---

## 5. Parameter Resolution and Interactive Prompts (`cliui`)

Template parameters (such as rich parameters, conditional options, and ephemeral values) are resolved during workspace creation and start operations:
- **Conditional Parameters**: Parameters can appear conditionally based on other inputs (e.g., a `region` parameter appearing only when `enable_region=true`) (`[cli/create_test.go:33-57]()`). The CLI correctly prompts for these conditional parameters when they become required (`[cli/create_test.go:129-176]()`).
- **Ephemeral Parameters**: These parameters are not persisted across workspace stops and starts. The CLI can be configured to prompt for them on each start using `--prompt-ephemeral-parameters` (`[cli/start_test.go:132]()`).
- **Prompts**: `cliui.Prompt` (`[cli/login.go:47-50]()`) handles interactive user inputs, hidden password entries, and custom validators like `userpassword.Validate` (`[cli/login.go:81]()`).
- **Selection Menus**: `cliui.Select` (`[cli/create.go:171-177]()`) renders filterable lists for templates and options.

Sources: `[cli/create.go:45-52]`, `[cli/start.go:21-26]`, `[cli/create_test.go:33-126]`, `[cli/create_test.go:129-176]`, `[cli/start_test.go:132]`

---

## 6. Network Diagnostics and Support Bundles

- **`ping` (`[cli/ping.go:80-198]()`)**: Establishes a direct tailnet connection to the workspace agent using `workspacesdk.New(client).DialAgent` (`[cli/ping.go:137-142]()`), collecting peer diagnostics, DERP map details, netcheck reports, and latency metrics (`[cli/ping.go:145-195]()`).
- **`support bundle` (`[cli/support.go:35-189]()`, `[cli/support_test.go:45-183]()`)**: Packages deployment diagnostics, server logs, healthcheck reports, workspace metadata, and agent logs into a ZIP archive.
  - Automatically infers workspace context when invoked from within a workspace (`[cli/support_test.go:179-183]()`).
  - Redacts sensitive environment variables and deployment secrets (`[cli/support_test.go:52-56]()`).
  - Includes retained rotated agent logs within a 24-hour retention window, capped at 100 MiB (`[cli/support_test.go:115-164]()`, `[docs/support/support-bundle.md:16-17]()`).
  - Can collect specific workspace files using `--workspace-file` (`[docs/support/support-bundle.md:20]()`).

Title: Support Bundle Generation Flow
```mermaid
graph TD
  Cmd["support bundle (cli/support.go)"] --> SDK["codersdk.Client"]
  SDK --> Server["coderd Server"]
  Server --> Metadata["Workspace & Deployment Metadata"]
  Server --> AgentLogs["Agent Diagnostic Logs"]
  Cmd --> Zip["Compressed ZIP Archive"]
```
Sources: `[cli/ping.go:80-198]`, `[cli/support.go:35-189]`, `[cli/support_test.go:45-183]`, `[docs/support/support-bundle.md:16-20]`

---

## 7. SSH Configuration (`coder config-ssh`)

The `coder config-ssh` command simplifies SSH access to workspaces by generating and updating the user's `~/.ssh/config` file (`[cli/configssh.go:29-30]()`).
- **Automatic Configuration**: It fetches SSH configuration details from the Coder deployment, including hostname prefixes/suffixes and SSH options (`[cli/configssh_test.go:74-81]()`).
- **ProxyCommand**: It configures `ProxyCommand` to use the `coder ssh --stdio` command, enabling SSH connections through the Coder CLI's secure tunnel (`[cli/configssh.go:175-201]()`).
- **Wildcard vs. Individual Hosts**: By default, it uses a wildcard `Host` entry (e.g., `Host coder.*`). The `--no-wildcard` flag generates individual `Host` entries for each workspace, which is useful for third-party SSH clients that parse `~/.ssh/config` more strictly (e.g., VS Code Remote-SSH) (`[cli/configssh.go:58]()`, `[docs/user-guides/workspace-access/vscode.md:99-127]()`).
- **Security**: The command validates server-provided SSH configuration values to prevent injection of unsafe configurations into `~/.ssh/config` (`[cli/configssh_test.go:175-201]()`).
- **Options Persistence**: It stores and reuses previous options (like `--wait`, `--disable-autostart`, `--ssh-option`) in a header within the generated SSH config block (`[cli/configssh.go:39-41]()`, `[cli/configssh.go:108-123]()`).

Title: `coder config-ssh` Flow
```mermaid
graph TD
  UserCmd["coder config-ssh"] --> InitClient["Initialize Coder Client"]
  InitClient --> FetchSSHConfig["Fetch SSH Config from coderd"]
  FetchSSHConfig --> ReadExistingConfig["Read ~/.ssh/config"]
  ReadExistingConfig --> GenerateNewConfig["Generate New SSH Config Block"]
  GenerateNewConfig --> PromptUser["Prompt for Confirmation"]
  PromptUser -- "Yes" --> WriteConfig["Write to ~/.ssh/config (atomic.WriteFile)"]
  PromptUser -- "No" --> Abort["Abort"]
  WriteConfig --> Success["SSH Config Updated"]
```
Sources: `[cli/configssh.go:29-201]`, `[cli/configssh_test.go:74-201]`, `[docs/user-guides/workspace-access/vscode.md:99-127]`

---

## 8. Token Management and Sharing

- **Tokens**: Personal access tokens are managed via subcommands for creation, listing, and revocation.
- **Sharing (`[docs/user-guides/shared-workspaces.md:30-67]()`)**: The `coder sharing` subcommand allows workspace owners to grant or revoke `use` or `admin` permissions for other users and groups:
  - `coder sharing share <workspace> --user alice:admin`
  - `coder sharing status <workspace>`
  - `coder sharing remove <workspace> --user alice`

Sources: `[docs/user-guides/shared-workspaces.md:30-67]`

---

## 9. Testing Infrastructure and Golden Files

CLI behavior is verified through automated test suites:
- **Golden-File Tests**: Command help texts and outputs are checked against golden files under `cli/testdata/` (e.g., `cli/testdata/coder_create_--help.golden`, `cli/testdata/coder_start_--help.golden`).
- **Integration Tests**: `clitest` and `coderdtest` harnesses simulate full command lifecycles, interactive prompts, and parameter resolution (e.g., `[cli/create_test.go:27-126]()`, `[cli/start_test.go:80-168]()`, `[cli/cliui/agent_test.go:32-91]()`).

Sources: `[cli/create_test.go:27-126]`, `[cli/start_test.go:80-168]`, `[cli/cliui/agent_test.go:32-91]`

---

## Appendix: Natural Language to Code Entity Mapping

Title: Natural Language to Code Entity Mapping
```mermaid
flowchart TB
  subgraph Natural_Language_Space
    NL_Login["Login"]
    NL_Create["Create Workspace"]
    NL_Start["Start Workspace"]
    NL_Stop["Stop Workspace"]
    NL_Update["Update Workspace"]
    NL_ConfigSSH["Configure SSH"]
    NL_Ping["Ping Workspace"]
    NL_Support["Support Bundle"]
  end

  subgraph Code_Entity_Space
    CE_Login["cli.login() (cli/login.go)"]
    CE_Create["RootCmd.Create() (cli/create.go)"]
    CE_Start["RootCmd.start() (cli/start.go)"]
    CE_Stop["RootCmd.stop() (cli/stop.go)"]
    CE_Update["RootCmd.update() (cli/update.go)"]
    CE_ConfigSSH["RootCmd.configSSH() (cli/configssh.go)"]
    CE_Ping["RootCmd.ping() (cli/ping.go)"]
    CE_Support["RootCmd.support() (cli/support.go)"]
    CE_AgentWaiter["cliui.Agent() (cli/cliui/agent.go)"]
    CE_SDK["codersdk.Client"]
  end

  NL_Login --> CE_Login
  NL_Create --> CE_Create
  CE_Create --> CE_SDK
  NL_Start --> CE_Start
  CE_Start --> CE_AgentWaiter
  NL_Stop --> CE_Stop
  NL_Update --> CE_Update
  NL_ConfigSSH --> CE_ConfigSSH
  NL_Ping --> CE_Ping
  NL_Support --> CE_Support
  CE_Support --> CE_SDK
```
Sources: `[cli/root.go:108-189]`, `[cli/login.go:32-232]`, `[cli/create.go:36-205]`, `[cli/start.go:19-159]`, `[cli/stop.go:20-50]`, `[cli/update.go:35-115]`, `[cli/configssh.go:29-201]`, `[cli/ping.go:80-96]`, `[cli/support.go:35-189]`, `[cli/cliui/agent.go:46-121]`

---

# Sources
- `[cli/root.go:21-189]()`
- `[cli/login.go:32-232]()`
- `[cli/create.go:36-205]()`
- `[cli/start.go:19-159]()`
- `[cli/stop.go:20-50]()`
- `[cli/update.go:35-115]()`
- `[cli/configssh.go:29-201]()`
- `[cli/ping.go:80-198]()`
- `[cli/support.go:35-189]()`
- `[cli/cliui/agent.go:37-210]()`
- `[cli/create_test.go:27-176]()`
- `[cli/start_test.go:80-168]()`
- `[cli/update_test.go:83-151]()`
- `[cli/configssh_test.go:74-201]()`
- `[cli/support_test.go:45-183]()`
- `[cli/cliui/agent_test.go:32-91]()`
- `[docs/user-guides/workspace-access/vscode.md:99-127]()`
- `[docs/support/support-bundle.md:16-20]()`
- `[docs/user-guides/shared-workspaces.md:30-67]()`

---

# Page: Experimental and Scale Test Commands

# Experimental and Scale Test Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/clilog/clilog.go](cli/clilog/clilog.go)
- [cli/clilog/clilog_test.go](cli/clilog/clilog_test.go)
- [cli/exp_mcp.go](cli/exp_mcp.go)
- [cli/exp_mcp_test.go](cli/exp_mcp_test.go)
- [cli/exp_scaletest.go](cli/exp_scaletest.go)
- [coderd/database/dbfake/dbfake.go](coderd/database/dbfake/dbfake.go)
- [coderd/mcp/mcp.go](coderd/mcp/mcp.go)
- [coderd/mcp/mcp_e2e_test.go](coderd/mcp/mcp_e2e_test.go)
- [coderd/mcp/mcp_test.go](coderd/mcp/mcp_test.go)
- [coderd/mcp_http.go](coderd/mcp_http.go)
- [codersdk/toolsdk/toolsdk.go](codersdk/toolsdk/toolsdk.go)
- [codersdk/toolsdk/toolsdk_test.go](codersdk/toolsdk/toolsdk_test.go)
- [docs/ai-coder/mcp-server.md](docs/ai-coder/mcp-server.md)
- [scaletest/harness/results.go](scaletest/harness/results.go)
- [scaletest/harness/results_test.go](scaletest/harness/results_test.go)
- [scaletest/harness/run.go](scaletest/harness/run.go)
- [scaletest/harness/run_test.go](scaletest/harness/run_test.go)
- [scaletest/workspacetraffic/config.go](scaletest/workspacetraffic/config.go)
- [scaletest/workspacetraffic/conn.go](scaletest/workspacetraffic/conn.go)
- [scaletest/workspacetraffic/conn_internal_test.go](scaletest/workspacetraffic/conn_internal_test.go)
- [scaletest/workspacetraffic/metrics.go](scaletest/workspacetraffic/metrics.go)
- [scaletest/workspacetraffic/metrics_test.go](scaletest/workspacetraffic/metrics_test.go)
- [scaletest/workspacetraffic/run.go](scaletest/workspacetraffic/run.go)
- [scaletest/workspacetraffic/run_test.go](scaletest/workspacetraffic/run_test.go)
- [server.json](server.json)

</details>



## Purpose and scope

This page documents experimental commands and scale-test facilities in the `coder` CLI. It covers the local MCP command and its shared tool definitions, the scale-test command tree and execution controls, and the workspace-traffic runner. The supplied code also identifies `chat`, `bridge`, and `llmmock` scale-test commands, but does not include their workload implementations; those are described only to the extent visible in the command registration. [cli/exp_mcp.go:25-39](), [cli/exp_scaletest.go:53-79]()

Sources: [cli/exp_mcp.go:25-39](), [cli/exp_scaletest.go:53-79]()

---

## Experimental (`exp`) CLI subcommands

### Overview

The `exp` command family includes MCP functionality for starting a local server and configuring clients. The MCP command registers `configure` and `server` children; `configure` in turn registers Claude Desktop, Claude Code, and Cursor configuration commands. [cli/exp_mcp.go:25-55]()

The `scaletest` command is a separate CLI subtree for running workloads against the Coder API. Its registered children include user and workspace creation, workspace updates and traffic, prebuilds, chat, bridge, and LLM mock scenarios. [cli/exp_scaletest.go:53-79]()

The available file excerpts do not show the implementations or command registration for `rpty` and a standalone `prompts` command. They are therefore not described here beyond noting that the page’s broader experimental-command scope includes them.

Sources: [cli/exp_mcp.go:25-55](), [cli/exp_scaletest.go:53-79]()

### MCP subcommands and tool definitions

`mcpCommand()` constructs the `mcp` command. Its children are `mcpConfigure()` and `mcpServer()`; the latter is registered here, although its implementation is outside the provided excerpt. [cli/exp_mcp.go:25-39]()

`mcpConfigure()` exposes client-specific configuration commands. The Claude Desktop handler creates the Claude configuration directory if needed, reads existing JSON when present, sets the `mcpServers.coder` entry to invoke the current executable with `exp mcp server`, and writes the updated configuration with restrictive file permissions. [cli/exp_mcp.go:57-105]()

The Claude Code configuration handler requires a project-directory argument, locates the CLI executable, and calls `configureClaude` with a `coder` MCP server entry. It also supports Claude configuration and prompt options, and writes the configured `CLAUDE.md` content through `injectClaudeMD`. [cli/exp_mcp.go:111-175]()

The tool catalog is shared through `codersdk/toolsdk`. `GenericTool` carries a tool definition, typed handler, MCP annotations, and an indication of whether a user client is optional. `NewDeps` stores the Coder SDK client and, when possible, creates a workspace-agent connection function using `workspacesdk.New` and `DialAgent`. [codersdk/toolsdk/toolsdk.go:73-99](), [codersdk/toolsdk/toolsdk.go:157-175]()

Workspace tools use `openAgentConn`: it requires an authenticated client, normalizes the workspace input, resolves the workspace and agent, waits for the agent to be ready, then dials and wraps the connection. [codersdk/toolsdk/toolsdk.go:116-155]()

Sources: [cli/exp_mcp.go:25-55](), [cli/exp_mcp.go:57-105](), [cli/exp_mcp.go:111-175](), [codersdk/toolsdk/toolsdk.go:73-99](), [codersdk/toolsdk/toolsdk.go:116-175]()

### MCP server architecture and flow

The provided server implementation is the remote HTTP MCP server in `coderd/mcp`. `NewServer` constructs the SDK server and a stateless Streamable HTTP handler. The handler uses JSON responses, does not issue MCP session IDs, and is exposed through `Server.ServeHTTP`. [coderd/mcp/mcp.go:19-76]()

`RegisterTools` creates shared `toolsdk.Deps`, iterates over `toolsdk.All`, skips the ChatGPT-specific `search` and `fetch` tools, and registers the remaining tools. `RegisterPrompts` registers `toolsdk.AllPrompts`. `RegisterSDKTool` converts the SDK schema and annotations into an MCP tool, invokes the typed handler, and returns handler or validation errors as MCP error results. [coderd/mcp/mcp.go:78-105](), [coderd/mcp/mcp.go:133-192]()

This HTTP server is distinct from the local CLI MCP command. The documentation identifies the local CLI server as stdio-based, while `coderd/mcp.NewServer` creates an HTTP handler. [docs/ai-coder/mcp-server.md:17-27](), [coderd/mcp/mcp.go:39-76]()

Title: "MCP Server and Tool Registration Flow"

```mermaid
flowchart TD
  cli_mcpCommand["cli.mcpCommand"] --> cli_mcpConfigure["cli.mcpConfigure"]
  cli_mcpCommand --> cli_mcpServer["cli.mcpServer"]
  cli_mcpConfigure --> cli_mcpConfigureClaudeDesktop["cli.mcpConfigureClaudeDesktop"]
  cli_mcpConfigure --> cli_mcpConfigureClaudeCode["cli.mcpConfigureClaudeCode"]
  cli_mcpConfigureClaudeDesktop --> config["mcpServers.coder"]
  cli_mcpConfigureClaudeCode --> config
  httpServer["coderd.mcp.NewServer"] --> streamHandler["mcp.NewStreamableHTTPHandler"]
  httpServer --> registerTools["Server.RegisterTools"]
  tools["toolsdk.All"] --> registerTools
  registerTools --> registerSDKTool["RegisterSDKTool"]
  toolDeps["toolsdk.NewDeps"] --> registerSDKTool
  httpServer --> registerPrompts["Server.RegisterPrompts"]
  prompts["toolsdk.AllPrompts"] --> registerPrompts
```

The diagram separates CLI configuration and local-server command registration from the HTTP server’s tool and prompt registration path. [cli/exp_mcp.go:25-55](), [cli/exp_mcp.go:57-105](), [cli/exp_mcp.go:111-175](), [coderd/mcp/mcp.go:39-105](), [coderd/mcp/mcp.go:133-185]()

Sources: [cli/exp_mcp.go:25-55](), [cli/exp_mcp.go:57-105](), [cli/exp_mcp.go:111-175](), [coderd/mcp/mcp.go:39-105](), [coderd/mcp/mcp.go:133-185](), [docs/ai-coder/mcp-server.md:17-27]()

### MCP allowlists and tests

The CLI MCP tests exercise the server command with `--allowed-tools`. One case checks that an allowlist exposing only `coder_get_authenticated_user` limits the advertised tools and suppresses prompts whose required tools are excluded. Another case checks that the delegate and check prompts remain available when the specified chat tools are present, even when an optional model-list tool is absent. [cli/exp_mcp_test.go:27-129](), [cli/exp_mcp_test.go:131-185]()

The `toolsdk` tests verify MCP annotation classifications against the shared `toolsdk.All` catalog, including read-only and mutating tools. [codersdk/toolsdk/toolsdk_test.go:90-218]()

The remote HTTP end-to-end tests cover tool and prompt listing, prompt invocation, annotations, and authenticated tool calls. [coderd/mcp/mcp_e2e_test.go:61-175]()

Sources: [cli/exp_mcp_test.go:27-129](), [cli/exp_mcp_test.go:131-185](), [codersdk/toolsdk/toolsdk_test.go:90-218](), [coderd/mcp/mcp_e2e_test.go:61-175]()

---

## Scale test commands (`scaletest`)

### Purpose and command tree

`scaletestCmd()` creates the `scaletest` command and registers workloads for cleanup, dashboard and dynamic-parameter operations, user and workspace creation, workspace updates and traffic, autostart, notifications, SMTP, prebuilds, bridge, chat, and LLM mock tests. [cli/exp_scaletest.go:53-79]()

The command is built without the `slim` build tag. The CLI file imports workload packages such as `scaletest/workspacetraffic`, `scaletest/chat`, and the harness package, but the provided excerpt does not show the workload-specific command handlers or their configuration. [cli/exp_scaletest.go:1-3](), [cli/exp_scaletest.go:34-45](), [cli/exp_scaletest.go:53-79]()

Sources: [cli/exp_scaletest.go:1-3](), [cli/exp_scaletest.go:34-45](), [cli/exp_scaletest.go:53-79]()

### Harness execution controls and tracing

`concurrencyFlags.toStrategy()` maps a concurrency value of `1` to `harness.LinearExecutionStrategy`, `0` to `harness.ConcurrentExecutionStrategy`, and any other value to `harness.ParallelExecutionStrategy` with that value as its limit. The flag defaults to `1`; cleanup commands use cleanup-specific flag and environment-variable names. [cli/exp_scaletest.go:149-180]()

`timeoutFlags` defines an overall run timeout and a per-job timeout, with cleanup-specific names when configured for cleanup operations. The excerpt shows the option definitions but not the subsequent wiring of timeout values into an individual workload. [cli/exp_scaletest.go:182-192]()

Tracing flags enable tracing, Coder trace reporting, Honeycomb export, and trace propagation. `provider()` returns a no-op tracer provider when tracing is not requested; otherwise it constructs a provider through `tracing.TracerProvider`. Its close function is guarded by `sync.Once` and gives trace export up to ten seconds using a background context. [cli/exp_scaletest.go:81-147]()

Sources: [cli/exp_scaletest.go:81-147](), [cli/exp_scaletest.go:149-192]()

### Workspace-traffic runner

`workspacetraffic.Runner` stores a Coder SDK client, an optional separate web client, and a workload configuration. `NewRunner` uses the supplied web client when present and otherwise reuses the main client. The runner declares that it implements the harness `Runnable`, `Cleanable`, and `Collectable` interfaces. [scaletest/workspacetraffic/run.go:25-49]()

`Run` starts a tracing span, wraps the log writer for synchronized output, configures client logging, and initializes read/write metrics to zero. It sets a deadline from the configured duration and builds a command that consumes stdin with `dd`, directing output to stdout when echo is enabled or to `/dev/null` otherwise. [scaletest/workspacetraffic/run.go:51-105]()

The runner selects one of three connection paths: a workspace app when `cfg.App.Name` is set, SSH when `cfg.SSH` is true, or reconnecting PTY otherwise. It attaches read/write metrics to the connection, then runs a reader that drains the connection concurrently with a writer that sends random data on each ticker interval. At completion it logs byte totals and treats a run with no bytes read as an error. [scaletest/workspacetraffic/run.go:106-134](), [scaletest/workspacetraffic/run.go:164-214]()

On deadline, the runner closes the connection and waits for its read/write goroutines, with a timeout path that logs a warning and returns an error. Connection closure is guarded by `sync.Once`; EOF and a graceful-close timeout are not treated as run failures. [scaletest/workspacetraffic/run.go:135-162](), [scaletest/workspacetraffic/run.go:199-226]()

Sources: [scaletest/workspacetraffic/run.go:25-49](), [scaletest/workspacetraffic/run.go:51-105](), [scaletest/workspacetraffic/run.go:106-162](), [scaletest/workspacetraffic/run.go:164-226]()

#### Workspace-traffic execution sequence

Title: "Workspace Traffic Execution Sequence"

```mermaid
sequenceDiagram
  participant runner as "workspacetraffic.Runner"
  participant client as "codersdk.Client"
  participant connection as "countReadWriteCloser"
  participant agent as "Workspace Agent"

  runner->>client: "Select app, SSH, or reconnecting PTY path"
  client->>connection: "Open configured connection"
  connection->>agent: "Connect to workspace endpoint"
  par
    runner->>connection: "drain(conn)"
    runner->>connection: "writeRandomData(conn)"
  end
  loop "Until deadline or cancellation"
    runner->>connection: "Write random bytes on ticker"
    connection-->>runner: "Read response bytes"
  end
  runner->>connection: "Close connection"
  runner->>runner: "Log traffic summary and check metrics"
```

This sequence summarizes the connection selection, concurrent traffic generation and draining, and end-of-run checks implemented in `Runner.Run`. [scaletest/workspacetraffic/run.go:94-134](), [scaletest/workspacetraffic/run.go:135-162](), [scaletest/workspacetraffic/run.go:164-214]()

Sources: [scaletest/workspacetraffic/run.go:94-134](), [scaletest/workspacetraffic/run.go:135-162](), [scaletest/workspacetraffic/run.go:164-214]()

---

## Bridging the natural-language and code-entity spaces

### Diagram 1: Experimental command names to code entities

Title: "Experimental Command Mapping"

```mermaid
flowchart LR
  subgraph naturalLanguage["Natural Language Space"]
    command["coder exp mcp"]
    configure["Configure an MCP client"]
    local["Run the local MCP server"]
  end
  subgraph codeEntities["Code Entity Space"]
    mcpCommand["cli.mcpCommand"]
    mcpConfigure["cli.mcpConfigure"]
    claudeDesktop["cli.mcpConfigureClaudeDesktop"]
    claudeCode["mcpConfigureClaudeCode"]
    serverCommand["cli.mcpServer"]
    toolCatalog["toolsdk.All"]
    register["coderd.mcp.Server.RegisterTools"]
    toolDeps["toolsdk.NewDeps"]
  end
  command --> mcpCommand
  configure --> mcpConfigure
  mcpConfigure --> claudeDesktop
  mcpConfigure --> claudeCode
  local --> serverCommand
  serverCommand --> register
  toolCatalog --> register
  register --> toolDeps
```

The command-to-entity mappings shown here are supported by the MCP command registration, client configuration handlers, shared tool catalog, and HTTP server registration code. [cli/exp_mcp.go:25-55](), [cli/exp_mcp.go:57-105](), [cli/exp_mcp.go:111-175](), [coderd/mcp/mcp.go:78-99](), [codersdk/toolsdk/toolsdk.go:73-99]()

Sources: [cli/exp_mcp.go:25-55](), [cli/exp_mcp.go:57-105](), [cli/exp_mcp.go:111-175](), [coderd/mcp/mcp.go:78-99](), [codersdk/toolsdk/toolsdk.go:73-99]()

### Diagram 2: Scale-test command names to workload entities

Title: "Scale-Test Command and Workload Mapping"

```mermaid
flowchart LR
  subgraph naturalLanguage["Natural Language Space"]
    scaleCommand["coder scaletest"]
    trafficWorkload["Workspace traffic workload"]
    chatWorkload["Chat scenario"]
    bridgeWorkload["Bridge scenario"]
    llmWorkload["LLM mock scenario"]
  end
  subgraph codeEntities["Code Entity Space"]
    commandTree["cli.scaletestCmd"]
    trafficPackage["scaletest/workspacetraffic"]
    runner["workspacetraffic.Runner"]
    chatChild["r.scaletestChat"]
    bridgeChild["r.scaletestBridge"]
    llmChild["r.scaletestLLMMock"]
  end
  scaleCommand --> commandTree
  commandTree --> trafficPackage
  trafficPackage --> runner
  commandTree --> chatChild
  commandTree --> bridgeChild
  commandTree --> llmChild
  trafficWorkload --> runner
  chatWorkload --> chatChild
  bridgeWorkload --> bridgeChild
  llmWorkload --> llmChild
```

The CLI excerpt identifies the command children and imports the workspace-traffic package; the workspace-traffic excerpt defines `Runner`. It does not include implementations for the chat, bridge, or LLM mock workloads, so those mappings stop at the registered command methods. [cli/exp_scaletest.go:34-45](), [cli/exp_scaletest.go:53-79](), [scaletest/workspacetraffic/run.go:25-49]()

Sources: [cli/exp_scaletest.go:34-45](), [cli/exp_scaletest.go:53-79](), [scaletest/workspacetraffic/run.go:25-49]()

---

## Summary of key commands and components

| Command or component | Role evidenced by the supplied files | Code entity |
|---|---|---|
| `coder exp mcp` | Registers `configure` and `server` children. [cli/exp_mcp.go:25-39]() | `mcpCommand()` |
| `coder exp mcp configure` | Registers Claude Desktop, Claude Code, and Cursor configuration commands. [cli/exp_mcp.go:41-55]() | `mcpConfigure()` |
| `coder scaletest` | Registers scale-test workload commands. [cli/exp_scaletest.go:53-79]() | `scaletestCmd()` |
| Workspace traffic | Simulates bidirectional traffic over an app, SSH, or reconnecting-PTY connection. [scaletest/workspacetraffic/run.go:106-134](), [scaletest/workspacetraffic/run.go:175-197]() | `workspacetraffic.Runner.Run` |
| MCP tool catalog | Defines tool names, dependencies, handlers, and annotations. [codersdk/toolsdk/toolsdk.go:30-71](), [codersdk/toolsdk/toolsdk.go:73-99](), [codersdk/toolsdk/toolsdk.go:157-183]() | `toolsdk.All`, `toolsdk.Deps`, `toolsdk.GenericTool` |
| Remote MCP HTTP server | Creates the HTTP handler and registers SDK tools and prompts. [coderd/mcp/mcp.go:39-76](), [coderd/mcp/mcp.go:78-105]() | `mcp.NewServer`, `Server.RegisterTools`, `Server.RegisterPrompts` |

Sources: [cli/exp_mcp.go:25-55](), [cli/exp_scaletest.go:53-79](), [scaletest/workspacetraffic/run.go:106-134](), [scaletest/workspacetraffic/run.go:175-197](), [codersdk/toolsdk/toolsdk.go:30-99](), [codersdk/toolsdk/toolsdk.go:157-183](), [coderd/mcp/mcp.go:39-105]()

---

## Conclusion

The supplied implementation shows two main components of this command area: experimental MCP integration and the scale-test CLI. The MCP tool catalog is shared through `toolsdk`, while the HTTP MCP server adapts those tools and prompts to the MCP SDK. The scale-test command tree registers multiple workloads and exposes concurrency, timeout, and tracing controls; the workspace-traffic runner demonstrates how a workload connects to workspace endpoints and measures bidirectional traffic. [codersdk/toolsdk/toolsdk.go:73-99](), [coderd/mcp/mcp.go:78-105](), [cli/exp_scaletest.go:53-79](), [cli/exp_scaletest.go:81-192](), [scaletest/workspacetraffic/run.go:51-67](), [scaletest/workspacetraffic/run.go:106-134]()

Sources: [codersdk/toolsdk/toolsdk.go:73-99](), [coderd/mcp/mcp.go:78-105](), [cli/exp_scaletest.go:53-79](), [cli/exp_scaletest.go:81-192](), [scaletest/workspacetraffic/run.go:51-67](), [scaletest/workspacetraffic/run.go:106-134]()

---

# Page: Enterprise and Licensing

# Enterprise and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/aibridge.sql](coderd/database/queries/aibridge.sql)
- [codersdk/aibridge.go](codersdk/aibridge.go)
- [codersdk/licenses.go](codersdk/licenses.go)
- [enterprise/coderd/aibridge.go](enterprise/coderd/aibridge.go)
- [enterprise/coderd/aibridge_test.go](enterprise/coderd/aibridge_test.go)
- [enterprise/coderd/coderd.go](enterprise/coderd/coderd.go)
- [enterprise/coderd/coderd_test.go](enterprise/coderd/coderd_test.go)
- [enterprise/coderd/coderdenttest/coderdenttest.go](enterprise/coderd/coderdenttest/coderdenttest.go)
- [enterprise/coderd/license/license.go](enterprise/coderd/license/license.go)
- [enterprise/coderd/license/license_test.go](enterprise/coderd/license/license_test.go)
- [enterprise/coderd/licenses.go](enterprise/coderd/licenses.go)
- [enterprise/coderd/licenses_test.go](enterprise/coderd/licenses_test.go)
- [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx)

</details>



## Purpose and Scope

The Enterprise and Licensing section presents an overview of the enterprise layer built around the AGPL-licensed core control plane (`coderd`). This layer wraps open-source components with enterprise-grade licensing controls, digital JWT verification, entitlement enforcement, database encryption, identity synchronization, audit logging, replica coordination, and AI governance capabilities [enterprise/coderd/coderd.go:72-108]().

As a parent page, this document provides a high-level conceptual overview. Detailed technical specifications are covered in the child pages:
- [Licensing and Entitlements](#9.1) — License JWTs, entitlement computation, feature sets and add-ons, trials, license API handlers, and UI banner warnings.
- [Enterprise Subsystems](#9.2) — Audit backends, `dbcrypt` database encryption, IdP sync and SCIM, workspace proxies, replica sync, and usage reporting.

Sources: [enterprise/coderd/coderd.go:72-192]()

---

## High-Level Architecture

The enterprise architecture initializes as a composite layer inside `enterprise/coderd.New`, injecting encryption, custom authorization, licensing checks, and subsystem managers into the base API [enterprise/coderd/coderd.go:72-192]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    Core["AGPL Core Server"] --> EnterpriseWrapper["Enterprise Wrapper API"]
    EnterpriseWrapper --> Lic["Licensing and Entitlements"]
    EnterpriseWrapper --> Subs["Enterprise Subsystems"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    C["coderd.New()"] --> EC["enterprise/coderd.New()"]
    EC --> LM["license.NewManager()"]
    EC --> EM["entitlements.New()"]
    EC --> DC["dbcrypt.New()"]
    EC --> RM["replicasync.Manager"]
  end
```
Sources: [enterprise/coderd/coderd.go:72-192]()

---

## Licensing and Entitlements Overview

Licenses in Coder Enterprise are cryptographically signed JSON Web Tokens (JWT) verified via public keys [enterprise/coderd/license/license.go:1-50](). They declare authorized feature sets, usage limits (such as user count caps), addon modules, and expiration or grace periods. 

The server periodically evaluates active licenses against runtime telemetry and deployment states to compute dynamic entitlements [enterprise/coderd/coderd_test.go:67-124](). For details on the verification logic, claim structures, and API endpoints, see [Licensing and Entitlements](#9.1).

Sources: [enterprise/coderd/coderd.go:99-108](), [enterprise/coderd/coderd_test.go:67-124]()

---

## Enterprise Subsystems Overview

The enterprise layer initializes several subsystems that handle high-availability coordination, data protection, and identity provisioning [enterprise/coderd/coderd.go:131-157]().

```mermaid
graph TD
  subgraph NaturalLanguageSpace["Natural Language Space"]
    SubsystemManager["Subsystem Manager"] --> Audit["Audit Logging"]
    SubsystemManager --> DatabaseEncryption["Database Encryption"]
    SubsystemManager --> Provisioner["Provisioner Daemons"]
  end

  subgraph CodeEntitySpace["Code Entity Space"]
    SubAPI["enterprise/coderd.New()"] --> AuditCode["agplaudit.NewDBBatcher()"]
    SubAPI --> DbcryptCode["dbcrypt.New()"]
    SubAPI --> ReplicaCode["replicasync.CreateDERPMeshTLSConfig()"]
    SubAPI --> UsageCode["usage.NewDBInserter()"]
  end
```
For deep dives into these subsystems, see [Enterprise Subsystems](#9.2).

Sources: [enterprise/coderd/coderd.go:131-157]()

---

## AI Governance and AI Bridge

The enterprise layer embeds an AI Gateway (`aibridge`) that governs, monitors, and rate-limits model requests across supported providers [enterprise/coderd/aibridge.go:69-124](). 

- Routes are exposed under `/api/v2/ai-gateway` and legacy `/api/v2/aibridge` [enterprise/coderd/aibridge.go:74-86]().
- Data-plane middleware enforces rate limiting, concurrency limits, and Bring-Your-Own-Key (BYOK) restrictions [enterprise/coderd/aibridge.go:129-151]().
- Spend limits and usage metrics are computed per user and group [codersdk/aibridge.go:19-60]().

```mermaid
graph TD
    subgraph "AI Gateway (aibridge)"
        AIGateway["AI Gateway HTTP Handler"]
        AIGateway -- "Routes to" --> UpstreamAIProvider["Upstream AI Provider"]
        AIGateway -- "Enforces" --> RateLimitMW["Rate Limit Middleware"]
        AIGateway -- "Enforces" --> ConcurrencyLimitMW["Concurrency Limit Middleware"]
        AIGateway -- "Enforces" --> BYOKGuardMW["BYOK Guard Middleware"]
        AIGateway -- "Records" --> AISpendMetrics["AI Spend Metrics"]
        AISpendMetrics -- "Per User/Group" --> UserAISpendStatus["UserAISpendStatus"]
        AISpendMetrics -- "Per User/Group" --> OrganizationGroupsAISpend["OrganizationGroupsAISpend"]
    end

    subgraph "Code Entities"
        AIGatewayRoutes["aiGatewayHTTPHandler()"]
        AIGatewayDataPlaneMW["AIGatewayDataPlaneMiddleware()"]
        AIGatewayBYOKGuard["aiGatewayBYOKGuard()"]
        AIBridgeInterceptions["aibridge_interceptions (DB Table)"]
        AIBridgeTokenUsages["aibridge_token_usages (DB Table)"]
        AIBridgeUserPrompts["aibridge_user_prompts (DB Table)"]
        AIBridgeToolUsages["aibridge_tool_usages (DB Table)"]
    end

    AIGatewayRoutes -- "Uses" --> AIGatewayDataPlaneMW
    AIGatewayDataPlaneMW -- "Uses" --> AIGatewayBYOKGuard
    AIGateway -- "Persists data to" --> AIBridgeInterceptions
    AIBridgeInterceptions -- "Related to" --> AIBridgeTokenUsages
    AIBridgeInterceptions -- "Related to" --> AIBridgeUserPrompts
    AIBridgeInterceptions -- "Related to" --> AIBridgeToolUsages
```

Sources: [enterprise/coderd/aibridge.go:69-151](), [codersdk/aibridge.go:19-60](), [coderd/database/queries/aibridge.sql:1-7]()

---

# Links to Child Pages

### 9.1 Licensing and Entitlements
License JWT structure, cryptographic verification, entitlement computations, feature sets and add-ons, trial issuance, API handlers, and UI banner warnings.  
*Details:* [enterprise/coderd/license/license.go:1-50](), [enterprise/coderd/coderd_test.go:67-124]()

### 9.2 Enterprise Subsystems
Audit backend setup, transparent database encryption via `dbcrypt`, SCIM-based identity provider synchronization, workspace proxy health checks, replica state synchronization, and usage reporting.  
*Details:* [enterprise/coderd/coderd.go:131-157](), [enterprise/coderd/aibridge.go:69-151]()

---

# Page: Licensing and Entitlements

# Licensing and Entitlements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/database/queries/aibridge.sql](coderd/database/queries/aibridge.sql)
- [codersdk/aibridge.go](codersdk/aibridge.go)
- [codersdk/licenses.go](codersdk/licenses.go)
- [enterprise/coderd/aibridge.go](enterprise/coderd/aibridge.go)
- [enterprise/coderd/aibridge_test.go](enterprise/coderd/aibridge_test.go)
- [enterprise/coderd/coderd.go](enterprise/coderd/coderd.go)
- [enterprise/coderd/coderd_test.go](enterprise/coderd/coderd_test.go)
- [enterprise/coderd/coderdenttest/coderdenttest.go](enterprise/coderd/coderdenttest/coderdenttest.go)
- [enterprise/coderd/license/license.go](enterprise/coderd/license/license.go)
- [enterprise/coderd/license/license_test.go](enterprise/coderd/license/license_test.go)
- [enterprise/coderd/licenses.go](enterprise/coderd/licenses.go)
- [enterprise/coderd/licenses_test.go](enterprise/coderd/licenses_test.go)
- [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.stories.tsx)
- [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx](site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx)

</details>



This page provides a technical breakdown of the licensing and entitlement subsystem within Coder's enterprise layer. It covers license JWT parsing and verification, entitlement computation logic, feature sets and addons, trial licensing flows, backend API endpoints, and the React frontend banner warning components.

---

## Purpose and Scope

The licensing subsystem ensures that Coder deployments enforce commercial limits, feature restrictions, and expiration thresholds associated with purchased Enterprise licenses or evaluation trials. It bridges static cryptographic assertions (JWTs) with dynamic database state (active user counts, replica counts, runtime durations, and RBAC evaluations) to produce a unified entitlement payload consumed across the control plane and frontend.

Sources: [enterprise/coderd/license/license.go:29-45](), [enterprise/coderd/licenses.go:39-130]()

---

## License JWTs and Entitlement Computation

Coder licensing revolves around signed JSON Web Tokens (JWTs) that encode feature entitlements, usage limits, addons, expiration, and grace periods. These licenses govern which features and addons are enabled and how usage quotas are enforced.

- The `codersdk.License` struct encapsulates license metadata and claims extracted from the JWT, including issued and expiration times, features, and addons [codersdk/licenses.go:51-60]().
- License validation and management occurs primarily in `enterprise/coderd/license`, where licenses are parsed, validated against Ed25519 public keys, and cached [enterprise/coderd/license/license.go:35-139]().

### Entitlement States and Methods

Each feature's entitlement status is represented as a `codersdk.Entitlement` enum:

- `EntitlementEntitled`: the feature is fully enabled.
- `EntitlementGracePeriod`: the feature is enabled but the license is in a grace period.
- `EntitlementNotEntitled`: the feature is disabled or unavailable due to license state.

### Entitlements Computation Flow

The entitlements are computed inside the `license.Entitlements` function (`enterprise/coderd/license/license.go`), which executes these steps:

1. Retrieve all unexpired licenses from the database via `db.GetUnexpiredLicenses` using system restricted context `dbauthz.AsSystemRestricted(ctx)` [enterprise/coderd/license/license.go:49-52]().
2. Query active user counts (`db.GetActiveUserCount`), active AI seat counts (`db.GetActiveAISeatCount`), and templates with external agents [enterprise/coderd/license/license.go:54-93]().
3. Optionally count workspace-capable users via RBAC authorizer if `ExperimentWorkspaceCapableLicensing` is enabled [enterprise/coderd/license/license.go:70-76]().
4. Call `LicensesEntitlements` with `FeatureArguments` containing usage collection functions (e.g., `ManagedAgentCountFn`, `AgentRuntimeMsFn`) [enterprise/coderd/license/license.go:95-133]().
5. Return the aggregated `codersdk.Entitlements` object containing feature enablements, limits, errors, and warnings [enterprise/coderd/license/license.go:134-138]().

```mermaid
graph TD
    GetUnexpiredLicenses["database.Store.GetUnexpiredLicenses"] --> LicensesEntitlements["license.LicensesEntitlements"]
    LicensesEntitlements --> ExtractClaims["Extract Features, Claims, Addons"]
    ExtractClaims --> GatherMetrics["Gather Usage: db.GetActiveUserCount, db.GetActiveAISeatCount"]
    GatherMetrics --> CountWorkspaceCapable["CountWorkspaceCapableUsers (if ExperimentWorkspaceCapableLicensing)"]
    CountWorkspaceCapable --> ComputeEntitlements["Compute Aggregated codersdk.Entitlements"]
    ComputeEntitlements --> EntitlementsSetUpdate["entitlements.Set.Update"]
    EntitlementsSetUpdate --> ExposedData["Exposed Entitlements Data for app logic"]

    subgraph "enterprise/coderd/license"
      LicensesEntitlements
      ExtractClaims
      ComputeEntitlements
    end
    subgraph "database.Store"
      GetUnexpiredLicenses
      GatherMetrics
      CountWorkspaceCapable
    end
    subgraph "coderd/entitlements"
      EntitlementsSetUpdate
      ExposedData
    end
```
**Title:** License Entitlement Computation Flow  
**Sources:** [enterprise/coderd/license/license.go:35-139](), [coderd/entitlements/entitlements.go:58-86]()

---

## Feature Sets and Addons

Coder organizes features as named constants (`codersdk.FeatureName`) representing discrete capabilities or resource limits. Addons aggregate groups of features for easier license management.

- `codersdk.FeatureName` enumerates individual features such as user limits, audit logs, SCIM, high availability, prebuilds, and AI governance limits [codersdk/licenses.go:118-121]().
- Each feature is represented by a `codersdk.Feature` struct containing its entitlement level, enabled status, limits, soft/hard limits, and actual usage [enterprise/coderd/licenses_test.go:149-165]().

### Entitlements Manager State (`entitlements.Set`)

Managed via `coderd/entitlements`, the `Set` type protects entitlement state using a read-write mutex (`entitlementsMu`) and serializes updates using a buffered channel token (`right2Update`) [coderd/entitlements/entitlements.go:16-52](). 

- `Update(ctx, fetch)`: Acquires the update token, invokes the fetch function to retrieve fresh entitlements, and updates the state safely [coderd/entitlements/entitlements.go:58-86]().
- `Enabled(feature)`: Checks if a specific feature name is currently enabled [coderd/entitlements/entitlements.go:111-120]().
- `WriteEntitlementWarningHeaders(header)`: Injects entitlement warning headers into HTTP responses [coderd/entitlements/entitlements.go:150-157]().

```mermaid
graph TD
    FetchFunc["Fetch Entitlements Function"] --> SetUpdate["entitlements.Set.Update"]
    SetUpdate --> Token["right2Update Channel (Semaphore)"]
    Token --> Mutex["entitlementsMu.Lock"]
    Mutex --> Store["Update internal codersdk.Entitlements"]
    
    Store --> ReadEnabled["Enabled(feature) / Feature(name)"]
    Store --> ReadWarnings["Warnings() / Errors()"]
    Store --> WriteHeaders["WriteEntitlementWarningHeaders"]

    subgraph "coderd/entitlements"
      SetUpdate
      Token
      Mutex
      Store
      ReadEnabled
      ReadWarnings
      WriteHeaders
    end
```
**Title:** Entitlements Manager Update and Access Flow  
**Sources:** [coderd/entitlements/entitlements.go:16-157]()

---

## Trials

Coder supports trial licenses to allow evaluation without full license commitments.

- Trial licenses are issued and managed like regular licenses but have a special trial claim (`trial: true`) [codersdk/licenses.go:84-89]().
- Trial license requests are handled via `API.postTrialLicense`, which ensures no active license already exists before calling the external licensor via `api.trialer.Request` [enterprise/coderd/licenses.go:141-200]().

Sources: [codersdk/licenses.go:84-89](), [enterprise/coderd/licenses.go:141-200]()

---

## License API Handlers

Coder provides authenticated API endpoints for managing licenses and entitlements under enterprise routes:

| HTTP Method | Endpoint | Description | Handler Function |
|-------------|-----------|-------------|------------------|
| `POST`      | `/api/v2/licenses` | Add/install a new license | `API.postLicense` [enterprise/coderd/licenses.go:80-130]() |
| `POST`      | `/api/v2/licenses/trial` | Request a trial license | `API.postTrialLicense` [enterprise/coderd/licenses.go:141-198]() |
| `GET`       | `/api/v2/licenses` | List installed licenses | `API.listLicenses` (not shown fully) |
| `DELETE`    | `/api/v2/licenses/{id}` | Remove a license | `API.deleteLicense` (not shown fully) |

### License Update Workflow

When a new license JWT is posted:

1. `API.postLicense` checks `rbac.ResourceLicense` permissions [enterprise/coderd/licenses.go:93-96]().
2. Parses claims using `license.ParseClaimsIgnoreNbf` [enterprise/coderd/licenses.go:103]().
3. Validates deployment ID bindings [enterprise/coderd/licenses.go:112-119]().
4. Installs the license, persists it, and triggers cluster-wide synchronization via `PubsubEventLicenses` [enterprise/coderd/licenses.go:39-51]().

```mermaid
sequenceDiagram
    participant Client as codersdk.Client
    participant API as coderd.API.postLicense
    participant DB as database.Store
    participant Pubsub as pubsub.Pubsub

    Client->>API: POST /api/v2/licenses (AddLicenseRequest)
    API->>API: license.ParseClaimsIgnoreNbf & Check DeploymentID
    API->>DB: Install license in database
    DB-->>API: License recorded
    API->>Pubsub: Publish PubsubEventLicenses ("licenses")
    Pubsub-->>API: Broadcast to cluster replicas
    API-->>Client: 201 Created (codersdk.License)
```
**Title:** License Installation Request Flow  
**Sources:** [enterprise/coderd/licenses.go:39-130]()

---

## UI Banner Warnings

The frontend dashboard (`site/`) displays license-related status and warnings via the `LicenseBanner` component [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx:176-209]().

### Banner Components and Logic

- `LicenseBanner`: Reads entitlements from `useDashboard()`, normalizes AI governance and runtime warnings, and converts errors and warnings into structured `LicenseBannerMessage` objects [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx:156-209]().
- `LicenseBannerView`: Renders warnings according to their variant (`warning`, `warningProminent`, or `error`) with expandable lists if there are more than two messages [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:60-216]().
- **Diagnostics vs. Advisories**: Diagnostic messages (such as runtime usage unavailability) render muted with a warning variant and `kind: "diagnostic"`, pointing operators to logs rather than sales [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:30-38](). The `LicenseBannerView` component determines the overall banner variant (`warning`, `warningProminent`, `error`) based on the most severe message present [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:69-80](). It also dynamically sets the banner title and ARIA role based on this variant [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:86-99]().

```mermaid
graph TD
    Dashboard["useDashboard() Entitlements"] --> Banner["LicenseBanner Component"]
    Banner --> Normalize["normalizeAIGovernanceWarning()"]
    Normalize --> ToMessage["toBannerMessage() [Diagnostic / Advisory / Prominent]"]
    ToMessage --> View["LicenseBannerView Component"]
    View --> Render["Render UI Banner (error / warningProminent / warning)"]

    subgraph "site/src/modules/dashboard/LicenseBanner"
      Banner
      Normalize
      ToMessage
      View
      Render
    end
```
**Title:** Frontend License Banner Processing Pipeline  
**Sources:** [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx:1-209](), [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:1-216]()

---

# References

- License JWTs, entitlement computation, feature arguments: [enterprise/coderd/license/license.go:1-169]()
- License HTTP API handlers: [enterprise/coderd/licenses.go:30-200]()
- Entitlements manager state and updates: [coderd/entitlements/entitlements.go:1-175]()
- SDK license types and claim parsing: [codersdk/licenses.go:1-164]()
- Frontend LicenseBanner logic and view: [site/src/modules/dashboard/LicenseBanner/LicenseBanner.tsx:1-209](), [site/src/modules/dashboard/LicenseBanner/LicenseBannerView.tsx:1-216]()

---

# Page: Enterprise Subsystems

# Enterprise Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/audit/diff.go](coderd/audit/diff.go)
- [coderd/audit/request.go](coderd/audit/request.go)
- [coderd/database/migrations/000369_nullable_conn_log_ip.down.sql](coderd/database/migrations/000369_nullable_conn_log_ip.down.sql)
- [coderd/database/migrations/000369_nullable_conn_log_ip.up.sql](coderd/database/migrations/000369_nullable_conn_log_ip.up.sql)
- [coderd/database/queries/connectionlogs.sql](coderd/database/queries/connectionlogs.sql)
- [coderd/httpapi/websocket.go](coderd/httpapi/websocket.go)
- [coderd/httpapi/websocket_internal_test.go](coderd/httpapi/websocket_internal_test.go)
- [coderd/httpmw/loggermw/logger.go](coderd/httpmw/loggermw/logger.go)
- [coderd/httpmw/loggermw/logger_full.go](coderd/httpmw/loggermw/logger_full.go)
- [coderd/httpmw/loggermw/logger_internal_test.go](coderd/httpmw/loggermw/logger_internal_test.go)
- [coderd/httpmw/loggermw/logger_slim.go](coderd/httpmw/loggermw/logger_slim.go)
- [coderd/tailnet.go](coderd/tailnet.go)
- [coderd/tailnet_internal_test.go](coderd/tailnet_internal_test.go)
- [coderd/tailnet_test.go](coderd/tailnet_test.go)
- [coderd/workspaceagents_internal_test.go](coderd/workspaceagents_internal_test.go)
- [coderd/workspaceapps/proxy.go](coderd/workspaceapps/proxy.go)
- [coderd/workspaceapps/proxy_internal_test.go](coderd/workspaceapps/proxy_internal_test.go)
- [coderd/workspaceapps/proxy_test.go](coderd/workspaceapps/proxy_test.go)
- [codersdk/audit.go](codersdk/audit.go)
- [codersdk/connectionlog.go](codersdk/connectionlog.go)
- [docs/admin/monitoring/connection-logs.md](docs/admin/monitoring/connection-logs.md)
- [docs/admin/monitoring/health-check.md](docs/admin/monitoring/health-check.md)
- [docs/admin/monitoring/index.md](docs/admin/monitoring/index.md)
- [docs/admin/monitoring/logs.md](docs/admin/monitoring/logs.md)
- [docs/admin/monitoring/metrics.md](docs/admin/monitoring/metrics.md)
- [docs/admin/monitoring/notifications/slack.md](docs/admin/monitoring/notifications/slack.md)
- [docs/admin/monitoring/notifications/teams.md](docs/admin/monitoring/notifications/teams.md)
- [docs/admin/monitoring/trace-connections.md](docs/admin/monitoring/trace-connections.md)
- [docs/admin/networking/high-availability.md](docs/admin/networking/high-availability.md)
- [docs/admin/networking/troubleshooting.md](docs/admin/networking/troubleshooting.md)
- [docs/admin/networking/wildcard-access-url.md](docs/admin/networking/wildcard-access-url.md)
- [docs/admin/security/audit-logs.md](docs/admin/security/audit-logs.md)
- [docs/admin/security/database-encryption.md](docs/admin/security/database-encryption.md)
- [docs/admin/security/index.md](docs/admin/security/index.md)
- [docs/admin/security/secrets.md](docs/admin/security/secrets.md)
- [docs/admin/setup/index.md](docs/admin/setup/index.md)
- [docs/admin/templates/extending-templates/modules.md](docs/admin/templates/extending-templates/modules.md)
- [docs/admin/templates/extending-templates/provider-authentication.md](docs/admin/templates/extending-templates/provider-authentication.md)
- [docs/manifest/admin/monitoring.yml](docs/manifest/admin/monitoring.yml)
- [docs/tutorials/best-practices/security-best-practices.md](docs/tutorials/best-practices/security-best-practices.md)
- [docs/tutorials/best-practices/speed-up-templates.md](docs/tutorials/best-practices/speed-up-templates.md)
- [enterprise/audit/backends/slog_test.go](enterprise/audit/backends/slog_test.go)
- [enterprise/audit/table.go](enterprise/audit/table.go)
- [enterprise/cli/server_dbcrypt_test.go](enterprise/cli/server_dbcrypt_test.go)
- [enterprise/coderd/coderdenttest/proxytest.go](enterprise/coderd/coderdenttest/proxytest.go)
- [enterprise/coderd/connectionlog.go](enterprise/coderd/connectionlog.go)
- [enterprise/coderd/connectionlog_test.go](enterprise/coderd/connectionlog_test.go)
- [enterprise/coderd/workspaceproxy.go](enterprise/coderd/workspaceproxy.go)
- [enterprise/coderd/workspaceproxy_test.go](enterprise/coderd/workspaceproxy_test.go)
- [enterprise/dbcrypt/cliutil.go](enterprise/dbcrypt/cliutil.go)
- [enterprise/dbcrypt/cliutil_test.go](enterprise/dbcrypt/cliutil_test.go)
- [enterprise/dbcrypt/dbcrypt.go](enterprise/dbcrypt/dbcrypt.go)
- [enterprise/dbcrypt/dbcrypt_internal_test.go](enterprise/dbcrypt/dbcrypt_internal_test.go)
- [enterprise/replicasync/replicasync.go](enterprise/replicasync/replicasync.go)
- [enterprise/replicasync/replicasync_test.go](enterprise/replicasync/replicasync_test.go)
- [enterprise/wsproxy/tokenprovider.go](enterprise/wsproxy/tokenprovider.go)
- [enterprise/wsproxy/wsproxy.go](enterprise/wsproxy/wsproxy.go)
- [enterprise/wsproxy/wsproxy_test.go](enterprise/wsproxy/wsproxy_test.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk.go](enterprise/wsproxy/wsproxysdk/wsproxysdk.go)
- [enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go](enterprise/wsproxy/wsproxysdk/wsproxysdk_test.go)
- [httpmw/recover.go](httpmw/recover.go)
- [httpmw/recover_test.go](httpmw/recover_test.go)
- [testutil/fake_sink.go](testutil/fake_sink.go)
- [testutil/fake_sink_test.go](testutil/fake_sink_test.go)

</details>



## Purpose and scope

This page maps Coder’s enterprise subsystems to their code entities and describes the implementation details supported by the source excerpts: audit configuration and request metadata, `dbcrypt` storage wrapping, and workspace-proxy connectivity. IdP synchronization, replica synchronization, and usage reporting are included as code-navigation topics, but the available excerpts do not show enough implementation to describe their internal flows reliably. [enterprise/audit/table.go:15-20]()[coderd/audit/request.go:26-53]()[enterprise/dbcrypt/dbcrypt.go:35-63]()[enterprise/wsproxy/wsproxy.go:123-160]()

Sources: [enterprise/audit/table.go:15-20](), [coderd/audit/request.go:26-53](), [enterprise/dbcrypt/dbcrypt.go:35-63](), [enterprise/wsproxy/wsproxy.go:123-160]()

---

## Audit Backends

The audit subsystem represents auditable resources, their permitted actions, and request context. `enterprise/audit/table.go` defines the resource-to-action mapping and field-level audit policy; `coderd/audit/request.go` defines request data and helpers for identifying audit targets. [enterprise/audit/table.go:15-20]()[enterprise/audit/table.go:52-72]()[coderd/audit/request.go:26-53]()

### Tracked Events and Resources

`AuditActionMap` associates resource names with supported audit actions. Its entries include users, workspaces, workspace builds, API keys, licenses, groups, AI configuration, chat-related resources, and experiment rules. The mapping is explicitly documented as needing maintenance alongside `AuditableResources`. [enterprise/audit/table.go:15-50]()

`AuditableResources` is built from `auditableResourcesTypes`, which maps resource types to per-field actions. The policy distinguishes `ActionTrack`, `ActionIgnore`, and `ActionSecret`: tracked fields can appear in diffs, ignored fields are excluded, and secret fields indicate a change without exposing the field contents. [enterprise/audit/table.go:52-72]()

The generated audit-log documentation describes resource actions and tracked fields. For example, `AIGatewayKey` supports `create` and `delete`; its `hashed_secret`, `id`, `name`, and `secret_prefix` fields are tracked, while `created_at` and `last_heartbeat_at` are not. [docs/admin/security/audit-logs.md:12-34]()

| Configuration | Purpose |
|---|---|
| `AuditActionMap` | Resource-name to supported-action mapping. [enterprise/audit/table.go:15-50]() |
| `AuditableResources` | Runtime table derived from auditable resource types. [enterprise/audit/table.go:65-74]() |
| `ActionTrack` | Include a changed value in the audit diff. [enterprise/audit/table.go:52-63]() |
| `ActionIgnore` | Exclude a field from diffing. [enterprise/audit/table.go:52-63]() |
| `ActionSecret` | Record a changed field without exposing its contents. [enterprise/audit/table.go:52-63]() |

Sources: [enterprise/audit/table.go:15-74](), [docs/admin/security/audit-logs.md:12-34]()

### Audit Request Metadata and Resource Identity

`RequestParams` carries the `Auditor`, logger, organization ID, HTTP request, action, and additional fields. `Request[T]` holds the old and new auditable values and optional user/action overrides; these accommodate cases such as login, where the API key may not yet exist, or registration, where the action differs from login. [coderd/audit/request.go:26-53]()

`ResourceTarget` converts supported resource values into display identifiers. Examples include usernames for users, names for templates and workspaces, and an eight-character UUID prefix for chats rather than a potentially sensitive chat title. `UpdateOrganizationID` allows the organization ID to be supplied after request initialization. [coderd/audit/request.go:55-59]()[coderd/audit/request.go:80-187]()

`BackgroundAuditParams` provides a background-audit form containing request/user IDs, time, status, action, organization, IP, user agent, additional fields, and old/new resource values. [coderd/audit/request.go:61-78]()

Sources: [coderd/audit/request.go:26-78](), [coderd/audit/request.go:80-187]()

### Audit Request Flow

The diagram shows the data represented by the audit request types and the resource identity helper. It does not imply a particular HTTP handler call sequence: the supplied excerpts define the request model and helpers, but do not show a handler creating or persisting an audit record. [coderd/audit/request.go:26-78]()[coderd/audit/request.go:80-187]()

**Diagram: Audit request data and resource identification**

```mermaid
flowchart LR
    RequestParams["RequestParams"] --> Request["Request[T]"]
    Request["Request[T]"] --> OldNew["Old and New"]
    Request["Request[T]"] --> Context["Action, UserID, OrganizationID"]
    Resource["Auditable resource"] --> ResourceTarget["ResourceTarget"]
    ResourceTarget --> Target["Human-readable target"]
    AuditPolicy["AuditableResources field policy"] --> DiffPolicy["Track, Ignore, or Secret"]
```

Sources: [coderd/audit/request.go:26-78](), [coderd/audit/request.go:80-187](), [enterprise/audit/table.go:52-74]()

---

## Dbcrypt Database Encryption

`enterprise/dbcrypt` wraps `database.Store` with a `dbCrypt` implementation that encrypts and decrypts selected values at the storage boundary. `New` builds a digest-to-cipher map, chooses the first supplied cipher as the primary cipher, creates the wrapper, and runs `ensureEncryptedWithRetry` under a system-restricted authorization context before returning it. [enterprise/dbcrypt/dbcrypt.go:35-55]()

### Encryption Design and Data Flow

`dbCrypt` embeds the underlying `database.Store`, so methods not overridden by the wrapper remain available through the embedded store. Its `InTx` method wraps the transaction store in another `dbCrypt`, retaining the cipher map and primary cipher digest inside the transaction. [enterprise/dbcrypt/dbcrypt.go:57-73]()

For user-link OAuth tokens, reads call the underlying store and then decrypt access and refresh token fields using their associated key IDs. Inserts and updates encrypt those values before writing, then decrypt the returned row so the caller receives plaintext values. [enterprise/dbcrypt/dbcrypt.go:112-124]()[enterprise/dbcrypt/dbcrypt.go:156-194]()

The key-management methods also pass through this wrapper. `InsertDBCryptKey` encrypts the key’s test value and stores its active key digest; `GetDBCryptKeys` decrypts the test value for active keys while preserving revoked-key entries whose active digest is absent. [enterprise/dbcrypt/dbcrypt.go:75-110]()

Tests for user links verify that values returned through the wrapper are plaintext while raw database reads contain ciphertext, and that the associated key digest is recorded. [enterprise/dbcrypt/dbcrypt_internal_test.go:27-49]()[enterprise/dbcrypt/dbcrypt_internal_test.go:104-145]()

| Operation | Wrapper behavior |
|---|---|
| `New` | Creates the cipher map and wrapper, then ensures encrypted fields are handled before returning. [enterprise/dbcrypt/dbcrypt.go:35-55]() |
| `InTx` | Supplies a transaction-scoped `dbCrypt` with the same cipher configuration. [enterprise/dbcrypt/dbcrypt.go:65-73]() |
| `GetUserLinkByLinkedID` | Reads from the underlying store and decrypts both OAuth token fields. [enterprise/dbcrypt/dbcrypt.go:112-124]() |
| `InsertUserLink` / `UpdateUserLink` | Encrypts token inputs before storage and decrypts returned rows. [enterprise/dbcrypt/dbcrypt.go:156-194]() |
| `InsertDBCryptKey` / `GetDBCryptKeys` | Encrypts or validates the stored test value and associates it with a key digest. [enterprise/dbcrypt/dbcrypt.go:75-110]() |

Sources: [enterprise/dbcrypt/dbcrypt.go:35-110](), [enterprise/dbcrypt/dbcrypt.go:112-194](), [enterprise/dbcrypt/dbcrypt_internal_test.go:27-49](), [enterprise/dbcrypt/dbcrypt_internal_test.go:104-145]()

**Diagram: `dbCrypt` storage boundary**

```mermaid
flowchart LR
    Caller["Application caller"] --> Wrapper["dbCrypt"]
    Wrapper -->|"Encrypt fields before write"| Store["database.Store"]
    Store --> Database["PostgreSQL"]
    Database -->|"Stored ciphertext and key IDs"| Store
    Store -->|"Read stored fields"| Wrapper
    Wrapper -->|"Decrypt fields after read"| Caller
    CipherSet["Cipher map keyed by digest"] --> Wrapper
    PrimaryCipher["primaryCipherDigest"] --> Wrapper
```

Sources: [enterprise/dbcrypt/dbcrypt.go:35-73](), [enterprise/dbcrypt/dbcrypt.go:112-194]()

---

## IdP Sync and SCIM

The supplied audit request code recognizes `idpsync.OrganizationSyncSettings`, `idpsync.GroupSyncSettings`, and `idpsync.RoleSyncSettings` in `ResourceTarget`, assigning each a human-readable audit target. This establishes that these settings participate in audit-resource identification. [coderd/audit/request.go:130-135]()

The available excerpts do not show the IdP synchronization implementation, SCIM routes, reconciliation behavior, or database update flow. The `coderd/idpsync` package is therefore the relevant code-navigation entry point, but implementation details cannot be established from the supplied lines. [enterprise/audit/table.go:10-12]()[coderd/audit/request.go:130-135]()

Sources: [enterprise/audit/table.go:10-12](), [coderd/audit/request.go:130-135]()

---

## Workspace Proxies

The enterprise workspace proxy is an external server that communicates with a primary `coderd` instance and can communicate directly with a workspace. Its `Options` include the primary dashboard URL, proxy access URL, proxy session token, application-hostname configuration, DERP settings, and direct-connection controls. [enterprise/wsproxy/wsproxy.go:55-105]()[enterprise/wsproxy/wsproxy.go:123-125]()

### Proxy Startup and Primary Connection

`wsproxy.New` validates options, creates a `wsproxysdk.Client` for the primary dashboard using the proxy session token, optionally installs a supplied HTTP client, and requests build information from the primary. Startup returns an error if that request fails or if the configured dashboard is itself a workspace proxy. A version mismatch is logged as a warning rather than causing startup to fail. [enterprise/wsproxy/wsproxy.go:163-196]()

The proxy `Server` holds its HTTP handler, workspace-app server, SDK client, encryption/signing key caches, DERP mesh state, and registration-loop state. The SDK client is explicitly documented as authenticated to the primary using the proxy token. [enterprise/wsproxy/wsproxy.go:123-160]()

### Tailnet Connectivity

On the control-plane side, `NewServerTailnet` creates a `tailnet.Conn`, configures an embedded DERP-region dialer when a DERP server is present, and installs DERP and coordination controllers. It then configures the HTTP transport to dial through the tailnet and starts the controller. [coderd/tailnet.go:56-74]()[coderd/tailnet.go:85-99]()[coderd/tailnet.go:142-163]()

The tailnet transport does not use environment proxy settings because its traffic is carried over WireGuard. Its transport also allows HTTPS workspace applications with self-signed certificates, as documented in the source. [coderd/tailnet.go:41-52]()[coderd/tailnet.go:151-160]()

The workspace-proxy tests exercise proxy registration and health, region discovery, DERP-enabled and DERP-only configurations, and workspace-agent connectivity. These test scenarios demonstrate coverage, not additional guarantees about all deployment configurations. [enterprise/wsproxy/wsproxy_test.go:48-94]()[enterprise/wsproxy/wsproxy_test.go:96-170]()

Sources: [enterprise/wsproxy/wsproxy.go:55-105](), [enterprise/wsproxy/wsproxy.go:123-196](), [coderd/tailnet.go:41-52](), [coderd/tailnet.go:56-99](), [coderd/tailnet.go:142-163](), [enterprise/wsproxy/wsproxy_test.go:48-94](), [enterprise/wsproxy/wsproxy_test.go:96-170]()

**Diagram: Workspace-proxy code entities and connectivity**

```mermaid
flowchart LR
    Primary["Primary coderd"] -->|"BuildInfo and proxy API via SDKClient"| SDK["wsproxysdk.Client"]
    SDK --> Proxy["wsproxy.Server"]
    Proxy --> AppServer["workspaceapps.Server"]
    Proxy --> Mesh["derpmesh.Mesh"]
    Agent["Workspace agent"] <-->|"Tailnet connectivity"| ServerTailnet["NewServerTailnet and ServerTailnet"]
    ServerTailnet --> Coordination["MultiAgentController"]
    ServerTailnet --> DERP["DERP controller"]
    Proxy -->|"Registers with primary"| RegisterLoop["RegisterWorkspaceProxyLoop"]
```

Sources: [enterprise/wsproxy/wsproxy.go:123-160](), [enterprise/wsproxy/wsproxy.go:163-196](), [coderd/tailnet.go:56-99]()

---

## Replica Sync

`enterprise/wsproxy.Server` imports `enterprise/replicasync`, and its state includes a DERP mesh, replica-ping coordination, and replica error tracking. Its options expose a `ReplicaErrCallback` for reporting whether the proxy replica successfully or unsuccessfully pings peers in the mesh. [enterprise/wsproxy/wsproxy.go:40-42]()[enterprise/wsproxy/wsproxy.go:94-96]()[enterprise/wsproxy/wsproxy.go:149-154]()

The supplied excerpts do not include `enterprise/replicasync/replicasync.go`, so they do not establish the package’s synchronization protocol, event payloads, or retry behavior. [enterprise/wsproxy/wsproxy.go:40-42]()

Sources: [enterprise/wsproxy/wsproxy.go:40-42](), [enterprise/wsproxy/wsproxy.go:94-96](), [enterprise/wsproxy/wsproxy.go:149-154]()

---

## Usage Reporting

The supplied excerpts show operational metrics for the control-plane tailnet. `NewServerTailnet` configures Prometheus metrics for DERP connections, open connections, total connections, unreachable-agent reasons, and time to agent reachability. `Describe` and `Collect` expose these metrics to Prometheus. [coderd/tailnet.go:78-83]()[coderd/tailnet.go:115-140]()[coderd/tailnet.go:172-182]()

The excerpts do not show an enterprise usage-reporting pipeline, reporting endpoint, aggregation schedule, or outbound data flow. The metrics described here are connection/availability instrumentation and should not be treated as evidence of a separate usage-reporting service. [coderd/tailnet.go:115-140]()

| Metric | Instrument | Meaning in source |
|---|---|---|
| `derp_connects_total` | Counter | Connections to the embedded DERP relay. [coderd/tailnet.go:78-83]() |
| `open_connections` | Gauge vector | TCP connections currently open to workspace agents, labeled by network. [coderd/tailnet.go:115-120]() |
| `connections_total` | Counter vector | TCP connections made to workspace agents, labeled by network. [coderd/tailnet.go:121-126]() |
| `agent_unreachable_total` | Counter vector | Connection attempts by unreachable reason. [coderd/tailnet.go:128-133]() |
| `await_reachable_seconds` | Histogram | Time until an agent answers the first ping for a new connection. [coderd/tailnet.go:134-140]() |

Sources: [coderd/tailnet.go:78-83](), [coderd/tailnet.go:115-140](), [coderd/tailnet.go:172-182]()

---

## Code Entity Mapping: Enterprise Subsystems

These diagrams connect subsystem names to concrete symbols and file paths shown in the supplied source excerpts. The IdP sync, replica sync, and usage-reporting entities are mapped only to the code references evidenced above. [coderd/audit/request.go:130-135]()[enterprise/wsproxy/wsproxy.go:40-42]()[coderd/tailnet.go:115-140]()

### Subsystem to Package Mapping

```mermaid
flowchart TD
    Audit["Audit backends"] --> AuditTable["enterprise/audit/table.go"]
    Audit --> AuditActions["AuditActionMap"]
    Audit --> AuditPolicy["AuditableResources"]

    Encryption["Database encryption"] --> DBcrypt["enterprise/dbcrypt/dbcrypt.go"]
    DBcrypt --> New["New"]
    DBcrypt --> Wrapper["dbCrypt"]

    IdPSync["IdP sync settings audit targets"] --> Request["coderd/audit/request.go"]
    Request --> Target["ResourceTarget"]

    WorkspaceProxy["Workspace proxies"] --> ProxyServer["enterprise/wsproxy.Server"]
    WorkspaceProxy --> ProxySDK["wsproxysdk.Client"]
    WorkspaceProxy --> Tailnet["coderd.NewServerTailnet"]

    ReplicaSync["Replica sync reference"] --> ReplicaPackage["enterprise/replicasync"]
    ProxyServer --> ReplicaCallback["ReplicaErrCallback"]

    UsageMetrics["Tailnet operational metrics"] --> TailnetMetrics["servertailnet Prometheus metrics"]
```

Sources: [enterprise/audit/table.go:15-20](), [enterprise/audit/table.go:65-74](), [enterprise/dbcrypt/dbcrypt.go:35-63](), [coderd/audit/request.go:80-135](), [enterprise/wsproxy/wsproxy.go:40-42](), [enterprise/wsproxy/wsproxy.go:94-96](), [enterprise/wsproxy/wsproxy.go:123-160](), [coderd/tailnet.go:56-65](), [coderd/tailnet.go:115-140]()

### Core Structs and Functions Map

```mermaid
flowchart LR
    AuditActionMap["AuditActionMap"] --> AuditResources["AuditableResources"]
    AuditRequestParams["RequestParams"] --> AuditRequest["Request[T]"]
    AuditRequest["Request[T]"] --> ResourceTarget["ResourceTarget"]

    DBcryptNew["dbcrypt.New"] --> DBCryptWrapper["dbCrypt"]
    DBCryptWrapper --> Store["database.Store"]

    ProxyNew["wsproxy.New"] --> ProxyServer["wsproxy.Server"]
    ProxyServer --> ProxyClient["wsproxysdk.Client"]
    ProxyServer --> ProxyMesh["derpmesh.Mesh"]

    TailnetNew["NewServerTailnet"] --> TailnetConn["tailnet.Conn"]
    TailnetNew --> TailnetController["tailnet.Controller"]
```

Sources: [enterprise/audit/table.go:15-20](), [enterprise/audit/table.go:65-74](), [coderd/audit/request.go:26-53](), [coderd/audit/request.go:80-187](), [enterprise/dbcrypt/dbcrypt.go:35-73](), [enterprise/wsproxy/wsproxy.go:123-196](), [coderd/tailnet.go:56-99]()

---

## References

- [enterprise/audit/table.go:15-74]()
- [coderd/audit/request.go:26-78]()
- [coderd/audit/request.go:80-187]()
- [docs/admin/security/audit-logs.md:12-34]()
- [enterprise/dbcrypt/dbcrypt.go:35-110]()
- [enterprise/dbcrypt/dbcrypt.go:112-194]()
- [enterprise/dbcrypt/dbcrypt_internal_test.go:27-49]()
- [enterprise/dbcrypt/dbcrypt_internal_test.go:104-145]()
- [enterprise/wsproxy/wsproxy.go:55-105]()
- [enterprise/wsproxy/wsproxy.go:123-196]()
- [enterprise/wsproxy/wsproxy_test.go:48-94]()
- [enterprise/wsproxy/wsproxy_test.go:96-170]()
- [coderd/tailnet.go:41-52]()
- [coderd/tailnet.go:56-99]()
- [coderd/tailnet.go:115-140]()
- [coderd/tailnet.go:172-182]()

---

# Page: Build, CI/CD and Deployment

# Build, CI/CD and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [.github/workflows/docker-base.yaml](.github/workflows/docker-base.yaml)
- [.github/workflows/dogfood.yaml](.github/workflows/dogfood.yaml)
- [.github/workflows/eval-coder-agents.yaml](.github/workflows/eval-coder-agents.yaml)
- [.github/workflows/nightly-gauntlet.yaml](.github/workflows/nightly-gauntlet.yaml)
- [.github/workflows/pr-auto-assign.yaml](.github/workflows/pr-auto-assign.yaml)
- [.github/workflows/pr-cleanup.yaml](.github/workflows/pr-cleanup.yaml)
- [.github/workflows/pr-deploy.yaml](.github/workflows/pr-deploy.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/security.yaml](.github/workflows/security.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/weekly-docs.yaml](.github/workflows/weekly-docs.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [scripts/harbor-coder/README.md](scripts/harbor-coder/README.md)
- [scripts/harbor-coder/harbor_coder/__init__.py](scripts/harbor-coder/harbor_coder/__init__.py)
- [scripts/harbor-coder/harbor_coder/agent.py](scripts/harbor-coder/harbor_coder/agent.py)
- [scripts/harbor-coder/harbor_coder/bootstrap.py](scripts/harbor-coder/harbor_coder/bootstrap.py)
- [scripts/harbor-coder/harbor_coder/client.py](scripts/harbor-coder/harbor_coder/client.py)
- [scripts/harbor-coder/harbor_coder/compare.py](scripts/harbor-coder/harbor_coder/compare.py)
- [scripts/harbor-coder/harbor_coder/environment.py](scripts/harbor-coder/harbor_coder/environment.py)
- [scripts/harbor-coder/install.sh](scripts/harbor-coder/install.sh)
- [scripts/harbor-coder/pyproject.toml](scripts/harbor-coder/pyproject.toml)

</details>



This page provides a high-level overview of the build, continuous integration/continuous deployment (CI/CD), and deployment tooling and infrastructure assets used across the Coder codebase. It covers the structure and roles of GitHub Actions workflows, release processes, packaging and Helm chart management, code generation tools, and the testing infrastructure. Each major topic is a gateway to more detailed child pages.

## CI Pipelines and Release Automation

The Coder project uses GitHub Actions extensively to power CI workflows, release automation, security scanning, dogfooding workflows, and pull request deployment. These automated pipelines enforce code quality, accelerate iteration cycles, and maintain security and compliance by integrating multiple analysis and testing tools.

The primary CI workflow defined in [.github/workflows/ci.yaml:1-193]() triggers on pushes to `main` and `release/*` branches, pull requests, and manual dispatch events. A key feature is a `changes` job that detects which sub-areas of the codebase have been affected by changes, enabling targeted linting and testing, which reduces unnecessary runs and optimizes feedback cycles.

```mermaid
%% CI Workflow Overview
graph TD
    Trigger["workflow_dispatch / push / pull_request"] --> ChangesJob[".github/workflows/ci.yaml: changes"];
    ChangesJob -->|"docs changed"| LintDocs[".github/workflows/ci.yaml: lint-docs"];
    ChangesJob -->|"go changed"| GoLint[".github/workflows/ci.yaml: go"];
    ChangesJob -->|"site changed"| SiteLint[".github/workflows/ci.yaml: site"];
    ChangesJob -->|"k8s changed"| K8sLint[".github/workflows/ci.yaml: k8s"];
    ChangesJob -->|"db changed"| DbLint[".github/workflows/ci.yaml: db"];
    ChangesJob -->|"all changed"| GoTest[".github/workflows/ci.yaml: go-test"];
    LintDocs --> CIComplete["CI Complete"];
    GoLint --> CIComplete;
    SiteLint --> CIComplete;
    K8sLint --> CIComplete;
    DbLint --> CIComplete;
    GoTest --> CIComplete;
```

Release automation is orchestrated via [.github/workflows/release.yaml:1-180](), a manually triggerable workflow that validates permissions, confirms versioning adherence via `./scripts/version.sh`, and requires release notes before building and publishing binaries, container images, and other artifacts. It manages Docker image pushes to `ghcr.io`, artifact signing, SBOM generation, and Homebrew publishing.

```mermaid
%% Release Workflow Overview
graph TD
    Dispatch[".github/workflows/release.yaml: workflow_dispatch"] --> CheckPerms[".github/workflows/release.yaml: check-perms"];
    CheckPerms -->|"Maintainer or Admin"| ReleaseJob[".github/workflows/release.yaml: release"];
    ReleaseJob --> PrintVersion[".github/workflows/release.yaml: version"];
    ReleaseJob --> VerifyInput[".github/workflows/release.yaml: Verify release input"];
    ReleaseJob --> DockerLogin[".github/workflows/release.yaml: Docker Login"];
    ReleaseJob --> SetupMise[".github/workflows/release.yaml: Set up mise tools"];
    VerifyInput -->|"Valid"| Publish[".github/workflows/release.yaml: Build and publish"];
    VerifyInput -->|"Invalid"| Fail[".github/workflows/release.yaml: Fail workflow"];
```

Security scanning workflows [.github/workflows/security.yaml:1-139]() integrate CodeQL for static analysis and OSV-Scanner for container vulnerability assessments. These run on schedule and on manual triggers, reporting issues via GitHub’s security tab and Slack notifications on failure. OpenSSF Scorecard analysis is also performed weekly via [.github/workflows/scorecard.yml:1-52]().

```mermaid
%% Security Workflow Overview
graph TD
    Sched["Schedule or workflow_dispatch"] --> CodeQL[".github/workflows/security.yaml: codeql"];
    CodeQL --> InitCodeQL[".github/workflows/security.yaml: Initialize CodeQL"];
    CodeQL --> AnalyzeCodeQL[".github/workflows/security.yaml: Perform CodeQL Analysis"];
    CodeQL -->|"On Failure"| SlackFail1[".github/workflows/security.yaml: Send Slack notification"];

    Sched --> OSV[".github/workflows/security.yaml: osv-scanner"];
    OSV --> InstallOSV[".github/workflows/security.yaml: Install OSV-Scanner"];
    OSV --> PullImage[".github/workflows/security.yaml: Pull latest Coder preview image"];
    OSV --> RunScan[".github/workflows/security.yaml: Run OSV-Scanner vulnerability scan"];
    RunScan --> UploadSARIF[".github/workflows/security.yaml: Upload scan results"];
    OSV -->|"On Failure"| SlackFail2[".github/workflows/security.yaml: Send Slack notification"];

    Sched --> Scorecard[".github/workflows/scorecard.yml: analysis"];
    Scorecard --> RunScorecard[".github/workflows/scorecard.yml: Run analysis"];
    RunScorecard --> UploadScorecardArtifact[".github/workflows/scorecard.yml: Upload artifact"];
    RunScorecard --> UploadScorecardCodeScanning[".github/workflows/scorecard.yml: Upload to code-scanning"];
```

Dogfooding workflows [.github/workflows/dogfood.yaml:1-170]() build and validate dogfood images, which are internal base images for Coder’s tooling and environment, pushing validated builds to `ghcr.io` and Docker Hub. The PR deployment pipeline [.github/workflows/pr-deploy.yaml:1-188]() and [.github/workflows/deploy.yaml:1-127]() automatically deploy pull request branches to preview environments using Helm and Flux, validating PR status and change impact before deployment.

Additionally, the repository includes workflows for managing stale issues and branches [.github/workflows/stale.yaml:1-143]() and for automatically assigning PR authors [.github/workflows/pr-auto-assign.yaml]().

For detailed information, see [CI Pipelines and Release Automation](#10.1).

Sources:
[.github/workflows/ci.yaml:1-193](),
[.github/workflows/release.yaml:1-180](),
[.github/workflows/security.yaml:1-139](),
[.github/workflows/scorecard.yml:1-52](),
[.github/workflows/dogfood.yaml:1-170](),
[.github/workflows/pr-deploy.yaml:1-188](),
[.github/workflows/deploy.yaml:1-127](),
[.github/workflows/stale.yaml:1-143](),
[.github/workflows/pr-auto-assign.yaml]()

---

## Packaging, Helm Charts and Images

Coder supports multiple packaging formats for release and deployment. Central to this is the use of Docker images built from Dockerfiles maintained under `scripts/` (such as `scripts/Dockerfile.base`). The building and pushing of these base images for several CPU architectures is automated using the [.github/workflows/docker-base.yaml:1-113]() GitHub Actions workflow.

```mermaid
%% Docker Base Image Build Flow
graph TD
    BaseDockerfile["scripts/Dockerfile.base"] --> DepotBuild[".github/workflows/docker-base.yaml: depot/build-push-action"];
    DepotBuild --> PushRegistry[".github/workflows/docker-base.yaml: Push ghcr.io/coder/coder-base:latest"];
    PushRegistry --> VerifyManifests[".github/workflows/docker-base.yaml: Verify linux/amd64 and arm64 manifests"];
```

The Makefile coordinates the generation of binaries in both "fat" and "slim" configurations, creates release archives in `.zip` and `.tar.gz` formats, builds Linux packages (`apk`, `deb`, `rpm`), and generates Helm charts required for Kubernetes deployment.

```mermaid
%% High-Level Packaging Build Targets
graph TD
    MakeFile["Makefile"] --> BuildFat["Makefile: build-fat target"];
    MakeFile --> BuildSlim["Makefile: build-slim target"];
    MakeFile --> ReleaseArchives["Makefile: release target archives (.zip, .tar.gz)"];
    MakeFile --> LinuxPkgs["Makefile: Linux packages (apk, deb, rpm)"];
    MakeFile --> HelmCharts["Makefile: Helm charts (build/coder_helm.tgz)"];
```

For full details, see [Packaging, Helm Charts and Images](#10.2).

Sources:
[.github/workflows/docker-base.yaml:1-113](),
[Makefile:1-90]()

---

## Code Generation and Scripts

Coder automates much of its API surface and supporting documentation through code generation to improve maintainability and coherence across components.

The `scripts/` directory includes specialized generators for:
- API typings for the frontend (`apitypings`),
- API documentation (`apidocgen`),
- CLI documentation (`clidocgen`),
- Chat model options (`modeloptionsgen`),
- RBAC scope generation (`rbac`),
- Prometheus metrics documentation (`metricsdocgen`),
- Database migrations tooling.

The Makefile lists generated files as protected against deletion on interruption, underscoring their critical input role to the build processes and runtime.

```mermaid
%% Code Generation Artifacts and Scripts
graph TD
    subgraph "Code Generation Tools (scripts/)"
        Apitypings["scripts/apitypings"] --> TypesGenerated["site/src/api/typesGenerated.ts"];
        Apidocgen["scripts/apidocgen"] --> SwaggerJSON["coderd/apidoc/swagger.json"];
        Clidocgen["scripts/clidocgen"] --> CliJSON["docs/manifest/generated/cli.json"];
        Modeloptionsgen["scripts/modeloptionsgen"] --> ModelOptionsJSON["site/src/api/chatModelOptionsGenerated.json"];
        RbacGen["scripts/rbac scope generation"] --> ObjectGen["coderd/rbac/object_gen.go"];
        Metricsdocgen["scripts/metricsdocgen"] --> PrometheusMD["docs/admin/integrations/prometheus.md"];
        MigrationsTooling["scripts/migrations tooling"] --> DumpSQL["coderd/database/dump.sql"];
    end
```

For more details, refer to [Code Generation and Scripts](#10.3).

Sources:
[Makefile:46-90]()

---

## Testing Infrastructure

Testing infrastructure is comprehensive, spanning unit, integration, end-to-end, and UI testing, integrated tightly into CI pipelines.

Key components include:
- `coderdtest` and `dbtestutil` harnesses for server and database testing,
- `testutil` helper libraries used throughout,
- `pty` and `ptytest` packages for pseudo-terminal and shell emulation testing,
- Playwright-based end-to-end testing for the React web frontend,
- Storybook tests targeting UI components,
- `goleak` to detect goroutine leaks during tests.
- `harbor-coder` agent evaluations, as seen in [.github/workflows/eval-coder-agents.yaml](), which uses the Python scripts in `scripts/harbor-coder/` to compare agent behavior.

GitHub Actions workflows like [.github/workflows/ci.yaml:1-193]() and [.github/workflows/nightly-gauntlet.yaml:1-180]() run these tests across Linux, macOS, and Windows platforms, exercising extensive database integration tests and frontend end-to-end flows to ensure platform stability.

```mermaid
%% Testing Infrastructure Overview
graph TD
    GoTests["Go Test Suite"] --> Coderdtest["coderdtest harness"];
    GoTests --> DbTestUtil["dbtestutil harness"];
    GoTests --> TestUtil["testutil helpers"];
    GoTests --> PtyTest["pty/ptytest emulation"];
    Frontend["Web Frontend"] --> Playwright["Playwright e2e suite"];
    Frontend --> Storybook["Storybook tests"];
    CIWorkflows[".github/workflows/ci.yaml & nightly-gauntlet.yaml"] --> Goleak["goleak leak detection"];
    CIWorkflows --> ActionRunners["GitHub Actions test actions"];
    AgentEvals["Agent Evaluations"] --> HarborCoder["scripts/harbor-coder/harbor_coder"];
```

For full insight, see [Testing Infrastructure](#10.4).

Sources:
[.github/workflows/ci.yaml:1-193](),
[.github/workflows/nightly-gauntlet.yaml:1-180](),
[.github/workflows/eval-coder-agents.yaml](),
[scripts/harbor-coder/harbor_coder/__init__.py](),
[scripts/harbor-coder/harbor_coder/agent.py](),
[scripts/harbor-coder/harbor_coder/bootstrap.py](),
[scripts/harbor-coder/harbor_coder/client.py](),
[scripts/harbor-coder/harbor_coder/compare.py](),
[scripts/harbor-coder/harbor_coder/environment.py](),
[scripts/harbor-coder/install.sh](),
[scripts/harbor-coder/pyproject.toml](),
[scripts/harbor-coder/README.md]()

---

This page outlines the critical areas of build orchestration, CI/CD pipelines, release automation, packaging strategies, code generation, and testing. For comprehensive technical details and implementation specifics, please visit the corresponding child pages linked above.

---

# Page: CI Pipelines and Release Automation

# CI Pipelines and Release Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yaml](.github/workflows/ci.yaml)
- [.github/workflows/contrib.yaml](.github/workflows/contrib.yaml)
- [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml)
- [.github/workflows/docker-base.yaml](.github/workflows/docker-base.yaml)
- [.github/workflows/dogfood.yaml](.github/workflows/dogfood.yaml)
- [.github/workflows/nightly-gauntlet.yaml](.github/workflows/nightly-gauntlet.yaml)
- [.github/workflows/pr-auto-assign.yaml](.github/workflows/pr-auto-assign.yaml)
- [.github/workflows/pr-cleanup.yaml](.github/workflows/pr-cleanup.yaml)
- [.github/workflows/pr-deploy.yaml](.github/workflows/pr-deploy.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/security.yaml](.github/workflows/security.yaml)
- [.github/workflows/stale.yaml](.github/workflows/stale.yaml)
- [.github/workflows/weekly-docs.yaml](.github/workflows/weekly-docs.yaml)
- [CODEOWNERS](CODEOWNERS)
- [coderd/aibridge/prices/data/README.md](coderd/aibridge/prices/data/README.md)
- [coderd/aibridge/prices/pricebook/pricebook.go](coderd/aibridge/prices/pricebook/pricebook.go)
- [coderd/aibridge/prices/pricebook/pricebook_test.go](coderd/aibridge/prices/pricebook/pricebook_test.go)
- [coderd/aibridge/prices/prices.go](coderd/aibridge/prices/prices.go)
- [coderd/aibridge/prices/prices_test.go](coderd/aibridge/prices/prices_test.go)
- [coderd/database/errors.go](coderd/database/errors.go)
- [coderd/database/migrations/000356_enforce_deadline_below_max_deadline.down.sql](coderd/database/migrations/000356_enforce_deadline_below_max_deadline.down.sql)
- [coderd/database/migrations/000356_enforce_deadline_below_max_deadline.up.sql](coderd/database/migrations/000356_enforce_deadline_below_max_deadline.up.sql)
- [scripts/aibridgepricesdiff/main.go](scripts/aibridgepricesdiff/main.go)
- [scripts/aibridgepricesdiff/main_test.go](scripts/aibridgepricesdiff/main_test.go)
- [scripts/aibridgepricesgen/catalog.go](scripts/aibridgepricesgen/catalog.go)
- [scripts/aibridgepricesgen/catalog_test.go](scripts/aibridgepricesgen/catalog_test.go)
- [scripts/aibridgepricesgen/main.go](scripts/aibridgepricesgen/main.go)
- [scripts/aibridgepricesgen/main_test.go](scripts/aibridgepricesgen/main_test.go)

</details>



This page details the Continuous Integration (CI) pipelines and release automation processes used in the Coder codebase. It covers GitHub Actions workflows for CI, releases, security scanning, dogfooding, and pull request deployments, as well as release scripts, signing, Software Bill of Materials (SBOMs), and Homebrew publishing.

---

## GitHub Actions Workflows

The Coder project leverages GitHub Actions for automated tasks, including continuous integration, release management, security scanning, dogfooding deployments, and pull request deployments.

### CI Workflow (`ci.yaml`)

The `ci.yaml` workflow [`.github/workflows/ci.yaml`:1-1807]() is the primary CI pipeline. It triggers on:

- Pushes to `main` and `release/*` branches [`.github/workflows/ci.yaml`:4-7](),
- Branch creation events (filtered for release branches) [`.github/workflows/ci.yaml`:9-14](),
- Pull requests [`.github/workflows/ci.yaml`:16](),
- Manual triggers (`workflow_dispatch`) [`.github/workflows/ci.yaml`:17]().

The initial `changes` job uses the `dorny/paths-filter` action to detect which files have changed [`.github/workflows/ci.yaml`:29-64](). Based on these detected changes, subsequent jobs run selectively to optimize CI resource usage and speed.

#### CI Workflow and Code Entity Mapping Diagram

```mermaid
graph TD
    Trigger["GitHub Events: Push, PR, Create, Workflow Dispatch"] --> ChangesJob["job:changes (.github/workflows/ci.yaml:29)"];
    ChangesJob --> PathsFilter["action:dorny/paths-filter (.github/workflows/ci.yaml:63)"];
    
    PathsFilter -- "go: true" --> GoTests["job:test-go (.github/workflows/ci.yaml)"];
    PathsFilter -- "site: true" --> SiteBuild["job:site-build (.github/workflows/ci.yaml)"];
    PathsFilter -- "docs: true" --> DocsLint["job:lint-docs (.github/workflows/ci.yaml:152)"];
    PathsFilter -- "k8s: true" --> K8sLint["job:helm-lint (.github/workflows/ci.yaml)"];
    PathsFilter -- "db: true" --> DbLint["job:lint-db (.github/workflows/ci.yaml)"];
    PathsFilter -- "gomod: true" --> GoModLint["job:lint-gomod (.github/workflows/ci.yaml)"];
    PathsFilter -- "tailnet-integration: true" --> TailnetIntegrationTests["job:test-tailnet-integration (.github/workflows/ci.yaml)"];

    GoTests --> GoTestExec["Go Test Suite (make test)"];
    SiteBuild --> ViteBuild["Vite Frontend Build (pnpm build)"];
    DocsLint --> ValeLint["Vale Prose Linter (.github/workflows/ci.yaml:187)"];
    DocsLint --> MarkdownLint["Markdownlint (.github/workflows/ci.yaml)"];
    K8sLint --> HelmLintExec["Helm Lint (helm lint)"];
    DbLint --> SQLCLint["SQLC Lint (sqlc vet)"];
    GoModLint --> GoModTidy["Go Mod Tidy (go mod tidy)"];
```

Sources:
- [`.github/workflows/ci.yaml`:1-193]()

---

### Release Workflow (`release.yaml`)

The release workflow [`.github/workflows/release.yaml`:1-883]() manages official releases, triggered manually by maintainers/admins (`workflow_dispatch`) [`.github/workflows/release.yaml`:4-20](). It requires inputs for `release_channel`, `release_notes`, and `dry_run`.

Key steps and validations:
- **Permission Check**: Confirms that the GitHub actor is a maintainer/admin [`.github/workflows/release.yaml`:36-61]().
- **Git Tag Handling**: Fetches annotated tags and verifies semver format [`.github/workflows/release.yaml`:94-140]().
- **Tool Setup**: Installs required tools (`go`, `node`, `pnpm`, `helm`, `cosign`, `syft`) via mise [`.github/workflows/release.yaml`:175-179]().

#### Release Workflow and Script Mapping Diagram

```mermaid
graph TD
    Workflow["workflow:Release (.github/workflows/release.yaml:2)"] --> CheckPerms["job:check-perms (.github/workflows/release.yaml:36)"];
    CheckPerms --> BuildPublish["job:release (.github/workflows/release.yaml:62)"];
    
    BuildPublish --> VersionScript["script:scripts/version.sh (.github/workflows/release.yaml:106)"];
    BuildPublish --> VerifyReleaseInput["Verify release input (.github/workflows/release.yaml:114)"];
    BuildPublish --> DockerLogin["Docker Login (ghcr.io) (.github/workflows/release.yaml:169)"];
    BuildPublish --> SetupMise["Set up mise tools (.github/workflows/release.yaml:176)"];
    BuildPublish --> BuildAndPublish["script:scripts/release/publish.sh"];
    
    BuildAndPublish --> CosignSign["Cosign OIDC Keyless Signing"];
    BuildAndPublish --> SyftSBOM["Syft SBOM Generation"];
    BuildAndPublish --> HomebrewPub["Publish Homebrew Formula"];
    BuildAndPublish --> GitHubRelease["Create GitHub Release"];
```

Sources:
- [`.github/workflows/release.yaml`:1-179]()
- `scripts/release.sh`
- `scripts/release/tag_version.sh`
- `scripts/release/publish.sh`
- `scripts/version.sh`

---

### Security Workflows (`security.yaml` and `scorecard.yml`)

Security scanning is handled via dedicated workflows:
- **`security.yaml`** [`.github/workflows/security.yaml`:1-140]() runs CodeQL analysis on Go and JavaScript [`.github/workflows/security.yaml`:24-67]() and scans preview container images using `osv-scanner` [`.github/workflows/security.yaml`:69-129]().
- **`scorecard.yml`** [`.github/workflows/scorecard.yml`:1-53]() executes OpenSSF Scorecard weekly [`.github/workflows/scorecard.yml`:5]().

Sources:
- [`.github/workflows/security.yaml`:1-140]()
- [`.github/workflows/scorecard.yml`:1-53]()

---

### Dogfood Workflow (`dogfood.yaml`)

The dogfood workflow [`.github/workflows/dogfood.yaml`:1-224]() manages internal image builds:
- Builds base images (`ghcr.io/coder/oss-dogfood-base`) using Depot [`.github/workflows/dogfood.yaml`:134-155]().
- Computes image SHAs [`.github/workflows/dogfood.yaml`:102-115]().
- Builds final OCI layers using `mise oci` [`.github/workflows/dogfood.yaml`:156-170]().

Sources:
- [`.github/workflows/dogfood.yaml`:1-170]()

---

### Pull Request Deployment Workflow (`pr-deploy.yaml`)

The `pr-deploy.yaml` workflow [`.github/workflows/pr-deploy.yaml`:1-531]() automates PR preview environments:
- Verifies PR status via GitHub CLI [`.github/workflows/pr-deploy.yaml`:51-61]().
- Determines image tags based on PR numbers [`.github/workflows/pr-deploy.yaml`:104-112]().
- Configures Kubernetes contexts [`.github/workflows/pr-deploy.yaml`:114-121]() and checks Helm deployments [`.github/workflows/pr-deploy.yaml`:123-136]().

Sources:
- [`.github/workflows/pr-deploy.yaml`:1-188]()
- `scripts/deploy_pr.sh`

---

### Other Relevant Workflows

- **`nightly-gauntlet.yaml`**: Runs full integration test suites on macOS and Windows nightly [`.github/workflows/nightly-gauntlet.yaml`:1-186]().
- **`weekly-docs.yaml`**: Checks documentation links using Puppeteer and Linkspector [`.github/workflows/weekly-docs.yaml`:1-138]().
- **`contrib.yaml`**: Handles community labels, CLA verification, and conventional commit title checks [`.github/workflows/contrib.yaml`:1-332]().
- **`docker-base.yaml`**: Builds and pushes multi-architecture base images (`coder-base`) [`.github/workflows/docker-base.yaml`]() (not shown in full).
- **`stale.yaml`**: Cleans up stale issues, branches, and workflow runs [`.github/workflows/stale.yaml`:1-144]().
- **`deploy.yaml`**: Handles deployment logic to dogfood clusters via Flux and kubectl rollouts [`.github/workflows/deploy.yaml`:1-128]().

Sources:
- [`.github/workflows/nightly-gauntlet.yaml`:1-182]()
- [`.github/workflows/weekly-docs.yaml`:1-138]()
- [`.github/workflows/contrib.yaml`:1-178]()
- [`.github/workflows/stale.yaml`:1-144]()
- [`.github/workflows/deploy.yaml`:1-128]()

---

## Release Scripts

The `scripts/release/` directory automates packaging and publishing:
- `scripts/release.sh`: Orchestrates the release lifecycle.
- `scripts/release/tag_version.sh`: Generates Git tags.
- `scripts/release/publish.sh`: Pushes artifacts to registries and Homebrew.
- `scripts/version.sh`: Calculates software versions [`.github/workflows/release.yaml`:105-106]().

Sources:
- `scripts/release.sh`
- `scripts/release/tag_version.sh`
- `scripts/release/publish.sh`
- `scripts/version.sh`

---

## Signing and SBOMs

- **Cosign**: Artifacts and container images are signed using keyless signing with OIDC tokens [`.github/workflows/release.yaml`:74,178]().
- **Syft**: Generates Software Bill of Materials (SBOMs) for vulnerability auditing [`.github/workflows/release.yaml`:178]().

Sources:
- [`.github/workflows/release.yaml`:74]()
- [`.github/workflows/release.yaml`:178]()

---

## Homebrew Publishing

Homebrew publishing is handled via `scripts/release/publish.sh`, updating formulae repositories with version details and checksums.

Sources:
- `scripts/release/publish.sh`

---

# Page: Packaging, Helm Charts and Images

# Packaging, Helm Charts and Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/eval-coder-agents.yaml](.github/workflows/eval-coder-agents.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [coderd/exp_chats_internal_test.go](coderd/exp_chats_internal_test.go)
- [coderd/x/chatd/chatprovider/chatprovider.go](coderd/x/chatd/chatprovider/chatprovider.go)
- [coderd/x/chatd/chatprovider/chatprovider_test.go](coderd/x/chatd/chatprovider/chatprovider_test.go)
- [docs/install/prepare/airgap.md](docs/install/prepare/airgap.md)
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
- [scripts/harbor-coder/README.md](scripts/harbor-coder/README.md)
- [scripts/harbor-coder/harbor_coder/__init__.py](scripts/harbor-coder/harbor_coder/__init__.py)
- [scripts/harbor-coder/harbor_coder/agent.py](scripts/harbor-coder/harbor_coder/agent.py)
- [scripts/harbor-coder/harbor_coder/bootstrap.py](scripts/harbor-coder/harbor_coder/bootstrap.py)
- [scripts/harbor-coder/harbor_coder/client.py](scripts/harbor-coder/harbor_coder/client.py)
- [scripts/harbor-coder/harbor_coder/compare.py](scripts/harbor-coder/harbor_coder/compare.py)
- [scripts/harbor-coder/harbor_coder/environment.py](scripts/harbor-coder/harbor_coder/environment.py)
- [scripts/harbor-coder/install.sh](scripts/harbor-coder/install.sh)
- [scripts/harbor-coder/pyproject.toml](scripts/harbor-coder/pyproject.toml)
- [site/src/api/chatModelOptionsGenerated.json](site/src/api/chatModelOptionsGenerated.json)

</details>



This page details how Coder is packaged, including Dockerfiles for various components, the `install.sh` script for Linux package management, and the Helm charts used for deploying Coder, `provisionerd`, and `ai-gateway`. It also covers the testing of these components and the creation of dogfood images.

Sources:
- [scripts/Dockerfile.base:1-38]()
- [install.sh:1-92]()

---

## Dockerfiles and Base Images

Coder utilizes Dockerfiles to build container images for its various services. A common base image, defined in `scripts/Dockerfile.base`, is used across these services to ensure consistency and minimize duplication [scripts/Dockerfile.base:1-38]().

The base image is built on Alpine Linux (version 3.24.3), incorporating essential utilities such as `curl`, `wget`, `bash`, `git`, `openssl`, `openssh-client`, and `tzdata` [scripts/Dockerfile.base:4-16](). This foundational image sets up a `coder` user and group with UID and GID 1000 [scripts/Dockerfile.base:17-26](), which is the user under which the containers run. This approach helps maintain security best practices by running the services as non-root.

A key component embedded in this base image is Terraform, downloaded directly from the official HashiCorp releases [scripts/Dockerfile.base:30-34](). The version installed is locked to maintain compatibility and is kept in sync with the `minTerraformVersion` and `maxTerraformVersion` specified internally in `provisioner/terraform/install.go` [provisioner/terraform/install.go:27-28](). This prevents unexpected incompatibilities during workspace provisioning and template handling.

The installation of Terraform is done through downloading a zipped binary specific to the container's architecture (`amd64`, `arm64`, `arm`, etc.) [scripts/Dockerfile.base:30-34](). The `scripts/Dockerfile.base` script includes logic to detect the architecture and install the appropriate Terraform binary, verifying the installation by calling `terraform --version` [scripts/Dockerfile.base:30-34]().

### Diagram: Base Image and Architecture-Specific Terraform Installation Flow

```mermaid
flowchart TD
  StartDockerBuild["Start Docker Build - Base Image"] --> BaseAlpine["Base Alpine Linux 3.24.3"]
  BaseAlpine --> InstallPkgs["Install packages: curl, wget, bash, git, openssl, openssh-client, tzdata"]
  InstallPkgs --> CreateUser["Create 'coder' user and group with UID/GID 1000"]
  CreateUser --> DetectArch["Detect container ARCH: x86_64, aarch64, armv7l"]
  DetectArch --> DownloadTf["Download Terraform ZIP matching arch (e.g., terraform_1.17.1_linux_${ARCH}.zip)"]
  DownloadTf --> UnzipTf["Unzip Terraform binary to /usr/local/bin"]
  UnzipTf --> VerifyTf["Set file permissions and verify terraform --version"]
  VerifyTf --> SetEnv["Set user to coder and environment variables"]
  SetEnv --> FinishBuild["Finish docker image build"]
```

Sources:  
- [scripts/Dockerfile.base:1-38]()  
- [provisioner/terraform/install.go:27-28]()

---

## `install.sh` Script and Linux Packages

The `install.sh` script is the primary installation mechanism for end users of Coder on Linux or macOS. It is an automatic bootstrapper that installs Coder binaries via the most appropriate method available on the host system [install.sh:1-92]().

The script performs OS and package manager detection to decide the best installation strategy:
- **Debian, Ubuntu, Raspbian**: Installs `.deb` packages hosted on GitHub releases [install.sh:77-78]().
- **Fedora, CentOS, RHEL, openSUSE**: Installs `.rpm` packages from GitHub releases [install.sh:79-80]().
- **Alpine Linux**: Installs `.apk` packages from GitHub releases [install.sh:80-81]().
- **macOS**: Uses Homebrew if available via the `coder/coder` Homebrew tap [install.sh:81-82]().
- **Fallback / Standalone**: Download and install a standalone compressed executable archive to `--prefix` [install.sh:50-53]().

It also supports options like `--version`, `--mainline`, `--stable`, `--method`, `--prefix`, `--binary-name`, `--with-terraform`, and `--net-admin` [install.sh:27-75]().

### Installation Flow Diagram

```mermaid
flowchart TD
    ExecScript["User executes install.sh script"] --> DetectOS{"Detect OS and Package Manager"}
    DetectOS -- "Debian/Ubuntu/Raspbian" --> DebInstall["Download and install .deb package from GitHub"]
    DetectOS -- "Fedora/CentOS/RHEL/openSUSE" --> RpmInstall["Download and install .rpm package from GitHub"]
    DetectOS -- "Alpine" --> ApkInstall["Download and install .apk package from GitHub"]
    DetectOS -- "macOS + brew available" --> BrewInstall["Install using Homebrew coder/coder tap"]
    DetectOS -- "Other or --method standalone" --> StandaloneInstall["Download standalone archive & install to --prefix"]
    DebInstall & RpmInstall & ApkInstall & BrewInstall & StandaloneInstall --> PostInstall["Print post-install instructions & finish"]
```

Sources:  
- [install.sh:1-92]()

---

## Helm Charts for Kubernetes Deployment

Coder provides Helm charts for deploying its core services on Kubernetes. These charts package all required Kubernetes manifests and configurations for running the Coder platform in a cloud or on-prem Kubernetes cluster.

### Components with Helm Charts
- **coder** — Core platform services, including the `coderd` control plane API server and associated web frontend.
- **provisioner** — A daemon responsible for provisioning workspace resources, deployable as an external provisioner.
- **ai-gateway** — Also called `aibridged`, the AI Gateway which centralizes AI provider calls and governance.

Sources:  
- [go.mod:1-120]()

---

## Provisioning System and Testing Infrastructure for Packaging

- **install.sh Testing:** The install script supports a `--dry-run` mode to output commands without executing them [install.sh:32-34]().
- **Docker Images Testing:** The images built from `scripts/Dockerfile.base` run commands like `terraform --version` on build [scripts/Dockerfile.base:30-34]().
- **Provisioner Echo (Mock Provisioner):** The `provisioner/echo` package provides a dummy provisioner implementation allowing canned test responses for parse, init, plan, and apply operations. This is useful for testing the `provisionerd` without needing a full Terraform installation or cloud provider credentials.

Sources:  
- [install.sh:32-34]()  
- [scripts/Dockerfile.base:30-34]()  

---

## Dogfood Images

Coder produces dogfood images — internal builds of the platform used for dogfooding and development testing. These images are built using `mise oci build` and are based on `ghcr.io/coder/oss-dogfood-base`. The `mise.toml` configuration specifies the `mount_point`, `user`, and `workdir` for these images, ensuring consistency with the base Dockerfiles [mise.toml:107-115](). The `mise.toml` also pins versions of various tools like `go`, `node`, `pnpm`, `protoc`, `terraform`, and `helm` that are included in the dogfood images, ensuring a consistent development environment [mise.toml:10-63]().

### Dogfood Image Build Process

```mermaid
graph TD
    A[Start Dogfood Image Build] --> B{mise oci build command}
    B --> C[Read mise.toml configuration]
    C --> D[Specify Base Image: ghcr.io/coder/oss-dogfood-base]
    C --> E[Set mount_point: /opt/mise/data]
    C --> F[Set user: coder]
    C --> G[Set workdir: /home/coder]
    C --> H[Install Pinned Tools from mise.toml: Go, Node, Terraform, Helm, etc.]
    H --> I[Create Dogfood Image]
    I --> J[Push to OCI Registry]
```

Sources:  
- [mise.toml:10-63]()
- [mise.toml:107-115]()

---

## Diagram: Overview of Packaging Components and Relationships

```mermaid
graph TD
  subgraph "Natural Language Space"
    NL_User["User"]
    NL_CoderPlatform["Coder Platform"]
    NL_ProvisionerDaemon["Provisioner Daemon"]
    NL_AIGateway["AI Gateway"]
    NL_Kubernetes["Kubernetes Cluster"]
    NL_PackageManager["OS Package Manager"]
    NL_Dogfooding["Dogfooding & Development"]
  end

  subgraph "Code Entity Space"
    CE_DockerfileBase["scripts/Dockerfile.base"]
    CE_InstallScript["install.sh"]
    CE_HelmCharts["helm/coder/, helm/provisioner/, helm/ai-gateway/"]
    CE_MiseToml["mise.toml"]
    CE_GoMod["go.mod"]
    CE_ProvisionerTerraformInstall["provisioner/terraform/install.go"]
    CE_ChatProviderTest["coderd/x/chatd/chatprovider/chatprovider_test.go"]
    CE_ChatProviderGo["coderd/x/chatd/chatprovider/chatprovider.go"]
  end

  NL_User --> CE_InstallScript
  NL_User --> CE_HelmCharts
  NL_User --> NL_Kubernetes
  NL_User --> NL_PackageManager

  NL_CoderPlatform --> CE_DockerfileBase
  NL_CoderPlatform --> CE_HelmCharts
  NL_ProvisionerDaemon --> CE_ProvisionerTerraformInstall
  NL_Dogfooding --> CE_MiseToml

  CE_InstallScript --> NL_PackageManager
  CE_HelmCharts --> NL_Kubernetes
  CE_DockerfileBase --> CE_GoMod
  CE_DockerfileBase --> CE_ProvisionerTerraformInstall
  CE_MiseToml --> CE_DockerfileBase
  CE_MiseToml --> CE_GoMod
  CE_MiseToml --> CE_ChatProviderTest
  CE_MiseToml --> CE_ChatProviderGo
  CE_ChatProviderTest --> CE_ChatProviderGo
```

Sources:  
- [scripts/Dockerfile.base:1-38]()  
- [install.sh:1-92]()
- [mise.toml:1-115]()
- [go.mod:1-120]()
- [provisioner/terraform/install.go:27-28]()
- [coderd/x/chatd/chatprovider/chatprovider_test.go:1-183]()
- [coderd/x/chatd/chatprovider/chatprovider.go:1-178]()

---

# Page: Code Generation and Scripts

# Code Generation and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/templatepush.go](cli/templatepush.go)
- [cli/templatepush_test.go](cli/templatepush_test.go)
- [cli/testdata/coder_templates_push_--help.golden](cli/testdata/coder_templates_push_--help.golden)
- [coderd/database/queries/templateversionvariables.sql](coderd/database/queries/templateversionvariables.sql)
- [coderd/templateversions.go](coderd/templateversions.go)
- [coderd/templateversions_test.go](coderd/templateversions_test.go)
- [coderd/util/maps/maps.go](coderd/util/maps/maps.go)
- [coderd/util/maps/maps_test.go](coderd/util/maps/maps_test.go)
- [coderd/x/chatd/chatloop/metrics.go](coderd/x/chatd/chatloop/metrics.go)
- [coderd/x/chatd/chatloop/metrics_test.go](coderd/x/chatd/chatloop/metrics_test.go)
- [coderd/x/chatd/chatloop/stage.go](coderd/x/chatd/chatloop/stage.go)
- [coderd/x/chatd/chatloop/stage_internal_test.go](coderd/x/chatd/chatloop/stage_internal_test.go)
- [coderd/x/chatd/stage_internal_test.go](coderd/x/chatd/stage_internal_test.go)
- [coderd/x/chatd/stage_metrics_internal_test.go](coderd/x/chatd/stage_metrics_internal_test.go)
- [coderd/x/chatd/thinking_binding.go](coderd/x/chatd/thinking_binding.go)
- [coderd/x/chatd/thinking_binding_internal_test.go](coderd/x/chatd/thinking_binding_internal_test.go)
- [coderd/x/chatd/thinking_binding_test.go](coderd/x/chatd/thinking_binding_test.go)
- [codersdk/templatevariables.go](codersdk/templatevariables.go)
- [codersdk/templateversions.go](codersdk/templateversions.go)
- [docs/admin/integrations/prometheus.md](docs/admin/integrations/prometheus.md)
- [offlinedocs/lib/coderGithubAlert.ts](offlinedocs/lib/coderGithubAlert.ts)
- [offlinedocs/package.json](offlinedocs/package.json)
- [offlinedocs/pnpm-lock.yaml](offlinedocs/pnpm-lock.yaml)
- [offlinedocs/pnpm-workspace.yaml](offlinedocs/pnpm-workspace.yaml)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/apidocgen/package.json](scripts/apidocgen/package.json)
- [scripts/apidocgen/pnpm-lock.yaml](scripts/apidocgen/pnpm-lock.yaml)
- [scripts/apidocgen/pnpm-workspace.yaml](scripts/apidocgen/pnpm-workspace.yaml)
- [scripts/apitypings/main.go](scripts/apitypings/main.go)
- [scripts/apitypings/main_test.go](scripts/apitypings/main_test.go)
- [scripts/apitypings/testdata/enums/enums.ts](scripts/apitypings/testdata/enums/enums.ts)
- [scripts/auditdocgen/main.go](scripts/auditdocgen/main.go)
- [scripts/auditdocgen/main_test.go](scripts/auditdocgen/main_test.go)
- [scripts/metricsdocgen/README.md](scripts/metricsdocgen/README.md)
- [scripts/metricsdocgen/generated_metrics](scripts/metricsdocgen/generated_metrics)
- [scripts/metricsdocgen/main.go](scripts/metricsdocgen/main.go)
- [scripts/metricsdocgen/main_test.go](scripts/metricsdocgen/main_test.go)
- [scripts/metricsdocgen/metrics](scripts/metricsdocgen/metrics)
- [scripts/metricsdocgen/scanner/prefix.go](scripts/metricsdocgen/scanner/prefix.go)
- [scripts/metricsdocgen/scanner/scanner.go](scripts/metricsdocgen/scanner/scanner.go)
- [scripts/metricsdocgen/scanner/scanner_test.go](scripts/metricsdocgen/scanner/scanner_test.go)
- [scripts/modeloptionsgen/main.go](scripts/modeloptionsgen/main.go)
- [site/.knip.jsonc](site/.knip.jsonc)
- [site/package.json](site/package.json)
- [site/pnpm-lock.yaml](site/pnpm-lock.yaml)
- [site/scripts/check-compiler.mjs](site/scripts/check-compiler.mjs)
- [site/scripts/check-compiler.test.mjs](site/scripts/check-compiler.test.mjs)
- [site/src/api/chatModelOptions.ts](site/src/api/chatModelOptions.ts)
- [site/src/pages/HealthPage/DERPRegionPage.stories.tsx](site/src/pages/HealthPage/DERPRegionPage.stories.tsx)
- [site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts](site/src/pages/WorkspaceSettingsPage/WorkspaceSchedulePage/schedule.test.ts)
- [site/vite.config.mts](site/vite.config.mts)
- [testutil/names.go](testutil/names.go)

</details>



This page details the various code generation processes and utility scripts used within the Coder codebase. These scripts automate repetitive tasks, ensure consistency across system boundaries, and generate artifacts that bridge different subsystems—such as backend Go services, TypeScript frontend SDKs, CLI documentation, RBAC scopes, metrics, and database layers.

Sources:
- [Makefile]()

---

## API Typings Generation (`apitypings`)

The `apitypings` script generates TypeScript typings for the Coder SDK, ensuring that the frontend (`site/`) has up-to-date and accurate type definitions for interacting with the backend API. This process is crucial for maintaining end-to-end type safety.

### Implementation Details

- Built and invoked via the `Makefile` target `_gen/bin/apitypings`.
- Source code located in `scripts/apitypings/main.go` [scripts/apitypings/main.go]().
- Parses Go SDK definitions located in `codersdk/`.
- Outputs corresponding TypeScript interfaces, enums, and types directly into the frontend SDK API client.

### Data Flow

```mermaid
graph TD
    A["Go SDK Definitions codersdk/*.go"] -->|Parse| B["scripts/apitypings/main.go"]
    B -->|Generate| C["TypeScript Typings"]
    C --> D["Frontend site/src/api/typesGenerated.ts"]
```

Sources:
- [scripts/apitypings/main.go]()
- [codersdk/templateversions.go]()

---

## API Documentation Generation (`apidocgen`)

The `apidocgen` script generates API documentation in an OpenAPI (Swagger) format by parsing annotations in Go HTTP API handler source code. This documentation powers the backend API reference documentation and Swagger UI.

### Implementation Details

- Parses Go route handler comments following Swagger annotations (`// @Summary`, `// @Param`, `// @Router`, etc.) in `coderd/` source files such as `coderd/templateversions.go` [coderd/templateversions.go:49-57]().
- Produces the OpenAPI specification file at `coderd/apidoc/swagger.json`.
- Integrates with the documentation site under `docs/reference/api/`.

### Data Flow

```mermaid
graph TD
    A["Go HTTP API Handlers coderd/templateversions.go"] -->|Parse Annotations| B["apidocgen script"]
    B -->|Generate| C["OpenAPI Specification coderd/apidoc/swagger.json"]
    C --> D["API Documentation Site docs/reference/api/"]
```

Sources:
- [coderd/templateversions.go:49-57]()

---

## CLI Documentation Generation (`clidocgen`)

The `clidocgen` script is responsible for generating markdown documentation and golden test files for the `coder` CLI command tree. 

### Implementation Details

- Introspects the Cobra/Serpent-based CLI command definitions located in `cli/` and `enterprise/cli/`, alongside core SDK types (`codersdk/*.go`).
- Extracts command flags, descriptions, and hierarchy to output documentation files under `docs/reference/cli/` and golden test files.

### Data Flow

```mermaid
graph TD
    A["CLI Command Tree cli/"] -->|Introspect| B["clidocgen script"]
    B -->|Generate| C["CLI Documentation docs/reference/cli/"]
```

Sources:
- [cli/templatepush.go]()

---

## Model Options Generation (`modeloptionsgen`)

The `modeloptionsgen` script generates static options relating to AI models and configurations for consistent usage across the frontend dashboard.

### Implementation Details

- Reads model metadata and configuration files.
- Generates TypeScript files (e.g., `site/src/api/chatModelOptions.ts`) defining available AI models and features.

### Data Flow

```mermaid
graph TD
    A["AI Model Metadata"] -->|Read/Parse| B["modeloptionsgen script"]
    B -->|Generate| C["TypeScript Model Options"]
    C --> D["Frontend site/src/api/"]
```

Sources:
- [scripts/modeloptionsgen/main.go]()
- [site/src/api/chatModelOptions.ts]()

---

## RBAC and Scope Generation

Role-Based Access Control (RBAC) is core to Coder’s authorization framework. Automated code generation mechanisms produce Go and SDK constants relating to scopes, roles, policies, and permissions.

### Implementation Details

- RBAC policies and scope definitions are compiled into generated constants such as `coderd/rbac/object_gen.go` and `codersdk/apikey_scopes_gen.go`.
- These files ensure strict alignment between backend authorization checks (`coderd/rbac/policy`) and SDK token generation rules.

### Key Functions and Types

```go
type RoleIdentifier struct {
    Role string
    Org  uuid.UUID // Optional Org ID for org-scoped roles
}

func RoleNameFromString(name string) (RoleIdentifier, error)
func ReloadBuiltinRoles(opts ...ReloadBuiltinRolesOption) error
func SiteBuiltInRoles() []RoleIdentifier
func OrganizationRoles(orgID uuid.UUID) []RoleIdentifier
```

Sources:
- [coderd/rbac/roles.go]()

### Data Flow and Architectural Diagram

```mermaid
graph TD
    subgraph RBACGenerationAndUsage
        A["RBAC Definitions and Config"] -->|Code Generation| B["coderd/rbac/object_gen.go"]
        A -->|Code Generation| C["codersdk/apikey_scopes_gen.go"]
        B --> D["Coderd Authorization Logic"]
        C --> E["Frontend and CLI SDKs"]

        subgraph CoreRBACCode
            F["rbac.RoleIdentifier"]
            G["rbac.RoleNameFromString()"]
            H["rbac.ReloadBuiltinRoles()"]
        end

        F --> G
        G --> H
        H --> D
    end
```

Sources:
- [coderd/rbac/roles.go]()
- [codersdk/apikey_scopes_gen.go]()
- [coderd/rbac/object_gen.go]()

---

## Metrics Documentation Generation (`metricsdocgen`)

The `metricsdocgen` script scans Go source files to extract Prometheus metric definitions and generate human-readable documentation describing available metrics, labels, and descriptions.

### Implementation Details

- Uses a parsing engine located in `scripts/metricsdocgen/scanner/scanner.go` [scripts/metricsdocgen/scanner/scanner.go:1-8] to traverse directories like `scanDirs` (`agent`, `aibridge`, `coderd`, etc.) [scripts/metricsdocgen/scanner/scanner.go:29-36]().
- Scans files via `scanDirectory()` and `scanFile()` to extract metric options [scripts/metricsdocgen/scanner/scanner.go:172-212]().
- Outputs operator-facing reference documentation (e.g., Prometheus integration guides at `docs/admin/integrations/prometheus.md` [docs/admin/integrations/prometheus.md:102-105]()).
- The generated metrics are stored in `scripts/metricsdocgen/generated_metrics` [scripts/metricsdocgen/generated_metrics:1-69]().

### Data Flow

```mermaid
graph TD
    A["Prometheus Metric Definitions Go code"] -->|Parse via scanner.go| B["metricsdocgen script"]
    B -->|Generate| C["Metrics Documentation docs/admin/integrations/prometheus.md"]
    B --> D["Generated Metrics scripts/metricsdocgen/generated_metrics"]
```

Sources:
- [scripts/metricsdocgen/scanner/scanner.go:1-212]()
- [docs/admin/integrations/prometheus.md:102-105]()
- [scripts/metricsdocgen/generated_metrics:1-69]()

---

## Migrations Tooling and Generated Artifact Invariants

### Database Migrations and Tooling

Database migrations evolve schema definitions sequentially. The tooling automates compiling, testing, and applying migration scripts under `coderd/database/migrations/`. Tools like `sqlc` generate type-safe database queries (`coderd/database/querier.go`).

### Generated Artifact Invariants

To maintain correctness across generated artifacts (API typings, Swagger specs, RBAC code, and protocol buffers), the `Makefile` defines strict dependency rules and atomic writing mechanisms:

- **Atomic Writes**: Output is captured in temporary directories before atomically replacing target files, preventing corrupted artifacts on interrupt.
- **Linters and Checkers**: Automated checks like `site/scripts/check-compiler.mjs`, `knip` (`site/.knip.jsonc`), and Biome (`site/package.json`) enforce code hygiene, circular dependency limits, and type correctness [site/package.json:16-24]().

### Summary Diagram for Generated Artifact Invariants

```mermaid
graph TD
    A["Generated Artifacts TS typings, API docs, RBAC code"] --> B{"Automated Checks and Tests"}
    B --> C["Linters: Biome, Oxlint site/package.json"]
    B --> D["Type Checking: TypeScript site/package.json"]
    B --> E["Dependency Analysis: Knip site/.knip.jsonc"]
    B --> F["Unit Tests vitest"]
    B --> G["Build System: Vite Config site/vite.config.mts"]

    C --> H["Code Quality Invariant"]
    D --> I["Type Safety Invariant"]
    E --> J["Code Hygiene Invariant"]
    F --> K["Correctness Invariant"]
    G --> L["Reproducible Builds Invariant"]
```

Sources:
- [site/package.json:16-24]()
- [site/.knip.jsonc]()
- [site/vite.config.mts]()

---

# Additional Diagrams Bridging Natural Language to Code Entities

### Diagram 1: API Typings Generation — Mapping Go SDK to Frontend Typed API

```mermaid
graph LR
    A["Go SDK codersdk/*.go"] --> B["scripts/apitypings/main.go"]
    B --> C["Generated TS typings site/src/api/typesGenerated.ts"]
    C --> D["Frontend React Components"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
```

Sources:
- [scripts/apitypings/main.go]()

### Diagram 2: RBAC Scope and Roles Generation and Usage Flow

```mermaid
graph LR
    A["RBAC Definitions coderd/rbac/roles.go"] --> B["Code Generation object_gen.go, apikey_scopes_gen.go"]
    B --> C["Authorization Logic coderd/rbac/policy/policy.go"]
    B --> D["SDK Constants codersdk/apikey_scopes_gen.go"]
    C --> E["API Auth Middleware httpmw"]
    D --> F["Frontend and CLI Scope Checks"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```

Sources:
- [coderd/rbac/roles.go]()
- [coderd/rbac/object_gen.go]()
- [codersdk/apikey_scopes_gen.go]()

---

# End of "10.3 Code Generation and Scripts"

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/eval-coder-agents.yaml](.github/workflows/eval-coder-agents.yaml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [coderd/autobuild/lifecycle_executor.go](coderd/autobuild/lifecycle_executor.go)
- [coderd/autobuild/lifecycle_executor_test.go](coderd/autobuild/lifecycle_executor_test.go)
- [coderd/coderdtest/coderdtest.go](coderd/coderdtest/coderdtest.go)
- [coderd/database/queries/provisionerjobs.sql](coderd/database/queries/provisionerjobs.sql)
- [coderd/database/queries/workspaces.sql](coderd/database/queries/workspaces.sql)
- [coderd/provisionerjobs.go](coderd/provisionerjobs.go)
- [coderd/provisionerjobs_test.go](coderd/provisionerjobs_test.go)
- [coderd/workspacebuilds.go](coderd/workspacebuilds.go)
- [coderd/workspacebuilds_test.go](coderd/workspacebuilds_test.go)
- [coderd/workspaces.go](coderd/workspaces.go)
- [coderd/workspaces_test.go](coderd/workspaces_test.go)
- [codersdk/provisionerdaemons.go](codersdk/provisionerdaemons.go)
- [codersdk/workspacebuilds.go](codersdk/workspacebuilds.go)
- [codersdk/workspaces.go](codersdk/workspaces.go)
- [docs/reference/api/builds.md](docs/reference/api/builds.md)
- [docs/reference/api/organizations.md](docs/reference/api/organizations.md)
- [docs/reference/api/templates.md](docs/reference/api/templates.md)
- [docs/reference/api/workspaces.md](docs/reference/api/workspaces.md)
- [enterprise/coderd/workspaces_test.go](enterprise/coderd/workspaces_test.go)
- [scripts/harbor-coder/README.md](scripts/harbor-coder/README.md)
- [scripts/harbor-coder/harbor_coder/__init__.py](scripts/harbor-coder/harbor_coder/__init__.py)
- [scripts/harbor-coder/harbor_coder/agent.py](scripts/harbor-coder/harbor_coder/agent.py)
- [scripts/harbor-coder/harbor_coder/bootstrap.py](scripts/harbor-coder/harbor_coder/bootstrap.py)
- [scripts/harbor-coder/harbor_coder/client.py](scripts/harbor-coder/harbor_coder/client.py)
- [scripts/harbor-coder/harbor_coder/compare.py](scripts/harbor-coder/harbor_coder/compare.py)
- [scripts/harbor-coder/harbor_coder/environment.py](scripts/harbor-coder/harbor_coder/environment.py)
- [scripts/harbor-coder/install.sh](scripts/harbor-coder/install.sh)
- [scripts/harbor-coder/pyproject.toml](scripts/harbor-coder/pyproject.toml)
- [site/e2e/README.md](site/e2e/README.md)
- [site/e2e/api.ts](site/e2e/api.ts)
- [site/e2e/constants.ts](site/e2e/constants.ts)
- [site/e2e/expectUrl.ts](site/e2e/expectUrl.ts)
- [site/e2e/helpers.ts](site/e2e/helpers.ts)
- [site/e2e/hooks.ts](site/e2e/hooks.ts)
- [site/e2e/playwright.config.ts](site/e2e/playwright.config.ts)
- [site/e2e/proxy.ts](site/e2e/proxy.ts)
- [site/e2e/reporter.ts](site/e2e/reporter.ts)
- [site/e2e/setup/downloadCoderVersions.spec.ts](site/e2e/setup/downloadCoderVersions.spec.ts)
- [site/e2e/setup/preflight.ts](site/e2e/setup/preflight.ts)
- [site/e2e/tests/app.spec.ts](site/e2e/tests/app.spec.ts)
- [site/e2e/tests/deployment/idpOrgSync.spec.ts](site/e2e/tests/deployment/idpOrgSync.spec.ts)
- [site/e2e/tests/externalAuth.spec.ts](site/e2e/tests/externalAuth.spec.ts)
- [site/e2e/tests/organizationMembers.spec.ts](site/e2e/tests/organizationMembers.spec.ts)
- [site/e2e/tests/organizations.spec.ts](site/e2e/tests/organizations.spec.ts)
- [site/e2e/tests/organizations/auditLogs.spec.ts](site/e2e/tests/organizations/auditLogs.spec.ts)
- [site/e2e/tests/organizations/idpGroupSync.spec.ts](site/e2e/tests/organizations/idpGroupSync.spec.ts)
- [site/e2e/tests/organizations/idpRoleSync.spec.ts](site/e2e/tests/organizations/idpRoleSync.spec.ts)
- [site/e2e/tests/outdatedAgent.spec.ts](site/e2e/tests/outdatedAgent.spec.ts)
- [site/e2e/tests/outdatedCLI.spec.ts](site/e2e/tests/outdatedCLI.spec.ts)
- [site/e2e/tests/roles.spec.ts](site/e2e/tests/roles.spec.ts)
- [site/e2e/tests/users/createUserWithPassword.spec.ts](site/e2e/tests/users/createUserWithPassword.spec.ts)
- [site/e2e/tests/webTerminal.spec.ts](site/e2e/tests/webTerminal.spec.ts)
- [site/e2e/tests/workspaces/autoCreateWorkspace.spec.ts](site/e2e/tests/workspaces/autoCreateWorkspace.spec.ts)
- [site/e2e/tests/workspaces/createWorkspace.spec.ts](site/e2e/tests/workspaces/createWorkspace.spec.ts)
- [site/e2e/tests/workspaces/startWorkspace.spec.ts](site/e2e/tests/workspaces/startWorkspace.spec.ts)
- [site/e2e/tests/workspaces/updateWorkspace.spec.ts](site/e2e/tests/workspaces/updateWorkspace.spec.ts)
- [site/src/components/Collapsible/Collapsible.stories.tsx](site/src/components/Collapsible/Collapsible.stories.tsx)
- [site/src/components/Collapsible/Collapsible.tsx](site/src/components/Collapsible/Collapsible.tsx)
- [site/src/components/SettingsHeader/SettingsHeader.stories.tsx](site/src/components/SettingsHeader/SettingsHeader.stories.tsx)
- [site/src/modules/idpSync/ExportPolicyButton.stories.tsx](site/src/modules/idpSync/ExportPolicyButton.stories.tsx)
- [site/src/modules/idpSync/ExportPolicyButton.tsx](site/src/modules/idpSync/ExportPolicyButton.tsx)
- [site/src/modules/idpSync/IdpUnseenClaimWarning.stories.tsx](site/src/modules/idpSync/IdpUnseenClaimWarning.stories.tsx)
- [site/src/modules/idpSync/IdpUnseenClaimWarning.tsx](site/src/modules/idpSync/IdpUnseenClaimWarning.tsx)
- [site/src/pages/AuditPage/AuditPageView.stories.tsx](site/src/pages/AuditPage/AuditPageView.stories.tsx)
- [site/src/pages/ConnectionLogPage/ConnectionLogPageView.stories.tsx](site/src/pages/ConnectionLogPage/ConnectionLogPageView.stories.tsx)
- [site/src/pages/OrganizationSettingsPage/CreateOrganizationPage.tsx](site/src/pages/OrganizationSettingsPage/CreateOrganizationPage.tsx)
- [site/src/pages/OrganizationSettingsPage/CreateOrganizationPageView.stories.tsx](site/src/pages/OrganizationSettingsPage/CreateOrganizationPageView.stories.tsx)

</details>



## Purpose and scope

This page documents the testing infrastructure evidenced by the supplied code: Go server-test harnesses and fixtures, shared test helpers, Playwright browser helpers, and visible leak-detection and repository-output conventions. The supplied contents do not include the implementations of `dbtestutil`, `pty/ptytest`, Storybook tests, GitHub Actions test workflows, or the `scripts/harbor-coder` agent-evaluation code; those areas are identified as gaps rather than described speculatively. [coderd/coderdtest/coderdtest.go:116-182](); [coderd/workspaces_test.go:68-100](); [site/e2e/helpers.ts:46-97](); [.gitignore:28-49]()

Sources: [coderd/coderdtest/coderdtest.go:116-182](); [coderd/workspaces_test.go:68-100](); [site/e2e/helpers.ts:46-97](); [.gitignore:28-49]()

## Go Test Utilities

The shown Go tests use both integration-style server harnesses and direct database fixtures. For example, `TestWorkspacesListSingleAuthorizePrepare` starts a test server with `coderdtest.NewWithDatabase`, seeds a workspace using `dbfake.WorkspaceBuild`, makes one SDK request, and checks the recorded authorization preparation count. [coderd/workspaces_test.go:68-100]()

Sources: [coderd/workspaces_test.go:68-100]()

### `coderdtest` and `dbtestutil` Harnesses

`coderdtest.Options` provides test configuration for server dependencies and behavior. The visible fields include custom authorization, optional in-memory provisioner startup, chat-worker control, and caller-supplied database and pubsub implementations. The options comments discourage overriding the database except when multiple test instances need to share it. [coderd/coderdtest/coderdtest.go:116-182]()

`coderdtest.NewWithDatabase` is used where a test needs both a client and the underlying database. The authorization test creates a user, inserts workspace data through `dbfake.WorkspaceBuild`, and performs a single `client.Workspaces` request; its fixture comment explains that a real provisioner and build are unnecessary for the authorization path being tested. [coderd/workspaces_test.go:68-100]()

The lifecycle-executor test uses `dbtestutil.NewDB` to obtain a database and pubsub, then passes those shared dependencies to two `coderdtest.New` instances. Both instances receive ticks, and the test asserts that their combined statistics contain exactly one workspace transition. The supplied excerpt demonstrates this usage, but does not show the implementation or lifecycle of `dbtestutil.NewDB`. [coderd/autobuild/lifecycle_executor_test.go:92-163]()

| Entity | Role visible in the supplied tests |
|---|---|
| `coderdtest.Options` | Configures server dependencies and test behavior, including `Database`, `Pubsub`, `Authorizer`, and `IncludeProvisionerDaemon`. [coderd/coderdtest/coderdtest.go:116-182]() |
| `coderdtest.NewWithDatabase` | Starts a test server and returns a client and database for fixture setup. [coderd/workspaces_test.go:68-83]() |
| `dbfake.WorkspaceBuild` | Seeds workspace data directly when the tested path does not require provisioning. [coderd/workspaces_test.go:77-83]() |
| `dbtestutil.NewDB` | Supplies shared database and pubsub handles in the multiple-executor test; its implementation is not included. [coderd/autobuild/lifecycle_executor_test.go:92-117]() |
| `coderdtest.New` | Starts test instances using caller-supplied shared database and pubsub dependencies. [coderd/autobuild/lifecycle_executor_test.go:97-117]() |

**Diagram: Test setup entities and request path**

```mermaid
flowchart TD
    test["TestWorkspacesListSingleAuthorizePrepare"] --> harness["coderdtest.NewWithDatabase"]
    options["coderdtest.Options"] --> harness
    harness --> user["coderdtest.CreateFirstUser"]
    harness --> fixture["dbfake.WorkspaceBuild"]
    user --> request["client.Workspaces"]
    fixture --> request
    request --> assertion["RecordingAuthorizer.PrepareCount"]
```

Sources: [coderd/workspaces_test.go:68-100](); [coderd/coderdtest/coderdtest.go:116-182]()

**Diagram: Shared database and pubsub across server instances**

```mermaid
flowchart LR
    test["TestMultipleLifecycleExecutors"] --> newdb["dbtestutil.NewDB"]
    newdb --> database["database"]
    newdb --> pubsub["pubsub"]
    database --> instancea["coderdtest.New clientA"]
    database --> instanceb["coderdtest.New second instance"]
    pubsub --> instancea
    pubsub --> instanceb
    instancea --> tick["AutobuildTicker"]
    instanceb --> tick
    tick --> stats["AutobuildStats channels"]
    stats --> assertion["assert one transition"]
```

Sources: [coderd/autobuild/lifecycle_executor_test.go:92-163](); [coderd/coderdtest/coderdtest.go:172-182]()

### `testutil` Helpers

The supplied tests use `testutil.Context` with `testutil.WaitLong` to bound an API request. The lifecycle-executor test uses `testutil.WaitShort` for a follow-up request. These call sites demonstrate context and wait-duration usage; the `testutil` implementation and the wider helper API are not included. [coderd/workspaces_test.go:85-93](); [coderd/autobuild/lifecycle_executor_test.go:82-90]()

The lifecycle test also imports `testutil` alongside its database and server harnesses. The supplied excerpts do not provide enough information to enumerate or characterize other helpers such as stall detection or memory guards. [coderd/autobuild/lifecycle_executor_test.go:19-39]()

Sources: [coderd/workspaces_test.go:85-93](); [coderd/autobuild/lifecycle_executor_test.go:19-39]()

### `pty/ptytest`

The supplied file contents do not include `pty/ptytest` definitions or call sites. Consequently, this page cannot verify its helper API, PTY lifecycle, synchronization mechanisms, or relationship to agent SSH tests. The repository section outline identifies `pty/ptytest` as part of the testing-infrastructure scope, but no implementation excerpt is available to support further detail.

Sources: No supplied file contents include `pty/ptytest` definitions or call sites.

### `goleak`

`coderd/autobuild/lifecycle_executor_test.go` defines `TestMain` and calls `goleak.VerifyTestMain(m, testutil.GoleakOptions...)`. This establishes package-level goroutine-leak verification for that test package, using the repository’s configured `testutil.GoleakOptions`. The supplied contents do not show those options’ definitions or establish repository-wide `goleak` coverage. [coderd/autobuild/lifecycle_executor_test.go:42-44]()

Sources: [coderd/autobuild/lifecycle_executor_test.go:42-44]()

## Playwright E2E Suite (`site/e2e`)

The supplied `site/e2e/helpers.ts` excerpt defines browser helpers using Playwright’s `Page`, `BrowserContext`, `expect`, and `test` APIs. It also imports the frontend API wrapper and generated types, but the excerpt does not show the Playwright configuration or test-runner setup. [site/e2e/helpers.ts:1-16]()

`login` clears cookies, navigates to `/login`, submits the supplied credentials, waits for the `/workspaces` URL, and checks the rendered page title before recording the current user on the browser context. The title assertion is documented as the synchronization point that ensures the page has mounted after navigation. [site/e2e/helpers.ts:74-107]()

`createWorkspace` opens the template workspace-creation route, supplies a generated name and any requested parameters, optionally handles a GitHub external-auth popup, submits the form, and waits for the workspace page and visible running status. The helper’s comment says it does not wait for the workspace to be running, but the shown implementation does wait for the text `Workspace status: Running` before returning. [site/e2e/helpers.ts:110-177]()

License and Terraform-related helpers conditionally skip tests: `requiresLicense` accounts for `premiumTestsRequired` and the configured `license`; `requiresUnlicensed` skips when a license is present; and `requireTerraformProvisioner` skips when `requireTerraformTests` is false. [site/e2e/helpers.ts:18-29](); [site/e2e/helpers.ts:46-66]()

| Helper | Responsibility |
|---|---|
| `requiresLicense()` | Applies the license-dependent test-skip condition. [site/e2e/helpers.ts:46-55]() |
| `requiresUnlicensed()` | Skips a test when the configured license is non-empty. [site/e2e/helpers.ts:57-59]() |
| `requireTerraformProvisioner()` | Applies the configured Terraform-test skip condition. [site/e2e/helpers.ts:61-66]() |
| `login(page, options)` | Performs browser login and synchronizes on the rendered workspace page. [site/e2e/helpers.ts:79-97]() |
| `currentUser(page)` | Reads the user stored on the Playwright context and errors if `login` was not called. [site/e2e/helpers.ts:99-107]() |
| `createWorkspace(page, template, options)` | Drives template selection, parameter entry, optional external auth, and workspace creation. [site/e2e/helpers.ts:110-177]() |

**Diagram: Playwright helper flow from login to workspace creation**

```mermaid
sequenceDiagram
    participant test["Playwright test"]
    participant login["login"]
    participant page["Page"]
    participant app["Coder web application"]
    participant create["createWorkspace"]

    test->>login: "login(page, options)"
    login->>page: "clear cookies and open /login"
    page->>app: "submit credentials"
    app-->>page: "navigate to /workspaces"
    login->>page: "assert Workspaces - Coder title"
    test->>create: "createWorkspace(page, template, options)"
    create->>page: "open template workspace route"
    create->>page: "fill name and parameters"
    opt "useExternalAuth"
        create->>page: "open GitHub authentication popup"
        page-->>create: "authentication completion"
    end
    create->>page: "submit create workspace"
    page->>app: "run workspace creation flow"
    app-->>page: "show workspace page and running status"
```

Sources: [site/e2e/helpers.ts:74-97](); [site/e2e/helpers.ts:110-177]()

The repository file list names `site/e2e/playwright.config.ts`, `site/e2e/hooks.ts`, and `site/e2e/api.ts`, but their contents are not supplied. Configuration details such as projects, retries, hooks, server startup, and API setup therefore cannot be verified here. [site/e2e/helpers.ts:7-16]()

Sources: [site/e2e/helpers.ts:7-16](); [site/e2e/helpers.ts:46-177]()

## Storybook Tests

The supplied contents do not include Storybook configuration, stories, test files, or test-runner code. The root `.gitignore` does show that `site/storybook-static/` is ignored as generated output, but that entry alone does not establish how Storybook tests are configured or run. [.gitignore:39-49]()

Sources: [.gitignore:39-49]()

## CI Test Actions (GitHub Actions)

The supplied contents do not include GitHub Actions workflow or action definitions, so they do not establish how CI provisions dependencies, selects test suites, or collects reports. The `Makefile` excerpt supplied here covers lines 1–166 and does not show test targets; the available workspace tests show database-backed and server-harness usage, not the CI invocation of those tests. [Makefile:1-166](); [coderd/autobuild/lifecycle_executor_test.go:92-163]()

### Go Test with PostgreSQL Action

The lifecycle-executor test demonstrates a database-backed scenario: it obtains a database and pubsub from `dbtestutil.NewDB`, shares them between two `coderdtest.New` instances, and checks that a tick produces only one transition across both instances. The supplied contents do not include a CI action’s PostgreSQL setup or commands for running this test. [coderd/autobuild/lifecycle_executor_test.go:92-163]()

Sources: [coderd/autobuild/lifecycle_executor_test.go:92-163](); [Makefile:1-166]()

### Database-backed Test Data Flow

```mermaid
flowchart TD
    test["TestMultipleLifecycleExecutors"] --> setup["dbtestutil.NewDB"]
    setup --> database["shared database"]
    setup --> pubsub["shared pubsub"]
    database --> instancea["coderdtest.New clientA"]
    database --> instanceb["coderdtest.New second instance"]
    pubsub --> instancea
    pubsub --> instanceb
    instancea --> tick["AutobuildTicker"]
    instanceb --> tick
    tick --> transition["workspace start transition"]
    transition --> result["assert one transition across stats channels"]
```

Sources: [coderd/autobuild/lifecycle_executor_test.go:92-163]()

### NATS Pubsub Testing

The supplied excerpts do not include NATS pubsub implementation or NATS-specific test cases. They show that `coderdtest.Options` accepts a `pubsub.Pubsub`, and that the multiple-executor test shares a pubsub instance, but do not establish that this instance is NATS-backed. [coderd/coderdtest/coderdtest.go:172-182](); [coderd/autobuild/lifecycle_executor_test.go:92-117]()

Sources: [coderd/coderdtest/coderdtest.go:172-182](); [coderd/autobuild/lifecycle_executor_test.go:92-117]()

### Makefile Test Targets

The supplied `Makefile` excerpt documents the default build goal and several build, release, and generation-related conventions, but does not include test-target definitions. It therefore cannot substantiate test target names or their behavior. [Makefile:1-166]()

Sources: [Makefile:1-166]()

## Storybook and Agent Evaluation Artifacts

The repository file list names `scripts/harbor-coder` modules and `.github/workflows/eval-coder-agents.yaml`, but their contents are not included. The root `.gitignore` confirms that local `scripts/harbor-coder` state, job output, and Python cache or packaging artifacts are ignored; it does not describe agent-evaluation behavior, inputs, orchestration, or CI execution. [.gitignore:62-66]()

Sources: [.gitignore:62-66]()

## Summary: Testing Infrastructure Code Entities and Responsibilities

The diagram maps natural-language testing roles to code symbols visible in the supplied contents. The Go path connects `TestWorkspacesListSingleAuthorizePrepare` and `TestMultipleLifecycleExecutors` to the harness and fixture entities used at their call sites. The browser path connects `login` and `createWorkspace` to the routes and Playwright page operations they drive. [coderd/workspaces_test.go:68-100](); [coderd/autobuild/lifecycle_executor_test.go:92-163](); [site/e2e/helpers.ts:74-177]()

Sources: [coderd/workspaces_test.go:68-100](); [coderd/autobuild/lifecycle_executor_test.go:92-163](); [site/e2e/helpers.ts:74-177]()

**Diagram: Test domains mapped to code entities**

```mermaid
flowchart LR
    subgraph go["Go test harnesses"]
        coderdtest["coderdtest.NewWithDatabase"]
        dbtestutil["dbtestutil.NewDB"]
        dbfake["dbfake.WorkspaceBuild"]
        testutil["testutil.Context"]
        goleak["goleak.VerifyTestMain"]
    end

    subgraph backend["Backend test cases"]
        authztest["TestWorkspacesListSingleAuthorizePrepare"]
        lifecycletest["TestMultipleLifecycleExecutors"]
    end

    subgraph browser["Playwright helpers"]
        login["login"]
        create["createWorkspace"]
    end

    subgraph routes["UI routes"]
        loginroute["/login"]
        workspacesroute["/workspaces"]
        templateRoute["/templates/.../workspace"]
    end

    coderdtest --> authztest
    dbfake --> authztest
    dbtestutil --> lifecycletest
    coderdtest --> lifecycletest
    testutil --> lifecycletest
    goleak --> lifecycletest
    login --> loginroute
    login --> workspacesroute
    create --> templateRoute
```

Sources: [coderd/workspaces_test.go:68-100](); [coderd/autobuild/lifecycle_executor_test.go:42-44](); [coderd/autobuild/lifecycle_executor_test.go:92-163](); [site/e2e/helpers.ts:74-177]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/mcp.go](coderd/mcp.go)
- [coderd/mcp_internal_test.go](coderd/mcp_internal_test.go)
- [coderd/mcp_test.go](coderd/mcp_test.go)
- [codersdk/mcp.go](codersdk/mcp.go)
- [docs/ai-coder/agents/architecture.md](docs/ai-coder/agents/architecture.md)
- [docs/ai-coder/agents/getting-started.md](docs/ai-coder/agents/getting-started.md)
- [docs/ai-coder/agents/index.md](docs/ai-coder/agents/index.md)
- [docs/ai-coder/agents/licensing-usage.md](docs/ai-coder/agents/licensing-usage.md)
- [docs/ai-coder/agents/models.md](docs/ai-coder/agents/models.md)
- [docs/ai-coder/agents/platform-controls/git-providers.md](docs/ai-coder/agents/platform-controls/git-providers.md)
- [docs/ai-coder/agents/platform-controls/index.md](docs/ai-coder/agents/platform-controls/index.md)
- [docs/ai-coder/agents/platform-controls/mcp-servers.md](docs/ai-coder/agents/platform-controls/mcp-servers.md)
- [docs/ai-coder/agents/platform-controls/template-optimization.md](docs/ai-coder/agents/platform-controls/template-optimization.md)
- [docs/ai-coder/agents/tasks-to-chats-migration.md](docs/ai-coder/agents/tasks-to-chats-migration.md)
- [docs/manifest.json](docs/manifest.json)

</details>



## Purpose and scope

This page maps the documentation in `docs/`: how the navigation manifest points to Markdown pages, where to find user and administrator guides, and how the Coder Agents material relates to the codebase. It is a parent-page overview; for details, see [Docs Authoring and Checks](#11.1) and [Admin and User Guide Content](#11.2). [docs/manifest.json:1-29]()

Sources: [docs/manifest.json:1-29]()

---

## Documentation Structure and Manifest

`docs/manifest.json` describes site navigation as route entries with titles, descriptions, paths, and nested children. Some entries also specify icons. The visible beginning of the manifest includes “About,” “Quickstart,” and “Install,” with nested support, template-customization, and deployment topics. [docs/manifest.json:1-29]()[docs/manifest.json:55-69]()

| Manifest field | Role |
|---|---|
| `title` | Route name, such as “About” or “Quickstart.” [docs/manifest.json:5-7]()[docs/manifest.json:25-28]() |
| `description` | Short summary of the route. [docs/manifest.json:5-7]() |
| `path` | Relative path to the Markdown source. [docs/manifest.json:5-8]() |
| `icon_path` | Icon asset path, when present. [docs/manifest.json:5-8]() |
| `children` | Nested routes that organize related pages. [docs/manifest.json:9-21]() |

The manifest is the navigation-level map; the Markdown files provide the page content. Authoring checks and manifest conventions are covered in [Docs Authoring and Checks](#11.1). [docs/manifest.json:1-21]()

### Documentation Manifest Structure

```mermaid
graph TD
    Manifest["docs/manifest.json"] --> Routes["routes"]
    Routes --> Route["route entry"]
    Route --> Title["title"]
    Route --> Description["description"]
    Route --> Path["path"]
    Route --> IconPath["icon_path"]
    Route --> Children["children"]
    Children --> NestedRoute["nested route entry"]
```

Sources: [docs/manifest.json:1-21]()

---

## Docs Authoring and Checks

The manifest connects navigation entries to Markdown sources. The authoring and validation topics—including redirects, style guides, checks, previews, deployment, and offline rendering—are grouped in [Docs Authoring and Checks](#11.1). [docs/manifest.json:1-29]()

Sources: [docs/manifest.json:1-29]()

---

## Offline Documentation

The installation navigation includes an air-gapped deployments guide, which documents disconnected deployment scenarios. The offline documentation renderer and its workflow are covered in [Docs Authoring and Checks](#11.1). [docs/manifest.json:101-121]()

Sources: [docs/manifest.json:101-121]()

---

## Admin and User Guide Content

The manifest’s visible routes point readers to quickstart and installation material, including template customization, deployment planning, prerequisites, and control-plane installation. [docs/manifest.json:25-29]()[docs/manifest.json:55-69]()[docs/manifest.json:101-145]() The Coder Agents guides add user-facing workflow and architecture topics, alongside administrator controls for providers, models, templates, and MCP servers. [docs/ai-coder/agents/index.md:5-11]()[docs/ai-coder/agents/platform-controls/index.md:31-50]()[docs/ai-coder/agents/platform-controls/index.md:93-120]()

For a topic-by-topic map of administration, user workflows, AI coding, and generated references, see [Admin and User Guide Content](#11.2).

Sources: [docs/manifest.json:25-29](), [docs/manifest.json:55-69](), [docs/manifest.json:101-145](), [docs/ai-coder/agents/index.md:5-11](), [docs/ai-coder/agents/platform-controls/index.md:31-50](), [docs/ai-coder/agents/platform-controls/index.md:93-120]()

---

## AI-Related Documentation Structure

The Coder Agents documentation covers the agent’s control-plane architecture, setup, model configuration, and platform controls. [docs/ai-coder/agents/index.md:5-11]()[docs/ai-coder/agents/architecture.md:9-21]()[docs/ai-coder/agents/getting-started.md:29-55]()[docs/ai-coder/agents/models.md:5-10]()[docs/ai-coder/agents/platform-controls/index.md:31-50]() The guides also connect concepts to API surfaces: for example, the MCP server configuration guide describes organization-scoped administration, and `coderd/mcp.go` documents the corresponding list route and handler. [docs/ai-coder/agents/platform-controls/mcp-servers.md:5-19]()[coderd/mcp.go:147-159]()

### AI Documentation Hierarchy

```mermaid
graph TD
    Agents["Coder Agents guide"] --> Architecture["docs/ai-coder/agents/architecture.md"]
    Agents --> GettingStarted["docs/ai-coder/agents/getting-started.md"]
    Agents --> Models["docs/ai-coder/agents/models.md"]
    Agents --> Controls["docs/ai-coder/agents/platform-controls/index.md"]
    Controls --> TemplateOptimization["docs/ai-coder/agents/platform-controls/template-optimization.md"]
    Controls --> MCPServers["docs/ai-coder/agents/platform-controls/mcp-servers.md"]
    Agents --> Migration["docs/ai-coder/agents/tasks-to-chats-migration.md"]
```

Sources: [docs/ai-coder/agents/index.md:1-11](), [docs/ai-coder/agents/architecture.md:1-9](), [docs/ai-coder/agents/getting-started.md:1-7](), [docs/ai-coder/agents/models.md:1-10](), [docs/ai-coder/agents/platform-controls/index.md:1-16](), [docs/ai-coder/agents/platform-controls/template-optimization.md:1-11](), [docs/ai-coder/agents/platform-controls/mcp-servers.md:1-11](), [docs/ai-coder/agents/tasks-to-chats-migration.md:1-11]()

---

## Relation: Natural Language Concepts and Code Entities

These diagrams connect documentation topics to code paths and API symbols. They provide search starting points for moving from a guide’s terminology to implementation.

### Natural Language to Code Entity Bridge: Workspace Access

```mermaid
graph LR
    AgentWorkspaceAccess["agent reaches workspace"] --> ArchitectureGuide["docs/ai-coder/agents/architecture.md"]
    ArchitectureGuide --> SameConnection["same Tailnet tunnel"]
    SameConnection --> WorkspaceDaemon["workspace daemon HTTP API"]
    ArchitectureGuide --> ControlPlaneLoop["control plane agent loop"]
```

Sources: [docs/ai-coder/agents/architecture.md:25-45]()

### Natural Language to Code Entity Bridge: MCP Configuration

```mermaid
graph LR
    MCPAdministration["MCP server configuration"] --> MCPGuide["docs/ai-coder/agents/platform-controls/mcp-servers.md"]
    MCPGuide --> Route["GET /api/v2/organizations/{organization}/mcp-servers"]
    Route --> Handler["API.listMCPServerConfigs"]
    Handler --> SourceFile["coderd/mcp.go"]
    SDK["codersdk.Client.MCPServerOAuth2ConnectURL"] --> OAuthRoute["/api/v2/organizations/{organization}/mcp-servers/{id}/oauth2/connect"]
```

Sources: [docs/ai-coder/agents/platform-controls/mcp-servers.md:5-19](), [coderd/mcp.go:147-159](), [codersdk/mcp.go:12-20]()

---

## Summary

`docs/manifest.json` maps navigation routes to Markdown sources and nested pages; its visible top-level entries include introductory, quickstart, and installation material. [docs/manifest.json:1-29]()[docs/manifest.json:55-69]() The Coder Agents guides cover architecture and platform controls, with API links such as the MCP configuration route documented in `coderd/mcp.go`. [docs/ai-coder/agents/architecture.md:9-21]()[docs/ai-coder/agents/platform-controls/index.md:93-120]()[coderd/mcp.go:147-159]()

For details, see the child pages:

- [Docs Authoring and Checks](#11.1) — Manifest and redirects, style guides, checks, preview and deployment workflows, and offline docs.
- [Admin and User Guide Content](#11.2) — Administrator and user guides, AI coding agent documentation, and generated reference sections.

Sources: [docs/manifest.json:1-29](), [docs/manifest.json:55-69](), [docs/ai-coder/agents/architecture.md:9-21](), [docs/ai-coder/agents/platform-controls/index.md:93-120](), [coderd/mcp.go:147-159]()

---

# Page: Docs Authoring and Checks

# Docs Authoring and Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/docs/DOCS_STYLE_GUIDE.md](.claude/docs/DOCS_STYLE_GUIDE.md)
- [.claude/skills/doc-check/SKILL.md](.claude/skills/doc-check/SKILL.md)
- [.claude/skills/doc-check/output.md](.claude/skills/doc-check/output.md)
- [.claude/skills/doc-check/path-priors.md](.claude/skills/doc-check/path-priors.md)
- [.claude/skills/doc-check/personas/accuracy.md](.claude/skills/doc-check/personas/accuracy.md)
- [.claude/skills/doc-check/personas/consistency.md](.claude/skills/doc-check/personas/consistency.md)
- [.claude/skills/doc-check/personas/coverage.md](.claude/skills/doc-check/personas/coverage.md)
- [.claude/skills/doc-check/personas/language.md](.claude/skills/doc-check/personas/language.md)
- [.claude/skills/doc-check/personas/learner.md](.claude/skills/doc-check/personas/learner.md)
- [.claude/skills/doc-check/personas/structure.md](.claude/skills/doc-check/personas/structure.md)
- [.claude/skills/doc-check/personas/verifier.md](.claude/skills/doc-check/personas/verifier.md)
- [.claude/skills/write-docs/SKILL.md](.claude/skills/write-docs/SKILL.md)
- [.github/.linkspector.yml](.github/.linkspector.yml)
- [.github/workflows/doc-check.yaml](.github/workflows/doc-check.yaml)
- [.vale.ini](.vale.ini)
- [docs/.style/README.md](docs/.style/README.md)
- [docs/.style/content-guidelines.md](docs/.style/content-guidelines.md)
- [docs/.style/style-guide/README.md](docs/.style/style-guide/README.md)
- [docs/.style/style-guide/accessibility-and-inclusion.md](docs/.style/style-guide/accessibility-and-inclusion.md)
- [docs/.style/style-guide/audience-and-scope.md](docs/.style/style-guide/audience-and-scope.md)
- [docs/.style/style-guide/capitalization-and-punctuation.md](docs/.style/style-guide/capitalization-and-punctuation.md)
- [docs/.style/style-guide/editor-setup.md](docs/.style/style-guide/editor-setup.md)
- [docs/.style/style-guide/formatting.md](docs/.style/style-guide/formatting.md)
- [docs/.style/style-guide/numbers-units-and-dates.md](docs/.style/style-guide/numbers-units-and-dates.md)
- [docs/.style/style-guide/procedural-writing.md](docs/.style/style-guide/procedural-writing.md)
- [docs/.style/style-guide/voice-and-tone.md](docs/.style/style-guide/voice-and-tone.md)
- [docs/.style/style-guide/word-choice.md](docs/.style/style-guide/word-choice.md)
- [docs/.style/styles/Coder/AcronymPeriods.yml](docs/.style/styles/Coder/AcronymPeriods.yml)
- [docs/.style/styles/Coder/AmbiguousWords.yml](docs/.style/styles/Coder/AmbiguousWords.yml)
- [docs/.style/styles/Coder/BrandNames.yml](docs/.style/styles/Coder/BrandNames.yml)
- [docs/.style/styles/Coder/ImperativeNegation.yml](docs/.style/styles/Coder/ImperativeNegation.yml)
- [docs/.style/styles/Coder/LGBTQ.yml](docs/.style/styles/Coder/LGBTQ.yml)
- [docs/.style/styles/Coder/README.md](docs/.style/styles/Coder/README.md)
- [docs/AGENTS.md](docs/AGENTS.md)
- [docs/admin/templates/extending-templates/prebuilt-workspaces.md](docs/admin/templates/extending-templates/prebuilt-workspaces.md)
- [docs/images/templates/coder-session-token.png](docs/images/templates/coder-session-token.png)
- [docs/images/templates/upload-create-template-form.png](docs/images/templates/upload-create-template-form.png)
- [docs/images/templates/upload-create-your-first-template.png](docs/images/templates/upload-create-your-first-template.png)
- [docs/images/templates/workspace-apps.png](docs/images/templates/workspace-apps.png)
- [docs/images/user-guides/desktop/coder-desktop-file-sync-add.png](docs/images/user-guides/desktop/coder-desktop-file-sync-add.png)
- [docs/images/user-guides/desktop/coder-desktop-file-sync-conflicts-mouseover.png](docs/images/user-guides/desktop/coder-desktop-file-sync-conflicts-mouseover.png)
- [docs/images/user-guides/desktop/coder-desktop-file-sync-watching.png](docs/images/user-guides/desktop/coder-desktop-file-sync-watching.png)
- [docs/images/user-guides/desktop/coder-desktop-file-sync.png](docs/images/user-guides/desktop/coder-desktop-file-sync.png)
- [docs/images/user-guides/desktop/coder-desktop-workspaces.png](docs/images/user-guides/desktop/coder-desktop-workspaces.png)
- [docs/tutorials/best-practices/scale-coder.md](docs/tutorials/best-practices/scale-coder.md)
- [docs/user-guides/desktop/desktop-connect-sync.md](docs/user-guides/desktop/desktop-connect-sync.md)
- [docs/user-guides/desktop/index.md](docs/user-guides/desktop/index.md)
- [docs/user-guides/workspace-access/port-forwarding.md](docs/user-guides/workspace-access/port-forwarding.md)

</details>



## Purpose and scope

This page describes the documentation authoring and checking mechanisms evidenced by the supplied repository files: the docs manifest and redirect limitations, canonical prose guidance and Vale checks, the `doc-check` skill and its GitHub Actions workflow, docs-preview and deploy workflow references, and the `offlinedocs` package information present in the previous page. The supplied excerpts do not include the manifest, redirects, preview and deploy workflow definitions, `write-docs` skill, or offline renderer package contents, so their implementation details are not inferred here. [docs/.style/style-guide/README.md:1-30]() [.claude/skills/doc-check/SKILL.md:1-24]() [.github/workflows/doc-check.yaml:1-15]()

Sources: [docs/.style/style-guide/README.md:1-30]() [.claude/skills/doc-check/SKILL.md:1-24]() [.github/workflows/doc-check.yaml:1-15]()

## Documentation structure, manifest, and redirects

The supplied excerpts do not include `docs/manifest.json` or `docs/redirects.json`. Their schemas, validation rules, route mapping, and redirect behavior therefore cannot be verified from the available evidence.

The AI documentation-check workflow classifies `docs-preview.yaml`, `deploy-docs.yaml`, and other docs-related workflow files in its `ci_docs` path class. This establishes that changes to those files are treated as documentation-relevant by that workflow; it does not establish how the preview, deployment, manifest, or redirect mechanisms operate. [.github/workflows/doc-check.yaml:88-96]() [.github/workflows/doc-check.yaml:144-156]()

Sources: [.github/workflows/doc-check.yaml:88-96]() [.github/workflows/doc-check.yaml:144-156]()

## Style guidance and prose checks

### Canonical guidance

`docs/.style/style-guide/README.md` identifies itself as the canonical prose style guide and directs contributors to `content-guidelines.md` for decisions about what belongs in the docs. It describes the style-guide pages as policy and says their parentheticals identify whether Vale enforces a rule or whether it is documentation-only. The README also provides guidance for contributors, reviewers, and AI agents. [docs/.style/style-guide/README.md:1-20]()

A clean `make lint/prose` run does not establish that a page follows the complete style guide. The guide documents 91 rules; automated tooling checks 23, with one of those checks not running on published pages. The README describes the remaining rules as requiring readers to apply the guidance themselves. [docs/.style/style-guide/README.md:22-30]()

For product and brand terminology, `word-choice.md` specifies conventions such as capitalizing `Coder`, distinguishing `AI Gateway` as the feature name from `an AI gateway` as an instance, and formatting the Coder CLI as `coder` in inline code. It also distinguishes product names from generic objects such as a workspace, agent, or provisioner. [docs/.style/style-guide/word-choice.md:5-31]() [docs/.style/style-guide/word-choice.md:33-47]()

The accessibility guidance calls for one H1 per page, descending heading levels without skipped levels, and content between a heading and the next heading. It also documents guidance on inclusive language and descriptive link text. [docs/.style/style-guide/accessibility-and-inclusion.md:5-29]() [docs/.style/style-guide/accessibility-and-inclusion.md:92-115]() [docs/.style/style-guide/accessibility-and-inclusion.md:138-144]()

Sources: [docs/.style/style-guide/README.md:1-30]() [docs/.style/style-guide/word-choice.md:5-47]() [docs/.style/style-guide/accessibility-and-inclusion.md:5-29]() [docs/.style/style-guide/accessibility-and-inclusion.md:92-115]() [docs/.style/style-guide/accessibility-and-inclusion.md:138-144]()

### Documented automated checks

The style-guide README lists the following Vale rules and scopes. These are the checks documented in the provided portion of its table; a rule’s presence does not mean it applies to every Markdown file. [docs/.style/style-guide/README.md:32-49]()

| Vale rule | Documented behavior and scope |
|---|---|
| `Coder.AcronymPeriods` | Warns on capitalized acronyms written with periods; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.BrandNames` | Errors on `Hashicorp` casing; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.GerundHeading` | Warns on headings that lead with a gerund; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.ImperativeNegation` | Warns on imperative `don't` usage, such as at the start of a sentence; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.InclusiveLanguage` | Warns on terms including `whitelist`, `blacklist`, `slave`, and `dummy`, with documented exclusions. |
| `Coder.LGBTQ` | Warns on outdated terms such as `preferred pronouns` and `transgendered`; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.Please` | Warns on `please` outside code; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.SelectClick` | Warns on `click` and its inflections; applies under `docs/**`, excluding the style-guide directory. |
| `Coder.OneSentencePerLine` | Checks sentence boundaries mid-line in contributor-facing style files only. |
| `Coder.UnitSpacing` | Warns about spacing between numbers and units, with documented file exclusions. |
| `Coder.StepLength` | Warns when the instruction paragraph of an ordered-list step exceeds 20 words. |
| `Coder.CheckOut` | Warns on `check out` when used as a cross-reference verb rather than in the Git sense. |
| `Coder.AmbiguousWords` | Suggests review of words such as `ensure`, `should`, `since`, and `may`, with documented exclusions. |
| `Coder.USSpelling` | Warns on listed British spelling forms, with documented exclusions. |

The style guide says `Coder.BrandNames` enforces `Hashicorp` casing only; it does not enforce every brand convention in `word-choice.md`. It describes `Coder.ProductTerms` as planned rather than an existing enforcement mechanism. [docs/.style/style-guide/word-choice.md:72-85]() [docs/.style/style-guide/word-choice.md:87-110]()

Sources: [docs/.style/style-guide/README.md:32-49]() [docs/.style/style-guide/word-choice.md:72-110]()

### How guidance maps to tools

The diagram distinguishes the prose policy from the automated rules documented in the repository. It does not imply that Vale enforces every style-guide rule. [docs/.style/style-guide/README.md:1-30]() [docs/.style/style-guide/README.md:32-49]() [docs/.style/style-guide/word-choice.md:5-16]() [docs/.style/style-guide/accessibility-and-inclusion.md:5-29]()

**Diagram: Prose guidance and documented checks**

```mermaid
flowchart LR
    prose["docs/**/*.md"]
    guide["docs/.style/style-guide/README.md"]
    choice["docs/.style/style-guide/word-choice.md"]
    accessibility["docs/.style/style-guide/accessibility-and-inclusion.md"]
    rules["Coder.* Vale rules"]
    prose --> rules
    guide --> choice
    guide --> accessibility
    guide --> rules
```

Sources: [docs/.style/style-guide/README.md:1-30]() [docs/.style/style-guide/README.md:32-49]() [docs/.style/style-guide/word-choice.md:5-16]() [docs/.style/style-guide/accessibility-and-inclusion.md:5-29]()

## AI documentation review: `doc-check`

### Skill responsibilities and review modes

The `doc-check` skill reviews whether docs accurately describe code behavior and whether changed user-facing behavior is documented. It applies to documentation edits as well as code changes: edited docs are themselves part of the review, not evidence that the review has passed. The skill says `docs/.style/` is authoritative for content and prose rules, and that the skill’s instructions do not override those files. [.claude/skills/doc-check/SKILL.md:1-24]()

The skill defines CI review, author self-check, and focused review modes. Its workflow gathers the change, triages changed paths, runs applicable deterministic checks, builds a user-facing change model from code, and runs review personas. The listed deterministic checks include `make lint/emdash`, `make lint/docs-html`, `make lint/docs-manifest`, markdownlint, and Vale; the skill says to run the HTML and manifest checks when `docs/` or `docs/manifest/` changes. [.claude/skills/doc-check/SKILL.md:34-70]() [.claude/skills/doc-check/SKILL.md:73-105]()

The skill names `write-docs` as the counterpart for writing documentation. Its contents were not supplied, so its authoring procedure cannot be described here. [.claude/skills/doc-check/SKILL.md:12-24]()

Sources: [.claude/skills/doc-check/SKILL.md:1-24]() [.claude/skills/doc-check/SKILL.md:34-70]() [.claude/skills/doc-check/SKILL.md:73-105]()

### GitHub Actions trigger and path triage

The workflow is named **AI Documentation Check**. Its listed pull-request events are `opened`, `synchronize`, `labeled`, `ready_for_review`, and `closed`; it also supports manual dispatch with a PR URL. The workflow comments describe a Coder Agent chat session that analyzes a PR and state that access to secrets is required. [.github/workflows/doc-check.yaml:1-15]() [.github/workflows/doc-check.yaml:17-33]()

The review job is gated by the `DOC_CHECK_ENABLED` repository variable and event conditions. It skips draft PRs unless manually dispatched and restricts automatic review to PRs whose head repository is the current repository. Runs for the same PR share a concurrency group and are queued instead of cancelling one another. [.github/workflows/doc-check.yaml:36-64]()

Before path classification, the workflow checks for `DOC_CHECK_CODER_URL` and `DOC_CHECK_CODER_SESSION_TOKEN`. If either is absent, it marks the run to skip and writes a summary explaining that secrets are unavailable. For pull-request events, it then uses `dorny/paths-filter` to classify changed files. [.github/workflows/doc-check.yaml:66-96]()

The visible `nodocs` filter excludes categories including tests, generated output, dependency manifests, build and lint plumbing, styling-only changes, and vendored trees. A separate `ci_docs` filter includes documentation-related workflow files, including `ci.yaml`, `doc-check.yaml`, `deploy-docs.yaml`, and `docs-preview.yaml`. The workflow comments explain that docs-affecting CI is carved back out of the otherwise broad `.github/**` exclusion. [.github/workflows/doc-check.yaml:97-156]()

The supplied workflow excerpt ends during path triage. It does not show the complete decision step or later steps that invoke an agent, post findings, or clean up a review workspace. The skill describes the review responsibilities, but that is distinct from evidence of the workflow’s full execution path. [.github/workflows/doc-check.yaml:158-163]() [.claude/skills/doc-check/SKILL.md:34-43]()

Sources: [.github/workflows/doc-check.yaml:1-15]() [.github/workflows/doc-check.yaml:17-64]() [.github/workflows/doc-check.yaml:66-96]() [.github/workflows/doc-check.yaml:97-156]() [.github/workflows/doc-check.yaml:158-163]() [.claude/skills/doc-check/SKILL.md:34-43]()

### Review flow: natural-language request to code entities

The diagram maps the workflow’s named events, secret variables, path-filter identifiers, and skill file to the review stages they initiate or inform. The available workflow excerpt shows the gates and path-classification setup, but not the full agent invocation and result-posting sequence. [.github/workflows/doc-check.yaml:17-64]() [.github/workflows/doc-check.yaml:66-96]() [.github/workflows/doc-check.yaml:97-156]() [.claude/skills/doc-check/SKILL.md:34-70]() [.claude/skills/doc-check/SKILL.md:87-105]()

**Diagram: `doc-check` review path**

```mermaid
flowchart TD
    pr["pull_request events"]
    dispatch["workflow_dispatch with pr_url"]
    gates["DOC_CHECK_ENABLED and event conditions"]
    secrets["DOC_CHECK_CODER_URL and DOC_CHECK_CODER_SESSION_TOKEN"]
    filter["dorny/paths-filter"]
    nodocs["nodocs filter"]
    ci_docs["ci_docs filter"]
    skill[".claude/skills/doc-check/SKILL.md"]
    triage["path-priors.md and content-guidelines.md"]
    checks["make lint/emdash and docs checks"]
    personas["review personas"]

    pr --> gates
    dispatch --> gates
    gates --> secrets
    secrets --> filter
    filter --> nodocs
    filter --> ci_docs
    filter --> skill
    skill --> triage
    skill --> checks
    skill --> personas
```

Sources: [.github/workflows/doc-check.yaml:17-64]() [.github/workflows/doc-check.yaml:66-96]() [.github/workflows/doc-check.yaml:97-156]() [.claude/skills/doc-check/SKILL.md:34-70]() [.claude/skills/doc-check/SKILL.md:87-105]()

## Docs preview and deployment workflows

The `doc-check` workflow lists `.github/workflows/docs-preview.yaml` and `.github/workflows/deploy-docs.yaml` in its `ci_docs` filter. The supplied files do not include those workflow definitions, so their triggers, path mapping, preview URL format, deployment jobs, and handling of manifest or redirect changes cannot be verified here. [.github/workflows/doc-check.yaml:144-156]()

Sources: [.github/workflows/doc-check.yaml:144-156]()

## Offline documentation renderer

The previous page describes `offlinedocs` as a Next.js application with package scripts for development, building, starting, and exporting. However, the `offlinedocs/package.json` contents were not included in the supplied file excerpts. Its package name, scripts, dependencies, runtime constraints, document-loading behavior, and Markdown rendering pipeline therefore cannot be verified in this revision.

Sources: No supplied file contents establish `offlinedocs` implementation details.

## Documentation authoring and checking at a glance

| Concern | Repository artifact | What the supplied files establish |
|---|---|---|
| Prose policy | `docs/.style/style-guide/README.md` | Canonical prose guide; distinguishes Vale-enforced rules from documentation-only rules. |
| Content scope | `docs/.style/content-guidelines.md` | Identified by the style guide and `doc-check` as the authority for what belongs in docs; its contents were not supplied. |
| Product terminology | `docs/.style/style-guide/word-choice.md` | Documents product-name, generic-term, and brand-name conventions. |
| Accessibility and inclusion | `docs/.style/style-guide/accessibility-and-inclusion.md` | Documents heading structure, inclusive language, and descriptive links. |
| Prose linting | Vale rules listed in the style-guide README | Documents rule names, severities, and selected scopes; does not imply full coverage of the guide. |
| AI review instructions | `.claude/skills/doc-check/SKILL.md` | Defines review modes, deterministic checks, change modeling, and personas. |
| Automated review workflow | `.github/workflows/doc-check.yaml` | Defines triggers, gates, secret checks, concurrency, and visible path classes. |
| Writing skill | `.claude/skills/write-docs/SKILL.md` | Named as the counterpart skill; its contents were not supplied. |
| Preview and deploy | `.github/workflows/docs-preview.yaml`, `.github/workflows/deploy-docs.yaml` | Identified as docs-related workflow paths by `ci_docs`; workflow behavior was not supplied. |
| Manifest and redirects | `docs/manifest.json`, `docs/redirects.json` | Not included in the supplied file contents; schemas and behavior cannot be verified here. |
| Offline documentation renderer | `offlinedocs/package.json` | Mentioned in the previous page, but its contents were not supplied for verification. |

Sources: [docs/.style/style-guide/README.md:1-49]() [docs/.style/style-guide/word-choice.md:5-47]() [docs/.style/style-guide/accessibility-and-inclusion.md:5-29]() [.claude/skills/doc-check/SKILL.md:12-24]() [.claude/skills/doc-check/SKILL.md:34-70]() [.github/workflows/doc-check.yaml:17-64]() [.github/workflows/doc-check.yaml:144-156]()

---

# Page: Admin and User Guide Content

# Admin and User Guide Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/apikey.go](coderd/apikey.go)
- [coderd/apikey/apikey.go](coderd/apikey/apikey.go)
- [coderd/apikey/apikey_test.go](coderd/apikey/apikey_test.go)
- [coderd/apikey_test.go](coderd/apikey_test.go)
- [coderd/x/chatd/chattool/skill.go](coderd/x/chatd/chattool/skill.go)
- [coderd/x/chatd/chattool/skill_test.go](coderd/x/chatd/chattool/skill_test.go)
- [codersdk/apikey.go](codersdk/apikey.go)
- [docs/admin/external-auth.md](docs/admin/external-auth.md)
- [docs/admin/integrations/nix.md](docs/admin/integrations/nix.md)
- [docs/admin/monitoring/notifications/index.md](docs/admin/monitoring/notifications/index.md)
- [docs/admin/networking/index.md](docs/admin/networking/index.md)
- [docs/admin/networking/port-forwarding.md](docs/admin/networking/port-forwarding.md)
- [docs/admin/networking/stun.md](docs/admin/networking/stun.md)
- [docs/admin/networking/workspace-proxies.md](docs/admin/networking/workspace-proxies.md)
- [docs/admin/setup/appearance.md](docs/admin/setup/appearance.md)
- [docs/admin/templates/creating-templates.md](docs/admin/templates/creating-templates.md)
- [docs/admin/templates/extending-templates/process-logging.md](docs/admin/templates/extending-templates/process-logging.md)
- [docs/admin/templates/managing-templates/change-management.md](docs/admin/templates/managing-templates/change-management.md)
- [docs/admin/templates/managing-templates/schedule.md](docs/admin/templates/managing-templates/schedule.md)
- [docs/admin/templates/template-permissions.md](docs/admin/templates/template-permissions.md)
- [docs/admin/users/github-auth.md](docs/admin/users/github-auth.md)
- [docs/admin/users/groups-roles.md](docs/admin/users/groups-roles.md)
- [docs/admin/users/headless-auth.md](docs/admin/users/headless-auth.md)
- [docs/admin/users/idp-sync.md](docs/admin/users/idp-sync.md)
- [docs/admin/users/oidc-auth/google.md](docs/admin/users/oidc-auth/google.md)
- [docs/admin/users/oidc-auth/index.md](docs/admin/users/oidc-auth/index.md)
- [docs/admin/users/oidc-auth/microsoft.md](docs/admin/users/oidc-auth/microsoft.md)
- [docs/admin/users/oidc-auth/refresh-tokens.md](docs/admin/users/oidc-auth/refresh-tokens.md)
- [docs/admin/users/organizations.md](docs/admin/users/organizations.md)
- [docs/admin/users/password-auth.md](docs/admin/users/password-auth.md)
- [docs/admin/users/sessions-tokens.md](docs/admin/users/sessions-tokens.md)
- [docs/ai-coder/agent-relay/claude-code.md](docs/ai-coder/agent-relay/claude-code.md)
- [docs/ai-coder/agent-relay/cursor.md](docs/ai-coder/agent-relay/cursor.md)
- [docs/ai-coder/agent-relay/index.md](docs/ai-coder/agent-relay/index.md)
- [docs/ai-coder/agents/acp-subagents.md](docs/ai-coder/agents/acp-subagents.md)
- [docs/ai-coder/agents/bring-your-own-mcp-servers.md](docs/ai-coder/agents/bring-your-own-mcp-servers.md)
- [docs/ai-coder/agents/extending-agents.md](docs/ai-coder/agents/extending-agents.md)
- [docs/ai-coder/agents/projects.md](docs/ai-coder/agents/projects.md)
- [docs/ai-coder/ai-governance.md](docs/ai-coder/ai-governance.md)
- [docs/ai-coder/best-practices.md](docs/ai-coder/best-practices.md)
- [docs/ai-coder/index.md](docs/ai-coder/index.md)
- [docs/images/best-practice/organizations-architecture.png](docs/images/best-practice/organizations-architecture.png)
- [docs/images/guides/ai-agents/acp-context-popup.png](docs/images/guides/ai-agents/acp-context-popup.png)
- [docs/images/guides/ai-agents/acp-delegation.png](docs/images/guides/ai-agents/acp-delegation.png)
- [docs/images/guides/ai-agents/agent-relay-stack.png](docs/images/guides/ai-agents/agent-relay-stack.png)
- [docs/images/guides/ai-agents/agent-relay-workflow.png](docs/images/guides/ai-agents/agent-relay-workflow.png)
- [docs/install/index.md](docs/install/index.md)
- [docs/install/prepare/licensing.md](docs/install/prepare/licensing.md)
- [docs/install/server/cloud/aws-marketplace.md](docs/install/server/cloud/aws-marketplace.md)
- [docs/install/server/cloud/index.md](docs/install/server/cloud/index.md)
- [docs/install/server/docker.md](docs/install/server/docker.md)
- [docs/install/server/openshift.md](docs/install/server/openshift.md)
- [docs/install/server/rpm.md](docs/install/server/rpm.md)
- [docs/manifest/ai-coder/agents.yml](docs/manifest/ai-coder/agents.yml)
- [docs/reference/feature-stages.md](docs/reference/feature-stages.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [docs/tutorials/best-practices/organizations.md](docs/tutorials/best-practices/organizations.md)
- [docs/tutorials/external-database.md](docs/tutorials/external-database.md)
- [docs/tutorials/faqs.md](docs/tutorials/faqs.md)
- [docs/user-guides/workspace-access/claude-desktop.md](docs/user-guides/workspace-access/claude-desktop.md)
- [docs/user-guides/workspace-access/index.md](docs/user-guides/workspace-access/index.md)
- [docs/user-guides/workspace-access/zed.md](docs/user-guides/workspace-access/zed.md)
- [docs/user-guides/workspace-management.md](docs/user-guides/workspace-management.md)
- [docs/user-guides/workspace-scheduling.md](docs/user-guides/workspace-scheduling.md)
- [enterprise/coderd/workspacebuilds_test.go](enterprise/coderd/workspacebuilds_test.go)

</details>



## Purpose and scope

This page maps the supplied administrator and user documentation for deployment setup, security, templates, users, workspace access, AI coding agents, and reference material. It distinguishes documented workflows from code-level implementation: the available excerpts primarily describe user-facing behavior, while the repository paths identify places to investigate further. [docs/install/index.md:5-20]() [docs/ai-coder/index.md:5-12]() [docs/reference/glossary.md:5-15]()

Sources: [docs/install/index.md:5-20]() [docs/ai-coder/index.md:5-12]() [docs/reference/glossary.md:5-15]()

## Admin setup and security

### Deployment setup

The installation guide presents deployment as a set of paths: try Coder on one machine, install on a chosen platform, plan a team deployment, or upgrade an existing deployment. For a team deployment, it organizes work into planning, preparing prerequisites, installing the control plane, validating the deployment, and operating and maintaining it. [docs/install/index.md:9-20]() [docs/install/index.md:39-53]()

| Admin task | Documentation location | What the guide covers |
|---|---|---|
| Plan topology and size | `docs/install/plan/` | Deployment shape, component placement, sizing, provisioning model, and network position. [docs/install/index.md:55-62]() |
| Prepare dependencies | `docs/install/prepare/` | Hostname and DNS, TLS certificates, PostgreSQL, licensing, and identity-provider application setup. [docs/install/index.md:64-72]() |
| Install the control plane | `docs/install/server/` | Platform-specific installation choices; this phase is required. [docs/install/index.md:74-81]() |
| Validate readiness | `docs/install/validate/` | Hardening and checks that the deployment works and can handle load. [docs/install/index.md:83-89]() |
| Operate a deployment | `docs/install/operate/` | Upgrades, provisioning capacity, scaling, and removal. [docs/install/index.md:91-94]() |

For a quick single-machine deployment, `coder server` can create a `try.coder.app` URL when `CODER_ACCESS_URL` is unset. Coder uses its built-in PostgreSQL database unless `CODER_PG_CONNECTION_URL` is configured; the guide cautions that a deployment relying on the built-in database needs a backup plan. Moving to an external database is possible, but involves stopping Coder and moving the database. [docs/install/index.md:22-37]()

Workspace connectivity is a separate deployment concern. The FAQ explains that a workspace agent must be able to reach the control plane’s `CODER_ACCESS_URL`; if it cannot, a workspace may build without its agent connecting, leaving workspace icons and related services unavailable. [docs/tutorials/faqs.md:129-143]()

Sources: [docs/install/index.md:9-20]() [docs/install/index.md:22-37]() [docs/install/index.md:39-94]() [docs/tutorials/faqs.md:129-143]()

### Security and external authentication

The external-auth guide describes OAuth 2.0 integrations with providers including GitHub, GitLab, Bitbucket, and Azure DevOps. Configuration identifies a provider with `CODER_EXTERNAL_AUTH_0_ID`, supplies its type and OAuth client credentials, and can set a display name and icon. The configured ID is part of the callback path, so it must match the OAuth application’s callback URL. [docs/admin/external-auth.md:5-19]() [docs/admin/external-auth.md:21-43]()

External authentication also supports Git operations from workspaces. For HTTPS Git operations, Coder uses Git’s `GIT_ASKPASS` mechanism to obtain a provider token. Provider selection first considers the providers declared by the workspace template and their host-matching regex; if no declared provider matches and the providers are configured, Coder falls back to matching against deployment providers. SSH Git URLs instead use SSH authentication. [docs/admin/external-auth.md:90-120]() [docs/admin/external-auth.md:123-138]()

The guide identifies the `coder_external_auth` Terraform data source as a way for a template to declare a provider. Within a workspace, `coder external-auth access-token <ID>` provides a CLI route to access its token. [docs/admin/external-auth.md:62-88]()

| Concern | Documented control |
|---|---|
| OAuth provider identity and callback | Set `CODER_EXTERNAL_AUTH_0_ID` consistently with the provider callback path. [docs/admin/external-auth.md:27-43]() |
| Redirect base | `CODER_EXTERNAL_AUTH_0_REDIRECT_URL` can override the base URL, with cautions about preserving the authentication flow’s domain. [docs/admin/external-auth.md:45-60]() |
| Git over HTTPS | External OAuth tokens are injected through `GIT_ASKPASS`; provider resolution is scoped to template declarations before deployment-wide fallback. [docs/admin/external-auth.md:97-120]() |
| Git over SSH | SSH URLs use SSH keys rather than the HTTPS OAuth flow. [docs/admin/external-auth.md:97-100]() |

Sources: [docs/admin/external-auth.md:5-19]() [docs/admin/external-auth.md:21-60]() [docs/admin/external-auth.md:62-88]() [docs/admin/external-auth.md:90-138]()

### User management

The IdP sync guide describes synchronizing Coder groups, roles, and organizations from OpenID Connect claims. It recommends first verifying that the provider sends the required claims, using the documented debug endpoint with an Owner account. Claim names vary by provider; examples include `groups`, `memberOf`, and `roles`. [docs/admin/users/idp-sync.md:10-29]()

Group sync can be configured per organization. Its settings include a claim field, optional regex filter, optional automatic creation of missing groups, and mappings between IdP group names and Coder group IDs. When enabled, provider membership controls the user’s groups, so manual group changes can be overwritten at the next login. [docs/admin/users/idp-sync.md:31-40]() [docs/admin/users/idp-sync.md:42-60]() [docs/admin/users/idp-sync.md:85-122]()

The sessions-and-tokens guide distinguishes automatically refreshed, short-lived session tokens from long-lived API tokens. API tokens can be scoped to operations and constrained with resource allow lists. A token created from another token cannot exceed its parent’s scopes or allow list, and cannot outlive it. [docs/admin/users/sessions-tokens.md:5-29]() [docs/admin/users/sessions-tokens.md:31-35]() [docs/admin/users/sessions-tokens.md:113-123]() [docs/admin/users/sessions-tokens.md:153-167]()

| User-management topic | Documentation location | Main concepts |
|---|---|---|
| Groups and roles | `docs/admin/users/groups-roles.md` | Administrator and organization role guidance; the path is listed in the supplied file inventory. |
| Organizations | `docs/admin/users/organizations.md` | Organization administration; the path is listed in the supplied file inventory. |
| IdP synchronization | `docs/admin/users/idp-sync.md` | OIDC claim mapping and synchronization of groups and roles. [docs/admin/users/idp-sync.md:10-40]() |
| Sessions and API tokens | `docs/admin/users/sessions-tokens.md` | Token lifetime, creation, revocation, scopes, and allow lists. [docs/admin/users/sessions-tokens.md:7-29]() [docs/admin/users/sessions-tokens.md:31-35]() [docs/admin/users/sessions-tokens.md:113-167]() |

Sources: [docs/admin/users/idp-sync.md:10-40]() [docs/admin/users/idp-sync.md:42-60]() [docs/admin/users/idp-sync.md:85-122]() [docs/admin/users/sessions-tokens.md:5-29]() [docs/admin/users/sessions-tokens.md:31-35]() [docs/admin/users/sessions-tokens.md:113-167]() [docs/admin/users/groups-roles.md]() [docs/admin/users/organizations.md]()

### Notifications

Notifications are documented as responses to internal events, including template, user, and workspace events. Delivery options include the dashboard Inbox, SMTP, and webhooks; Premium customers can configure delivery preferences for supported events. [docs/admin/monitoring/notifications/index.md:5-14]() [docs/admin/monitoring/notifications/index.md:16-60]() [docs/admin/monitoring/notifications/index.md:63-69]()

The server settings include `CODER_NOTIFICATIONS_METHOD`, `CODER_NOTIFICATIONS_INBOX_ENABLED`, dispatch timeout, and maximum send attempts. SMTP delivery requires an existing SMTP server, with sender, smarthost, and hello settings documented as required. [docs/admin/monitoring/notifications/index.md:71-80]() [docs/admin/monitoring/notifications/index.md:90-110]()

Sources: [docs/admin/monitoring/notifications/index.md:5-14]() [docs/admin/monitoring/notifications/index.md:16-69]() [docs/admin/monitoring/notifications/index.md:71-80]() [docs/admin/monitoring/notifications/index.md:90-110]()

## Templates and workspace administration

### Template documentation map

The supplied file inventory identifies template guidance for creation, permissions, schedules, and change management. These paths are useful navigation targets; the excerpts provided here do not expose their detailed procedures. [docs/admin/templates/creating-templates.md]() [docs/admin/templates/template-permissions.md]() [docs/admin/templates/managing-templates/schedule.md]() [docs/admin/templates/managing-templates/change-management.md]()

The FAQ illustrates template-level controls using `coder_agent` and `coder_app`: `display_apps` controls which built-in app icons appear, and the `coder_app` `share` option is relevant to path-based app sharing. The FAQ cautions against sharing a web IDE and shows that deployment-level settings are also involved in enabling path-based sharing. [docs/tutorials/faqs.md:87-102]() [docs/tutorials/faqs.md:104-127]()

Sources: [docs/admin/templates/creating-templates.md]() [docs/admin/templates/template-permissions.md]() [docs/admin/templates/managing-templates/schedule.md]() [docs/admin/templates/managing-templates/change-management.md]() [docs/tutorials/faqs.md:87-127]()

### Workspace operations and access

The workspace-management guide describes workspaces as environments for developers or coding agents, created from shared templates. It documents UI and CLI creation, workspace naming rules, filtering, and updates. The CLI examples include `coder create`, `coder show`, and `coder update`; a running workspace is stopped, updated, and started again during an update. [docs/user-guides/workspace-management.md:5-9]() [docs/user-guides/workspace-management.md:13-35]() [docs/user-guides/workspace-management.md:37-50]() [docs/user-guides/workspace-management.md:80-118]()

Workspace-access documentation covers several client paths: browser-based Web Terminal, CLI SSH, generated SSH configuration, VS Code, Cursor, Devin Desktop, Antigravity, Claude Desktop, JetBrains Gateway, and code-server. The CLI’s `coder ssh` uses a deployment-dependent connection path; `coder config-ssh` writes SSH configuration for conventional SSH clients. [docs/user-guides/workspace-access/index.md:13-20]() [docs/user-guides/workspace-access/index.md:22-51]() [docs/user-guides/workspace-access/index.md:94-130]() [docs/user-guides/workspace-access/index.md:132-184]()

For remote commands, the guide notes that SSH exec sends one command string. Local-shell quote removal can therefore change how a command such as `bash -c 'echo ready'` is interpreted. It recommends a heredoc for multi-line scripts or passing a script path as a single argument. [docs/user-guides/workspace-access/index.md:53-70]() [docs/user-guides/workspace-access/index.md:72-86]()

Sources: [docs/user-guides/workspace-management.md:5-9]() [docs/user-guides/workspace-management.md:13-50]() [docs/user-guides/workspace-management.md:80-118]() [docs/user-guides/workspace-access/index.md:13-20]() [docs/user-guides/workspace-access/index.md:22-51]() [docs/user-guides/workspace-access/index.md:53-86]() [docs/user-guides/workspace-access/index.md:94-130]() [docs/user-guides/workspace-access/index.md:132-184]()

## User guides

### Coder Desktop

The supplied file inventory identifies `docs/user-guides/desktop/index.md` as the Coder Desktop guide, but its contents were not included in the excerpts. The glossary describes Coder Desktop as a native application for connecting a machine to workspaces, and defines Coder Connect as the local tunnel that makes workspaces reachable through `workspace-name.coder` hostnames. [docs/reference/glossary.md:122-130]()

Sources: [docs/reference/glossary.md:122-130]() [docs/user-guides/desktop/index.md]()

### Workspace access

The workspace-access guide presents connection methods as template-dependent and points deployment operators to networking documentation for connection types and performance. It documents Web Terminal as a browser-based terminal using xterm.js and WebSocket technology, and describes CLI SSH and SSH configuration as alternative access paths. [docs/user-guides/workspace-access/index.md:5-20]() [docs/user-guides/workspace-access/index.md:37-51]() [docs/user-guides/workspace-access/index.md:94-130]()

IDE guidance includes VS Code desktop and browser-based code-server, Cursor, Devin Desktop, Antigravity, Claude Desktop, and JetBrains IDEs through Gateway. Individual guides are linked from the workspace-access page. [docs/user-guides/workspace-access/index.md:132-180]() [docs/user-guides/workspace-access/index.md:182-184]()

The workspace-management guide complements connection guidance with creation, filtering, updating, and automatic-update behavior. It describes workspace creation from a shared template and provides the `coder create` and `coder show` CLI entry points. [docs/user-guides/workspace-management.md:5-9]() [docs/user-guides/workspace-management.md:13-35]() [docs/user-guides/workspace-management.md:120-127]()

Sources: [docs/user-guides/workspace-access/index.md:5-20]() [docs/user-guides/workspace-access/index.md:37-51]() [docs/user-guides/workspace-access/index.md:94-130]() [docs/user-guides/workspace-access/index.md:132-184]() [docs/user-guides/workspace-management.md:5-9]() [docs/user-guides/workspace-management.md:13-35]() [docs/user-guides/workspace-management.md:120-127]()

## AI Coder documentation

### Coder Agents overview and architecture

The AI Coder overview distinguishes four ways to run coding agents: Coder Agents for self-hosted background work and parallel development; Agent Relay for cloud-hosted agent experiences with execution in self-hosted workspaces; agents integrated into IDEs; and agents installed into workspace templates. [docs/ai-coder/index.md:5-12]()

Coder Agents’ agent loop runs in the control plane, while users interact through the web UI or REST API. Workspace templates can also install terminal-based agents such as Claude Code or Codex through registry modules. [docs/ai-coder/index.md:14-24]() [docs/ai-coder/index.md:44-59]()

**Diagram: AI coding modes mapped to documented components**

```mermaid
flowchart LR
    "Coder Agents" --> "Control plane agent loop"
    "Agent Relay" --> "Workspace worker process"
    "Agents in the IDE" --> "VS Code Cursor Devin Desktop Zed"
    "Agents in workspace templates" --> "coder_agent"
    "AI Governance" --> "AI Gateway"
    "AI Governance" --> "Agent Firewall"
```

Sources: [docs/ai-coder/index.md:7-12]() [docs/ai-coder/index.md:14-20]() [docs/ai-coder/index.md:26-42]() [docs/ai-coder/index.md:44-55]() [docs/ai-coder/index.md:61-72]()

### Context, skills, and MCP

Workspace templates can extend the agent with skills, MCP tools, and ACP subagents. The workspace agent discovers instruction files, skills, and MCP configuration and pushes them to Coder as a context snapshot; chats consume a pinned snapshot rather than scanning the workspace themselves. Existing chats do not silently switch to a newly pushed snapshot; users can refresh context to pin the latest one. [docs/ai-coder/agents/extending-agents.md:5-27]()

The documented scan roots include the workspace working directory, `~/.coder`, `~/.coder/skills`, `~/.claude/plugins/cache`, and additional context sources declared through the agent context sources API. Discovery is shallow: instruction files and `.mcp.json` are read only at the top level of a scan root, while skills are discovered from specified skill containers. MCP servers load only from the workspace working directory. [docs/ai-coder/agents/extending-agents.md:32-49]()

A workspace skill is a directory containing `SKILL.md` and optional supporting files. The documentation names `read_skill` and `read_skill_file` as tools for reading skill instructions and supporting files. [docs/ai-coder/agents/extending-agents.md:66-103]()

**Diagram: Workspace context discovery mapped to documented agent entities**

```mermaid
flowchart LR
    "Workspace filesystem" --> "Workspace agent discovery"
    "AGENTS.md CLAUDE.md .cursorrules" --> "Context snapshot"
    ".mcp.json" --> "Context snapshot"
    "skills/SKILL.md" --> "read_skill"
    "Supporting skill files" --> "read_skill_file"
    "Context snapshot" --> "Chat pinned context"
    "Refresh context" --> "Latest snapshot"
```

Sources: [docs/ai-coder/agents/extending-agents.md:8-27]() [docs/ai-coder/agents/extending-agents.md:32-49]() [docs/ai-coder/agents/extending-agents.md:66-103]()

### AI governance

AI Governance is documented as a Premium feature that includes AI Gateway and Agent Firewall. The guide positions these features for organizations seeking centralized visibility and controls for AI tools, including audit trails, process-level network restrictions, centralized provider authentication, MCP administration, and usage measurement. [docs/ai-coder/ai-governance.md:5-16]() [docs/ai-coder/ai-governance.md:18-29]() [docs/ai-coder/ai-governance.md:31-58]()

The overview contrasts governance with the ways coding agents run: AI Governance adds controls around AI activity, while Coder Agents, Agent Relay, IDE agents, and template-installed agents describe execution and interaction models. [docs/ai-coder/index.md:7-12]() [docs/ai-coder/index.md:61-72]()

Sources: [docs/ai-coder/ai-governance.md:5-16]() [docs/ai-coder/ai-governance.md:18-29]() [docs/ai-coder/ai-governance.md:31-58]() [docs/ai-coder/index.md:7-12]() [docs/ai-coder/index.md:61-72]()

## Generated reference sections

The supplied glossary identifies documentation reference material for the CLI, API, feature stages, and other Coder concepts. For example, it defines the `coder` binary as the CLI used for admin and user operations, and distinguishes Coder Agents from the workspace agent and the Terraform `coder_agent` resource. [docs/reference/glossary.md:5-15]() [docs/reference/glossary.md:104-120]()

The supplied excerpts do not describe how generated reference pages are built. Treat `docs/reference/` as a documentation destination and use its relevant reference pages for exact CLI or API contracts; do not infer a generation pipeline from the user guides alone. [docs/reference/glossary.md:5-6]() [docs/admin/users/sessions-tokens.md:79-82]() [docs/user-guides/workspace-access/index.md:22-35]()

Sources: [docs/reference/glossary.md:5-15]() [docs/reference/glossary.md:104-120]() [docs/admin/users/sessions-tokens.md:79-82]() [docs/user-guides/workspace-access/index.md:22-35]()

## Documentation-to-code landmarks

The docs expose several names that help connect administrator and user workflows to repository entities. `coder_external_auth` is the Terraform data source used by templates to declare external-auth providers; `coder external-auth access-token` is the workspace CLI command documented for retrieving a provider token. The supplied inventory also identifies `coderd/apikey.go`, `coderd/apikey/apikey.go`, and `codersdk/apikey.go` as API-key-related code paths, but their contents are not included here, so implementation behavior should be verified in those files. [docs/admin/external-auth.md:62-88]() [docs/admin/users/sessions-tokens.md:113-148]() [coderd/apikey.go]() [coderd/apikey/apikey.go]() [codersdk/apikey.go]()

**Diagram: User-facing token and external-auth names mapped to repository landmarks**

```mermaid
flowchart LR
    "coder tokens create" --> "API token scopes and allow lists"
    "API token scopes and allow lists" --> "coderd/apikey.go"
    "API token scopes and allow lists" --> "coderd/apikey/apikey.go"
    "API token scopes and allow lists" --> "codersdk/apikey.go"
    "coder_external_auth" --> "Template provider declaration"
    "coder external-auth access-token" --> "Workspace token access"
    "GIT_ASKPASS" --> "HTTPS Git authentication"
```

Sources: [docs/admin/users/sessions-tokens.md:31-35]() [docs/admin/users/sessions-tokens.md:113-167]() [docs/admin/external-auth.md:62-88]() [docs/admin/external-auth.md:90-120]() [coderd/apikey.go]() [coderd/apikey/apikey.go]() [codersdk/apikey.go]()

**Diagram: Admin and user guide topics mapped to named documentation entities**

```mermaid
flowchart TD
    "Deployment setup" --> "docs/install/index.md"
    "OIDC group sync" --> "docs/admin/users/idp-sync.md"
    "External OAuth" --> "CODER_EXTERNAL_AUTH_0_ID"
    "API token restrictions" --> "coder:all and resource:action scopes"
    "Workspace creation" --> "coder create"
    "Workspace access" --> "coder ssh and coder config-ssh"
    "AI context" --> "read_skill and read_skill_file"
    "AI governance" --> "AI Gateway and Agent Firewall"
```

Sources: [docs/install/index.md:5-20]() [docs/admin/users/idp-sync.md:31-40]() [docs/admin/external-auth.md:27-43]() [docs/admin/users/sessions-tokens.md:113-148]() [docs/user-guides/workspace-management.md:25-35]() [docs/user-guides/workspace-access/index.md:37-51]() [docs/user-guides/workspace-access/index.md:94-130]() [docs/ai-coder/agents/extending-agents.md:94-103]() [docs/ai-coder/ai-governance.md:8-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/server.go](cli/server.go)
- [cli/server_test.go](cli/server_test.go)
- [cli/testdata/coder_server_--help.golden](cli/testdata/coder_server_--help.golden)
- [cli/testdata/server-config.yaml.golden](cli/testdata/server-config.yaml.golden)
- [coderd/apidoc/docs.go](coderd/apidoc/docs.go)
- [coderd/apidoc/swagger.json](coderd/apidoc/swagger.json)
- [coderd/coderd.go](coderd/coderd.go)
- [coderd/database/dbauthz/dbauthz.go](coderd/database/dbauthz/dbauthz.go)
- [coderd/database/dbauthz/dbauthz_test.go](coderd/database/dbauthz/dbauthz_test.go)
- [coderd/database/dbgen/dbgen.go](coderd/database/dbgen/dbgen.go)
- [coderd/database/dbmetrics/querymetrics.go](coderd/database/dbmetrics/querymetrics.go)
- [coderd/database/dbmock/dbmock.go](coderd/database/dbmock/dbmock.go)
- [coderd/database/dump.sql](coderd/database/dump.sql)
- [coderd/database/models.go](coderd/database/models.go)
- [coderd/database/querier.go](coderd/database/querier.go)
- [coderd/database/querier_test.go](coderd/database/querier_test.go)
- [coderd/database/queries.sql.go](coderd/database/queries.sql.go)
- [coderd/database/queries/chats.sql](coderd/database/queries/chats.sql)
- [coderd/exp_chats.go](coderd/exp_chats.go)
- [coderd/exp_chats_test.go](coderd/exp_chats_test.go)
- [coderd/x/chatd/chatd.go](coderd/x/chatd/chatd.go)
- [coderd/x/chatd/chatd_internal_test.go](coderd/x/chatd/chatd_internal_test.go)
- [coderd/x/chatd/chatd_test.go](coderd/x/chatd/chatd_test.go)
- [coderd/x/chatd/chattool/skill.go](coderd/x/chatd/chattool/skill.go)
- [coderd/x/chatd/chattool/skill_test.go](coderd/x/chatd/chattool/skill_test.go)
- [coderd/x/chatd/quickgen.go](coderd/x/chatd/quickgen.go)
- [coderd/x/chatd/quickgen_internal_test.go](coderd/x/chatd/quickgen_internal_test.go)
- [coderd/x/chatd/title_override_internal_test.go](coderd/x/chatd/title_override_internal_test.go)
- [codersdk/chats.go](codersdk/chats.go)
- [codersdk/deployment.go](codersdk/deployment.go)
- [docs/admin/integrations/nix.md](docs/admin/integrations/nix.md)
- [docs/ai-coder/agent-relay/claude-code.md](docs/ai-coder/agent-relay/claude-code.md)
- [docs/ai-coder/agent-relay/cursor.md](docs/ai-coder/agent-relay/cursor.md)
- [docs/ai-coder/agent-relay/index.md](docs/ai-coder/agent-relay/index.md)
- [docs/ai-coder/agents/acp-subagents.md](docs/ai-coder/agents/acp-subagents.md)
- [docs/ai-coder/agents/bring-your-own-mcp-servers.md](docs/ai-coder/agents/bring-your-own-mcp-servers.md)
- [docs/ai-coder/agents/extending-agents.md](docs/ai-coder/agents/extending-agents.md)
- [docs/ai-coder/agents/projects.md](docs/ai-coder/agents/projects.md)
- [docs/ai-coder/ai-governance.md](docs/ai-coder/ai-governance.md)
- [docs/ai-coder/best-practices.md](docs/ai-coder/best-practices.md)
- [docs/ai-coder/index.md](docs/ai-coder/index.md)
- [docs/images/guides/ai-agents/acp-context-popup.png](docs/images/guides/ai-agents/acp-context-popup.png)
- [docs/images/guides/ai-agents/acp-delegation.png](docs/images/guides/ai-agents/acp-delegation.png)
- [docs/images/guides/ai-agents/agent-relay-stack.png](docs/images/guides/ai-agents/agent-relay-stack.png)
- [docs/images/guides/ai-agents/agent-relay-workflow.png](docs/images/guides/ai-agents/agent-relay-workflow.png)
- [docs/manifest/ai-coder/agents.yml](docs/manifest/ai-coder/agents.yml)
- [docs/reference/api/chats.md](docs/reference/api/chats.md)
- [docs/reference/api/enterprise.md](docs/reference/api/enterprise.md)
- [docs/reference/api/general.md](docs/reference/api/general.md)
- [docs/reference/api/schemas.md](docs/reference/api/schemas.md)
- [docs/reference/glossary.md](docs/reference/glossary.md)
- [enterprise/cli/testdata/coder_server_--help.golden](enterprise/cli/testdata/coder_server_--help.golden)
- [site/src/api/typesGenerated.ts](site/src/api/typesGenerated.ts)

</details>



## Purpose and scope

This page defines Coder-specific terms and abbreviations and maps product language to code entities. It focuses on names that are useful when searching the repository; the cited definitions and interfaces are starting points for tracing implementation. `coderd` imports many of these subsystems as part of its server wiring. [coderd/coderd.go:45-120]()

Sources: [coderd/coderd.go:45-120]()

---

## Control plane and data access

### `coderd`

`coderd` is the service started by `coder server`. Its API description characterizes it as the service connecting workspaces, provisioners, and users, storing state in Postgres, and serving as the only service that communicates with Postgres. Its server options include database and pubsub dependencies. [coderd/apidoc/swagger.json:1-16]() [coderd/coderd.go:158-173]()

Sources: [coderd/apidoc/swagger.json:1-16]() [coderd/coderd.go:158-173]()

### `dbauthz`

`dbauthz` is an authorization wrapper around `database.Store`. `dbauthz.New` avoids wrapping a store twice; its `querier` expects an authorization actor in the request context and calls the RBAC authorizer before returning data. Missing actors produce `ErrNoActor`; denials are represented by `NotAuthorizedError`, which HTTP layers can map to a 404 so a denied resource is not distinguished from a missing one. [coderd/database/dbauthz/dbauthz.go:32-75]() [coderd/database/dbauthz/dbauthz.go:106-149]()

| Code entity | Meaning |
|---|---|
| `dbauthz.New` | Creates the authorization-wrapped store and prevents double wrapping. [coderd/database/dbauthz/dbauthz.go:120-132]() |
| `authorizeContext` | Reads the actor from context and calls `rbac.Authorizer.Authorize`. [coderd/database/dbauthz/dbauthz.go:138-149]() |
| `NotAuthorizedError` | Wraps RBAC denial information and implements the unauthorized-error interface. [coderd/database/dbauthz/dbauthz.go:37-64]() |

**Diagram: Request actor to protected database operation**

```mermaid
flowchart TD
    Request["API request"] --> Context["Context with RBAC actor"]
    Context --> Wrapper["dbauthz.querier"]
    Wrapper --> Check["authorizeContext"]
    Check --> Authorizer["rbac.Authorizer"]
    Authorizer -->| "Allowed" | Store["Underlying database.Store"]
    Store --> Postgres["PostgreSQL"]
    Authorizer -->| "Denied" | Denial["NotAuthorizedError"]
    Wrapper -->| "Actor absent" | NoActor["ErrNoActor"]
```

Sources: [coderd/database/dbauthz/dbauthz.go:32-75]() [coderd/database/dbauthz/dbauthz.go:106-149]()

### RBAC subject

An RBAC subject is the actor whose permissions are evaluated. The database authorization wrapper retrieves the actor from context; a test subject includes an ID, roles, groups, and a scope. [coderd/database/dbauthz/dbauthz.go:138-149]() [coderd/database/dbauthz/dbauthz_test.go:129-136]()

Sources: [coderd/database/dbauthz/dbauthz.go:138-149]() [coderd/database/dbauthz/dbauthz_test.go:129-136]()

### `database.Store`, sqlc, and query metrics

`database.Store` is the storage interface wrapped by authorization and metrics layers. The generated sqlc querier exposes typed query methods, including workspace activity, chat, prebuild, and AI Gateway operations. `dbmetrics.NewQueryMetrics` wraps a store to record query latency and counts, with route, method, and query labels. [coderd/database/querier.go:14-54]() [coderd/database/dbmetrics/querymetrics.go:32-61]()

Sources: [coderd/database/querier.go:14-54]() [coderd/database/dbmetrics/querymetrics.go:32-61]()

---

## Workspaces and provisioning

### `wsbuilder`

`wsbuilder` is the workspace-building subsystem package wired into `coderd`. The server imports it alongside `wsbuildorchestrator`; these references are useful entry points for tracing workspace build behavior. [coderd/coderd.go:98-104]()

Sources: [coderd/coderd.go:98-104]()

### `provisionerd`

`provisionerd` refers to the provisioning worker subsystem. `coderd` imports `provisionerdserver` and `provisionersdk`, and the database interface includes `AcquireProvisionerJob`, which acquires eligible jobs while avoiding duplicate acquisition through database locking. [coderd/coderd.go:83-86]() [coderd/coderd.go:113-115]() [coderd/database/querier.go:35-41]()

Sources: [coderd/coderd.go:83-86]() [coderd/coderd.go:113-115]() [coderd/database/querier.go:35-41]()

### Prebuilds

Prebuilt workspaces are handled differently from ordinary workspace activity bumps. The activity-bump query excludes system-owned prebuild workspaces; the database interface includes `ClaimPrebuiltWorkspace`; and `coderd` wires the `prebuilds` package. [coderd/database/queries.sql.go:65-71]() [coderd/database/querier.go:87-92]() [coderd/coderd.go:81-85]()

Sources: [coderd/database/queries.sql.go:65-71]() [coderd/database/querier.go:87-92]() [coderd/coderd.go:81-85]()

---

## Networking

### Tailnet and DERP

`tailnet` is Coder’s networking package, imported by `coderd` alongside DERP libraries and metrics. The server also wires tailnet-related health checks. [coderd/coderd.go:38-42]() [coderd/coderd.go:71-73]() [coderd/coderd.go:115-117]()

Sources: [coderd/coderd.go:38-42]() [coderd/coderd.go:71-73]() [coderd/coderd.go:115-117]()

### Workspace proxy

A workspace proxy belongs to Coder’s workspace connectivity and application-routing architecture. `coderd` imports `workspaceapps`, `workspaceconnwatcher`, and `proxyhealth`; these are starting points for tracing application access and proxy health. [coderd/coderd.go:86-87]() [coderd/coderd.go:98-101]()

Sources: [coderd/coderd.go:86-87]() [coderd/coderd.go:98-101]()

---

## AI agents and tools

### `chatd`

`chatd` is the AI chat runtime hosted within `coderd`. Its `Server` handles background processing of pending chats; the implementation imports the chat loop, providers, state, tools, and MCP client packages. The runtime defines pending-chat acquisition, stale-chat recovery, and heartbeat intervals. [coderd/coderd.go:105-108]() [coderd/x/chatd/chatd.go:61-103]() [coderd/x/chatd/chatd.go:154-170]()

Sources: [coderd/coderd.go:105-108]() [coderd/x/chatd/chatd.go:61-103]() [coderd/x/chatd/chatd.go:154-170]()

### MCP (Model Context Protocol)

MCP is the protocol and integration category used for connecting chat agents with MCP servers and tools. The server imports `coderd/mcp`, while the chat runtime imports `mcpclient`; the API schema documents an MCP server OAuth2 callback route. [coderd/coderd.go:76-78]() [coderd/x/chatd/chatd.go:47-53]() [coderd/apidoc/swagger.json:256-263]()

Sources: [coderd/coderd.go:76-78]() [coderd/x/chatd/chatd.go:47-53]() [coderd/apidoc/swagger.json:256-263]()

### Subagent

A subagent is a delegated chat agent. `chatd` defines `defaultSubagentInstruction`, which identifies the chat as a delegated sub-agent and instructs it to complete the task and provide a concise response for its parent agent. [coderd/x/chatd/chatd.go:97-109]()

Sources: [coderd/x/chatd/chatd.go:97-109]()

### Quickgen

`quickgen` is a chat-related code entity in `coderd/x/chatd`; its implementation and tests are in `quickgen.go` and `quickgen_internal_test.go`. The provided file excerpts identify those files but do not show their function-level behavior. [coderd/x/chatd/quickgen.go]() [coderd/x/chatd/quickgen_internal_test.go]()

Sources: [coderd/x/chatd/quickgen.go]() [coderd/x/chatd/quickgen_internal_test.go]()

### Plan mode

Plan mode is a chat-related concept. `chatd` defines a bounded timeout for resolving a per-chat plan path: the lookup dials the workspace agent to read its home directory, and the timeout is set longer than the default agent-dial timeout. [coderd/x/chatd/chatd.go:71-79]()

Sources: [coderd/x/chatd/chatd.go:71-79]()

### Session and thread (AI Gateway)

An AI Gateway **session** records an interaction period, including initiator, providers, models, timestamps, thread count, and token-use summary. `AIBridgeAgenticAction` represents data from one interception, including token usage, thinking, and tool calls. The generated API type identifies a session-thread response for `GET /api/v2/ai-gateway/sessions/{session_id}`. [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:157-179]() [site/src/api/typesGenerated.ts:202-205]()

Sources: [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:157-179]() [site/src/api/typesGenerated.ts:202-205]()

### Reasoning effort

Reasoning effort is an AI model configuration concept in the chat/provider area. The supplied excerpts establish the `chatprovider` package’s use by `chatd`, but do not show a reasoning-effort field or how such a setting is applied. [coderd/x/chatd/chatd.go:43-53]()

Sources: [coderd/x/chatd/chatd.go:43-53]()

---

## AI Gateway and governance

### `aibridge` / AI Gateway

`aibridge` is the AI Gateway implementation integrated into `coderd`. The server imports `coderd/aibridge` and `aibridgedserver`. The generated configuration type includes enablement, concurrency and rate limits, BYOK allowance, budgets, circuit-breaker settings, and content-recording controls. [coderd/coderd.go:49-51]() [site/src/api/typesGenerated.ts:44-92]()

Sources: [coderd/coderd.go:49-51]() [site/src/api/typesGenerated.ts:44-92]()

### BYOK (Bring Your Own Key)

BYOK means allowing a user to supply their own provider key rather than relying only on deployment-configured provider credentials. In the generated API type, `AIBridgeConfig.allow_byok` is the configuration flag for allowing BYOK. [site/src/api/typesGenerated.ts:44-65]()

Sources: [site/src/api/typesGenerated.ts:44-65]()

### Interception

An interception is a recorded AI request/action. `AIBridgeAgenticAction` associates an interception ID with a model, attribution, token usage, optional priced-model information, model thoughts, and tool calls. Configuration can disable recording prompt and reasoning content while retaining interception and token-usage records. [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:86-92]()

Sources: [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:86-92]()

### Entitlements

Entitlements are the licensing and feature-availability subsystem represented by `coderd/entitlements`, which is imported by `coderd`. The supplied excerpts identify package wiring but do not show entitlement computation or individual feature rules. [coderd/coderd.go:64-67]()

Sources: [coderd/coderd.go:64-67]()

---

## Development and command-line terms

### Dogfood

“Dogfood” is included in the repository’s development and deployment vocabulary. The supplied excerpts do not define the term or establish a specific runtime behavior, so consult the repository’s dogfood workflows and image definitions for its intended use.

Sources: [coderd/coderd.go:1-173]()

### Serpent

Serpent is the command framework imported by the server package as `github.com/coder/serpent`. The supplied excerpt establishes the dependency but does not include command-tree definitions or CLI behavior. [coderd/coderd.go:118-121]()

Sources: [coderd/coderd.go:118-121]()

---

## Natural-language terms to code entities

This map connects subsystem names used in documentation and discussion to code identifiers that can be searched in the repository. `coderd` imports these packages as part of server wiring; the other identifiers point to their definitions or generated API representations. [coderd/coderd.go:45-120]() [coderd/x/chatd/chatd.go:154-170]() [coderd/database/dbauthz/dbauthz.go:106-149]()

**Diagram: Coder subsystem names mapped to implementation entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        N1["Control plane"]
        N2["Chat runtime"]
        N3["AI Gateway"]
        N4["Database authorization"]
        N5["Workspace builds"]
        N6["Provisioning workers"]
        N7["Workspace network"]
        N8["Prebuilt workspaces"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        C1["coderd.Options"]
        C2["chatd.Server"]
        C3["coderd/aibridge"]
        C4["dbauthz.querier"]
        C5["coderd/wsbuilder"]
        C6["coderd/provisionerdserver"]
        C7["tailnet"]
        C8["ClaimPrebuiltWorkspace"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    N4 --> C4
    N5 --> C5
    N6 --> C6
    N7 --> C7
    N8 --> C8
```

Sources: [coderd/coderd.go:45-120]() [coderd/x/chatd/chatd.go:154-170]() [coderd/database/dbauthz/dbauthz.go:106-149]() [coderd/database/querier.go:87-92]()

**Diagram: AI chat and AI Gateway vocabulary mapped to code entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural language space"]
        A1["Chat runtime"]
        A2["Delegated subagent"]
        A3["MCP integration"]
        A4["AI interaction session"]
        A5["Recorded interception"]
        A6["BYOK configuration"]
    end

    subgraph CodeEntitySpace["Code entity space"]
        B1["chatd.Server"]
        B2["defaultSubagentInstruction"]
        B3["mcpclient"]
        B4["AIBridgeSession"]
        B5["AIBridgeAgenticAction"]
        B6["AIBridgeConfig.allow_byok"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
```

Sources: [coderd/x/chatd/chatd.go:97-109]() [coderd/x/chatd/chatd.go:154-170]() [coderd/x/chatd/chatd.go:47-53]() [site/src/api/typesGenerated.ts:15-35]() [site/src/api/typesGenerated.ts:44-65]() [site/src/api/typesGenerated.ts:157-179]()