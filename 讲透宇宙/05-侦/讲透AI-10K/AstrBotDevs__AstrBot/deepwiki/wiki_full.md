# Page: Introduction to AstrBot

# Introduction to AstrBot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_zh-TW.md](README_zh-TW.md)
- [README_zh.md](README_zh.md)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [astrbot/core/provider/sources/mirarouter_source.py](astrbot/core/provider/sources/mirarouter_source.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [docs/.vitepress/config.mjs](docs/.vitepress/config.mjs)
- [docs/en/providers/mirarouter.md](docs/en/providers/mirarouter.md)
- [docs/zh/providers/mirarouter.md](docs/zh/providers/mirarouter.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_mirarouter_source.py](tests/test_mirarouter_source.py)

</details>



This page provides a high-level overview of AstrBot, its purpose, architecture, and capabilities. AstrBot is an open-source, all-in-one Agent chatbot platform designed to integrate seamlessly with mainstream instant messaging applications [README.md:41-43](). Developed for Python 3.12+ [README.md:24](), version `4.28.0` [pyproject.toml:3](), it offers a modular, event-driven infrastructure for individuals, developers, and teams building production-ready AI applications [README.md:41-43]().

As a parent page, this document outlines the core pillars of AstrBot. For detailed technical specifications, configuration options, and subsystem guides, please refer to the child pages:
- [What is AstrBot](#1.1) — Explain AstrBot's purpose as a multi-platform AI chatbot framework, key features, and use cases
- [Installation and Deployment](#1.2) — Cover all deployment methods including UV, Docker, desktop apps, and manual installation; Kubernetes manifests in `k8s/`, Docker Compose, GitHub Actions CI/CD in `.github/workflows/`, and build scripts in `scripts/`
- [System Architecture Overview](#1.3) — Describe the layered architecture, core components, and how they interact
- [Supported Platforms and Providers](#1.4) — List all supported messaging platforms and AI providers with their capabilities

---

## 1.1 What is AstrBot

AstrBot bridges instant messaging workflows with modern conversational AI, multimodal models, and autonomous agents [README.md:41-43](). It provides robust abstractions for managing messaging platforms, AI providers, plugins, and sandboxed execution environments [README.md:45-55](). Whether deployed as a personal assistant, team productivity bot, or enterprise knowledge hub, AstrBot standardizes chat events into unified data structures [README.md:41-43]().

For details, see [What is AstrBot](#1.1).

Sources: [README.md:41-55]()

---

## 1.2 Installation and Deployment

AstrBot supports multiple deployment strategies ranging from fast command-line tool installations using `uv` [README.md:71-77]() to production container deployments with Docker [README.md:85-89](), desktop applications [README.md:91-95](), and orchestration via Kubernetes, Docker Compose, and CI/CD pipelines in `.github/workflows/`. Build and helper scripts are located under `scripts/`.

For details, see [Installation and Deployment](#1.2).

Sources: [README.md:59-105](), [pyproject.toml:133-134]()

---

## 1.3 System Architecture Overview

AstrBot follows a modular, layered architecture coordinated by a central lifecycle manager and an event-driven message bus (`EventBus`). Components communicate asynchronously to route events through security filters, agent pipelines, and platform adapters.

### Core System Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInteraction["User Message / Web Dashboard"]
        ServiceOrchestration["Core Service Lifecycle"]
    end
    
    subgraph "CodeEntitySpace"
        Lifecycle["astrbot.core.AstrBotCoreLifecycle"]
        EventBus["astrbot.core.event.EventBus"]
        PluginMgr["astrbot.core.plugin.PluginManager"]
        ProviderMgr["astrbot.core.provider.ProviderManager"]
        PlatformMgr["astrbot.core.platform.PlatformManager"]
    end
    
    UserInteraction --> PlatformMgr
    ServiceOrchestration --> Lifecycle
    Lifecycle --> EventBus
    Lifecycle --> PluginMgr
    Lifecycle --> ProviderMgr
    Lifecycle --> PlatformMgr
```
Sources: [docs/.vitepress/config.mjs:31-32](), [pyproject.toml:3]()

For details, see [System Architecture Overview](#1.3).

---

## 1.4 Supported Platforms and Providers

AstrBot integrates with a wide variety of instant messaging platforms (such as QQ, Telegram, Slack, WeChat Work, and Feishu) [README.md:50]() and AI providers (such as OpenAI, Anthropic, Gemini, Dashscope, and custom OpenAI-compatible endpoints like MiraRouter) [docs/en/providers/mirarouter.md:3-18]().

### Message Flow Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        IncomingMsg["Incoming IM Message"]
        GeneratedResponse["AI Response & Tool Execution"]
    end
    
    subgraph "CodeEntitySpace"
        Adapter["astrbot.core.platform.PlatformAdapter"]
        Event["astrbot.core.event.AstrMessageEvent"]
        Bus["astrbot.core.event.EventBus"]
        Pipeline["astrbot.core.pipeline.PipelineScheduler"]
        Provider["astrbot.core.provider.Provider"]
    end
    
    IncomingMsg --> Adapter
    Adapter --> Event
    Event --> Bus
    Bus --> Pipeline
    Pipeline --> Provider
    Provider --> GeneratedResponse
```
Sources: [pyproject.toml:3](), [docs/en/providers/mirarouter.md:3-18]()

For details, see [Supported Platforms and Providers](#1.4).

---

# Page: What is AstrBot

# What is AstrBot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_zh-TW.md](README_zh-TW.md)
- [README_zh.md](README_zh.md)
- [astrbot/core/provider/sources/mirarouter_source.py](astrbot/core/provider/sources/mirarouter_source.py)
- [docs/.vitepress/config.mjs](docs/.vitepress/config.mjs)
- [docs/en/faq.md](docs/en/faq.md)
- [docs/en/providers/mirarouter.md](docs/en/providers/mirarouter.md)
- [docs/en/use/webui.md](docs/en/use/webui.md)
- [docs/zh/faq.md](docs/zh/faq.md)
- [docs/zh/providers/mirarouter.md](docs/zh/providers/mirarouter.md)
- [docs/zh/use/webui.md](docs/zh/use/webui.md)
- [tests/test_mirarouter_source.py](tests/test_mirarouter_source.py)

</details>



This document provides a technical introduction to AstrBot, explaining its purpose as a multi-platform AI chatbot framework, its core architectural components, data flows, and primary use cases. For detailed information about specific subsystems, refer to subsequent sections such as system initialization [2.1](), configuration [2.2](), platform adapters [4](), LLM providers [5](), plugins [7](), and the dashboard [8]().

Sources: [README.md:41-54]()

## Overview and Purpose

AstrBot is an open-source, all-in-one Agent chatbot framework designed to bridge mainstream instant messaging platforms (such as QQ, WeChat, Telegram, Slack, and Feishu) with AI language model providers (such as OpenAI, Anthropic, Google Gemini, and local LLMs via Ollama) [README.md:41](), [README.md:48](), [README.md:50](). It provides a production-grade conversational AI infrastructure capable of managing multi-turn dialogs, multimodal messages (text, images, voice, files), agentic tool execution, Model Context Protocol (MCP) clients, and retrieval-augmented generation (RAG) [README.md:41](), [README.md:48]().

Architecturally, the framework is event-driven and organized into distinct functional layers: an ingress platform adapter layer, a centralized configuration and routing layer (`ConfigRoutingService`), a multi-stage message processing pipeline (`ProcessStage`), an LLM provider abstraction layer (`ProviderManager`), an extensible plugin ecosystem ("Stars"), and a FastAPI-based web management dashboard [README.md:41-54]().

Sources: [README.md:41-54]()

## System Architecture and Code Entities

AstrBot's architecture decouples platform-specific messaging protocols from core AI logic. The core orchestrator initializes global services, loads configuration parameters from `data/cmd_config.json` (represented in code via `DEFAULT_CONFIG`), and dispatches tasks through the `ConfigRoutingService` and `ProviderManager`.

### Title: AstrBot Core Architecture and System Components
```mermaid
graph TB
    subgraph "Entry Layer"
        CLI["CLICommand<br/>'astrbot'"]
        MainPy["MainScript<br/>main.py"]
        WebDashboard["FastAPIServer<br/>dashboard.server"]
    end
    
    subgraph "Core Orchestration Layer"
        LifecycleMgr["StarAgentLifecycle<br/>LifecycleManager"]
        ConfigSys["ConfigSystem<br/>DEFAULT_CONFIG"]
        ConfigRouting["ConfigRoutingService<br/>ConfigRoutingService"]
    end
    
    subgraph "Provider & Tooling Layer"
        ProviderMgr["ProviderManager<br/>ProviderSources"]
        MCPClient["MCPClient<br/>mcp_client"]
        AgentRunner["AgentRunner<br/>agent_runner"]
        Sandbox["AgentSandbox<br/>shipyard-neo"]
    end
    
    subgraph "Persistence Layer"
        SqliteDB["SqliteDatabase<br/>DB_PATH"]
        MessageHistory["MessageHistoryStore<br/>platform_message_history"]
    end
    
    CLI --> LifecycleMgr
    MainPy --> LifecycleMgr
    WebDashboard --> LifecycleMgr
    
    LifecycleMgr --> ConfigSys
    ConfigSys --> ConfigRouting
    LifecycleMgr --> ProviderMgr
    LifecycleMgr --> MCPClient
    
    ProviderMgr --> AgentRunner
    MCPClient --> AgentRunner
    AgentRunner --> Sandbox
    
    LifecycleMgr --> SqliteDB
    SqliteDB --> MessageHistory
```

This diagram maps natural language system concepts to their concrete code entities:
- **Entry Layer**: The command line tool, `main.py` entrypoint, and FastAPI dashboard server initialize the runtime environment.
- **Core Orchestration Layer**: Manages startup lifecycles (`StarAgentLifecycle`), reads default configurations (`DEFAULT_CONFIG` in `data/cmd_config.json`), and routes profile settings via `ConfigRoutingService`.
- **Provider & Tooling Layer**: Coordinates LLM backends through `ProviderManager`, connects to external tools via `MCPClient`, executes agent reasoning loops through `AgentRunner`, and safely runs code in `AgentSandbox` [README.md:48-52]().
- **Persistence Layer**: Manages asynchronous SQLite database connections (`SqliteDB`) and persistent conversation/message logs (`platform_message_history`).

Sources: [README.md:48-52]()

## Message Processing and Data Flow

Incoming messages traverse a multi-stage pipeline that normalizes payload structures, evaluates security filters, executes agent workflows or plugin commands, and formats responses for outbound transmission.

### Title: Message Processing Pipeline Data Flow
```mermaid
graph LR
    subgraph "Ingress"
        Msg["NativeMessage<br/>PlatformWebhook"]
        Adapter["PlatformAdapter<br/>BaseAdapter"]
    end
    
    subgraph "Dispatch & Routing"
        Router["FastAPIRouter<br/>fastapi.routing"]
        UMOP["UmopConfigRouter<br/>unified_msg_origin"]
    end
    
    subgraph "Processing Pipeline"
        Security["SecurityFilterStage<br/>RateLimiter"]
        Process["ProcessStage<br/>MainAgent"]
        ToolExec["FunctionToolManager<br/>ToolExecution"]
    end
    
    subgraph "Egress & Formatting"
        Decorate["ResultDecorationStage<br/>TTSAndT2I"]
        Send["ResponseStage<br/>SegmentedReply"]
    end
    
    Msg --> Adapter
    Adapter --> Router
    Router --> UMOP
    UMOP --> Security
    Security --> Process
    Process --> ToolExec
    ToolExec --> Process
    Process --> Decorate
    Decorate --> Send
```

This data flow diagram illustrates:
- **Ingress**: Raw platform webhooks or socket events are received and ingested by platform-specific adapters inheriting from `BaseAdapter`.
- **Dispatch & Routing**: FastAPI routes handle incoming webhooks, and `UmopConfigRouter` resolves session isolation and per-user configuration profiles using `unified_msg_origin`.
- **Processing Pipeline**: Events pass through security filters (whitelist checks, rate limiters), enter the main `ProcessStage` agent loop, and invoke tool calls via `FunctionToolManager`.
- **Egress & Formatting**: Output text is decorated (e.g., Markdown-to-image rendering, TTS conversion) in `ResultDecorationStage` and segmented before sending via `ResponseStage`.

Sources: [README.md:41-54]()

## Key Features and Use Cases

AstrBot provides a robust set of capabilities tailored for diverse conversational AI deployments:

| Feature Category | Core Capabilities | Primary Use Cases |
|-----------------|-------------------|-------------------|
| **Multi-Platform Integration** | Supports over 15 instant messaging platforms (QQ, WeChat Work, Feishu, DingTalk, Telegram, Slack, Discord, LINE) via a unified adapter abstraction [README.md:50](). | Deploying unified bots accessible simultaneously across enterprise communication tools and consumer chat apps. |
| **LLM & Provider Abstraction** | Integrates with OpenAI, Anthropic, Gemini, Dashscope, Ollama, and custom endpoints with automatic context compression [README.md:48](). | Building intelligent Q&A assistants, personal companions, and multi-model fallback systems. |
| **Agentic Tools & Sandbox** | Function calling, MCP client integration, local shell sessions, and isolated execution via `AgentSandbox` [README.md:48-52](). | Automating local workflows, running secure code execution tasks, and extending agent capabilities dynamically. |
| **Plugin Ecosystem ("Stars")** | Modular plugin architecture with metadata loading, requirement resolution, hot reload, and marketplace installation [README.md:51](). | Extending functionality with custom commands, third-party API integrations, and specialized mini-apps. |
| **Management Dashboard** | FastAPI-backed web control panel with Vue.js frontend, authentication scopes, provider CRUD, and built-in WebChat UI [README.md:53-54](). | Visually managing configurations, monitoring platform connection status, and interacting via web chat workspaces. |

Sources: [README.md:48-54]()

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/coverage_test.yml](.github/workflows/coverage_test.yml)
- [.github/workflows/dashboard_ci.yml](.github/workflows/dashboard_ci.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/smoke_test.yml](.github/workflows/smoke_test.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/sync-wiki.yml](.github/workflows/sync-wiki.yml)
- [.github/workflows/unit_tests.yml](.github/workflows/unit_tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [astrbot/cli/__main__.py](astrbot/cli/__main__.py)
- [astrbot/cli/commands/__init__.py](astrbot/cli/commands/__init__.py)
- [astrbot/cli/commands/cmd_conf.py](astrbot/cli/commands/cmd_conf.py)
- [astrbot/cli/commands/cmd_init.py](astrbot/cli/commands/cmd_init.py)
- [astrbot/cli/commands/cmd_password.py](astrbot/cli/commands/cmd_password.py)
- [astrbot/cli/commands/cmd_plug.py](astrbot/cli/commands/cmd_plug.py)
- [astrbot/cli/commands/cmd_run.py](astrbot/cli/commands/cmd_run.py)
- [astrbot/cli/utils/__init__.py](astrbot/cli/utils/__init__.py)
- [astrbot/cli/utils/basic.py](astrbot/cli/utils/basic.py)
- [astrbot/cli/utils/plugin.py](astrbot/cli/utils/plugin.py)
- [astrbot/cli/utils/version_comparator.py](astrbot/cli/utils/version_comparator.py)
- [astrbot/core/db/migration/migra_webchat_session.py](astrbot/core/db/migration/migra_webchat_session.py)
- [astrbot/core/utils/t2i/local_strategy.py](astrbot/core/utils/t2i/local_strategy.py)
- [astrbot/core/utils/t2i/network_strategy.py](astrbot/core/utils/t2i/network_strategy.py)
- [astrbot/core/utils/t2i/renderer.py](astrbot/core/utils/t2i/renderer.py)
- [astrbot/core/utils/t2i/template/astrbot_powershell.html](astrbot/core/utils/t2i/template/astrbot_powershell.html)
- [astrbot/core/utils/t2i/template/astrbot_vitepress.html](astrbot/core/utils/t2i/template/astrbot_vitepress.html)
- [astrbot/core/utils/t2i/template/base.html](astrbot/core/utils/t2i/template/base.html)
- [astrbot/core/utils/t2i/template_manager.py](astrbot/core/utils/t2i/template_manager.py)
- [astrbot/dashboard/services/static_file_service.py](astrbot/dashboard/services/static_file_service.py)
- [compose.yml](compose.yml)
- [dashboard/src/components/shared/T2ITemplateEditor.vue](dashboard/src/components/shared/T2ITemplateEditor.vue)
- [k8s/astrbot/00-namespace.yaml](k8s/astrbot/00-namespace.yaml)
- [k8s/astrbot/01-pvc.yaml](k8s/astrbot/01-pvc.yaml)
- [k8s/astrbot/02-deployment.yaml](k8s/astrbot/02-deployment.yaml)
- [k8s/astrbot/03-service-nodeport.yaml](k8s/astrbot/03-service-nodeport.yaml)
- [k8s/astrbot/04-service-loadbalancer.yaml](k8s/astrbot/04-service-loadbalancer.yaml)
- [k8s/astrbot_with_napcat/00-namespace.yaml](k8s/astrbot_with_napcat/00-namespace.yaml)
- [k8s/astrbot_with_napcat/03-service-nodeport.yaml](k8s/astrbot_with_napcat/03-service-nodeport.yaml)
- [k8s/astrbot_with_napcat/04-service-loadbalancer.yaml](k8s/astrbot_with_napcat/04-service-loadbalancer.yaml)
- [scripts/smoke_startup_check.py](scripts/smoke_startup_check.py)
- [tests/test_cli_init.py](tests/test_cli_init.py)
- [tests/test_cli_password.py](tests/test_cli_password.py)
- [tests/test_t2i_local_strategy.py](tests/test_t2i_local_strategy.py)
- [tests/test_t2i_template_manager.py](tests/test_t2i_template_manager.py)
- [tests/unit/test_cli_plugin_utils.py](tests/unit/test_cli_plugin_utils.py)

</details>



This page covers all supported methods for installing and deploying AstrBot, spanning one-click deployments, Docker, Kubernetes, desktop applications, source installation, and more. It details environment setup, initialization flags, Kubernetes manifests, Docker Compose configurations, GitHub Actions CI/CD workflows, and build scripts from the `scripts/` directory. Special emphasis is given to the non-interactive `-y/--yes` flag in the `astrbot init` CLI command to support automated unattended deployments.

---

## Deployment Methods Overview

AstrBot offers versatile deployment options tailored to different user needs and environments. The following diagram maps deployment methods to their intended users and implementation details:

```mermaid
graph TB
    subgraph "CLI-Based Deployments"
        UV_Tool["uv tool install astrbot"] --> UV_CMD["'uv tool install astrbot --python 3.12' (CLI Users)"]
        Manual_Source["Manual Source"] --> GIT_CLONE["'git clone' + 'uv/pip' (Developers)"]
    end

    subgraph "Container Deployments"
        Docker_Compose["Docker Compose"] --> DOCKER_IMAGE["'soulter/astrbot' Docker image (Production)"]
        K8s_Manifests["Kubernetes Manifests"] --> K8s_DIR["'k8s/' directory (Enterprise/Scalable)"]
    end

    subgraph "Desktop & Cloud"
        Desktop_App["Desktop Application"] --> ASTRBOT_DESKTOP["AstrBot-desktop (Desktop Users)"]
        RainYun["RainYun Cloud"] --> RAINYUN_ONECLICK["RainYun One-Click (Managed Hosting)"]
        Launcher["Launcher"] --> ASTRBOT_LAUNCHER["AstrBot Launcher (Desktop Multi-instance)"]
    end

    UV_CMD --> CMD_RUN["astrbot run"]
    GIT_CLONE --> CMD_RUN
    DOCKER_IMAGE --> ContainerRuntime["Docker Container"]
    K8sRuntime["Kubernetes Pod"]

    CMD_RUN --> PYTHON_MAIN["python main.py"]
    ContainerRuntime --> PYTHON_MAIN
    K8s_DIR --> K8sRuntime
    K8sRuntime --> K8s_Deployment_Spec["k8s/astrbot/02-deployment.yaml"]

    subgraph "Code Entities"
        PYTHON_MAIN["main.py"]
    end
```

**Summary of deployment targets:**

- **UV-based CLI Install:** Best for command-line users who want quick native installation with lightweight environment management.
- **Manual Source Install:** Developers downloading source to customize or inspect, installing with Python and package managers.
- **Docker & Docker Compose:** For container-savvy users prioritizing stability and ease of deployment in production-like environments.
- **Kubernetes:** For scalable, cloud-native deployments using supplied manifests; supports both standalone AstrBot and AstrBot integrated with NapCat.
- **Desktop Applications:** Desktop-targeted, user-friendly apps — AstrBot-desktop for standard use and AstrBot Launcher for fast multi-instance isolated usage.
- **RainYun One-Click:** Managed cloud deployment service offering minimal management overhead.

**Sources:**
- [Dockerfile:1-35]()
- [compose.yml:1-20]()

---

## Prerequisites and Environment Validation

All deployment methods lead to an initialization phase (`astrbot init`) that validates the runtime environment, installs necessary dependencies, and creates the expected directory structure.

### System Requirements

| Requirement              | Details                                     | Validation Location                       |
|-------------------------|---------------------------------------------|-----------------------------------------|
| Python Version          | 3.12 or higher (recommended)                 | [Dockerfile:1]()       |
| OS Packages (Docker)    | gcc, build-essential, ffmpeg, git, curl, nodejs, ripgrep | [Dockerfile:4-21]()                       |
| Node.js (Dashboard build) | Version 24.13.0                              | [.github/workflows/dashboard_ci.yml:25]() |
| Package Manager          | `uv` (recommended for CLI installation)     | [Dockerfile:25-30]()   |
| Docker & Docker Compose  | Docker Engine and docker-compose CLI         | [compose.yml]()                          |

### Directory Structure Initialization

The `astrbot init` command creates and ensures the following directory structure, which is essential for configuration, persistent storage, temporary files, plugins, and serving the web dashboard:

- `data/config/` : Stores configuration files
- `data/plugins/` : Plugins installation directory
- `data/temp/` : Temporary runtime files
- `astrbot/dashboard/dist/` : Built Vue.js dashboard assets

This is crucial for runtime correctness and persistence across restarts.

The `astrbot init` command supports a `-y` or `--yes` flag to support automated unattended initialization that skips interactive prompts [astrbot/cli/commands/cmd_init.py:54](). The `initialize_astrbot` function manages root validation and directory creation [astrbot/cli/commands/cmd_init.py:21-50]().

```mermaid
graph LR
    Init["initialize_astrbot (astrbot/cli/commands/cmd_init.py)"] --> ConfigDir["data/config/"]
    Init --> PluginsDir["data/plugins/"]
    Init --> TempDir["data/temp/"]
    Init --> DashboardDist["astrbot/dashboard/dist/"]

    ConfigDir --> UsedBy1["Coverage test workflow"]
    PluginsDir --> UsedBy2["Coverage test workflow"]
    TempDir --> UsedBy3["Coverage test workflow"]
    DashboardDist --> UsedBy4["Docker image build pipeline"]
```

**Sources:**
- [.github/workflows/coverage_test.yml:35-37]()
- [Dockerfile:4-5]()
- [compose.yml:18]()
- [.github/workflows/docker-image.yml:63]()
- [astrbot/cli/commands/cmd_init.py:21-50]()

---

## Containerized Deployment

### Docker and Docker Compose

AstrBot provides a `Dockerfile` based on the official `python:3.12-slim` image. The Dockerfile installs essential OS packages — including compilers (`gcc`), media processing tools (`ffmpeg`), `nodejs` for front-end building, and system libraries [Dockerfile:4-21](). It uses the `uv` Python dependency manager to ensure version-locked environments and package consistency [Dockerfile:25-31]().

Key Dockerfile behaviors:

- Locks dependencies with `uv lock` [Dockerfile:28]()
- Exports requirements to `requirements.txt` [Dockerfile:29]()
- Installs dependencies system-wide with `uv pip install` [Dockerfile:30-31]()
- Copies the project source to `/AstrBot/` [Dockerfile:24]()
- Exposes port `6185` used by the AstrBot WebUI [Dockerfile:33-34]()
- Runs with `CMD ["python", "main.py"]` [Dockerfile:35]()

The `compose.yml` file simplifies running AstrBot in Docker Compose with these features:

- Pulls `soulter/astrbot:latest` image [compose.yml:7]()
- Maps host port `6185` to container for Web UI access [compose.yml:13]()
- Mounts the host directory `./data` as persistent storage `/AstrBot/data` [compose.yml:18]()
- Environment variable example: `TZ=Asia/Shanghai` for timezone configuration [compose.yml:16]()

This setup provides a stable, persistent containerized deployment convenient for long-running production use.

### Kubernetes Manifests (`k8s/`)

AstrBot ships Kubernetes manifest files organized to support two main scenarios:

1. **AstrBot Standalone:**
   - Namespace definition (`k8s/astrbot/00-namespace.yaml`)
   - Persistent volume claim (PVC) for data persistence (`k8s/astrbot/01-pvc.yaml`)
   - Deployment manifest (`k8s/astrbot/02-deployment.yaml`)
   - Services for NodePort and LoadBalancer access (`k8s/astrbot/03-service-nodeport.yaml`, `k8s/astrbot/04-service-loadbalancer.yaml`)

2. **AstrBot with NapCat Add-on:**
   - Similar structure under `k8s/astrbot_with_napcat/` with respective manifests.

Typical Kubernetes resource flow:

```mermaid
graph TD
    Namespace["Namespace Manifest (k8s/astrbot/00-namespace.yaml)"] --> PVC["PersistentVolumeClaim (k8s/astrbot/01-pvc.yaml)"]
    PVC --> Deployment["Deployment (k8s/astrbot/02-deployment.yaml)"]
    Deployment --> NodePortService["NodePort Service (k8s/astrbot/03-service-nodeport.yaml)"]
    Deployment --> LoadBalancerService["LoadBalancer Service (k8s/astrbot/04-service-loadbalancer.yaml)"]

    subgraph "AstrBot Standalone K8s"
        Namespace
        PVC
        Deployment
        NodePortService
        LoadBalancerService
    end

    subgraph "AstrBot with NapCat K8s"
        NamespaceNapCat["Namespace (k8s/astrbot_with_napcat/00-namespace.yaml)"] --> PVCScopeNapCat["PVC (k8s/astrbot_with_napcat/01-pvc.yaml)"]
        PVCScopeNapCat --> DeploymentNapCat["Deployment (k8s/astrbot_with_napcat/02-deployment.yaml)"]
        DeploymentNapCat --> NodePortServiceNapCat["NodePort (k8s/astrbot_with_napcat/03-service-nodeport.yaml)"]
        DeploymentNapCat --> LoadBalancerServiceNapCat["LoadBalancer (k8s/astrbot_with_napcat/04-service-loadbalancer.yaml)"]
    end
```

This setup suits cloud-native, scalable AstrBot deployments with flexible network exposure.

**Sources:**
- [compose.yml:1-20]()
- [Dockerfile:1-34]()

---

## Manual and UV Installation

### UV Installation

`uv` is a lightweight Python toolchain manager recommended for AstrBot CLI users aiming for a fast setup.

Standard installation commands:

```bash
uv tool install astrbot --python 3.12
astrbot init   # First-time environment initialization
astrbot run
```

The Dockerfile [Dockerfile:25-30]() exemplifies the internal use of `uv`:

- `uv lock` and `uv export` generate a frozen requirements.txt
- Dependencies installed system-wide with `uv pip install`
- Additional packages installed include `socksio`, `uv`, and `pilk`

`astrbot init` prepares the environment, creates necessary folders, and validates the setup.

The `-y`/`--yes` flag allows `astrbot init` to run unattended, skipping user prompts and enabling automated CI/CD deployments [astrbot/cli/commands/cmd_init.py:54](). The `initialize_astrbot` function handles the core logic for creating directories and initializing configuration [astrbot/cli/commands/cmd_init.py:21-50]().

### Manual Source Installation and CLI Usage

Developers and advanced users can clone the repository and run AstrBot manually:

```bash
git clone https://github.com/AstrBotDevs/AstrBot.git
cd AstrBot
uv tool install astrbot --python 3.12  # or pip install -e .
astrbot init
astrbot run
```

The CLI commands include:

| Command         | Purpose                                         |
|-----------------|------------------------------------------------|
| `astrbot init`  | Initialize directories, configuration, plugins (supports `-y/--yes`) [astrbot/cli/commands/cmd_init.py:54]() |
| `astrbot run`   | Start the AstrBot server and services           |
| `uv tool upgrade astrbot --python 3.12` | Upgrade the AstrBot package |

**Sources:**
- [Dockerfile:25-30]()
- [astrbot/cli/commands/cmd_init.py:21-54]()
- [.github/workflows/coverage_test.yml:27-31]()

---

## Dashboard Provisioning System

AstrBot includes a Vue.js-based web dashboard located in the `dashboard/` directory. The dashboard requires building before deployment as its static assets are served by the backend.

### Build and Deployment Process

- **Build Environment:** Uses Node.js 24.13.0 and pnpm 10.28.2 installed and configured in CI workflows [.github/workflows/dashboard_ci.yml:18-27]().
- **Build commands:** `pnpm install --frozen-lockfile` and `pnpm run build` [.github/workflows/dashboard_ci.yml:32-33](), [.github/workflows/docker-image.yml:56-57]().
- **Version Injection:** The current commit SHA or release tag is written to `dist/assets/version`, enabling dashboard version display [.github/workflows/dashboard_ci.yml:40](), [.github/workflows/release.yml:71]().

After building, the output is copied into the package directory at `astrbot/dashboard/dist/` so that the backend serves the dashboard content [Dockerfile:34](), ensuring the UI is shipped with the service binary.

### Automatic Upload to Cloudflare R2

During official releases, the dashboard artifacts and core packages are uploaded to Cloudflare R2 storage to serve as the source for automatic updates and downloads. This is coordinated through the `release.yml` GitHub Actions workflow [.github/workflows/release.yml:90-122]().

The release pipeline archives and uploads:

- Dashboard build `.zip`
- Core source `.zip`

**Sources:**
- [.github/workflows/dashboard_ci.yml:18-43]()
- [.github/workflows/docker-image.yml:48-64]()
- [.github/workflows/release.yml:65-72]()
- [.github/workflows/release.yml:90-122]()
- [Dockerfile:34]()

---

## Update and CI/CD Infrastructure

AstrBot leverages GitHub Actions for continuous integration, automated release building, and distribution.

### Docker Image CI/CD (`docker-image.yml`)

- Builds multi-platform Docker images (`linux/amd64` and `linux/arm64`) [.github/workflows/docker-image.yml:111]()
- Pushes images to Docker Hub and GitHub Container Registry (GHCR) if credentials are available [.github/workflows/docker-image.yml:79-91](), [.github/workflows/docker-image.yml:107-114]()
- Supports two jobs:
  - `build-nightly-image`: runs daily, triggered by cron, checks for commits in last 24h [.github/workflows/docker-image.yml:8-45]()
  - `build-release-image`: triggered on git tag pushes & manual dispatch [.github/workflows/docker-image.yml:118-120]()

### Dashboard CI Workflow (`dashboard_ci.yml`)

- Builds the Vue dashboard on pushes to master or PRs [.github/workflows/dashboard_ci.yml:1-61]()
- Archives the dashboard for upload and release [.github/workflows/dashboard_ci.yml:41]()

### Release Workflow (`release.yml`)

- Publishes the PyPI package, GitHub release assets, and uploads to Cloudflare R2 [.github/workflows/release.yml:1-265]()
- Includes dashboard build, core package archive, and asset upload [.github/workflows/release.yml:65-82]()

### Testing and Coverage (`coverage_test.yml`)

- Runs automated test suite with coverage on master branch pushes & PRs [.github/workflows/coverage_test.yml:1-45]()

```mermaid
graph TD
    subgraph "CI/CD Pipelines"
        DockerCI["docker-image.yml"]
        DashBuild["dashboard_ci.yml"]
        Release["release.yml"]
        TestCoverage["coverage_test.yml"]
    end

    Release -- "Publish to PyPI" --> PyPI["PyPI Package"]
    Release -- "Upload to GitHub Release Assets" --> GitHubAssets["GitHub Release Assets"]
    Release -- "Upload to Cloudflare R2 Storage" --> R2Storage["Cloudflare R2"]

    DockerCI -- "Push Docker Images" --> DockerImages["DockerHub/GHCR Images"]
    DashBuild -- "Build Dashboard" --> DashArtifact["Dashboard Build Artifact"]

    subgraph Triggers
        PushTag["Push Tag (v*)"]
        DailySched["Daily Cron"]
        ManualTrigger["Manual Dispatch"]
        PushMaster["Push master"]
        PullRequest["Pull Request"]
    end

    PushTag --> Release
    PushTag --> DockerCI
    DailySched --> DockerCI
    ManualTrigger --> Release
    ManualTrigger --> DockerCI
    PushMaster --> DashBuild
    PushMaster --> TestCoverage
    PullRequest --> DashBuild
    PullRequest --> TestCoverage
```

**Sources:**
- [.github/workflows/docker-image.yml:1-206]()
- [.github/workflows/dashboard_ci.yml:1-61]()
- [.github/workflows/release.yml:1-265]()
- [.github/workflows/coverage_test.yml:1-45]()

---

## Deployment Environment Variables and Build Scripts

| Environment Variable        | Purpose                                         | Usage Location                          |
|----------------------------|-------------------------------------------------|---------------------------------------|
| `TESTING`                  | Used in CI to skip production initializations    | [.github/workflows/coverage_test.yml:38]() |
| `TZ`                       | Set timezone inside container (e.g., `Asia/Shanghai`) | [compose.yml:16]()                        |
| `ZHIPU_API_KEY`            | API key for LLM-based testing in CI               | [.github/workflows/coverage_test.yml:39]() |
| `DOCKER_HUB_USERNAME`      | DockerHub username for pushing images             | [.github/workflows/docker-image.yml:16]() |
| `GHCR_OWNER`               | GitHub Container Registry owner                    | [.github/workflows/docker-image.yml:18]() |
| `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` | Credentials for Cloudflare R2 storage upload | [.github/workflows/release.yml:26-28]() |
| `DASHBOARD_INITIAL_PASSWORD_ENV` | Environment variable for setting initial dashboard password | [astrbot/cli/commands/cmd_init.py:8]() |

### Build and Utility Scripts

- **Dockerfile:** Defines the tuned container build environment for AstrBot core [Dockerfile:1-35]().
- **Dashboard build scripts:** Controlled via `dashboard/package.json` with `pnpm run build` executed in CI [.github/workflows/dashboard_ci.yml:30-33]().
- **Smoke test script:** `scripts/smoke_startup_check.py` verifies basic application startup and readiness in test pipelines [scripts/smoke_startup_check.py:1-20]().

**Sources:**
- [.github/workflows/coverage_test.yml:38-39]()
- [compose.yml:16]()
- [.github/workflows/docker-image.yml:16-18]()
- [.github/workflows/release.yml:26-28]()
- [astrbot/cli/commands/cmd_init.py:8]()
- [Dockerfile:1-35]()
- [.github/workflows/dashboard_ci.yml:30-33]()
- [scripts/smoke_startup_check.py:1-20]()

---

# Summary

AstrBot supports comprehensive installation and deployment mechanisms ranging from one-click CLI installs with `uv`, Docker containerization with Compose, Kubernetes manifests for cloud scalability, to desktop applications and cloud-managed deployments. The `astrbot init` command with its unattended mode enables automated environment preparation suited for CI/CD pipelines. The dashboard build and release workflows are tightly integrated into GitHub Actions and cloud artifact storage for seamless updates and distribution. This modular infrastructure enables AstrBot to be reliably deployed in diverse usage contexts, from individual users to enterprise environments.

---

**References:**  
- [Dockerfile:1-35]()  
- [compose.yml:1-20]()  
- [astrbot/cli/commands/cmd_init.py:1-54]()  
- [.github/workflows/docker-image.yml:1-206]()  
- [.github/workflows/dashboard_ci.yml:1-61]()  
- [.github/workflows/release.yml:1-265]()  
- [.github/workflows/coverage_test.yml:1-45]()  
- [scripts/smoke_startup_check.py:1-20]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/__init__.py](astrbot/core/__init__.py)
- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [main.py](main.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



This page provides a comprehensive technical overview of the AstrBot architecture, detailing its layered design, core components, data flow, key classes, and execution pipelines. AstrBot is implemented in Python (requiring Python 3.10+, validated in `main.py` at [main.py:62-64]()) and leverages asynchronous programming using `asyncio` for concurrent platform message handling and AI provider requests.

For detailed information about specific subsystems, refer to:
- Application lifecycle and component initialization: [2.1]()
- Configuration system internals: [2.2]()
- Message processing pipeline stages: [3]()
- Platform adapter implementations: [4]()
- LLM provider system: [5]()
- Agent and Tool execution: [6]()
- Plugin system architecture: [7]()

---

## Architectural Layers

AstrBot enforces strict separation of concerns through a four-tier layered architecture.

Title: "AstrBot Layered Architecture"
```mermaid
%% Title: AstrBot Layered Architecture
graph TB
    subgraph "UserInterfaceLayer" ["User Interface Layer"]
        CLI["CLI<br/>(main.py)"]
        Dashboard["Web Dashboard<br/>(FastAPI + Vue.js)"]
        WebChat["Built-in ChatUI<br/>(WebChatAdapter)"]
    end
    
    subgraph "PlatformIntegrationLayer" ["Platform Integration Layer"]
        PlatformManager["PlatformManager"]
        Adapters["Platform Adapters<br/>(aiocqhttp, wechaty, lark-oapi, etc.)"]
    end
    
    subgraph "CoreApplicationLayer" ["Core Application Layer"]
        CoreLifecycle["AstrBotCoreLifecycle"]
        EventBus["EventBus"]
        PipelineScheduler["PipelineScheduler"]
        Context["Context API"]
        UmopRouter["UmopConfigRouter"]
    end
    
    subgraph "ServiceLayer" ["Service Layer"]
        ProviderMgr["ProviderManager"]
        PluginMgr["PluginManager"]
        ConvMgr["ConversationManager"]
        PersonaMgr["PersonaManager"]
        KBMgr["KnowledgeBaseManager"]
        ToolMgr["FunctionToolManager"]
        CronMgr["CronJobManager"]
        SubAgentOrch["SubAgentOrchestrator"]
    end
    
    subgraph "DataLayer" ["Data Layer"]
        DB["SQLite DB<br/>(SQLiteDatabase)"]
        ConfigFiles["Configuration Files<br/>(data/config/)"]
        FileStore["File Storage<br/>(data/, temp/)"]
    end
    
    CLI --> CoreLifecycle
    Dashboard --> CoreLifecycle
    WebChat --> PlatformManager
    
    PlatformManager --> CoreLifecycle
    Adapters --> PlatformManager
    
    CoreLifecycle --> EventBus
    CoreLifecycle --> PipelineScheduler
    CoreLifecycle --> Context
    CoreLifecycle --> UmopRouter
    
    EventBus --> PipelineScheduler
    Context --> ProviderMgr
    Context --> PluginMgr
    Context --> ConvMgr
    Context --> PersonaMgr
    Context --> KBMgr
    Context --> ToolMgr
    Context --> CronMgr
    Context --> SubAgentOrch
    
    ProviderMgr --> DB
    ConvMgr --> DB
    KBMgr --> DB
    CronMgr --> DB
    
    CoreLifecycle --> ConfigFiles
    Dashboard --> ConfigFiles
```

**Explanation:**

- **User Interface Layer**: Consists of the CLI (`main.py`) for system startup, the Web Dashboard powered by FastAPI with a Vue.js frontend, and the built-in WebChat adapter.
- **Platform Integration Layer**: Governed by `PlatformManager`, which oversees various protocol adapters for messaging platforms (QQ, Telegram, WeChat, Lark, DingTalk, Slack, etc.).
- **Core Application Layer**: The central nervous system containing `AstrBotCoreLifecycle`, an asynchronous `EventBus`, a multi-stage `PipelineScheduler`, and the `Context` API exposed to plugins. The `UmopConfigRouter` handles session-based configuration routing.
- **Service Layer**: Comprises domain-specific managers including `ProviderManager`, `PluginManager`, `ConversationManager`, `PersonaManager`, `KnowledgeBaseManager`, `FunctionToolManager`, `CronJobManager`, and `SubAgentOrchestrator`.
- **Data Layer**: Houses persistent storage via SQLite (`SQLiteDatabase`), configuration files, and attachment/temporary storage directories.

Sources: [astrbot/core/core_lifecycle.py:51-65](), [astrbot/core/star/context.py:123-170](), [astrbot/core/__init__.py:33-43](), [main.py:125-127](), [astrbot/dashboard/server.py:173-198]()

---

## Core Components

### AstrBotCoreLifecycle

`AstrBotCoreLifecycle` acts as the primary system orchestrator, managing startup, component initialization, runtime event coordination, and orderly shutdowns [astrbot/core/core_lifecycle.py:51-57]().

| Responsibility | Implementation Summary |
| :--- | :--- |
| **Component Initialization** | Initializes core managers (`ProviderManager`, `PlatformManager`, `PluginManager`, `ConversationManager`, `PipelineScheduler`, `EventBus`) within `initialize()` [astrbot/core/core_lifecycle.py:158-200]() |
| **Database Management** | Interfaces with `BaseDatabase` for SQLite operations and executes automated schema migrations via `migra` [astrbot/core/core_lifecycle.py:26](), [astrbot/core/core_lifecycle.py:161-162]() |
| **Configuration Routing** | Manages `UmopConfigRouter` for message-origin-based configuration profile isolation [astrbot/core/core_lifecycle.py:38](), [astrbot/core/core_lifecycle.py:166]() |
| **Subagent Orchestration** | Controls `SubAgentOrchestrator` for multi-agent workflows and delegated task execution [astrbot/core/core_lifecycle.py:99-116]() |
| **Temporary Files Cleanup** | Runs `TempDirCleaner` to prune expired temporary files and attachments [astrbot/core/core_lifecycle.py:45-46](), [astrbot/core/core_lifecycle.py:66]() |
| **Proxy Environment Setup** | Configures system HTTP/HTTPS and `no_proxy` environment variables based on configuration [astrbot/core/core_lifecycle.py:70-98]() |

Sources: [astrbot/core/core_lifecycle.py:51-200]()

---

### Manager Components and Context API

AstrBot structures internal functionality across modular manager classes. The `Context` class binds these managers together and exposes them as a unified API to plugins.

Title: "Bridge between Code Entities and Natural Language Space"
```mermaid
%% Title: Bridge between Code Entities and Natural Language Space
graph LR
    subgraph "ProviderManagerEntity" ["ProviderManager"]
        PM_Insts["provider_insts<br/>(list[Provider])"]
        PM_Map["inst_map<br/>(dict[str, Providers])"]
        PM_Tools["llm_tools<br/>(dict)"]
        PM_PersonaMgr["persona_mgr<br/>(PersonaManager)"]
    end
    
    subgraph "PlatformManagerEntity" ["PlatformManager"]
        PLM_Insts["platform_insts<br/>(list[Platform])"]
    end
    
    subgraph "PluginManagerEntity" ["PluginManager"]
        PM_StarMap["star_map<br/>(dict)"]
        PM_Registry["star_registry<br/>(list)"]
        PM_Updater["_updater<br/>(_PluginUpdater)"]
    end
    
    subgraph "ContextEntity" ["Context"]
        Ctx_PM["provider_manager<br/>(ProviderManager)"]
        Ctx_CM["conversation_manager<br/>(ConversationManager)"]
        Ctx_KB["kb_manager<br/>(KnowledgeBaseManager)"]
        Ctx_CR["cron_manager<br/>(CronJobManager)"]
        Ctx_DB["_db<br/>(BaseDatabase)"]
        Ctx_Config["_config<br/>(AstrBotConfig)"]
        Ctx_EventQueue["_event_queue<br/>(asyncio.Queue)"]
        Ctx_ACM["astrbot_config_mgr<br/>(AstrBotConfigManager)"]
        Ctx_SubAgentOrch["subagent_orchestrator<br/>(SubAgentOrchestrator)"]
    end
    
    Core["AstrBotCoreLifecycle"] --> ProviderManagerEntity
    Core --> PlatformManagerEntity
    Core --> PluginManagerEntity
    Core --> ContextEntity
```

- **`ProviderManager`**: Manages all active LLM, STT, TTS, Embedding, and Rerank provider instances [astrbot/core/provider/manager.py:33-84]().
- **`PlatformManager`**: Controls lifecycle and communication for loaded messaging platform adapters [astrbot/core/platform/manager.py]().
- **`PluginManager`**: Handles loading, hot reloading, requirement installation, and state transitions for custom plugins (Stars) [astrbot/core/star/star_manager.py:191-215]().
- **`Context`**: Encapsulates access to core managers, databases, and configuration, offering high-level helper functions like `llm_generate()` for plugin developers [astrbot/core/star/context.py:123-170]().

Sources: [astrbot/core/star/context.py:123-170](), [astrbot/core/provider/manager.py:33-84](), [astrbot/core/star/star_manager.py:191-215]()

---

## Message Processing Pipeline

Incoming messages are processed asynchronously through a staged pipeline managed by `PipelineScheduler` [astrbot/core/pipeline/scheduler.py:18-34]().

Title: "Message Processing Pipeline"
```mermaid
%% Title: Message Processing Pipeline
graph TD
    A[Platform Adapters] --> B(Event Queue)
    B --> C{PipelineScheduler.execute()}
    C --> D[Stage 1: Security and Filtering]
    D --> E[Stage 2: Main Agent Processing]
    E --> F[Stage 3: Result Decoration]
    F --> G[Stage 4: Response Sending]
    G --> H[Platform Adapters]
    
    subgraph "Pipeline Stages"
        D -- "process(event)" --> D_inner[Pre-processing]
        D_inner -- "yield" --> E
        E -- "yield" --> F
        F -- "yield" --> G
        G -- "return" --> F_inner[Post-processing]
        F_inner -- "return" --> E_inner[Post-processing]
        E_inner -- "return" --> D_inner_return[Post-processing]
    end
```

- **Event Queue**: Platform adapters push incoming messages wrapped in `AstrMessageEvent` into an `asyncio.Queue` [astrbot/core/star/context.py:147-148]().
- **PipelineScheduler**: Executes registered stages sequentially based on `STAGES_ORDER` [astrbot/core/pipeline/scheduler.py:23-34]().
- **Onion Model**: Stages utilize an asynchronous generator model (`yield`), allowing pre-processing before downstream execution and post-processing on return [astrbot/core/pipeline/scheduler.py:51-65]().
- **Stage Responsibilities**: Security filtering, main AI agent execution (`ProcessStage`), result decoration (TTS, image rendering), and response transmission [astrbot/core/pipeline/scheduler.py:18-70]().

Sources: [astrbot/core/pipeline/scheduler.py:18-70](), [astrbot/core/star/context.py:147-148](), [astrbot/core/pipeline/stage.py:33-45]()

---

## LLM and Tool Subsystems

AstrBot provides a robust abstraction layer for AI providers and function tools.

Title: "LLM and Tool Subsystems Interaction"
```mermaid
%% Title: LLM and Tool Subsystems Interaction
graph TD
    subgraph "ProviderManagerEntity" ["ProviderManager"]
        PM_Init["__init__(acm, db_helper, persona_mgr)"]
        PM_SetProvider["set_provider(provider_id, provider_type, umo)"]
        PM_Insts["provider_insts<br/>(list[Provider])"]
        PM_STTInsts["stt_provider_insts<br/>(list[STTProvider])"]
        PM_TTSInsts["tts_provider_insts<br/>(list[TTSProvider])"]
        PM_EmbeddingInsts["embedding_provider_insts<br/>(list[EmbeddingProvider])"]
        PM_RerankInsts["rerank_provider_insts<br/>(list[RerankProvider])"]
        PM_LLMTools["llm_tools<br/>(dict)"]
    end

    subgraph "ContextEntity" ["Context"]
        Ctx_LLMGenerate["llm_generate(...)"]
        Ctx_RegisterTool["register_tool(...)"]
    end

    subgraph "FunctionToolManager" ["FunctionToolManager"]
        FTM_Register["register_tool(tool)"]
        FTM_Tools["tools<br/>(dict[str, FunctionTool])"]
    end

    subgraph "Database" ["Database"]
        DB_Preference["Preference Table"]
    end

    subgraph "Configuration" ["Configuration"]
        Config_Provider["provider<br/>(list)"]
        Config_ProviderSources["provider_sources<br/>(list)"]
        Config_AgentRunner["agent_runner<br/>(dict)"]
    end

    PM_Init --> Config_Provider
    PM_Init --> Config_ProviderSources
    PM_Init --> Config_AgentRunner
    PM_SetProvider --> DB_Preference
    Ctx_LLMGenerate --> PM_Insts
    Ctx_LLMGenerate --> PM_LLMTools
    Ctx_RegisterTool --> FTM_Register
    FTM_Register --> PM_LLMTools
    PM_Insts --> dashboard_src_utils_providerUtils_getProviderIcon["getProviderIcon(type)"]
    PM_STTInsts --> dashboard_src_utils_providerUtils_getProviderIcon
    PM_TTSInsts --> dashboard_src_utils_providerUtils_getProviderIcon
    PM_EmbeddingInsts --> dashboard_src_utils_providerUtils_getProviderIcon
    PM_RerankInsts --> dashboard_src_utils_providerUtils_getProviderIcon
```

- **Provider Management**: `ProviderManager` initializes chat, speech, embedding, and rerank providers using configuration sources (`provider_sources` and `provider`) [astrbot/core/provider/manager.py:33-46]().
- **Tool Registration**: Plugins register tools dynamically via `Context`, which updates `FunctionToolManager` and `llm_tools` [astrbot/core/provider/manager.py:25](), [astrbot/core/star/context.py:180-186]().
- **Session Isolation**: `set_provider()` enables per-user or per-session provider routing, backed by `SharedPreferences` and the database `Preference` table [astrbot/core/provider/manager.py:153-178]().

Sources: [astrbot/core/provider/manager.py:33-134](), [astrbot/core/star/context.py:180-186](), [dashboard/src/utils/providerUtils.js:10-55]()

---

## Dashboard and Data Persistence

- **FastAPI Backend**: `AstrBotDashboard` runs an ASGI application via Hypercorn, handling REST APIs, authentication, and static file serving [astrbot/dashboard/server.py:173-198]().
- **SQLite Database**: `SQLiteDatabase` handles relational storage using SQLAlchemy/SQLModel, storing conversation history, personas, cron jobs, and statistics [astrbot/core/db/sqlite.py:51-79](), [astrbot/core/db/po.py:19-199]().
- **Shared Preferences**: `SharedPreferences` (`sp`) provides high-performance key-value caching backed by an asynchronous write queue targeting the `Preference` table [astrbot/core/utils/shared_preferences.py:30-61]().

Sources: [astrbot/dashboard/server.py:173-200](), [astrbot/core/db/sqlite.py:51-79](), [astrbot/core/db/po.py:19-199](), [astrbot/core/utils/shared_preferences.py:30-61]()

---

## System Startup Sequence

1. **Runtime Bootstrap**: `main.py` initializes python path and environment constraints [main.py:8-10]().
2. **Environment Validation**: `check_env()` verifies Python version >= 3.10 and creates required directories [main.py:61-79]().
3. **Dashboard Assets Check**: `check_dashboard_files()` ensures static UI assets are present [main.py:86-107]().
4. **Core Lifecycle Start**: `AstrBotCoreLifecycle` runs database migrations (`migra`), initializes all core managers (`ProviderManager`, `PlatformManager`, `PluginManager`, `PipelineScheduler`), and starts background schedulers [astrbot/core/core_lifecycle.py:44](), [astrbot/core/core_lifecycle.py:158-200]().
5. **Plugin Loading**: All plugins are loaded and validated with dependency resolution [astrbot/core/star/star_manager.py]().
6. **Execution**: Event loop begins processing incoming message events.

Sources: [main.py:8-155](), [astrbot/core/core_lifecycle.py:51-200]()

---

# Summary

This overview examined the technical architecture of AstrBot, highlighting its layered design, lifecycle orchestration, asynchronous message pipeline, multi-modal AI provider abstraction, and persistent storage layers. This structure ensures high modularity, extensibility, and maintainability.

Sources:  
- [astrbot/core/core_lifecycle.py:51-200]()  
- [astrbot/core/star/context.py:123-170]()  
- [astrbot/core/provider/manager.py:33-134]()  
- [astrbot/core/star/star_manager.py:191-215]()  
- [astrbot/core/pipeline/scheduler.py:18-70]()  
- [astrbot/dashboard/server.py:173-198]()  
- [main.py:8-155]()
- [astrbot/core/pipeline/stage.py:33-45]()
- [astrbot/core/db/sqlite.py:51-79]()
- [astrbot/core/db/po.py:19-199]()
- [astrbot/core/utils/shared_preferences.py:30-61]()
- [dashboard/src/utils/providerUtils.js:10-55]()

---

# Page: Supported Platforms and Providers

# Supported Platforms and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/manager.py](astrbot/core/platform/manager.py)
- [astrbot/core/platform/platform.py](astrbot/core/platform/platform.py)
- [astrbot/core/platform/platform_metadata.py](astrbot/core/platform/platform_metadata.py)
- [astrbot/core/platform/register.py](astrbot/core/platform/register.py)
- [astrbot/core/provider/register.py](astrbot/core/provider/register.py)
- [astrbot/core/star/filter/platform_adapter_type.py](astrbot/core/star/filter/platform_adapter_type.py)
- [dashboard/src/assets/images/platform_logos/matrix.svg](dashboard/src/assets/images/platform_logos/matrix.svg)
- [dashboard/src/assets/images/platform_logos/onebot.png](dashboard/src/assets/images/platform_logos/onebot.png)
- [dashboard/src/utils/platformUtils.js](dashboard/src/utils/platformUtils.js)
- [docs/zh/platform/matrix.md](docs/zh/platform/matrix.md)

</details>



This page provides a comprehensive technical reference listing all the messaging platforms and AI providers supported by AstrBot. It details their connection modes, capabilities, core implementation classes, and how they integrate into the system. AstrBot supports over 15 messaging platforms and more than 25 AI providers via a unified adapter and registration framework.

---

## Messaging Platform Support

AstrBot's platform support revolves around a unified abstraction defined by the `Platform` base class. Each platform adapter translates platform-specific protocols, messages, and events into AstrBot's internal event system, handling communication in both directions.

### Core Implementation

- **`Platform` Base Class**  
  The abstract foundation for all platform adapters is the `Platform` class, which defines interfaces for event processing, message sending, and lifecycle management [astrbot/core/platform/platform.py:38-185]().
  
- **Platform Registration**  
  Platform adapters are registered using the `register_platform_adapter` decorator, which associates platform metadata such as default config templates, descriptions, and icons with implementation classes [astrbot/core/platform/register.py:11-63]().

- **Platform Manager**  
  The `PlatformManager` loads all enabled platform configurations on startup, dynamically imports corresponding adapter classes, instantiates platform instances, and manages their asynchronous lifecycle and event dispatch [astrbot/core/platform/manager.py:22-38](), [astrbot/core/platform/manager.py:104-202]().

Sources:
- [astrbot/core/platform/platform.py:38-185]()
- [astrbot/core/platform/register.py:11-63]()
- [astrbot/core/platform/manager.py:22-38]()
- [astrbot/core/platform/manager.py:104-202]()

### Connection Modes

AstrBot employs multiple connection paradigms depending on platform capabilities:

| Connection Mode      | Description                                      | Platforms Using This Mode                                          |
|---------------------|------------------------------------------------|------------------------------------------------------------------|
| **HTTP Polling**    | Polling API endpoints periodically for updates. | Telegram (`telegram`), Discord (`discord`), Personal WeChat (`weixin_oc`)  |
| **Webhook**         | Platforms send events to AstrBot HTTP server via POST. | WeCom (`wecom`), WeChat Official (`weixin_official_account`), Slack, Lark, Line, QQ Official Webhook, Mattermost |
| **Socket Stream**   | Persistent WebSocket or event-stream connection. | DingTalk (`dingtalk`), Lark (`lark`), QQ Official (`qq_official`), OneBot (`aiocqhttp`), Satori (`satori`) |
| **Web Interface**   | Built-in internal chat UI adapter integrated with dashboard. | WebChat (`webchat`)                                            |

Sources:
- [dashboard/src/utils/platformUtils.js:10-48]()

### Platform-to-Code Entity Mapping

The following diagram maps natural language platform names to their key implementation classes and internal code entities used in AstrBot. This enables developers to locate source code and understand the code structure of platform adapters.

```mermaid
%% Title: Supported Messaging Platforms to Code Entities Mapping
graph TB
    subgraph Platform_Implementation_Space["Platform Implementation Space"]
        AiocqhttpAdapter["AiocqhttpAdapter"]
        QQOfficialAdapter["QQOfficialPlatformAdapter"]
        QQOfficialWebhookAdapter["QQOfficialWebhookPlatformAdapter"]
        WecomAdapter["WecomPlatformAdapter"]
        WecomAIBotAdapter["WecomAIBotAdapter"]
        WeixinOfficialAccountAdapter["WeixinOfficialAccountPlatformAdapter"]
        DingtalkAdapter["DingtalkPlatformAdapter"]
        TelegramAdapter["TelegramPlatformAdapter"]
        DiscordAdapter["DiscordPlatformAdapter"]
        SlackAdapter["SlackPlatformAdapter"]
        LarkAdapter["LarkPlatformAdapter"]
        LineAdapter["LinePlatformAdapter"]
        SatoriAdapter["SatoriPlatformAdapter"]
        MisskeyAdapter["MisskeyPlatformAdapter"]
        KookAdapter["KookPlatformAdapter"]
        VocechatAdapter["VocechatPlatformAdapter"]
        MatrixAdapter["MatrixPlatformAdapter"]
        MattermostAdapter["MattermostPlatformAdapter"]
        WeixinOCAdapter["WeixinOCAdapter"]
        WebChatAdapter["WebChatAdapter"]
    end

    subgraph Entity_Type_Space["Entity Type Space"]
        PlatformBase["Platform (Base Class)"]
        PlatformType["PlatformAdapterType (Enum)"]
        AstrMessageEvent["AstrMessageEvent (Event Class)"]
        PlatformMetadata["PlatformMetadata (Metadata Dataclass)"]
    end

    AiocqhttpAdapter -->|"inherits"| PlatformBase
    QQOfficialAdapter -->|"inherits"| PlatformBase
    QQOfficialWebhookAdapter -->|"inherits"| PlatformBase
    WecomAdapter -->|"inherits"| PlatformBase
    WecomAIBotAdapter -->|"inherits"| PlatformBase
    WeixinOfficialAccountAdapter -->|"inherits"| PlatformBase
    DingtalkAdapter -->|"inherits"| PlatformBase
    TelegramAdapter -->|"inherits"| PlatformBase
    DiscordAdapter -->|"inherits"| PlatformBase
    SlackAdapter -->|"inherits"| PlatformBase
    LarkAdapter -->|"inherits"| PlatformBase
    LineAdapter -->|"inherits"| PlatformBase
    SatoriAdapter -->|"inherits"| PlatformBase
    MisskeyAdapter -->|"inherits"| PlatformBase
    KookAdapter -->|"inherits"| PlatformBase
    VocechatAdapter -->|"inherits"| PlatformBase
    MatrixAdapter -->|"inherits"| PlatformBase
    MattermostAdapter -->|"inherits"| PlatformBase
    WeixinOCAdapter -->|"inherits"| PlatformBase
    WebChatAdapter -->|"inherits"| PlatformBase

    PlatformType -->|"maps to specific adapter"| AiocqhttpAdapter
    PlatformType -->|"maps to specific adapter"| QQOfficialAdapter
    PlatformType -->|"maps to specific adapter"| QQOfficialWebhookAdapter
    PlatformType -->|"maps to specific adapter"| WecomAdapter
    PlatformType -->|"maps to specific adapter"| WecomAIBotAdapter
    PlatformType -->|"maps to specific adapter"| WeixinOfficialAccountAdapter
    PlatformType -->|"maps to specific adapter"| DingtalkAdapter
    PlatformType -->|"maps to specific adapter"| TelegramAdapter
    PlatformType -->|"maps to specific adapter"| DiscordAdapter
    PlatformType -->|"maps to specific adapter"| SlackAdapter
    PlatformType -->|"maps to specific adapter"| LarkAdapter
    PlatformType -->|"maps to specific adapter"| LineAdapter
    PlatformType -->|"maps to specific adapter"| SatoriAdapter
    PlatformType -->|"maps to specific adapter"| MisskeyAdapter
    PlatformType -->|"maps to specific adapter"| KookAdapter
    PlatformType -->|"maps to specific adapter"| VocechatAdapter
    PlatformType -->|"maps to specific adapter"| MatrixAdapter
    PlatformType -->|"maps to specific adapter"| MattermostAdapter
    PlatformType -->|"maps to specific adapter"| WeixinOCAdapter
    PlatformType -->|"maps to specific adapter"| WebChatAdapter

    AiocqhttpAdapter -->|"triggers events of type"| AstrMessageEvent
    QQOfficialAdapter -->|"triggers events of type"| AstrMessageEvent
    QQOfficialWebhookAdapter -->|"triggers events of type"| AstrMessageEvent
    WecomAdapter -->|"triggers events of type"| AstrMessageEvent
    WecomAIBotAdapter -->|"triggers events of type"| AstrMessageEvent
    WeixinOfficialAccountAdapter -->|"triggers events of type"| AstrMessageEvent
    DingtalkAdapter -->|"triggers events of type"| AstrMessageEvent
    TelegramAdapter -->|"triggers events of type"| AstrMessageEvent
    DiscordAdapter -->|"triggers events of type"| AstrMessageEvent
    SlackAdapter -->|"triggers events of type"| AstrMessageEvent
    LarkAdapter -->|"triggers events of type"| AstrMessageEvent
    LineAdapter -->|"triggers events of type"| AstrMessageEvent
    SatoriAdapter -->|"triggers events of type"| AstrMessageEvent
    MisskeyAdapter -->|"triggers events of type"| AstrMessageEvent
    KookAdapter -->|"triggers events of type"| AstrMessageEvent
    VocechatAdapter -->|"triggers events of type"| AstrMessageEvent
    MatrixAdapter -->|"triggers events of type"| AstrMessageEvent
    MattermostAdapter -->|"triggers events of type"| AstrMessageEvent
    WeixinOCAdapter -->|"triggers events of type"| AstrMessageEvent
    WebChatAdapter -->|"triggers events of type"| AstrMessageEvent

    AiocqhttpAdapter -->|"uses metadata"| PlatformMetadata
    QQOfficialAdapter -->|"uses metadata"| PlatformMetadata
    WebChatAdapter -->|"uses metadata"| PlatformMetadata
```
Sources:
- [astrbot/core/platform/manager.py:135-202]()
- [astrbot/core/platform/platform_metadata.py:6-19]()
- [astrbot/core/star/filter/platform_adapter_type.py:9-30]()

### Supported Platforms Reference Table

| Platform Name               | Adapter ID              | Webhook Support | Reference Implementation Class                    |
|----------------------------|------------------------|-----------------|-------------------------------------------------|
| QQ (OneBot v11)            | `aiocqhttp`            | No              | `AiocqhttpAdapter` [astrbot/core/platform/manager.py:135-138]()       |
| QQ Official                | `qq_official`          | No              | `QQOfficialPlatformAdapter` [astrbot/core/platform/manager.py:139-142]() |
| QQ Official Webhook        | `qq_official_webhook`  | Yes             | `QQOfficialWebhookPlatformAdapter` [astrbot/core/platform/manager.py:143-146]() |
| WeChat Official Account     | `weixin_official_account` | Yes             | `WeixinOfficialAccountPlatformAdapter` [astrbot/core/platform/manager.py:167-170]() |
| WeCom (Enterprise WeChat)   | `wecom`                | Yes             | `WecomPlatformAdapter` [astrbot/core/platform/manager.py:159-162]()  |
| WeCom AI Bot               | `wecom_ai_bot`         | Yes             | `WecomAIBotAdapter` [astrbot/core/platform/manager.py:163-166]()      |
| Lark (Feishu)              | `lark`                 | Yes             | `LarkPlatformAdapter` [astrbot/core/platform/manager.py:147-150]()   |
| DingTalk                   | `dingtalk`             | No (Stream Mode)| `DingtalkPlatformAdapter` [astrbot/core/platform/manager.py:151-154]()|
| Telegram                   | `telegram`             | No              | `TelegramPlatformAdapter` [astrbot/core/platform/manager.py:155-158]() |
| Discord                   | `discord`              | No              | `DiscordPlatformAdapter` [astrbot/core/platform/manager.py:171-174]() |
| Slack                      | `slack`                | Yes             | `SlackPlatformAdapter` [astrbot/core/platform/manager.py:182-184]()  |
| Line                       | `line`                 | Yes             | `LinePlatformAdapter` [astrbot/core/platform/manager.py:191-193]()   |
| Personal WeChat (Weixin OC) | `weixin_oc`            | No (Long Poll)  | `WeixinOCAdapter` [astrbot/core/platform/manager.py:178-180]()        |
| Satori                     | `satori`               | No              | `SatoriPlatformAdapter` [astrbot/core/platform/manager.py:188-190]()  |
| Misskey                    | `misskey`              | No              | `MisskeyPlatformAdapter` [astrbot/core/platform/manager.py:175-177]() |
| KOOK                       | `kook`                 | No              | `KookPlatformAdapter` [astrbot/core/platform/manager.py:185-187]()   |
| VoceChat                   | `vocechat`             | No              | `VocechatPlatformAdapter` [astrbot/core/platform/manager.py:194-196]()|
| Matrix                     | `matrix`               | No              | `MatrixPlatformAdapter` [astrbot/core/platform/manager.py:197-199]() |
| Mattermost                 | `mattermost`           | Yes             | `MattermostPlatformAdapter` [astrbot/core/platform/manager.py:200-202]() |
| WebChat                    | `webchat`              | N/A (built-in)  | `WebChatAdapter` [astrbot/core/platform/manager.py:13-14](), [astrbot/core/platform/manager.py:99-102]()|

Sources:
- [astrbot/core/platform/manager.py:13-14]()
- [astrbot/core/platform/manager.py:99-102]()
- [astrbot/core/platform/manager.py:135-202]()
- [astrbot/core/star/filter/platform_adapter_type.py:33-54]()
- [dashboard/src/utils/platformUtils.js:103-118]()

### Additional Platform Features

- **Unified Webhook Support:** Some platforms like WeCom, Lark, and QQ Official Webhook use a unified webhook architecture to simplify event reception, configurable automatically during initialization [astrbot/core/platform/manager.py:9-9](), [astrbot/core/platform/manager.py:89-102]().
- **Streaming Support:** Platforms indicate real-time streaming capabilities using metadata flags, e.g., `support_streaming_message` in `PlatformMetadata` [astrbot/core/platform/platform_metadata.py:20-21]().
- **Hot Reload/Unregister:** Platform adapters are modular and can be hot-reloaded or unregistered via module path prefixes for plugin updates [astrbot/core/platform/register.py:66-91]().
- **Matrix Integration:** The community-maintained Matrix adapter supports a broad spectrum of message types including text, images, voice, video, and files [docs/zh/platform/matrix.md:14-25]().

Sources:
- [astrbot/core/platform/manager.py:9-9]()
- [astrbot/core/platform/manager.py:89-102]()
- [astrbot/core/platform/platform_metadata.py:20-21]()
- [astrbot/core/platform/register.py:66-91]()
- [docs/zh/platform/matrix.md:14-25]()

---

## AI Service Provider Support

AstrBot abstracts AI model providers through a unified provider system allowing flexible integration with various LLM and AI services.

### Provider Registration and Architecture

- **Registration Decorator:**  
  Providers are registered with `register_provider_adapter()`, specifying type, description, category, and configuration templates [astrbot/core/provider/register.py:14-53]().
- **Provider Metadata:**  
  The `ProviderMetaData` class encapsulates provider registration information such as type, description, and configuration templates [astrbot/core/provider/register.py:38-47]().
- **Provider Registry:**  
  AstrBot maintains a global list and mapping of all registered providers in `provider_registry` and `provider_cls_map` [astrbot/core/provider/register.py:6-9]().

Sources:
- [astrbot/core/provider/register.py:6-9]()
- [astrbot/core/provider/register.py:14-53]()
- [astrbot/core/provider/register.py:38-47]()

### Provider System to Code Entity Mapping

This diagram illustrates how provider service implementation classes map to the core provider metadata and registry types, facilitating easy tracing between natural and code-level entities.

```mermaid
%% Title: AI Provider System to Code Entities Mapping
graph TB
    subgraph Provider_Implementation_Space["Provider Implementation Space"]
        ProviderOpenAI["ProviderOpenAIOfficial"]
        ProviderAnthropic["ProviderAnthropic"]
        ProviderGoogleGenAI["ProviderGoogleGenAI"]
        ProviderDashScope["ProviderDashScope"]
        ProviderZhipu["ProviderZhipu"]
        ProviderGroq["ProviderGroq"]
        ProviderKimi["ProviderKimi"]
        ProviderxAI["ProviderxAI"]
        ProviderOllama["ProviderOllama"]
        ProviderOpenRouter["ProviderOpenRouter"]
        ProviderElevenLabsTTS["ProviderElevenLabsTTS"]
        ProviderVolcengineTTS["ProviderVolcengineTTS"]
        OpenAIResponsesAPIProvider["OpenAIResponsesAPIProvider"]
    end

    subgraph Core_Abstraction_Space["Core Abstraction Space"]
        ProviderMetaData["ProviderMetaData"]
        ProviderType["ProviderType"]
        ProviderRegistry["provider_registry (list)"]
        ProviderClsMap["provider_cls_map (dict)"]
    end

    ProviderMetaData -->|"contains type info"| ProviderType
    ProviderRegistry -->|"stores"| ProviderMetaData
    ProviderClsMap -->|"maps type -> metadata"| ProviderMetaData

    ProviderOpenAI -->|"registered via decorator"| ProviderMetaData
    ProviderAnthropic -->|"registered via decorator"| ProviderMetaData
    ProviderGoogleGenAI -->|"registered via decorator"| ProviderMetaData
    ProviderDashScope -->|"registered via decorator"| ProviderMetaData
    ProviderZhipu -->|"registered via decorator"| ProviderMetaData
    ProviderGroq -->|"registered via decorator"| ProviderMetaData
    ProviderKimi -->|"registered via decorator"| ProviderMetaData
    ProviderxAI -->|"registered via decorator"| ProviderMetaData
    ProviderOllama -->|"registered via decorator"| ProviderMetaData
    ProviderOpenRouter -->|"registered via decorator"| ProviderMetaData
    ProviderElevenLabsTTS -->|"registered via decorator"| ProviderMetaData
    ProviderVolcengineTTS -->|"registered via decorator"| ProviderMetaData
    OpenAIResponsesAPIProvider -->|"registered via decorator"| ProviderMetaData
```
Sources:
- [astrbot/core/provider/register.py:6-9]()
- [astrbot/core/provider/register.py:14-53]()

### Supported Provider Categories

AstrBot supports a diverse array of model providers and specialized AI services organized into the following categories:

| Category | Typical Provider IDs | Description |
|----------|---------------------|-------------|
| **Global LLM Services** | `openai`, `anthropic`, `google`, `groq`, `xai`, `openrouter` | Top-tier LLM APIs with broad global availability and feature sets. |
| **Domestic (Chinese) LLM Services** | `dashscope`, `kimi`, `zhipu`, `deepseek`, `moonshot`, `siliconflow`, `bailian`, `volcengine`, `mirarouter` | Chinese cloud LLMs optimized for local regulations and language. |
| **Agent Runners** | `dify`, `coze`, `dashscope_agent`, `deerflow` | Supports complex workflow orchestration through agent-based APIs. |
| **Local / Inference Servers** | `ollama`, `xinference`, `vllm`, `lm_studio` | Self-hosted inference models with offline capabilities. |
| **Text-to-Speech / Speech-to-Text (TTS/STT)** | `elevenlabs`, `mimo`, `fishaudio`, `minimax`, `xiaomi`, `volcengine` | Specialized providers for audio generation and transcription tasks. |
| **Re-ranking / Embedding Providers** | `nvidia`, `xinference`, `vllm`, `bailian`, `tei` | Providers dedicated to semantic embedding, reranking and retrieval augmentation. |

Sources:
- [astrbot/core/provider/register.py:14-53]()

### Implementation Details and Features

- **Stateless Full-History Reasoning Provider:**  
  The codebase implements a stateless OpenAI Responses API provider that can replay full conversation history for advanced reasoning and tool use [astrbot/core/provider/register.py:14-53]().
- **Provider Configuration:**  
  Providers are configured with both global source templates and platform-specific instance configs, supporting hot-reloading and session-aware selection [astrbot/core/provider/register.py:8-9]().
- **Streaming and Error Handling:**  
  Providers support Server-Sent Events (SSE) streaming with chunked response processing, alongside robust retry and fallback mechanisms to handle rate limits, API key rotation, and context length errors [astrbot/core/provider/register.py:14-53]().

Sources:
- [astrbot/core/provider/register.py:8-9]()
- [astrbot/core/provider/register.py:14-53]()

---

## Summary Tables for Platform and Provider Types

| Messaging Platform Name | Adapter Code Name(s)           | Connection Mode | Key Features/Notes                                 |
|------------------------|-------------------------------|-----------------|--------------------------------------------------|
| QQ (OneBot v11)        | `aiocqhttp`                   | Socket stream   | Official maintainer, core open-source platform   |
| QQ Official            | `qq_official`, `qq_official_webhook` | Socket / Webhook | Supports chunked uploads; Webhook mode available |
| WeChat Official        | `weixin_official_account`     | Webhook         | Official Account interface                        |
| WeCom                  | `wecom`, `wecom_ai_bot`       | Webhook         | Enterprise WeChat apps and AI Bot                 |
| Lark (Feishu)          | `lark`                        | Webhook         | Official Feishu integration                       |
| DingTalk               | `dingtalk`                    | Socket stream   | Stream mode, official adapter                     |
| Telegram               | `telegram`                    | Polling         | Supports stickers/video note thumbnails           |
| Discord                | `discord`                     | Polling         | Core Discord adapter                              |
| Slack                  | `slack`                       | Webhook         | Official Slack adapter                            |
| LINE                   | `line`                        | Webhook         | Official LINE adapter                             |
| Personal WeChat         | `weixin_oc`                   | Polling         | Long polling mode, user WeChat client            |
| Satori                 | `satori`                      | Socket stream   | Official adapter                                 |
| Misskey                | `misskey`                     | Polling         | Official adapter                                 |
| KOOK                   | `kook`                        | Polling         | Official adapter                                 |
| VoceChat               | `vocechat`                    | Polling         | Community supported                              |
| Matrix                 | `matrix`                      | Polling         | Community adapter (text, images, voice, video, files) |
| Mattermost             | `mattermost`                  | Webhook         | Official adapter                                 |
| WebChat                | `webchat`                     | Built-in chat UI| Dashboard-integrated built-in platform           |

| AI Provider Category        | Provider ID Samples                                 | Core Features                                          |
|----------------------------|----------------------------------------------------|-------------------------------------------------------|
| Global LLM                 | `openai`, `anthropic`, `google`, `groq`, `xai`    | Large-scale cloud LLMs                                |
| Domestic LLM (China)       | `dashscope`, `kimi`, `zhipu`, `bailian`, `volcengine`, `mirarouter` | Chinese cloud LLMs, optimized locally                 |
| Agent Runners             | `dify`, `coze`, `dashscope_agent`, `deerflow`      | Complex workflows and orchestration                   |
| Local/Inference Models    | `ollama`, `xinference`, `vllm`, `lm_studio`         | Self-hosted inference and local model execution      |
| TTS/STT Services          | `elevenlabs`, `mimo`, `xiaomi`, `volcengine`        | Audio transcription and synthesis                     |
| Rerank and Embedding      | `nvidia`, `xinference`, `vllm`, `bailian`, `tei`    | Search, embedding, and reranking                       |

---

## Sources

- [astrbot/core/platform/platform.py:38-185]()
- [astrbot/core/platform/manager.py:22-38]()
- [astrbot/core/platform/manager.py:104-202]()
- [astrbot/core/platform/manager.py:13-14]()
- [astrbot/core/platform/manager.py:99-102]()
- [astrbot/core/platform/manager.py:135-202]()
- [astrbot/core/platform/manager.py:9-9]()
- [astrbot/core/platform/manager.py:89-102]()
- [astrbot/core/platform/register.py:11-63]()
- [astrbot/core/platform/register.py:66-91]()
- [astrbot/core/platform/platform_metadata.py:6-19]()
- [astrbot/core/platform/platform_metadata.py:20-21]()
- [astrbot/core/star/filter/platform_adapter_type.py:9-30]()
- [astrbot/core/star/filter/platform_adapter_type.py:33-54]()
- [astrbot/core/provider/register.py:6-9]()
- [astrbot/core/provider/register.py:14-53]()
- [dashboard/src/utils/platformUtils.js:10-48]()
- [dashboard/src/utils/platformUtils.js:103-118]()
- [docs/zh/platform/matrix.md:14-25]()

---

# Page: Core Systems

# CoreSystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)

</details>



This page documents the fundamental systems that power AstrBot's operation. It serves as a high-level overview of application lifecycle management, configuration architecture, event routing, manager subsystems, and the developer context API, linking to dedicated child pages for deep technical details.

For message processing pipeline stages, see [Message Processing Pipeline](#3). For platform-specific adapters, see [Platform Adapters](#4).

## Architecture Overview

AstrBot's core is organized as a layered system centered around `AstrBotCoreLifecycle` (`astrbot/core/core_lifecycle.py`), which orchestrates initialization and coordinates between subsystems. The architecture follows a manager pattern where specialized manager classes handle different concerns (providers, platforms, plugins, conversations, etc.), all exposed through a unified `Context` (`astrbot/core/star/context.py`) interface for plugin developers.

### Core Components and Their Relationships

```mermaid
graph TD
    subgraph "ApplicationEntry"
        CLI["main_async"]
        CoreLifecycle["AstrBotCoreLifecycle"]
    end
    
    subgraph "EventInfrastructure"
        EventQueue["Queue"]
        EventBus["EventBus"]
        UmopRouter["UmopConfigRouter"]
    end
    
    subgraph "ManagerLayer"
        ProviderMgr["ProviderManager"]
        PlatformMgr["PlatformManager"]
        PluginMgr["PluginManager"]
        ConvMgr["ConversationManager"]
        PersonaMgr["PersonaManager"]
        KBMgr["KnowledgeBaseManager"]
        CronMgr["CronJobManager"]
        ConfigMgr["AstrBotConfigManager"]
        SubagentOrch["SubAgentOrchestrator"]
    end
    
    subgraph "PluginInterface"
        Context["Context"]
    end
    
    subgraph "Persistence"
        DB["SQLiteDatabase"]
        SharedPreferences["SharedPreferences"]
    end
    
    CLI -->|"starts"| CoreLifecycle
    CoreLifecycle -->|"initializes"| ProviderMgr
    CoreLifecycle -->|"initializes"| PluginMgr
    CoreLifecycle -->|"initializes"| ConvMgr
    CoreLifecycle -->|"initializes"| PersonaMgr
    CoreLifecycle -->|"initializes"| KBMgr
    CoreLifecycle -->|"initializes"| CronMgr
    CoreLifecycle -->|"initializes"| ConfigMgr
    CoreLifecycle -->|"initializes"| SubagentOrch
    CoreLifecycle -->|"creates"| EventQueue
    CoreLifecycle -->|"initializes"| EventBus
    CoreLifecycle -->|"initializes"| UmopRouter
    CoreLifecycle -->|"creates"| Context
    
    Context -->|"exposes"| ProviderMgr
    Context -->|"exposes"| ConvMgr
    Context -->|"exposes"| PersonaMgr
    Context -->|"exposes"| KBMgr
    Context -->|"exposes"| CronMgr
    Context -->|"exposes"| ConfigMgr
    Context -->|"exposes"| SubagentOrch
    Context -->|"exposes"| EventQueue
    
    PluginMgr -->|"uses"| Context
    
    EventBus -->|"queries"| UmopRouter
    EventQueue -->|"feeds"| EventBus
    
    CoreLifecycle -->|"accesses"| DB
    CoreLifecycle -->|"uses"| SharedPreferences
```

Sources: [astrbot/core/core_lifecycle.py:51-98](), [astrbot/core/star/context.py:123-170](), [astrbot/core/provider/manager.py:33-77]()

---

## 2.1. Application Lifecycle and Initialization

The application initialization sequence prepares the database (`SQLiteDatabase`, `astrbot/core/db/sqlite.py`), configuration managers, and subsystem managers before starting the asynchronous event loop. The `AstrBotCoreLifecycle` class (`astrbot/core/core_lifecycle.py`) serves as the primary orchestrator, managing startup, component initialization order, runtime task loops, and clean shutdowns.

For detailed startup sequencing, dependency rules, and lifecycle hooks, see [Application Lifecycle and Initialization](#2.1).

Sources: [astrbot/core/core_lifecycle.py:158-210](), [astrbot/core/db/sqlite.py:76-84]()

---

## 2.2. Configuration System

The configuration subsystem manages AstrBot's comprehensive settings, including default configurations, validation rules, platform parameters, provider sources, and feature flags. The `AstrBotConfigManager` (`astrbot/core/astrbot_config_mgr.py`) handles loading and persistence, while configuration profiles and routing services (`UmopConfigRouter`, `astrbot/core/umop_config_router.py`) enable dynamic, context-aware configuration switching per user session.

For details on the metadata system, configuration domains, and hot-reloading API, see [Configuration System](#2.2).

Sources: [astrbot/core/astrbot_config_mgr.py:1-50](), [astrbot/core/umop_config_router.py:1-40]()

---

## 2.3. Event Bus and Message Routing

The event infrastructure centers on an `asyncio.Queue` feeding an `EventBus` (`astrbot/core/event_bus.py`) that dispatches incoming message events into appropriate processing pipelines. Message routing utilizes unified message origin profiles (`UMOP`) coordinated by the `UmopConfigRouter` (`astrbot/core/umop_config_router.py`) to isolate session states and apply targeted configurations.

For implementation details on event queue mechanics and UMOP-based routing, see [Event Bus and Message Routing](#2.3).

Sources: [astrbot/core/event_bus.py:1-50](), [astrbot/core/umop_config_router.py:1-40]()

---

## 2.4. Context API for Plugins

The `Context` class (`astrbot/core/star/context.py`) provides the unified interface exposed to plugins for interacting with core systems. It aggregates manager instances such as `ProviderManager` (`astrbot/core/provider/manager.py`), `ConversationManager` (`astrbot/core/conversation_mgr.py`), database helpers, and event queues, insulating plugin authors from low-level subsystem dependencies.

For complete documentation on the Context interface, tool registration, and API methods, see [Context API for Plugins](#2.4).

Sources: [astrbot/core/star/context.py:123-170](), [astrbot/core/provider/manager.py:33-77](), [astrbot/core/conversation_mgr.py:19-25]()

---

# Page: Application Lifecycle and Initialization

# Application Lifecycle and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/astrbot_config_mgr.py](astrbot/core/astrbot_config_mgr.py)
- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/config_profiles.py](astrbot/dashboard/api/config_profiles.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [main.py](main.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_astrbot_config_manager.py](tests/unit/test_astrbot_config_manager.py)
- [tests/unit/test_config_profile_service.py](tests/unit/test_config_profile_service.py)
- [tests/unit/test_core_lifecycle.py](tests/unit/test_core_lifecycle.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



This page details the complete startup sequence of AstrBot, from the initial entry point through component initialization to the ready state. It covers environment validation, component creation order, dependency resolution, and the event system initialization.

For runtime configuration management and hot-reloading, see [Configuration System](2.2). For message processing after startup, see [Event Bus and Message Routing](2.3).

---

## Entry Point and Runtime Bootstrap

AstrBot's primary entry point is the `main.py` file in the root of the repository. The startup sequence initiates with runtime environment bootstrapping before importing any core modules, guaranteeing that the Python runtime is prepared with necessary paths and environment variables for AstrBot to operate correctly.

**Bootstrap Sequence:**

```mermaid
graph TD
    Start["Start"] --> RuntimeBootstrap["runtime_bootstrap.initialize_runtime_bootstrap"]
    RuntimeBootstrap --> ApplyStartupEnvFlags["_apply_startup_env_flags"]
    ApplyStartupEnvFlags --> ImportCoreModules["Import Core Modules"]
    ImportCoreModules --> CheckEnv["check_env"]
    CheckEnv --> AsyncMainEntry["asyncio.run(main_async)"]
```

- `runtime_bootstrap.initialize_runtime_bootstrap()` [main.py:10]() performs early environment setup like fixing `sys.path` and runtime patches.
- `_apply_startup_env_flags()` [main.py:15-32]() handles crucial command-line flags that set environment variables before core imports, e.g., the `--reset-password` flag invoking the setting of `ASTRBOT_RESET_DASHBOARD_PASSWORD` [main.py:29-30]().

### Command-Line Arguments

| Argument        | Type    | Description                                      | Default |
|-----------------|---------|------------------------------------------------|---------|
| `--reset-password` | bool    | Resets the dashboard initial password at startup. | False   |
| `--webui-dir`      | string  | Specify the directory path for WebUI static files; disables auto-download. | None    |

The reset-password flag immediately sets an environment variable that downstream components detect to enforce password reset behavior.

Sources:  
[main.py:1-58](), [main.py:15-32](), [main.py:131-146]()

---

## Environment Validation and Preparation

The `check_env()` function validates the runtime environment to ensure compatibility and prepares required directories to support configuration storage, plugins, temporary files, and knowledge base data.

```mermaid
graph LR
    CheckEnv["check_env"] --> ValidatePython["Validate Python >= 3.10"]
    CheckEnv --> PrepareSysPath["Prepare sys.path"]
    CheckEnv --> CreateDirectories["Create Directories"]
    CreateDirectories --> ConfigDir["get_astrbot_config_path"]
    CreateDirectories --> PluginDir["get_astrbot_plugin_path"]
    CreateDirectories --> TempDir["get_astrbot_temp_path"]
    CreateDirectories --> KnowledgeBaseDir["get_astrbot_knowledge_base_path"]
    CreateDirectories --> SitePackagesDir["get_astrbot_site_packages_path"]
    CheckEnv --> RegisterMimeTypes["Register MIME Types"]
```

- Checks that Python version is 3.10 or above [main.py:61-64]().
- Ensures essential directories exist or create them [main.py:74-78]():
  - Config files directory (`get_astrbot_config_path()`)
  - Plugins storage directory (`get_astrbot_plugin_path()`)
  - Temporary files directory (`get_astrbot_temp_path()`)
  - Knowledge base vector data directory (`get_astrbot_knowledge_base_path()`)
  - Site-packages directory for isolated dependencies (`get_astrbot_site_packages_path()`)
- Adds MIME types mapping fixes for `.js`, `.mjs`, and `.json` [main.py:81-83]().

Sources:  
[main.py:61-84]()

---

## Dashboard File Management

Before starting core services, AstrBot validates and prepares the dashboard UI static assets. This process enables automatic updates and custom WebUI deployments.

```mermaid
sequenceDiagram
    participant Main as "main_async"
    participant Check as "check_dashboard_files"
    participant Updater as "AstrBotUpdater"

    Main->>Check: "Pass webui_dir argument"
    alt "webui_dir specified and exists"
        Check-->>Main: "Return user-provided path"
    else "webui_dir missing or not found"
        Check->>Updater: "ensure_dashboard"
        Updater-->>Check: "Dashboard path or raise Exception"
        alt "success"
            Check-->>Main: "Dashboard directory path"
        else "failure"
            Check-->>Main: "None (disable UI features)"
        end
    end
```

- The `check_dashboard_files()` function [main.py:86-108]() attempts the following:
  - If a custom dashboard directory is provided and exists, use it.
  - Otherwise, download/verify dashboard files with `AstrBotUpdater().ensure_dashboard()` [main.py:113]().
  - On any failure, return `None` so UI features gracefully degrade. A warning is logged.

Sources:  
[main.py:86-108](), [main.py:113-119]()

---

## Core Lifecycle Object Creation and Initialization

After verifying the environment and dashboard, the `InitialLoader` instantiates and triggers the startup of the `AstrBotCoreLifecycle` singleton which manages all major system components.

```mermaid
graph TB
    subgraph "Core Initialization"
        Init["Start Lifecycle"] --> HTTPProxySetup["HTTP Proxy Setup"]
        HTTPProxySetup --> LoggingInit["Logging Initialization"]
        LoggingInit --> DBInit["Database Initialization"]
        DBInit --> HtmlRendererInit["HTML Renderer Init"]
        HtmlRendererInit --> UmopRouterInit["UmopConfigRouter Init"]
        UmopRouterInit --> ConfigManagerInit["AstrBotConfigManager Init"]
        ConfigManagerInit --> TempDirCleanerInit["TempDirCleaner Init"]
        TempDirCleanerInit --> DBMigration["Database Migration"]
        DBMigration --> EventQueueCreation["Event Queue Creation"]
        EventQueueCreation --> PersonaManagerInit["PersonaManager Init"]
        PersonaManagerInit --> ProviderManagerInit["ProviderManager Init"]
        ProviderManagerInit --> PlatformManagerInit["PlatformManager Init"]
        PlatformManagerInit --> ConversationManagerInit["ConversationManager Init"]
        ConversationManagerInit --> PlatformMsgHistoryManagerInit["PlatformMsgHistoryManager Init"]
        PlatformMsgHistoryManagerInit --> KnowledgeBaseManagerInit["KnowledgeBaseManager Init"]
        KnowledgeBaseManagerInit --> CronJobManagerInit["CronJobManager Init"]
        CronJobManagerInit --> SubagentOrchestratorInit["SubAgentOrchestrator Init"]
        SubagentOrchestratorInit --> StarContextInit["Star Context Init"]
    end
```

Detailed:

- **Proxy Setup:** Environment proxy variables (`http_proxy` / `https_proxy`) are set or cleared based on config [astrbot/core/core_lifecycle.py:69-97]().
- **Logger Initialization:** Logs AstrBot version and configures logger [astrbot/core/core_lifecycle.py:60]().
- **Database Initialization:** Sets up SQLite or other DB backend [astrbot/core/core_lifecycle.py:62](). The `SQLiteDatabase.initialize()` method [astrbot/core/db/sqlite.py:83-104]() creates tables if they don't exist and ensures necessary columns for schema evolution [astrbot/core/db/sqlite.py:94-100]().
- **HTML Renderer:** Initializes rendering engine to render rich bot responses [astrbot/core/core_lifecycle.py:47]().
- **Config Router and Manager:** `UmopConfigRouter` initialized then `AstrBotConfigManager` to handle layered config [astrbot/core/core_lifecycle.py:38]().
- **Temporary Directory Cleaner:** Background cleaner for temp files [astrbot/core/core_lifecycle.py:45]().
- **Database Migration:** Executes schema migrations using `migra()` [astrbot/core/core_lifecycle.py:44]().
- **Event Queue:** Asyncio event queue is created for events [astrbot/core/core_lifecycle.py:17]().
- **Persona Manager:** Loads persona configurations [astrbot/core/core_lifecycle.py:28]().
- **Provider Manager:** Initialized with configuration and persona manager, manages all LLM/STT/TTS providers [astrbot/core/provider/manager.py:33-84]().
- **Platform Manager:** Manages adapters for different messaging platforms [astrbot/core/platform/manager.py]().
- **Conversation Manager:** Handles chat sessions and state [astrbot/core/conversation_mgr.py:19-25]().
- **Platform Message History Manager:** Tracks platform-specific message histories [astrbot/core/platform_message_history_mgr.py]().
- **Knowledge Base Manager:** Manages vector database and RAG features [astrbot/core/knowledge_base/kb_mgr.py]().
- **Cron Job Manager:** Initializes scheduled task handling [astrbot/core/cron/manager.py]().
- **Subagent Orchestrator:** Manages subagents and tool workflows [astrbot/core/subagent_orchestrator.py]().
- **Star Context:** Creates the unified Plugin SDK `Context` object bridging all managers [astrbot/core/star/context.py:132-170]().

Sources:  
[astrbot/core/core_lifecycle.py:51-270](), [astrbot/core/provider/manager.py:33-84](), [astrbot/core/db/sqlite.py:83-104]()

---

## Manager Initialization Order and Dependencies

Initialization order respects functional dependencies to ensure managers requiring others have valid references.

```mermaid
graph TD
    subgraph "Core Data and Config"
        DB["BaseDatabase"] --> ConfigManager["AstrBotConfigManager"]
        DB --> PersonaManager["PersonaManager"]
        DB --> ConversationManager["ConversationManager"]
        DB --> MsgHistoryManager["PlatformMessageHistoryManager"]
        DB --> KBManager["KnowledgeBaseManager"]
        DB --> CronManager["CronJobManager"]
        Config["AstrBotConfig"] --> ConfigManager
        Config --> PlatformManager["PlatformManager"]
        Config --> TempDirCleaner["TempDirCleaner"]
        UMOPRouter["UmopConfigRouter"] --> ConfigManager
    end

    subgraph "Core Managers"
        ConfigManager --> PersonaManager
        PersonaManager --> ProviderManager["ProviderManager"]
        ConfigManager --> ProviderManager
        ProviderManager --> KBManager
        ProviderManager --> SubAgentOrchestrator["SubAgentOrchestrator"]
        PersonaManager --> SubAgentOrchestrator
        ProviderManager --> PlatformManager
        PlatformManager --> ConversationManager
    end

    subgraph "Plugin and Context"
        SubAgentOrchestrator --> StarContext["Context"]
        StarContext --> PluginManager["PluginManager"]
    end
```

- `PersonaManager` must be initialized before `ProviderManager` because providers depend on persona data [astrbot/core/core_lifecycle.py]().
- `ProviderManager` precedes `KnowledgeBaseManager` and `SubAgentOrchestrator` due to tool and embedding dependencies [astrbot/core/provider/manager.py:33-84]().
- `Context` (the SDK interface) is created before `PluginManager` to be passed during plugin lifecycle [astrbot/core/star/context.py:132-170]().
- `PluginManager` initializes plugin loading and registers plugin tools [astrbot/core/star/star_manager.py]().

Sources:  
[astrbot/core/core_lifecycle.py:158-270](), [astrbot/core/provider/manager.py:33-42](), [astrbot/core/star/context.py:132-170]()

---

## Context Object Creation

A principal object in AstrBot, the `Context` class, provides a centralized interface exposing core subsystems to plugins and stars. It is constructed after all core managers are ready.

```python
# Context initialization snippet from core_lifecycle.py
self.star_context = Context(
    self.event_queue,
    self.astrbot_config,
    self.db,
    self.provider_manager,
    self.platform_manager,
    self.conversation_manager,
    self.platform_message_history_manager,
    self.persona_manager,
    self.astrbot_config_mgr,
    self.kb_manager,
    self.cron_manager,
    self.subagent_orchestrator,
)
```

The `Context` object methods allow plugins to access configuration, call LLMs, manage conversation state, register tools, and more [astrbot/core/star/context.py:123-170]().

Sources:  
[astrbot/core/core_lifecycle.py](), [astrbot/core/star/context.py:123-170]()

---

## Event Bus and Task Scheduling Initialization

The `AstrBotCoreLifecycle` sets up an asynchronous event dispatch system after initialization completion.

```mermaid
graph TD
    subgraph "Load Method Event Loop Setup"
        LoadStart["Load Start"] --> CreateEventBusTask["asyncio.create_task(event_bus.dispatch)"]
        CreateEventBusTask --> CreateCronTask["asyncio.create_task(cron_manager.start)"]
        CreateCronTask --> CreateTempCleanerTask["asyncio.create_task(temp_dir_cleaner.start)"]
        CreateTempCleanerTask --> RegisterAdditionalTasks["Register Additional Tasks"]
    end

    subgraph "EventBus Dispatch Loop"
        DispatchLoop["EventBus.dispatch"] --> EventQueueGet["event_queue.get"]
        EventQueueGet --> GetConfigInfo["Fetch Config / Route"]
        GetConfigInfo --> GetPipelineScheduler["PipelineScheduler.dispatch"]
        GetPipelineScheduler --> CreatePipelineTask["Execute Pipeline"]
    end
```

- The event bus manages incoming platform events and dispatches them through pipeline stages [astrbot/core/event_bus.py]().
- `CronJobManager` starts scheduled background tasks [astrbot/core/cron/manager.py]().
- An asynchronous temp dir cleaner task is created for housekeeping [astrbot/core/utils/temp_dir_cleaner.py]().

Sources:  
[astrbot/core/core_lifecycle.py](), [astrbot/core/event_bus.py]()

---

## Startup Completion and Event Hook Execution

After all components have been initialized and all tasks scheduled, the system signals startup completion by running the registered `OnAstrBotLoadedEvent` plugin hooks.

```python
# From core_lifecycle.py start method execution
handlers = star_handlers_registry.get_handlers_by_event_type(EventType.OnAstrBotLoadedEvent)
for handler in handlers:
    try:
        logger.info(
            f"hook(on_astrbot_loaded) -> {star_map[handler.handler_module_path].name} - {handler.handler_name}"
        )
        await handler.handler()
    except BaseException:
        logger.error(traceback.format_exc())
```
This lets plugins perform any final setup or initialization dependent on the system being fully ready.

Sources:  
[astrbot/core/core_lifecycle.py](), [astrbot/core/star/star_handler.py]()

---

## Shutdown and Restart Procedures

The lifecycle provides orderly shutdown and restart operations implemented by `stop()` and `restart()` methods.

```mermaid
graph TD
    subgraph "Shutdown Sequence"
        StopStart["Stop Start"] --> StopTempCleaner["temp_dir_cleaner.stop"]
        StopTempCleaner --> CancelAllTasks["Cancel All Tasks"]
        CancelAllTasks --> StopCronManager["cron_manager.stop"]
        StopCronManager --> PluginManagerTeardown["PluginManager Teardown"]
        PluginManagerTeardown --> TerminateProviderManager["ProviderManager Teardown"]
        TerminateProviderManager --> TerminatePlatformManager["PlatformManager Teardown"]
    end
    
    subgraph "Restart Sequence"
        RestartStart["Restart Start"] --> TerminateManagers["Terminate Managers"]
        TerminateManagers --> SignalShutdown["Signal Shutdown"]
        SignalShutdown --> StartRebootThread["threading.Thread(_reboot)"]
    end
```

Shutdown ensures resource cleanup and deactivation of all background components [astrbot/core/core_lifecycle.py](). Restart triggers a clean reboot via a separate thread to allow a graceful exit before relaunching [astrbot/core/core_lifecycle.py]().

Sources:  
[astrbot/core/core_lifecycle.py]()

---

## Mapping Natural Language Components to Code Entities

```mermaid
graph LR
    StartupEntry["Startup Entry"] --> MainInit["main.py:check_env"]
    RuntimeBootstrap["Runtime Bootstrap"] --> BootstrapFunc["runtime_bootstrap.initialize_runtime_bootstrap"]
    CommandLineFlags["Command Line Flags"] --> ApplyFlags["_apply_startup_env_flags"]

    EnvironmentValidation["Environment Validation"] --> CheckEnvFunc["check_env"]
    DashboardPreparation["Dashboard Preparation"] --> CheckDashboard["check_dashboard_files"]
    DashboardUpdater["Dashboard Updater"] --> EnsureDashboard["AstrBotUpdater.ensure_dashboard"]

    CoreLifecycleManager["Core Lifecycle Manager"] --> CoreLifecycleInit["AstrBotCoreLifecycle.__init__"]
    InitializeCoreComponents["Initialize Core Components"] --> CoreLifecycleInitialize["AstrBotCoreLifecycle.initialize"]
    Database["Database"] --> DBHelper["SQLiteDatabase.initialize"]
    Logger["Logger"] --> LogManagerInstance["LogManager"]
    ConfigManager["Config Manager"] --> ConfigManagerInst["AstrBotConfigManager"]
    EventBus["Event Bus"] --> EventBusInst["EventBus"]
    PersonaManager["Persona Manager"] --> PersonaManagerInst["PersonaManager"]
    ProviderManager["Provider Manager"] --> ProviderManagerInst["ProviderManager"]
    PlatformManager["Platform Manager"] --> PlatformManagerInst["PlatformManager"]
    ConversationManager["Conversation Manager"] --> ConversationManagerInst["ConversationManager"]
    PluginManager["Plugin Manager"] --> PluginManagerInst["PluginManager"]
    ContextPluginSDK["Context (Plugin SDK)"] --> ContextInst["Context"]

    StartupCompletionHooks["Startup Completion Hooks"] --> LoadedEventReg["star_handlers_registry.get_handlers_by_event_type"]
    EventBusDispatchLoop["EventBus Dispatch Loop"] --> EventBusDispatch["EventBus.dispatch"]

    Shutdown["Shutdown"] --> StopMethod["AstrBotCoreLifecycle.stop"]
    Restart["Restart"] --> RestartMethod["AstrBotCoreLifecycle.restart"]
```

Sources:  
[main.py:1-176](), [astrbot/core/core_lifecycle.py](), [astrbot/core/star/context.py:132-170](), [astrbot/core/provider/manager.py:33-84](), [astrbot/core/db/sqlite.py:83-104]()

---

## Summary of the Application Lifecycle

| Phase                     | Description                                                     | Key Functions / Classes                       |
|---------------------------|-----------------------------------------------------------------|-----------------------------------------------|
| **Runtime Bootstrap**     | Early environment and sys.path setup                            | `runtime_bootstrap.initialize_runtime_bootstrap()` [main.py:10]() |
| **Startup Flags Parsing** | Processes CLI flags that impact environment variables           | `_apply_startup_env_flags()` [main.py:15-32]() |
| **Environment Check**     | Verifies Python version and sets up required directories       | `check_env()` [main.py:61-84]() |
| **Prepare Web Dashboard**| Downloads or validates dashboard UI static assets               | `check_dashboard_files()`, `AstrBotUpdater` [main.py:86-119]() |
| **Core Lifecycle Setup**  | Creates all core managers, plugin manager, and context interface | `AstrBotCoreLifecycle` and `InitialLoader` [main.py:146-148]() |
| **Manager Initialization** | Ordered instantiation of config, provider, platform, persona etc | `ProviderManager`, `PlatformManager`, etc. [astrbot/core/core_lifecycle.py]() |
| **Context Creation**      | Constructs the plugin-facing unified Context object             | `Context` [astrbot/core/star/context.py:132-170]() |
| **Event Bus & Task Scheduling** | Starts event dispatch loops and cron job scheduler            | `EventBus.dispatch()`, `CronJobManager.start()` [astrbot/core/event_bus.py]() |
| **Startup Completion Hooks** | Executes all plugins registered for on-start events          | `star_handlers_registry` [astrbot/core/star/star_handler.py]() |
| **Shutdown & Restart**    | Graceful shutdown and restart procedures                        | `AstrBotCoreLifecycle.stop()` and `.restart()` [astrbot/core/core_lifecycle.py]() |

Sources:  
[main.py:1-176](), [astrbot/core/core_lifecycle.py](), [astrbot/core/star/context.py:132-170](), [astrbot/core/provider/manager.py:33-84](), [astrbot/core/db/sqlite.py:83-104]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/astrbot_config.py](astrbot/core/config/astrbot_config.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py](astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [docs/en/use/cli.md](docs/en/use/cli.md)
- [docs/zh/use/cli.md](docs/zh/use/cli.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_cli_run.py](tests/test_cli_run.py)
- [tests/test_weixin_oc_state_persistence.py](tests/test_weixin_oc_state_persistence.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)

</details>



This page explains AstrBot's configuration architecture, metadata system, and validation mechanisms. The configuration system provides centralized management for all platform adapters, AI providers, security policies, and feature flags.

This is a parent page. For detailed implementation and domain-specific settings, see the child pages:
- Default values and schema versioning: [Default Configuration and Metadata](#2.2.1)
- Platform-specific settings: [Platform Settings Configuration](#2.2.2)
- Provider-specific settings: [Provider Settings Configuration](#2.2.3)
- Feature flags and agent settings: [Feature Configuration](#2.2.4)
- Configuration API, persistence, and profile routing: [Configuration API and Management](#2.2.5)

---

## Configuration Architecture Overview

AstrBot’s configuration system is designed as a hierarchical, versioned, and self-healing architecture. The baseline default configuration acts as a canonical template, which is merged and overridden by user configuration files and runtime profiles.

### Core Configuration Class: `AstrBotConfig`

- Implements a dictionary-like interface that loads configuration from JSON files (mainly `cmd_config.json` under AstrBot data path) [astrbot/core/config/astrbot_config.py:33-50]().
- Ensures recursive integrity checks between the loaded user config and the default template (`DEFAULT_CONFIG`), inserting missing keys and correcting types automatically [astrbot/core/config/astrbot_config.py:93-94]().
- Supports schema-driven default value generation for unknown or incomplete configs [astrbot/core/config/astrbot_config.py:63-65]().
- Handles security-sensitive password management with hashed storage and environment-variable-driven resets [astrbot/core/config/astrbot_config.py:113-143]().

### Configuration Profiles and Routing

AstrBot expands the configuration system with profile-based configuration routing and management:

- **`AstrBotConfigManager`** manages multiple configuration profiles stored as separate override files (`abconf_*.json`), supporting multi-user and multi-session granular configuration.
- **`UmopConfigRouter`** routes configuration access and merges based on the unified message origin protocol (UMOP), allowing dynamic per-session/user config selection.
- Dashboard services like `ConfigProfileService` and `ConfigRoutingService` provide API and UI endpoints for manipulating profiles and routing rules.

### Diagram: Configuration System Code Entities and Relations

```mermaid
graph TD
    subgraph Core_Configuration
        A["AstrBotConfig"]
        D["DEFAULT_CONFIG"]
        V["DEFAULT_VALUE_MAP"]
    end
    subgraph Management_Layer
        M["AstrBotConfigManager"]
        R["UmopConfigRouter"]
    end
    subgraph Persistence_Files
        F1["cmd_config.json"]
        F2["abconf_*.json"]
    end
    subgraph Dashboard_Integration
        API["Config API FastAPI"]
        CPS["ConfigProfileService"]
        CRS["ConfigRoutingService"]
    end

    D -->|"Provides base defaults"| A
    V -->|"Used for defaulting"| A
    A -->|"Reads/Writes config"| F1
    M -->|"Manages profiles with"| F2
    M -->|"Uses routing by"| R
    CPS -->|"Provides API UI"| API
    CPS -->|"Uses"| M
    CRS -->|"Works with"| M
```

Sources: [astrbot/core/config/astrbot_config.py:33-350](), [astrbot/core/config/default.py:65-193]()

---

## Configuration Sources and Precedence

AstrBot loads and merges configuration from multiple sources to ensure flexibility while protecting user customizations:

1. **Default Configuration (`DEFAULT_CONFIG`)**
   A comprehensive dictionary defining initial defaults, including topology, version, and per-domain settings. This resides in `astrbot/core/config/default.py` [65-193]() and establishes foundational values like `config_version` and handling for platform, provider, and feature settings.

2. **User Configuration (`cmd_config.json`)**
   Main persistent user configuration file at `data/cmd_config.json` (path resolved by `AstrBotConfig`) [astrbot/core/config/astrbot_config.py:22-50](). On load, the system checks for missing or outdated items and patches them by merging in defaults automatically [astrbot/core/config/astrbot_config.py:66-110]().

3. **Profile Overrides (`abconf_*.json`)**
   Optional override JSON files managed by `AstrBotConfigManager`. These enable session- or user-specific config variations and are merged as overlays on the base config.

4. **Environment and Runtime Overrides**
   Certain security-relevant settings like dashboard password resets respond to environment variables (`ASTRBOT_DASHBOARD_INITIAL_PASSWORD`, `ASTRBOT_RESET_DASHBOARD_PASSWORD`) for automation and secure bootstrapping [astrbot/core/config/astrbot_config.py:23-24](), [astrbot/core/config/astrbot_config.py:95-143]().

### Diagram: Natural Language Concepts to Code Entities for Config Resolution

```mermaid
graph LR
    subgraph Natural_Language_Space
        ND["System Defaults"]
        UC["User Settings"]
        SC["Schema Synchronization"]
        SV["Config Saving"]
        PM["Profile Management"]
        CS["Credential Security"]
        EO["Environment Override"]
    end

    subgraph Code_Entity_Space
        DC["DEFAULT_CONFIG default.py"]
        AC["AstrBotConfig astrbot_config.py"]
        CI["check_config_integrity()"]
        SCF["save_config()"]
        ACM["AstrBotConfigManager"]
        HP["hash_dashboard_password()"]
        ENV["ASTRBOT_RESET_DASHBOARD_PASSWORD"]
    end

    ND --- DC
    UC --- AC
    SC --- CI
    SV --- SCF
    PM --- ACM
    CS --- HP
    EO --- ENV
```

Sources: [astrbot/core/config/astrbot_config.py:172-202](), [astrbot/core/config/default.py:65-193](), [astrbot/core/config/astrbot_config.py:133-143]()

---

## Top-Level Configuration Structure

AstrBot organizes configuration into several top-level domains to modularize behavior and maintain clarity. The `AstrBotConfig` instance supports dot notation for direct keyed access [astrbot/core/config/astrbot_config.py:33-40]().

| Configuration Key | Type | Purpose | Details & Child Page |
|:------------------|:-----|:--------|:---------------------|
| `config_version` | int | Configuration schema version (current: 3) | See [Default Configuration and Metadata](#2.2.1) |
| `platform_settings` | dict | Global platform adapter settings like rate limits, whitelists, and reply behavior | See [Platform Settings Configuration](#2.2.2) |
| `provider_sources` | list | List of provider API keys, base URLs, and source configs | See [Provider Settings Configuration](#2.2.3) |
| `provider` | list | Models and instances derived from sources with modalities | See [Provider Settings Configuration](#2.2.3) |
| `provider_settings` | dict | AI agent behavior, tool timeouts, streaming, and safety settings | See [Feature Configuration](#2.2.4) |

Sources: [astrbot/core/config/default.py:65-193](), [astrbot/core/config/astrbot_config.py:33-43]()

---

## Configuration Management and Validation

### Integrity Enforcement and Auto-Repair

- The `check_config_integrity` method in `AstrBotConfig` recursively verifies all configuration keys and subkeys against the default base [astrbot/core/config/astrbot_config.py:172-187]().
- Missing keys are injected with default values [astrbot/core/config/astrbot_config.py:181-186]().
- Type inconsistencies are automatically resolved by replacing with defaults.
- Changes trigger an automatic save back to `cmd_config.json` to maintain file consistency [astrbot/core/config/astrbot_config.py:108-110]().

### Metadata and UI Validation Support

- Metadata dictionaries provide descriptive, type, hint, and security attributes for each config field, enabling automatic form generation and validation in the Dashboard UI.
- Personal platform config metadata examples include `PERSONAL_WECHAT_CONFIG_METADATA` for the WeChat official account adapter [astrbot/core/config/default.py:14-52]().
- Password and sensitive keys are stored securely using hashed credentials (PBKDF2/MD5) with mandatory change flows when required [astrbot/core/config/astrbot_config.py:113-131]().

For detailed APIs, hot-reloading, and persistence logic, see [Configuration API and Management](#2.2.5).

Sources: [astrbot/core/config/astrbot_config.py:172-202](), [astrbot/core/config/default.py:14-52]()

---

# Page: Default Configuration and Metadata

# Default Configuration and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/assets/mdi-subset/materialdesignicons-subset.css](dashboard/src/assets/mdi-subset/materialdesignicons-subset.css)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2)
- [dashboard/src/i18n/locales/en-US/features/config-metadata.json](dashboard/src/i18n/locales/en-US/features/config-metadata.json)
- [dashboard/src/i18n/locales/ru-RU/features/config-metadata.json](dashboard/src/i18n/locales/ru-RU/features/config-metadata.json)
- [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json](dashboard/src/i18n/locales/zh-CN/features/config-metadata.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



**Purpose and Scope**: This page details AstrBot's default configuration architecture, focusing on the `DEFAULT_CONFIG` structure, the `CONFIG_METADATA_2` schema, and configuration versioning constants defined in `astrbot/core/config/default.py`. It establishes how baseline configuration values, validation parameters, and dynamic UI rendering metadata are structured. Runtime management, APIs, and profiles are documented in [Configuration API and Management](2.2.5).

---

## Overview

AstrBot's configuration system relies on two foundational dictionaries and several supporting constants defined in `astrbot/core/config/default.py`:

1. **`DEFAULT_CONFIG`** — A nested dictionary containing default configuration values for all application domains.
2. **`CONFIG_METADATA_2`** — A metadata schema dictionary providing data types, descriptions, constraints, and UI rendering hints.
3. **`WEBHOOK_SUPPORTED_PLATFORMS`** — A list of platforms supporting webhook integration modes.

These components work together to ensure type safety during startup, provide validation rules, and drive dynamic UI generation in the web dashboard.

### High-Level Configuration Architecture (Natural Language to Code Entity Mapping)

```mermaid
graph TB
    subgraph "CodeEntitySpace_ConfigModule [astrbot/core/config/default.py]"
        DC["DEFAULT_CONFIG"]
        CM2["CONFIG_METADATA_2"]
        WSP["WEBHOOK_SUPPORTED_PLATFORMS"]
        PWM["PERSONAL_WECHAT_CONFIG_METADATA"]
    end

    subgraph "CodeEntitySpace_ConfigDomains"
        PS["platform_settings"]
        PSrc["provider_sources"]
        Prov["provider"]
        PSet["provider_settings"]
        AR["agent_runner"]
        SA["subagent_orchestrator"]
    end

    subgraph "CodeEntitySpace_Consumers"
        ABC["AstrBotConfig"]
        Validator["check_config_integrity"]
        WebUI["VueDashboardUI"]
    end

    DC --> PS
    DC --> PSrc
    DC --> Prov
    DC --> PSet
    DC --> AR
    DC --> SA

    DC --> ABC
    ABC --> Validator
    CM2 --> WebUI
    WSP --> Validator
    PWM --> WebUI
```

Sources: [astrbot/core/config/default.py:1-193]()

---

## `DEFAULT_CONFIG` Structure

The `DEFAULT_CONFIG` dictionary [astrbot/core/config/default.py:65-178]() defines the baseline parameters used when no user configuration file exists at `data/cmd_config.json`. It specifies a `config_version` integer to track configuration migrations.

### Major Configuration Domains

```mermaid
graph TD
    DefaultConfig["DEFAULT_CONFIG"] --> PlatformSettings["platform_settings"]
    DefaultConfig --> ProviderSources["provider_sources"]
    DefaultConfig --> Provider["provider"]
    DefaultConfig --> ProviderSettings["provider_settings"]
    DefaultConfig --> AgentRunner["agent_runner"]
    DefaultConfig --> SubagentOrchestrator["subagent_orchestrator"]
```

Sources: [astrbot/core/config/default.py:65-193]()

### `platform_settings` Domain
Controls message routing, rate limiting, sender whitelists, and reply behaviors. Key default fields include:
- `unique_session`: `False` (isolates platform sessions)
- `rate_limit`: Configures timing (`60` seconds), count (`30`), and strategy (`"stall"` or `"discard"`)
- `enable_id_white_list`: `True`
- `segmented_reply`: Configures automated text splitting based on regex or word thresholds [astrbot/core/config/default.py:67-108]().

Sources: [astrbot/core/config/default.py:67-108]()

### `provider_settings` Domain
Manages AI model behavior, image captioning, web searches, sandboxes, and safety options [astrbot/core/config/default.py:111-178](). It holds configuration for:
- `enable`: `True` (master switch)
- `web_search`: `False` (enables internet access tools)
- `streaming_response`: `False`
- `sandbox`: Container environments configuration including `booter` (`"shipyard_neo"`) and resource TTLs [astrbot/core/config/default.py:156-172]().

Sources: [astrbot/core/config/default.py:111-178]()

### `agent_runner` Domain
Defines the AI agent execution engine [astrbot/core/config/default.py:179-182](). 
- `runner_type`: Defaults to `"local"` (built-in agent runner). Supports external executors like Dify, Coze, Dashscope, and DeerFlow.
- `config`: Dynamically populated via `get_agent_runner_config_default("local")`.

Sources: [astrbot/core/config/default.py:179-182](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:4-24]()

### `subagent_orchestrator` Domain
Manages multi-agent delegation [astrbot/core/config/default.py:184-193]().
- `main_enable`: `False`
- `remove_main_duplicate_tools`: `False`
- `router_system_prompt`: Defines instructions for the task router model.

Sources: [astrbot/core/config/default.py:184-193]()

---

## `CONFIG_METADATA_2` Schema and Metadata

The `CONFIG_METADATA_2` dictionary provides a declarative metadata schema used by the dashboard UI and validation services. Each key corresponds to a configuration property, describing:
- Field type (`string`, `int`, `bool`, `list`, `object`)
- Localized description and help hints (localized through i18n JSON files such as [dashboard/src/i18n/locales/en-US/features/config-metadata.json]() and [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json]())
- Visibility modifiers (`invisible`, `secret`)
- Platform templates (`config_template`) for quick-start configurations.

### Specialized Metadata: Personal WeChat
`PERSONAL_WECHAT_CONFIG_METADATA` defines hidden or specialized options for the Personal WeChat (`weixin_oc`) platform adapter, such as base URLs, polling intervals, and secure tokens [astrbot/core/config/default.py:14-52]().

Sources: [astrbot/core/config/default.py:14-52](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:1-163]()

---

## Versioning and Constants

AstrBot relies on several versioning constants to ensure schema and runtime compatibility:

| Constant Name | Source Location | Value / Default | Description |
| ------------- | --------------- | --------------- | ----------- |
| `VERSION` | [astrbot/core/config/default.py:5-11]() | Imported from `__version__` | Core application framework version |
| `DB_PATH` | [astrbot/core/config/default.py:13]() | `"data_v4.db"` | Default SQLite database file path |
| `config_version` | [astrbot/core/config/default.py:66]() | `3` | Configuration schema version inside `DEFAULT_CONFIG` |

### Version Synchronization (Natural Language to Code Entity Mapping)

```mermaid
graph TD
    ProjectToml["pyproject.toml"] --> AstrBotInit["astrbot/__init__.py"]
    AstrBotInit --> ConfigDefault["astrbot/core/config/default.py"]
    AstrBotInit --> CliInit["astrbot/cli/__init__.py"]

    subgraph "CodeEntitySpace_VersionSync"
        ProjectToml --- VersionAttr["version = 4.28.0"]
        AstrBotInit --- PackageVersion["__version__"]
        ConfigDefault --- ModuleVersion["VERSION = __version__"]
        CliInit --- CliModule["cli_module"]
    end
```

Sources: [astrbot/core/config/default.py:5-11](), [pyproject.toml:3](), [astrbot/cli/__init__.py:1-3]()

---

## Summary Table: Key Configuration Entities

| Natural Language Concept | Code Entity / Symbol | File Path & Line Range | Role / Description |
|--------------------------|---------------------|------------------------|--------------------|
| Default Configuration | `DEFAULT_CONFIG` | [astrbot/core/config/default.py:65-178]() | Baseline configuration dictionary loaded on fresh startup |
| Configuration Metadata | `CONFIG_METADATA_2` | [astrbot/core/config/default.py:270-1404]() | Schema definitions for validation and dynamic UI generation |
| Version Identifier | `VERSION` | [astrbot/core/config/default.py:5-11]() | Package version indicator synced with project metadata |
| Webhook Support List | `WEBHOOK_SUPPORTED_PLATFORMS` | [astrbot/core/config/default.py:54-62]() | List of platforms supporting unified webhook bindings |
| Personal WeChat Config | `PERSONAL_WECHAT_CONFIG_METADATA` | [astrbot/core/config/default.py:14-52]() | Specialized metadata schema for Weixin OC adapter |

Sources: [astrbot/core/config/default.py:1-193]()

---

# Page: Platform Settings Configuration

# Platform Settings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/assets/mdi-subset/materialdesignicons-subset.css](dashboard/src/assets/mdi-subset/materialdesignicons-subset.css)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2)
- [dashboard/src/i18n/locales/en-US/features/config-metadata.json](dashboard/src/i18n/locales/en-US/features/config-metadata.json)
- [dashboard/src/i18n/locales/ru-RU/features/config-metadata.json](dashboard/src/i18n/locales/ru-RU/features/config-metadata.json)
- [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json](dashboard/src/i18n/locales/zh-CN/features/config-metadata.json)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



The **platform_settings** configuration domain governs platform-agnostic settings applied to all platform adapters within AstrBot. These settings control the global behavior concerning message filtering, reply formatting, rate limiting, whitelist handling, and platform connection modes. This page details the implementation, data flow, key entities involved, and unified webhook support that enables multiple platform adapters to share webhook endpoints.

This section corresponds to the `platform_settings` domain inside the default configuration (`DEFAULT_CONFIG`) and closely ties into platform adapter runtime behavior and platform manager orchestration.

---

## Configuration Structure Overview

The `platform_settings` dictionary is declared in the default configuration at `astrbot/core/config/default.py` [astrbot/core/config/default.py:65-108](). It defines diverse global behavioral switches and nested groups that influence core message-processing logic across all platform adapters.

Key groups within `platform_settings` include:

| Group | Purpose | Key Settings |
|---|---|---|
| Rate Limiting | Defines message throughput constraints | `rate_limit.time`, `rate_limit.count`, `rate_limit.strategy` |
| Whitelisting | Control message acceptance by session IDs | `enable_id_white_list`, `id_whitelist`, `wl_ignore_admin_on_group`, `wl_ignore_admin_on_friend` |
| Reply Behavior | Adjusts reply prefix, mention and quoting | `reply_prefix`, `reply_with_mention`, `reply_with_quote` |
| Segmented Reply | Controls splitting of long bot responses | `segmented_reply.enable`, `segmented_reply.only_llm_result`, etc. |
| Path Mapping | Maps media file paths | `path_mapping` |
| Special Flags | Miscellaneous control options | `empty_mention_waiting`, `ignore_bot_self_message`, `ignore_at_all`, etc. |

This global configuration acts as the root policy layer before platform-specific adaptations are applied.

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Configuration Flow Through System

Configuration values in `platform_settings` are loaded and merged by the central configuration management class `AstrBotConfig`. This unified configuration object is referenced by core platform management (`PlatformManager`) and multiple pipeline stages during runtime to enforce platform-wide policies such as whitelist filtering and wake prefix enforcement.

The data flow from user-set JSON config → default config merging → platform runtime usage is bridged mainly by `PlatformManager` and pipeline stages responsible for filtering and waking.

```mermaid
graph TB
    subgraph "Configuration Space"
        A["cmd_config.json"]
        B["DEFAULT_CONFIG"]
    end
    
    subgraph "Core Entity Space"
        C["AstrBotConfig"]
        D["PlatformManager"]
        E["WhitelistCheckStage"]
        F["WakingCheckStage"]
    end

    A --> C
    B --> C
    C --> D
    D -->|"self.settings"| G["Platform_Instances"]
    C -->|"enable_id_white_list"| E
    C -->|"friend_message_needs_wake_prefix"| F
```
**Title: Platform Settings Data Flow**

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Rate Limiting Configuration

To mitigate abuse or overload, AstrBot implements rate limiting configurable globally via the `rate_limit` group inside `platform_settings` [astrbot/core/config/default.py:69-73](). This controls how many messages are allowed within a fixed time window and what strategy to apply when limits are exceeded.

### Rate Limiting Schema

```json
{
  "rate_limit": {
    "time": 60,
    "count": 30,
    "strategy": "stall"
  }
}
```

| Field | Type | Default | Description |
|---|---|---|---|
| time | int | 60 | Time window in seconds |
| count | int | 30 | Max number of messages in the window |
| strategy | string | "stall" | Behavior: `"stall"` (queue) or `"discard"` (drop) |

- **Stall** strategy queues incoming messages for later processing when the rate limit is exceeded.
- **Discard** strategy drops messages over the limit.

These parameters ultimately influence the rate limiting stage in the message processing pipeline to throttle message flow.

Sources:
[astrbot/core/config/default.py:69-73]()

---

## Whitelisting System

The whitelist filters incoming messages by session ID patterns, enabling granular control over which conversations the bot responds to. This is crucial for environment isolation and operational security.

### Whitelist Configuration

| Field | Type | Default | Description |
|---|---|---|---|
| `enable_id_white_list` | bool | true | Master switch for enabling whitelist filtering |
| `id_whitelist` | list[str] | [] | List of allowed session ID patterns |
| `id_whitelist_log` | bool | true | Logs rejected messages for monitoring |
| `wl_ignore_admin_on_group` | bool | true | Admin user messages in groups bypass whitelist |
| `wl_ignore_admin_on_friend` | bool | true | Admin user messages in direct messages bypass whitelist |

These configs affect `WhitelistCheckStage` and other pipeline parts that evaluate if an event's session id matches whitelist patterns, enabling or denying further processing.

Sources:
[astrbot/core/config/default.py:76-81]()

---

## Reply Behavior and Segmentation

AstrBot supports modifying reply formatting globally with options for auto prefixing, selective quoting, mentioning users, and segmentation of responses to avoid exceeding platform limits.

### Reply Configuration Example

```json
{
  "reply_prefix": "",
  "reply_with_mention": false,
  "reply_with_quote": false,
  "segmented_reply": {
    "enable": false,
    "only_llm_result": true,
    "interval_method": "random",
    "interval": "1.5,3.5",
    "split_mode": "regex",
    "regex": ".*?[。？！~…]+|.+$"
  }
}
```

- **reply_prefix**: Text pre-pended to all bot replies [astrbot/core/config/default.py:74]().
- **reply_with_mention**: If true, bot replies @ mention sender [astrbot/core/config/default.py:81]().
- **reply_with_quote**: If true, quotes the original message in reply [astrbot/core/config/default.py:82]().
- **segmented_reply** group: Enables splitting long replies into smaller chunks, with interval timing and splitting modes [astrbot/core/config/default.py:84-101]():

  - `split_mode`: text splitting mode (`regex` or `words`) [astrbot/core/config/default.py:90]().
  - `regex`: pattern to split by sentences or paragraphs [astrbot/core/config/default.py:91]().
  - `interval_method`, `interval`: Delay strategy between segments [astrbot/core/config/default.py:87-88]().

### Platform-Specific Constraints - Telegram Example

Telegram enforces a hard limit of 4096 characters per message. The `TelegramPlatformEvent` class enforces this via the internal `_split_message` method that splits text according to predefined patterns like paragraphs and sentences for natural breaks. It then sends these chunks sequentially ensuring compliance with Telegram limits.

```mermaid
classDiagram
    class TelegramPlatformEvent {
      +MAX_MESSAGE_LENGTH: int = 4096
      +SPLIT_PATTERNS: dict
      +_split_message(text: str) -> list[str]
      +_send_text_chunks(client, text: str, payload) -> None
    }
```
**Title: Telegram Platform Event Segmentation**

Sources:
[astrbot/core/config/default.py:74-101]()

---

## Unified Webhook Configuration

AstrBot provides a unified webhook system for a subset of supported platforms, allowing multiple platform instances to share a single webhook endpoint managed centrally by the dashboard. This abstraction simplifies deployment and scaling by consolidating webhook handlers.

### Supported Unified Webhook Platforms

The platforms supporting unified webhook mode are enumerated in the constant `WEBHOOK_SUPPORTED_PLATFORMS` [astrbot/core/config/default.py:54-60]():

```python
WEBHOOK_SUPPORTED_PLATFORMS = [
    "qq_official_webhook",
    "weixin_official_account",
    "wecom",
    "wecom_ai_bot",
    "slack",
    "lark",
    "line",
]
```

These platforms can enable unified webhook mode via config flags and provide a webhook UUID to denote the shared webhook endpoint. For example, `QQOfficialWebhookPlatformAdapter` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-98]() checks for `unified_webhook_mode` in its configuration [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109](). The `QQOfficialWebhook` class handles the webhook callback logic, including signature verification [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:165-170]().

### Unified Webhook Flow

```mermaid
graph TD
    TP["ThirdPartyPlatform"] -->|"HTTP POST/GET /webhooks/platforms/{webhook_uuid}"| FAPI["astrbot/dashboard/api/platform.py"]
    FAPI -->|"handle_webhook_callback"| PS["PlatformService"]
    PS -->|"dispatch"| PA["QQOfficialWebhookPlatformAdapter"]
    PA -->|"verify"| PA_VERIFY["QQOfficialWebhook._verify_qq_webhook_signature"]
    PA_VERIFY -->|"valid"| PA_PROCESS["QQOfficialWebhook._commit"]
    PA_PROCESS -->|"create_event"| ABM["AstrBotMessage"]
    ABM -->|"commit_event"| EQ["event_queue"]
    EQ -->|"consumed"| EB["EventBus"]
```
**Title: Unified Webhook Data Flow**

Sources:
[astrbot/core/config/default.py:54-60]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-98]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:94]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:165-170]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:199-201]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:188-198]()
[astrbot/dashboard/api/platform.py:96-98]()

---

## Platform-Specific Connection Settings: Personal WeChat (weixin_oc)

The Personal WeChat adapter uses QR code scan login and polling for message retrieval. Its connection parameters are customizable through `PERSONAL_WECHAT_CONFIG_METADATA` in the configuration [astrbot/core/config/default.py:14-52]().

### Key Connection Settings

| Setting | Type | Description |
|---|---|---|
| `weixin_oc_base_url` | string | Base API URL, default `https://ilinkai.weixin.qq.com` |
| `weixin_oc_bot_type` | string | Bot `bot_type` scan parameter, default `"3"` |
| `weixin_oc_qr_poll_interval` | int | QR code status polling interval in seconds |
| `weixin_oc_long_poll_timeout_ms` | int | Long polling timeout for `getUpdates` endpoint (milliseconds) |
| `weixin_oc_api_timeout_ms` | int | HTTP request timeout in milliseconds |
| `weixin_oc_token` | string | Authentication token written automatically post-login, can be manually filled |

These settings govern how the adapter polls and maintains the Personal WeChat session state.

Sources:
[astrbot/core/config/default.py:14-52]()

---

## Platform Manager and Configuration Integration

`PlatformManager` is the core platform orchestration class that loads platform adapter instances based on configuration and applies global `platform_settings`. It initializes adapters asynchronously and manages their lifecycle tasks.

- The manager accesses `platform_settings` for shared behavior flags like `unique_session`.
- The manager calls `ensure_platform_webhook_config()` to set up unified webhook config if enabled.
- During platform loading, it validates and sanitizes platform IDs and dynamically imports platform adapter classes based on config.

```mermaid
graph LR
  subgraph "Configuration"
    PC["platform_settings dict"]
  end

  subgraph "Core Systems"
    PM["PlatformManager"]
  end

  subgraph "Platform Runtime"
    PA["QQOfficialWebhookPlatformAdapter"]
    EQ["event_queue"]
  end

  PC --> PM
  PM -->|"Initializes with platform_settings"| PA
  PA -->|"Commits events to"| EQ
```
**Title: Platform Manager and Configuration Integration**

Sources:
[astrbot/core/config/default.py:65-108]()

---

## Configuration to Code Entity Mapping

To bridge from natural language configuration concepts to specific code entities, the following associations are critical:

```mermaid
graph LR
    subgraph "Code Entities"
        DC["DEFAULT_CONFIG astrbot/core/config/default.py"]
        PW["PERSONAL_WECHAT_CONFIG_METADATA astrbot/core/config/default.py"]
        QOWA["QQOfficialWebhookPlatformAdapter qo_webhook_adapter.py"]
        QOW["QQOfficialWebhook qo_webhook_server.py"]
    end
    
    subgraph "Settings Keys"
        PS["platform_settings"]
        WHP["WEBHOOK_SUPPORTED_PLATFORMS"]
        WEIXIN_OC_SETTINGS["weixin_oc_* settings"]
        UNIFIED_WEBHOOK_MODE["unified_webhook_mode"]
    end

    DC --> PS
    DC --> WHP
    DC --> PW
    PS --> UNIFIED_WEBHOOK_MODE
    PW --> WEIXIN_OC_SETTINGS
    QOWA -->|"Uses"| UNIFIED_WEBHOOK_MODE
    QOWA -->|"Initializes"| QOW
    QOW -->|"Handles"| WEIXIN_OC_SETTINGS
```
**Title: Platform Settings Code Entity Mapping**

Sources:
[astrbot/core/config/default.py:14-60]()
[astrbot/core/config/default.py:65-108]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-110]()
[astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:74-82]()

---

## Special Message Handling Flags

Several miscellaneous flags in `platform_settings` control corner cases in message handling:

| Field | Type | Default | Description |
|---|---|---|---|
| `unique_session` | bool | false | Each platform connection maintains separate contexts [astrbot/core/config/default.py:68]() |
| `empty_mention_waiting` | bool | true | Whether to hold messages that contain only a mention [astrbot/core/config/default.py:103]() |
| `empty_mention_waiting_need_reply` | bool | true | Whether to reply to trigger the bot when holding [astrbot/core/config/default.py:104]() |
| `friend_message_needs_wake_prefix` | bool | false | Direct friend messages require wake prefix [astrbot/core/config/default.py:105]() |
| `ignore_bot_self_message` | bool | false | Ignore messages sent by the bot's own account [astrbot/core/config/default.py:106]() |
| `ignore_at_all` | bool | false | Ignore @all or @everyone mentions [astrbot/core/config/default.py:107]() |

These settings refine how the bot reacts in nuanced conversation scenarios.

Sources:
[astrbot/core/config/default.py:68]()
[astrbot/core/config/default.py:103-107]()

---

# Summary

The **Platform Settings Configuration** domain defines global, platform-agnostic settings that govern message filtering, rate limiting, reply formatting, and platform connection strategies across all platform adapters in AstrBot.

Key configuration elements are maintained in `DEFAULT_CONFIG` [astrbot/core/config/default.py:65-108]() and accessed by platform management and pipeline processing stages during runtime. Unified webhook support simplifies deployments by enabling central webhook routing for supported platforms like WeCom and QQ official webhook [astrbot/core/config/default.py:54-60]().

Platform-specific connection parameters like those for Personal WeChat (`weixin_oc`) are also integrated into this configuration layer [astrbot/core/config/default.py:14-52](), providing a unified declarative approach to managing multi-platform behavior.

Sources:
- [astrbot/core/config/default.py:14-60]()
- [astrbot/core/config/default.py:65-108]()
- [astrbot/core/config/default.py:68]()
- [astrbot/core/config/default.py:103-107]()
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-110]()
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:74-82]()
- [astrbot/dashboard/api/platform.py:96-98]()

---

# Page: Provider Settings Configuration

# Provider Settings Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [dashboard/src/components/provider/ProviderChatCompletionPanel.vue](dashboard/src/components/provider/ProviderChatCompletionPanel.vue)
- [dashboard/src/components/provider/ProviderSourcesPanel.vue](dashboard/src/components/provider/ProviderSourcesPanel.vue)
- [dashboard/src/components/shared/ItemCard.vue](dashboard/src/components/shared/ItemCard.vue)
- [dashboard/src/composables/useProviderSources.ts](dashboard/src/composables/useProviderSources.ts)
- [dashboard/src/i18n/locales/en-US/features/provider.json](dashboard/src/i18n/locales/en-US/features/provider.json)
- [dashboard/src/i18n/locales/ru-RU/features/provider.json](dashboard/src/i18n/locales/ru-RU/features/provider.json)
- [dashboard/src/i18n/locales/zh-CN/features/provider.json](dashboard/src/i18n/locales/zh-CN/features/provider.json)
- [dashboard/src/scss/_override.scss](dashboard/src/scss/_override.scss)
- [dashboard/src/utils/providerUtils.js](dashboard/src/utils/providerUtils.js)
- [dashboard/src/views/ProviderPage.vue](dashboard/src/views/ProviderPage.vue)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document covers the provider configuration system in AstrBot, which manages AI service providers including LLM chat completion, agent runners, speech-to-text (STT), text-to-speech (TTS), embedding, and rerank services. The configuration system consists of three main components:

1. **Provider Sources** (`provider_sources` array): API credentials, proxy settings, and endpoints for AI services `[astrbot/core/config/default.py:109-109]()`.
2. **Provider Instances** (`provider` array): Specific model configurations that reference provider sources `[astrbot/core/config/default.py:110-110]()`.
3. **Provider Settings** (`provider_settings` object): Runtime behavior configuration for model usage, context management, and agent execution `[astrbot/core/config/default.py:111-178]()`.

The provider system is orchestrated by the core management logic and frontend composables, handling instantiation, hot-reloading, session-based provider selection, and provider change notifications `[dashboard/src/composables/useProviderSources.ts:46-70]()`.

Sources: [astrbot/core/config/default.py:109-178](), [dashboard/src/composables/useProviderSources.ts:46-70]()

## Configuration Structure Overview

The provider configuration system is structured within the `DEFAULT_CONFIG` dictionary `[astrbot/core/config/default.py:65-65]()`.

### Diagram: Provider Configuration Hierarchy
```mermaid
graph TB
    subgraph "DEFAULT_CONFIG [astrbot/core/config/default.py]"
        SOURCES["provider_sources: []<br/>API credentials & endpoints"]
        INSTANCES["provider: []<br/>Model instances (LLM/STT/TTS)"]
        
        subgraph "provider_settings: {}"
            CORE["Provider Selection<br/>• enable<br/>• default_image_caption_provider_id<br/>• provider_pool"]
            WEBSEARCH["Web Search<br/>• web_search<br/>• websearch_provider<br/>• websearch_*_key"]
            FILE_EXTRACT["File Extraction<br/>• file_extract.enable<br/>• file_extract.provider"]
            PROACTIVE["Proactive Capability<br/>• proactive_capability.add_cron_tools"]
            COMPUTER_USE["Computer Use<br/>• computer_use_runtime<br/>• computer_use_require_admin"]
            SANDBOX["Sandbox<br/>• sandbox.booter<br/>• sandbox.shipyard_*<br/>• sandbox.cua_*"]
            IMAGE_COMPRESS["Image Compression<br/>• image_compress_enabled<br/>• image_compress_options"]
            OTHER["Other Settings<br/>• wake_prefix<br/>• streaming_response<br/>• show_tool_use_status<br/>• buffer_intermediate_messages<br/>• quoted_message_parser<br/>• unsupported_streaming_strategy<br/>• reachability_check"]
        end
    end

    SOURCES --> INSTANCES
    INSTANCES --> CORE
    CORE --> WEBSEARCH
    CORE --> FILE_EXTRACT
    CORE --> PROACTIVE
    CORE --> COMPUTER_USE
    CORE --> SANDBOX
    CORE --> IMAGE_COMPRESS
    CORE --> OTHER
```

**Provider Configuration Flow:**

1. **Source Definition**: Users define a "Provider Source" containing API keys and base URLs in `provider_sources` `[astrbot/core/config/default.py:109-109]()`.
2. **Model Instance Creation**: Specific model instances are created in the `provider` list, referencing a source by ID `[astrbot/core/config/default.py:110-110]()`.
3. **Management**: The `useProviderSources` composable loads and coordinates these elements for runtime management and dashboard display `[dashboard/src/composables/useProviderSources.ts:46-70]()`.

Sources: [astrbot/core/config/default.py:65-110](), [dashboard/src/composables/useProviderSources.ts:46-70]()

## Provider Sources vs Instances (Two-Tier Configuration)

AstrBot decouples API authentication and endpoint configurations from specific model selections:
- **Provider Sources (`provider_sources`)**: Store service-level properties such as `api_base`, `api_key`, proxy addresses, and template types (e.g., `openai`, `anthropic`, `dashscope`) `[dashboard/src/composables/useProviderSources.ts:86-132]`.
- **Provider Instances (`provider`)**: Reference a `provider_source_id` and specify particular model identifiers (`model`) across multiple categories including `chat_completion`, `speech_to_text`, `text_to_speech`, `embedding`, and `rerank` `[dashboard/src/composables/useProviderSources.ts:86-92]()`.

Sources: [astrbot/core/config/default.py:109-110](), [dashboard/src/composables/useProviderSources.ts:86-132]()

## Provider Selection and Management

### Basic Provider Control

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `enable` | `bool` | `True` | Master switch for LLM functionality `[astrbot/core/config/default.py:112-112]()`. |
| `default_image_caption_provider_id` | `string` | `""` | ID of the default provider for image captioning `[astrbot/core/config/default.py:113-113]()`. |
| `provider_pool` | `list` | `["*"]` | Filter list of available provider IDs; `"*"` allows all `[astrbot/core/config/default.py:115-115]()`. |

### Implementation Mapping

The provider system links high-level user requirements to internal configuration keys and dashboard logic. The `ProviderPage.vue` component `[dashboard/src/views/ProviderPage.vue:1-60]()` is central to managing provider sources and instances through the UI. The `useProviderSources` composable `[dashboard/src/composables/useProviderSources.ts:46-46]()` handles the state and logic for provider management.

### Diagram: Provider System Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        USER_REQ[""Configure AI Providers""]
        UI_TAB[""ProviderPage.vue""]
        PROVIDER_TYPE_SELECTION[""Chat Completion, Speech to Text, etc.""]
    end

    subgraph CodeEntitySpace
        DEFAULT_CONFIG_PROVIDER_SOURCES["DEFAULT_CONFIG.provider_sources [astrbot/core/config/default.py:109]"]
        DEFAULT_CONFIG_PROVIDER_INSTANCES["DEFAULT_CONFIG.provider [astrbot/core/config/default.py:110]"]
        PROVIDER_PAGE_VUE["dashboard/src/views/ProviderPage.vue"]
        USE_PROVIDER_SOURCES_COMPOSABLE["useProviderSources() [dashboard/src/composables/useProviderSources.ts:46]"]
        SELECTED_PROVIDER_TYPE_REF["selectedProviderType (ref) [dashboard/src/composables/useProviderSources.ts:60]"]
        PROVIDER_TYPES_COMPUTED["providerTypes (computed) [dashboard/src/composables/useProviderSources.ts:80]"]
        RESOLVE_DEFAULT_TAB_FUNC["resolveDefaultTab() [dashboard/src/composables/useProviderSources.ts:24]"]
        PROVIDER_SOURCES_PANEL_VUE["dashboard/src/components/provider/ProviderSourcesPanel.vue"]
    end

    USER_REQ --> UI_TAB
    UI_TAB --> PROVIDER_PAGE_VUE
    PROVIDER_PAGE_VUE --> USE_PROVIDER_SOURCES_COMPOSABLE
    USE_PROVIDER_SOURCES_COMPOSABLE --> SELECTED_PROVIDER_TYPE_REF
    USE_PROVIDER_SOURCES_COMPOSABLE --> PROVIDER_TYPES_COMPUTED
    SELECTED_PROVIDER_TYPE_REF --> RESOLVE_DEFAULT_TAB_FUNC
    PROVIDER_PAGE_VUE --> PROVIDER_SOURCES_PANEL_VUE
    PROVIDER_SOURCES_PANEL_VUE --> DEFAULT_CONFIG_PROVIDER_SOURCES
    PROVIDER_SOURCES_PANEL_VUE --> DEFAULT_CONFIG_PROVIDER_INSTANCES
    PROVIDER_TYPE_SELECTION --> SELECTED_PROVIDER_TYPE_REF
```

Sources: [astrbot/core/config/default.py:109-115](), [dashboard/src/composables/useProviderSources.ts:24-87](), [dashboard/src/views/ProviderPage.vue:1-60]()

## Context Management

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `max_quoted_fallback_images` | `int` | `20` | Maximum number of images to include from quoted messages if the primary image fails `[astrbot/core/config/default.py:137-137]()`. |
| `quoted_message_parser` | `object` | `{...}` | Settings for parsing quoted messages, including depth limits for component chains and forward nodes `[astrbot/core/config/default.py:138-143]()`. |

Sources: [astrbot/core/config/default.py:137-143]()

## Agent, Tool, and Sandbox Configuration

### Agent Runners

AstrBot supports different execution environments for agents via the `agent_runner` configuration `[astrbot/core/config/default.py:179-182]()`.

| Runner Type | Description | Related Settings |
| :--- | :--- | :--- |
| `local` | Internal tool-calling loop managed by AstrBot | `agent_runner.config` `[astrbot/core/config/default.py:181-181]()` |
| Other types (e.g., Dify, Coze, Dashscope) | Delegates to external agent services | Specific provider IDs for each service |

### Sandbox and Computer Use

For code execution and "Computer Use" capabilities, AstrBot integrates with sandbox environments `[astrbot/core/config/default.py:154-172]()`.

### Diagram: Sandbox Execution Configuration Mapping
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        USER_CODE[""Run this python script""]
    end

    subgraph CodeEntitySpace
        COMPUTER_USE_RUNTIME["provider_settings.computer_use_runtime [astrbot/core/config/default.py:154]"]
        SANDBOX_CONFIG["provider_settings.sandbox [astrbot/core/config/default.py:156]"]
        SHIPYARD_NEO_ENDPOINT["sandbox.shipyard_neo_endpoint [astrbot/core/config/default.py:162]"]
        CUA_IMAGE_CONFIG["sandbox.cua_image [astrbot/core/config/default.py:166]"]
    end

    USER_CODE --> COMPUTER_USE_RUNTIME
    COMPUTER_USE_RUNTIME --> SANDBOX_CONFIG
    SANDBOX_CONFIG --> SHIPYARD_NEO_ENDPOINT
    SANDBOX_CONFIG --> CUA_IMAGE_CONFIG
```

* `computer_use_runtime`: Determines the environment for agent actions (`none`, `local`, or `sandbox`) `[astrbot/core/config/default.py:154-154]()`.
* `computer_use_require_admin`: If `True`, computer use requires administrator privileges `[astrbot/core/config/default.py:155-155]()`.
* `sandbox.booter`: Specifies the sandbox bootloader, e.g., `shipyard_neo` `[astrbot/core/config/default.py:157-157]()`.
* `sandbox.shipyard_neo_endpoint`: Endpoint for Shipyard Neo `[astrbot/core/config/default.py:162-162]()`.
* `sandbox.cua_image`: Configures the Computer Use Agent image `[astrbot/core/config/default.py:166-166]()`.

Sources: [astrbot/core/config/default.py:154-182]()

## Specialized Capabilities

### Web Search and File Extraction

* **Web Search**: Supports multiple providers including `tavily`, `bocha`, `brave`, `baidu_app_builder`, `firecrawl`, `exa`, and `anysearch` `[astrbot/core/config/default.py:118-125]()`.
* **File Extraction**: Integrated via `moonshotai` for document processing `[astrbot/core/config/default.py:146-150]()`.

### Safety and Streaming

* **Streaming**: `streaming_response` enables real-time output from the LLM `[astrbot/core/config/default.py:133-133]()`.
* **Show Tool Use Status**: `show_tool_use_status` and `show_tool_call_result` control visibility of agent tool execution `[astrbot/core/config/default.py:134-135]()`.
* **Buffer Intermediate Messages**: `buffer_intermediate_messages` determines if intermediate agent messages are buffered `[astrbot/core/config/default.py:136-136]()`.
* **Unsupported Streaming Strategy**: `unsupported_streaming_strategy` defines how to handle streaming on platforms that don't natively support it, e.g., `realtime_segmenting` `[astrbot/core/config/default.py:144-144]()`.
* **Reachability Check**: `reachability_check` enables checking provider availability `[astrbot/core/config/default.py:145-145]()`.

Sources: [astrbot/core/config/default.py:118-125](), [astrbot/core/config/default.py:133-150]()

---

# Page: Feature Configuration

# Feature Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



This page documents the feature-level configuration mechanisms within AstrBot (`DEFAULT_CONFIG` in `astrbot/core/config/default.py:65-192]`), which control platform filtering policies, execution runtimes, AI agent behaviors, tool execution sandboxes, safety modes, and advanced routing features. These settings are distinct from platform connection adapters and LLM provider credentials, focusing entirely on runtime policy enforcement and agent feature flags.

---

## 1. Feature Configuration Hierarchy and Data Flow

Feature configurations are defined as hierarchical dictionaries inside `DEFAULT_CONFIG` [astrbot/core/config/default.py:65-192](). At startup, these settings are read by pipeline stages—specifically `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136]()—and mapped into immutable build configurations like `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:161-193]() to control agent instantiation.

Title: Feature Configuration Hierarchy to Code Entities
```mermaid
graph TB
    Config["DEFAULT_CONFIG (default.py:65)"] --> PlatformSettings["platform_settings (default.py:67)"]
    Config --> ProviderSettings["provider_settings (default.py:111)"]
    Config --> AgentRunner["agent_runner (default.py:179)"]
    Config --> SubagentOrch["subagent_orchestrator (default.py:188)"]

    PlatformSettings --> Whitelist["enable_id_white_list"]
    PlatformSettings --> RateLimit["rate_limit"]
    
    ProviderSettings --> ComputerUse["computer_use_runtime"]
    ProviderSettings --> Sandbox["sandbox"]
    ProviderSettings --> FileExtract["file_extract"]

    subgraph "Code_Entity_Space"
        InternalStage["InternalAgentSubStage (internal.py:54)"]
        BuildConfig["MainAgentBuildConfig (astr_main_agent.py:161)"]
        ToolExec["FunctionToolExecutor (astr_agent_tool_exec.py:58)"]
    end

    PlatformSettings --> InternalStage
    ProviderSettings --> InternalStage
    InternalStage --> BuildConfig
    BuildConfig --> ToolExec
```

**Sources**: [astrbot/core/config/default.py:65-192](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_main_agent.py:161-193]()

---

## 2. Platform Behavior and Policy Features

Platform-level features manage incoming traffic restrictions, access control lists, rate limiting, and output formatting rules under the `platform_settings` dictionary [astrbot/core/config/default.py:67-108]().

- **Rate Limiting (`rate_limit`)**: Enforces rate control per user/session. Fields include `time` (window in seconds), `count` (maximum messages), and `strategy` (either `"stall"` to queue requests or `"discard"` to drop excess messages) [astrbot/core/config/default.py:69-73]().
- **Whitelist Filtering (`enable_id_white_list`)**: Restricts bot usage to authorized Unified Message Origins (UMOs) listed in `id_whitelist` [astrbot/core/config/default.py:76-78]().
- **Segmented Reply (`segmented_reply`)**: Breaks long LLM responses into smaller segments using regex or character boundaries (`split_mode`) with configurable delays (`interval`) [astrbot/core/config/default.py:84-101]().

**Sources**: [astrbot/core/config/default.py:67-108]()

---

## 3. AI Agent Runners and Context Management

The execution environment of the AI agent is governed by `agent_runner` and specific model parameters inside `provider_settings` [astrbot/core/config/default.py:111-182]().

- **Agent Runner Types (`agent_runner.runner_type`)**: Specifies the active runtime backend, such as `local`, `dify`, `coze`, `dashscope`, or `deerflow` [astrbot/core/config/default.py:180]().
- **Context Limit Strategies**: Handled via `MainAgentBuildConfig.context_limit_reached_strategy` (e.g., `truncate_by_turns`), working alongside LLM compression instructions and keep-ratios [astrbot/core/astr_main_agent.py:189-193]().
- **Quoted Message Parsing (`quoted_message_parser`)**: Defines limits on recursion depth and node fetching when parsing quoted message chains [astrbot/core/config/default.py:138-143]().

**Sources**: [astrbot/core/config/default.py:111-182](), [astrbot/core/astr_main_agent.py:161-193]()

---

## 4. Tool Execution, Sandbox, and Computer Use

Tool execution parameters govern how safely and under what runtime environment local or shell-based tools are executed.

- **Computer Use Runtime (`computer_use_runtime`)**: Can be set to `"none"`, `"local"`, or `"sandbox"`, which dictates whether tools like `ExecuteShellTool` or `PythonTool` are loaded into the `ToolSet` [astrbot/core/config/default.py:154]() [tests/unit/test_astr_agent_tool_exec.py:51-84]().
- **Sandbox Configuration (`sandbox`)**: Controls integration with secure containers via drivers like `shipyard_neo`, specifying endpoints, access tokens, TTL, and Computer Use Agent (CUA) parameters [astrbot/core/config/default.py:156-172]().
- **Execution Enforcement**: Managed by `FunctionToolExecutor` [astrbot/core/astr_agent_tool_exec.py:58-189](), which handles permission guarding, tool timeouts, and background task dispatching [astrbot/core/astr_agent_tool_exec.py:144-189]().

**Sources**: [astrbot/core/config/default.py:154-172](), [astrbot/core/astr_agent_tool_exec.py:58-189](), [tests/unit/test_astr_agent_tool_exec.py:51-84]()

---

## 5. Subagent Orchestration

Subagent routing is controlled through the `subagent_orchestrator` block [astrbot/core/config/default.py:188-193]() and integrated into `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:133]() via `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:133]().

- **`main_enable`**: Master switch activating subagent delegation mode [astrbot/core/config/default.py:189]().
- **`router_system_prompt`**: Sets the persona prompt directing the main model to act as a task router using `HandoffTool` instances [astrbot/core/config/default.py:191-193]().
- **`remove_main_duplicate_tools`**: Strips tools from the main LLM toolset if they already exist on assigned subagents [astrbot/core/config/default.py:190]().

**Sources**: [astrbot/core/config/default.py:188-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136]()

---

## 6. Media and Proactive Capabilities

- **Web Search**: Integrates web search providers (`websearch_provider` such as Tavily, Bocha, Brave, Firecrawl, Exa, or Baidu) with API keys defined in `provider_settings` [astrbot/core/config/default.py:117-126]().
- **File Extraction (`file_extract`)**: Enables document parsing through services like Moonshot AI [astrbot/core/config/default.py:146-150]().
- **Proactive Capability (`proactive_capability.add_cron_tools`)**: Injects `FutureTaskTool` into the agent's toolset to allow scheduled task creation via the `CronJobManager` [astrbot/core/config/default.py:151-153]() [astrbot/core/cron/manager.py:100-105]().

**Sources**: [astrbot/core/config/default.py:116-177](), [astrbot/core/cron/manager.py:100-105]()

---

## 7. Configuration Mapping to Code Entities

Title: Configuration Key to Code Entity Mapping
```mermaid
graph TD
    ConfigKey1["provider_settings.computer_use_runtime"] --> CodeClass1["ExecuteShellTool / LocalPythonTool (astr_agent_tool_exec.py:38)"]
    ConfigKey2["provider_settings.proactive_capability.add_cron_tools"] --> CodeClass2["FutureTaskTool (cron_tools.py)"]
    ConfigKey3["provider_settings.sandbox"] --> CodeClass3["SandboxEnvironment (default.py:156)"]
    ConfigKey4["subagent_orchestrator"] --> CodeClass4["HandoffTool (handoff.py)"]
    ConfigKey5["provider_settings.file_extract"] --> CodeClass5["extract_file_moonshotai (file_extract.py)"]

    subgraph "Execution_Stage"
        InternalStage["InternalAgentSubStage (internal.py:54)"]
        ToolExecutor["FunctionToolExecutor (astr_agent_tool_exec.py:58)"]
    end

    CodeClass1 --> ToolExecutor
    CodeClass2 --> ToolExecutor
    CodeClass4 --> ToolExecutor
    InternalStage --> ToolExecutor
```

**Sources**: [astrbot/core/config/default.py:65-192](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_agent_tool_exec.py:34-50]()

---

# Page: Configuration API and Management

# Configuration API and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/astrbot_config_mgr.py](astrbot/core/astrbot_config_mgr.py)
- [astrbot/core/config/astrbot_config.py](astrbot/core/config/astrbot_config.py)
- [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py](astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py)
- [astrbot/dashboard/api/config_profiles.py](astrbot/dashboard/api/config_profiles.py)
- [dashboard/src/components/config/AstrBotCoreConfigWrapper.vue](dashboard/src/components/config/AstrBotCoreConfigWrapper.vue)
- [dashboard/src/components/config/UnsavedChangesConfirmDialog.vue](dashboard/src/components/config/UnsavedChangesConfirmDialog.vue)
- [dashboard/src/i18n/locales/en-US/features/config.json](dashboard/src/i18n/locales/en-US/features/config.json)
- [dashboard/src/i18n/locales/ru-RU/features/config.json](dashboard/src/i18n/locales/ru-RU/features/config.json)
- [dashboard/src/i18n/locales/zh-CN/features/config.json](dashboard/src/i18n/locales/zh-CN/features/config.json)
- [dashboard/src/views/ConfigPage.vue](dashboard/src/views/ConfigPage.vue)
- [docs/en/use/cli.md](docs/en/use/cli.md)
- [docs/zh/use/cli.md](docs/zh/use/cli.md)
- [tests/test_cli_run.py](tests/test_cli_run.py)
- [tests/test_weixin_oc_state_persistence.py](tests/test_weixin_oc_state_persistence.py)
- [tests/unit/test_astrbot_config_manager.py](tests/unit/test_astrbot_config_manager.py)
- [tests/unit/test_config.py](tests/unit/test_config.py)
- [tests/unit/test_config_profile_service.py](tests/unit/test_config_profile_service.py)
- [tests/unit/test_core_lifecycle.py](tests/unit/test_core_lifecycle.py)

</details>



This page covers the technical implementation of AstrBot's configuration persistence, runtime validation, hot-reloading, configuration profiles (`AstrBotConfigManager`), configuration routing (`UmopConfigRouter`), and backend REST APIs supporting the dashboard configuration interfaces.

---

## Configuration Persistence and the `AstrBotConfig` Class

The core persistence abstraction is implemented by the `AstrBotConfig` class, which subclasses Python's built-in `dict` to provide attribute-style dot-notation access alongside thread-safe transactional file saving [astrbot/core/config/astrbot_config.py:33-37]().

### Initialization and Schema Loading
When instantiated, `AstrBotConfig` accepts a `config_path`, a `default_config` template, or a JSON configuration `schema` [astrbot/core/config/astrbot_config.py:45-50](). If the configuration file does not exist on disk, it initializes with defaults and persists immediately, setting `first_deploy = True` [astrbot/core/config/astrbot_config.py:66-71](). 

Key technical characteristics of `AstrBotConfig`:
- **Integrity Validation:** Recursively checks loaded configurations against reference templates via `check_config_integrity()` to inject missing fields without overriding existing user settings [astrbot/core/config/astrbot_config.py:93-94, 172-187]().
- **Migration Hooks:** Automatically invokes `migrate_config_on_load()` when legacy configuration versions are detected [astrbot/core/config/astrbot_config.py:90-91]().
- **Concurrency Control:** Utilizes threading locks (`_save_state_lock`, `_save_commit_lock`) and revision counters (`_save_revision`, `_save_committed_revision`) to coordinate concurrent writes and avoid race conditions [astrbot/core/config/astrbot_config.py:57-60]().

### Diagram: Persistence and Loading Code Entity Mapping
Title: "Persistence and Loading Code Entity Mapping"

```mermaid
graph TD
    subgraph "Storage Space"
        JSONFile["cmd_config.json"]
        SPStore["SharedPreferences (abconf_mapping)"]
    end

    subgraph "Core Entity Space"
        ABC["AstrBotConfig\n(astrbot/core/config/astrbot_config.py)"]
        ACM["AstrBotConfigManager\n(astrbot/core/astrbot_config_mgr.py)"]
        CPS["ConfigProfileService\n(astrbot/dashboard/services/config_service.py)"]
    end

    JSONFile -->|"Loaded/Saved via check_config_integrity()"| ABC
    ABC -->|"Managed by"| ACM
    SPStore -->|"Persists profile mapping"| ACM
    ACM -->|"Exposes via CRUD methods"| CPS
```

Sources: [astrbot/core/config/astrbot_config.py:33-187](), [astrbot/core/astrbot_config_mgr.py:32-70](), [tests/unit/test_config.py:60-124]()

---

## Configuration Profiles System (`AstrBotConfigManager` and `ConfigProfileService`)

AstrBot supports multi-tenant and multi-instance configuration profiles via the configuration manager (`AstrBotConfigManager`) and `ConfigProfileService`.

### `AstrBotConfigManager`
Defined in `astrbot/core/astrbot_config_mgr.py`, `AstrBotConfigManager` maintains a registry of active configuration profiles (`self.confs`) mapping profile UUIDs or `"default"` to `AstrBotConfig` instances [astrbot/core/astrbot_config_mgr.py:32-45](). 
- **Mapping Persistence:** Profile metadata (such as profile name, file path, and profile ID) is serialized under the `abconf_mapping` key via `SharedPreferences` [astrbot/core/astrbot_config_mgr.py:54-70]().
- **Resolution:** The `get_conf(umo)` method evaluates Unified Message Origins (UMO) through the underlying `UmopConfigRouter` to select the appropriate profile, falling back to the `default` configuration if no specific binding exists [astrbot/core/astrbot_config_mgr.py:113-165]().

### `ConfigProfileService`
The service layer (`ConfigProfileService`) wraps `AstrBotConfigManager` to service dashboard API calls for creating, renaming, and deleting isolated configuration profiles [tests/unit/test_config_profile_service.py:31-60](). It handles side-effect propagation such as reloading pipeline schedulers upon profile mutation [tests/unit/test_config_profile_service.py:40-60]().

Sources: [astrbot/core/astrbot_config_mgr.py:32-195](), [astrbot/dashboard/services/config_service.py](), [tests/unit/test_config_profile_service.py:10-60]()

---

## Configuration Validation and Schema Enforcement

The dashboard and core services validate configuration payloads against schema structures (`CONFIG_METADATA_2`, `CONFIG_METADATA_3`) [astrbot/dashboard/services/config_service.py:17-22]().

### Validation Pipeline
The function `validate_config(data, schema, is_core)` recursively traverses incoming dictionaries against metadata schemas to ensure type correctness [astrbot/dashboard/services/config_service.py:206-213]().
- **Type Coercion & Checking:** Helper utilities such as `try_cast()` and `_expect_type()` coerce string values into typed parameters (`int`, `float`) and append descriptive error messages when validation fails [astrbot/dashboard/services/config_service.py:48-74]().
- **Template Lists:** `_validate_template_list()` verifies structural integrity for dynamic lists (such as template-driven providers or platform configurations) against nested schema templates [astrbot/dashboard/services/config_service.py:77-105]().

### Diagram: Configuration Update & Validation Execution Flow
Title: "Configuration Update & Validation Execution Flow"

```mermaid
sequenceDiagram
    participant API as "Config API Endpoint\n(astrbot/dashboard/api/config_profiles.py)"
    participant VCS as "ConfigProfileService\n(astrbot/dashboard/services/config_service.py)"
    participant VAL as "validate_config()"
    participant ACM as "AstrBotConfigManager\n(astrbot/core/astrbot_config_mgr.py)"
    participant ABC as "AstrBotConfig\n(astrbot/core/config/astrbot_config.py)"

    API->>VCS: "update_config(payload)"
    VCS->>VAL: "validate_config(payload, schema, is_core)"
    VAL-->>VCS: "errors list / validated dict"
    alt Validation Successful
        VCS->>ACM: "get_conf() / save_config()"
        ACM->>ABC: "save_config_async()"
        ABC-->>API: "HTTP 200 OK"
    else Validation Failed
        VCS-->>API: "ApiError (400 Bad Request)"
    end
```

Sources: [astrbot/dashboard/services/config_service.py:17-213](), [astrbot/core/config/astrbot_config.py:1-250]()

---

## Configuration Routing (`UmopConfigRouter`)

The configuration routing mechanism connects incoming message events to specific configuration profiles using **Unified Message Origin (UMO)** identifiers.

### UMO Resolution and Routing
- A UMO string stringifies as `[platform_id]:[message_type]:[session_id]` [astrbot/core/astrbot_config_mgr.py:113-165]().
- `UmopConfigRouter` inspects incoming message contexts to resolve whether a user or group is bound to a custom configuration profile [astrbot/core/astrbot_config_mgr.py:38-42]().
- If a route matches, `AstrBotConfigManager._load_conf_mapping()` retrieves the specific `AstrBotConfig` instance, enabling multi-persona or multi-prompt configurations partitioned by user or chat room [astrbot/core/astrbot_config_mgr.py:113-165]().

Sources: [astrbot/core/astrbot_config_mgr.py:113-165](), [astrbot/core/umop_config_router.py]()

---

## API Endpoints and Dashboard Frontend Integration

Configuration modification and profile management are exposed to the Vue.js frontend through FastAPI endpoints [astrbot/dashboard/api/config_profiles.py]().

- **REST Routes:** Endpoints support fetching system configuration info, listing profiles, creating new profile snapshots, updating specific keys, and validating raw JSON payloads [astrbot/dashboard/api/config_profiles.py]().
- **Visual vs Code Editing:** The frontend supports schema-driven dynamic form components (`AstrBotCoreConfigWrapper.vue`, `AstrBotConfigV4.vue`) alongside raw JSON code editing (`VueMonacoEditor`), ensuring safe payload serialization before hitting `validate_config()` [dashboard/src/views/ConfigPage.vue:3-145](), [dashboard/src/components/config/AstrBotCoreConfigWrapper.vue:1-94]().

Sources: [astrbot/dashboard/api/config_profiles.py](), [astrbot/dashboard/services/config_service.py](), [dashboard/src/views/ConfigPage.vue:3-145](), [dashboard/src/components/config/AstrBotCoreConfigWrapper.vue:1-94]()

---

# Page: Event Bus and Message Routing

# Event Bus and Message Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/computer/booters/shipyard_search_file_util.py](astrbot/core/computer/booters/shipyard_search_file_util.py)
- [astrbot/core/event_bus.py](astrbot/core/event_bus.py)
- [astrbot/core/initial_loader.py](astrbot/core/initial_loader.py)
- [astrbot/core/log.py](astrbot/core/log.py)
- [astrbot/core/pipeline/scheduler.py](astrbot/core/pipeline/scheduler.py)
- [astrbot/core/pipeline/stage.py](astrbot/core/pipeline/stage.py)
- [astrbot/core/utils/http_ssl.py](astrbot/core/utils/http_ssl.py)
- [astrbot/core/utils/llm_metadata.py](astrbot/core/utils/llm_metadata.py)
- [astrbot/utils/__init__.py](astrbot/utils/__init__.py)
- [astrbot/utils/http_ssl_common.py](astrbot/utils/http_ssl_common.py)
- [dashboard/src/components/shared/ConsoleDisplayer.vue](dashboard/src/components/shared/ConsoleDisplayer.vue)
- [dashboard/src/i18n/locales/en-US/features/console.json](dashboard/src/i18n/locales/en-US/features/console.json)
- [dashboard/src/i18n/locales/ru-RU/features/console.json](dashboard/src/i18n/locales/ru-RU/features/console.json)
- [dashboard/src/i18n/locales/ru-RU/features/trace.json](dashboard/src/i18n/locales/ru-RU/features/trace.json)
- [dashboard/src/i18n/locales/zh-CN/features/console.json](dashboard/src/i18n/locales/zh-CN/features/console.json)
- [dashboard/src/stores/common.js](dashboard/src/stores/common.js)
- [dashboard/src/views/ConsolePage.vue](dashboard/src/views/ConsolePage.vue)

</details>



This page documents the event queue system, the `EventBus` dispatch mechanism, and UMOP (Unified Message Origin Point) based routing that enables multi-tenant configuration support in AstrBot. This covers how incoming messages from platforms are queued, routed to the appropriate configuration context, and dispatched to pipeline schedulers for processing.

---

## Purpose and Architecture

The event bus and routing system serves as the central message router of AstrBot, connecting platform adapters (message sources) to the processing pipeline (message handlers). It implements an asynchronous message queue pattern with configuration-aware routing, enabling:

1. **Decoupling**: Platform adapters publish events without knowing about processing logic. Incoming events are encapsulated as `AstrMessageEvent` objects and queued asynchronously for processing by the core pipeline [astrbot/core/event_bus.py:9-11]().
2. **Multi-tenancy Routing**: Different message sessions can use different configurations via UMOP (Unified Message Origin Point) routing. Each event’s `unified_msg_origin` attribute uniquely identifies its origin, which is used to select the correct configuration and processing pipeline context [astrbot/core/event_bus.py:42-43]().
3. **Asynchronous Processing**: Non-blocking event handling with Python’s `asyncio` framework enables scalability and responsiveness.
4. **Concurrency Management**: Multiple pipeline schedulers, each representing a distinct configuration context, can process events concurrently, with task lifecycle carefully managed via `_pending_tasks` to avoid premature garbage collection [astrbot/core/event_bus.py:34-37]().

Sources: [astrbot/core/event_bus.py:9-37](), [astrbot/core/event_bus.py:42-43]()

---

## Core Components and EventBus Dispatch

### Event Queue

The event queue is implemented as an `asyncio.Queue` serving as the central message buffer.

- **Type**: `asyncio.Queue[AstrMessageEvent]` [astrbot/core/event_bus.py:28-28]()
- **Role**: Holds incoming message events from platform adapters until the dispatcher consumes them.
- Supports thread-safe, async-compatible FIFO behavior.
- The dispatcher (`EventBus.dispatch()`) waits asynchronously on this queue [astrbot/core/event_bus.py:39-41]().

Sources: [astrbot/core/event_bus.py:28-41](), [astrbot/core/initial_loader.py:20-36]()

---

### EventBus Class

The `EventBus` encapsulates the core message dispatching logic. It is constructed with `event_queue`, `pipeline_scheduler_mapping`, and `astrbot_config_mgr` [astrbot/core/event_bus.py:26-31]().

Title: Natural-to-Code EventBus Initialization Architecture
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["System Entities"]
    CoreLifecycle["CoreLifecycle"] --> EventQueue["EventQueueBuffer"]
    ConfigManager["ConfigurationManager"] --> EventBusInst["EventBusDispatcher"]
    end

    subgraph CodeEntitySpace ["Code Implementation"]
    CoreLifecycle -->|"instantiates"| InitLoader["AstrBotCoreLifecycle"]
    EventQueue -->|"typed as Queue"| AsyncQueue["asyncio.Queue"]
    ConfigManager -->|"uses"| ACM["AstrBotConfigManager"]
    EventBusInst -->|"defined in"| EB["EventBus"]
    EB -->|"manages"| PendingTasks["EventBus._pending_tasks"]
    end
```
Sources: [astrbot/core/event_bus.py:26-38](), [astrbot/core/initial_loader.py:26-30]()

#### Dispatch Loop

The core method `EventBus.dispatch()` loops infinitely to consume and route events:

- Waits on `event_queue.get()` to receive the next event [astrbot/core/event_bus.py:40-41]().
- Resolves the configuration using `astrbot_config_mgr.get_conf_info(event.unified_msg_origin)` to determine the configuration ID and name [astrbot/core/event_bus.py:42-44]().
- Looks up the target scheduler in `pipeline_scheduler_mapping` [astrbot/core/event_bus.py:46]().
- If found, creates an asynchronous task executing `scheduler.execute(event)`, adds it to `_pending_tasks`, and binds `_on_task_done` [astrbot/core/event_bus.py:52-54]().
- Logs incoming event metadata via `_print_event()` [astrbot/core/event_bus.py:45]().

Sources: [astrbot/core/event_bus.py:39-55]()

Title: EventBus dispatch loop control flow
```mermaid
graph TD
    Start["EventBus.dispatch()"] --> GetEvent["event = await event_queue.get()"]
    GetEvent --> GetConf["conf_info = astrbot_config_mgr.get_conf_info(event.unified_msg_origin)"]
    GetConf --> PrintLog["_print_event(event, conf_name)"]
    PrintLog --> Lookup["scheduler = pipeline_scheduler_mapping.get(conf_id)"]
    Lookup --> Check{"scheduler exists?"}
    Check -->|"No"| LogErr["logger.error(...)"]
    LogErr --> GetEvent
    Check -->|"Yes"| CreateTask["task = asyncio.create_task(scheduler.execute(event))"]
    CreateTask --> AddTask["_pending_tasks.add(task)"]
    AddTask --> AddCb["task.add_done_callback(self._on_task_done)"]
    AddCb --> GetEvent
```
Sources: [astrbot/core/event_bus.py:39-55]()

---

## UMOP Configuration Router

AstrBot uses a UMOP (Unified Message Origin Point) routing system to determine which configuration should handle an incoming message event.

### UMOP Structure and Aliasing

A UMOP string uniquely identifies the message's origin, encoding:
- `platform`: Platform adapter identifier (e.g., `aiocqhttp`, `discord`, `webchat`) [astrbot/core/umo_alias.py:18]()
- `message_type`: Session type (e.g., `GroupMessage`, `FriendMessage`) [astrbot/core/umo_alias.py:19]()
- `session_id`: Unique chat session or group ID [astrbot/core/umo_alias.py:20]()

The `umo_alias` module provides utility functions for parsing and normalizing UMOP names:
- `normalize_umo_name(name)`: Strips whitespace and truncates strings to `MAX_UMO_NAME_LENGTH` (255) [astrbot/core/umo_alias.py:8-11]().
- `get_event_auto_name(event)`: Extracts automatic display names from inbound event metadata, prioritizing group names or falling back to sender IDs [astrbot/core/umo_alias.py:24-51]().

Sources: [astrbot/core/umo_alias.py:8-51]()

---

## Pipeline Scheduler Mapping

The `pipeline_scheduler_mapping` maps configuration IDs to `PipelineScheduler` instances [astrbot/core/event_bus.py:29-34](). Each `PipelineContext` packages the `AstrBotConfig`, `PluginManager`, database helpers, and helper functions [astrbot/core/pipeline/context.py:15-24]().

Sources: [astrbot/core/event_bus.py:29-34](), [astrbot/core/pipeline/context.py:15-24]()

---

## Dashboard Log Routing

AstrBot provides a real-time log stream to the dashboard via a specialized internal event bus for logs, the `LogBroker` [astrbot/core/log.py:146-169]().

Title: Natural-to-Code Dashboard Log Routing Architecture
```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Log Streaming Entities"]
    StandardLogger["StandardLoggingOutput"] --> LogBrokerService["LogBrokerHub"]
    DashboardClient["WebUIDashboardClient"] --> SSEEndpoint["LiveSSEConnection"]
    end

    subgraph CodeEntitySpace ["Code Implementation"]
    StandardLogger -->|"intercepted by"| InterceptHandler["_LoguruInterceptHandler"]
    InterceptHandler -->|"emits to"| QueueHandler["LogQueueHandler"]
    QueueHandler -->|"publishes to"| Broker["LogBroker"]
    DashboardClient -->|"stores in"| PiniaStore["useCommonStore"]
    PiniaStore -->|"renders via"| ConsoleComp["ConsoleDisplayer.vue"]
    end
```
Sources: [astrbot/core/log.py:116-188](), [dashboard/src/stores/common.js:21-145](), [dashboard/src/components/shared/ConsoleDisplayer.vue:142-223]()

- `LogQueueHandler`: Forwards formatted records into `LogBroker` [astrbot/core/log.py:170-187]().
- `LogBroker`: Maintains a bounded `deque` cache (`CACHED_SIZE = 500`) and a list of subscriber `asyncio.Queue` objects for broadcasting log entries [astrbot/core/log.py:146-169]().
- `useCommonStore`: Frontend Pinia store managing the SSE fetch stream and log cache [dashboard/src/stores/common.js:5-145]().
- `ConsoleDisplayer.vue`: Vue component rendering the terminal output [dashboard/src/components/shared/ConsoleDisplayer.vue:50-223]().

Sources: [astrbot/core/log.py:146-188](), [dashboard/src/stores/common.js:21-145](), [dashboard/src/components/shared/ConsoleDisplayer.vue:142-223]()

---

## Code Entity Reference

| Entity | Location | Purpose |
| :--- | :--- | :--- |
| `EventBus` | [astrbot/core/event_bus.py:23-31]() | Event routing and dispatch logic managing incoming queues. |
| `EventBus.dispatch()` | [astrbot/core/event_bus.py:39-55]() | Infinite async loop dispatching queued events. |
| `PipelineScheduler` | [astrbot/core/pipeline/context.py:15-24]() | Orchestrates execution of pipeline stages per configuration. |
| `LogBroker` | [astrbot/core/log.py:146-169]() | Internal broadcast bus for log entries with queue subscribers. |
| `LogQueueHandler` | [astrbot/core/log.py:170-187]() | Logging handler pushing records to the `LogBroker`. |
| `normalize_umo_name` | [astrbot/core/umo_alias.py:8-11]() | Normalizes UMOP names by stripping and length-limiting. |
| `get_event_auto_name` | [astrbot/core/umo_alias.py:24-51]() | Resolves automatic display names from event metadata. |
| `useCommonStore` | [dashboard/src/stores/common.js:5-145]() | Pinia store managing SSE client stream and log cache. |
| `ConsoleDisplayer` | [dashboard/src/components/shared/ConsoleDisplayer.vue:50-223]() | Dashboard component rendering live console logs. |

Sources: [astrbot/core/event_bus.py:23-55](), [astrbot/core/pipeline/context.py:15-24](), [astrbot/core/log.py:146-187](), [astrbot/core/umo_alias.py:8-51](), [dashboard/src/stores/common.js:5-145](), [dashboard/src/components/shared/ConsoleDisplayer.vue:50-223]()

---

# Page: Context API for Plugins

# Context API for Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/__init__.py](astrbot/api/__init__.py)
- [astrbot/api/all.py](astrbot/api/all.py)
- [astrbot/core/backup/__init__.py](astrbot/core/backup/__init__.py)
- [astrbot/core/backup/constants.py](astrbot/core/backup/constants.py)
- [astrbot/core/backup/exporter.py](astrbot/core/backup/exporter.py)
- [astrbot/core/backup/importer.py](astrbot/core/backup/importer.py)
- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/pipeline/content_safety_check/strategies/strategy.py](astrbot/core/pipeline/content_safety_check/strategies/strategy.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/base.py](astrbot/core/star/base.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/star/star_tools.py](astrbot/core/star/star_tools.py)
- [astrbot/core/utils/astrbot_path.py](astrbot/core/utils/astrbot_path.py)
- [astrbot/core/utils/runtime_env.py](astrbot/core/utils/runtime_env.py)
- [dashboard/src/components/shared/BackupDialog.vue](dashboard/src/components/shared/BackupDialog.vue)
- [tests/test_backup.py](tests/test_backup.py)
- [tests/test_runtime_env.py](tests/test_runtime_env.py)

</details>



The Context API serves as the primary interface through which plugins interact with AstrBot's core systems [astrbot/core/star/context.py:123-124](). It acts as a stable facade and dependency injection container, exposing core managers, AI providers, platform adapters, conversation tracking, and persistence layers without exposing raw internal implementation details.

**Scope**: This page documents the `Context` class structure (`astrbot.core.star.context.Context`), its properties, methods (`llm_generate`, `tool_loop_agent`), and associated utility facades (`StarTools`, `sp`, `db_helper`, and plugin logging). For details on plugin loading and lifecycle management, see [7.1 Plugin Architecture and Lifecycle](). For event handlers and command registration, see [7.3 Event Handlers and Command Registration]().

---

## Context Class Architecture and Initialization

The `Context` class is instantiated during the core startup sequence and distributed to all loaded plugins [astrbot/core/core_lifecycle.py:248-261](). It aggregates references to key subsystems initialized across the core package.

### Initialization Flow

```mermaid
graph TB
    CoreLifecycle["AstrBotCoreLifecycle"]
    DB["SQLiteDatabase"]
    UCR["UmopConfigRouter"]
    ACM["AstrBotConfigManager"]
    PersonaMgr["PersonaManager"]
    ProviderMgr["ProviderManager"]
    PlatformMgr["PlatformManager"]
    ConvMgr["ConversationManager"]
    HistoryMgr["PlatformMessageHistoryManager"]
    KBMgr["KnowledgeBaseManager"]
    CronMgr["CronJobManager"]
    SubAgentOrch["SubAgentOrchestrator"]
    ContextInst["Context"]
    PluginMgr["PluginManager"]

    CoreLifecycle -->|"initialize()"| DB
    DB --> UCR
    UCR --> ACM
    ACM --> PersonaMgr
    PersonaMgr --> ProviderMgr
    ProviderMgr --> PlatformMgr
    PlatformMgr --> ConvMgr
    ConvMgr --> HistoryMgr
    HistoryMgr --> KBMgr
    KBMgr --> CronMgr
    CronMgr --> SubAgentOrch
    SubAgentOrch --> ContextInst
    ContextInst --> PluginMgr
```

Sources: [astrbot/core/star/context.py:132-170](), [astrbot/core/core_lifecycle.py:51-270]()

---

## Core Properties of the Context Interface

The `Context` instance exposes several core manager objects as attributes, allowing plugins to query system state, manage providers, and interact with persistent data [astrbot/core/star/context.py:147-170]().

| Property Name | Type | Description | File Pointer |
|---------------|------|-------------|--------------|
| `provider_manager` | `ProviderManager` | Manages LLM, TTS, STT, embedding, and rerank providers. | [astrbot/core/star/context.py:153-154]() |
| `platform_manager` | `PlatformManagerProtocol` | Manages platform adapters (e.g., QQ, Telegram, Discord). | [astrbot/core/star/context.py:155-156]() |
| `conversation_manager` | `ConversationManager` | Handles active conversation IDs and historical context. | [astrbot/core/star/context.py:157-158]() |
| `message_history_manager` | `PlatformMessageHistoryManager` | Manages platform-level message logging and history. | [astrbot/core/star/context.py:159-160]() |
| `persona_manager` | `PersonaManager` | Manages persona configurations and system prompts. | [astrbot/core/star/context.py:161-162]() |
| `astrbot_config_mgr` | `AstrBotConfigManager` | Manages system-level YAML configuration files. | [astrbot/core/star/context.py:163-164]() |
| `kb_manager` | `KnowledgeBaseManager` | Knowledge base indexing and vector search operations. | [astrbot/core/star/context.py:165-166]() |
| `cron_manager` | `CronJobManager` | APScheduler-backed scheduled task management. | [astrbot/core/star/context.py:167-168]() |
| `subagent_orchestrator` | `SubAgentOrchestrator \| None` | Multi-agent handoff coordination and routing. | [astrbot/core/star/context.py:169-170]() |

Sources: [astrbot/core/star/context.py:132-170]()

---

## LLM Generation and Agent Execution Methods

Plugins can invoke large language models directly or run full agentic tool loops through high-level methods defined on `Context` [astrbot/core/star/context.py:171-297]().

### `llm_generate()`

Directly calls an LLM provider to generate a response without running automated tool loops [astrbot/core/star/context.py:171-232]().

```python
async def llm_generate(
    self,
    *,
    chat_provider_id: str,
    prompt: str | None = None,
    image_urls: list[str] | None = None,
    audio_urls: list[str] | None = None,
    tools: ToolSet | None = None,
    system_prompt: str | None = None,
    contexts: list[Message] | None = None,
    **kwargs: Any,
) -> LLMResponse:
```

Sources: [astrbot/core/star/context.py:171-232]()

### `tool_loop_agent()`

Executes an agentic tool-calling loop using `ToolLoopAgentRunner`, iteratively invoking function tools until a final text response is reached or `max_steps` is exhausted [astrbot/core/star/context.py:234-297]().

```python
async def tool_loop_agent(
    self,
    *,
    event: AstrMessageEvent,
    chat_provider_id: str,
    prompt: str | None = None,
    image_urls: list[str] | None = None,
    audio_urls: list[str] | None = None,
    tools: ToolSet | None = None,
    system_prompt: str | None = None,
    contexts: list[Message] | None = None,
    max_steps: int = 30,
    tool_call_timeout: int = 120,
    **kwargs: Any,
) -> LLMResponse:
```

### Natural Language Space to Code Entity Space: Agent Execution

```mermaid
graph TD
    NLInput["UserNaturalLanguagePrompt"] --> Ctx["Context(astrbot.core.star.context.Context)"]
    Ctx --> Runner["ToolLoopAgentRunner(astrbot.core.agent.runners.tool_loop_agent_runner.ToolLoopAgentRunner)"]
    Runner --> Prov["Provider(astrbot.core.provider.provider.Provider)"]
    Prov -->|ToolCalls| Runner
    Runner -->|ExecutionResult| ToolSet["ToolSet(astrbot.core.agent.tool.ToolSet)"]
    ToolSet --> Runner
    Runner -->|FinalLLMResponse| Ctx
```

Sources: [astrbot/core/star/context.py:171-297](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:1-50]()

---

## Conversation and Session Management

The `ConversationManager` exposed via `Context.conversation_manager` maintains the mapping between chat sessions (identified by `unified_msg_origin`) and persistent conversation histories [astrbot/core/conversation_mgr.py:19-24]().

### Natural Language Space to Code Entity Space: Session Routing

```mermaid
graph LR
    SessionID["ChatSessionMessageOrigin"] --> ConvMgr["ConversationManager(astrbot.core.conversation_mgr.ConversationManager)"]
    ConvMgr --> DB["SQLiteDatabase(astrbot.core.db.sqlite.SQLiteDatabase)"]
    ConvMgr --> SP["SharedPreferences(astrbot.core.utils.shared_preferences.SharedPreferences)"]
```

Sources: [astrbot/core/conversation_mgr.py:19-193]()

**Key Conversation Operations**:
- `new_conversation(unified_msg_origin, ...)`: Creates a new conversation entry in the database and binds it to the session [astrbot/core/conversation_mgr.py:92-124]().
- `switch_conversation(unified_msg_origin, conversation_id)`: Switches the active conversation context for a chat session [astrbot/core/conversation_mgr.py:126-138]().
- `get_curr_conversation_id(unified_msg_origin)`: Retrieves the currently active conversation ID [astrbot/core/conversation_mgr.py:174-188]().

Sources: [astrbot/core/conversation_mgr.py:19-193]()

---

## Global Utilities and Persistence Facades

In addition to the `Context` instance, AstrBot provides global singletons and utilities accessible to plugins for lightweight data storage and logging.

### Global Singletons

| Symbol | Module Path | Role |
|--------|-------------|------|
| `sp` | [astrbot/core/utils/shared_preferences.py:29-37]() | `SharedPreferences` instance for plugin KV storage and runtime flags. |
| `db_helper` | [astrbot/core/db/__init__.py:33-52]() | Direct access to the asynchronous SQLAlchemy database engine and session maker. |
| `logger` | [astrbot/api/__init__.py:60-71]() | Plugin-scoped logger proxy routing messages to `astrbot.plugin.<plugin_name>`. |

Sources: [astrbot/core/utils/shared_preferences.py:29-57](), [astrbot/core/db/__init__.py:33-52](), [astrbot/api/__init__.py:60-71]()

---

# Page: Message Processing Pipeline

# Message Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/computer/booters/shipyard_search_file_util.py](astrbot/core/computer/booters/shipyard_search_file_util.py)
- [astrbot/core/pipeline/scheduler.py](astrbot/core/pipeline/scheduler.py)
- [astrbot/core/pipeline/stage.py](astrbot/core/pipeline/stage.py)
- [astrbot/core/utils/http_ssl.py](astrbot/core/utils/http_ssl.py)
- [astrbot/core/utils/llm_metadata.py](astrbot/core/utils/llm_metadata.py)
- [astrbot/utils/__init__.py](astrbot/utils/__init__.py)
- [astrbot/utils/http_ssl_common.py](astrbot/utils/http_ssl_common.py)

</details>



The Message Processing Pipeline is the core message handling subsystem in AstrBot that processes all incoming messages through a series of ordered stages. This pipeline transforms platform-specific messages into a unified format, applies security and filtering, invokes the AI agent, decorates responses, and dispatches them back to users.

For information about platform adapters that feed messages into the pipeline, see [Platform Adapters](#4). For details about the AI agent execution within the `ProcessStage`, see [Agent System and Tool Execution](#6).

## Overview and Scope

The message processing pipeline operates on `AstrMessageEvent` objects, which are created by platform adapters from platform-specific messages. The pipeline is managed by the `PipelineScheduler`, which ensures stages are executed in an ordered sequence defined by `STAGES_ORDER` [astrbot/core/pipeline/scheduler.py:18-25](). It implements an "onion model" using asynchronous generators, allowing stages to perform both pre-processing and post-processing (after subsequent stages have yielded) [astrbot/core/pipeline/scheduler.py:51-70]().

The pipeline ensures that message components like `Plain`, `Image`, and `Record` are correctly handled and that temporary resources are cleaned up after the event lifecycle finishes via `event.cleanup_temporary_local_files()` [astrbot/core/pipeline/scheduler.py:99-99]().

**Sources:**
- [astrbot/core/pipeline/scheduler.py:18-100]()
- [astrbot/core/pipeline/stage.py:19-45]()
- [astrbot/core/platform/astr_message_event.py:37-97]()

## Message Data Structures

### AstrBotMessage: Platform-Agnostic Message Representation

The `AstrBotMessage` class represents a normalized message format that abstracts platform-specific differences. Platform adapters convert their native message formats into this structure [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]().

**Key Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `sender` | `MessageMember` | User who sent the message (user_id, nickname) [astrbot/core/platform/astrbot_message.py:25-25]() |
| `session_id` | `str` | Session identifier for routing [astrbot/core/platform/astrbot_message.py:28-28]() |
| `message` | `list[BaseMessageComponent]` | Ordered list of components (Plain, Image, Face, etc.) [astrbot/core/platform/astrbot_message.py:31-31]() |
| `type` | `MessageType` | Message type (GROUP, FRIEND, etc.) [astrbot/core/platform/astrbot_message.py:27-27]() |

**Diagram: Message Normalization Entity Space**

```mermaid
graph TB
    subgraph "Platform Layer"
        Raw["RawMessage (OneBot v11)"]
        Adapter["AiocqhttpAdapter"]
    end
    
    subgraph "Core Entity Space"
        ABM["AstrBotMessage"]
        Sender["sender: MessageMember"]
        Components["message: list[BaseMessageComponent]"]
    end

    subgraph "Pipeline Layer"
        AME["AstrMessageEvent"]
        Context["PipelineContext"]
    end
    
    Raw --> Adapter
    Adapter -- "convert_message()" --> ABM [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]
    ABM --> AME
    AME -- "carried by" --> Context
    AME --> Sender
    AME --> Components
```
**Sources:**
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]()
- [astrbot/core/platform/astr_message_event.py:38-50]()
- [astrbot/core/message/components.py:46-70]()

### AstrMessageEvent: Pipeline Event Object

`AstrMessageEvent` wraps `AstrBotMessage` with pipeline-specific state and methods. It is the primary object passed between stages [astrbot/core/pipeline/scheduler.py:44-49]().

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `unified_msg_origin` | `str` | Unique session string: `platform_name:message_type:session_id` [astrbot/core/platform/astr_message_event.py:106-108]() |
| `session` | `MessageSession` | Contains platform ID, message type, and session ID [astrbot/core/platform/astr_message_event.py:70-74]() |
| `trace` | `TraceSpan` | Used for recording event processing diagnostics [astrbot/core/platform/astr_message_event.py:82-90]() |

For details, see [Message Data Structures](#3.1).

**Sources:**
- [astrbot/core/platform/astr_message_event.py:37-108]()
- [astrbot/core/pipeline/scheduler.py:44-49]()

## Pipeline Stage Architecture

### Stage Registration and Ordering

Pipeline stages are Python classes inheriting from the `Stage` base class and registered via the `@register_stage` decorator [astrbot/core/pipeline/stage.py:13-16](). The `PipelineScheduler` initializes these stages and sorts them according to a predefined order [astrbot/core/pipeline/scheduler.py:23-34]().

**Diagram: Pipeline Stage Architecture and Scheduler**

```mermaid
sequenceDiagram
    participant AD as PlatformAdapter
    participant PS as PipelineScheduler
    participant ST as Stage
    participant MA as ProcessStage

    AD->>PS: execute(AstrMessageEvent) [astrbot/core/pipeline/scheduler.py:82-91]
    PS->>ST: initialize(PipelineContext) [astrbot/core/pipeline/scheduler.py:31-34]
    PS->>ST: _process_stages(event) [astrbot/core/pipeline/scheduler.py:36-74]
    ST->>MA: process(event) [astrbot/core/pipeline/stage.py:33-45]
    MA->>ST: Yield/Return Result
    Note over ST: ResultDecorateStage (TTS/T2I/Segmentation)
    Note over ST: RespondStage (Validation/Send)
    ST->>AD: event.send()
```
**Sources:**
- [astrbot/core/pipeline/stage.py:10-45]()
- [astrbot/core/pipeline/scheduler.py:18-100]()
- [astrbot/core/pipeline/stage_order.py:15-15]()

For details, see [Pipeline Stage Architecture](#3.2).

## Security and Filtering Stages

These stages are responsible for initial checks and filtering of incoming messages.

- **WhitelistCheckStage**: Verifies if the sender or group is allowed to interact with the bot.
- **RateLimitStage**: Implements a Fixed Window algorithm to stall or discard requests exceeding configured limits.
- **ContentSafetyCheckStage**: Filters inbound and outbound text for inappropriate content [astrbot/core/pipeline/result_decorate/stage.py:139-157]().
- **WakingCheckStage**: Detects if the bot should "wake up" based on mentions or keywords [astrbot/core/platform/astr_message_event.py:53-56]().

For details, see [Security and Filtering Stages](#3.3).

**Sources:**
- [astrbot/core/pipeline/result_decorate/stage.py:139-157]()
- [astrbot/core/platform/astr_message_event.py:53-56]()

## Main Agent Processing Stage

The `ProcessStage` orchestrates the execution of the AI agent or plugin-specific handlers. It manages `StarRequestSubStage` for plugin commands and `AgentRequestSubStage` for LLM interaction [astrbot/core/pipeline/process_stage/stage.py:20-27]().

If a plugin handler is activated, it executes first; otherwise, it defaults to the main AI agent if the message is a wake command and no prior sending operation occurred [astrbot/core/pipeline/process_stage/stage.py:33-66]().

For details, see [Main Agent Processing Stage](#3.4).

**Sources:**
- [astrbot/core/pipeline/process_stage/stage.py:14-66]()
- [astrbot/core/message/message_event_result.py:208-222]()

## Result Decoration Stage

The `ResultDecorateStage` transforms the agent's output into final message components [astrbot/core/pipeline/result_decorate/stage.py:21-22]().

- **TTS Conversion**: Converts text responses into audio components based on `tts_trigger_probability` [astrbot/core/pipeline/result_decorate/stage.py:46-56]().
- **T2I (Text-to-Image)**: Converts long text to images if text length exceeds `t2i_word_threshold` [astrbot/core/pipeline/result_decorate/stage.py:32-37]().
- **Segmented Reply**: Splits long responses into smaller chunks based on regex or split words [astrbot/core/pipeline/result_decorate/stage.py:58-88]().

For details, see [Result Decoration Stage](#3.5).

**Sources:**
- [astrbot/core/pipeline/result_decorate/stage.py:21-124]()

## Response Stage and Message Sending

The `RespondStage` performs final validation and dispatches messages to the platform [astrbot/core/pipeline/respond/stage.py:18-19]().

### Sending Logic
- **Validation**: Uses `_component_validators` to ensure components like `Plain`, `Image`, and `Record` have valid data before sending [astrbot/core/pipeline/respond/stage.py:21-50]().
- **Platform Dispatch**: Calls `event.send()` which triggers platform-specific methods (e.g., `AiocqhttpMessageEvent.send`) [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:183-197]().
- **Streaming**: Supports real-time streaming via `send_streaming`. Platforms like `QQOfficialMessageEvent` implement complex throttle logic and payload state management (e.g., state=1 for intermediate, state=10 for finish) [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:115-186]().

For details, see [Response Stage and Message Sending](#3.6).

**Sources:**
- [astrbot/core/pipeline/respond/stage.py:18-50]()
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:183-197]()
- [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:115-186]()

---

# Page: Message Data Structures

# Message Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/platform/__init__.py](astrbot/api/platform/__init__.py)
- [astrbot/core/message/components.py](astrbot/core/message/components.py)
- [astrbot/core/message/message_event_result.py](astrbot/core/message/message_event_result.py)
- [astrbot/core/pipeline/respond/stage.py](astrbot/core/pipeline/respond/stage.py)
- [astrbot/core/pipeline/result_decorate/stage.py](astrbot/core/pipeline/result_decorate/stage.py)
- [astrbot/core/platform/__init__.py](astrbot/core/platform/__init__.py)
- [astrbot/core/platform/astr_message_event.py](astrbot/core/platform/astr_message_event.py)
- [astrbot/core/platform/astrbot_message.py](astrbot/core/platform/astrbot_message.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py)
- [astrbot/core/platform/sources/telegram/tg_event.py](astrbot/core/platform/sources/telegram/tg_event.py)

</details>



This page documents the core data structures that AstrBot uses to represent messages internally. These structures provide a platform-agnostic abstraction layer that normalizes messages from different messaging platforms (QQ, Telegram, Discord, WeChat, Lark, etc.) into a unified format.

For information about how these structures are used in the message processing pipeline, see [astrbot/core/pipeline/respond/stage.py:19-50](). For details on how platform adapters convert platform-specific messages into these structures, see [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141]().

## Overview

AstrBot's message system consists of three layers of data structures:

1.  **User/Group metadata**: `MessageMember` and `Group` represent participants. [astrbot/core/platform/astrbot_message.py:10-47]()
2.  **Message envelope**: `AstrBotMessage` wraps complete message metadata and content. [astrbot/core/platform/astrbot_message.py:53-65]()
3.  **Message content**: `MessageChain` and `BaseMessageComponent` subclasses represent the actual message content as an ordered list of components (text, images, files, etc.). [astrbot/core/message/message_event_result.py:18-34](), [astrbot/core/message/components.py:46-70]()

Title: "Code-Entity Space: Message Architecture Layers"
```mermaid
graph TB
    subgraph "Metadata Layer"
        AM["MessageMember"]
        AG["Group"]
    end
    subgraph "Envelope Layer"
        ABM["AstrBotMessage"]
    end
    subgraph "Content Layer"
        MC["MessageChain"]
        BMC["BaseMessageComponent"]
    end
    ABM --> AM
    ABM --> AG
    ABM --> MC
    MC --> BMC
```
Sources: [astrbot/core/platform/astrbot_message.py:10-63](), [astrbot/core/message/message_event_result.py:18-34](), [astrbot/core/message/components.py:46-70]()

Sources: [astrbot/core/platform/astrbot_message.py:10-63](), [astrbot/core/message/message_event_result.py:18-34](), [astrbot/core/message/components.py:46-70]()

## Message Type Classification

The `MessageType` enum categorizes messages by their source context. This classification determines session isolation behavior and influences pipeline routing via the `unified_msg_origin` (UMO). [astrbot/core/platform/astr_message_event.py:60-72]()

| Enum Member | String Value | Description |
| :--- | :--- | :--- |
| `FRIEND_MESSAGE` | `"friend"` | Private/Direct messages between individuals. |
| `GROUP_MESSAGE` | `"group"` | Messages within a group or channel. |
| `GUILD_MESSAGE` | `"guild"` | Messages within a guild/server (e.g., Discord). |
| `OTHER_MESSAGE` | `"other"` | System notifications or non-standard events. |

Sources: [astrbot/core/platform/astr_message_event.py:60-72](), [astrbot/core/platform/message_type.py:1-7]()

## User and Group Structures

### MessageMember
Represents a message sender or chat participant. Defined as a dataclass for structured user identification. [astrbot/core/platform/astrbot_message.py:10-19]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `user_id` | `str` | Platform-specific user identifier (required). |
| `nickname` | `str | None` | Display name or username (optional). |

Sources: [astrbot/core/platform/astrbot_message.py:10-21]()

### Group
Represents a group chat with metadata about participants and permissions. [astrbot/core/platform/astrbot_message.py:23-47]()

| Field | Type | Description |
| :--- | :--- | :--- |
| `group_id` | `str` | Platform-specific group identifier. |
| `group_name` | `str | None` | Display name of the group. |
| `group_avatar` | `str | None` | URL or path to group avatar. |
| `group_owner` | `str | None` | User ID of the group owner. |
| `group_admins` | `list[str] | None` | List of admin user IDs. |
| `members` | `list[MessageMember] | None` | List of group members. |

Sources: [astrbot/core/platform/astrbot_message.py:23-47]()

## The AstrBotMessage Structure

`AstrBotMessage` is the envelope that platform adapters create from platform-specific message events. It contains both metadata and the message content chain. [astrbot/core/platform/astrbot_message.py:53-65]()

Title: "AstrBotMessage Composition"
```mermaid
graph TB
    ABM["AstrBotMessage"] --> T["type: MessageType"]
    ABM --> SI["self_id: str"]
    ABM --> SSID["session_id: str"]
    ABM --> MID["message_id: str"]
    ABM --> SENDER["sender: MessageMember"]
    ABM --> G["group: Group | None"]
    ABM --> MSG["message: list[BaseMessageComponent]"]
    ABM --> MSTR["message_str: str"]
    ABM --> RAW["raw_object: object"]
    ABM --> TS["timestamp: int"]
```
Sources: [astrbot/core/platform/astrbot_message.py:53-65]()

### Key Fields
*   **`message`**: The ordered list of `BaseMessageComponent` objects representing the content. [astrbot/core/platform/astrbot_message.py:62]()
*   **`raw_message`**: The original platform-specific event object (e.g., `aiocqhttp.Event`). [astrbot/core/platform/astrbot_message.py:64]()
*   **`group_id` Property**: A backward-compatible helper that retrieves the ID from the nested `Group` object. [astrbot/core/platform/astrbot_message.py:75-81]()

Sources: [astrbot/core/platform/astrbot_message.py:53-89]()

## Message Components

Message components represent individual segments of a message. AstrBot supports a rich set of component types defined in `astrbot.core.message.components`. [astrbot/core/message/components.py:46-70]()

Title: "Message Component Hierarchy"
```mermaid
graph TD
    BMC["BaseMessageComponent"]
    subgraph "BasicSegmentTypes"
        PL["Plain"]
        IMG["Image"]
        REC["Record"]
        VID["Video"]
        FIL["File"]
    end
    subgraph "IMSpecificSegmentTypes"
        FACE["Face"]
        AT["At"]
        NODE["Node"]
        NODES["Nodes"]
        POKE["Poke"]
        REP["Reply"]
        FWD["Forward"]
        JSON["Json"]
    end

    BMC --> PL
    BMC --> IMG
    BMC --> REC
    BMC --> VID
    BMC --> FIL
    BMC --> FACE
    BMC --> AT
    BMC --> NODE
    BMC --> NODES
    BMC --> POKE
    BMC --> REP
    BMC --> FWD
    BMC --> JSON
```
Sources: [astrbot/core/message/components.py:46-70]()

### Core Component Features
*   **`Plain`**: Represents text. Platform adapters use this for the primary message body. [astrbot/core/message/components.py:113-125]()
*   **`Image` / `Record`**: Support multiple construction methods including `fromURL`, `fromFileSystem`, and `fromBase64`. [astrbot/core/message/components.py:135-165]()
*   **`At`**: Represents a user mention. [astrbot/core/message/components.py:56]()
*   **`Reply`**: Represents a quote or reply to a specific message. [astrbot/core/message/components.py:60]()
*   **`Json`**: Represents structured card messages or JSON payloads. [astrbot/core/message/components.py:69]()
*   **`BaseMessageComponent.__repr_args__`**: Overridden to truncate long strings and base64 data to 64 characters, ensuring logs remain readable. [astrbot/core/message/components.py:79-96]()

Sources: [astrbot/core/message/components.py:46-97](), [astrbot/core/message/components.py:113-165]()

## Message Chains and Results

### MessageChain
`MessageChain` is a container for an ordered list of components. It provides a fluent API for building messages. [astrbot/core/message/message_event_result.py:18-34]()

*   **`message(text)`**: Appends a `Plain` component. [astrbot/core/message/message_event_result.py:49-58]()
*   **`at(name, qq)`**: Appends an `At` component. [astrbot/core/message/message_event_result.py:60-69]()
*   **`squash_plain()`**: Optimizes the chain by merging adjacent `Plain` segments into a single segment. [astrbot/core/message/message_event_result.py:170-192]()
*   **`get_plain_text()`**: Concatenates all `Plain` components into a single string. [astrbot/core/message/message_event_result.py:149-168]()

Sources: [astrbot/core/message/message_event_result.py:18-194]()

### MessageEventResult
Inherits from `MessageChain` and is used by the pipeline to return the final processing result. It includes metadata about how the event was handled. [astrbot/core/message/message_event_result.py:224-233]()

*   **`result_type`**: Determines if the event propagation should continue or stop (`EventResultType.CONTINUE` or `STOP`). [astrbot/core/message/message_event_result.py:235-237]()
*   **`result_content_type`**: Identifies the source of the result (e.g., `LLM_RESULT`, `GENERAL_RESULT`, `STREAMING_RESULT`, or `STREAMING_FINISH`). [astrbot/core/message/message_event_result.py:208-222]()
*   **`async_stream`**: Holds an `AsyncGenerator` for streaming responses. [astrbot/core/message/message_event_result.py:243-243]()

Sources: [astrbot/core/message/message_event_result.py:224-260]()

## Platform Event Abstraction and Validation

The `AstrMessageEvent` class wraps `AstrBotMessage` and provides a unified interface for the processing pipeline. [astrbot/core/platform/astr_message_event.py:37-44]()

Title: "Natural-Language-to-Code Space: Platform Adapter Data Flow"
```mermaid
graph LR
    AA["AiocqhttpAdapter"] -->|"converts raw event"| ABM["AstrBotMessage"]
    ABM -->|"wrapped by"| AME["AstrMessageEvent"]
    AME -->|"processed in pipeline"| RS["RespondStage"]
    RS -->|"validates via _component_validators"| SC["BaseMessageComponent"]
```
Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141](), [astrbot/core/platform/astr_message_event.py:37-44](), [astrbot/core/pipeline/respond/stage.py:19-50]()

### Key Event Methods
*   **`get_message_str()`**: Returns the plain text representation. [astrbot/core/platform/astr_message_event.py:140-142]()
*   **`get_message_outline()`**: Generates a human-readable summary (e.g., replacing images with `[图片]`). [astrbot/core/platform/astr_message_event.py:173-178]()
*   **`unified_msg_origin`**: A unique string identifying the source session in format `platform_id:message_type:session_id`. [astrbot/core/platform/astr_message_event.py:106-108]()
*   **`send(message_chain)`**: The core method used to send responses back. [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:184-190]()

### Component Validation
`RespondStage` uses a `_component_validators` dictionary mapping to check that components are valid before sending. [astrbot/core/pipeline/respond/stage.py:19-50]()

| Component Class | Validation Logic |
| :--- | :--- |
| `Plain` | Must contain non-whitespace text. [astrbot/core/pipeline/respond/stage.py:22-24]() |
| `Face` | `id` must not be `None`. [astrbot/core/pipeline/respond/stage.py:25]() |
| `Record` | `file` field must be present. [astrbot/core/pipeline/respond/stage.py:26]() |
| `Video` | `file` field must be present. [astrbot/core/pipeline/respond/stage.py:27]() |
| `At` | `qq` or `name` must be present. [astrbot/core/pipeline/respond/stage.py:28]() |
| `Image` | `file` field must be present. [astrbot/core/pipeline/respond/stage.py:29]() |
| `Reply` | `id` and `sender_id` must be present. [astrbot/core/pipeline/respond/stage.py:30]() |
| `File` | `file_` or `url` must be present. [astrbot/core/pipeline/respond/stage.py:34]() |

Sources: [astrbot/core/platform/astr_message_event.py:37-200](), [astrbot/core/pipeline/respond/stage.py:19-50](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:184-190]()

---

# Page: Pipeline Stage Architecture

# Pipeline Stage Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/computer/booters/shipyard_search_file_util.py](astrbot/core/computer/booters/shipyard_search_file_util.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/preprocess_stage/stage.py](astrbot/core/pipeline/preprocess_stage/stage.py)
- [astrbot/core/pipeline/scheduler.py](astrbot/core/pipeline/scheduler.py)
- [astrbot/core/pipeline/stage.py](astrbot/core/pipeline/stage.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/platform/sources/mattermost/client.py](astrbot/core/platform/sources/mattermost/client.py)
- [astrbot/core/platform/sources/mattermost/mattermost_adapter.py](astrbot/core/platform/sources/mattermost/mattermost_adapter.py)
- [astrbot/core/platform/sources/mattermost/mattermost_event.py](astrbot/core/platform/sources/mattermost/mattermost_event.py)
- [astrbot/core/platform/sources/satori/satori_adapter.py](astrbot/core/platform/sources/satori/satori_adapter.py)
- [astrbot/core/platform/sources/satori/satori_event.py](astrbot/core/platform/sources/satori/satori_event.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/http_ssl.py](astrbot/core/utils/http_ssl.py)
- [astrbot/core/utils/llm_metadata.py](astrbot/core/utils/llm_metadata.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [astrbot/utils/__init__.py](astrbot/utils/__init__.py)
- [astrbot/utils/http_ssl_common.py](astrbot/utils/http_ssl_common.py)
- [tests/test_mattermost_adapter.py](tests/test_mattermost_adapter.py)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)
- [tests/test_preprocess_stage.py](tests/test_preprocess_stage.py)

</details>



This page details the stage system, stage ordering, and event processing mechanisms within AstrBot's message processing pipeline. The pipeline transforms incoming messages from platform adapters into processed responses through a sequence of modular `Stage` implementations governed by an onion-model execution scheduler.

## Pipeline Overview

The message processing pipeline is architected around sequential `Stage` objects that inspect and mutate an `AstrMessageEvent`. Execution flow is coordinated by `PipelineScheduler`, which orchestrates pre-processing and post-processing middleware using Python asynchronous generators [astrbot/core/pipeline/scheduler.py:18-26]().

### Core Components

| Class | Role | Source |
|-------|------|--------|
| `Stage` | Abstract base class defining the interface (`initialize`, `process`) for all pipeline stages. | [astrbot/core/pipeline/stage.py:19-45]() |
| `PipelineScheduler` | Manages stage initialization, sorting, and recursive execution flow via the onion model. | [astrbot/core/pipeline/scheduler.py:18-81]() |
| `PipelineContext` | Dataclass holding application configuration, plugin manager, and runtime context references. | [astrbot/core/pipeline/context.py:15-22]() |
| `STAGES_ORDER` | Defines the deterministic hardcoded execution sequence of all built-in pipeline stages. | [astrbot/core/pipeline/stage_order.py:1-15]() |

Sources: [astrbot/core/pipeline/scheduler.py:18-81](), [astrbot/core/pipeline/stage.py:19-45](), [astrbot/core/pipeline/context.py:15-22](), [astrbot/core/pipeline/stage_order.py:1-15]()

## Stage Registration and Lifecycle

Stages are registered using the `register_stage` decorator, which appends the stage class to the global `registered_stages` registry list [astrbot/core/pipeline/stage.py:10-16]().

### Execution Order and Sequence
During startup, `PipelineScheduler` invokes `ensure_builtin_stages_registered()` and sorts `registered_stages` in-place according to their indices in `STAGES_ORDER` [astrbot/core/pipeline/scheduler.py:22-25](). The standard built-in stage execution order is:
1. `WhitelistCheckStage`: Validates user/group whitelist permissions.
2. `RateLimitStage`: Enforces rate limits per session.
3. `ContentSafetyCheckStage`: Filters sensitive or forbidden content.
4. `PreProcessStage`: Performs path mapping, STT/media normalization, and pre-ack emoji reactions [astrbot/core/pipeline/preprocess_stage/stage.py:25-160]().
5. `SessionStatusCheckStage`: Manages session status and state flags.
6. `WakingCheckStage`: Determines waking state and updates UMOP aliases.
7. `ProcessStage`: Executes plugin handlers and main AI agent logic.
8. `ResultDecorateStage`: Decorates results via T2I rendering, TTS, and segmentation.
9. `RespondStage`: Performs message validation and platform-specific dispatch.

Sources: [astrbot/core/pipeline/stage_order.py:1-15](), [astrbot/core/pipeline/scheduler.py:22-25](), [astrbot/core/pipeline/stage.py:10-16](), [astrbot/core/pipeline/bootstrap.py:12-12](), [astrbot/core/pipeline/preprocess_stage/stage.py:25-160]()

### Onion Model Execution Architecture
The `PipelineScheduler._process_stages` method implements a recursive onion model middleware pattern [astrbot/core/pipeline/scheduler.py:36-81]():
- **AsyncGenerators (`yield`)**: If `stage.process(event)` yields an `AsyncGenerator`, the scheduler suspends execution at the `yield` statement, recursively calls `await self._process_stages(event, i + 1)` for subsequent stages, and upon returning resumes the generator to execute post-processing logic [astrbot/core/pipeline/scheduler.py:51-70]().
- **Coroutines**: Standard `async` functions execute completely before the scheduler advances to the next stage [astrbot/core/pipeline/scheduler.py:72-74]().
- **Event Propagation Stop**: If a stage invokes `event.stop_event()`, `event.is_stopped()` evaluates to `True`, breaking the execution loop immediately [astrbot/core/pipeline/scheduler.py:56-60](), [astrbot/core/pipeline/scheduler.py:76-80]().

Sources: [astrbot/core/pipeline/scheduler.py:36-81](), [astrbot/core/pipeline/stage.py:33-45]()

## System Architecture Mapping

### Code Entity Space: Pipeline Execution Flow
The following diagram bridges natural language concepts of pipeline scheduling to specific code entities and data structures in the codebase.

```mermaid
graph TD
    subgraph ExecutionEngine ["astrbot/core/pipeline/scheduler.py"]
        Scheduler["PipelineScheduler"]
        Execute["execute(event)"]
        ProcessStages["_process_stages(event, from_stage)"]
    end

    subgraph EventSpace ["astrbot/core/platform/astr_message_event.py"]
        Event["AstrMessageEvent"]
        StopFlag["is_stopped()"]
        Cleanup["cleanup_temporary_local_files()"]
    end

    subgraph StageRegistry ["astrbot/core/pipeline/stage.py"]
        RegList["registered_stages"]
        Decorator["register_stage"]
    end

    Execute -->|"registers in"| ActiveReg["active_event_registry [astrbot/core/utils/active_event_registry.py]"]
    Execute --> ProcessStages
    ProcessStages -->|"invokes process()"| StageProcess["Stage.process(event)"]
    StageProcess -->|"returns coroutine or async generator"| CoroGen["AsyncGenerator / Coroutine"]
    ProcessStages -->|"evaluates"| StopFlag
    Decorator -->|"appends to"| RegList
    RegList -->|"sorted by STAGES_ORDER"| Scheduler
    Execute -->|"guaranteed via finally"| Cleanup
```
Sources: [astrbot/core/pipeline/scheduler.py:36-100](), [astrbot/core/pipeline/stage.py:10-16](), [astrbot/core/utils/active_event_registry.py:10-10]()

### Component Mapping: Result Decoration & Onion Execution Flow
This sequence diagram details how `PipelineScheduler` processes stages using the onion model and how `ResultDecorateStage` interacts with registries and event handlers.

```mermaid
sequenceDiagram
    participant P as "PipelineScheduler"
    participant S as "Stage"
    participant RDS as "ResultDecorateStage"
    participant SHR as "star_handlers_registry"

    P->>S: "_process_stages(event, i)"
    S->>S: "process(event) -> AsyncGenerator"
    loop Onion Middleware Pre-processing
        P-->>RDS: "Yield point (Pre-processing)"
    end
    P->>P: "Recursive call _process_stages(event, i+1)"
    RDS->>SHR: "get_handlers_by_event_type(OnDecoratingResultEvent)"
    loop Plugin Handlers
        RDS->>SHR: "Execute decorator handlers"
    end
    RDS-->>P: "Resume generator for Post-processing"
    P->>P: "Check event.is_stopped()"
```
Sources: [astrbot/core/pipeline/scheduler.py:36-81](), [astrbot/core/pipeline/stage.py:33-45](), [astrbot/core/star/star_handler.py:10-60]()

## Key Pipeline Stages Detail

### PreProcessStage
Implemented in `astrbot/core/pipeline/preprocess_stage/stage.py`, `PreProcessStage` handles early preparation of message events [astrbot/core/pipeline/preprocess_stage/stage.py:25-26]().
- **Pre-Ack Emojis**: Conditionally reacts to message events with configured emojis on platforms like Telegram, Lark, and Discord if activated [astrbot/core/pipeline/preprocess_stage/stage.py:56-77]().
- **Path Mapping**: Resolves local or remote file paths for media components (`Record`, `Image`) using configured `path_mapping` rules [astrbot/core/pipeline/preprocess_stage/stage.py:79-116]().
- **Media Normalization**: Converts audio records to `.wav` via `ensure_wav` and images to `.jpeg` via `ensure_jpeg`, tracking temporary local files on the event for later cleanup [astrbot/core/pipeline/preprocess_stage/stage.py:118-160]().

Sources: [astrbot/core/pipeline/preprocess_stage/stage.py:25-160]()

### RateLimitStage
- **Mechanism**: Tracks request frequency per session using a fixed window algorithm with per-session `asyncio.Lock` to prevent race conditions [astrbot/core/pipeline/rate_limit_check/stage.py:15-60]().
- **Action Strategies**: Supports `STALL` (sleeping until window reset) and `DISCARD` (stopping event propagation) [astrbot/core/pipeline/rate_limit_check/stage.py:74-89]().

Sources: [astrbot/core/pipeline/rate_limit_check/stage.py:15-90]()

### ContentSafetyCheckStage
- **Text Analysis**: Extracts text via `event.get_message_str()` and quoted message chains to evaluate input/output safety [astrbot/core/pipeline/content_safety_check/stage.py:31-40]().
- **Enforcement**: Calls `event.stop_event()` when violations occur, halting downstream execution [astrbot/core/pipeline/content_safety_check/stage.py:45-56]().

Sources: [astrbot/core/pipeline/content_safety_check/stage.py:15-56]()

### WakingCheckStage & ProcessStage
- **WakingCheckStage**: Evaluates whether the bot should respond based on mentions, direct messages, or keyword triggers, and updates UMOP auto-names [astrbot/core/pipeline/waking_check/umo_auto_name.py:15-30]().
- **ProcessStage**: Coordinates plugin handler execution (`StarRequestSubStage`) and fallback main AI agent invocation [astrbot/core/pipeline/process_stage/stage.py:14-66]().

Sources: [astrbot/core/pipeline/waking_check/umo_auto_name.py:15-30](), [astrbot/core/pipeline/process_stage/stage.py:14-66]()

### ResultDecorateStage & RespondStage
- **ResultDecorateStage**: Handles Text-to-Image rendering, TTS conversion, message segmentation, and plugin decoration events (`OnDecoratingResultEvent`) [astrbot/core/pipeline/result_decorate/stage.py:22-174]().
- **RespondStage**: Validates message components, handles segmented delivery intervals, and executes `event.send(chain)` [astrbot/core/pipeline/respond/stage.py:21-220](), [astrbot/core/pipeline/scheduler.py:82-100]().

Sources: [astrbot/core/pipeline/result_decorate/stage.py:22-174](), [astrbot/core/pipeline/respond/stage.py:21-220](), [astrbot/core/pipeline/scheduler.py:82-100]()

---

# Page: Security and Filtering Stages

# Security and Filtering Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/event/filter/__init__.py](astrbot/api/event/filter/__init__.py)
- [astrbot/core/astr_agent_hooks.py](astrbot/core/astr_agent_hooks.py)
- [astrbot/core/pipeline/__init__.py](astrbot/core/pipeline/__init__.py)
- [astrbot/core/pipeline/rate_limit_check/stage.py](astrbot/core/pipeline/rate_limit_check/stage.py)
- [astrbot/core/pipeline/waking_check/stage.py](astrbot/core/pipeline/waking_check/stage.py)
- [astrbot/core/pipeline/whitelist_check/stage.py](astrbot/core/pipeline/whitelist_check/stage.py)
- [astrbot/core/star/filter/command.py](astrbot/core/star/filter/command.py)
- [astrbot/core/star/filter/command_group.py](astrbot/core/star/filter/command_group.py)
- [astrbot/core/star/filter/custom_filter.py](astrbot/core/star/filter/custom_filter.py)
- [astrbot/core/star/filter/permission.py](astrbot/core/star/filter/permission.py)
- [astrbot/core/star/register/__init__.py](astrbot/core/star/register/__init__.py)
- [astrbot/core/star/register/star_handler.py](astrbot/core/star/register/star_handler.py)
- [astrbot/core/star/star_handler.py](astrbot/core/star/star_handler.py)
- [tests/test_rate_limit_stage.py](tests/test_rate_limit_stage.py)

</details>



## Purpose and Scope

This page documents the security, filtering, and session-level validation mechanisms that protect AstrBot from unauthorized access, rate limit abuse, and malicious content. These stages operate within the message processing pipeline to ensure that only permitted messages reach the LLM and that outgoing responses adhere to safety policies. Key components include whitelist verification, "waking" detection (addressing the bot), rate limiting, and permission/command filtering.

Sources:
- [astrbot/core/pipeline/waking_check/stage.py:36-45]()
- [astrbot/core/pipeline/whitelist_check/stage.py:12-13]()
- [astrbot/core/pipeline/rate_limit_check/stage.py:15-20]()

---

## Security Architecture in the Pipeline

Security and filtering are implemented as modular `Stage` classes within the pipeline. They evaluate the `AstrMessageEvent` and can terminate its propagation by calling `event.stop_event()`. The execution order, defined in `STAGES_ORDER`, ensures that cheap checks happen sequentially before expensive processing.

### Pipeline Security Flow

**Pipeline Security Logic to Code Entity Mapping**
```mermaid
graph TB
    subgraph "PipelineExecution"
        Stage1["WhitelistCheckStage<br/>(astrbot.core.pipeline.whitelist_check.stage)"]
        Stage2["RateLimitStage<br/>(astrbot.core.pipeline.rate_limit_check.stage)"]
        Stage3["WakingCheckStage<br/>(astrbot.core.pipeline.waking_check.stage)"]
    end

    subgraph "CodeEntitiesAndData"
        Event["AstrMessageEvent<br/>(astrbot.core.platform.astr_message_event)"]
        Registry["star_handlers_registry<br/>(astrbot.core.star.star_handler)"]
        Config["AstrBotConfig<br/>(astrbot.core.config)"]
    end

    Stage1 -->|"Allowed"| Stage2
    Stage2 -->|"UnderLimit"| Stage3

    Stage1 -.->|"ReadsWhitelist"| Config
    Stage2 -.->|"FixedWindowLogic"| Event
    Stage3 -.->|"MatchHandlers"| Registry

    style Stage1 stroke-width:2px
    style Stage2 stroke-width:2px
    style Stage3 stroke-width:2px
```

Sources:
- [astrbot/core/pipeline/waking_check/stage.py:36-45]()
- [astrbot/core/pipeline/whitelist_check/stage.py:12-70]()
- [astrbot/core/pipeline/rate_limit_check/stage.py:15-105]()
- [astrbot/core/pipeline/__init__.py:31-68]()

---

## Whitelist Verification

The `WhitelistCheckStage` is the first line of defense. It verifies if the incoming message origin (group or private chat) is permitted to interact with the bot based on the `unified_msg_origin` [astrbot/core/pipeline/whitelist_check/stage.py:60-63]().

- **Configuration**: Controlled by `platform_settings.enable_id_white_list` and `platform_settings.id_whitelist` [astrbot/core/pipeline/whitelist_check/stage.py:16-19]().
- **Exemptions**:
    - **WebChat**: Messages from the built-in dashboard chat (`webchat`) are exempted [astrbot/core/pipeline/whitelist_check/stage.py:43-45]().
    - **Admins**: If `wl_ignore_admin_on_group` or `wl_ignore_admin_on_friend` is enabled, users with the `admin` role bypass the whitelist [astrbot/core/pipeline/whitelist_check/stage.py:48-59]().
- **Logic**: It checks if `event.unified_msg_origin` or the group ID exists in the whitelist [astrbot/core/pipeline/whitelist_check/stage.py:60-63](). If not, `event.stop_event()` is called [astrbot/core/pipeline/whitelist_check/stage.py:70]().

Sources:
- [astrbot/core/pipeline/whitelist_check/stage.py:15-70]()

---

## Rate Limiting

The `RateLimitStage` prevents abuse by limiting message frequency using a **Fixed Window** algorithm [astrbot/core/pipeline/rate_limit_check/stage.py:15-20]().

- **State Management**: It maintains `event_timestamps` (a `deque` of `datetime` objects) and `locks` per `umo` (unified message origin) [astrbot/core/pipeline/rate_limit_check/stage.py:22-26]().
- **Strategies**:
    - `STALL`: Pauses processing using `asyncio.sleep` until the next window opens [astrbot/core/pipeline/rate_limit_check/stage.py:74-82]().
    - `DISCARD`: Immediately stops event propagation via `event.stop_event()` [astrbot/core/pipeline/rate_limit_check/stage.py:83-89]().
- **Cleanup**: `_remove_expired_timestamps` removes entries older than the defined time window [astrbot/core/pipeline/rate_limit_check/stage.py:91-105]().

Sources:
- [astrbot/core/pipeline/rate_limit_check/stage.py:15-105]()

---

## Waking and Command Detection

The `WakingCheckStage` determines if the bot should "listen" to a message and identifies specific command handlers [astrbot/core/pipeline/waking_check/stage.py:36-45]().

### Waking Conditions
1. **Direct Mention**: The bot is `@` mentioned (via `At` component), or a message is a `Reply` to the bot [astrbot/core/pipeline/waking_check/stage.py:134-150]().
2. **Wake Prefix**: The message starts with a string in `wake_prefix` [astrbot/core/pipeline/waking_check/stage.py:114-131]().
3. **Private Chat**: By default, private messages wake the bot unless `friend_message_needs_wake_prefix` is enabled [astrbot/core/pipeline/waking_check/stage.py:152-160]().

### Unique Session Handling
If `unique_session` is enabled, the stage builds a platform-specific `session_id` (e.g., combining sender and group IDs for QQ/Slack) to isolate conversations [astrbot/core/pipeline/waking_check/stage.py:18-34, 87-92]().

### Handler Filtering
This stage iterates through `star_handlers_registry` to find matching handlers [astrbot/core/pipeline/waking_check/stage.py:172-175](). It evaluates filters such as `PermissionTypeFilter` and command filters [astrbot/core/star/star_handler.py:150-186]().

**Command Matching Flow**
```mermaid
graph LR
    Event["AstrMessageEvent"]
    Registry["StarHandlerRegistry<br/>(astrbot.core.star.star_handler)"]
    Filter["CommandFilter<br/>(astrbot.core.star.filter.command)"]
    
    Event --> Registry
    Registry -->|"get_handlers_by_event_type"| Filter
    Filter -->|"filter(event, config)"| Match{"Match?"}
    Match -->|"True"| Activate["ActivateHandler"]
    Match -->|"False"| Skip["SkipHandler"]
```

Sources:
- [astrbot/core/pipeline/waking_check/stage.py:18-175]()
- [astrbot/core/star/filter/command.py:31-50]()
- [astrbot/core/star/filter/command_group.py:12-35]()
- [astrbot/core/star/star_handler.py:150-186]()

---

## Command Filter Implementation

Commands registered by plugins are processed by `CommandFilter` and `CommandGroupFilter`.

- **Signature Analysis**: `CommandFilter` inspects the handler function's signature to map message segments to function arguments, ignoring the first two internal parameters (`self` and `event`) [astrbot/core/star/filter/command.py:66-80]().
- **Parameter Conversion**: `validate_and_convert_params` handles type casting (e.g., `int`, `bool`, `float`, `GreedyStr`) and supports `Optional`/`Union` types via `unwrap_optional` [astrbot/core/star/filter/command.py:93-171, 19-27]().
- **Command Groups**: `CommandGroupFilter` allows nesting. If a user sends just the group name without a sub-command, it raises a `ValueError` with a generated help tree [astrbot/core/star/filter/command_group.py:12-24, 125-135]().

Sources:
- [astrbot/core/star/filter/command.py:15-171]()
- [astrbot/core/star/filter/command_group.py:12-135]()
- [astrbot/core/star/register/star_handler.py:75-126]()

---

## Role and Permission Management

- **Role Assignment**: During `WakingCheckStage`, if a sender's ID matches an entry in `admins_id`, `event.role` is set to `"admin"` [astrbot/core/pipeline/waking_check/stage.py:102-111]().
- **Permission Filters**: `PermissionTypeFilter` checks if the event role matches required levels (`ADMIN`, `MEMBER`, `GROUP_ADMIN`, `SHARED_GROUP_ADMIN`) [astrbot/core/star/filter/permission.py:9-53]().
- **Custom Filters**: Developers can implement `CustomFilter` and use logical operators to combine them [astrbot/core/star/register/star_handler.py:129-191](). Registration of custom filters is done via the `register_custom_filter` decorator [astrbot/api/event/filter/__init__.py:1-40]().

Sources:
- [astrbot/core/pipeline/waking_check/stage.py:102-111]()
- [astrbot/core/star/filter/permission.py:9-53]()
- [astrbot/core/star/register/star_handler.py:129-191]()
- [astrbot/api/event/filter/__init__.py:1-40]()

---

# Page: Main Agent Processing Stage

# Main Agent Processing Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [astrbot/core/pipeline/process_stage/method/star_request.py](astrbot/core/pipeline/process_stage/method/star_request.py)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



The Main Agent Processing Stage (implemented primarily within `ProcessStage` and its sub-stages) is the core intelligence layer of AstrBot's message processing pipeline. This stage builds and executes an AI agent that generates contextually-aware responses by integrating conversation history, persona configurations, knowledge bases, function tools, and external AI providers [astrbot/core/pipeline/process_stage/stage.py:14-26]().

## Overview

The processing stage transforms an incoming `AstrMessageEvent` into an `LLMResponse` (or a stream of responses). It is orchestrated by `ProcessStage`, which delegates to specialized sub-stages based on the configuration and the nature of the event [astrbot/core/pipeline/process_stage/stage.py:14-26]().

The flow generally follows these steps:
1. **Plugin Check**: If a plugin handler is activated (e.g., a command), it executes the specific star handler via `StarRequestSubStage` [astrbot/core/pipeline/process_stage/method/star_request.py:17-26]().
2. **Agent Selection**: The system determines whether to use the built-in `InternalAgentSubStage` (via `AgentRequestSubStage`) or a `ThirdPartyAgentSubStage` (e.g., Dify, Coze, Dashscope, DeerFlow) based on the `agent_runner_type` setting [astrbot/core/config/agent_runner.py:186-189]().
3. **Agent Execution**: The agent runs through an `AgentRunner` (specifically `AgentRunner` or `run_agent` in `astr_main_agent.py`) which manages multi-turn tool calls, context management, and response streaming [astrbot/core/astr_main_agent.py:21-22]().

Sources: [astrbot/core/pipeline/process_stage/stage.py:13-66](), [astrbot/core/config/agent_runner.py:186-189](), [astrbot/core/pipeline/process_stage/method/star_request.py:17-74](), [astrbot/core/astr_main_agent.py:20-22]()

---

## Configuration and Building

### MainAgentBuildConfig
The `MainAgentBuildConfig` dataclass centralizes parameters derived from system configurations to govern agent behavior [astrbot/core/astr_main_agent.py:160-164]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `tool_call_timeout` | `int` | Timeout (in seconds) for a tool call [astrbot/core/astr_main_agent.py:165-169]() |
| `tool_schema_mode` | `str` | The tool schema mode, can be `"full"` or `"skills-like"` [astrbot/core/astr_main_agent.py:170-171]() |
| `kb_agentic_mode` | `bool` | Whether to use agentic mode for knowledge base retrieval. This injects the knowledge base query tool into the main agent's toolset [astrbot/core/astr_main_agent.py:180-182]() |
| `streaming_response` | `bool` | Whether to use streaming response [astrbot/core/astr_main_agent.py:175-176]() |
| `file_extract_enabled`| `bool` | Whether to enable file content extraction for uploaded files [astrbot/core/astr_main_agent.py:183-184]() |
| `file_extract_prov` | `str` | The file extraction provider (e.g., `"moonshotai"`) [astrbot/core/astr_main_agent.py:185-186]() |
| `file_extract_msh_api_key` | `str` | The API key for Moonshot AI file extraction provider [astrbot/core/astr_main_agent.py:187-188]() |
| `context_limit_reached_strategy` | `str` | The strategy to handle context length limit reached (e.g., `"truncate_by_turns"`) [astrbot/core/astr_main_agent.py:189-190]() |
| `llm_compress_instruction` | `str` | The instruction for compression in `llm_compress` strategy [astrbot/core/astr_main_agent.py:191-192]() |
| `llm_compress_keep_recent_ratio` | `float` | Ratio of recent messages to keep during LLM compression [astrbot/core/astr_main_agent.py:193-193]() |

Sources: [astrbot/core/astr_main_agent.py:160-193]()

### Mapping: Natural Language to Code Entities
This diagram associates high-level agent concepts with the specific classes and functions in the codebase.

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        ProcessStage["ProcessStage"]
        StarSub["StarRequestSubStage"]
        AgentReqSub["AgentRequestSubStage"]
        ThirdPartySub["ThirdPartyAgentSubStage"]
        InternalSub["InternalAgentSubStage"]
        AstrMainAgent["AstrMainAgent"]
        AgentRunner["AgentRunner"]
        ResultAgg["_RunnerResultAggregator"]
    end

    subgraph "Natural_Language_Space"
        UserMsg["User_Message_(AstrMessageEvent)"]
        PluginCall["Plugin_Command_Execution"]
        InternalAI["Internal_LLM_Agent"]
        ExternalAI["Third-Party_Agent_(Dify/Coze/Dashscope/DeerFlow)"]
        ToolExec["Tool_Execution_Loop"]
    end

    UserMsg --> ProcessStage
    ProcessStage -- "if activated_handlers" --> StarSub
    ProcessStage -- "default / fallback" --> AgentReqSub
    AgentReqSub -- "if agent_runner_type != 'local'" --> ThirdPartySub
    AgentReqSub -- "if agent_runner_type == 'local'" --> InternalSub
    InternalSub -- "delegates to" --> AstrMainAgent
    AstrMainAgent -- "uses" --> AgentRunner
    AgentRunner -- "manages" --> ToolExec
    ThirdPartySub -- "collects chunks" --> ResultAgg
    StarSub -- "triggers" --> PluginCall
    ExternalAI -- "handled by" --> ThirdPartySub
```

Sources: [astrbot/core/pipeline/process_stage/stage.py:14-66](), [astrbot/core/pipeline/process_stage/method/star_request.py:17-48](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:155-180](), [astrbot/core/astr_main_agent.py:21-22](), [astrbot/core/pipeline/process_stage/method/agent_request.py:30-37]()

---

## Agent Execution and Loop

### AgentRunner and Execution
The processing logic manages LLM calls, detects tool requests, and handles tool results. For internal agents, `AgentRunner` orchestrates the multi-turn interaction [astrbot/core/astr_main_agent.py:21-22]().

Key features of the execution loop:
* **Tool Execution**: Managed via tool execution utility classes like `FunctionToolExecutor` [astrbot/core/astr_agent_tool_exec.py:58-58]() and `ToolSet` [astrbot/core/agent/tool.py:18-18]().
* **Computer Use Tools**: If configured via `computer_use_runtime`, the agent can access shell execution tools such as `LocalExecuteShellTool`, `LocalPythonTool`, or `ShellSessionTool` [astrbot/core/astr_agent_tool_exec.py:34-49](). On Windows, the system resolves local shells via `resolve_windows_shell` [astrbot/core/computer/booters/local.py:32-32]().

Sources: [astrbot/core/astr_main_agent.py:21-22](), [astrbot/core/astr_agent_tool_exec.py:34-58](), [astrbot/core/agent/tool.py:18-18](), [astrbot/core/computer/booters/local.py:32-32]()

### Execution Flow: ProcessStage
The `ProcessStage` acts as the primary router for message processing.

```mermaid
sequenceDiagram
    participant E as "AstrMessageEvent"
    participant P as "ProcessStage"
    participant S as "StarRequestSubStage"
    participant A as "AgentRequestSubStage"
    participant I as "InternalAgentSubStage"
    participant T as "ThirdPartyAgentSubStage"
    participant M as "AstrMainAgent"

    E->>P: "process(event)"
    alt Plugin Handlers Active
        P->>S: "process(event)"
        S-->>P: "yield Result / ProviderRequest"
        opt is ProviderRequest
            P->>A: "process(event)"
        end
    else No Plugin Intercept
        P->>A: "process(event)"
        alt Internal Agent
            A->>I: "process(event, prov_wake_prefix)"
            I->>M: "run(event, ...)"
            M-->>I: "AsyncGenerator (MessageChain)"
            I-->>A: "AsyncGenerator (MessageChain)"
        else Third-Party Agent
            A->>T: "process(event, prov_wake_prefix)"
            T-->>A: "AsyncGenerator (MessageChain)"
        end
    end
    A-->>P: "yield results to pipeline"
    P-->>E: "yield results to pipeline"
```

Sources: [astrbot/core/pipeline/process_stage/stage.py:28-66](), [astrbot/core/pipeline/process_stage/method/star_request.py:23-53](), [astrbot/core/astr_main_agent.py:1-22](), [astrbot/core/pipeline/process_stage/method/agent_request.py:39-53]()

---

## Specialized Processing Features

### Result Decoration and Segmentation
After the agent generates a result, subsequent stages handle final formatting and delivery:

* **Segmented Reply**: Splits long text based on regex or punctuation to simulate human-like typing [astrbot/core/pipeline/process_stage/stage.py:14-66]().
* **Content Safety**: Re-checks generated content if enabled, ensuring LLM outputs comply with safety filters [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:99-103]().
* **T2I Threshold**: Automatically converts long text to images if the word count exceeds configured thresholds [astrbot/core/pipeline/process_stage/stage.py:14-66]().

Sources: [astrbot/core/pipeline/process_stage/stage.py:14-66](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:99-103]()

---

# Page: Result Decoration Stage

# Result Decoration Stage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [astrbot/core/message/components.py](astrbot/core/message/components.py)
- [astrbot/core/message/message_event_result.py](astrbot/core/message/message_event_result.py)
- [astrbot/core/pipeline/respond/stage.py](astrbot/core/pipeline/respond/stage.py)
- [astrbot/core/pipeline/result_decorate/stage.py](astrbot/core/pipeline/result_decorate/stage.py)
- [astrbot/core/platform/astr_message_event.py](astrbot/core/platform/astr_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py)
- [astrbot/core/platform/sources/telegram/tg_event.py](astrbot/core/platform/sources/telegram/tg_event.py)
- [astrbot/core/utils/t2i/local_strategy.py](astrbot/core/utils/t2i/local_strategy.py)
- [astrbot/core/utils/t2i/network_strategy.py](astrbot/core/utils/t2i/network_strategy.py)
- [astrbot/core/utils/t2i/renderer.py](astrbot/core/utils/t2i/renderer.py)
- [astrbot/core/utils/t2i/template/astrbot_powershell.html](astrbot/core/utils/t2i/template/astrbot_powershell.html)
- [astrbot/core/utils/t2i/template/astrbot_vitepress.html](astrbot/core/utils/t2i/template/astrbot_vitepress.html)
- [astrbot/core/utils/t2i/template/base.html](astrbot/core/utils/t2i/template/base.html)
- [astrbot/core/utils/t2i/template_manager.py](astrbot/core/utils/t2i/template_manager.py)
- [dashboard/src/components/shared/T2ITemplateEditor.vue](dashboard/src/components/shared/T2ITemplateEditor.vue)
- [tests/test_t2i_local_strategy.py](tests/test_t2i_local_strategy.py)
- [tests/test_t2i_template_manager.py](tests/test_t2i_template_manager.py)

</details>



The Result Decoration Stage handles transformations, policy enforcement, and structural enhancements applied to `MessageEventResult` objects after agent generation but prior to platform delivery [astrbot/core/pipeline/result_decorate/stage.py:126-135](). Responsibilities include text-to-speech (TTS) conversion, text-to-image (T2I) rendering, message segmentation, content safety validation, event hook execution, and platform-specific node wrapping.

---

## 1. Stage Position and Pipeline Integration

`ResultDecorateStage` executes immediately following main agent processing (`ProcessStage`) and prior to delivery dispatch via `RespondStage` [astrbot/core/pipeline/result_decorate/stage.py:126-135](). If the message type is marked as a streaming result (`ResultContentType.STREAMING_RESULT`), decoration is bypassed to allow immediate streaming dispatch [astrbot/core/pipeline/result_decorate/stage.py:134-135]().

Title: Pipeline Stage Integration bridging Natural Language to Code Entity Space
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["AgentResponseGeneration"] --> B["ResultDecorationAndTransform"]
        B --> C["PlatformDispatch"]
    end
    subgraph "CodeEntitySpace"
        D["ProcessStage<br/>(astrbot/core/pipeline/process_stage/stage.py)"] --> E["ResultDecorateStage.process<br/>(astrbot/core/pipeline/result_decorate/stage.py)"]
        E --> F["RespondStage.process<br/>(astrbot/core/pipeline/respond/stage.py)"]
    end
    A -.-> D
    B -.-> E
    C -.-> F
```

Sources: [astrbot/core/pipeline/result_decorate/stage.py:126-135](), [astrbot/core/pipeline/respond/stage.py:173-182]()

---

## 2. Class Structure and Configuration Initialization

The `ResultDecorateStage` inherits from `Stage` and initializes configuration parameters from `ctx.astrbot_config` [astrbot/core/pipeline/result_decorate/stage.py:21-25]().

Title: ResultDecorateStage Class Structure
```mermaid
classDiagram
    class Stage {
        <<abstract>>
        +initialize(ctx: PipelineContext)
        +process(event: AstrMessageEvent)
    }
    
    class ResultDecorateStage {
        -reply_prefix: str
        -reply_with_mention: bool
        -reply_with_quote: bool
        -t2i_word_threshold: int
        -t2i_strategy: str
        -tts_trigger_probability: float
        -enable_segmented_reply: bool
        -words_count_threshold: int
        -split_mode: str
        +initialize(ctx: PipelineContext)
        +process(event: AstrMessageEvent)
        -_split_text_by_words(text: str)
    }
    
    Stage <|-- ResultDecorateStage
```

### Key Configuration Parameters

| Configuration Key | Purpose | Code Reference / Default |
|------------------|---------|--------------------------|
| `reply_prefix` | Prefix string prepended to the first `Plain` component | `ctx.astrbot_config["platform_settings"]["reply_prefix"]` [astrbot/core/pipeline/result_decorate/stage.py:25-25]() |
| `t2i_word_threshold` | Character length threshold to trigger T2I rendering | Min 50, default 150 [astrbot/core/pipeline/result_decorate/stage.py:32-37]() |
| `tts_trigger_probability` | Probability factor for converting LLM text output into audio | Float range `[0.0, 1.0]` [astrbot/core/pipeline/result_decorate/stage.py:46-56]() |
| `segmented_reply.enable` | Flag to split long outputs into discrete chunks | Boolean [astrbot/core/pipeline/result_decorate/stage.py:64-66]() |

Sources: [astrbot/core/pipeline/result_decorate/stage.py:21-103]()

---

## 3. Processing Execution Flow

The `process()` method manages the execution sequence, applying optional content safety checking, event hook broadcasts, and transformation passes [astrbot/core/pipeline/result_decorate/stage.py:126-174]().

Title: ResultDecorateStage Logic Flow
```mermaid
flowchart TD
    Start["ResultDecorateStage.process(event: AstrMessageEvent)"] --> GetResult["result = event.get_result()"]
    GetResult --> CheckStreaming{"result.result_content_type == STREAMING_RESULT?"}
    CheckStreaming -- Yes --> End["Return"]
    CheckStreaming -- No --> Safety["Content Safety Check (ContentSafetyCheckStage)"]
    
    Safety --> Hooks["Broadcast EventType.OnDecoratingResultEvent"]
    Hooks --> Prefix["Apply reply_prefix"]
    Prefix --> Seg["Segmented Reply Processing"]
    Seg --> TTS["TTS Conversion (Probability Roll)"]
    TTS --> T2I["T2I Rendering (Word Threshold)"]
    T2I --> Forward["OneBot Forward Node Wrap"]
    Forward --> Mention["At Mention / Quote Reply Binding"]
    Mention --> End
```

Sources: [astrbot/core/pipeline/result_decorate/stage.py:126-174]()

---

## 4. Text-to-Speech (TTS) Conversion Subsystem

TTS functionality evaluates `Plain` text segments and converts them into `Record` audio components based on a random probability check against `tts_trigger_probability` [astrbot/core/pipeline/result_decorate/stage.py:46-56](). 

- **File Management**: Generated audio assets interface with `file_token_service` to expose download paths [astrbot/core/pipeline/result_decorate/stage.py:7-7]() / [astrbot/core/message/components.py:40-40]().
- **Component Representation**: The `Record` class handles file identifiers, URLs, and base64 strings [astrbot/core/message/components.py:135-165]().
- **Platform Serialization**: In adapters such as `AiocqhttpAdapter`, `Record` structures are serialized to base64 payloads [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:37-46]().

Sources: [astrbot/core/pipeline/result_decorate/stage.py:46-56](), [astrbot/core/message/components.py:135-165](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:37-46]()

---

## 5. Text-to-Image (T2I) Rendering Subsystem

When text volume exceeds `t2i_word_threshold`, components are processed using `HtmlRenderer` [astrbot/core/pipeline/result_decorate/stage.py:32-37]() / [astrbot/core/utils/t2i/renderer.py:9-12]().

Title: T2I Rendering Architecture bridging Natural Language to Code Entity Space
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["LongTextPlainContent"] --> B["TemplateHtmlRendering"]
    end
    subgraph "CodeEntitySpace"
    C["HtmlRenderer.render_t2i<br/>(astrbot/core/utils/t2i/renderer.py)"] --> D["NetworkRenderStrategy.render_custom_template<br/>(astrbot/core/utils/t2i/network_strategy.py)"]
    C --> E["LocalRenderStrategy.render<br/>(astrbot/core/utils/t2i/local_strategy.py)"]
    end
    A -.-> C
    B -.-> D
```

- **Strategies**: `NetworkRenderStrategy` delegates rendering to a remote endpoint via HTTP POST, supporting Shiki runtime script injection for code syntax highlighting [astrbot/core/utils/t2i/network_strategy.py:74-92](). `LocalRenderStrategy` executes rendering locally via PIL [astrbot/core/utils/t2i/local_strategy.py:11-12]().
- **Templates**: Configuration points to active templates like `base.html` [astrbot/core/pipeline/result_decorate/stage.py:40-40]().

Sources: [astrbot/core/utils/t2i/renderer.py:9-61](), [astrbot/core/utils/t2i/network_strategy.py:74-192](), [astrbot/core/pipeline/result_decorate/stage.py:32-40]()

---

## 6. Message Segmentation and Formatting

Segmented replies break down extensive text blocks into discrete message objects to respect platform limitations or simulate natural typing cadences [astrbot/core/pipeline/result_decorate/stage.py:58-89]().

- **Split Rules**: Utilizes regular expressions or token splitters (`split_words`) defined in `ctx.astrbot_config` [astrbot/core/pipeline/result_decorate/stage.py:70-76]().
- **Implementation**: The helper `_split_text_by_words()` splits strings based on compiled punctuation patterns [astrbot/core/pipeline/result_decorate/stage.py:104-124]().
- **Interval Timing**: `RespondStage` consumes the segmented chain and calculates delays using either random ranges or log-based algorithms (`interval_method`) [astrbot/core/pipeline/respond/stage.py:72-108]().

Sources: [astrbot/core/pipeline/result_decorate/stage.py:58-89](), [astrbot/core/pipeline/result_decorate/stage.py:104-124](), [astrbot/core/pipeline/respond/stage.py:72-108]()

---

## 7. Response Content Safety and Event Hooks

Additional compliance checks and event broadcast hooks execute during the result decoration phase [astrbot/core/pipeline/result_decorate/stage.py:91-100]() / [astrbot/core/pipeline/result_decorate/stage.py:159-174]().

- **Response Content Safety**: If `content_safety.also_use_in_response` is enabled, text payloads are verified via `ContentSafetyCheckStage` prior to finalization [astrbot/core/pipeline/result_decorate/stage.py:91-100]().
- **Event Hooks**: Dispatches `EventType.OnDecoratingResultEvent` to allow loaded plugins to intercept and modify the message event before platform transmission [astrbot/core/pipeline/result_decorate/stage.py:159-174]().

Sources: [astrbot/core/pipeline/result_decorate/stage.py:91-100](), [astrbot/core/pipeline/result_decorate/stage.py:159-174]()

---

# Page: Response Stage and Message Sending

# Response Stage and Message Sending

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/message/components.py](astrbot/core/message/components.py)
- [astrbot/core/message/message_event_result.py](astrbot/core/message/message_event_result.py)
- [astrbot/core/pipeline/respond/stage.py](astrbot/core/pipeline/respond/stage.py)
- [astrbot/core/pipeline/result_decorate/stage.py](astrbot/core/pipeline/result_decorate/stage.py)
- [astrbot/core/platform/astr_message_event.py](astrbot/core/platform/astr_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py)
- [astrbot/core/platform/sources/telegram/tg_event.py](astrbot/core/platform/sources/telegram/tg_event.py)

</details>



## Purpose and Scope

This page covers the final stages of AstrBot's message processing pipeline, specifically focusing on response validation, segmentation, streaming delivery, and platform-specific message sending. It details the operation of `RespondStage`, message chain validation rules, multi-mode sending architectures, and how platform adapters (`aiocqhttp`, `telegram`, etc.) map internal `MessageChain` structures into native platform network payloads.

Sources: [astrbot/core/pipeline/respond/stage.py:19-50](), [astrbot/core/message/message_event_result.py:18-47]()

## RespondStage Architecture

The `RespondStage` class located at [astrbot/core/pipeline/respond/stage.py:19-19]() serves as the final step in the pipeline. It validates generated message chains, selects delivery modes (streaming, segmented reply, or bulk), and invokes platform adapters.

Title: Natural Language Space to Code Entity Space - Response Pipeline Architecture
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language and Event Space"]
        A["Message Validation"]
        B["Segmented Reply Calculation"]
        C["Platform Delivery Dispatch"]
    end

    subgraph CodeSpace["Code Entity Space"]
        D["RespondStage<br/>(astrbot/core/pipeline/respond/stage.py:19)"]
        E["_is_empty_message_chain()<br/>(astrbot/core/pipeline/respond/stage.py:109)"]
        F["_calc_comp_interval()<br/>(astrbot/core/pipeline/respond/stage.py:98)"]
        G["AiocqhttpMessageEvent<br/>(aiocqhttp_message_event.py:23)"]
        H["TelegramPlatformEvent<br/>(tg_event.py:38)"]
    end

    A --> D
    D --> E
    B --> D
    D --> F
    C --> D
    D --> G
    D --> H
```
Sources: [astrbot/core/pipeline/respond/stage.py:19-50]()

**Initialization and State**

The `initialize(ctx: PipelineContext)` method at [astrbot/core/pipeline/respond/stage.py:52-89]() loads configuration parameters from `ctx.astrbot_config` to configure segmented reply behavior and validation rules.

| Instance Variable | Source Configuration Path | Purpose |
|------------------|---------------------------|---------|
| `_component_validators` | Static definition at [astrbot/core/pipeline/respond/stage.py:21-50]() | Maps component types to validation lambdas for non-empty checks |
| `enable_seg` | `platform_settings.segmented_reply.enable` | Global switch for segmented sending |
| `interval_method` | `platform_settings.segmented_reply.interval_method` | `"log"` (based on text length) or `"random"` |
| `interval` | `platform_settings.segmented_reply.interval` | Min/max interval range for random mode |

Sources: [astrbot/core/pipeline/respond/stage.py:19-90]()

## Message Chain Validation

`RespondStage` ensures that response message chains contain valid content prior to dispatch. The `_is_empty_message_chain()` method iterates through the components in `MessageEventResult.chain` and evaluates them using `_component_validators` [astrbot/core/pipeline/respond/stage.py:109-128]().

| Component Type | Validation Logic | Line Citation |
|---------------|-------------------|---------------|
| `Comp.Plain` | `bool(comp.text and comp.text.strip())` | [astrbot/core/pipeline/respond/stage.py:22-24]() |
| `Comp.Record` | `bool(comp.file)` | [astrbot/core/pipeline/respond/stage.py:26-26]() |
| `Comp.Image` | `bool(comp.file)` | [astrbot/core/pipeline/respond/stage.py:29-29]() |
| `Comp.At` | `bool(comp.qq) or bool(comp.name)` | [astrbot/core/pipeline/respond/stage.py:28-28]() |
| `Comp.Reply` | `bool(comp.id) and comp.sender_id is not None` | [astrbot/core/pipeline/respond/stage.py:30-30]() |
| `Comp.File` | `bool(comp.file_ or comp.url)` | [astrbot/core/pipeline/respond/stage.py:34-34]() |

If a chain fails validation across all components, sending is aborted to prevent upstream platform errors [astrbot/core/pipeline/respond/stage.py:189-190]().

Sources: [astrbot/core/pipeline/respond/stage.py:21-50](), [astrbot/core/pipeline/respond/stage.py:109-128]()

## Sending Modes

### Mode 1: Streaming Response
When `result.result_content_type == ResultContentType.STREAMING_RESULT`, the stage delegates output generation directly to `event.send_streaming()` [astrbot/core/pipeline/respond/stage.py:187-203]().
- **Real-time Segmenting**: Evaluates streaming strategy configurations.
- **Completion Flagging**: Sets an internal extra flag `_streaming_finished` on the event to prevent duplicate execution loops if downstream handlers modify the result after streaming completes [astrbot/core/pipeline/respond/stage.py:179-181]().

### Mode 2: Segmented Reply
If `is_seg_reply_required()` returns `True`, components are partitioned and delivered sequentially with computed delays [astrbot/core/pipeline/respond/stage.py:230-258]().
- **Platform Exclusions**: Segmented replies are disabled for specific HTTP-based webhook platforms such as `qq_official_webhook`, `weixin_official_account`, and `dingtalk` [astrbot/core/pipeline/respond/stage.py:140-145]().
- **Media Isolation**: Audio/voice components (`Record`) are handled appropriately [astrbot/core/pipeline/respond/stage.py:232-232]().
- **Delay Computation**: Handled by `_calc_comp_interval()`. When log mode is active, timing scales logarithmically via `math.log(wc + 1, self.log_base)` [astrbot/core/pipeline/respond/stage.py:100-104]().

### Mode 3: Bulk Send
For standard, non-streaming deliveries, components are batched into standard messages.
- **Header Prepending**: `Reply` and `At` components are extracted and prepended to the leading message chunk [astrbot/core/pipeline/respond/stage.py:270-273]().
- **Specialized Media Routing**: Components requiring dedicated action endpoints (such as `Record`, `Video`, `File`) are dispatched individually prior to the bulk text payload [astrbot/core/pipeline/respond/stage.py:274-282]().

Sources: [astrbot/core/pipeline/respond/stage.py:130-147](), [astrbot/core/pipeline/respond/stage.py:173-291]()

## Platform-Specific Send Implementations

Platform adapters handle the transport layer by implementing `send()` or `send_streaming()` methods on platform-specific event classes.

Title: Natural Language Space to Code Entity Space - Platform Adapter Message Dispatch
```mermaid
graph TB
    subgraph NaturalLanguage["Platform Event Layer"]
        A["OneBot V11 Message Dispatch"]
        B["Telegram Markdown and Chunking"]
    end

    subgraph CodeSpace["Code Entity Space"]
        C["AiocqhttpMessageEvent<br/>(aiocqhttp_message_event.py:23)"]
        D["AiocqhttpMessageEvent._dispatch_send()<br/>(aiocqhttp_message_event.py:91)"]
        E["TelegramPlatformEvent<br/>(tg_event.py:38)"]
        F["TelegramPlatformEvent._send_text_chunks()<br/>(tg_event.py:109)"]
    end

    A --> C
    C --> D
    B --> E
    E --> F
```
Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:23-182](), [astrbot/core/platform/sources/telegram/tg_event.py:38-208]()

### OneBot (aiocqhttp)
The `AiocqhttpMessageEvent` class at [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:23-23]() bridges internal messages to OneBot V11:
- **Base64 Serialization**: `_from_segment_to_dict()` transforms `Image` and `Record` objects into base64 data URIs [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:35-45]().
- **Forward Actions**: Native node arrays (`Node`, `Nodes`) invoke `send_group_forward_msg` or `send_private_forward_msg` [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:154-172]().

Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:23-182]()

### Telegram
The `TelegramPlatformEvent` class at [astrbot/core/platform/sources/telegram/tg_event.py:38-38]() handles Telegram bot API delivery:
- **Length Partitioning**: `_split_message()` partitions message text to comply with Telegram's character limits (`MAX_MESSAGE_LENGTH = 4096`) [astrbot/core/platform/sources/telegram/tg_event.py:84-106]().
- **Markdown Processing**: `_send_text_chunks()` normalizes payload text via `telegramify_markdown.markdownify()` under `MarkdownV2` [astrbot/core/platform/sources/telegram/tg_event.py:109-131]().
- **Chat Actions**: `_send_chat_action()` manages `ChatAction` states such as typing or uploading files based on the payload structure [astrbot/core/platform/sources/telegram/tg_event.py:133-155]().

Sources: [astrbot/core/platform/sources/telegram/tg_event.py:38-208]()

## Summary Table

| Feature Subsystem | Target Class / Function | Description |
|-------------------|-------------------------|-------------|
| **Component Validation** | `RespondStage._is_empty_message_chain` | Validates component integrity for types like `Plain`, `Image`, `Record` [astrbot/core/pipeline/respond/stage.py:109-109]() |
| **Segmented Timing** | `RespondStage._calc_comp_interval` | Computes delays via log or random distributions [astrbot/core/pipeline/respond/stage.py:98-98]() |
| **Stream Tracking** | `RespondStage.process` | Monitors execution status using the `_streaming_finished` flag [astrbot/core/pipeline/respond/stage.py:179-181]() |
| **OneBot Transformation** | `AiocqhttpMessageEvent._from_segment_to_dict` | Converts media segments into base64 payloads for OneBot [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:35-35]() |
| **Telegram Chunking** | `TelegramPlatformEvent._split_message` | Enforces length limitations on Telegram outbound text chunks [astrbot/core/platform/sources/telegram/tg_event.py:84-84]() |

Sources: [astrbot/core/pipeline/respond/stage.py:19-297](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:23-67](), [astrbot/core/platform/sources/telegram/tg_event.py:38-131]()

---

# Page: Platform Adapters

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/manager.py](astrbot/core/platform/manager.py)
- [astrbot/core/platform/platform.py](astrbot/core/platform/platform.py)
- [astrbot/core/star/filter/platform_adapter_type.py](astrbot/core/star/filter/platform_adapter_type.py)
- [dashboard/src/assets/images/platform_logos/matrix.svg](dashboard/src/assets/images/platform_logos/matrix.svg)
- [dashboard/src/assets/images/platform_logos/onebot.png](dashboard/src/assets/images/platform_logos/onebot.png)
- [dashboard/src/utils/platformUtils.js](dashboard/src/utils/platformUtils.js)
- [docs/zh/platform/matrix.md](docs/zh/platform/matrix.md)

</details>



Platform adapters serve as the integration layer between AstrBot and external messaging services such as QQ, Telegram, Discord, WeChat, Lark, and DingTalk [astrbot/core/star/filter/platform_adapter_type.py:9-29](). They translate platform-specific message payloads into AstrBot's unified `AstrBotMessage` and `AstrMessageEvent` abstractions, and convert outgoing `MessageChain` objects back into platform-native formats. 

This is a parent page providing a high-level overview of the platform adapter subsystem. For deep technical details, refer to the child pages linked throughout this document.

---

## Platform Adapter Architecture

All platform adapters inherit from the `Platform` abstract base class [astrbot/core/platform/platform.py:38-185](), which defines the adapter lifecycle, status management via `PlatformStatus` [astrbot/core/platform/platform.py:20-27](), error tracking via `PlatformError` [astrbot/core/platform/platform.py:30-36](), and metadata definition through `PlatformMetadata` [astrbot/core/platform/platform_metadata.py](). The `PlatformManager` [astrbot/core/platform/manager.py:22-38]() handles dynamic loading of adapter classes, task orchestration, and graceful termination [astrbot/core/platform/manager.py:51-87]().

For details on the base class design, registration decorators, and adapter lifecycle management, see [Platform Adapter Architecture](#4.1).

### Diagram: Platform Class Hierarchy and Code Entities
```mermaid
classDiagram
    class ["Platform"] {
        <<abstract>>
        +dict config
        +Queue _event_queue
        +str client_self_id
        +PlatformStatus _status
        +run()* Coroutine
        +terminate() Awaitable
        +meta()* PlatformMetadata
        +send_by_session(session, message_chain) Awaitable
        +commit_event(event)
        +create_event(message) AstrMessageEvent
    }

    class ["PlatformManager"] {
        +list[Platform] platform_insts
        +dict _platform_tasks
        +initialize() Awaitable
        +load_platform(platform_config) Awaitable
        +_start_platform_task(task_name, inst)
        +_terminate_inst_and_tasks(inst) Awaitable
    }

    class ["PlatformMetadata"] {
        +str name
        +str id
        +str adapter_display_name
        +bool support_streaming_message
        +bool support_proactive_message
    }

    class ["PlatformStatus"] {
        <<enumeration>>
        PENDING
        RUNNING
        ERROR
        STOPPED
    }

    ["PlatformManager"] --> ["Platform"] : "manages"
    ["Platform"] ..> ["PlatformMetadata"] : "returns"
    ["Platform"] ..> ["PlatformStatus"] : "uses"
```
Sources: [astrbot/core/platform/platform.py:20-132](), [astrbot/core/platform/manager.py:22-87]()

---

## Connection Modes and Webhook System

Platform adapters utilize various network connection strategies to ingest messages from external services, including WebSocket connections, long-polling, direct HTTP webhooks, and AstrBot's centralized unified webhook system. The `PlatformManager` initiates these connection loops as asynchronous tasks wrapped with error monitoring [astrbot/core/platform/manager.py:51-60]().

For details on WebSocket event streaming, webhook routers, long connection management, and unified webhook endpoints, see [Connection Modes and Webhook System](#4.2).

### Diagram: Natural Language Space to Code Entity Space - Adapter Connection and Event Dispatch Flow
```mermaid
graph TD
    subgraph "ExternalMessagingService"
        [UserPlatformClient] --> |"WebSocket / HTTP POST"| [WebhookRouter]
    end

    subgraph "AstrBotCodeEntitySpace"
        [WebhookRouter] --> |"Platform.webhook_callback()"| [WecomPlatformAdapter]
        [QQOfficialPlatformAdapter] --> |"ManagedBotWebSocket"| [ClientWebSocketResponse]
        [WecomPlatformAdapter] --> |"Platform.commit_event()"| [Queue]
        [QQOfficialPlatformAdapter] --> |"Platform.commit_event()"| [Queue]
        [Queue] == "asyncio.Queue" ==> [EventBus]
    end
```
Sources: [astrbot/core/platform/platform.py:147-185](), [astrbot/core/platform/manager.py:51-60](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:71-95]()

---

## Message Component Transformation

Adapters normalize heterogeneous message structures received from messaging services into a unified internal representation (`AstrBotMessage` and `MessageChain`), and conversely serialize outgoing message components into platform-specific payload formats.

For details on component parsing, schema mapping, and event construction across different protocols, see [Message Component Transformation](#4.3).

Sources: [astrbot/api/platform.py:22](), [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:198-202]()

---

## Platform-Specific Implementations

AstrBot provides built-in adapters for major messaging ecosystems, categorized by platform types such as QQ (`aiocqhttp`, `qq_official`, `qq_official_webhook`), Telegram, Discord, WeChat (`wecom`, `wecom_ai_bot`, `weixin_official_account`, `weixin_oc`), Lark, DingTalk, Slack, Misskey, Satori, KOOK, LINE, Mattermost, and Matrix [astrbot/core/star/filter/platform_adapter_type.py:9-29](). These are exposed via the `PlatformAdapterType` enum and mapped in `ADAPTER_NAME_2_TYPE` [astrbot/core/star/filter/platform_adapter_type.py:33-54](), with metadata and UI icons managed via `dashboard/src/utils/platformUtils.js` [dashboard/src/utils/platformUtils.js:10-76]().

For specific configuration parameters, SDK dependencies, and implementation quirks for each platform, see [Platform-Specific Implementations](#4.4).

Sources: [astrbot/core/star/filter/platform_adapter_type.py:9-54](), [dashboard/src/utils/platformUtils.js:10-76]()

---

## Media Handling and File Service

Platform adapters handle binary media assets (images, audio records, video files, and documents) by downloading them from platform servers, performing necessary format conversions (such as AMR/Opus audio transcoding), and uploading media payloads via platform-specific file APIs or AstrBot's internal file token service.

For details on file resolution, caching, and media upload routines, see [Media Handling and File Service](#4.5).

Sources: [astrbot/core/platform/sources/wecom/wecom_event.py:118-133](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:35]()

---

## Web Chat Platform Adapter

The built-in `WebChatAdapter` [astrbot/core/platform/manager.py:100]() provides a native browser-based chat interface integrated directly with the AstrBot dashboard backend, bypassing external IM gateways for local debugging and management.

For details on the `WebChatAdapter` implementation and its frontend dashboard integration, see [Web Chat Platform Adapter](#4.6).

Sources: [astrbot/core/platform/manager.py:99-102](), [dashboard/src/utils/platformUtils.js:10-120]()

---

# Page: Platform Adapter Architecture

# Platform Adapter Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/manager.py](astrbot/core/platform/manager.py)
- [astrbot/core/platform/platform.py](astrbot/core/platform/platform.py)
- [astrbot/core/platform/platform_metadata.py](astrbot/core/platform/platform_metadata.py)
- [astrbot/core/platform/register.py](astrbot/core/platform/register.py)
- [astrbot/core/provider/register.py](astrbot/core/provider/register.py)
- [astrbot/core/star/filter/platform_adapter_type.py](astrbot/core/star/filter/platform_adapter_type.py)
- [dashboard/src/assets/images/platform_logos/matrix.svg](dashboard/src/assets/images/platform_logos/matrix.svg)
- [dashboard/src/assets/images/platform_logos/onebot.png](dashboard/src/assets/images/platform_logos/onebot.png)
- [dashboard/src/utils/platformUtils.js](dashboard/src/utils/platformUtils.js)
- [docs/zh/platform/matrix.md](docs/zh/platform/matrix.md)

</details>



## Purpose and Scope

The Platform Adapter Architecture provides a unified abstraction layer for integrating multiple messaging platforms into AstrBot's message processing pipeline. It supports a wide range of platforms including QQ (Official and OneBot), Telegram, Discord, WeChat, Lark, DingTalk, Slack, Misskey, Satori, KOOK, LINE, Mattermost, Matrix, and others [astrbot/core/star/filter/platform_adapter_type.py:9-30]().

**Core Pattern**: Each platform integration consists of a registration mechanism and two primary implementation components:
1. **`Platform` subclass**: Handles connection lifecycle, configuration, and outgoing message routing via `send_by_session()` [astrbot/core/platform/platform.py:38-146]().
2. **`AstrMessageEvent` subclass**: Implements platform-specific `send()` and `send_streaming()` methods for response delivery within an event context [astrbot/core/platform/astr_message_event.py:35-230]().

This design decouples platform-specific protocols (WebSocket, Webhook, Polling) from internal message processing logic, allowing the core to process events regardless of their origin.

Sources: [astrbot/core/platform/platform.py:38-146](), [astrbot/core/platform/manager.py:22-101](), [astrbot/core/star/filter/platform_adapter_type.py:9-30]()

## Dual-Class Architecture Overview

The architecture bridges the gap between external platform protocols and AstrBot's internal processing pipeline.

Title: Platform Entity Mapping
```mermaid
graph TB
    subgraph "Registration_System"
        REG["register_platform_adapter()"]
        MAP["platform_cls_map"]
    end
    
    subgraph "Platform_Management"
        PM["PlatformManager"]
        PT["PlatformTasks"]
    end
    
    subgraph "Platform_Adapter_Implementation"
        Platform["Platform"]
        AIOCQ["AiocqhttpAdapter"]
        QQOFF["QQOfficialPlatformAdapter"]
        WEB["WebChatAdapter"]
        MATRIX["MatrixPlatformAdapter"]
    end
    
    subgraph "Message_Representation"
        ABM["AstrBotMessage"]
        MM["MessageMember"]
        GP["Group"]
    end
    
    REG --> MAP
    MAP --> PM
    PM --> PT
    PM --> Platform
    
    Platform --> AIOCQ
    Platform --> QQOFF
    Platform --> WEB
    Platform --> MATRIX
    
    AIOCQ -->|"converts to"| ABM
    ABM -->|"contains"| MM
    ABM -->|"contains"| GP
```
Sources: [astrbot/core/platform/platform.py:38-146](), [astrbot/core/platform/manager.py:22-101](), [astrbot/core/platform/register.py:7-9](), [astrbot/core/platform/register.py:11-60]()

**Dual-Class Responsibilities:**

| Aspect | Platform Subclass | AstrMessageEvent Subclass |
|--------|------------------|---------------------------|
| **Purpose** | Connection lifecycle and ingestion | Response delivery and platform-specific send logic |
| **Key Methods** | `run()`, `terminate()`, `meta()`, `send_by_session()` | `send()`, `send_streaming()`, `send_typing()` |
| **Holds Reference To** | Platform client, event queue | Platform client, message metadata |
| **Example** | `AiocqhttpAdapter` [astrbot/core/platform/manager.py:135-138]() | `QQOfficialMessageEvent` (Implementation-specific) |

Sources: [astrbot/core/platform/platform.py:38-146](), [astrbot/core/platform/manager.py:22-101]()

## Platform Base Class (ABC)

The `Platform` abstract base class in [astrbot/core/platform/platform.py:38-169]() defines the contract for all platform adapters:

| Method | Return Type | Required | Description |
|--------|-------------|----------|-------------|
| `__init__(config, event_queue)` | `None` | Yes | Initialize with config dict and `asyncio.Queue`. [astrbot/core/platform/platform.py:39-45]() |
| `run()` | `Coroutine` | Yes | Start connection (WebSocket, webhook, polling). [astrbot/core/platform/platform.py:121-124]() |
| `terminate()` | `Awaitable` | Yes | Gracefully shutdown adapter and close connections. [astrbot/core/platform/platform.py:126-127]() |
| `meta()` | `PlatformMetadata` | Yes | Return metadata (name, id, support_streaming_message, etc.). [astrbot/core/platform/platform.py:129-132]() |
| `send_by_session(session, message_chain)` | `Awaitable` | Optional | Proactive message sending without incoming event context. [astrbot/core/platform/platform.py:134-145]() |
| `webhook_callback(request)` | `Awaitable` | Optional | Unified Webhook entry point. [astrbot/core/platform/platform.py:170-185]() |

**Status Tracking:**
The `PlatformStatus` enum tracks the lifecycle of an adapter instance: `PENDING`, `RUNNING`, `ERROR`, `STOPPED` [astrbot/core/platform/platform.py:20-26]().

Sources: [astrbot/core/platform/platform.py:20-185]()

## Platform Management and Lifecycle

The `PlatformManager` handles the instantiation, task management, and cleanup of all enabled platform adapters. It is initialized during the core startup sequence [astrbot/core/platform/manager.py:22-36]().

Title: Platform Boot Sequence
```mermaid
sequenceDiagram
    participant Core as "AstrBotCore"
    participant PM as "PlatformManager"
    participant Reg as "platform_cls_map"
    participant Inst as "Platform"
    participant Task as "asyncio.Task"

    Core->>PM: "initialize()"
    loop "For each platform in platforms_config"
        PM->>PM: "load_platform(platform_config)"
        PM->>Reg: "get adapter class"
        PM->>Inst: "__init__(config, event_queue)"
        PM->>PM: "_start_platform_task(task_name, inst)"
        PM->>Task: "create_task(inst.run())"
        PM->>Task: "create_task(_task_wrapper)"
    end
    PM->>PM: "Load WebChatAdapter"
```
Sources: [astrbot/core/platform/manager.py:22-101](), [astrbot/core/platform/platform.py:39-45](), [astrbot/core/platform/register.py:7-9]()

**Task Wrapping and Error Handling:**
`PlatformManager` wraps the `run()` coroutine of each adapter in a `_task_wrapper`. This wrapper monitors the task for exceptions and updates the adapter's status if it crashes [astrbot/core/platform/manager.py:53-56]().

**Hot Reloading Support**:
The system supports unregistration of adapters by module prefix via `unregister_platform_adapters_by_module`, which is essential for plugin hot-reloading [astrbot/core/platform/register.py:66-91]().

Sources: [astrbot/core/platform/manager.py:22-101](), [astrbot/core/platform/register.py:7-91]()

## Adapter Registration System

Platform adapters use the `register_platform_adapter` decorator to provide metadata to the core system and the Web Dashboard [astrbot/core/platform/register.py:11-20]().

**Metadata Fields [astrbot/core/platform/platform_metadata.py:5-37]()**:
- `name`: The type name of the platform (e.g., `aiocqhttp`, `telegram`) [astrbot/core/platform/platform_metadata.py:6-7]().
- `id`: Unique identifier for the instance [astrbot/core/platform/platform_metadata.py:10-11]().
- `default_config_tmpl`: Template used to generate the initial configuration in the Dashboard [astrbot/core/platform/register.py:35-41]().
- `support_streaming_message`: Boolean indicating if the platform supports real-time message updates [astrbot/core/platform/platform_metadata.py:20-21]().
- `config_metadata`: Metadata used by the Dashboard to generate configuration forms [astrbot/core/platform/platform_metadata.py:33-37]().

**Platform Adapter Type Enum**
The `PlatformAdapterType` enum [astrbot/core/star/filter/platform_adapter_type.py:9-30]() provides a programmatic way to refer to different platform types, used for filtering events or configuring platform-specific behaviors. The `ADAPTER_NAME_2_TYPE` mapping [astrbot/core/star/filter/platform_adapter_type.py:33-54]() facilitates conversion between string names and enum values.

**Dashboard Integration:**
The Dashboard utilizes the `platform_registry` to list available adapters. The frontend utilizes helper functions like `getPlatformDisplayName` and `getPlatformIcon` to render these adapters in the UI [dashboard/src/utils/platformUtils.js:10-118](). The `PlatformPage.vue` component in the dashboard displays the status and configuration of each platform adapter, including error counts and runtime status [astrbot/core/platform/platform.py:92-119]().

Sources: [astrbot/core/platform/register.py:11-64](), [astrbot/core/platform/platform_metadata.py:5-37](), [dashboard/src/utils/platformUtils.js:10-118](), [astrbot/core/star/filter/platform_adapter_type.py:9-54](), [astrbot/core/platform/platform.py:92-119]()

## Metrics and Statistics

The platform architecture integrates with the `Metric` system to track usage and health.

| Function | Logic |
|----------|-------|
| `send_by_session` | Increments `msg_event_tick` for the specific adapter via `Metric.upload`. [astrbot/core/platform/platform.py:143-145]() |
| `record_error` | Sets status to `ERROR` and logs the traceback. [astrbot/core/platform/platform.py:74-77]() |
| `get_stats` | Returns status, uptime, error counts, and last error traceback for the WebUI. [astrbot/core/platform/platform.py:92-119]() |

Sources: [astrbot/core/platform/platform.py:74-145]()

---

# Page: Connection Modes and Webhook System

# Connection Modes and Webhook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/dashscope/dashscope_agent_runner.py](astrbot/core/agent/runners/dashscope/dashscope_agent_runner.py)
- [astrbot/core/computer/booters/bay_manager.py](astrbot/core/computer/booters/bay_manager.py)
- [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py](astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py)
- [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py](astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py)
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py](astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py)
- [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py](astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py)
- [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py](astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py)
- [astrbot/core/platform/sources/wecom_ai_bot/wecomai_event.py](astrbot/core/platform/sources/wecom_ai_bot/wecomai_event.py)
- [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py](astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py)
- [astrbot/core/platform/sources/wecom_ai_bot/wecomai_queue_mgr.py](astrbot/core/platform/sources/wecom_ai_bot/wecomai_queue_mgr.py)
- [astrbot/core/platform/sources/wecom_ai_bot/wecomai_webhook.py](astrbot/core/platform/sources/wecom_ai_bot/wecomai_webhook.py)
- [tests/test_qqofficial_config_template.py](tests/test_qqofficial_config_template.py)
- [tests/test_qqofficial_group_message_create.py](tests/test_qqofficial_group_message_create.py)
- [tests/test_wecomai_long_connection.py](tests/test_wecomai_long_connection.py)

</details>



## Purpose and Scope

This document details the connection modes and webhook systems utilized by AstrBot platform adapters. It covers how adapters establish communication channels with external messaging services via WebSockets, dedicated HTTP webhooks, long connections (sockets), polling, and the unified webhook system architecture.

Sources: [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:163-179](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:69-125](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:73-100]()

## Connection Modes Overview

AstrBot platform adapters support multiple connection modes to receive events. The mode determines whether AstrBot acts as a server (waiting for callbacks) or a client (initiating a persistent connection).

### Supported Connection Modes

| Connection Mode | Description | Key Implementation Classes |
|:---|:---|:---|
| **WebSocket (Client)** | AstrBot connects to a remote server. | `ManagedBotWebSocket` [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:163](), `lark.ws.Client` [astrbot/core/platform/sources/lark/lark_adapter.py:74]() |
| **Webhook (Dedicated)** | A standalone HTTP server on a specific port. | `QQOfficialWebhook` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:73](), `WecomAIBotServer` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:145]() |
| **Webhook (Unified)** | Shared HTTP server with UUID-based routing via the dashboard. | `unified_webhook_mode` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109](), `log_webhook_info` [astrbot/core/utils/webhook_utils.py:13]() |
| **Long Connection (Socket)** | Platform-specific persistent socket protocols. | `lark.ws.Client` [astrbot/core/platform/sources/lark/lark_adapter.py:74](), `WecomAIBotLongConnectionClient` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:136]() |
| **Polling** | Periodically requesting updates from the platform API. | `TelegramPlatformAdapter` polling logic [astrbot/core/platform/sources/telegram/tg_adapter.py:95-118]() |

Sources: [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:163-179](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:136-150](), [astrbot/core/utils/webhook_utils.py:13]()

### Connection Mode Logic Flow

Title: Connection Mode Flow Diagram
```mermaid
graph TD
    subgraph "AstrBot_Core"
        PlatformManager["PlatformManager"] -->|"load_platform"| Platform["Platform"]
        PlatformManager -->|"event_queue"| EventQueue["asyncio.Queue"]
    end

    subgraph "Network_Receivers"
        subgraph "Client_Initiated"
            LarkClient["lark.ws.Client"] -->|"on_msg_event_recv"| LarkConv["LarkPlatformAdapter.convert_msg"]
            QQSocket["ManagedBotWebSocket"] -->|"on_message"| QQConv["QQOfficialPlatformAdapter._parse_from_qqofficial"]
            WecomAIConn["WecomAIBotLongConnectionClient"] -->|"message_handler"| WecomAIConv["WecomAIBotAdapter._process_long_connection_payload"]
        end

        subgraph "Server_Initiated"
            UnifiedEntry["Unified Webhook Entry"] -->|"dispatch"| PlatformService["PlatformService.handle_webhook_callback"]
            DedicatedServer["FastAPIWebhookServer"] -->|"handle_callback"| WebhookAdapter["WecomAIBotServer.handle_callback"]
        end
    end

    PlatformService -->|"dispatch"| WebhookAdapter
    WebhookAdapter -->|"parse"| AstrBotMessage["AstrBotMessage"]
    LarkConv -->|"parse"| AstrBotMessage
    QQConv -->|"parse"| AstrBotMessage
    WecomAIConv -->|"parse"| AstrBotMessage

    AstrBotMessage -->|"commit_event"| AstrMessageEvent["AstrMessageEvent"]
    AstrMessageEvent -->|"put_nowait"| EventQueue

    style PlatformManager stroke-width:2px
    style EventQueue stroke-width:2px
    style AstrBotMessage stroke-width:2px
```
Sources: [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:195-206](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:145-150](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:14-29]()

## Webhook System Architecture

The webhook system allows external platforms to push events to AstrBot. AstrBot utilizes a `FastAPIWebhookServer` [astrbot/core/platform/webhook_server.py:73]() abstraction layer to handle these requests.

### Dedicated Webhook Servers
Adapters can instantiate their own server using `FastAPIWebhookServer`.

*   **QQ Official Webhook:** `QQOfficialWebhook` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:73]() sets up a FastAPI server to listen for callbacks at `/astrbot-qo-webhook/callback` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:96-100]().
*   **WeCom AI Bot Webhook:** `WecomAIBotServer` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:145]() handles HTTP callbacks for WeCom AI Bot, processing messages via `_process_message` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:149-150]().
*   **Unified Mode Handling:** If `unified_webhook_mode` is enabled, the adapter logs the webhook UUID and waits for a shutdown event instead of starting a standalone server [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109]().

### Security and Verification
Platforms require specific handshake and signature verification:
*   **QQ Official Webhook:** Implements Ed25519 signature verification using `_verify_qq_webhook_signature` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:43-70](). Validation requests (opcode 13) are handled by `webhook_validation` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:146-160]().
*   **WeCom AI Bot:** Uses `WecomAIBotAPIClient` for message decryption and signature checking [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:144]().

Sources: [astrbot/core/platform/webhook_server.py:73](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:73-160](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:144-150](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:109]()

## Code Entity Mapping: Connection to Pipeline

This diagram bridges the "Network Space" (requests/frames) to the "Code Space" (adapters/events).

Title: Connection to Pipeline Entity Map
```mermaid
graph TD
    subgraph "Network_Input"
        WebhookRequest["FastAPI_Request"]
        TelegramPoll["Telegram_GetUpdates"]
        DingTalkWebSocket["DingTalk_WebSocket_Frame"]
        WecomAIWebSocket["WecomAI_WebSocket_Frame"]
    end

    subgraph "Adapter_Entity_Space"
        QQWebhookServer["QQOfficialWebhook"]
        WecomAIServer["WecomAIBotServer"]
        TelegramAdapter["TelegramPlatformAdapter"]
        WecomAILongConn["WecomAIBotLongConnectionClient"]
        AstrBotMessageObj["AstrBotMessage"]
    end

    subgraph "Event_Entity_Space"
        QQWebhookEvent["QQOfficialWebhookMessageEvent"]
        WecomAIEvent["WecomAIBotMessageEvent"]
        TelegramEvent["TelegramPlatformEvent"]
        EventQueue["asyncio.Queue"]
    end

    WebhookRequest -->|"handle_callback()"| QQWebhookServer
    WebhookRequest -->|"handle_callback()"| WecomAIServer
    TelegramPoll -->|"message_handler()"| TelegramAdapter
    WecomAIWebSocket -->|"message_handler()"| WecomAILongConn

    QQWebhookServer -->|"client._commit(abm)"| AstrBotMessageObj
    WecomAIServer -->|"_process_message()"| AstrBotMessageObj
    TelegramAdapter -->|"convert_message()"| AstrBotMessageObj
    WecomAILongConn -->|"message_handler()"| AstrBotMessageObj

    AstrBotMessageObj -->|"create_event()"| QQWebhookEvent
    AstrBotMessageObj -->|"create_event()"| WecomAIEvent
    AstrBotMessageObj -->|"create_event()"| TelegramEvent

    QQWebhookEvent -->|"commit_event()"| EventQueue
    WecomAIEvent -->|"commit_event()"| EventQueue
    TelegramEvent -->|"commit_event()"| EventQueue

    style AstrBotMessageObj stroke-width:2px
    style EventQueue stroke-width:2px
```
Sources: [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:169](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:92-94](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:149-150](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:29]()

## Specialized Implementation Details

### QQ Official Message Parsing
The QQ Official adapter uses a patched version of `botpy` to preserve raw fields needed for complex message structures:
*   **Patched Classes:** `PatchedMessage`, `PatchedGroupMessage`, `PatchedDirectMessage`, and `PatchedC2CMessage` include `raw_data`, `message_type`, and `msg_elements` [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:60-110]().
*   **Parser Registration:** `_ensure_group_message_create_parser` overrides default `ConnectionState` parsers to use these patched classes [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:125-163](). This function is called during `QQOfficialWebhookPlatformAdapter` initialization [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:124]() and within `QQOfficialWebhook._setup_connection` [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:125]().

### WeCom AI Bot Long Connection and Queue Management
The `WecomAIBotAdapter` supports a long connection mode using WebSockets, managed by `WecomAIBotLongConnectionClient` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:14]().
*   **Long Connection Client:** `WecomAIBotLongConnectionClient` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:14]() handles WebSocket connection, subscription (`aibot_subscribe` command) [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:91-98](), heartbeat loop [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:114-123](), and message handling [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:125-147](). It uses `aiohttp` for WebSocket communication [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:61]().
*   **Queue Manager:** `WecomAIQueueMgr` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_queue_mgr.py:14]() manages input (`queues`) and output (`back_queues`) queues for asynchronous message processing and streaming responses [astrbot/core/platform/sources/wecom_ai_bot/wecomai_queue_mgr.py:18-27]().
*   **Queue Listener:** `WecomAIQueueListener` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:46]() registers a callback to process messages from the queue, converting them into `AstrBotMessage` and committing them to the event bus [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:174-181]().
*   **Streaming Responses:** `WecomAIBotMessageEvent.send` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_event.py:150]() can send streaming responses via the long connection sender or a dedicated webhook client if configured [astrbot/core/platform/sources/wecom_ai_bot/wecomai_event.py:165-194]().

Sources: [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:60-163](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:124](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:125](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_long_connection.py:14-147](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_queue_mgr.py:14-27](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:46-181](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_event.py:150-194]()

---

# Page: Message Component Transformation

# Message Component Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/platform/__init__.py](astrbot/api/platform/__init__.py)
- [astrbot/core/message/components.py](astrbot/core/message/components.py)
- [astrbot/core/message/message_event_result.py](astrbot/core/message/message_event_result.py)
- [astrbot/core/pipeline/respond/stage.py](astrbot/core/pipeline/respond/stage.py)
- [astrbot/core/pipeline/result_decorate/stage.py](astrbot/core/pipeline/result_decorate/stage.py)
- [astrbot/core/platform/__init__.py](astrbot/core/platform/__init__.py)
- [astrbot/core/platform/astr_message_event.py](astrbot/core/platform/astr_message_event.py)
- [astrbot/core/platform/astrbot_message.py](astrbot/core/platform/astrbot_message.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py)
- [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py](astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py)
- [astrbot/core/platform/sources/telegram/tg_event.py](astrbot/core/platform/sources/telegram/tg_event.py)

</details>



This page documents how AstrBot transforms message components between platform-specific formats and the internal unified representation. This bidirectional conversion system enables AstrBot to work with multiple messaging platforms while maintaining a consistent internal API.

---

## Message Component Type System

AstrBot uses a unified component-based message representation defined in `BaseMessageComponent` and its subclasses. Each component type represents a distinct message element that can appear in a rich message chain.

### Component Type Enumeration

The `ComponentType` enum defines all supported component types:

Title: Component Type Hierarchy
```mermaid
graph TB
    ComponentType["ComponentType"]
    
    subgraph "Basic Components"
        Plain["Plain"]
        Image["Image"]
        Record["Record"]
        Video["Video"]
        File["File"]
    end
    
    subgraph "IM-Specific Components"
        Face["Face"]
        At["At"]
        Node["Node"]
        Nodes["Nodes"]
        Poke["Poke"]
        Reply["Reply"]
    end
    
    subgraph "Special Components"
        Share["Share"]
        Music["Music"]
        Json["Json"]
        Location["Location"]
        Contact["Contact"]
        RPS["RPS"]
        Dice["Dice"]
        Shake["Shake"]
        Forward["Forward"]
        Unknown["Unknown"]
    end
    
    ComponentType --> Plain
    ComponentType --> Image
    ComponentType --> Record
    ComponentType --> Video
    ComponentType --> File
    ComponentType --> Face
    ComponentType --> At
    ComponentType --> Node
    ComponentType --> Nodes
    ComponentType --> Poke
    ComponentType --> Reply
    ComponentType --> Share
    ComponentType --> Music
    ComponentType --> Json
    ComponentType --> Location
    ComponentType --> Contact
    ComponentType --> RPS
    ComponentType --> Dice
    ComponentType --> Shake
    ComponentType --> Forward
    ComponentType --> Unknown
```
Sources: [astrbot/core/message/components.py:46-71]()

### Component Class Hierarchy

All message components inherit from `BaseMessageComponent` [astrbot/core/message/components.py:73-73](). The system uses `pydantic` for data validation and serialization [astrbot/core/message/components.py:35-38]().

| Component Class | Type Field | Key Attributes | Platform Support |
|----------------|------------|----------------|------------------|
| `Plain` | `ComponentType.Plain` | `text: str` | Universal |
| `Image` | `ComponentType.Image` | `file: str`, `url: str` | Universal |
| `Record` | `ComponentType.Record` | `file: str`, `url: str`, `text: str` | Universal |
| `Video` | `ComponentType.Video` | `file: str`, `cover: str` | Universal |
| `File` | `ComponentType.File` | `name: str`, `file_: str`, `url: str` | Universal |
| `At` | `ComponentType.At` | `qq: int|str`, `name: str` | IM platforms |
| `Reply` | `ComponentType.Reply` | `id: str`, `sender_id: str` | Most platforms |
| `Node` | `ComponentType.Node` | `content: list`, `uin: str`, `name: str` | OneBot V11 / Satori |
| `Face` | `ComponentType.Face` | `id: int` | QQ platforms |
| `Poke` | `ComponentType.Poke` | `id: str` | QQ platforms |
| `Json` | `ComponentType.Json` | `data: str` | Some platforms |
| `Share` | `ComponentType.Share` | `url: str`, `title: str` | Some platforms |
| `Music` | `ComponentType.Music` | `url: str`, `audio: str`, `title: str` | Some platforms |
| `Location` | `ComponentType.Location` | `lat: float`, `lon: float` | Some platforms |
| `Contact` | `ComponentType.Contact` | `_type: str`, `id: str` | Some platforms |
| `Forward` | `ComponentType.Forward` | `id: str` | Some platforms |

Sources: [astrbot/core/message/components.py:113-126](), [astrbot/core/message/components.py:127-133](), [astrbot/core/message/components.py:135-215](), [astrbot/core/message/components.py:59-60]()

---

## Inbound Transformation: Platform to Internal Format

Each platform adapter implements conversion logic that transforms platform-specific events into `AstrBotMessage` objects containing a unified `MessageChain`.

### Conversion Flow

Title: Inbound Message Transformation Flow
```mermaid
sequenceDiagram
    participant PlatformAPI as "PlatformAPI"
    participant AiocqhttpAdapter as "AiocqhttpAdapter"
    participant convert_message as "convert_message()"
    participant AstrBotMessage as "AstrBotMessage"
    
    PlatformAPI->>AiocqhttpAdapter: "Raw Event"
    AiocqhttpAdapter->>convert_message: "convert_message(event)"
    
    convert_message->>convert_message: "Extract Metadata"
    
    alt post_type == message
        convert_message->>convert_message: "_convert_handle_message_event()"
    else post_type == notice
        convert_message->>convert_message: "_convert_handle_notice_event()"
    else post_type == request
        convert_message->>convert_message: "_convert_handle_request_event()"
    end
    
    loop For each raw segment
        convert_message->>convert_message: "Map to Component"
    end
    
    convert_message->>AstrBotMessage: "Populate .message list"
    AstrBotMessage-->>AiocqhttpAdapter: "Return AstrBotMessage"
    AiocqhttpAdapter->>AiocqhttpAdapter: "handle_msg(abm)"
```
Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:128-141](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:198-207](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:143-166]()

### Platform-Specific Inbound Logic

#### OneBot V11 (aiocqhttp)
The `AiocqhttpAdapter` splits processing based on `post_type`: `message`, `notice`, or `request` [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:131-139]().
- **Notice Events**: Specifically handles "poke" events by appending a `Poke` component [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:192-194]().
- **Message Events**: Converts OneBot segments like `text`, `image`, `face`, `at`, and `reply` into internal components via `_convert_handle_message_event` [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:203-207]().
- **Request Events**: Handles various request types (e.g., friend requests, group invitations) by creating an `AstrBotMessage` with `MessageType.OTHER_MESSAGE`, `MessageType.GROUP_MESSAGE`, or `MessageType.FRIEND_MESSAGE` [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:143-166]().

#### Telegram
The `TelegramPlatformEvent` handles message splitting for long texts to adhere to Telegram's `MAX_MESSAGE_LENGTH` (4096 characters) [astrbot/core/platform/sources/telegram/tg_event.py:40-40](). It uses `SPLIT_PATTERNS` (paragraph, line, sentence, word) to find natural break points [astrbot/core/platform/sources/telegram/tg_event.py:42-46]().
- **Chat Actions**: Determines the appropriate `ChatAction` (e.g., `UPLOAD_VOICE`, `UPLOAD_VIDEO`, `TYPING`) based on the message chain content to provide better user feedback [astrbot/core/platform/sources/telegram/tg_event.py:63-70](), [astrbot/core/platform/sources/telegram/tg_event.py:150-155]().

Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:131-207](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:143-166](), [astrbot/core/platform/sources/telegram/tg_event.py:40-46](), [astrbot/core/platform/sources/telegram/tg_event.py:63-70](), [astrbot/core/platform/sources/telegram/tg_event.py:150-155]()

---

## Outbound Transformation: Internal to Platform Format

When sending messages, components are transformed from the internal `MessageChain` format to platform-specific representations.

### Transformation Architecture

Title: Outbound Component Serialization
```mermaid
graph TD
    RespondStage["RespondStage"] --> ValidateChain["_is_empty_message_chain()"]
    ValidateChain --> ExtractSpecialComps["_extract_comp()"]
    ExtractSpecialComps --> PlatformAdapterSend["Platform.send_by_session()"]
    
    PlatformAdapterSend --> PlatformMessageEventSend["AiocqhttpMessageEvent.send()"]
    
    subgraph "Platform-Specific Serialization"
        PlatformMessageEventSend --> ConvertToPlatformFormat["_parse_onebot_json()"]
        ConvertToPlatformFormat --> ComponentToDict["_from_segment_to_dict()"]
        ComponentToDict --> MediaResolution["BaseMessageComponent.to_dict()"]
    end
    
    ConvertToPlatformFormat --> DispatchToPlatformAPI["bot.send_group_msg()"]
```
Sources: [astrbot/core/pipeline/respond/stage.py:109-128](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:35-67](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:126-153](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_platform_adapter.py:109-126](), [astrbot/core/platform/sources/telegram/tg_event.py:109-131]()

### Serialization Implementation

Components implement methods for conversion:
- `toDict()`: Returns a dictionary compatible with the OneBot V11 segment format [astrbot/core/message/components.py:98-106]().
- `to_dict()`: An asynchronous version that defaults to `toDict()` or handles complex logic, especially for media components requiring I/O [astrbot/core/message/components.py:108-110]().

#### OneBot V11 Serialization
The `AiocqhttpMessageEvent` handles the conversion of `Image` and `Record` components by converting them to base64 strings via `convert_to_base64()` [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:35-45](). `File` components are handled by ensuring their `file` attribute is a standard `file:` URI if it's an absolute path [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:46-62]().

#### Telegram Serialization
The `TelegramPlatformEvent` uses `_send_text_chunks` to split messages exceeding Telegram's length limit and `telegramify_markdown.markdownify` to convert internal markdown to Telegram's MarkdownV2 format [astrbot/core/platform/sources/telegram/tg_event.py:109-131](). It also provides `_send_media_with_action` to display appropriate chat actions (e.g., "uploading photo") while sending media [astrbot/core/platform/sources/telegram/tg_event.py:157-181](), and `_send_voice_with_fallback` to handle cases where voice messages are forbidden by user privacy settings, falling back to sending as a document [astrbot/core/platform/sources/telegram/tg_event.py:183-208]().

Sources: [astrbot/core/message/components.py:98-110](), [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:35-62](), [astrbot/core/platform/sources/telegram/tg_event.py:109-131](), [astrbot/core/platform/sources/telegram/tg_event.py:157-181](), [astrbot/core/platform/sources/telegram/tg_event.py:183-208]()

---

## File and Media Transformations

### File Reference Formats
AstrBot supports several formats for file/media references:
1. Local path: `/tmp/image.png`
2. File URI: `file:///tmp/image.png`
3. HTTP(S) URL: `https://example.com/image.png`
4. `base64://` payload: `base64://iVBORw0KGgo...`
5. Data URI: `data:image/png;base64,iVBORw0KGgo...`
6. Legacy bare base64: `iVBORw0KGgo...`

### Resolution Logic
Components provide helper methods to resolve these references:
- **`_resolve_file_source()`**: Selects available file source from `file`, `url`, or `path` fields, prioritizing existing files or URIs [astrbot/core/message/components.py:176-215]().
- **`convert_to_file_path()`**: Downloads remote files or decodes base64 data to a local temporary path, returning the path as a string [astrbot/core/message/components.py:217-234]().
- **`convert_to_base64()`**: Reads local files or downloads remote ones to return a raw base64 string [astrbot/core/message/components.py:244-266]().

The `MediaResolver` utility class provides centralized logic for materializing these references [astrbot/core/message/components.py:43-43]().

Sources: [astrbot/core/message/components.py:43-43](), [astrbot/core/message/components.py:176-266]()

---

## Component Validation

The `RespondStage` uses a `_component_validators` mapping to ensure only valid, non-empty components are sent to platforms [astrbot/core/pipeline/respond/stage.py:21-50]().

| Component | Validation Logic |
|-----------|------------------|
| `Plain`   | `bool(comp.text and comp.text.strip())` |
| `Image`   | `bool(comp.file)` |
| `Record`  | `bool(comp.file)` |
| `Video`   | `bool(comp.file)` |
| `At`      | `bool(comp.qq) or bool(comp.name)` |
| `Reply`   | `bool(comp.id) and comp.sender_id is not None` |
| `File`    | `bool(comp.file_ or comp.url)` |
| `Json`    | `bool(comp.data)` |
| `Forward` | `bool(comp.id)` |
| `Node`    | `bool(comp.content)` |
| `Nodes`   | `bool(comp.nodes)` |
| `Face`    | `comp.id is not None` |
| `Poke`    | `comp.target_id() is not None` |
| `Share`   | `bool(comp.url) or bool(comp.title)` |
| `Music`   | `((comp.id and comp._type and comp._type != "custom") or (comp._type == "custom" and comp.url and comp.audio and comp.title))` |
| `Location`| `bool(comp.lat is not None and comp.lon is not None)` |
| `Contact` | `bool(comp._type and comp.id)` |
| `Shake`   | `True` |
| `Dice`    | `True` |
| `RPS`     | `True` |
| `Unknown` | `bool(comp.text and comp.text.strip())` |

Sources: [astrbot/core/pipeline/respond/stage.py:21-50]()

---

## Platform-Specific Constraints

### OneBot V11 (aiocqhttp) Constraints
- **Message Merging**: Forwarded messages (`Node`, `Nodes`) and `File` components cannot be mixed with other message segments and are dispatched individually [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:144-147]().
- **At Formatting**: A space is automatically inserted after `At` components to prevent text adhesion in certain clients [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:74-78]().

### Telegram Constraints
- **Message Length**: Messages are split into chunks if they exceed `MAX_MESSAGE_LENGTH` (4096 characters) [astrbot/core/platform/sources/telegram/tg_event.py:40-40](), [astrbot/core/platform/sources/telegram/tg_event.py:109-116]().
- **Markdown Formatting**: Text is converted to MarkdownV2 format using `telegramify_markdown` [astrbot/core/platform/sources/telegram/tg_event.py:118-121]().
- **Voice Message Fallback**: If sending a voice message fails due to user privacy settings, it falls back to sending as a document [astrbot/core/platform/sources/telegram/tg_event.py:183-208]().

### Result Decoration Stage
Before sending, the `ResultDecorateStage` may transform message components based on configuration:
- **T2I (Text-to-Image)**: Converts long text into an `Image` component if it exceeds `t2i_word_threshold` [astrbot/core/pipeline/result_decorate/stage.py:32-37]().
- **TTS (Text-to-Speech)**: Converts `Plain` text into a `Record` component based on `tts_trigger_probability` [astrbot/core/pipeline/result_decorate/stage.py:46-56]().
- **Segmented Reply**: Splits long text messages into multiple smaller messages based on `words_count_threshold` and `split_mode` [astrbot/core/pipeline/result_decorate/stage.py:59-86]().
- **Content Safety Check**: If `content_safe_check_reply` is enabled, the stage performs a content safety check on the response text before sending [astrbot/core/pipeline/result_decorate/stage.py:140-157]().

Sources: [astrbot/core/platform/sources/aiocqhttp/aiocqhttp_message_event.py:74-147](), [astrbot/core/platform/sources/telegram/tg_event.py:40-46](), [astrbot/core/platform/sources/telegram/tg_event.py:109-131](), [astrbot/core/platform/sources/telegram/tg_event.py:183-208](), [astrbot/core/pipeline/result_decorate/stage.py:32-86](), [astrbot/core/pipeline/result_decorate/stage.py:140-157]()

---

# Page: Platform-Specific Implementations

# Platform-Specific Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/db/migration/sqlite_v3.py](astrbot/core/db/migration/sqlite_v3.py)
- [astrbot/core/pipeline/context.py](astrbot/core/pipeline/context.py)
- [astrbot/core/pipeline/waking_check/umo_auto_name.py](astrbot/core/pipeline/waking_check/umo_auto_name.py)
- [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py](astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py)
- [astrbot/core/platform/sources/dingtalk/dingtalk_event.py](astrbot/core/platform/sources/dingtalk/dingtalk_event.py)
- [astrbot/core/platform/sources/discord/client.py](astrbot/core/platform/sources/discord/client.py)
- [astrbot/core/platform/sources/discord/components.py](astrbot/core/platform/sources/discord/components.py)
- [astrbot/core/platform/sources/discord/discord_platform_adapter.py](astrbot/core/platform/sources/discord/discord_platform_adapter.py)
- [astrbot/core/platform/sources/discord/discord_platform_event.py](astrbot/core/platform/sources/discord/discord_platform_event.py)
- [astrbot/core/platform/sources/lark/lark_adapter.py](astrbot/core/platform/sources/lark/lark_adapter.py)
- [astrbot/core/platform/sources/lark/lark_event.py](astrbot/core/platform/sources/lark/lark_event.py)
- [astrbot/core/platform/sources/line/line_adapter.py](astrbot/core/platform/sources/line/line_adapter.py)
- [astrbot/core/platform/sources/misskey/misskey_adapter.py](astrbot/core/platform/sources/misskey/misskey_adapter.py)
- [astrbot/core/platform/sources/misskey/misskey_api.py](astrbot/core/platform/sources/misskey/misskey_api.py)
- [astrbot/core/platform/sources/misskey/misskey_event.py](astrbot/core/platform/sources/misskey/misskey_event.py)
- [astrbot/core/platform/sources/misskey/misskey_utils.py](astrbot/core/platform/sources/misskey/misskey_utils.py)
- [astrbot/core/platform/sources/slack/slack_adapter.py](astrbot/core/platform/sources/slack/slack_adapter.py)
- [astrbot/core/platform/sources/slack/slack_event.py](astrbot/core/platform/sources/slack/slack_event.py)
- [astrbot/core/platform/sources/telegram/tg_adapter.py](astrbot/core/platform/sources/telegram/tg_adapter.py)
- [astrbot/core/platform/sources/wecom/wecom_adapter.py](astrbot/core/platform/sources/wecom/wecom_adapter.py)
- [astrbot/core/platform/sources/wecom/wecom_event.py](astrbot/core/platform/sources/wecom/wecom_event.py)
- [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py](astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py)
- [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_event.py](astrbot/core/platform/sources/weixin_official_account/weixin_offacc_event.py)
- [astrbot/core/umo_alias.py](astrbot/core/umo_alias.py)
- [dashboard/src/assets/images/platform_logos/misskey.png](dashboard/src/assets/images/platform_logos/misskey.png)
- [docs/en/dev/star/guides/plugin-config.md](docs/en/dev/star/guides/plugin-config.md)
- [docs/zh/dev/star/guides/plugin-config.md](docs/zh/dev/star/guides/plugin-config.md)
- [tests/fixtures/helpers.py](tests/fixtures/helpers.py)
- [tests/fixtures/mocks/telegram.py](tests/fixtures/mocks/telegram.py)
- [tests/test_command_filter.py](tests/test_command_filter.py)
- [tests/test_dingtalk_adapter.py](tests/test_dingtalk_adapter.py)
- [tests/test_discord_adapter.py](tests/test_discord_adapter.py)
- [tests/test_lark_private_chat_fallback.py](tests/test_lark_private_chat_fallback.py)
- [tests/test_lark_sender_name.py](tests/test_lark_sender_name.py)
- [tests/test_telegram_adapter.py](tests/test_telegram_adapter.py)
- [tests/test_umo_alias.py](tests/test_umo_alias.py)

</details>



This page documents the concrete platform adapter implementations for individual messaging services. Each adapter implements the `Platform` base class and handles platform-specific message formats, authentication, and API communication.

For the general platform adapter architecture and lifecycle management, see [Platform Adapter Architecture (4.1)](). For message format conversion patterns, see [Message Component Transformation (4.3)](). For media processing utilities used across adapters, see [Media Handling and File Service (4.5)]().

---

## Supported Platform Implementations

AstrBot includes adapters for the following messaging platforms:

| Platform | Adapter Class | Registration ID | Connection Mode | Streaming Support | File Path |
|----------|---------------|-----------------|-----------------|-------------------|-----------|
| Telegram | `TelegramPlatformAdapter` | `telegram` | Polling | Yes | [astrbot/core/platform/sources/telegram/tg_adapter.py:46-47]() |
| Discord | `DiscordPlatformAdapter` | `discord` | WebSocket | No | [astrbot/core/platform/sources/discord/discord_platform_adapter.py:38-41]() |
| WeChat Enterprise (WeCom) | `WecomPlatformAdapter` | `wecom` | Webhook | No | [astrbot/core/platform/sources/wecom/wecom_adapter.py:170-171]() |
| DingTalk | `DingtalkPlatformAdapter` | `dingtalk` | WebSocket (Stream) | Yes | [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:64-67]() |
| Lark (Feishu) | `LarkPlatformAdapter` | `lark` | Socket/Webhook | Yes | [astrbot/core/platform/sources/lark/lark_adapter.py:45-48]() |
| Weixin Official Account | `WeixinOfficialAccountAdapter` | `weixin_official_account` | Webhook | No (Passive) | [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py:220]() |
| QQ Official (WebSocket) | `QQOfficialPlatformAdapter` | `qqofficial` | WebSocket | Yes | [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:181]() |
| QQ Official (Webhook) | `QQOfficialWebhookPlatformAdapter` | `qq_official_webhook` | Webhook | Yes | [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_adapter.py:97-98]() |
| Misskey | `MisskeyPlatformAdapter` | `misskey` | Streaming/REST | No | [astrbot/core/platform/sources/misskey/misskey_adapter.py:35]() |
| Weixin OC (QR Code) | `WeixinOCAdapter` | `weixin_oc` | QR Polling | No | [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:98-103]() |
| WeCom AI Bot | `WecomAIAdapter` | `wecom_ai_bot` | Long Connection | No | [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:28]() |
| Satori | `SatoriPlatformAdapter` | `satori` | WebSocket | Yes | [astrbot/core/platform/sources/satori/satori_adapter.py:29-30]() |
| KOOK | `KookPlatformAdapter` | `kook` | WebSocket | No | [astrbot/core/platform/sources/kook/kook_adapter.py:34-35]() |
| LINE | `LinePlatformAdapter` | `line` | Webhook | No | [astrbot/core/platform/sources/line/line_adapter.py:29-30]() |
| Mattermost | `MattermostPlatformAdapter` | `mattermost` | WebSocket | No | [astrbot/core/platform/sources/mattermost/mattermost_adapter.py:29-30]() |
| Slack | `SlackPlatformAdapter` | `slack` | Socket Mode | No | [astrbot/core/platform/sources/slack/slack_adapter.py:29-30]() |

Sources: [astrbot/core/platform/sources/telegram/tg_adapter.py:45-47](), [astrbot/core/platform/sources/discord/discord_platform_adapter.py:38-41](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:170-171](), [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:64-67](), [astrbot/core/platform/sources/lark/lark_adapter.py:45-48](), [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py:220](), [astrbot/core/platform/sources/satori/satori_adapter.py:29-30](), [astrbot/core/platform/sources/kook/kook_adapter.py:34-35](), [astrbot/core/platform/sources/line/line_adapter.py:29-30](), [astrbot/core/platform/sources/mattermost/mattermost_adapter.py:29-30](), [astrbot/core/platform/sources/slack/slack_adapter.py:29-30]()

---

## Adapter Class Hierarchy

### Platform Adapter Class Hierarchy Diagram
```mermaid
graph TB
    subgraph "Base Layer"
        Platform["Platform"]
    end
    
    subgraph "QQ & WeChat Ecosystem"
        WecomAdapter["WecomPlatformAdapter"]
        WxOffAccAdapter["WeixinOfficialAccountAdapter"]
        QQWebhookAdapter["QQOfficialWebhookPlatformAdapter"]
        QQWSAdapter["QQOfficialPlatformAdapter"]
        WeixinOCAdapter["WeixinOCAdapter"]
        WecomAIAdapter["WecomAIAdapter"]
    end
    
    subgraph "International & Social Platforms"
        TelegramAdapter["TelegramPlatformAdapter"]
        DiscordAdapter["DiscordPlatformAdapter"]
        MisskeyAdapter["MisskeyPlatformAdapter"]
        KookAdapter["KookPlatformAdapter"]
        LineAdapter["LinePlatformAdapter"]
    end
    
    subgraph "Enterprise & Productivity"
        DingtalkAdapter["DingtalkPlatformAdapter"]
        LarkAdapter["LarkPlatformAdapter"]
        MattermostAdapter["MattermostPlatformAdapter"]
        SlackAdapter["SlackPlatformAdapter"]
    end

    subgraph "Universal Protocol"
        SatoriAdapter["SatoriPlatformAdapter"]
    end
    
    Platform --> DiscordAdapter
    Platform --> DingtalkAdapter
    Platform --> WecomAdapter
    Platform --> TelegramAdapter
    Platform --> LarkAdapter
    Platform --> WxOffAccAdapter
    Platform --> QQWebhookAdapter
    Platform --> QQWSAdapter
    Platform --> MisskeyAdapter
    Platform --> WeixinOCAdapter
    Platform --> WecomAIAdapter
    Platform --> SatoriAdapter
    Platform --> KookAdapter
    Platform --> LineAdapter
    Platform --> MattermostAdapter
    Platform --> SlackAdapter
    
    LarkAdapter -.-> LarkMessageEvent["LarkMessageEvent"]
    DingtalkAdapter -.-> DingtalkMessageEvent["DingtalkMessageEvent"]
    DiscordAdapter -.-> DiscordPlatformEvent["DiscordPlatformEvent"]
    TelegramAdapter -.-> TelegramPlatformEvent["TelegramPlatformEvent"]
    WeixinOCAdapter -.-> WeixinOCMessageEvent["WeixinOCMessageEvent"]
    SatoriAdapter -.-> SatoriEvent["SatoriEvent"]
    KookAdapter -.-> KookEvent["KookEvent"]
    MattermostAdapter -.-> MattermostEvent["MattermostEvent"]
    SlackAdapter -.-> SlackEvent["SlackEvent"]
    MisskeyAdapter -.-> MisskeyEvent["MisskeyEvent"]
    WxOffAccAdapter -.-> WeixinOffAccEvent["WeixinOffAccEvent"]
    WecomAdapter -.-> WecomPlatformEvent["WecomPlatformEvent"]
```
Sources: [astrbot/core/platform/sources/telegram/tg_adapter.py:46-47](), [astrbot/core/platform/sources/discord/discord_platform_adapter.py:38-41](), [astrbot/core/platform/sources/wecom/wecom_adapter.py:170-171](), [astrbot/core/platform/sources/lark/lark_adapter.py:45-48](), [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:64-67]()

---

## Telegram Implementation

### Architecture

The Telegram adapter utilizes the `python-telegram-bot` (PTB) library and supports polling for message retrieval.

### Telegram Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Telegram User"]
        Bot["Telegram Bot"]
    end

    subgraph "Code Entity Space"
        Adapter["TelegramPlatformAdapter"]
        App["ApplicationBuilder"]
        Event["TelegramPlatformEvent"]
        MsgHandler["TelegramPlatformAdapter.message_handler"]
    end

    subgraph "External API"
        TGAPI["Telegram Bot API"]
    end

    User -->|"Sends Message"| TGAPI
    TGAPI -->|"Polling/Update"| App
    App -->|"triggers callback"| MsgHandler
    MsgHandler -->|"invokes"| Adapter
    Adapter -->|"creates"| Event
    Event -->|"send"| TGAPI
```
Sources: [astrbot/core/platform/sources/telegram/tg_adapter.py:46-139](), [astrbot/core/platform/sources/telegram/tg_event.py:1-125]()

**Implementation Details:**

1. **Polling Management**: Implements a robust polling loop with configurable restart delays and a recovery threshold [astrbot/core/platform/sources/telegram/tg_adapter.py:93-119](). It uses `_recreate_application` to rebuild the HTTP client upon repeated network failures [astrbot/core/platform/sources/telegram/tg_adapter.py:185-195]().
2. **Command Registration**: Automatically registers bot commands based on active plugin handlers, controlled by `telegram_command_register` [astrbot/core/platform/sources/telegram/tg_adapter.py:76-80]().
3. **Media Group Handling**: Includes a debounce mechanism (`media_group_cache`) to group multiple media items sent in a single Telegram "album" into one internal event [astrbot/core/platform/sources/telegram/tg_adapter.py:126-135]().

Sources: [astrbot/core/platform/sources/telegram/tg_adapter.py:46-195]()

---

## QQ Official Implementation

AstrBot provides two adapters for QQ Official Bot API: `QQOfficialPlatformAdapter` (WebSocket) and `QQOfficialWebhookPlatformAdapter`.

**Implementation Details:**

1. **WebSocket Mode**: Uses `botpy` and `ManagedBotWebSocket` to maintain a connection to QQ's gateway [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:163-181]().
2. **Webhook Validation**: The `QQOfficialWebhook` server implements signature validation required by QQ for message delivery.
3. **Message Patching**: Patches `botpy` message classes (`PatchedMessage`, `PatchedGroupMessage`, etc.) to retain raw QQ payload fields like `msg_elements` [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:58-108]().
4. **Chunked File Uploads**: Implements chunked file uploads via `QQOfficialChunkedUploader` for files exceeding standard API limits [astrbot/core/platform/sources/qqofficial/qqofficial_chunked_upload.py:1-100]().
5. **API Retry Logic**: Uses `_qqofficial_retry` decorator for transient API errors (HTTP 500/504) [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:41-79]().

Sources: [astrbot/core/platform/sources/qqofficial/qqofficial_platform_adapter.py:58-181](), [astrbot/core/platform/sources/qqofficial_webhook/qo_webhook_server.py:73-215](), [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:41-79]()

---

## Discord Implementation

### Architecture

The Discord adapter is based on `pycord` and uses WebSocket for real-time communication via a custom `DiscordBotClient`.

### Discord Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        DiscordUser["Discord User"]
    end

    subgraph "Code Entity Space"
        Adapter["DiscordPlatformAdapter"]
        Client["DiscordBotClient"]
        Event["DiscordPlatformEvent"]
        MsgRecv["DiscordBotClient.on_message_received"]
    end

    subgraph "External API"
        DiscordAPI["Discord Gateway"]
    end

    DiscordUser -->|"Sends Message"| DiscordAPI
    DiscordAPI -->|"on_message"| Client
    Client -->|"calls"| MsgRecv
    MsgRecv -->|"processes"| Adapter
    Adapter -->|"handle_msg"| Event
    Event -->|"send"| DiscordAPI
```
Sources: [astrbot/core/platform/sources/discord/discord_platform_adapter.py:41-185](), [astrbot/core/platform/sources/discord/client.py:28]()

**Implementation Details:**

1. **Client Initialization**: Initializes `DiscordBotClient` with a token and optional proxy configuration [astrbot/core/platform/sources/discord/discord_platform_adapter.py:135-144]().
2. **Command Registration**: Collects commands from the `star_handlers_registry` and registers them as Discord slash commands [astrbot/core/platform/sources/discord/discord_platform_adapter.py:147-150]().
3. **Message Type Detection**: Detects message types (Group vs. Friend) based on the channel object via `_get_message_type` [astrbot/core/platform/sources/discord/discord_platform_adapter.py:178-184]().

Sources: [astrbot/core/platform/sources/discord/discord_platform_adapter.py:41-185]()

---

## DingTalk Implementation

The `DingtalkPlatformAdapter` uses the `dingtalk-stream` library to communicate via a WebSocket-based stream mode.

**Implementation Details:**

1. **Stream Mode**: Uses `DingTalkStreamClient` with credentials to establish a long connection [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:92-99]().
2. **Message Conversion**: Maps DingTalk's `ChatbotMessage` to `AstrBotMessage`, handling group vs. private message types [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:164-194]().
3. **Streaming Support**: Implements a buffered fallback in `DingtalkMessageEvent.send_streaming` where chunks are collected and sent as a single message once complete [astrbot/core/platform/sources/dingtalk/dingtalk_event.py:31-43]().
4. **Reconnect Logic**: Improved reconnect delay calculation (`_dingtalk_reconnect_delay`) to prevent rapid reconnection attempts during network instability [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:44-50]().

Sources: [astrbot/core/platform/sources/dingtalk/dingtalk_adapter.py:44-194](), [astrbot/core/platform/sources/dingtalk/dingtalk_event.py:31-43]()

---

## Enterprise Platform Details (Lark & WeCom)

### Lark (Feishu)
1. **Connection Modes**: Supports both `socket` (WebSocket) and `webhook` modes [astrbot/core/platform/sources/lark/lark_adapter.py:63-64]().
2. **Rich Message Support**: Converts `MessageChain` to Lark's internal format via `_convert_to_lark`.
3. **Media Uploads**: Implements `_download_message_resource` to handle multipart uploads and retrievals for images, audio, and video.
4. **Message String Building**: `_build_message_str_from_components` constructs a normalized text representation of message components, handling mentions and media placeholders [astrbot/core/platform/sources/lark/lark_adapter.py:138-191]().

Sources: [astrbot/core/platform/sources/lark/lark_adapter.py:45-195](), [astrbot/core/platform/sources/lark/lark_event.py:1-125]()

### WeCom (Enterprise WeChat)
1. **KF API Integration**: Supports WeChat Customer Service (KF) mode via `WeChatKF` and `WeChatKFMessage` [astrbot/core/platform/sources/wecom/wecom_adapter.py:41-42]() [astrbot/core/platform/sources/wecom/wecom_event.py:85-90]().
2. **Message Splitting**: Splits long text messages (over 2048 characters) into multiple segments in `WecomPlatformEvent.split_plain` [astrbot/core/platform/sources/wecom/wecom_event.py:36-80]().
3. **Media Normalization**: Automatically converts audio recordings to `.amr` format using `convert_audio_to_amr` [astrbot/core/platform/sources/wecom/wecom_event.py:131-152]().
4. **Filename Extraction**: `_extract_wecom_media_filename` parses `Content-Disposition` headers to correctly extract filenames from media uploads [astrbot/core/platform/sources/wecom/wecom_adapter.py:50-69]().

Sources: [astrbot/core/platform/sources/wecom/wecom_adapter.py:50-69](), [astrbot/core/platform/sources/wecom/wecom_event.py:36-152]()

---

## Weixin OC (QR-code-based) Implementation

The `WeixinOCAdapter` integrates personal WeChat accounts using a QR-code polling mechanism.

### Weixin OC State Management Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        Adapter["WeixinOCAdapter"]
        Client["WeixinOCClient"]
        LoginSession["OpenClawLoginSession"]
        Event["WeixinOCMessageEvent"]
    end

    subgraph "State Management"
        TypingState["TypingSessionState"]
        MsgCache["WeixinOCRecentMessage"]
    end

    Adapter -->|"manages"| LoginSession
    Adapter -->|"polls"| Client
    Client -->|"receives"| Event
    Adapter -->|"tracks"| TypingState
    Adapter -->|"caches"| MsgCache
```
Sources: [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:46-192]()

**Implementation Details:**

1. **Session Management**: Uses `OpenClawLoginSession` to track QR code status, account IDs, and authentication tokens [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:46-57]().
2. **Typing Indicator**: Implements `TypingSessionState` to manage the "User is typing..." status, including keepalive tasks and ticket refreshing [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:60-67]().
3. **Message Caching**: Maintains a recent message cache (`WeixinOCRecentMessage`) to handle message deduplication and context matching for replies [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:71-86]().

Sources: [astrbot/core/platform/sources/weixin_oc/weixin_oc_adapter.py:46-192]()

---

## Additional Platform Adapters

- **Satori**: Integrates via `SatoriPlatformAdapter` using WebSocket and translating protocol elements to internal structures [astrbot/core/platform/sources/satori/satori_adapter.py:29-30]()
- **KOOK**: Uses `KookPlatformAdapter` and `KookClient` for gateway connections and KMarkdown transformation [astrbot/core/platform/sources/kook/kook_adapter.py:34-35]()
- **LINE**: Implements webhooks via `LinePlatformAdapter` with signature verification and reply token handling [astrbot/core/platform/sources/line/line_adapter.py:29-30]()
- **Mattermost**: Connects via WebSocket using `MattermostPlatformAdapter` and `MattermostClient` [astrbot/core/platform/sources/mattermost/mattermost_adapter.py:29-30]()
- **Slack**: Uses Socket Mode via `SlackPlatformAdapter` and `slack_sdk` [astrbot/core/platform/sources/slack/slack_adapter.py:29-30]()
- **Misskey**: Integrates via streaming API in `MisskeyPlatformAdapter` handling MFM syntax [astrbot/core/platform/sources/misskey/misskey_adapter.py:34-35]()
- **Weixin Official Account**: Uses webhook and passive reply mechanism via `WeixinOfficialAccountAdapter` [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py:220]()
- **WeCom AI Bot**: Uses long connection mode via `WecomAIAdapter` [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:28]()

Sources: [astrbot/core/platform/sources/satori/satori_adapter.py:29-30](), [astrbot/core/platform/sources/kook/kook_adapter.py:34-35](), [astrbot/core/platform/sources/line/line_adapter.py:29-30](), [astrbot/core/platform/sources/mattermost/mattermost_adapter.py:29-30](), [astrbot/core/platform/sources/slack/slack_adapter.py:29-30](), [astrbot/core/platform/sources/misskey/misskey_adapter.py:34-35](), [astrbot/core/platform/sources/weixin_official_account/weixin_offacc_adapter.py:220](), [astrbot/core/platform/sources/wecom_ai_bot/wecomai_adapter.py:28]()

---

# Page: Media Handling and File Service

# Media Handling and File Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/sources/edge_tts_source.py](astrbot/core/provider/sources/edge_tts_source.py)
- [astrbot/core/provider/sources/sensevoice_selfhosted_source.py](astrbot/core/provider/sources/sensevoice_selfhosted_source.py)
- [astrbot/core/provider/sources/whisper_api_source.py](astrbot/core/provider/sources/whisper_api_source.py)
- [astrbot/core/provider/sources/whisper_selfhosted_source.py](astrbot/core/provider/sources/whisper_selfhosted_source.py)
- [astrbot/core/utils/media_utils.py](astrbot/core/utils/media_utils.py)
- [astrbot/core/utils/tencent_record_helper.py](astrbot/core/utils/tencent_record_helper.py)
- [astrbot/core/workspace.py](astrbot/core/workspace.py)
- [astrbot/dashboard/api/bots.py](astrbot/dashboard/api/bots.py)
- [astrbot/dashboard/api/chat_projects.py](astrbot/dashboard/api/chat_projects.py)
- [astrbot/dashboard/api/files.py](astrbot/dashboard/api/files.py)
- [astrbot/dashboard/services/chatui_project_service.py](astrbot/dashboard/services/chatui_project_service.py)
- [dashboard/src/components/chat/WorkspaceFilesPanel.vue](dashboard/src/components/chat/WorkspaceFilesPanel.vue)
- [dashboard/src/stores/chatHeader.ts](dashboard/src/stores/chatHeader.ts)
- [tests/test_media_utils.py](tests/test_media_utils.py)
- [tests/test_whisper_api_source.py](tests/test_whisper_api_source.py)
- [tests/unit/test_chatui_project_service.py](tests/unit/test_chatui_project_service.py)

</details>



This document describes AstrBot's media handling system, which manages files, images, audio, and video across different messaging platforms, AI providers, the dashboard, and workspace environments. The system provides unified abstractions for media conversion, temporary file storage, format normalization, workspace project file browsing, and secure file token management.

---

## 1. System Architecture Overview

The media handling architecture bridges the gap between raw platform-specific media formats and the internal `BaseMessageComponent` abstraction (`Image`, `Record`, `Video`, `File`). It utilizes a layered approach where platform adapters ingest raw payloads, conversion utilities normalize formats, pipeline stages manage lifecycles and temporary files, and workspace managers expose file trees to the dashboard.

### Media Flow and Entity Mapping

The following diagram associates high-level media operations with specific code entities and data flows across the system, bridging the natural language/operational space to the code entity space.

```mermaid
graph TB
    subgraph "Media_Input_Space"
        UserUpload["UserUpload<br/>Dashboard /file/token"]
        PlatformMsg["PlatformEvent<br/>AstrBotMessage.message"]
        BotGenerated["BotGeneratedMedia<br/>ResultDecorateStage"]
    end
    
    subgraph "Code_Entity_Space_Pipeline"
        PPS["PreProcessStage<br/>(preprocess_stage/stage.py)<br/>Media Normalization"]
        PS["ProcessStage<br/>(process_stage/stage.py)<br/>Agent & Star Requests"]
        RDS["ResultDecorateStage<br/>(result_decorate/stage.py)<br/>T2I / TTS / html_renderer"]
        RS["RespondStage<br/>(respond/stage.py)<br/>Segmented Reply / Empty Check"]
    end
    
    subgraph "Code_Entity_Space_Components"
        ImageComp["Image<br/>(astrbot.core.message.components)<br/>convert_to_file_path()"]
        RecordComp["Record<br/>(astrbot.core.message.components)<br/>convert_to_file_path()"]
        FileComp["File<br/>(astrbot.core.message.components)<br/>file, url"]
    end
    
    subgraph "Media_Processing_Utilities"
        MediaUtils["media_utils.py<br/>MediaResolver<br/>ensure_wav()<br/>ensure_jpeg()"]
        TRH["tencent_record_helper.py<br/>tencent_silk_to_wav()<br/>wav_to_tencent_silk()"]
    end
    
    subgraph "Storage_and_Service_Space"
        TempPath["get_astrbot_temp_path()<br/>data/temp/"]
        FileTokenSvc["FileTokenService<br/>(astrbot.core.file_token_service)"]
    end
    
    subgraph "Platform_Adapters"
        QQOfficial["QQOfficialMessageEvent<br/>_append_stream_delta()"]
        SlackAdapter["SlackMessageEvent<br/>_from_segment_to_slack_block()"]
        SatoriAdapter["SatoriPlatformEvent<br/>_image_to_data_url()"]
    end
    
    PlatformMsg --> PPS
    PPS --> ImageComp
    PPS --> RecordComp
    PPS --> PS
    
    ImageComp --> MediaUtils
    RecordComp --> MediaUtils
    
    MediaUtils --> TempPath
    
    BotGenerated --> RDS
    RDS --> FileTokenSvc
    
    RS --> QQOfficial
    RS --> SlackAdapter
```

Sources: [astrbot/core/utils/media_utils.py:108-155](), [astrbot/core/pipeline/preprocess_stage/stage.py:99-131](), [astrbot/core/utils/tencent_record_helper.py:16-96]()

---

## 2. Media Component Handling and Normalization

Media components are normalized early in the message processing pipeline to ensure downstream LLM providers, Speech-to-Text (STT) services, and tools receive standard local file paths.

### Key Classes and Resolver Abstractions

*   `MediaRefStr`: A type alias representing accepted media reference inputs, including local filesystem paths, `file://` URIs, HTTP(S) URLs, `base64://` payloads, `data:` URIs, or legacy bare base64 strings [astrbot/core/utils/media_utils.py:93-105]().
*   `ResolvedMediaData`: Stores raw base64 data strings without `data:` URI prefixes, MIME types, and normalized formats (e.g., `wav`), providing helper methods such as `to_bytes()` and `to_data_url()` [astrbot/core/utils/media_utils.py:108-132]().
*   `ResolvedMediaFile`: Represents a media reference resolved to a local `Path` object, including lifecycle cleanup tracking (`cleanup_paths`), `read_bytes()`, `to_base64()`, and `detach()` [astrbot/core/utils/media_utils.py:141-181]().
*   `MediaResolver`: An asynchronous resolver that handles downloading or decoding different reference types into temporary files or base64 streams.

### Pipeline Normalization (`PreProcessStage`)

The `PreProcessStage` intercepts incoming message chains, resolves component paths via `convert_to_file_path()`, tracks temporary files using `_track_temp_media()`, and enforces format normalization (e.g., converting audio records to WAV and images to JPEG) [astrbot/core/pipeline/preprocess_stage/stage.py:34-131](). It also processes nested media inside `Reply` components [astrbot/core/pipeline/preprocess_stage/stage.py:133-158]().

Sources: [astrbot/core/utils/media_utils.py:93-181](), [astrbot/core/pipeline/preprocess_stage/stage.py:34-158]()

---

## 3. Audio Transcoding and Conversion Utilities

Voice records originating from messaging platforms often use proprietary codecs like Tencent Silk or compressed formats that require conversion before ingestion by STT providers (such as OpenAI Whisper, OpenAI Whisper API, or SenseVoice) or LLMs.

### Transcoding Helpers

| Utility Function | Role | Implementation |
| :--- | :--- | :--- |
| `tencent_silk_to_wav` | Decodes Tencent-specific Silk audio (handling leading `0x02` markers) into 24 kHz mono PCM WAV. | [astrbot/core/utils/tencent_record_helper.py:16-48]() |
| `wav_to_tencent_silk` | Encodes standard PCM WAV into Tencent-compatible Silk streams with proper channel downmixing and rate conversion. | [astrbot/core/utils/tencent_record_helper.py:51-96]() |
| `convert_to_pcm_wav` | Normalizes arbitrary audio files to 24 kHz mono 16-bit PCM WAV using `pyffmpeg` or falling back to the `ffmpeg` CLI. | [astrbot/core/utils/tencent_record_helper.py:99-152]() |

STT providers leverage `MediaResolver` to guarantee standard audio paths prior to transcription processing [astrbot/core/provider/sources/whisper_api_source.py:32-44](), [astrbot/core/provider/sources/whisper_selfhosted_source.py:57-73](), [astrbot/core/provider/sources/sensevoice_selfhosted_source.py:48-75](). TTS providers like Edge TTS also perform internal transcoding via `pyffmpeg` or `ffmpeg` subprocesses [astrbot/core/provider/sources/edge_tts_source.py:48-109]().

Sources: [astrbot/core/utils/tencent_record_helper.py:16-152](), [astrbot/core/provider/sources/whisper_api_source.py:32-44](), [astrbot/core/provider/sources/sensevoice_selfhosted_source.py:48-75](), [astrbot/core/provider/sources/edge_tts_source.py:48-109]()

---

## 4. Platform-Specific Media Logic

### Slack
*   **Block Conversion:** `SlackMessageEvent` converts internal message components into Slack "Blocks", uploading images and files using `web_client.files_upload_v2` prior to dispatch [astrbot/core/platform/sources/slack/slack_event.py:33-90]().
*   **Public URLs:** HTTP-hosted images utilize direct `image_url` block types without prior local download [astrbot/core/platform/sources/slack/slack_event.py:43-48]().

### Satori
*   **XML Formatting:** `SatoriPlatformEvent` serializes components into Satori's XML-like message syntax (e.g., `<img src="..."/>`) [astrbot/core/platform/sources/satori/satori_event.py:88-107]().
*   **Data URL Resolution:** `_image_to_data_url` converts local image references into base64 data URLs for protocol compatibility [astrbot/core/platform/sources/satori/satori_event.py:57-75]().

### QQ Official
*   **Stream Buffering:** `_append_stream_delta` buffers streaming components internally to prevent leading text or media fragment loss [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:188-204]().

Sources: [astrbot/core/platform/sources/slack/slack_event.py:33-90](), [astrbot/core/platform/sources/satori/satori_event.py:57-107](), [astrbot/core/platform/sources/qqofficial/qqofficial_message_event.py:188-204]()

---

## 5. File Service, Workspaces, and Dashboard File Management

The file service manages user uploads, dashboard attachments, temporary file tokens, and workspace project files.

*   **Workspace Routing and Isolation:** Workspace roots are resolved using `resolve_workspace_root_for_umo()` and `resolve_project_workspace_root()`, supporting session-scoped, shared project-scoped, and custom directories while preventing path traversal outside the AstrBot workspaces root [astrbot/core/workspace.py:65-165](), [astrbot/core/workspace.py:191-217]().
*   **Project File Management Service:** `ChatUIProjectService` handles project creation, validation of workspace types, and directory/file listings (`list_workspace_files`, `get_workspace_file`) [astrbot/dashboard/services/chatui_project_service.py:30-182]().
*   **Workspace Downloads API:** The dashboard exposes FastAPI endpoints like `download_chat_project_workspace_file`, which validates path normalization and returns `FileResponse` streams [astrbot/dashboard/api/chat_projects.py:184-207]().
*   **Dashboard Frontend Workspace Panel:** `WorkspaceFilesPanel.vue` provides a file tree browser, search filtering, inline syntax-highlighted previews, and download actions [dashboard/src/components/chat/WorkspaceFilesPanel.vue:3-164]().

Sources: [astrbot/core/workspace.py:65-217](), [astrbot/dashboard/services/chatui_project_service.py:30-182](), [astrbot/dashboard/api/chat_projects.py:184-207](), [dashboard/src/components/chat/WorkspaceFilesPanel.vue:3-164]()

---

## 6. Code Entity Association Diagram

The following diagram maps media handling classes, workspace utilities, and helper modules to their functional roles across the message processing and service lifecycle.

```mermaid
graph LR
    subgraph "Core_Components"
        IMC["BaseMessageComponent<br/>(message/components.py)"]
        MC["MessageChain<br/>(message/message_event_result.py)"]
    end

    subgraph "Core_Utilities"
        MR["MediaResolver<br/>(utils/media_utils.py)"]
        RMD["ResolvedMediaData<br/>(utils/media_utils.py)"]
        TRH["TencentRecordHelper<br/>(utils/tencent_record_helper.py)"]
        WS["WorkspaceUtils<br/>(core/workspace.py)"]
    end

    subgraph "Pipeline_Stages"
        PPS["PreProcessStage<br/>(preprocess_stage/stage.py)"]
    end

    subgraph "Dashboard_Services"
        CPS["ChatUIProjectService<br/>(chatui_project_service.py)"]
        API["ChatProjectsAPI<br/>(chat_projects.py)"]
    end

    subgraph "Platform_Events"
        SatoriE["SatoriPlatformEvent<br/>(satori_event.py)"]
        SlackE["SlackMessageEvent<br/>(slack_event.py)"]
    end

    IMC -- "materializes via" --> MR
    MR -- "returns" --> RMD
    MR -- "converts audio via" --> TRH
    PPS -- "normalizes" --> IMC
    WS -- "roots cwd for" --> CPS
    CPS -- "lists files for" --> API
    SatoriE -- "converts to XML" --> IMC
    SlackE -- "uploads via web_client" --> IMC
```

Sources: [astrbot/core/utils/media_utils.py:108-155](), [astrbot/core/utils/tencent_record_helper.py:16-96](), [astrbot/core/workspace.py:65-118](), [astrbot/dashboard/services/chatui_project_service.py:176-182]()

---

# Page: Web Chat Platform Adapter

# Web Chat Platform Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/sources/webchat/request_flags.py](astrbot/core/platform/sources/webchat/request_flags.py)
- [astrbot/core/platform/sources/webchat/webchat_adapter.py](astrbot/core/platform/sources/webchat/webchat_adapter.py)
- [astrbot/core/platform/sources/webchat/webchat_event.py](astrbot/core/platform/sources/webchat/webchat_event.py)
- [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py](astrbot/core/platform/sources/webchat/webchat_queue_mgr.py)
- [astrbot/dashboard/api/chat.py](astrbot/dashboard/api/chat.py)
- [astrbot/dashboard/services/chat_service.py](astrbot/dashboard/services/chat_service.py)
- [dashboard/src/theme/DarkTheme.ts](dashboard/src/theme/DarkTheme.ts)
- [dashboard/src/theme/LightTheme.ts](dashboard/src/theme/LightTheme.ts)
- [dashboard/src/types/themeTypes/ThemeType.ts](dashboard/src/types/themeTypes/ThemeType.ts)
- [dashboard/src/views/ChatPage.vue](dashboard/src/views/ChatPage.vue)
- [tests/test_chat_route.py](tests/test_chat_route.py)
- [tests/unit/test_openapi_scope_docs.py](tests/unit/test_openapi_scope_docs.py)
- [tests/unit/test_webchat_request_flags.py](tests/unit/test_webchat_request_flags.py)
- [tests/unit/test_webchat_upload_image_format.py](tests/unit/test_webchat_upload_image_format.py)

</details>



## Purpose and Scope

The Web Chat Platform Adapter provides an integrated chat interface within the AstrBot dashboard, enabling users to interact with AI agents through a web browser. This adapter implements the `Platform` interface (`Platform` defined in `astrbot/core/platform/platform.py`) to connect the dashboard frontend with AstrBot's message processing pipeline, supporting real-time streaming responses (via SSE or WebSocket), traditional request-response patterns, and specialized chat project management.

This document covers the `WebChatAdapter` implementation [astrbot/core/platform/sources/webchat/webchat_adapter.py:61-287](), queue-based message routing via `WebChatQueueMgr` [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:7-165](), request flag resolution [astrbot/core/platform/sources/webchat/request_flags.py:11-31](), media handling, and dashboard integration via the FastAPI-based backend (`ChatService` in `astrbot/dashboard/services/chat_service.py:1-1910` and API routers in `astrbot/dashboard/api/chat.py:1-235`).

Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:61-82](), [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:7-165](), [astrbot/core/platform/sources/webchat/request_flags.py:11-31](), [dashboard/src/views/ChatPage.vue:1-15]()

---

## Architecture Overview

The WebChat architecture is built on a decoupled queue system that allows the FastAPI dashboard to communicate asynchronously with the AstrBot core.

1. **Backend Adapter Layer**: `WebChatAdapter` class implementing the `Platform` base class [astrbot/core/platform/sources/webchat/webchat_adapter.py:62]().
2. **Service Layer**: `ChatService` providing logic for message accumulation, history building, and session management [astrbot/dashboard/services/chat_service.py:128]().
3. **Queue Layer**: `WebChatQueueMgr` managing per-session message queues for input and output [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:7-164]().
4. **Frontend Layer**: Vue.js components including `ChatPage.vue` [dashboard/src/views/ChatPage.vue:1-15]() and the `Chat.vue` component [dashboard/src/views/ChatPage.vue:2]().

### System Interaction Diagram

```mermaid
graph TD
    ChatPage["ChatPage.vue"] --> ChatComp["Chat.vue"]
    ChatComp -- "HTTP/WS" --> ChatRouter["router"]
    
    ChatRouter --> ChatService["ChatService"]
    ChatService -- "put" --> InQueue["queues"]
    InQueue --> WebChatAdapter["WebChatAdapter"]
    WebChatAdapter -- "dispatch" --> WebChatEvent["WebChatMessageEvent"]
    
    WebChatEvent -- "put_back_queue" --> BackQueue["back_queues"]
    BackQueue --> Accumulator["BotMessageAccumulator"]
    Accumulator -- "build_message_parts" --> ChatService
    ChatService -- "SSEEvent" --> ChatRouter
```

Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:61-84](), [astrbot/dashboard/services/chat_service.py:116-185](), [dashboard/src/views/ChatPage.vue:1-15](), [astrbot/dashboard/api/chat.py:26-36]()

---

## Backend Components

### WebChatAdapter Class

The `WebChatAdapter` is registered as a built-in platform using the `@register_platform_adapter` decorator [astrbot/core/platform/sources/webchat/webchat_adapter.py:61](). It serves as the bridge between the internal event bus and the web-specific message structures.

**Key attributes:**
- `metadata`: `PlatformMetadata` with `support_proactive_message=True` [astrbot/core/platform/sources/webchat/webchat_adapter.py:77-82]().
- `_webchat_queue_mgr`: Reference to the global `webchat_queue_mgr` singleton [astrbot/core/platform/sources/webchat/webchat_adapter.py:84]().

**Key methods:**

| Method | Purpose | Cited Implementation |
|--------|---------|----------------------|
| `send_by_session` | Handles proactive messages by pushing them to active back-queues or persisting to DB | [astrbot/core/platform/sources/webchat/webchat_adapter.py:86-134]() |
| `_save_proactive_message` | Persists proactive messages to `PlatformMessageHistory` via `db_helper` | [astrbot/core/platform/sources/webchat/webchat_adapter.py:136-155]() |
| `_parse_message_parts` | High-level wrapper for `parse_webchat_message_parts` to handle nested replies and media | [astrbot/core/platform/sources/webchat/webchat_adapter.py:162-202]() |

Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:61-221]()

### WebChatMessageEvent Class

`WebChatMessageEvent` manages the transmission of data back to the web client by interacting with the `webchat_queue_mgr` [astrbot/core/platform/sources/webchat/webchat_event.py:23-25]().

**Streaming Logic:**
The static `_send` method processes `MessageChain` components and pushes them to the `back_queue` [astrbot/core/platform/sources/webchat/webchat_event.py:29-35](). It handles:
- **Plain Text**: Incremental text updates [astrbot/core/platform/sources/webchat/webchat_event.py:51-64]().
- **JSON Data**: Serializes component data to JSON [astrbot/core/platform/sources/webchat/webchat_event.py:65-77]().
- **Media**: `Image`, `Record`, and `File` components are converted to base64 or copied, saved to the `attachments` directory (`attachments_dir`), and sent as bracketed strings [astrbot/core/platform/sources/webchat/webchat_event.py:78-147]().
- **Follow-up Capture**: Handles `_follow_up_captured` extra data for interactive flows [astrbot/core/platform/sources/webchat/webchat_event.py:167-178]().

Additionally, `resolve_webchat_request_flags` in `astrbot/core/platform/sources/webchat/request_flags.py` determines flag configurations such as `enable_inline_genui`, `enable_streaming`, and `enable_reasoning` [astrbot/core/platform/sources/webchat/request_flags.py:3-31]().

Sources: [astrbot/core/platform/sources/webchat/webchat_event.py:23-178](), [astrbot/core/platform/sources/webchat/request_flags.py:3-31]()

---

## Message Processing and Accumulation

The `BotMessageAccumulator` in `astrbot/dashboard/services/chat_service.py` tracks the state of a response as it arrives from the core, ensuring that partial chunks are correctly reconstructed into a full message for the dashboard [astrbot/dashboard/services/chat_service.py:116-121]().

### Accumulator State Management

| Component | Logic | Cited Implementation |
| :--- | :--- | :--- |
| **Plain Text** | Appends to `pending_text` or flushes to a `plain` part | [astrbot/dashboard/services/chat_service.py:125-151]() |
| **Reasoning** | Detects `chain_type == "reasoning"` and creates `think` parts | [astrbot/dashboard/services/chat_service.py:142-145]() |
| **Tool Calls** | Parses JSON strings into `tool_call` parts via `_store_tool_call` | [astrbot/dashboard/services/chat_service.py:195-203]() |
| **Attachments** | Flushes pending text and adds a media part via `add_attachment` | [astrbot/dashboard/services/chat_service.py:152-156]() |

Sources: [astrbot/dashboard/services/chat_service.py:116-209]()

---

## Data Model to Code Mapping

### Code Entity Association Diagram (Natural Language to Code)

```mermaid
classDiagram
    class WebChatQueueMgr {
        +dict queues
        +dict back_queues
        +get_or_create_back_queue(request_id)
        +put_back_queue(request_id, data)
    }
    class BotMessageAccumulator {
        +list parts
        +add_plain(result_text, chain_type, streaming)
        +build_message_parts()
    }
    class WebChatMessageEvent {
        +_send(message_id, message, session_id, streaming)
        +send(message)
    }
    class WebChatAdapter {
        +PlatformMetadata metadata
        +send_by_session(session, message_chain)
        +_save_proactive_message(conversation_id, message_chain)
    }

    WebChatMessageEvent ..> WebChatQueueMgr : "puts chunks"
    WebChatQueueMgr ..> BotMessageAccumulator : "feeds ChatService"
    WebChatAdapter ..> WebChatMessageEvent : "dispatches"
```

Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:61-135](), [astrbot/core/platform/sources/webchat/webchat_event.py:23-47](), [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:7-85](), [astrbot/dashboard/services/chat_service.py:116-166]()

### Request Flow Mapping Table

| Natural Language Concept | Code Entity / Function | File Path |
| :--- | :--- | :--- |
| **Message Part Parsing** | `parse_webchat_message_parts` | [astrbot/core/platform/sources/webchat/webchat_adapter.py:192]() |
| **SSE Heartbeat** | `SSE_HEARTBEAT` | [astrbot/dashboard/services/chat_service.py:37]() |
| **Attachment Directory** | `attachments_dir` | [astrbot/core/platform/sources/webchat/webchat_event.py:20]() |
| **Image MIME Types** | `WEBCHAT_IMAGE_MIME_TYPES` | [astrbot/dashboard/services/chat_service.py:39]() |
| **Queue Manager** | `webchat_queue_mgr` | [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:28]() |
| **Chat Service** | `ChatService` | [astrbot/dashboard/services/chat_service.py:128]() |
| **Request Flag Resolution** | `resolve_webchat_request_flags` | [astrbot/core/platform/sources/webchat/request_flags.py:11]() |

Sources: [astrbot/core/platform/sources/webchat/webchat_event.py:20](), [astrbot/dashboard/services/chat_service.py:37-39](), [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py:28](), [astrbot/core/platform/sources/webchat/request_flags.py:11]()

---

# Page: LLM Provider System

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



The LLM Provider System abstracts interactions with AI service providers (such as OpenAI, Anthropic, Google Gemini, and Dashscope) and manages their lifecycle, configuration, and execution. This system enables AstrBot to support multiple provider capability types—including chat completion, speech-to-text (STT), text-to-speech (TTS), embedding, and rerank—through a unified interface while supporting dynamic provider switching, credential management, and automated error recovery.

For agent execution and tool calling built on top of this provider system, see [Agent System and Tool Execution](#6). For configuration details of provider settings, see [Provider Settings Configuration](#2.2.3).

---

## Architecture Overview

The provider system implements a modular architecture composed of an abstraction layer (`AbstractProvider` [astrbot/core/provider/provider.py:27-28]()), an implementation layer containing specific provider adapters [astrbot/core/provider/sources/openai_source.py:47-51](), and a management layer managed by `ProviderManager` [astrbot/core/provider/manager.py:33-75](). 

### Provider Architecture Class Mapping

```mermaid
graph TB
    subgraph ManagementLayer["Management Layer"]
        PM["ProviderManager astrbot/core/provider/manager.py"]
        ACM["AstrBotConfigManager astrbot/core/config/astrbot_config_mgr.py"]
        Registry["provider_cls_map astrbot/core/provider/register.py"]
    end
    
    subgraph AbstractionLayer["Abstraction Layer"]
        AP["AbstractProvider astrbot/core/provider/provider.py"]
        P["Provider astrbot/core/provider/provider.py"]
        STT["STTProvider astrbot/core/provider/provider.py"]
        TTS["TTSProvider astrbot/core/provider/provider.py"]
        EMB["EmbeddingProvider astrbot/core/provider/provider.py"]
        RRK["RerankProvider astrbot/core/provider/provider.py"]
    end
    
    subgraph ImplementationLayer["Implementation Layer"]
        OPENAI["ProviderOpenAIOfficial astrbot/core/provider/sources/openai_source.py"]
        GEMINI["ProviderGoogleGenAI astrbot/core/provider/sources/gemini_source.py"]
        ANTHROPIC["ProviderAnthropic astrbot/core/provider/sources/anthropic_source.py"]
    end
    
    subgraph DataEntities["Data Entities"]
        PR["ProviderRequest astrbot/core/provider/entities.py"]
        LR["LLMResponse astrbot/core/provider/entities.py"]
        TU["TokenUsage astrbot/core/provider/entities.py"]
        TCR["ToolCallsResult astrbot/core/provider/entities.py"]
    end
    
    ACM --> PM
    PM --> Registry
    Registry --> AP
    
    AP --> P
    AP --> STT
    AP --> TTS
    AP --> EMB
    AP --> RRK
    
    P --> OPENAI
    P --> GEMINI
    P --> ANTHROPIC
    
    OPENAI --> PR
    OPENAI --> LR
    LR --> TU
    LR --> TCR
```

For detailed information on the base class design, see [Provider Architecture and Abstraction](#5.1).

Sources: [astrbot/core/provider/manager.py:33-75](), [astrbot/core/provider/provider.py:27-64](), [astrbot/core/provider/entities.py:38-55](), [astrbot/core/provider/sources/openai_source.py:47-51](), [astrbot/core/provider/sources/gemini_source.py:42-46](), [astrbot/core/provider/sources/anthropic_source.py:33-37]()

---

## Provider Type Hierarchy and Capabilities

The system defines specialized provider capability types grouped under `ProviderType` [astrbot/core/provider/entities.py:29-35](), where each class extends `AbstractProvider` [astrbot/core/provider/provider.py:27-28]() with specific method signatures.

### Provider Class Structure

```mermaid
classDiagram
    class AbstractProvider {
        +provider_config: dict
        +model_name: str
        +set_model(model_name)
        +get_model() str
        +meta() ProviderMeta
        +test() None
    }
    
    class Provider {
        +provider_settings: dict
        +get_current_key() str
        +get_keys() list
        +set_key(key)
        +get_models() list
        +text_chat(...) LLMResponse
        +text_chat_stream(...) AsyncGenerator
    }
    
    class STTProvider {
        +get_text(audio_url) str
    }
    
    class TTSProvider {
        +get_audio(text) str
    }
    
    class EmbeddingProvider {
        +get_embedding(text) list
    }

    class RerankProvider {
        +rerank(query, documents) RerankResult
    }
    
    AbstractProvider <|-- Provider
    AbstractProvider <|-- STTProvider
    AbstractProvider <|-- TTSProvider
    AbstractProvider <|-- EmbeddingProvider
    AbstractProvider <|-- RerankProvider
    
    Provider <|-- ProviderOpenAIOfficial
    Provider <|-- ProviderGoogleGenAI
    Provider <|-- ProviderAnthropic
```

| Provider Capability Type | Purpose | Key Methods | Implementation Reference |
|-------------------------|---------|-------------|--------------------------|
| `Provider` | Chat completion with LLMs | `text_chat()`, `text_chat_stream()` | `ProviderOpenAIOfficial` [astrbot/core/provider/sources/openai_source.py:51-52]() |
| `STTProvider` | Speech-to-text transcription | `get_text(audio_url)` | `STTProvider` [astrbot/core/provider/provider.py:20-20]() |
| `TTSProvider` | Text-to-speech synthesis | `get_audio(text)` | `TTSProvider` [astrbot/core/provider/provider.py:21-21]() |
| `EmbeddingProvider` | Vector embeddings | `get_embedding(text)` | `EmbeddingProvider` [astrbot/core/provider/provider.py:22-22]() |
| `RerankProvider` | Cross-encoder reranking | `rerank(query, documents)` | `RerankProvider` [astrbot/core/provider/provider.py:23-23]() |

For details on specific adapters and service integrations, see [Provider Implementations](#5.2).

Sources: [astrbot/core/provider/provider.py:27-206](), [astrbot/core/provider/entities.py:29-35](), [astrbot/core/provider/sources/openai_source.py:51-52]()

---

## Provider Request and Execution Lifecycle

The lifecycle of an inference request bridges callers/agents to specific client libraries through standardized request formatting and retry decorators.

### Provider Request and Execution Lifecycle

```mermaid
sequenceDiagram
    participant User as "Caller / Agent"
    participant Prov as "Provider.text_chat() astrbot/core/provider/provider.py"
    participant Req as "ProviderRequest astrbot/core/provider/entities.py"
    participant Retry as "retry_provider_request astrbot/core/provider/sources/request_retry.py"
    participant API as "AsyncOpenAI / AsyncAnthropic / Client"

    User->>Prov: "text_chat(prompt, contexts)"
    Prov->>Req: "assemble_context() / _prepare_chat_payload()"
    Prov->>Retry: "retry_provider_request(...)"
    Retry->>API: "client.chat.completions.create(...)"
    API-->>Retry: "ChatCompletion response"
    Retry-->>Prov: "Raw API response"
    Prov-->>User: "LLMResponse astrbot/core/provider/entities.py"
```

Sources: [astrbot/core/provider/provider.py:96-173](), [astrbot/core/provider/entities.py:91-117](), [astrbot/core/provider/sources/request_retry.py]()

---

## Sub-Topics and Child Pages Overview

- **Provider Architecture and Abstraction:** For details on the base class design, see [Provider Architecture and Abstraction](#5.1).
- **Provider Implementations:** For details on OpenAI, Anthropic, Gemini, Dashscope, MiraRouter and other adapters, see [Provider Implementations](#5.2).
- **Provider Configuration: Sources vs Instances:** For complete configuration rules and schema design, see [Provider Configuration: Sources vs Instances](#5.3).
- **Provider Manager and Lifecycle:** For details on initialization sequences and teardown lifecycle, see [Provider Manager and Lifecycle](#5.4).
- **Request and Response Data Structures:** For specifications on data structures and message format conversions, see [Request and Response Data Structures](#5.5).
- **Context Management and Compression:** For conversation context handling, truncation, and LLM-based compression, see [Context Management and Compression](#5.6).
- **Streaming Response Handling:** For SSE streaming, chunk processing, and platform-specific streaming modes, see [Streaming Response Handling](#5.7).
- **Error Handling and Retry Logic:** For rate limiting, API key rotation, context length errors, and fallback strategies, see [Error Handling and Retry Logic](#5.8).

Sources: [astrbot/core/provider/provider.py](), [astrbot/core/provider/manager.py]()

---

# Page: Provider Architecture and Abstraction

# Provider Architecture and Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/platform_metadata.py](astrbot/core/platform/platform_metadata.py)
- [astrbot/core/platform/register.py](astrbot/core/platform/register.py)
- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/register.py](astrbot/core/provider/register.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



## Purpose and Scope

This document describes the provider abstraction layer that enables AstrBot to integrate with diverse AI service providers (OpenAI, Anthropic, Google Gemini, etc.) through a unified interface. The provider system abstracts five distinct AI capabilities: chat completion, speech-to-text, text-to-speech, embedding generation, and reranking `[astrbot/core/provider/entities.py:29-35]()`.

For information about concrete provider implementations, see [Provider Implementations](5.2). For provider configuration patterns and the source-vs-instance model, see [Provider Configuration: Sources vs Instances](5.3). For lifecycle management and provider instantiation, see [Provider Manager and Lifecycle](5.4).

Sources: `[astrbot/core/provider/entities.py:29-35]()`

---

## Provider Type Hierarchy

The provider system uses an inheritance-based architecture with specialized provider types deriving from a common `AbstractProvider` base class `[astrbot/core/provider/provider.py:27-172]()`.

### Class Hierarchy Diagram

Title: "Provider Class Inheritance Structure"
```mermaid
classDiagram
    class AbstractProvider {
        <<abstract>>
        +"dict" provider_config
        +"str" model_name
        +set_model(model_name: str)
        +get_model() str
        +meta() ProviderMeta
        +test()* None
    }
    
    class Provider {
        <<abstract>>
        +"dict" provider_settings
        +get_current_key()* str
        +get_keys() list[str]
        +set_key(key: str)*
        +get_models()* list[str]
        +text_chat()* LLMResponse
        +text_chat_stream()* AsyncGenerator
        +pop_record(context: list)
        +_ensure_message_to_dicts(messages)
    }
    
    AbstractProvider <|-- Provider
    AbstractProvider <|-- STTProvider
    AbstractProvider <|-- TTSProvider
    AbstractProvider <|-- EmbeddingProvider
    AbstractProvider <|-- RerankProvider
    
    class ProviderOpenAIOfficial {
        +client: AsyncOpenAI
        +api_keys: list[str]
        +chosen_api_key: str
        +_handle_api_error()
        +_is_content_moderated_upload_error() bool
        +_is_invalid_attachment_error() bool
    }
    
    class ProviderGoogleGenAI {
        +client: genai.Client.aio
        +api_keys: list[str]
        +safety_settings: list
        +_init_client()
        +_handle_api_error() bool
    }
    
    class ProviderAnthropic {
        +client: AsyncAnthropic
        +api_keys: list[str]
        +thinking_config: dict
        +_prepare_payload()
        +_create_http_client() httpx.AsyncClient | None
    }
    
    Provider <|-- ProviderOpenAIOfficial
    Provider <|-- ProviderGoogleGenAI
    Provider <|-- ProviderAnthropic
    ProviderOpenAIOfficial <|-- ProviderZhipu
```

Sources: `[astrbot/core/provider/provider.py:27-172]()`, `[astrbot/core/provider/sources/openai_source.py:51-51]()`, `[astrbot/core/provider/sources/gemini_source.py:46-46]()`, `[astrbot/core/provider/sources/anthropic_source.py:37-37]`, `[astrbot/core/provider/sources/zhipu_source.py:9-10]()`

---

## Base AbstractProvider Class

The `AbstractProvider` class defines the common interface shared by all provider types. It manages model selection and provides metadata access `[astrbot/core/provider/provider.py:27-63]()`.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `set_model(model_name)` | `None` | Sets the current model name for this provider instance `[astrbot/core/provider/provider.py:35-37]()` |
| `get_model()` | `str` | Retrieves the currently active model name `[astrbot/core/provider/provider.py:39-41]()` |
| `meta()` | `ProviderMeta` | Returns provider metadata including ID, model, type, and capability `[astrbot/core/provider/provider.py:43-55]()` |
| `test()` | `None` | Abstract method for testing provider connectivity `[astrbot/core/provider/provider.py:57-63]()` |

### Constructor Parameters

All providers receive a `provider_config` dictionary during initialization `[astrbot/core/provider/provider.py:30-33]()`:

```python
def __init__(self, provider_config: dict) -> None:
    super().__init__()
    self.model_name = ""
    self.provider_config = provider_config
```

The `provider_config` contains:
- `type`: Adapter type name (e.g., `"openai_chat_completion"`) `[astrbot/core/provider/provider.py:45]()`
- `id`: Unique identifier for this provider instance `[astrbot/core/provider/provider.py:50]()`
- `model`: Model name to use `[astrbot/core/provider/provider.py:51]()`
- `key`: API key(s) as a list or single string `[astrbot/core/provider/provider.py:81-84]()`

Sources: `[astrbot/core/provider/provider.py:30-55]()`, `[astrbot/core/provider/provider.py:81-84]()`

---

## Provider Types and Capabilities

The system defines provider types via the `ProviderType` enum, associating them with specific AI capabilities `[astrbot/core/provider/entities.py:29-35]()`.

### Capability to Code Entity Mapping

Title: "Mapping Natural Language Capabilities to Code Entities"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        CapChat["TextConversation"]
        CapSTT["VoiceRecognition"]
        CapTTS["VoiceSynthesis"]
        CapEmb["VectorSearch"]
        CapRer["SearchRanking"]
    end

    subgraph ProviderTypeEnum
        CHAT["ProviderType.CHAT_COMPLETION"]
        STT["ProviderType.SPEECH_TO_TEXT"]
        TTS["ProviderType.TEXT_TO_SPEECH"]
        EMB["ProviderType.EMBEDDING"]
        RER["ProviderType.RERANK"]
    end
    
    subgraph BaseClasses
        Provider["class Provider"]
        STTProvider["class STTProvider"]
        TTSProvider["class TTSProvider"]
        EmbeddingProvider["class EmbeddingProvider"]
        RerankProvider["class RerankProvider"]
    end
    
    CapChat --> CHAT
    CapSTT --> STT
    CapTTS --> TTS
    CapEmb --> EMB
    CapRer --> RER

    CHAT --> Provider
    STT --> STTProvider
    TTS --> TTSProvider
    EMB --> EmbeddingProvider
    RER --> RerankProvider
```

Sources: `[astrbot/core/provider/entities.py:29-35]()`, `[astrbot/core/provider/provider.py:66-172]()`, `[astrbot/core/provider/provider.py:18-24]()`

### Provider Type Details

| Type | Enum Value | Class | Primary Method |
|------|------------|-------|----------------|
| Chat Completion | `CHAT_COMPLETION` | `Provider` | `text_chat()` `[astrbot/core/provider/provider.py:96-133]()` |
| Speech-to-Text | `SPEECH_TO_TEXT` | `STTProvider` | `get_text()` `[astrbot/core/provider/provider.py:214]()` |
| Text-to-Speech | `TEXT_TO_SPEECH` | `TTSProvider` | `get_audio()` `[astrbot/core/provider/provider.py:228]()` |
| Embedding | `EMBEDDING` | `EmbeddingProvider` | `embed_text()` `[astrbot/core/provider/provider.py:245]()` |
| Rerank | `RERANK` | `RerankProvider` | `rerank()` `[astrbot/core/provider/provider.py:263]()` |

Sources: `[astrbot/core/provider/entities.py:29-35]()`, `[astrbot/core/provider/provider.py:66-263]()`

---

## Provider Metadata System

Each provider instance exposes metadata through the `ProviderMeta` and `ProviderMetaData` dataclasses `[astrbot/core/provider/entities.py:38-63]()`.

### ProviderMeta (Instance Metadata)

Used to describe a specific initialized instance of a provider `[astrbot/core/provider/entities.py:38-49]()`.

```python
@dataclass
class ProviderMeta:
    id: str                          # User-configured instance ID
    model: str | None                # Current model name
    type: str                        # Adapter type (e.g., "openai_chat_completion")
    provider_type: ProviderType      # Capability category
```

### ProviderMetaData (Adapter Registration Metadata)

Extends `ProviderMeta` with information needed for the registration registry and WebUI `[astrbot/core/provider/entities.py:52-63]()`.

```python
@dataclass
class ProviderMetaData(ProviderMeta):
    desc: str                        # Short adapter description
    cls_type: Any                    # Provider class reference
    default_config_tmpl: dict | None # Configuration template
    provider_display_name: str | None # Display name for WebUI
```

Sources: `[astrbot/core/provider/entities.py:38-63]()`

---

## Chat Provider (Provider Class)

The `Provider` class extends `AbstractProvider` with chat-specific capabilities including streaming, tool calling, and context management `[astrbot/core/provider/provider.py:66-206]()`.

### Key Methods and Logic

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_keys()` | `list[str]` | Returns list of API keys from config `[astrbot/core/provider/provider.py:81-84]()` |
| `text_chat(...)` | `LLMResponse` | Non-streaming chat completion `[astrbot/core/provider/provider.py:96-133]()` |
| `text_chat_stream(...)` | `AsyncGenerator` | Streaming chat completion `[astrbot/core/provider/provider.py:135-172]()` |
| `pop_record(context)` | `None` | Removes first non-system message pair from context `[astrbot/core/provider/provider.py:174-188]()` |
| `_ensure_message_to_dicts(msgs)` | `list[dict]` | Converts `Message` objects to dictionaries `[astrbot/core/provider/provider.py:189-205]()` |

### Request Abstraction

Providers interact with a unified `ProviderRequest` object which handles complex logic like assembling multi-modal content and encoding images `[astrbot/core/provider/entities.py:91-230]()`.

Sources: `[astrbot/core/provider/provider.py:66-206]()`, `[astrbot/core/provider/entities.py:91-230]()`

---

## Provider Registration System

Providers register themselves using the `@register_provider_adapter` decorator, which populates the global `provider_cls_map` registry `[astrbot/core/provider/register.py:14-53]()`.

### Registration Flow

Title: "Provider Registration Data Flow"
```mermaid
graph TB
    subgraph SourceCode
        Impl["class ProviderOpenAIOfficial(Provider)"]
        Dec["@register_provider_adapter(...)"]
        Dec --> Impl
    end
    
    subgraph RegistrySystem
        ClsMap["provider_cls_map : dict"]
        Registry["provider_registry : list"]
    end
    
    subgraph EntityDefinition
        PMD["ProviderMetaData"]
    end

    Dec -- "1. Instantiate" --> PMD
    PMD -- "2. Store" --> ClsMap
    PMD -- "3. Append" --> Registry
```

### Registration Decorator

The `register_provider_adapter` function creates a `ProviderMetaData` object and adds it to `provider_cls_map` using the `provider_type_name` as the key. It also injects mandatory fields like `type`, `enable`, and `id` into the default configuration template if provided `[astrbot/core/provider/register.py:24-51]()`.

Sources: `[astrbot/core/provider/register.py:14-53]()`

---

## Network and Proxy Utilities

AstrBot provides standardized utilities for creating proxy-aware HTTP clients, ensuring that providers respect system and user-configured proxies while maintaining proper SSL verification `[astrbot/core/utils/network_utils.py:91-126]()`.

- **`create_proxy_client`**: Constructs an `httpx.AsyncClient` using a hybrid SSL context (system store + certifi). It allows passing a specific `httpx_module` to satisfy `isinstance` checks in various provider SDKs (OpenAI, Anthropic) `[astrbot/core/utils/network_utils.py:91-126]()`.
- **`is_connection_error`**: A robust check for network-related exceptions, traversing the `__cause__` chain to identify connectivity issues even when wrapped by SDK-specific exceptions `[astrbot/core/utils/network_utils.py:14-51]()`.
- **`log_connection_failure`**: Logs connection errors, including details about whether a proxy was in use, to aid in debugging network issues `[astrbot/core/utils/network_utils.py:54-89]()`.

Sources: `[astrbot/core/utils/network_utils.py:14-126]()`

---

# Page: Provider Implementations

# Provider Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_es.md](README_es.md)
- [README_fr.md](README_fr.md)
- [README_ja.md](README_ja.md)
- [README_ru.md](README_ru.md)
- [README_zh-TW.md](README_zh-TW.md)
- [README_zh.md](README_zh.md)
- [astrbot/__init__.py](astrbot/__init__.py)
- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/azure_tts_source.py](astrbot/core/provider/sources/azure_tts_source.py)
- [astrbot/core/provider/sources/bailian_rerank_source.py](astrbot/core/provider/sources/bailian_rerank_source.py)
- [astrbot/core/provider/sources/fishaudio_tts_api_source.py](astrbot/core/provider/sources/fishaudio_tts_api_source.py)
- [astrbot/core/provider/sources/gemini_embedding_source.py](astrbot/core/provider/sources/gemini_embedding_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/gemini_tts_source.py](astrbot/core/provider/sources/gemini_tts_source.py)
- [astrbot/core/provider/sources/mimo_api_common.py](astrbot/core/provider/sources/mimo_api_common.py)
- [astrbot/core/provider/sources/mimo_stt_api_source.py](astrbot/core/provider/sources/mimo_stt_api_source.py)
- [astrbot/core/provider/sources/mimo_tts_api_source.py](astrbot/core/provider/sources/mimo_tts_api_source.py)
- [astrbot/core/provider/sources/minimax_tts_api_source.py](astrbot/core/provider/sources/minimax_tts_api_source.py)
- [astrbot/core/provider/sources/mirarouter_source.py](astrbot/core/provider/sources/mirarouter_source.py)
- [astrbot/core/provider/sources/openai_embedding_source.py](astrbot/core/provider/sources/openai_embedding_source.py)
- [astrbot/core/provider/sources/openai_responses_source.py](astrbot/core/provider/sources/openai_responses_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/openai_tts_api_source.py](astrbot/core/provider/sources/openai_tts_api_source.py)
- [astrbot/core/provider/sources/volcengine_tts.py](astrbot/core/provider/sources/volcengine_tts.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [changelogs/v4.26.8.md](changelogs/v4.26.8.md)
- [changelogs/v4.27.0.md](changelogs/v4.27.0.md)
- [changelogs/v4.27.1.md](changelogs/v4.27.1.md)
- [changelogs/v4.27.3.md](changelogs/v4.27.3.md)
- [changelogs/v4.27.4.md](changelogs/v4.27.4.md)
- [changelogs/v4.28.0-beta.1.md](changelogs/v4.28.0-beta.1.md)
- [changelogs/v4.28.0.md](changelogs/v4.28.0.md)
- [docs/.vitepress/config.mjs](docs/.vitepress/config.mjs)
- [docs/en/providers/mirarouter.md](docs/en/providers/mirarouter.md)
- [docs/zh/providers/mirarouter.md](docs/zh/providers/mirarouter.md)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_bailian_rerank_source.py](tests/test_bailian_rerank_source.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_mimo_api_sources.py](tests/test_mimo_api_sources.py)
- [tests/test_mirarouter_source.py](tests/test_mirarouter_source.py)
- [tests/test_openai_embedding_source.py](tests/test_openai_embedding_source.py)
- [tests/test_openai_responses_source.py](tests/test_openai_responses_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



## Purpose and Scope

This document details the concrete provider adapter implementations that enable AstrBot to communicate with various LLM, Multimodal, TTS, STT, Embedding, and Rerank services. Each provider adapter translates between AstrBot's unified provider interface and the specific API requirements of services like OpenAI, Anthropic Claude, Google Gemini, Dashscope, MiraRouter, and specialized audio/vector providers.

For information about the abstract provider interfaces and base classes, see [Provider Architecture and Abstraction (5.1)](). For details on how providers are configured and instantiated from sources, see [Provider Configuration: Sources vs Instances (5.3)](). For provider lifecycle management, see [Provider Manager and Lifecycle (5.4)]().

**Sources:** [astrbot/core/provider/provider.py:20-24](), [astrbot/core/provider/provider.py:66-75](), [astrbot/core/provider/sources/openai_source.py:47-51](), [astrbot/core/provider/sources/gemini_source.py:42-46](), [astrbot/core/provider/sources/anthropic_source.py:33-37](), [astrbot/core/provider/sources/mirarouter_source.py]()

---

## Provider Registration System

Provider adapters register themselves using the `@register_provider_adapter` decorator, which associates a type identifier with the implementation class, capability type, and metadata.

### Registration Mechanism

The registration mechanism uses a decorator pattern defined in `astrbot/core/provider/register.py`. Each provider class is decorated with its unique identifier and a human-readable description. The `provider_type` argument distinguishes between Chat, TTS, STT, Embedding, and Rerank capabilities.

```python
@register_provider_adapter(
    "provider_type_identifier",
    "Human-readable description",
    provider_type=ProviderType.CHAT_COMPLETION # Default
)
class ProviderImplementation(Provider):
    ...
```

### Registered Provider Types

The following table lists the primary provider implementations and their type identifiers:

| Type Identifier | Implementation Class | Category | Source File |
|----------------|---------------------|----------|-------------|
| `openai_chat_completion` | `ProviderOpenAIOfficial` | Chat | [astrbot/core/provider/sources/openai_source.py:47-51]() |
| `googlegenai_chat_completion` | `ProviderGoogleGenAI` | Chat | [astrbot/core/provider/sources/gemini_source.py:42-46]() |
| `anthropic_chat_completion` | `ProviderAnthropic` | Chat | [astrbot/core/provider/sources/anthropic_source.py:33-37]() |
| `mirarouter_chat_completion` | MiraRouter Chat Provider | Chat | [astrbot/core/provider/sources/mirarouter_source.py]() |
| `openai_embedding` | `OpenAIEmbeddingProvider` | Embedding | [astrbot/core/provider/sources/openai_embedding_source.py:21-26]() |
| `gemini_embedding` | `GeminiEmbeddingProvider` | Embedding | [astrbot/core/provider/sources/gemini_embedding_source.py:21-26]() |
| `azure_tts` | `AzureNativeProvider` | TTS | [astrbot/core/provider/sources/azure_tts_source.py:113-114]() |
| `bailian_rerank` | `BailianRerankProvider` | Rerank | [astrbot/core/provider/sources/bailian_rerank_source.py:32-35]() |
| `fishaudio_tts_api` | `ProviderFishAudioTTSAPI` | TTS | [astrbot/core/provider/sources/fishaudio_tts_api_source.py:41-46]() |
| `minimax_tts_api` | `ProviderMinimaxTTSAPI` | TTS | [astrbot/core/provider/sources/minimax_tts_api_source.py:41-46]() |
| `gemini_tts` | `ProviderGeminiTTS` | TTS | [astrbot/core/provider/sources/gemini_tts_source.py:11-15]() |
| `openai_tts_api` | `ProviderOpenAITTSAPI` | TTS | [astrbot/core/provider/sources/openai_tts_api_source.py:11-15]() |
| `volcengine_tts` | `ProviderVolcengineTTS` | TTS | [astrbot/core/provider/sources/volcengine_tts.py:11-15]() |

**Sources:** [astrbot/core/provider/sources/openai_source.py:47-51](), [astrbot/core/provider/sources/gemini_source.py:42-46](), [astrbot/core/provider/sources/anthropic_source.py:33-37](), [astrbot/core/provider/sources/mirarouter_source.py](), [astrbot/core/provider/sources/openai_embedding_source.py:21-26](), [astrbot/core/provider/sources/gemini_embedding_source.py:21-26](), [astrbot/core/provider/sources/bailian_rerank_source.py:32-35](), [astrbot/core/provider/sources/fishaudio_tts_api_source.py:41-46](), [astrbot/core/provider/sources/minimax_tts_api_source.py:41-46](), [astrbot/core/provider/sources/gemini_tts_source.py:11-15](), [astrbot/core/provider/sources/openai_tts_api_source.py:11-15](), [astrbot/core/provider/sources/volcengine_tts.py:11-15]()

---

## OpenAI Provider Implementation

The `ProviderOpenAIOfficial` class provides compatibility with OpenAI's Chat Completions API and OpenAI-compatible endpoints.

### Architecture Overview

```mermaid
graph TB
    subgraph "ProviderOpenAIOfficial [openai_source.py]"
        Init["ProviderOpenAIOfficial.__init__"]
        TextChat["ProviderOpenAIOfficial.text_chat"]
        Query["ProviderOpenAIOfficial._query"]
        HandleError["ProviderOpenAIOfficial._handle_api_error"]
        ParseCompletion["ProviderOpenAIOfficial._parse_openai_completion"]
    end
    
    subgraph "OpenAI SDK Entities"
        AsyncOpenAI["openai.AsyncOpenAI client"]
        CompletionsCreate["chat.completions.create"]
    end
    
    subgraph "Response Processing"
        NormalizeContent["ProviderOpenAIOfficial._normalize_content"]
        ExtractReasoning["ProviderOpenAIOfficial._extract_reasoning_content"]
        ExtractUsage["ProviderOpenAIOfficial._extract_usage"]
    end
    
    Init --> AsyncOpenAI
    TextChat --> Query
    Query --> CompletionsCreate
    CompletionsCreate --> ParseCompletion
    ParseCompletion --> NormalizeContent
    ParseCompletion --> ExtractReasoning
    ParseCompletion --> ExtractUsage
    
    Query --> HandleError
```
**Sources:** [astrbot/core/provider/sources/openai_source.py]()

### Key Implementation Details

- **Vision Handling:** Supports encoding images to data URLs via `_image_ref_to_data_url` [astrbot/core/provider/sources/openai_source.py:179-191](). It includes safety checks via `_is_content_moderated_upload_error` and `_is_invalid_attachment_error` [astrbot/core/provider/sources/openai_source.py:121-178]().
- **Error Candidates:** Extracts error text from body, response text, and exception strings to identify failure modes using `_extract_error_text_candidates` [astrbot/core/provider/sources/openai_source.py:83-120]().

**Sources:** [astrbot/core/provider/sources/openai_source.py:83-191]()

---

## Anthropic Provider Implementation

The `ProviderAnthropic` class adapts Anthropic's Claude API.

### Message Format Conversion

- **System Prompt:** Extracted from the message list and passed as a separate `system` parameter [astrbot/core/provider/sources/anthropic_source.py:170-178]().
- **Thinking Configuration:** Supports "adaptive" thinking and budget-based "enabled" thinking via `_apply_thinking_config()` [astrbot/core/provider/sources/anthropic_source.py:153-168]().

### Specialized HTTP Handling
Uses `create_proxy_client` with the SDK's own `httpx` module to avoid `isinstance` failures during client validation [astrbot/core/provider/sources/anthropic_source.py:119-151]().

**Sources:** [astrbot/core/provider/sources/anthropic_source.py:119-187]()

---

## Google Gemini Provider Implementation

The `ProviderGoogleGenAI` class utilizes the `google-genai` SDK.

### Safety Settings

Mapped from configuration to `types.HarmCategory` and `types.HarmBlockThreshold`:
- **Categories:** Harassment, Hate Speech, Sexually Explicit, Dangerous Content [astrbot/core/provider/sources/gemini_source.py:47-52]().
- **Thresholds:** Configurable from `BLOCK_NONE` to `BLOCK_LOW_AND_ABOVE` [astrbot/core/provider/sources/gemini_source.py:54-59]().

### Key Management
Supports API key rotation. If a 429 error or "API key not valid" is detected, the adapter removes the key from the available list and selects a new one [astrbot/core/provider/sources/gemini_source.py:131-151]().

**Sources:** [astrbot/core/provider/sources/gemini_source.py:47-59](), [astrbot/core/provider/sources/gemini_source.py:131-191]()

---

## Dashscope and MiraRouter Provider Implementations

### Dashscope Provider
Dashscope integration handles Alibaba Cloud Bailian and Tongyi Qianwen models, supporting multimodal inputs, vector embeddings (`bailian_rerank_source.py`), and specialized generation APIs.

### MiraRouter Provider
The `mirarouter_source.py` module integrates MiraRouter aggregation endpoints, routing chat requests through unified gateway schemas while preserving tool calling and streaming compatibility.

**Sources:** [astrbot/core/provider/sources/mirarouter_source.py](), [astrbot/core/provider/sources/bailian_rerank_source.py:32-35]()

---

## Specialized Rerank, TTS, STT, and Embedding Implementations

### Alibaba Bailian Rerank
`BailianRerankProvider` supports standard and compatible API modes for Alibaba's Rerank models [astrbot/core/provider/sources/bailian_rerank_source.py:32-35]().

### TTS Sources (FishAudio, Minimax, Azure, OpenAI, Volcengine, Gemini)
- **FishAudio TTS:** `ProviderFishAudioTTSAPI` implements `TTSProvider` supporting reference IDs [astrbot/core/provider/sources/fishaudio_tts_api_source.py:41-46]().
- **Minimax TTS:** `ProviderMinimaxTTSAPI` provides voice cloning and synthesis models [astrbot/core/provider/sources/minimax_tts_api_source.py:41-46]().
- **Azure TTS:** `AzureNativeProvider` uses Microsoft Azure Cognitive Services with SSML support [astrbot/core/provider/sources/azure_tts_source.py:113-114]().

### STT and Embedding Sources
- **STT Providers:** `mimo_stt_api_source.py` handles speech-to-text transcription translation.
- **Embedding Providers:** `OpenAIEmbeddingProvider` and `GeminiEmbeddingProvider` provide vector embedding generation for knowledge bases and RAG.

**Sources:** [astrbot/core/provider/sources/bailian_rerank_source.py:32-35](), [astrbot/core/provider/sources/fishaudio_tts_api_source.py:41-46](), [astrbot/core/provider/sources/minimax_tts_api_source.py:41-46](), [astrbot/core/provider/sources/azure_tts_source.py:113-114]()

---

## Provider Data Structures

The system uses unified entities to represent requests and responses across all providers.

### ProviderRequest
The `ProviderRequest` class encapsulates all data needed for an LLM call, including multi-modal content and conversation context [astrbot/core/provider/entities.py:91-117](). It features an `assemble_context()` method that normalizes prompts, images, and audio into a standard block format [astrbot/core/provider/entities.py:188-204]().

### LLMResponse
Represents the result from any provider, containing `completion_text`, `reasoning_content`, and `tools_call_args` [astrbot/core/provider/entities.py:31]().

**Sources:** [astrbot/core/provider/entities.py:31-204]()

---

## Data Flow: Natural Language to Provider Request

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserSpeech["User_Prompt_And_Attachments"]
    end

    subgraph "Code_Entity_Space"
        Req["ProviderRequest [entities.py]"]
        ContextAssembler["assemble_context() [entities.py]"]
        MsgDicts["_ensure_message_to_dicts [provider.py]"]
    end

    UserSpeech --> Req
    Req --> ContextAssembler
    ContextAssembler --> MsgDicts
```
**Sources:** [astrbot/core/provider/entities.py:91-204](), [astrbot/core/provider/provider.py:189-205]()

---

## Data Flow: Provider Request to API Execution

This diagram illustrates how a `ProviderRequest` is transformed into an SDK call, bridging Natural Language Space to Code Entity Space.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserPrompt["User_Conversational_Input"]
    end

    subgraph "Code_Entity_Space"
        ReqObj["ProviderRequest [entities.py]"]
        PayloadBuilder["ProviderAnthropic._prepare_payload [anthropic_source.py]"]
        QueryRunner["ProviderAnthropic._query [anthropic_source.py]"]
    end
    
    subgraph "External_API_Space"
        SDKClient["AsyncAnthropic.messages.create"]
    end
    
    UserPrompt --> ReqObj
    ReqObj --> PayloadBuilder
    PayloadBuilder --> QueryRunner
    QueryRunner --> SDKClient
    SDKClient --> Res["LLMResponse [entities.py]"]
```
**Sources:** [astrbot/core/provider/entities.py:91-204](), [astrbot/core/provider/sources/anthropic_source.py:169-185]()

---

## Implementation Summary Table

| Feature | OpenAI | Anthropic | Gemini | Azure TTS |
|---------|--------|-----------|--------|-----------|
| **Base Class** | `Provider` | `Provider` | `Provider` | `TTSProvider` |
| **SDK / Lib** | `openai` | `anthropic` | `google-genai` | `httpx` |
| **Multimodal** | Base64 Data URL | Base64 + MIME | SDK Parts | N/A |
| **Function Calling** | Native `tools` | `tool_use` blocks | `types.Tool` | N/A |
| **Streaming** | SSE Chunks | SDK Stream | SDK Stream | N/A |

**Sources:** [astrbot/core/provider/sources/openai_source.py:51](), [astrbot/core/provider/sources/anthropic_source.py:37](), [astrbot/core/provider/sources/gemini_source.py:46](), [astrbot/core/provider/sources/azure_tts_source.py:113]()

---

# Page: Provider Configuration: Sources vs Instances

# Provider Configuration: Sources vs Instances

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/dashboard/services/config_service.py](astrbot/dashboard/services/config_service.py)
- [dashboard/src/components/chat/ProviderModelMenu.vue](dashboard/src/components/chat/ProviderModelMenu.vue)
- [dashboard/src/components/chat/RegenerateMenu.vue](dashboard/src/components/chat/RegenerateMenu.vue)
- [dashboard/src/components/provider/ProviderChatCompletionPanel.vue](dashboard/src/components/provider/ProviderChatCompletionPanel.vue)
- [dashboard/src/components/provider/ProviderModelsPanel.vue](dashboard/src/components/provider/ProviderModelsPanel.vue)
- [dashboard/src/components/provider/ProviderSourcesPanel.vue](dashboard/src/components/provider/ProviderSourcesPanel.vue)
- [dashboard/src/components/shared/ItemCard.vue](dashboard/src/components/shared/ItemCard.vue)
- [dashboard/src/composables/useProviderModelConfigDialog.ts](dashboard/src/composables/useProviderModelConfigDialog.ts)
- [dashboard/src/composables/useProviderSources.ts](dashboard/src/composables/useProviderSources.ts)
- [dashboard/src/i18n/locales/en-US/features/provider.json](dashboard/src/i18n/locales/en-US/features/provider.json)
- [dashboard/src/i18n/locales/ru-RU/features/provider.json](dashboard/src/i18n/locales/ru-RU/features/provider.json)
- [dashboard/src/i18n/locales/zh-CN/features/provider.json](dashboard/src/i18n/locales/zh-CN/features/provider.json)
- [dashboard/src/scss/_override.scss](dashboard/src/scss/_override.scss)
- [dashboard/src/utils/providerMetadata.ts](dashboard/src/utils/providerMetadata.ts)
- [dashboard/src/utils/providerUtils.js](dashboard/src/utils/providerUtils.js)
- [dashboard/src/views/ProviderPage.vue](dashboard/src/views/ProviderPage.vue)

</details>



## Purpose and Scope

This document details the two-tier provider configuration architecture in AstrBot. This design decouples transport-level credentials and endpoints (**Provider Sources**) from concrete model definitions and capability flags (**Provider Instances**). This separation allows a single set of API credentials (e.g., an OpenAI API key or local endpoint) to power multiple deployed models without configuration duplication.

For base classes and abstract wrappers, see [Provider Architecture and Abstraction](5.1). For runtime management and session mapping, see [Provider Manager and Lifecycle](5.4).

Sources: `[dashboard/src/composables/useProviderSources.ts:51-131]()`, `[astrbot/dashboard/services/config_service.py:206-213]()`

---

## Conceptual Architecture: Sources vs Instances

The configuration divides provider management into two relational entities stored within the core configuration schema:
1. **Provider Sources (`provider_sources`)**: Define "where and how to connect". They contain provider templates, base URLs (`api_base`), API keys (`key`), proxy rules, and protocol specs.
2. **Provider Instances (`provider`)**: Define "what model to use". They reference a parent source via `provider_source_id`, specify the model identifier (`model`), toggle status (`enable`), and override capability flags.

### Diagram: UI and Backend Entity Association
```mermaid
graph TB
    subgraph FrontendSpace["Frontend Composable & Components"]
        UPS["useProviderSources<br/>dashboard/src/composables/useProviderSources.ts"]
        PSP["ProviderSourcesPanel<br/>dashboard/src/components/provider/ProviderSourcesPanel.vue"]
        PMP["ProviderModelsPanel<br/>dashboard/src/components/provider/ProviderModelsPanel.vue"]
    end

    subgraph ConfigSpace["Configuration Storage Space"]
        PS["provider_sources<br/>id: 'openai_main'<br/>api_base: 'https://api.openai.com/v1'<br/>key: 'sk-...'"]
        PI["provider (Instances)<br/>id: 'openai_main/gpt-4o'<br/>provider_source_id: 'openai_main'<br/>model: 'gpt-4o'"]
    end

    UPS --> PSP
    UPS --> PMP
    PSP -.->|"manages"| PS
    PMP -.->|"manages"| PI
    PS ===|"foreign key link"| PI
```
Sources: `[dashboard/src/composables/useProviderSources.ts:64-165]`, `[dashboard/src/components/provider/ProviderSourcesPanel.vue:88-133]`, `[dashboard/src/components/provider/ProviderModelsPanel.vue:46-169]()`

---

## Configuration Schemas and Dashboard UI Management

The management interface for provider sources and instances is implemented in the Vue dashboard via `ProviderPage.vue` and orchestrated by `useProviderSources`. 

### Provider Source Fields
* `id`: Unique string identifier for the source instance (e.g., `openai_main`).
* `key`: Authentication secret string or array of keys for rotation.
* `api_base`: Custom endpoint base URL.
* `provider_type`: Target modality type (`chat_completion`, `speech_to_text`, `text_to_speech`, `embedding`, `rerank`).
* `proxy`: Optional HTTP/HTTPS proxy specific to the provider source connection.

### Provider Instance Fields
* `id`: Unique identifier for the configured model entry, structured as `source_id/model_id`.
* `provider_source_id`: Relational binding pointing to the parent `provider_sources` entry.
* `model`: The exact upstream model string identifier.
* `enable`: Boolean status toggle controlling runtime availability.

Sources: `[dashboard/src/views/ProviderPage.vue:26-148]`, `[dashboard/src/composables/useProviderSources.ts:61-92]`, `[dashboard/src/i18n/locales/en-US/features/provider.json:94-140]()`

---

## Backend Validation and Persistence

Configuration persistence and structure verification are handled on the backend via `config_service.py`. When modifications are saved from the dashboard, `validate_config` verifies the schema bounds, ensuring template integrity and relational mapping between sources and instances.

### Diagram: Configuration Validation Flow
```mermaid
sequenceDiagram
    participant FE as "ProviderPage.vue / useProviderSources"
    participant CS as "config_service.py"
    participant VC as "validate_config()"

    FE->>CS: "POST /api/v1/config (payload)"
    CS->>VC: "validate_config(data, schema, is_core)"
    loop "For each entry in schema"
        VC->>VC: "_get_schema_item() lookup"
        VC->>VC: "Type checking and template validation"
    end
    alt "Validation Error"
        VC-->>CS: "Return error list"
        CS-->>FE: "ApiError response"
    else "Validation Success"
        VC-->>CS: "Valid configuration dictionary"
        CS->>CS: "Persist to core configuration state"
        CS-->>FE: "Success response"
    end
```
Sources: `[astrbot/dashboard/services/config_service.py:154-213]()`

---

## Runtime Initialization and Data Flow

During application startup, configuration managers and provider loaders parse the two-tier configuration structure. Each provider instance is instantiated by resolving its parent source parameters and matching the template classification against the provider registry.

Sources: `[astrbot/dashboard/services/config_service.py:13-28]()`

---

## Instance Categorization and Modality Mapping

AstrBot categorizes provider instances into distinct registries depending on their target AI capability. Each modality is managed by specialized manager attributes and adheres to specific base classes.

| Modality Type | Manager Collection Attribute | Base Interface Class |
| :--- | :--- | :--- |
| `chat_completion` | `provider_insts` | `Provider` |
| `speech_to_text` | `stt_provider_insts` | `STTProvider` |
| `text_to_speech` | `tts_provider_insts` | `TTSProvider` |
| `embedding` | `embedding_provider_insts` | `EmbeddingProvider` |
| `rerank` | `rerank_provider_insts` | `RerankProvider` |

Sources: `[dashboard/src/composables/useProviderSources.ts:86-92]`, `[dashboard/src/utils/providerUtils.js:12-58]()`

---

# Page: Provider Manager and Lifecycle

# Provider Manager and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/pipeline/session_status_check/stage.py](astrbot/core/pipeline/session_status_check/stage.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/star/session_llm_manager.py](astrbot/core/star/session_llm_manager.py)
- [astrbot/core/star/session_plugin_manager.py](astrbot/core/star/session_plugin_manager.py)
- [dashboard/src/i18n/locales/en-US/features/session-management.json](dashboard/src/i18n/locales/en-US/features/session-management.json)
- [dashboard/src/i18n/locales/zh-CN/features/session-management.json](dashboard/src/i18n/locales/zh-CN/features/session-management.json)
- [dashboard/src/views/SessionManagementPage.vue](dashboard/src/views/SessionManagementPage.vue)

</details>



## Purpose and Scope

This document describes the `ProviderManager` class and its lifecycle management of AI provider instances (LLM, STT, TTS, Embedding, Rerank) [astrbot/core/provider/manager.py:33-84](). It covers initialization, hot-reloading, session-based provider selection, and configuration management. The `ProviderManager` acts as the central orchestrator for all AI services within AstrBot, ensuring that configuration changes are reflected in real-time and that user sessions are routed to the correct models.

Sources: [astrbot/core/provider/manager.py:33-84]()

---

## System Architecture Overview

The `ProviderManager` orchestrates multiple provider types through a unified lifecycle, supporting hot-reloading and per-session provider selection via `astrbot/core/provider/manager.py`.

Title: ProviderManager Internal Architecture
```mermaid
graph TB
    subgraph "Initialization_Layer"
        ACM["AstrBotConfigManager<br/>(acm)"]
        Config["Configuration<br/>provider[], provider_sources[]"]
        PersonaMgr["PersonaManager"]
    end
    
    subgraph "ProviderManager_Core"
        PM["ProviderManager<br/>astrbot/core/provider/manager.py"]
        InstMap["inst_map<br/>Dict[str, Providers]"]
        ReloadLock["reload_lock<br/>asyncio.Lock"]
        ResourceLock["resource_lock<br/>asyncio.Lock"]
    end
    
    subgraph "Provider_Instance_Lists"
        ChatProviders["provider_insts<br/>List[Provider]"]
        STTProviders["stt_provider_insts<br/>List[STTProvider]"]
        TTSProviders["tts_provider_insts<br/>List[TTSProvider]"]
        EmbedProviders["embedding_provider_insts<br/>List[EmbeddingProvider]"]
        RerankProviders["rerank_provider_insts<br/>List[RerankProvider]"]
    end
    
    subgraph "Selection_Layer"
        CurrProvider["curr_provider_inst<br/>(deprecated)"]
        GetUsingProvider["get_using_provider()<br/>UMO-based selection"]
        SessionStorage["SharedPreferences<br/>(sp)"]
    end
    
    subgraph "Lifecycle_Operations"
        LoadProvider["load_provider()"]
        ReloadProvider["reload()"]
        TerminateProvider["terminate_provider()"]
        CreateProvider["create_provider()"]
        UpdateProvider["update_provider()"]
        DeleteProvider["delete_provider()"]
    end
    
    subgraph "Change_Notification"
        Callback["_provider_change_callback"]
        Hooks["_provider_change_hooks[]"]
        NotifyChanged["_notify_provider_changed()"]
    end
    
    subgraph "MCP_Integration"
        LLMTools["llm_tools<br/>(FunctionToolManager)"]
        MCPInitTask["_mcp_init_task"]
    end
    
    ACM --> PM
    Config --> PM
    PersonaMgr --> PM
    
    PM --> InstMap
    PM --> ReloadLock
    PM --> ResourceLock
    PM --> LLMTools
    PM --> MCPInitTask
    
    InstMap --> ChatProviders
    InstMap --> STTProviders
    InstMap --> TTSProviders
    InstMap --> EmbedProviders
    InstMap --> RerankProviders
    
    PM --> GetUsingProvider
    GetUsingProvider --> SessionStorage
    GetUsingProvider --> InstMap
    
    PM --> LoadProvider
    PM --> ReloadProvider
    PM --> TerminateProvider
    PM --> CreateProvider
    PM --> UpdateProvider
    PM --> DeleteProvider
    
    ReloadProvider --> ReloadLock
    CreateProvider --> ResourceLock
    UpdateProvider --> ResourceLock
    DeleteProvider --> ResourceLock
    
    PM --> NotifyChanged
    NotifyChanged --> Callback
    NotifyChanged --> Hooks
```
Sources: [astrbot/core/provider/manager.py:33-84](), [astrbot/core/provider/manager.py:54-84]()

---

## Provider Type Classification

The `ProviderManager` manages five distinct provider types, each with its own instance list and specialized base class defined in `astrbot/core/provider/manager.py` and `astrbot/core/provider/provider.py`.

| Provider Type | Base Class | Instance List | Use Case |
|--------------|------------|--------------|----------|
| `CHAT_COMPLETION` | `Provider` | `provider_insts` | LLM text generation |
| `SPEECH_TO_TEXT` | `STTProvider` | `stt_provider_insts` | Voice transcription |
| `TEXT_TO_SPEECH` | `TTSProvider` | `tts_provider_insts` | Voice synthesis |
| `EMBEDDING` | `EmbeddingProvider` | `embedding_provider_insts` | Text embeddings for RAG |
| `RERANK` | `RerankProvider` | `rerank_provider_insts` | Document reranking |

All provider instances are additionally stored in `inst_map` keyed by their `provider_id`, enabling unified access regardless of type [astrbot/core/provider/manager.py:71-74]().

Sources: [astrbot/core/provider/manager.py:64-74](), [astrbot/core/provider/manager.py:16-16]()

---

## Configuration Architecture: Sources vs Instances

Title: Configuration Merging Logic
```mermaid
graph LR
    subgraph "Configuration_Layer"
        PS["provider_sources[]<br/>Shared configs"]
        P["provider[]<br/>Individual instances"]
    end
    
    subgraph "Provider_Source_Example"
        PS1["id: 'openai_main'<br/>api_base: 'https://api.openai.com/v1'<br/>key: ['sk-xxx']<br/>type: 'openai_chat_completion'"]
    end
    
    subgraph "Provider_Instances"
        P1["id: 'gpt4o'<br/>provider_source_id: 'openai_main'<br/>model: 'gpt-4o'<br/>enable: true"]
        P2["id: 'gpt4o_mini'<br/>provider_source_id: 'openai_main'<br/>model: 'gpt-4o-mini'<br/>enable: true"]
    end
    
    subgraph "Merged_Configuration"
        M1["id: 'gpt4o'<br/>api_base: 'https://api.openai.com/v1'<br/>model: 'gpt-4o'<br/>type: 'openai_chat_completion'"]
        M2["id: 'gpt4o_mini'<br/>api_base: 'https://api.openai.com/v1'<br/>model: 'gpt-4o-mini'<br/>type: 'openai_chat_completion'"]
    end
    
    PS --> PS1
    P --> P1
    P --> P2
    
    PS1 --> M1
    P1 --> M1
    PS1 --> M2
    P2 --> M2
    
    M1 --> Provider1["Provider<br/>instance"]
    M2 --> Provider2["Provider<br/>instance"]
```

The two-tier configuration system reduces duplication:
- **provider_sources**: Define shared settings (API keys, base URLs, proxies) once [astrbot/core/provider/manager.py:46]().
- **provider instances**: Reference a source via `provider_source_id` and override specific fields like `model` [astrbot/core/provider/manager.py:45]().
- **get_merged_provider_config()**: Merges source and instance configs at load time, ensuring `provider.id` is preserved [astrbot/core/provider/manager.py:516-538]().

Sources: [astrbot/core/provider/manager.py:516-538](), [astrbot/core/provider/manager.py:45-46]()

---

## Initialization Lifecycle

Title: Provider Initialization Sequence
```mermaid
sequenceDiagram
    participant Core as AstrBotCoreLifecycle
    participant PM as ProviderManager
    participant DI as dynamic_import_provider
    participant Registry as provider_cls_map
    participant Provider as Provider Instance
    participant MCP as llm_tools
    participant SP as SharedPreferences
    
    Core->>PM: initialize()
    
    loop For each provider_config
        PM->>PM: get_merged_provider_config()
        Note over PM: Merge provider_source + provider
        
        PM->>PM: _resolve_env_key_list()
        Note over PM: Resolve $ENV_VAR in key[]
        
        alt provider.enable == false
            PM->>PM: Skip loading
        else provider.enable == true
            DI->>Registry: Import module, register class
            PM->>Registry: Get provider_metadata
            PM->>Provider: Instantiate cls(provider_config, provider_settings)
            
            alt Implements HasInitialize
                PM->>Provider: await initialize()
            end
            
            PM->>PM: Append to type-specific list
            PM->>PM: inst_map[provider_id] = instance
        end
    end
    
    PM->>SP: get_async("curr_provider")
    PM->>PM: Set curr_provider_inst, etc.
    PM->>MCP: Create task: llm_tools.init_mcp_clients()
```

### Key Initialization Steps

1.  **Configuration Merging**: Calls `get_merged_provider_config()` to combine `provider_sources` and `provider` configs [astrbot/core/provider/manager.py:516-518]().
2.  **Environment Variable Resolution**: Resolves API keys like `["$ENV_VAR"]` using `_resolve_env_key_list()` [astrbot/core/provider/manager.py:540-555]().
3.  **Dynamic Import**: Uses logic within `load_provider` to import provider modules on-demand, registering provider classes in `provider_cls_map` [astrbot/core/provider/manager.py:400-514]().
4.  **Instance Creation**: Instantiates providers based on `provider_type`. If a provider implements the `HasInitialize` protocol, its `initialize()` method is awaited [astrbot/core/provider/manager.py:557-672]().
5.  **MCP Background Initialization**: Creates a background task for MCP client initialization via `llm_tools.init_mcp_clients()` [astrbot/core/provider/manager.py:388-398]().

Sources: [astrbot/core/provider/manager.py:327-398](), [astrbot/core/provider/manager.py:516-518](), [astrbot/core/provider/manager.py:540-555](), [astrbot/core/provider/manager.py:25-25]()

---

## Provider Selection Logic

Title: UMO-Aware Provider Selection
```mermaid
graph TD
    Start["get_using_provider(provider_type, umo)"]
    
    CheckUMO{UMO provided?}
    Start --> CheckUMO
    
    CheckSession["sp.session_get(umo, 'provider_perf_' + type)"]
    CheckUMO -->|Yes| CheckSession
    
    FoundSession{Found in session?}
    CheckSession --> FoundSession
    
    GetFromMap["inst_map.get(provider_id)"]
    FoundSession -->|Yes| GetFromMap
    
    UseDefault["Use default from config"]
    FoundSession -->|No| UseDefault
    CheckUMO -->|No| UseDefault
    
    Fallback["Fallback to first instance<br/>provider_insts[0]"]
    UseDefault --> Fallback
    GetFromMap --> Fallback
    
    Return["Return provider instance"]
    Fallback --> Return
```

### Selection Priority
1.  **Session-specific override** (UMO-based): Checked via `sp.session_get(umo, f"provider_perf_{type}")` [astrbot/core/provider/manager.py:174-178](). The `sp` object is an instance of `SharedPreferences`.
2.  **Default from config**: Fallback to configured default provider IDs [astrbot/core/provider/manager.py:248-252]().
3.  **Fallback to first available**: If no default is found, the first instance in the type-specific list is used [astrbot/core/provider/manager.py:254-258]().

**Deprecated Fields**: `curr_provider_inst`, `curr_stt_provider_inst`, and `curr_tts_provider_inst` are deprecated. Developers should use `get_using_provider()` for proper UMO-aware selection [astrbot/core/provider/manager.py:78-83]().

Sources: [astrbot/core/provider/manager.py:216-274](), [astrbot/core/provider/manager.py:78-83]()

---

## Hot-Reloading and Lifecycle Operations

### Reload Mechanism

Title: Provider Reload Sequence
```mermaid
sequenceDiagram
    participant UI as Dashboard UI
    participant Route as ConfigRoute
    participant PM as ProviderManager
    participant Lock as reload_lock
    participant Provider as Provider Instance
    
    UI->>Route: POST /api/config/provider/update
    Route->>PM: reload(provider_config)
    
    PM->>Lock: async with reload_lock
    PM->>PM: terminate_provider(provider_id)
    PM->>Provider: await terminate()
    PM->>PM: Remove from inst_map, provider_insts
    
    alt provider.enable == true
        PM->>PM: load_provider(provider_config)
    end
```

**Concurrency Control**:
- **reload_lock**: Prevents concurrent `reload()` operations that could corrupt instance lists [astrbot/core/provider/manager.py:40]().
- **resource_lock**: Protects `create_provider()`, `update_provider()`, and `delete_provider()` operations [astrbot/core/provider/manager.py:41]().

### CRUD Operations

| Method | Lock | Description |
|--------|------|-------------|
| `create_provider()` | `resource_lock` | Adds new provider, saves config, loads instance [astrbot/core/provider/manager.py:804-825]() |
| `update_provider()` | `resource_lock` | Updates config, calls `reload()` [astrbot/core/provider/manager.py:827-847]() |
| `delete_provider()` | `resource_lock` | Terminates instance, removes from config [astrbot/core/provider/manager.py:849-864]() |

Sources: [astrbot/core/provider/manager.py:724-765](), [astrbot/core/provider/manager.py:804-864]()

---

## Provider Change Notification System

The `ProviderManager` maintains a hook system to notify other components when a provider is changed.

Title: Notification Dispatch Flow
```mermaid
graph TB
    SetProvider["set_provider(provider_id, provider_type, umo)"]
    
    UpdateStorage["Update SharedPreferences<br/>sp.session_put(...)"]
    
    NotifyChanged["_notify_provider_changed()"]
    
    Callback["_provider_change_callback"]
    
    Hooks["_provider_change_hooks[]"]
    
    SetProvider --> UpdateStorage
    UpdateStorage --> NotifyChanged
    
    NotifyChanged --> Callback
    NotifyChanged --> Hooks
```

- **Single Callback**: `set_provider_change_callback()` for backward compatibility [astrbot/core/provider/manager.py:93-99]().
- **Multiple Hooks**: `register_provider_change_hook()` for multiple subscribers [astrbot/core/provider/manager.py:101-106]().
- **Error Isolation**: Exceptions in hooks are caught and logged to prevent blocking the provider change process [astrbot/core/provider/manager.py:110-116]().

Sources: [astrbot/core/provider/manager.py:93-136]()

---

## Termination and Cleanup

When the application shuts down, the `ProviderManager` ensures all active provider instances and background tasks are gracefully terminated.

Title: Shutdown Sequence
```mermaid
sequenceDiagram
    participant Core as AstrBotCoreLifecycle
    participant PM as ProviderManager
    participant Task as _mcp_init_task
    participant Providers as Provider Instances
    participant MCP as llm_tools
    
    Core->>PM: terminate()
    
    alt MCP task still running
        PM->>Task: cancel()
    end
    
    loop For each provider_inst
        PM->>Providers: await terminate()
    end
    
    PM->>MCP: disable_mcp_server()
```

- **MCP Task**: The background initialization task `_mcp_init_task` is cancelled [astrbot/core/provider/manager.py:867-871]().
- **Provider Instances**: Each provider instance's `terminate()` method is called if it exists [astrbot/core/provider/manager.py:873-877]().
- **MCP Servers**: MCP server connections are closed via `llm_tools.disable_mcp_server()` [astrbot/core/provider/manager.py:879-880]().

Sources: [astrbot/core/provider/manager.py:866-880]()

---

# Page: Request and Response Data Structures

# Request and Response Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/entites.py](astrbot/core/provider/entites.py)
- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



This document specifies the data structures used for communication between AstrBot's agent system and LLM provider adapters. These entities define the strict contract for request payload construction, response parsing, token usage tracking, and tool execution result formatting.

---

## Overview of Provider Communication

The provider system uses strongly-typed dataclasses and Pydantic models in `astrbot/core/provider/entities.py` (re-exported via `astrbot/core/provider/entites.py` [astrbot/core/provider/entites.py:1-19]()) to standardize multi-turn conversations and tool calling across diverse LLM backends such as OpenAI, Anthropic, and Google Gemini.

### System-to-Code Entity Mapping

The following diagram bridges conceptual user and agent interactions with the concrete code classes and methods handling provider input and output.

Title: ProviderSystemEntityMapping
```mermaid
graph TB
subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
    UserPrompt["UserPromptOrMultimodalInput"]
    AgentLoop["AgentExecutionLoop"]
end

subgraph CodeEntitySpace["CodeEntitySpace"]
    ProviderRequest["ProviderRequest<br/>(astrbot/core/provider/entities.py:91)"]
    ProviderImpl["Provider.text_chat()<br/>(astrbot/core/provider/provider.py:96)"]
    LLMResponse["LLMResponse<br/>(astrbot/core/provider/entities.py:259)"]
    TokenUsage["TokenUsage<br/>(astrbot/core/provider/entities.py:227)"]
    ToolCallsResult["ToolCallsResult<br/>(astrbot/core/provider/entities.py:66)"]
end

UserPrompt -->|"packaged_into"| ProviderRequest
AgentLoop -->|"invokes"| ProviderRequest
ProviderRequest -->|"argument_for"| ProviderImpl
ProviderImpl -->|"yields_or_returns"| LLMResponse
LLMResponse -->|"tracks_metrics"| TokenUsage
LLMResponse -->|"contains_calls"| ToolCallsResult
```

**Sources:** [astrbot/core/provider/entities.py:66-91](), [astrbot/core/provider/entities.py:227-259](), [astrbot/core/provider/entites.py:1-19](), [astrbot/core/provider/provider.py:96-134]()

---

## ProviderRequest

`ProviderRequest` encapsulates all parameters required for an LLM invocation, including prompts, historical contexts, multimodal file references, tools, and conversation states [astrbot/core/provider/entities.py:91-116]().

### ProviderRequest Data Model

Title: ProviderRequestDataModel
```mermaid
classDiagram
class ProviderRequest {
    +str|None prompt
    +str|None session_id
    +list~str~ image_urls
    +list~str~ audio_urls
    +list~ContentPart~ extra_user_content_parts
    +ToolSet|None func_tool
    +list~dict~ contexts
    +str system_prompt
    +Conversation|None conversation
    +ToolCallsResult|list|None tool_calls_result
    +str|None model
    +append_tool_calls_result(result) None
    +assemble_context() dict
}

class ContentPart {
    <<astrbot/core/agent/message.py:19>>
    +str type
}

class ToolSet {
    <<astrbot/core/agent/tool.py:8>>
    +list~FunctionTool~ tools
}

class ToolCallsResult {
    <<astrbot/core/provider/entities.py:66>>
    +AssistantMessageSegment tool_calls_info
    +list~ToolCallMessageSegment~ tool_calls_result
}

ProviderRequest --> ContentPart
ProviderRequest --> ToolSet
ProviderRequest --> ToolCallsResult
```

### Key Fields

| Field | Type | Purpose |
|-------|------|---------|
| `prompt` | `str \| None` | User's input text for the current turn [astrbot/core/provider/entities.py:92]() |
| `image_urls` | `list[str]` | URLs or local file paths for multimodal image inputs [astrbot/core/provider/entities.py:96]() |
| `audio_urls` | `list[str]` | URLs or local file paths for multimodal audio inputs [astrbot/core/provider/entities.py:98]() |
| `extra_user_content_parts` | `list[ContentPart]` | Additional content blocks appended after user text [astrbot/core/provider/entities.py:100]() |
| `func_tool` | `ToolSet \| None` | Bound function tool set for tool calling [astrbot/core/provider/entities.py:102]() |
| `contexts` | `list[dict]` | OpenAI-format conversation message history [astrbot/core/provider/entities.py:104]() |
| `tool_calls_result` | `ToolCallsResult \| list \| None` | Output values from previously executed tools [astrbot/core/provider/entities.py:113]() |

### Context Assembly

The `assemble_context()` method compiles raw request attributes (`prompt`, `image_urls`, `audio_urls`) into unified content blocks compatible with upstream provider SDKs [astrbot/core/provider/entities.py:188-195]().

**Sources:** [astrbot/core/provider/entities.py:91-116](), [astrbot/core/provider/entities.py:188-226](), [astrbot/core/agent/message.py:19-143]()

---

## LLMResponse

`LLMResponse` models the structured return value produced by chat completions, containing text outputs, reasoning traces, token usage, and tool invocation demands [astrbot/core/provider/entities.py:259]().

### Content and Reasoning Parts

Message segments inherit from `ContentPart` [astrbot/core/agent/message.py:19]():
*   **TextPart:** Standard textual response segment [astrbot/core/agent/message.py:80]().
*   **ThinkPart:** Encapsulates internal Chain-of-Thought reasoning (e.g., DeepSeek R1 models) [astrbot/core/agent/message.py:90-110]().
*   **ImageURLPart / AudioURLPart:** Multimodal response components [astrbot/core/agent/message.py:112-141]().

Provider adapters extract reasoning streams via provider-specific fields:
*   **OpenAI/Official:** Extracted via `reasoning_content` in completion chunks [astrbot/core/provider/sources/openai_source.py:480-495]().
*   **Anthropic:** Configured via `anth_thinking_config` and parsed from `think` content blocks [astrbot/core/provider/sources/anthropic_source.py:97](), [astrbot/core/provider/sources/anthropic_source.py:183-186]().
*   **Gemini:** Mapped from response parts into `LLMResponse.reasoning_content` [astrbot/core/provider/sources/gemini_source.py:330-335]().

### Tool Call Handling

When model output requests tool execution, providers populate `tools_call_args`, `tools_call_name`, and `tools_call_ids` within `LLMResponse` [astrbot/core/provider/entities.py:268-270](). These mirror `ToolCall` and `FunctionBody` definitions [astrbot/core/agent/message.py:144-170]().

**Sources:** [astrbot/core/provider/entities.py:259-407](), [astrbot/core/agent/message.py:19-170](), [astrbot/core/provider/sources/openai_source.py:480-495](), [astrbot/core/provider/sources/anthropic_source.py:97](), [astrbot/core/provider/sources/anthropic_source.py:183-186](), [astrbot/core/provider/sources/gemini_source.py:330-335]()

---

## TokenUsage

`TokenUsage` tracks execution consumption metrics, separating cached and non-cached inputs [astrbot/core/provider/entities.py:227]().

| Field | Purpose |
|-------|---------|
| `input_other` | Non-cached input tokens [astrbot/core/provider/entities.py:228]() |
| `input_cached` | Cached input tokens [astrbot/core/provider/entities.py:230]() |
| `output` | Generated completion tokens [astrbot/core/provider/entities.py:232]() |

Mathematical operators `__add__` and `__sub__` are implemented for usage aggregation across multi-step agent loops [astrbot/core/provider/entities.py:244-256]().

**Sources:** [astrbot/core/provider/entities.py:227-257](), [astrbot/core/provider/sources/openai_source.py:16](), [astrbot/core/provider/sources/anthropic_source.py:11]()

---

## Message Format Conversion

AstrBot maintains a unified internal message representation (`Message` in `astrbot/core/agent/message.py`) supporting roles `system`, `user`, `assistant`, `tool`, and `_checkpoint` [astrbot/core/agent/message.py:195-204]().

### Tool Result Conversion Flow

The following diagram details how internal tool execution results map between `ToolCallsResult` and upstream API schemas, bridging natural language execution results to internal code entities.

Title: ToolResultConversionFlow
```mermaid
graph LR
subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
    ExecutionResult["ToolExecutionResult"]
end

subgraph CodeEntitySpace["CodeEntitySpace"]
    TCR["ToolCallsResult<br/>(astrbot/core/provider/entities.py:66)"]
    AMS["AssistantMessageSegment<br/>(astrbot/core/agent/message.py:17)"]
    TCMS["ToolCallMessageSegment<br/>(astrbot/core/agent/message.py:20)"]
    OpenAIOutput["to_openai_messages()<br/>(astrbot/core/provider/entities.py:74)"]
end

ExecutionResult -->|"wrapped_by"| TCR
TCR --> AMS
TCR --> TCMS
TCR --> OpenAIOutput
```

**Sources:** [astrbot/core/agent/message.py:17-20](), [astrbot/core/agent/message.py:195-206](), [astrbot/core/provider/entities.py:66-89](), [astrbot/core/provider/entites.py:1-19]()

---

## Provider Metadata

Provider metadata describes capabilities and initialization templates:
*   **ProviderMeta:** Identifies active provider instances via `id`, `model`, and adapter `type` [astrbot/core/provider/entities.py:38]().
*   **ProviderMetaData:** Registration structure containing `desc`, `default_config_tmpl`, and `cls_type` [astrbot/core/provider/entities.py:52-62]().
*   **ProviderType:** Enum covering `CHAT_COMPLETION`, `SPEECH_TO_TEXT`, `TEXT_TO_SPEECH`, `EMBEDDING`, and `RERANK` [astrbot/core/provider/entities.py:29-34]().

**Sources:** [astrbot/core/provider/entities.py:29-62]()

---

# Page: Context Management and Compression

# Context Management and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/context/compressor.py](astrbot/core/agent/context/compressor.py)
- [astrbot/core/agent/context/config.py](astrbot/core/agent/context/config.py)
- [astrbot/core/agent/context/manager.py](astrbot/core/agent/context/manager.py)
- [astrbot/core/agent/context/round_utils.py](astrbot/core/agent/context/round_utils.py)
- [astrbot/core/agent/message.py](astrbot/core/agent/message.py)
- [astrbot/core/db/migration/migra_3_to_4.py](astrbot/core/db/migration/migra_3_to_4.py)
- [astrbot/core/persona_mgr.py](astrbot/core/persona_mgr.py)
- [astrbot/core/pipeline/process_stage/follow_up.py](astrbot/core/pipeline/process_stage/follow_up.py)
- [astrbot/core/utils/active_event_registry.py](astrbot/core/utils/active_event_registry.py)
- [tests/agent/test_context_manager.py](tests/agent/test_context_manager.py)
- [tests/test_conversation_checkpoint.py](tests/test_conversation_checkpoint.py)
- [tests/unit/test_active_event_registry.py](tests/unit/test_active_event_registry.py)

</details>



## Purpose and Scope

This document explains how AstrBot manages conversation context when making LLM requests, including token tracking, context window limits, and strategies to handle long conversations. Context management ensures that message history stays within model token limits while preserving conversation coherence through truncation and LLM-based compression.

For information about the overall provider system architecture, see [5.1 Provider Architecture and Abstraction](). For details on how providers handle requests and responses, see [5.5 Request and Response Data Structures]().

Sources: `astrbot/core/agent/context/manager.py:10-82]()`, `astrbot/core/agent/context/config.py:12-36]()`

---

## Context Data Structures

### Message and Content Parts
The foundation of context management is the `Message` class and its associated `ContentPart` types. This structure allows for complex, multimodal conversations.

| Class | Description |
|-------|-------------|
| `Message` | Represents a single turn in a conversation with a `role` (system, user, assistant, tool, or `_checkpoint`) and `content`. [astrbot/core/agent/message.py:195-204]() |
| `TextPart` | A part of a message containing plain text. [astrbot/core/agent/message.py:80-88]() |
| `ThinkPart` | Represents "thinking" process content, supporting merging for streaming responses. [astrbot/core/agent/message.py:90-99]() |
| `ImageURLPart` | Contains image data or URLs for multimodal input. [astrbot/core/agent/message.py:112-126]() |
| `AudioURLPart` | Contains audio data or URLs for multimodal input. [astrbot/core/agent/message.py:128-141]() |
| `ToolCall` | Represents a request from the assistant to execute a specific function. [astrbot/core/agent/message.py:144-178]() |
| `CheckpointData` | Internal data for linking LLM turns to platform history via `_checkpoint` roles. [astrbot/core/agent/message.py:186-190]() |

Sources: `astrbot/core/agent/message.py:19-212]()`

### Token Tracking and Estimation

AstrBot uses token management components to track limits and trigger compression.

#### TokenCounter and Estimation
The `TokenCounter` protocol and `EstimateTokenCounter` class provide character-based or estimator-based token counting to trigger compression before hitting API limits. The `ContextManager` relies on `self.token_counter.count_tokens(...)` to evaluate the total token size against `ContextConfig.max_context_tokens`.

Sources: `astrbot/core/agent/context/manager.py:28-71]()`, `astrbot/core/agent/context/config.py:12-36()`

---

## Context Assembly and Truncation Logic

### Context Management Flow
The `ContextManager` class coordinates processing by first enforcing turn limits (`enforce_max_turns`) and then applying token-based compression via `ContextCompressor` implementations.

Title: "Context Management and Code Entity Association"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg["User Input Message"]
        History["Conversation History (SQLite)"]
    end

    subgraph "CodeEntitySpace"
        CM["astrbot/core/agent/context/manager.py::ContextManager"]
        CFG["astrbot/core/agent/context/config.py::ContextConfig"]
        CT["astrbot/core/agent/context/truncator.py::ContextTruncator"]
        TC["astrbot/core/agent/context/token_counter.py::EstimateTokenCounter"]
        CP["astrbot/core/agent/context/compressor.py::ContextCompressor"]
        DB["astrbot/core/db/sqlite.py::SQLiteDatabase"]
    end

    UserMsg --> CM
    History -- "Load via DB" --> DB
    DB -- "Conversation" --> CM
    CFG -- "ContextConfig" --> CM
    CM -- "list[Message]" --> CT
    CM -- "count_tokens()" --> TC
    CM -- "should_compress?" --> CP
    CP -- "compress()" --> CM
```
Sources: `astrbot/core/agent/context/manager.py:10-82]`, `astrbot/core/agent/context/config.py:12-36()`

---

## Compression Strategies

### Context Preparation Flow
The `ContextManager` follows a strict sequence to ensure the LLM request stays within bounds while preserving useful information.

Title: "Context Manager Processing Sequence"
```mermaid
sequenceDiagram
    participant Caller as "Caller/Agent"
    participant CM as "astrbot/core/agent/context/manager.py::ContextManager"
    participant CT as "astrbot/core/agent/context/truncator.py::ContextTruncator"
    participant TC as "astrbot/core/agent/context/token_counter.py::EstimateTokenCounter"
    participant Compressor as "astrbot/core/agent/context/compressor.py::ContextCompressor"

    Caller->>CM: "process(messages)"
    CM->>CT: "truncate_by_turns()"
    CT-->>CM: "turn_truncated_list"
    CM->>TC: "count_tokens(messages)"
    TC-->>CM: "total_tokens"
    alt "total_tokens > limit"
        CM->>Compressor: "should_compress()"
        Compressor-->>CM: "True"
        CM->>Compressor: "__call__(messages)"
        Note over Compressor: "LLMSummaryCompressor or TruncateByTurnsCompressor"
        Compressor-->>CM: "compressed_messages"
        CM->>TC: "count_tokens(compressed_messages)"
        TC-->>CM: "compressed_tokens"
        alt "compressed_tokens still > limit"
            CM->>CT: "truncate_by_halving()"
            CT-->>CM: "final_truncated_messages"
        end
    end
    CM-->>Caller: "final_message_list"
```
Sources: `astrbot/core/agent/context/manager.py:45-121]()`, `astrbot/core/agent/context/compressor.py:27-102()`

### LLM-Based Compression
The `LLMSummaryCompressor` uses a secondary LLM call to summarize conversation history when token usage exceeds `compression_threshold`.
- **Recent Preservation**: It splits rounds into summarized history and exact recent context using `keep_recent_ratio`.
- **Task Continuation**: Appends a task continuation instruction to preserve progress state.

Sources: `astrbot/core/agent/context/compressor.py:115-191]()`

---

## Implementation Details

### Checkpoint System
AstrBot uses a `_checkpoint` role to synchronize LLM context with platform-specific message history.
- **Binding**: `bind_checkpoint_messages` links history entries to subsequent messages.
- **Sanitization**: Internal `_checkpoint` messages are stripped before sending to providers via `_ensure_message_to_dicts`.

Sources: `astrbot/core/agent/message.py:186-204]()`, `tests/test_conversation_checkpoint.py:61-94()`

Title: "Checkpoint and Context Lifecycle"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PlatMsg["Platform Message History"]
        LLMTurn["LLM Interaction Turn"]
    end

    subgraph "CodeEntitySpace"
        Msg["astrbot/core/agent/message.py::Message"]
        Chk["astrbot/core/agent/message.py::CheckpointData"]
        TestCP["tests/test_conversation_checkpoint.py::bind_checkpoint_messages"]
    end

    PlatMsg --> Msg
    LLMTurn --> Chk
    Chk --> Msg
    Msg --> TestCP
```
Sources: `astrbot/core/agent/message.py:186-204]()`, `tests/test_conversation_checkpoint.py:61-94()`

---

# Page: Streaming Response Handling

# Streaming Response Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/response.py](astrbot/core/agent/response.py)
- [astrbot/core/agent/runners/tool_loop_agent_runner.py](astrbot/core/agent/runners/tool_loop_agent_runner.py)
- [astrbot/core/astr_agent_run_util.py](astrbot/core/astr_agent_run_util.py)
- [astrbot/core/pipeline/process_stage/method/agent_request.py](astrbot/core/pipeline/process_stage/method/agent_request.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py)
- [astrbot/core/pipeline/process_stage/stage.py](astrbot/core/pipeline/process_stage/stage.py)
- [dashboard/src/components/chat/Chat.vue](dashboard/src/components/chat/Chat.vue)
- [dashboard/src/components/chat/ChatInput.vue](dashboard/src/components/chat/ChatInput.vue)
- [dashboard/src/components/chat/ChatMessageList.vue](dashboard/src/components/chat/ChatMessageList.vue)
- [dashboard/src/components/chat/MessageList.vue](dashboard/src/components/chat/MessageList.vue)
- [dashboard/src/components/chat/StandaloneChat.vue](dashboard/src/components/chat/StandaloneChat.vue)
- [dashboard/src/composables/useMessages.ts](dashboard/src/composables/useMessages.ts)
- [dashboard/src/i18n/locales/en-US/features/chat.json](dashboard/src/i18n/locales/en-US/features/chat.json)
- [dashboard/src/i18n/locales/ru-RU/features/chat.json](dashboard/src/i18n/locales/ru-RU/features/chat.json)
- [dashboard/src/i18n/locales/zh-CN/features/chat.json](dashboard/src/i18n/locales/zh-CN/features/chat.json)
- [tests/test_astr_agent_run_util.py](tests/test_astr_agent_run_util.py)
- [tests/test_tool_loop_agent_runner.py](tests/test_tool_loop_agent_runner.py)

</details>



## Purpose and Scope

This document details the streaming response mechanism in AstrBot's pipeline, provider abstraction layers, and dashboard frontend interfaces. Streaming enables token-by-token delivery of LLM responses to significantly reduce perceived latency, forwarding response text incrementally as models generate completion tokens instead of waiting for full generation cycles.

For related messaging data structures, see **3.1 Message Data Structures**. For final delivery stage handling, see **3.6 Response Stage and Message Sending**.

Sources: `[astrbot/core/provider/provider.py:135-172]()`, `[astrbot/core/provider/entities.py:1-25]()`, `[dashboard/src/composables/useMessages.ts:1-17]()`

---

## Streaming Architecture and Data Flow

The streaming system relies on Python's `AsyncGenerator` pattern to yield response chunks (`LLMResponse`) as they stream from upstream LLM services. The execution loop coordinates between `ToolLoopAgentRunner` and the active `Provider` implementation.

The following diagram maps high-level streaming concepts (Natural Language Space) to the concrete classes and functions executing the streaming loop (Code Entity Space).

"Streaming Architecture Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        StreamInit["Global Streaming Toggle"]
        AgentLoop["Agent Step Loop"]
        ChunkDelivery["Incremental Text Yielding"]
    end

    subgraph "CodeEntitySpace"
        InternalSubStage["InternalAgentSubStage<br/>internal.py"]
        ToolRunner["ToolLoopAgentRunner<br/>tool_loop_agent_runner.py"]
        ProviderBase["Provider.text_chat_stream<br/>provider.py"]
        LLMResp["LLMResponse<br/>entities.py"]
    end

    StreamInit --> InternalSubStage
    AgentLoop --> ToolRunner
    ChunkDelivery --> ProviderBase
    ToolRunner -- "calls" --> ProviderBase
    ProviderBase -- "yields" --> LLMResp
    LLMResp -- "propagates to" --> InternalSubStage
```
Sources: `[astrbot/core/provider/provider.py:135-149]()`, `[astrbot/core/provider/entities.py:1-25]()`, `[astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:60-75]()`

---

## Pipeline Processing Logic and Provider Integration

Streaming impacts how the message pipeline handles results and how providers implement incremental parsing.

* **`Provider`**: Declares the abstract `text_chat_stream()` method, returning an `AsyncGenerator[LLMResponse, None]` [astrbot/core/provider/provider.py:135-149]().
* **`LLMResponse`**: The standard data container for provider outputs, supporting partial completion texts, tool call payloads, and token consumption metrics [astrbot/core/provider/entities.py:1-30]().
* **Provider Implementations**:
  * **OpenAI (`ProviderProviderOpenAIOfficial`)**: Consumes `AsyncOpenAI` stream chunks (`ChatCompletionChunk`), extracting `delta.content` and reasoning data [astrbot/core/provider/sources/openai_source.py:11-16]().
  * **Gemini (`ProviderGoogleGenAI`)**: Integrates with the `google.genai` client, validating streaming responses and managing multi-modal fallback conditions [astrbot/core/provider/sources/gemini_source.py:170-182]().
  * **Anthropic (`ProviderAnthropic`)**: Uses `AsyncAnthropic` client blocks to stream structured text deltas and usage metadata [astrbot/core/provider/sources/anthropic_source.py:8-11]().

Sources: `[astrbot/core/provider/provider.py:135-149]()`, `[astrbot/core/provider/entities.py:1-30]()`, `[astrbot/core/provider/sources/openai_source.py:11-16]()`, `[astrbot/core/provider/sources/gemini_source.py:170-182]`, `[astrbot/core/provider/sources/anthropic_source.py:8-11]()`

---

## Platform-Specific Streaming Modes and Frontend Transport

AstrBot supports multiple transport and streaming modes depending on whether messages are routed to instant messaging platforms or the built-in Dashboard Web Chat (`ChatUI`).

* **Frontend Transport Modes**: The dashboard UI supports both Server-Sent Events (`sse`) and `websocket` transport modes configured via `useMessages` [dashboard/src/composables/useMessages.ts:1-16]() and `ChatSettingsDialog.vue`.
* **Agent Utility Integration**: `run_agent` inspects streaming states and intermediate message buffers, conditionally routing chunked events or batching outputs for platform sinks [astrbot/core/astr_agent_run_util.py:90-132]().

The diagram below maps platform transport concepts to their underlying code implementations.

"Platform and Frontend Transport Code Mapping"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TransportMode["SSE vs WebSocket Transport"]
        FrontendStream["ChatUI Streaming Update"]
    end

    subgraph "CodeEntitySpace"
        UseMessages["useMessages<br/>useMessages.ts"]
        RunAgent["run_agent<br/>astr_agent_run_util.py"]
        ChatApi["chatApi<br/>v1.ts"]
    end

    TransportMode --> UseMessages
    FrontendStream --> UseMessages
    UseMessages --> ChatApi
    ChatApi --> RunAgent
```
Sources: `[dashboard/src/composables/useMessages.ts:1-17]()`, `[astrbot/core/astr_agent_run_util.py:90-132]()`

---

## Tool Execution, Reasoning, and Error Handling in Streams

Streaming introduces complex state management when handling tool invocation deltas, thinking/reasoning segments, and transient network errors.

| Feature / Concept | Implementation Behavior | File Reference |
|-------------------|-------------------------|----------------|
| **Tool Call Detection** | Providers parse tool call argument deltas incrementally from stream chunks. | `[astrbot/core/provider/sources/openai_source.py:11-16]()` |
| **Reasoning Content** | Separate parsing and handling for model thinking blocks via reasoning extractors. | `[astrbot/core/provider/sources/openai_source.py:11-16]`, `[astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:100-103]()` |
| **Thinking Budget** | Anthropic supports configurable token budgets for streaming thinking tokens (`budget_tokens`). | `[astrbot/core/provider/sources/anthropic_source.py:153-167]()` |
| **Safety Filtering** | Gemini provider applies safety threshold filters dynamically during stream iterations. | `[astrbot/core/provider/sources/gemini_source.py:118-130]()` |
| **Retry Integration** | Streams are wrapped with tenacity retry decorators (`retry_provider_request`) to handle dropouts. | `[astrbot/core/provider/sources/openai_source.py:43-45]`, `[astrbot/core/provider/sources/anthropic_source.py:30-31]()` |

Sources: `[astrbot/core/provider/sources/openai_source.py:11-45]()`, `[astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:100-103]()`, `[astrbot/core/provider/sources/anthropic_source.py:30-167]()`, `[astrbot/core/provider/sources/gemini_source.py:118-130]()`

---

# Page: Error Handling and Retry Logic

# Error Handling and Retry Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/entities.py](astrbot/core/provider/entities.py)
- [astrbot/core/provider/provider.py](astrbot/core/provider/provider.py)
- [astrbot/core/provider/sources/anthropic_source.py](astrbot/core/provider/sources/anthropic_source.py)
- [astrbot/core/provider/sources/gemini_source.py](astrbot/core/provider/sources/gemini_source.py)
- [astrbot/core/provider/sources/openai_source.py](astrbot/core/provider/sources/openai_source.py)
- [astrbot/core/provider/sources/zhipu_source.py](astrbot/core/provider/sources/zhipu_source.py)
- [astrbot/core/utils/network_utils.py](astrbot/core/utils/network_utils.py)
- [tests/test_anthropic_kimi_code_provider.py](tests/test_anthropic_kimi_code_provider.py)
- [tests/test_gemini_source.py](tests/test_gemini_source.py)
- [tests/test_openai_source.py](tests/test_openai_source.py)
- [tests/unit/test_network_utils.py](tests/unit/test_network_utils.py)

</details>



This document details the error handling, automatic retry mechanisms, API key rotation, context window recovery, and network resilience strategies implemented across AstrBot's LLM provider system and agent execution runners.

For information on the core provider abstraction layer, consult [5.1 Provider Architecture and Abstraction](). For details on how SSE streams process chunks, see [5.7 Streaming Response Handling]().

## Overview

AstrBot's provider architecture utilizes a multi-layered resilience model designed to intercept transient failures, rate limits, and network anomalies before they disrupt user interactions:

- **Configurable Request Retry**: Centralized retry functions like `retry_provider_request` in `astrbot/core/provider/sources/request_retry.py` handle transient API invocation errors with exponential backoff. [astrbot/core/provider/sources/openai_source.py:44-45]()
- **API Key Rotation**: When rate limit exceptions (`429`) or invalid key notices occur, providers such as `ProviderGoogleGenAI` and `ProviderOpenAIOfficial` dynamically rotate keys from the available pool. [astrbot/core/provider/sources/gemini_source.py:131-151](), [astrbot/core/provider/provider.py:81-84]()
- **Context Window Management**: Automatic truncation via `Provider.pop_record()` mitigates context length overflow errors. [astrbot/core/provider/provider.py:174-187]()
- **Feature Fallback**: Graceful degradation when models lack support for multimodal inputs (e.g., removing image parts on moderation failures via `_is_content_moderated_upload_error()`). [astrbot/core/provider/sources/openai_source.py:121-134]()
- **Network Resilience**: Using `is_connection_error()` and `log_connection_failure()` from `astrbot/core/utils/network_utils.py` to isolate connectivity issues from application errors. [astrbot/core/utils/network_utils.py:14-89]()

**Sources**: [astrbot/core/provider/sources/openai_source.py:44-45](), [astrbot/core/provider/sources/gemini_source.py:131-151](), [astrbot/core/provider/provider.py:81-187](), [astrbot/core/utils/network_utils.py:14-89]()

## Retry Loop Architecture and Request Execution

Provider implementations such as `ProviderOpenAIOfficial` [astrbot/core/provider/sources/openai_source.py:51]() and `ProviderGoogleGenAI` [astrbot/core/provider/sources/gemini_source.py:46]() rely on structured query wrappers that catch exceptions, evaluate recoverability, and re-attempt requests up to `request_max_retries` [astrbot/core/provider/provider.py:109-124]().

Title: "Provider Request Execution and Retry Flow mapping code entities"
```mermaid
flowchart TD
    Start["Provider.text_chat()"] --> InitRetry["Initialize retry state<br/>keys = self.get_keys()<br/>chosen_key = api_keys[0]"]
    InitRetry --> TryQuery["Execute _query() or _query_stream()"]
    
    TryQuery -->|Success| ReturnResponse["Return LLMResponse"]
    TryQuery -->|Exception| CatchError["Catch exception in _handle_api_error() or retry_provider_request"]
    
    CatchError --> CheckRecoverable{"Is Recoverable?<br/>(429 / ConnectionError / Moderation)"}
    CatchError --> CheckConn["network_utils.is_connection_error(e)"]
    CheckRecoverable -->|Yes| MutatePayload["Modify request state<br/>- Rotate API key via self.set_key()<br/>- Pop conversation record via pop_record()<br/>- Strip unsupported modalities"]
    CheckRecoverable -->|No| RaiseFatal["Raise original exception"]
    
    MutatePayload --> CheckAttemptLimit{"retry_cnt < request_max_retries?"}
    CheckAttemptLimit -->|Yes| BackoffSleep["await asyncio.sleep(1)<br/>or exponential backoff"]
    BackoffSleep --> TryQuery
    CheckAttemptLimit -->|No| RaiseMaxRetries["Raise last caught exception"]
    
    ReturnResponse --> End["End"]
    RaiseFatal --> End
    RaiseMaxRetries --> End
```

**Sources**: [astrbot/core/provider/provider.py:109-124](), [astrbot/core/provider/sources/openai_source.py:51-134](), [astrbot/core/provider/sources/gemini_source.py:131-158](), [astrbot/core/utils/network_utils.py:14-51]()

## API Key Rotation

When rate limit indicators (`429` status codes, quota errors, or invalid key messages) are caught by provider error handlers, adapters remove the offending key from the active pool and select a replacement.

- **`ProviderGoogleGenAI._handle_api_error()`**: Inspects `e.code == 429` or checks `e.message` for key validation errors. It removes the active key from `keys`, picks a random remaining key, and re-initializes the client via `self.set_key()`. [astrbot/core/provider/sources/gemini_source.py:131-151]()
- **`ProviderOpenAIOfficial`**: Evaluates error bodies and response objects using `_extract_error_text_candidates()` to identify quota exhaustion or key revocation patterns. [astrbot/core/provider/sources/openai_source.py:83-119]()

**Sources**: [astrbot/core/provider/sources/gemini_source.py:131-151](), [astrbot/core/provider/sources/openai_source.py:83-119]()

## Context Window Overflow Handling

When models indicate that context length limits have been breached, AstrBot prunes historical messages or conversation state.

- **`Provider.pop_record()`**: Removes the oldest non-system User-Assistant turn pair from the context list. [astrbot/core/provider/provider.py:174-187]()

**Sources**: [astrbot/core/provider/provider.py:174-187]()

## Feature Compatibility Fallback

Providers degrade gracefully when specific features or modalities are rejected by downstream APIs:
- **Image Moderation Fallback**: `ProviderOpenAIOfficial` detects image moderation error patterns via `_is_content_moderated_upload_error()` and strips problematic image parts from the payload on retry. [astrbot/core/provider/sources/openai_source.py:121-134]()
- **Streaming Vision Constraint**: `ProviderGoogleGenAI._prepare_query_config()` forces a fallback from `IMAGE` to `TEXT` modality if streaming response mode is active. [astrbot/core/provider/sources/gemini_source.py:174-181]()

**Sources**: [astrbot/core/provider/sources/openai_source.py:121-134](), [astrbot/core/provider/sources/gemini_source.py:174-181]()

## Empty Output Handling

If an LLM response contains no text, reasoning content, or tool calls, providers raise an `EmptyModelOutputError`. [astrbot/core/provider/sources/anthropic_source.py:41-55]()
- **`ProviderAnthropic._ensure_usable_response()`**: Validates that `llm_response` contains text, reasoning, or tool output, raising `EmptyModelOutputError` otherwise. [astrbot/core/provider/sources/anthropic_source.py:41-55]()
- **`ProviderGoogleGenAI`**: Also defines `_ensure_usable_response()` to guard against empty model generations. [tests/test_gemini_source.py:149-158]()

**Sources**: [astrbot/core/provider/sources/anthropic_source.py:41-55](), [tests/test_gemini_source.py:149-158]()

## Network Error Handling and Proxy Configuration

The system uses utility functions in `astrbot/core/utils/network_utils.py` to classify connection errors via `is_connection_error()` and instantiate proxy-aware HTTP clients (`httpx.AsyncClient`) via `create_proxy_client()`.

Title: "Network Resilience and Client Initialization Code Bridge"
```mermaid
flowchart LR
    ProviderAnthropic["ProviderAnthropic / ProviderGoogleGenAI"] -->|"calls _create_http_client()"| NetworkUtils["network_utils.create_proxy_client()"]
    NetworkUtils -->|"invokes"| HttpxClient["httpx.AsyncClient"]
    HttpxClient -->|"applies"| ProxySettings["Proxy URL & _SYSTEM_SSL_CTX"]
    
    AnyException["Network Exception Occurs"] --> IsConnErr["network_utils.is_connection_error(exc)"]
    IsConnErr -->|"True"| LogFailure["network_utils.log_connection_failure()"]
```

**Sources**: [astrbot/core/utils/network_utils.py:14-126](), [astrbot/core/provider/sources/anthropic_source.py:119-151]()

---

# Page: Agent System and Tool Execution

# Agent System and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



The Agent System is AstrBot's core capability for agentic AI interactions, enabling iterative tool calling, function execution, and complex task completion through LLM-driven decision making. This parent page provides a high-level overview of the agent runner architecture, tool registration, MCP integration, agent iteration loops, and specialized execution subsystems. 

For detailed technical implementations, see the child sections linked below. For information about LLM provider integration, see [LLM Provider System](#5). For plugin development and tool registration from plugins, see [Plugin System (Stars)](#7).

---

## Agent Architecture and Configuration

The agent system is initialized and configured via `MainAgentBuildConfig`, which defines parameters such as tool timeouts, sandbox runtime configurations, context compression strategies, and safety modes [astrbot/core/astr_main_agent.py:160-193](). The `InternalAgentSubStage` resolves these configurations from the system settings and constructs the execution environment [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](). Agent runners handle the underlying iteration loops, bridging raw message events to structured LLM request-response cycles [astrbot/core/astr_agent_run_util.py]().

**Agent Execution and Pipeline Bridging**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserMessage["User Message Input"]
        PersonaPrompt["Personality & System Prompts"]
    end

    subgraph "Code Entity Space: Pipeline"
        AstrMessageEvent["AstrMessageEvent"]
        ProcessStage["ProcessStage"]
        InternalAgentSubStage["InternalAgentSubStage"]
    end

    subgraph "Code Entity Space: Agent Core"
        MainAgentBuildConfig["MainAgentBuildConfig"]
        AgentRunner["AgentRunner"]
        ToolLoopAgentRunner["ToolLoopAgentRunner"]
    end

    UserMessage --> AstrMessageEvent
    AstrMessageEvent --> ProcessStage
    ProcessStage --> InternalAgentSubStage
    InternalAgentSubStage --> MainAgentBuildConfig
    MainAgentBuildConfig --> AgentRunner
    AgentRunner --> ToolLoopAgentRunner
    PersonaPrompt -.->|"injects into"| MainAgentBuildConfig
```
**Sources**: [astrbot/core/astr_main_agent.py:160-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_agent_run_util.py]()

For details, see [Agent Architecture and Configuration](#6.1).

---

## Function Tool System

Tools available to agents are encapsulated within `ToolSet` collections [astrbot/core/agent/tool.py]() and managed by `FunctionToolManager`. The system categorizes capabilities into local function tools (`FunctionTool`), Model Context Protocol integrations (`MCPTool`), and subagent delegation (`HandoffTool`) [astrbot/core/astr_agent_tool_exec.py:133-189](). Execution is dispatched through `FunctionToolExecutor`, which handles asynchronous invocation, argument parsing, and permission gating [astrbot/core/astr_agent_tool_exec.py:58-189](). Built-in tools for web search, knowledge base retrieval, and cron task scheduling are automatically registered into the runtime context [astrbot/core/astr_main_agent.py:53-91]().

**Tool Management and Execution Routing**
```mermaid
graph LR
    subgraph "Natural Language Space"
        LLMToolCall["LLM Tool Call Request"]
    end

    subgraph "Code Entity Space: Tool Definitions"
        ToolSet["ToolSet"]
        FunctionTool["FunctionTool"]
        MCPTool["MCPTool"]
        HandoffTool["HandoffTool"]
    end

    subgraph "Code Entity Space: Execution"
        FunctionToolManager["FunctionToolManager"]
        FunctionToolExecutor["FunctionToolExecutor"]
    end

    LLMToolCall --> FunctionToolExecutor
    FunctionToolManager -->|"registers"| ToolSet
    ToolSet -->|"contains"| FunctionTool
    ToolSet -->|"contains"| MCPTool
    ToolSet -->|"contains"| HandoffTool
    FunctionToolExecutor -->|"invokes"| FunctionTool
    FunctionToolExecutor -->|"invokes"| MCPTool
    FunctionToolExecutor -->|"invokes"| HandoffTool
```
**Sources**: [astrbot/core/astr_main_agent.py:53-91](), [astrbot/core/astr_agent_tool_exec.py:58-189]()

For details, see [Function Tool System](#6.2).

---

## MCP Server Integration

AstrBot supports the Model Context Protocol (MCP) to extend agent functionality via external servers. The `MCPClient` manages connection lifecycles, while `MCPTool` instances wrap remote tool declarations into a format compatible with `ToolSet` [astrbot/core/astr_main_agent.py:16-16](). The framework handles tool name sanitization to prevent schema validation errors across different LLM provider backends.

**Sources**: [astrbot/core/astr_main_agent.py:16-16]()

For details, see [MCP Server Integration](#6.3).

---

## Tool Call Format and Execution

The execution engine translates provider-specific tool schemas and handles multi-turn response processing. To prevent infinite agent loops, `ToolLoopAgentRunner` tracks execution step counts via `max_agent_step` thresholds and detects consecutive duplicate tool calls. Timeouts are enforced via `tool_call_timeout` settings defined in `MainAgentBuildConfig` [astrbot/core/astr_main_agent.py:165-169]().

**Sources**: [astrbot/core/astr_main_agent.py:165-169]()

For details, see [Tool Call Format and Execution](#6.4).

---

## Agent Sandbox and Computer Use

For advanced agentic tasks, AstrBot provides containerized or local sandbox environments supporting "Computer Use" capabilities. Managed shell execution sessions (`_LocalShellSession`) handle persistent state, stream incremental command output, and isolate processes by user origin [astrbot/core/computer/booters/local.py:100-120](). Platform-specific shell resolution ensures Windows environments default to PowerShell while POSIX systems utilize standard shells [astrbot/core/computer/booters/local.py:56-59]().

**Sources**: [astrbot/core/computer/booters/local.py:56-120](), [astrbot/core/tools/computer_tools/shell.py:61-132]()

For details, see [Agent Sandbox and Computer Use](#6.5).

---

## Context API for Tool Development

Plugins interact with the agent system via the `Context` API, allowing custom extensions to register dynamic tools, manipulate session memory, and bind event handlers directly into the underlying `FunctionToolManager` [astrbot/core/star/context.py]().

**Sources**: [astrbot/core/star/context.py]()

For details, see [Context API for Tool Development](#6.6).

---

## Agent Execution and Iteration

The core execution loop is handled by agent runners that continuously orchestrate LLM inference, parse tool calls, execute actions via `FunctionToolExecutor`, and feed results back into the conversation context until task completion or step limit exhaustion [astrbot/core/astr_agent_run_util.py]().

**Sources**: [astrbot/core/astr_agent_run_util.py]()

For details, see [Agent Execution and Iteration](#6.7).

---

## Third-Party Agent Runners

AstrBot supports delegating agent execution workflows to external hosted platforms, including Dify, Coze, Dashscope, and DeerFlow, through dedicated integration sub-stages [astrbot/core/config/agent_runner.py:6-8]() [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py]().

**Sources**: [astrbot/core/config/agent_runner.py:6-8]()

For details, see [Third-Party Agent Runners](#6.8).

---

## Skills System

The Skills System enables agents to acquire and execute reusable capability packages. `SkillManager` processes local skill definitions, builds dynamic prompt insertions, and supports lifecycle operations such as candidate evaluation and release promotion [astrbot/core/astr_main_agent.py:45-81]().

**Sources**: [astrbot/core/astr_main_agent.py:45-81]()

For details, see [Skills System](#6.9).

---

## Child Pages

- [Agent Architecture and Configuration](#6.1) — Explain `MainAgentBuildConfig`, agent runners, and the agent building pipeline.
- [Function Tool System](#6.2) — Document `FunctionTool`, `ToolSet`, `FunctionToolManager`, and tool registration.
- [MCP Server Integration](#6.3) — Cover `MCPClient`, MCP server configuration, connection transports, and `MCPTool` name sanitization.
- [Tool Call Format and Execution](#6.4) — Detail tool schemas for different providers, execution flow, and timeout handling.
- [Agent Sandbox and Computer Use](#6.5) — Explain sandbox environments, computer use tools, managed local shell sessions, and skill execution.
- [Context API for Tool Development](#6.6) — Document how plugins use `Context` to register and manage tools.
- [Agent Execution and Iteration](#6.7) — Cover the agent loop, multi-turn tool calling, `max_agent_step` limits, streaming stats, and cancellation.
- [Third-Party Agent Runners](#6.8) — Document Dify, Coze, Dashscope, and DeerFlow agent runner integrations.
- [Skills System](#6.9) — Cover local skills, Neo Skills platform, promotion workflow, synchronization, and built-in skills.

---

# Page: Agent Architecture and Configuration

# Agent Architecture and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)

</details>



## Purpose and Scope

This page documents the agent execution architecture in AstrBot, focusing on the `MainAgentBuildConfig` configuration structure, the agent runner lifecycle (`BaseAgentRunner`), and the agent building pipeline (`InternalAgentSubStage` and `build_main_agent`) [astrbot/core/astr_main_agent.py:161-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/agent/runners/base.py:22-60]().

---

## 1. Agent System Overview and Initialization

The agent system in AstrBot orchestrates LLM interactions with tool calling capabilities. The architecture separates agent configuration from execution, allowing flexible runtime behavior while maintaining clean separation of concerns between the messaging pipeline, the LLM provider, and the execution logic.

The following diagram bridges natural language inputs and operational intents to their concrete code entities within the pipeline and agent builder.

Title: Agent Initialization and Execution Pipeline
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL1["Incoming User Message Event"]
        NL2["Scheduled Cron / Background Wakeup"]
    end

    subgraph "Code_Entity_Space"
        PS["ProcessStage"]
        IAS["InternalAgentSubStage"]
        BMA["build_main_agent"]
        MABC["MainAgentBuildConfig"]
        TLAR["ToolLoopAgentRunner"]
        RUN["run_agent / run_live_agent"]
    end

    NL1 -->|dispatched_to| PS
    NL2 -->|dispatched_to| PS
    PS -->|delegates_to| IAS[astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136]()
    IAS -->|builds_config_via| MABC[astrbot/core/astr_main_agent.py:161-193]()
    IAS -->|invokes| BMA[astrbot/core/astr_main_agent.py:20-21]()
    BMA -->|instantiates| TLAR[astrbot/core/astr_agent_run_util.py:23-23]()
    IAS -->|executes_via| RUN[astrbot/core/astr_agent_run_util.py:115-123]()
```

Sources: [astrbot/core/astr_main_agent.py:20-21, 161-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:54-136](), [astrbot/core/astr_agent_run_util.py:23-23, 115-123]()

---

## 2. MainAgentBuildConfig

`MainAgentBuildConfig` is a dataclass that encapsulates all configuration parameters required to construct and run the main AI agent [astrbot/core/astr_main_agent.py:161-193](). These configurations are mapped from `provider_settings` and `agent_runner` configurations during the initialization of `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:113-136]().

### Configuration Parameters

| Parameter | Type | Description |
|---|---|---|
| `tool_call_timeout` | `int` | Timeout in seconds for a single tool execution before a timeout result is returned [astrbot/core/astr_main_agent.py:165-169]() |
| `tool_schema_mode` | `str` | Schema formatting mode (`full` or `skills-like`) [astrbot/core/astr_main_agent.py:170-171]() |
| `provider_wake_prefix` | `str` | Optional wake prefix; messages must start with this prefix to trigger the agent [astrbot/core/astr_main_agent.py:172-174]() |
| `streaming_response` | `bool` | Whether to stream responses via Server-Sent Events (SSE) [astrbot/core/astr_main_agent.py:175-176]() |
| `sanitize_context_by_modalities` | `bool` | Removes unsupported message modalities (e.g. images) from context per provider capabilities [astrbot/core/astr_main_agent.py:177-179]() |
| `kb_agentic_mode` | `bool` | Enables agentic mode for knowledge base retrieval, injecting dynamic RAG query tools [astrbot/core/astr_main_agent.py:180-182]() |
| `file_extract_enabled` | `bool` | Whether to enable file content extraction for uploaded documents [astrbot/core/astr_main_agent.py:183-184]() |
| `context_limit_reached_strategy` | `str` | Strategy when context limits are reached (e.g., `truncate_by_turns`, `llm_compress`) [astrbot/core/astr_main_agent.py:189-190]() |

Sources: [astrbot/core/astr_main_agent.py:161-193](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:113-136]()

---

## 3. Agent Runner Architecture

All agent runners implement the abstract base class `BaseAgentRunner`, establishing a unified state machine and step-execution contract [astrbot/core/agent/runners/base.py:22-60]().

### Agent States and Lifecycle

The `AgentState` enum tracks the execution phases of an agent runner:
- `IDLE`: Initial state before execution starts [astrbot/core/agent/runners/base.py:16-16]()
- `RUNNING`: Actively processing LLM turns and tool executions [astrbot/core/agent/runners/base.py:17-17]()
- `DONE`: Task completed successfully [astrbot/core/agent/runners/base.py:18-18]()
- `ERROR`: Terminated due to unhandled exceptions or execution failures [astrbot/core/agent/runners/base.py:19-19]()

The core runner implementation manages context persistence, multi-turn tool execution loops, repetition detection, and follow-up message capture [astrbot/core/config/agent_runner.py:102-134]().

Sources: [astrbot/core/agent/runners/base.py:13-65](), [astrbot/core/config/agent_runner.py:102-134]()

---

## 4. Agent Building Pipeline

The agent building pipeline is triggered within `InternalAgentSubStage.initialize()` where configuration dictionaries from `astrbot_config` are resolved, normalized, and bound to `MainAgentBuildConfig` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:55-136](). 

Context compression settings are mapped via `resolve_context_compression_config()` to ensure chat, Cron job, and background-result wakeups share consistent truncation and compression thresholds [astrbot/core/config/agent_runner.py:102-134]().

Sources: [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:55-136](), [astrbot/core/config/agent_runner.py:102-134]()

---

## 5. Tool Execution and Pipeline Mapping

The `FunctionToolExecutor` class dispatches tool calls from the LLM to local functions, Model Context Protocol (MCP) servers, background tasks, or handoff subagents [astrbot/core/astr_agent_tool_exec.py:58-189]().

The following diagram maps natural language requests to their corresponding built-in tool execution classes.

Title: Tool Invocation and Execution Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["Search web for latest news"]
        NL2["Execute shell command"]
        NL3["Schedule a future task"]
    end

    subgraph "Code_Entity_Space"
        MABC["MainAgentBuildConfig"]
        FTE["FunctionToolExecutor"]
        WST["TavilyWebSearchTool"]
        EST["ExecuteShellTool"]
        FTT["FutureTaskTool"]
        LSC["LocalShellComponent"]
    end

    NL1 --> MABC
    NL2 --> MABC
    NL3 --> MABC
    MABC --> FTE
    FTE -->|Invoke_Search| WST[astrbot/core/astr_main_agent.py:92-102]()
    FTE -->|Invoke_Shell| EST[astrbot/core/astr_main_agent.py:63-63]()
    FTE -->|Invoke_Cron| FTT[astrbot/core/astr_main_agent.py:83-83]()
    EST -->|Managed_Session| LSC[astrbot/core/computer/booters/local.py:122-132]()
```

Sources: [astrbot/core/astr_main_agent.py:63-83, 92-102](), [astrbot/core/astr_agent_tool_exec.py:58-189](), [astrbot/core/computer/booters/local.py:122-132]()

---

## 6. Managed Shell Execution and Safety

Computer-use tools and shell runners utilize `LocalShellComponent` to manage interactive local shell executions [astrbot/core/computer/booters/local.py:122-132](). Key subsystems include:
- **Shell Resolution**: Automatically selects platform-appropriate shells (e.g., PowerShell Core `pwsh.exe` or Windows PowerShell `powershell.exe` on Windows) [astrbot/core/computer/booters/local.py:32-32]().
- **Command Filtering**: Validates commands against blocking patterns to prevent destructive operations [astrbot/core/computer/booters/local.py:34-48]().
- **Encoding Management**: Robustly decodes byte streams with fallback character sets (such as GBK on Windows locales) [astrbot/core/computer/booters/local.py:61-93]().

Sources: [astrbot/core/computer/booters/local.py:32-93, 122-132]()

---

# Page: Function Tool System

# Function Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/mcp_client.py](astrbot/core/agent/mcp_client.py)
- [astrbot/core/agent/tool.py](astrbot/core/agent/tool.py)
- [astrbot/core/astr_main_agent_resources.py](astrbot/core/astr_main_agent_resources.py)
- [astrbot/core/tools/message_tools.py](astrbot/core/tools/message_tools.py)
- [astrbot/core/tools/web_search_tools.py](astrbot/core/tools/web_search_tools.py)
- [dashboard/src/components/extension/McpServersSection.vue](dashboard/src/components/extension/McpServersSection.vue)
- [dashboard/src/components/extension/componentPanel/components/ToolTable.vue](dashboard/src/components/extension/componentPanel/components/ToolTable.vue)
- [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts](dashboard/src/components/extension/componentPanel/composables/useToolActions.ts)
- [dashboard/src/i18n/locales/en-US/features/tool-use.json](dashboard/src/i18n/locales/en-US/features/tool-use.json)
- [dashboard/src/i18n/locales/ru-RU/features/tool-use.json](dashboard/src/i18n/locales/ru-RU/features/tool-use.json)
- [dashboard/src/i18n/locales/zh-CN/features/tool-use.json](dashboard/src/i18n/locales/zh-CN/features/tool-use.json)
- [docs/en/community.md](docs/en/community.md)
- [docs/en/dev/star/plugin-publish.md](docs/en/dev/star/plugin-publish.md)
- [docs/en/use/websearch.md](docs/en/use/websearch.md)
- [docs/zh/community.md](docs/zh/community.md)
- [docs/zh/dev/star/plugin-publish.md](docs/zh/dev/star/plugin-publish.md)
- [docs/zh/use/websearch.md](docs/zh/use/websearch.md)
- [tests/test_computer_tool_permissions.py](tests/test_computer_tool_permissions.py)
- [tests/test_neo_skill_sync.py](tests/test_neo_skill_sync.py)
- [tests/test_neo_skill_tools.py](tests/test_neo_skill_tools.py)
- [tests/unit/test_mcp_client_schema.py](tests/unit/test_mcp_client_schema.py)
- [tests/unit/test_message_tools.py](tests/unit/test_message_tools.py)
- [tests/unit/test_tool_conflict_resolution.py](tests/unit/test_tool_conflict_resolution.py)
- [tests/unit/test_tool_google_schema.py](tests/unit/test_tool_google_schema.py)
- [tests/unit/test_web_search_tools.py](tests/unit/test_web_search_tools.py)

</details>



The Function Tool System provides a unified registry and abstraction layer for managing LLM-callable tools within AstrBot. It consolidates tools from multiple origins—including plugin functions via `Context.register_llm_tool`, Model Context Protocol (MCP) servers (`MCPClient`), built-in system utilities (`astrbot.core.tools.registry`), and managed computer use or web search tools—into a single interface (`FunctionToolManager`). It handles JSON Schema generation for diverse LLM provider formats and manages tool activation states and permissions.

**Sources:** [astrbot/core/agent/tool.py:19-75](), [astrbot/core/agent/tool.py:78-193]()

---

## Core Data Structures

### FunctionTool Class and ToolSchema

The `FunctionTool` class (`astrbot.core.agent.tool.FunctionTool`) represents a single callable tool along with its execution metadata, handler function, and schema, inheriting from `ToolSchema` (`astrbot/core/agent/tool.py:19-41]`).

Title: Function Tool Class Hierarchy bridging natural language definitions to Code Entities
```mermaid
classDiagram
    class ToolSchema {
        +str name
        +str description
        +dict parameters
        +validate_parameters()
    }

    class FunctionTool {
        +Callable handler
        +str handler_module_path
        +bool active
        +bool is_background_task
        +call(context, **kwargs)
    }

    class ToolSet {
        +list~FunctionTool~ tools
        +add_tool(tool)
        +remove_tool(name)
        +get_light_tool_set()
        +get_param_only_tool_set()
    }

    ToolSchema <|-- FunctionTool
    ToolSet o-- FunctionTool
```
**Sources:** [astrbot/core/agent/tool.py:19-75]()

**Key Fields and Methods:**
- `name`: Unique identifier string for the tool (`astrbot/core/agent/tool.py:23-24]`).
- `description`: Natural language summary exposed to the LLM (`astrbot/core/agent/tool.py:26-27]`).
- `parameters`: JSON Schema dictionary defining input arguments. Validated against the Draft 2020-12 meta-schema using `jsonschema` (`astrbot/core/agent/tool.py:29-37]`).
- `active`: Boolean flag determining whether the tool is included in runtime LLM requests (`astrbot/core/agent/tool.py:56-60]`).
- `handler`: Asynchronous callable or async generator implementing the tool behavior (`astrbot/core/agent/tool.py:44-48]`).
- `is_background_task`: Boolean flag indicating that the tool returns a task identifier immediately while executing asynchronously (`astrbot/core/agent/tool.py:61-65]`).

**Sources:** [astrbot/core/agent/tool.py:19-75]()

### ToolSet Class

The `ToolSet` class (`astrbot.core.agent.tool.ToolSet`) manages collections of `FunctionTool` instances and provides filtering or transformation methods (`astrbot/core/agent/tool.py:78-161`):
- `add_tool(tool)`: Adds a tool, resolving name collisions by preferring active tools or overwriting existing entries (`astrbot/core/agent/tool.py:91-107]`).
- `get_light_tool_set()`: Returns a tool set containing only names and descriptions without parameter details (`astrbot/core/agent/tool.py:121-139]`).
- `get_param_only_tool_set()`: Returns a tool set with names and parameters only, omitting descriptions (`astrbot/core/agent/tool.py:141-160]`).

**Sources:** [astrbot/core/agent/tool.py:78-161]()

---

## FunctionToolManager Architecture

The `FunctionToolManager` serves as the core aggregator and supervisor for all tool runtimes. It maintains central references to local, plugin-defined, built-in, and MCP-derived tools, and wraps execution flows with permission checks.

Title: Tool Registration and Schema Flow linking system components to code classes
```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        FuncList["ToolSet.tools: list[FunctionTool]"]
        MCPRuntime["MCPClient<br/>astrbot.core.agent.mcp_client"]
        PluginTools["PluginRegistration<br/>Context.register_llm_tool"]
        BuiltinTools["BuiltinToolsRegistry<br/>astrbot.core.tools.registry"]
        MessageTools["SendMessageToUserTool<br/>astrbot.core.tools.message_tools"]
        SearchTools["WebSearchTools<br/>astrbot.core.tools.web_search_tools"]
    end

    PluginTools -->|"Adds tool"| FuncList
    MCPRuntime -->|"Discovers tools"| FuncList
    BuiltinTools -->|"Registers builtin"| FuncList
    MessageTools -->|"Builtin tool"| FuncList
    SearchTools -->|"Builtin tool"| FuncList
```
**Sources:** [astrbot/core/agent/tool.py:78-109](), [astrbot/core/tools/message_tools.py:78-80](), [astrbot/core/tools/web_search_tools.py:16-27]()

---

## MCP Server Management and Security

### Initialization and Discovery
Model Context Protocol (MCP) servers are connected dynamically through `MCPClient` and related wrappers (`astrbot/core/agent/mcp_client.py:1-20]`).

Title: MCP Tool Discovery and Validation Flow
```mermaid
sequenceDiagram
    participant Admin as Dashboard / User
    participant CLI as MCPClient
    participant Val as validate_mcp_stdio_config()
    participant Srv as MCPServer

    Admin->>CLI: "Connect Server (Config)"
    CLI->>Val: "Validate stdio config or URL"
    alt Unsafe or Denied Command
        Val-->>CLI: "Raise ValueError"
        CLI-->>Admin: "Connection Refused"
    else Valid Configuration
        Val-->>CLI: "Pass"
        CLI->>Srv: "Establish connection (Stdio / SSE / HTTP)"
        Srv-->>CLI: "Return Tool Definitions"
    end
```
**Sources:** [astrbot/core/agent/mcp_client.py:124-236]()

### Stdio Safety and Validation
Local Stdio MCP transports enforce strict validation rules before spawning subprocesses via `validate_mcp_stdio_config` (`astrbot/core/agent/mcp_client.py:215-236]`):
- **Command Allowlist**: Only permitted command binaries (e.g., `python`, `python3`, `node`, `npx`, `uv`, `bun`, `deno`) are allowed by default (`astrbot/core/agent/mcp_client.py:28-44]`).
- **Denied Commands**: Destructive or interactive shell commands (such as `bash`, `sh`, `rm`, `sudo`, `ssh`, `curl`, `wget`) are explicitly blocked (`astrbot/core/agent/mcp_client.py:45-82]`).
- **Shell Metacharacters**: Commands containing shell escape characters like `;`, `&`, `|`, or `` ` `` are rejected (`astrbot/core/agent/mcp_client.py:224-225]`).
- **Inline Code Prevention**: Inline code execution flags (such as Python `-c` or Node `-e`) are prohibited (`astrbot/core/agent/mcp_client.py:175-197]`).
- **Docker Security**: Privileged flags and host network bindings are restricted (`astrbot/core/agent/mcp_client.py:198-212]`).

**Sources:** [astrbot/core/agent/mcp_client.py:28-236]()

---

## Built-in Tools and Utilities

AstrBot provides several built-in tool implementations that extend agent capabilities:

- **`SendMessageToUserTool`**: Defined in `astrbot/core/tools/message_tools.py`, this tool allows the agent to proactively send messages or media components (`plain`, `image`, `record`, `video`, `file`, `mention_user`) to users across specified sessions (`astrbot/core/tools/message_tools.py:78-135`). It validates local file access against workspace roots and temporary directories (`astrbot/core/tools/message_tools.py:35-48`).
- **Web Search Tools**: Defined in `astrbot/core/tools/web_search_tools.py`, these tools support providers like Tavily, Bocha, Brave, Firecrawl, Exa, and AnySearch (`astrbot/core/tools/web_search_tools.py:16-27`). They utilize concurrency-safe round-robin API key rotation via `_KeyRotator` to handle failovers across multiple keys (`astrbot/core/tools/web_search_tools.py:67-103`).

**Sources:** [astrbot/core/tools/message_tools.py:78-135](), [astrbot/core/tools/web_search_tools.py:16-103]()

---

## Dashboard Integration

The dashboard server communicates with the core tool registry via dedicated service bindings to manage server configurations, display MCP connection statuses, and expose real-time tool inspection. Internationalization strings for the dashboard tool management UI are located in localization bundles (`dashboard/src/i18n/locales/en-US/features/tool-use.json` and `dashboard/src/i18n/locales/zh-CN/features/tool-use.json`).

**Sources:** [dashboard/src/i18n/locales/en-US/features/tool-use.json:1-35](), [dashboard/src/i18n/locales/zh-CN/features/tool-use.json:1-35]()

---

# Page: MCP Server Integration

# MCP Server Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/mcp_client.py](astrbot/core/agent/mcp_client.py)
- [astrbot/core/agent/tool.py](astrbot/core/agent/tool.py)
- [dashboard/src/components/extension/McpServersSection.vue](dashboard/src/components/extension/McpServersSection.vue)
- [dashboard/src/components/extension/componentPanel/components/ToolTable.vue](dashboard/src/components/extension/componentPanel/components/ToolTable.vue)
- [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts](dashboard/src/components/extension/componentPanel/composables/useToolActions.ts)
- [dashboard/src/i18n/locales/en-US/features/tool-use.json](dashboard/src/i18n/locales/en-US/features/tool-use.json)
- [dashboard/src/i18n/locales/ru-RU/features/tool-use.json](dashboard/src/i18n/locales/ru-RU/features/tool-use.json)
- [dashboard/src/i18n/locales/zh-CN/features/tool-use.json](dashboard/src/i18n/locales/zh-CN/features/tool-use.json)
- [tests/unit/test_mcp_client_schema.py](tests/unit/test_mcp_client_schema.py)
- [tests/unit/test_tool_conflict_resolution.py](tests/unit/test_tool_conflict_resolution.py)
- [tests/unit/test_tool_google_schema.py](tests/unit/test_tool_google_schema.py)

</details>



This page covers AstrBot's integration with the Model Context Protocol (MCP), enabling dynamic discovery and execution of tools from external MCP servers. MCP integration allows AstrBot to connect to third-party tool servers via `stdio`, `sse`, or `streamable_http` transports, automatically register their exposed tools, sanitize tool names for LLM compatibility, and make them available to agents during conversations.

For general tool system architecture, see [6.2 Function Tool System](). For agent execution that uses these tools, see [6.7 Agent Execution and Iteration]().

---

## MCP Protocol Overview and Transports

The Model Context Protocol (MCP) standardizes how AI applications discover and invoke tools, resources, and prompts from external servers. AstrBot acts as an MCP client, establishing sessions with MCP servers via three primary transport mechanisms:

| Transport | Description | Use Case |
|-----------|-------------|----------|
| `stdio` | Standard input/output with subprocess spawning | Local MCP servers running as Python scripts, Node packages, or binaries [dashboard/src/i18n/locales/en-US/features/tool-use.json:7-7]() |
| `sse` | Server-Sent Events over HTTP | Remote MCP servers with SSE streaming [dashboard/src/i18n/locales/en-US/features/tool-use.json:23-23]() |
| `streamable_http` | HTTP with bidirectional streaming | Modern high-performance remote MCP servers [dashboard/src/i18n/locales/en-US/features/tool-use.json:22-22]() |

Each MCP server exposes a collection of tools. When connected, AstrBot queries the server using `mcp.ClientSession` and wraps the discovered tools into `MCPTool` instances for the agent runtime.

Sources: [astrbot/core/agent/mcp_client.py:97-122](), [dashboard/src/i18n/locales/en-US/features/tool-use.json:21-23]()

---

## Configuration and Security

AstrBot enforces rigorous validation and normalization rules when configuring and connecting to MCP servers, particularly for local `stdio` processes.

### Security Validation (`stdio`)
Before spawning any subprocess for `stdio` transport, the configuration passes through `validate_mcp_stdio_config` defined in `astrbot/core/agent/mcp_client.py` [astrbot/core/agent/mcp_client.py:215-216]():
- **Command Allowlist**: Commands must belong to an approved set (`python`, `python3`, `node`, `npx`, `uv`, `bun`, etc.) [astrbot/core/agent/mcp_client.py:28-44](). This list can be customized using the `ASTRBOT_MCP_STDIO_ALLOWED_COMMANDS` environment variable [astrbot/core/agent/mcp_client.py:95-95]().
- **Denied Commands**: Shell binaries (`bash`, `sh`, `powershell`, `cmd.exe`), administrative utilities (`sudo`, `chmod`, `rm`), and raw network tools (`curl`, `wget`, `ssh`, `nc`) are strictly forbidden [astrbot/core/agent/mcp_client.py:45-82]().
- **Inline Code Prevention**: Subprocesses cannot use inline evaluation flags like Python's `-c` or Node.js's `-e`/`--eval` to prevent arbitrary code injection [astrbot/core/agent/mcp_client.py:175-197]().
- **Docker Argument Safety**: Docker-based stdio wrappers are checked to ensure dangerous flags like `--privileged`, `--network=host`, or `--pid=host` are omitted [astrbot/core/agent/mcp_client.py:86-94]().

### Schema Normalization and Tool Name Sanitization
MCP servers frequently return input schemas using non-standard boolean `required` flags nested inside property definitions. AstrBot applies `_normalize_mcp_input_schema` to lift these into standard JSON Schema `required` arrays, ensuring full compatibility with LLM providers like OpenAI, Anthropic, and Google [tests/unit/test_mcp_client_schema.py:8-23]().

Additionally, AstrBot performs **tool name sanitization** [tests/unit/test_mcp_client_schema.py:119-132](). Many MCP tools utilize dotted naming conventions (e.g., `t_drive.create_doc`), which violate LLM provider regex requirements (`[a-zA-Z0-9_-]`). AstrBot automatically translates invalid characters to underscores (e.g., `t_drive_create_doc`) while retaining the original dotted name in `mcp_tool.name` for execution dispatch [tests/unit/test_mcp_client_schema.py:119-132]().

### Conflict Resolution
When an external MCP tool shares a name with a built-in or plugin-provided function, `ToolSet.add_tool` applies conflict resolution rules [astrbot/core/agent/tool.py:91-108](). Active tools take precedence over inactive ones, and if both share the same active status, the newer tool overwrites the existing entry [astrbot/core/agent/tool.py:98-107](), [tests/unit/test_tool_conflict_resolution.py:24-40]().

### Permission Management
Discovered MCP tools are managed via `FunctionToolManager` and exposed to the web dashboard to enforce access controls [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts:83-111]().

Sources: [astrbot/core/agent/mcp_client.py:28-240](), [tests/unit/test_mcp_client_schema.py:7-132](), [astrbot/core/agent/tool.py:91-108](), [tests/unit/test_tool_conflict_resolution.py:24-56](), [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts:83-111]()

---

## Core Components Architecture

The architecture connects user configuration interfaces down to the `mcp` library client sessions and internal tool representation classes.

### Diagram: MCP System Entity Mapping (Natural Language to Code Entity Space)
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UIComponent["McpServersSection.vue"]
        Localization["tool-use.json"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        MCPClientClass["MCPClient (astrbot/core/agent/mcp_client.py)"]
        MCPToolClass["MCPTool (tests/unit/test_mcp_client_schema.py)"]
        FunctionToolBase["FunctionTool (astrbot/core/agent/tool.py)"]
        ToolMgr["FunctionToolManager"]
        ToolSetClass["ToolSet (astrbot/core/agent/tool.py)"]
    end
    
    subgraph MCPLibrarySpace["MCP Library Interaction"]
        MCPSession["mcp.ClientSession"]
        StdioClient["mcp.client.stdio.stdio_client"]
        SSEClient["mcp.client.sse.sse_client"]
    end
    
    UIComponent -->|"triggers configuration"| ToolMgr
    Localization -->|"provides labels"| UIComponent
    ToolMgr -->|"instantiates"| MCPClientClass
    MCPClientClass -->|"wraps session"| MCPSession
    MCPClientClass -->|"spawns process"| StdioClient
    MCPClientClass -->|"connects stream"| SSEClient
    MCPClientClass -->|"yields"| MCPToolClass
    MCPToolClass -->|"inherits from"| FunctionToolBase
    ToolMgr -->|"manages collection"| ToolSetClass
```
Sources: [astrbot/core/agent/mcp_client.py:97-122](), [astrbot/core/agent/tool.py:41-47](), [dashboard/src/components/extension/McpServersSection.vue:1-17](), [tests/unit/test_mcp_client_schema.py:100-118]()

### Key Classes

- **`MCPClient`**: Defined in `astrbot/core/agent/mcp_client.py`, manages the connection lifecycle, transport initialization, and tool enumeration for a specific MCP server.
- **`MCPTool`**: Encapsulates an MCP tool definition, handling input schema normalization via `_normalize_mcp_input_schema` and sanitizing tool names for LLM providers [tests/unit/test_mcp_client_schema.py:100-132]().
- **`ToolSet`**: Defined in `astrbot/core/agent/tool.py`, manages tool collections, deduplication, and schema formatting for OpenAI, Anthropic, and Google GenAI [astrbot/core/agent/tool.py:78-161]().

Sources: [astrbot/core/agent/mcp_client.py:25-26](), [astrbot/core/agent/tool.py:41-161](), [tests/unit/test_mcp_client_schema.py:100-132]()

---

## Initialization and Execution Flow

When a user enables or connects to an MCP server from the dashboard or configuration file, the system initializes the client session and synchronizes available tools.

### Diagram: MCP Connection and Discovery Flow (Runtime Architecture)
```mermaid
sequenceDiagram
    participant UI as "McpServersSection.vue"
    participant Action as "useToolActions.ts"
    participant Mgr as "FunctionToolManager"
    participant Client as "MCPClient (mcp_client.py)"
    participant Session as "mcp.ClientSession"

    UI->>Action: "Toggle Server / Sync Request"
    Action->>Mgr: "enable_mcp_server(name, config)"
    Mgr->>Client: "MCPClient(name, config)"
    Client->>Client: "validate_mcp_stdio_config(config)"
    Client->>Session: "Initialize Transport & Connect"
    Session->>Client: "session.initialize()"
    Client->>Session: "session.list_tools()"
    Session-->>Client: "List of raw MCP tools"
    Client->>Client: "_normalize_mcp_input_schema & sanitize name"
    Client-->>Mgr: "Return list of MCPTool instances"
```
Sources: [astrbot/core/agent/mcp_client.py:408-460](), [dashboard/src/components/extension/McpServersSection.vue:128-144](), [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts:49-78]()

---

## Dashboard Integration

The web dashboard provides dedicated management interfaces for MCP servers under the Extensions and Tool Management panel [dashboard/src/components/extension/McpServersSection.vue:1-153]().

- **Server List & Status**: `McpServersSection.vue` lists configured MCP servers, displaying connection status indicators (`Connected` / `Disconnected`) and configuration summaries [dashboard/src/components/extension/McpServersSection.vue:10-45]().
- **Tool Inspection**: Users can inspect discovered tools and their parameters via interactive dialogs [dashboard/src/components/extension/McpServersSection.vue:48-93]().
- **Templates & Marketplace**: Supports quick templates for `stdio`, `sse`, and `streamable_http` configurations, along with syncing from community marketplace providers [dashboard/src/i18n/locales/en-US/features/tool-use.json:21-24](), [dashboard/src/i18n/locales/en-US/features/tool-use.json:131-166]().

Sources: [dashboard/src/components/extension/McpServersSection.vue:1-153](), [dashboard/src/i18n/locales/en-US/features/tool-use.json:13-35]()

---

# Page: Tool Call Format and Execution

# Tool Call Format and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/mcp_client.py](astrbot/core/agent/mcp_client.py)
- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/agent/tool.py](astrbot/core/agent/tool.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [dashboard/src/components/extension/McpServersSection.vue](dashboard/src/components/extension/McpServersSection.vue)
- [dashboard/src/components/extension/componentPanel/components/ToolTable.vue](dashboard/src/components/extension/componentPanel/components/ToolTable.vue)
- [dashboard/src/components/extension/componentPanel/composables/useToolActions.ts](dashboard/src/components/extension/componentPanel/composables/useToolActions.ts)
- [dashboard/src/i18n/locales/en-US/features/tool-use.json](dashboard/src/i18n/locales/en-US/features/tool-use.json)
- [dashboard/src/i18n/locales/ru-RU/features/tool-use.json](dashboard/src/i18n/locales/ru-RU/features/tool-use.json)
- [dashboard/src/i18n/locales/zh-CN/features/tool-use.json](dashboard/src/i18n/locales/zh-CN/features/tool-use.json)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)
- [tests/unit/test_mcp_client_schema.py](tests/unit/test_mcp_client_schema.py)
- [tests/unit/test_tool_conflict_resolution.py](tests/unit/test_tool_conflict_resolution.py)
- [tests/unit/test_tool_google_schema.py](tests/unit/test_tool_google_schema.py)

</details>



This page documents the tool calling mechanism in AstrBot, detailing how tool schemas are defined, how LLM providers request tool execution, the execution flow, timeout handling, security controls, and how results are processed and returned.

## Overview

AstrBot supports function calling (tool use) across multiple LLM providers, each utilizing specific schema formatting requirements. The system abstracts these differences using `ToolSet` and `FunctionTool`, translating internal definitions to provider-specific representations at runtime [astrbot/core/agent/tool.py:19-76](). Actual execution is managed by `FunctionToolExecutor`, which supports multi-turn agentic workflows, background task dispatch, remote MCP servers, and managed shell sessions [astrbot/core/astr_agent_tool_exec.py:133-189]().

Sources: [astrbot/core/agent/tool.py:19-76](), [astrbot/core/astr_agent_tool_exec.py:133-189]()

## Tool Schema Formats by Provider

AstrBot maintains a unified internal representation and converts schemas to target provider specifications dynamically. It also provides specialized modes to manage token quotas.

### Schema Conversion Architecture

Title: Tool Schema Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        PromptUser["User Tool Prompt & Definition"]
    end

    subgraph "Code Entity Space"
        ToolSchema["astrbot.core.agent.tool.ToolSchema"]
        FunctionTool["astrbot.core.agent.tool.FunctionTool"]
        ToolSet["astrbot.core.agent.tool.ToolSet"]
    end

    PromptUser --> ToolSchema
    ToolSchema --> FunctionTool
    FunctionTool --> ToolSet
```

Sources: [astrbot/core/agent/tool.py:19-76]()

### Tool Schema Modes
The tool schema mode is configurable via `InternalAgentSubStage.tool_schema_mode`, which defaults to `full` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:68-76]().

*   **Full Schema**: The default behavior transmitting the complete JSON schema containing all parameters to the LLM [astrbot/core/agent/tool.py:19-37]().
*   **Light Schema**: Transmits a reduced schema containing only names and descriptions using `ToolSet.get_light_tool_set()` to optimize context windows [astrbot/core/agent/tool.py:121-139]().
*   **Parameter-only Schema**: Provides name and parameter specifications without description bloat via `ToolSet.get_param_only_tool_set()` [astrbot/core/agent/tool.py:141-160]().

Sources: [astrbot/core/agent/tool.py:121-160](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:68-76]()

## Tool Call Execution Flow

The `FunctionToolExecutor` manages dispatch routines for various tool categories while execution loops are driven by agent runners.

### Tool Execution Dispatch

Title: Tool Execution Lifecycle
```mermaid
sequenceDiagram
    participant NL as "Natural Language Space: User Command"
    participant Exec as "astrbot.core.astr_agent_tool_exec.FunctionToolExecutor"
    participant MCP as "astrbot.core.agent.mcp_client.MCPTool"
    participant Tool as "astrbot.core.agent.tool.FunctionTool"

    NL->>Exec: "execute(tool, run_context, **tool_args)"

    alt "tool is HandoffTool"
        Exec->>Exec: "_execute_handoff()"
    else "tool is MCPTool"
        Exec->>MCP: "_execute_mcp()"
    else "tool.is_background_task"
        Exec->>Exec: "Asyncio background task creation"
    else "Local Tool"
        Exec->>Tool: "_execute_local()"
    end
```

Sources: [astrbot/core/astr_agent_tool_exec.py:133-189]()

### Execution Logic and Timeouts
*   **Background Tasks**: When `is_background_task` is set to `True` on a `FunctionTool`, a `task_id` is generated using `uuid.uuid4().hex`, running the target routine inside an independent `asyncio.create_task` and immediately returning a `CallToolResult` placeholder [astrbot/core/astr_agent_tool_exec.py:161-185](), [astrbot/core/agent/tool.py:61-65]().
*   **Local Execution**: Standard functions are dispatched through `_execute_local`, calling the underlying `handler` callback [astrbot/core/astr_agent_tool_exec.py:187](), [astrbot/core/agent/tool.py:44-47]().
*   **Timeout Handling**: Execution is constrained by `tool_call_timeout` (default 120 seconds), configured within `InternalAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:69]().

Sources: [astrbot/core/astr_agent_tool_exec.py:133-189](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:69-76]()

## Permission and Security

AstrBot implements validation for tool access, particularly for third-party extensions and Model Context Protocol (MCP) servers.

*   **MCP Validation**: Stdio command configurations are strictly validated via `validate_mcp_stdio_config` to prevent unsafe shell metacharacters and blocked commands [astrbot/core/agent/mcp_client.py:215-228]().
*   **Command Allowlist**: Stdio MCP processes check against an allowed command list (`_DEFAULT_STDIO_COMMAND_ALLOWLIST`) and explicitly denied interpreters [astrbot/core/agent/mcp_client.py:28-82]().

Sources: [astrbot/core/agent/mcp_client.py:28-82](), [astrbot/core/agent/mcp_client.py:215-228]()

## Specialized Tool Execution

### Handoff Tools
Represented by `HandoffTool`, these let an agent delegate conversational control to a subagent [astrbot/core/astr_agent_tool_exec.py:144-154]().

*   **Multimodal Handling**: `FunctionToolExecutor._collect_handoff_image_urls` extracts image URIs from tool parameters and current message context [astrbot/core/astr_agent_tool_exec.py:79-101]().
*   **Image Sanitization**: Validates references using `is_supported_image_ref` to verify schemes and file extensions [astrbot/core/astr_agent_tool_exec.py:113-124]().

Sources: [astrbot/core/astr_agent_tool_exec.py:79-130](), [astrbot/core/astr_agent_tool_exec.py:144-154]()

### Managed Shell and Computer Use
AstrBot features built-in tools for local system automation.

*   **Computer Tools Registration**: Provides access to classes such as `ExecuteShellTool`, `PythonTool`, and `LocalExecuteShellTool` [astrbot/core/astr_agent_tool_exec.py:34-49]().

Sources: [astrbot/core/astr_agent_tool_exec.py:34-49]()

### Proactive and Cron Tools
Agents manage scheduled operations through `FutureTaskTool` [astrbot/core/tools/cron_tools.py:54-62]().

*   **Cron Job Management**: `CronJobManager` handles scheduling, persistence, and synchronization against the database layer [astrbot/core/cron/manager.py:100-147]().
*   **Crontab Normalization**: Standardizes crontab day-of-week fields for compatibility with `APScheduler` [astrbot/core/cron/manager.py:34-91]().

Sources: [astrbot/core/cron/manager.py:34-147](), [astrbot/core/tools/cron_tools.py:54-62]()

## Result Handling and Data Types

Tool responses are encapsulated within `mcp.types.CallToolResult`.

*   **Data Types**: Handlers convert values between Python primitives and JSON Schema specifications [astrbot/core/agent/tool.py:20-37]().
*   **Error Handling**: Exceptions caught during execution generate tracebacks embedded within result structures, informing the model of execution failures.

Sources: [astrbot/core/agent/tool.py:20-37](), [astrbot/core/astr_agent_tool_exec.py:1-4]()

---

# Page: Agent Sandbox and Computer Use

# Agent Sandbox and Computer Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/computer/booters/base.py](astrbot/core/computer/booters/base.py)
- [astrbot/core/computer/booters/boxlite.py](astrbot/core/computer/booters/boxlite.py)
- [astrbot/core/computer/booters/cua.py](astrbot/core/computer/booters/cua.py)
- [astrbot/core/computer/booters/cua_defaults.py](astrbot/core/computer/booters/cua_defaults.py)
- [astrbot/core/computer/booters/local.py](astrbot/core/computer/booters/local.py)
- [astrbot/core/computer/booters/shell_background.py](astrbot/core/computer/booters/shell_background.py)
- [astrbot/core/computer/booters/shipyard.py](astrbot/core/computer/booters/shipyard.py)
- [astrbot/core/computer/booters/shipyard_neo.py](astrbot/core/computer/booters/shipyard_neo.py)
- [astrbot/core/computer/computer_client.py](astrbot/core/computer/computer_client.py)
- [astrbot/core/computer/file_read_utils.py](astrbot/core/computer/file_read_utils.py)
- [astrbot/core/computer/olayer/__init__.py](astrbot/core/computer/olayer/__init__.py)
- [astrbot/core/computer/olayer/browser.py](astrbot/core/computer/olayer/browser.py)
- [astrbot/core/computer/olayer/filesystem.py](astrbot/core/computer/olayer/filesystem.py)
- [astrbot/core/computer/olayer/shell.py](astrbot/core/computer/olayer/shell.py)
- [astrbot/core/skills/neo_skill_sync.py](astrbot/core/skills/neo_skill_sync.py)
- [astrbot/core/tools/computer_tools/__init__.py](astrbot/core/tools/computer_tools/__init__.py)
- [astrbot/core/tools/computer_tools/cua.py](astrbot/core/tools/computer_tools/cua.py)
- [astrbot/core/tools/computer_tools/fs.py](astrbot/core/tools/computer_tools/fs.py)
- [astrbot/core/tools/computer_tools/python.py](astrbot/core/tools/computer_tools/python.py)
- [astrbot/core/tools/computer_tools/shell.py](astrbot/core/tools/computer_tools/shell.py)
- [astrbot/core/tools/computer_tools/util.py](astrbot/core/tools/computer_tools/util.py)
- [astrbot/core/tools/registry.py](astrbot/core/tools/registry.py)
- [astrbot/dashboard/services/skills_service.py](astrbot/dashboard/services/skills_service.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_builtin_office_skills.py](tests/test_builtin_office_skills.py)
- [tests/test_cli_plugin.py](tests/test_cli_plugin.py)
- [tests/test_computer_fs_tools.py](tests/test_computer_fs_tools.py)
- [tests/test_local_filesystem_component.py](tests/test_local_filesystem_component.py)
- [tests/test_local_shell_component.py](tests/test_local_shell_component.py)
- [tests/test_shipyard_neo_booter.py](tests/test_shipyard_neo_booter.py)
- [tests/unit/test_computer.py](tests/unit/test_computer.py)
- [tests/unit/test_cua_computer_use.py](tests/unit/test_cua_computer_use.py)
- [tests/unit/test_func_tool_manager.py](tests/unit/test_func_tool_manager.py)
- [tests/unit/test_python_tools.py](tests/unit/test_python_tools.py)

</details>



## Purpose and Scope

This document describes AstrBot's **Agent Sandbox and Computer Use** system, which enables AI agents to execute Python code, shell commands, and browser actions in controlled environments [astrbot/core/tools/computer_tools/shell.py:61-91](). This capability allows agents to perform complex computational tasks, file operations, and system interactions beyond simple text generation.

The sandbox system provides isolation between AI-generated code and the host system. This page covers the runtime architecture, sandbox drivers (Booters), the Skill execution system, and the integration with the agent execution pipeline, including managed local shell sessions, Windows PowerShell 7 support, and session isolation [astrbot/core/computer/booters/local.py:100-120](), [astrbot/core/computer/computer_client.py:36-43]().

Sources: [astrbot/core/tools/computer_tools/shell.py:61-91](), [astrbot/core/computer/booters/local.py:100-120](), [astrbot/core/computer/computer_client.py:36-43]()

---

## System Overview

The computer use capability allows agents to interact with a virtual or local machine through specialized tools. The system operates in modes defined by the `computer_use_runtime` configuration [astrbot/core/tools/computer_tools/shell.py:25-30]().

| Mode | Description | Implementation |
|------|-------------|----------------|
| `sandbox` | Execute code in isolated containers (e.g., Shipyard/Bay/CUA) | `ShipyardNeoBooter`, `CuaBooter` [astrbot/core/computer/computer_client.py:22-23]() |
| `local` | Execute code on host system via `subprocess` | `LocalBooter` [astrbot/core/computer/computer_client.py:23]() |
| `none` | Disable all code execution tools | Default state |

### Computer Use Architecture

The architecture bridges Natural Language Space (LLM tool calls) to Code Entity Space (Booter components) via the `ComputerBooter` abstraction.

Title: "Computer Use Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        tool_call["LLM Tool Call<br/>(e.g. ExecuteShellTool)"]
    end
    
    subgraph "ToolLayer"
        ExecuteShellTool["ExecuteShellTool<br/>astrbot/core/tools/computer_tools/shell.py"]
        LocalExecuteShellTool["LocalExecuteShellTool<br/>astrbot/core/tools/computer_tools/shell.py"]
        FileReadTool["FileReadTool<br/>astrbot/core/tools/computer_tools/fs.py"]
        FileWriteTool["FileWriteTool<br/>astrbot/core/tools/computer_tools/fs.py"]
        FileEditTool["FileEditTool<br/>astrbot/core/tools/computer_tools/fs.py"]
        FileDownloadTool["FileDownloadTool<br/>astrbot/core/tools/computer_tools/fs.py"]
        FileUploadTool["FileUploadTool<br/>astrbot/core/tools/computer_tools/fs.py"]
        PythonTool["PythonTool<br/>astrbot/core/tools/computer_tools/python.py"]
    end
    
    subgraph "ClientLayer"
        get_booter["get_booter()<br/>astrbot/core/computer/computer_client.py"]
        session_booter["session_booter (cache)<br/>astrbot/core/computer/computer_client.py"]
    end
    
    subgraph "BooterImplementations"
        ComputerBooter["ComputerBooter (Base)<br/>astrbot/core/computer/booters/base.py"]
        LocalBooter["LocalBooter<br/>astrbot/core/computer/booters/local.py"]
        NeoBooter["ShipyardNeoBooter<br/>astrbot/core/computer/booters/shipyard_neo.py"]
        CuaBooter["CuaBooter<br/>astrbot/core/computer/booters/cua.py"]
    end
    
    subgraph "RuntimeComponents"
        PythonComp["PythonComponent<br/>(olayer)"]
        ShellComp["ShellComponent<br/>(olayer)"]
        FSComp["FileSystemComponent<br/>(olayer)"]
        BrowserComp["BrowserComponent<br/>(olayer)"]
    end

    tool_call --> ExecuteShellTool
    tool_call --> LocalExecuteShellTool
    tool_call --> FileReadTool
    tool_call --> FileWriteTool
    tool_call --> FileEditTool
    tool_call --> FileDownloadTool
    tool_call --> FileUploadTool
    tool_call --> PythonTool

    ExecuteShellTool --> get_booter
    LocalExecuteShellTool --> get_booter
    FileReadTool --> get_booter
    FileWriteTool --> get_booter
    FileEditTool --> get_booter
    FileDownloadTool --> get_booter
    FileUploadTool --> get_booter
    PythonTool --> get_booter
    
    get_booter --> session_booter
    
    session_booter --> LocalBooter
    session_booter --> NeoBooter
    session_booter --> CuaBooter

    ComputerBooter --|> PythonComp
    ComputerBooter --|> ShellComp
    ComputerBooter --|> FSComp
    ComputerBooter --|> BrowserComp

    LocalBooter --|> ComputerBooter
    NeoBooter --|> ComputerBooter
    CuaBooter --|> ComputerBooter

    LocalBooter --> ShellComp
    LocalBooter --> FSComp

    NeoBooter --> PythonComp
    NeoBooter --> ShellComp
    NeoBooter --> FSComp
    NeoBooter --> BrowserComp
```

Sources: [astrbot/core/computer/computer_client.py:22-23](), [astrbot/core/computer/booters/shipyard_neo.py:51-265](), [astrbot/core/computer/booters/base.py:10-62](), [astrbot/core/tools/computer_tools/python.py:83-115](), [astrbot/core/tools/computer_tools/shell.py:61-180](), [astrbot/core/tools/computer_tools/fs.py:40-66]()

---

## Sandbox Drivers (Booters)

### Shipyard Neo Booter (Bay Runtime)

The `ShipyardNeoBooter` is the primary driver for modern sandboxing, integrating with the **Bay** API via the `shipyard_neo` SDK [astrbot/core/computer/booters/shipyard_neo.py:20-27]().

- `NeoPythonComponent`: Executes code via `self._sandbox.python.exec`. Handles rich output including text and images [astrbot/core/computer/booters/shipyard_neo.py:51-89]().
- `NeoShellComponent`: Executes shell commands. Supports environment variables and background execution via `build_detached_shell_command` [astrbot/core/computer/booters/shipyard_neo.py:92-162]().
- `NeoFileSystemComponent`: Provides `read_file`, `create_file`, `edit_file`, and `search_files` via shell-based utilities [astrbot/core/computer/booters/shipyard_neo.py:165-227]().
- `NeoBrowserComponent`: Enables web automation via a sandboxed browser [astrbot/core/computer/booters/shipyard_neo.py:230-265]().

Sources: [astrbot/core/computer/booters/shipyard_neo.py:20-27](), [astrbot/core/computer/booters/shipyard_neo.py:51-265]()

### CUA Booter

The `CuaBooter` provides a "Computer Use" runtime capable of managing diverse OS environments (Linux, macOS, Windows, Android).

- **Idle Timeout**: Sandboxes are automatically cleaned up based on `cua_idle_timeout` configuration [astrbot/core/computer/computer_client.py:36-43](). Cleanup tasks are managed by `_schedule_cua_idle_cleanup` [astrbot/core/computer/computer_client.py:52-89]().
- **Component Normalization**: Standardizes output from various CUA SDKs into a consistent result dictionary [astrbot/core/computer/booters/cua.py:129-162]().

Sources: [astrbot/core/computer/computer_client.py:36-89]()

### Local Booter

The `LocalBooter` provides "computer use" on the host machine using standard Python libraries, with significant upgrades for managed sessions and PowerShell support.

- `LocalShellComponent`: Uses `subprocess.Popen` for standard execution or `asyncio.create_subprocess_exec` for managed sessions [astrbot/core/computer/booters/local.py:122-209](). 
- **PowerShell Support**: On Windows, the system prefers **PowerShell 7** (`pwsh.exe`) if available on the PATH, falling back to **Windows PowerShell 5.1** (`powershell.exe`) [astrbot/core/computer/booters/local.py:56-58](). This is handled by `resolve_windows_shell`.
- **Security**: It includes a security check `_is_safe_command` to block dangerous patterns like `rm -rf`, `sudo`, `mkfs`, or fork bombs [astrbot/core/computer/booters/local.py:34-53]().
- **Managed Sessions (`exec_managed`)**: Supports long-running shell processes with incremental output reading via an `asyncio.Event` based listener, stdin writes, interruption, and termination [astrbot/core/computer/booters/local.py:213-330]().
- **Session Isolation**: Sessions are isolated by `owner_id` (derived from `unified_msg_origin`) and `creator_id`. Administrators can override restrictions [astrbot/core/computer/booters/local.py:101-118]().
- **Incremental Output**: Output is read into a temporary file and indexed by a `cursor`, allowing the agent to request only new data [astrbot/core/computer/booters/local.py:116-117]().
- **Lifecycle Cleanup**: Includes automatic process termination and temporary file cleanup to prevent resource leaks when sessions are closed or the booter is destroyed [astrbot/core/computer/booters/local.py:480-520]().

Sources: [astrbot/core/computer/booters/shipyard_neo.py:51-265](), [astrbot/core/computer/booters/local.py:34-330](), [astrbot/core/computer/computer_client.py:36-89](), [astrbot/core/computer/booters/local.py:56-58]()

---

## Skills and Sandbox Execution

AstrBot features a "Skill" system where instruction bundles and code are stored in `SKILL.md` files.

### Sandbox Skill Sync

When a sandbox is active, local skills are synchronized to the environment.

- **Skill Discovery**: `_collect_sync_skill_dirs` identifies local skills that should be uploaded to the sandbox [astrbot/core/computer/computer_client.py:102-135]().
- **Sync Command**: `_build_apply_sync_command` generates a shell command executed inside the sandbox to extract a `skills.zip` archive and update managed skill JSON files [astrbot/core/computer/computer_client.py:214-230]().
- **Metadata Scanning**: `_build_scan_command` generates a script to scan `SKILL.md` files, extracting frontmatter descriptions [astrbot/core/computer/computer_client.py:290-310]().
- **Progressive Disclosure**: The `build_skills_prompt` function generates a markdown-formatted inventory. The LLM sees the `name` and `description` but must read the full `SKILL.md` before execution [astrbot/core/skills/skill_manager.py:210-216]().
- **Preset Skills**: Built-in skills (e.g., `skill-creator`, `documents`, `pdf`, `spreadsheets`) are discovered as read-only presets [astrbot/core/skills/skill_manager.py:100-112]().

Title: "Sandbox Skill Synchronization"
```mermaid
sequenceDiagram
    participant Host as "Host (AstrBot)"
    participant Client as "ComputerClient<br/>astrbot/core/computer/computer_client.py"
    participant Sandbox as "Sandbox Runtime"

    Host->>Client: "Request Skill Sync"
    Client->>Client: "_collect_sync_skill_dirs()"
    Client->>Sandbox: "Upload skills.zip"
    Client->>Client: "_build_apply_sync_command()"
    Client->>Sandbox: "Execute Sync Script"
    Note over Sandbox: "Extract zip & update managed skills"
    Client->>Client: "_build_scan_command()"
    Client->>Sandbox: "Execute Scan Script"
    Sandbox-->>Client: "Return Skill Metadata (JSON)"
```

Sources: [astrbot/core/computer/computer_client.py:102-310](), [astrbot/core/skills/skill_manager.py:210-230](), [astrbot/core/skills/skill_manager.py:100-112]()

---

## Tool Execution and Security

### Filesystem Tools
- **Path Resolution**: `_resolve_tool_path` handles path normalization within the user's workspace or sandbox [astrbot/core/tools/computer_tools/fs.py:173-187]().
- **Permission Checks**: `_is_restricted_env` limits file access for non-admin users in local mode based on `computer_use_require_admin` setting [astrbot/core/tools/computer_tools/fs.py:162-171]().
- **Operations**: Includes `FileReadTool`, `FileWriteTool`, `FileEditTool`, `FileDownloadTool`, `FileUploadTool`, and `GrepTool` [astrbot/core/astr_main_agent.py:65-77](). These tools interact with the `FileSystemComponent` of the active `ComputerBooter`.
- **Local Path Restrictions**: For non-admin users in local mode, read operations are restricted to `data/skills`, plugin-provided skill directories, the current session/project workspace, and temporary directories. Write/edit operations are restricted to the current workspace and temporary directories [astrbot/core/tools/computer_tools/fs.py:136-159]().

Sources: [astrbot/core/tools/computer_tools/fs.py:136-187](), [astrbot/core/astr_main_agent.py:65-77]()

### Shell Execution Tools
- `ExecuteShellTool`: The standard tool for running commands. It supports background execution by redirecting output to a temporary log file [astrbot/core/tools/computer_tools/shell.py:61-180]().
- `LocalExecuteShellTool`: A specialized version for the local runtime that uses `yield_time_ms`. If a command runs longer than this threshold, it returns a session ID for later monitoring [astrbot/core/tools/computer_tools/shell.py:183-200]().
- `ShellSessionTool`: Manages persistent shell sessions, supporting actions like `write_line` (automatically appending LF), `write_chars`, `interrupt`, and `terminate` [astrbot/core/tools/computer_tools/shell.py:240-280]().

Sources: [astrbot/core/tools/computer_tools/shell.py:61-280]()

### Python Execution Tools
- `PythonTool`: Runs code in an IPython shell for sandbox environments, supporting rich output including image rendering and text capture [astrbot/core/tools/computer_tools/python.py:83-115]().
- `LocalPythonTool`: Executes code in a local Python environment for the local runtime using the workspace root working directory [astrbot/core/tools/computer_tools/python.py:117-156]().
- `handle_result`: Normalizes execution results into `CallToolResult` items containing text and image blocks [astrbot/core/tools/computer_tools/python.py:50-78]().

Sources: [astrbot/core/tools/computer_tools/python.py:50-156]()

---

# Page: Context API for Tool Development

# Context API for Tool Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/__init__.py](astrbot/api/__init__.py)
- [astrbot/api/all.py](astrbot/api/all.py)
- [astrbot/core/backup/__init__.py](astrbot/core/backup/__init__.py)
- [astrbot/core/backup/constants.py](astrbot/core/backup/constants.py)
- [astrbot/core/backup/exporter.py](astrbot/core/backup/exporter.py)
- [astrbot/core/backup/importer.py](astrbot/core/backup/importer.py)
- [astrbot/core/pipeline/content_safety_check/strategies/strategy.py](astrbot/core/pipeline/content_safety_check/strategies/strategy.py)
- [astrbot/core/star/base.py](astrbot/core/star/base.py)
- [astrbot/core/star/star_tools.py](astrbot/core/star/star_tools.py)
- [astrbot/core/utils/astrbot_path.py](astrbot/core/utils/astrbot_path.py)
- [astrbot/core/utils/runtime_env.py](astrbot/core/utils/runtime_env.py)
- [dashboard/src/components/shared/BackupDialog.vue](dashboard/src/components/shared/BackupDialog.vue)
- [tests/test_backup.py](tests/test_backup.py)
- [tests/test_runtime_env.py](tests/test_runtime_env.py)

</details>



The purpose of this page is to document the `Context` API and related utility classes that plugins and tools use to interact with AstrBot's core subsystems. The scope covers initialization of the context, LLM generation routines (`llm_generate` and `tool_loop_agent`), tool registration and lifecycle control via `StarTools`, permission enforcement (`_PermissionGuardedTool`), Model Context Protocol (MCP) integration, subagent orchestration, and knowledge base integration.

Sources: [astrbot/core/star/context.py:123-264](), [astrbot/core/star/star_tools.py:20-200]()

## Context Class Overview

The `Context` class serves as the central gateway connecting plugins, tools, and event handlers to AstrBot's core runtime infrastructure. It encapsulates references to managers, database layers, configuration handlers, and runtime engines.

**Title: Context Class Architecture and Subsystem References**
```mermaid
graph TB
    Context["Context"] -- "manages" --> Subsystems["Subsystems"]
    
    subgraph Subsystems["Subsystems"]
        PM["ProviderManager"] -- "provider_manager" --> ProviderManager["ProviderManager"]
        PlatformM["PlatformManager"] -- "platform_manager" --> PlatformManagerProtocol["PlatformManagerProtocol"]
        ConvM["ConversationManager"] -- "conversation_manager" --> ConversationManager["ConversationManager"]
        HistM["PlatformMessageHistoryManager"] -- "message_history_manager" --> PlatformMessageHistoryManager["PlatformMessageHistoryManager"]
        PersonaM["PersonaManager"] -- "persona_manager" --> PersonaManager["PersonaManager"]
        KBM["KnowledgeBaseManager"] -- "kb_manager" --> KnowledgeBaseManager["KnowledgeBaseManager"]
        CronM["CronJobManager"] -- "cron_manager" --> CronJobManager["CronJobManager"]
    end
    
    subgraph Core_Resources["Core Resources"]
        DB["BaseDatabase"] -- "_db" --> BaseDatabase["BaseDatabase"]
        Config["AstrBotConfig"] -- "_config" --> AstrBotConfig["AstrBotConfig"]
        ACM["AstrBotConfigManager"] -- "astrbot_config_mgr" --> AstrBotConfigManager["AstrBotConfigManager"]
        EventQ["Queue"] -- "_event_queue" --> Queue["Queue"]
    end
    
    subgraph Special_Components["Special Components"]
        SubAgent["SubAgentOrchestrator"] -- "subagent_orchestrator" --> SubAgentOrchestrator["SubAgentOrchestrator"]
    end
    
    Context --> Core_Resources
    Context --> Special_Components
```
Sources: [astrbot/core/star/context.py:123-264]()

The `Context` object is instantiated during core bootstrap routines and propagated to all plugin instances (`Star`) and tool run contexts.

Sources: [astrbot/core/star/context.py:123-264](), [astrbot/core/star/base.py:28-29]()

## Natural Language Space to Code Entity Mapping: Core Context Gateway

The following diagram bridges conceptual service roles (Natural Language Space) directly to their physical code definitions and methods (Code Entity Space) within the context and provider management pipelines.

**Title: Context API Entity Mapping**
```mermaid
graph TD
    NLP1["Direct LLM Generation Service"] --> CE1["Context.llm_generate() in astrbot/core/star/context.py:171-191"]
    NLP2["Iterative Tool Loop Agent"] --> CE2["Context.tool_loop_agent() in astrbot/core/star/context.py:193-216"]
    NLP3["Plugin Tool Registration"] --> CE3["Context.add_llm_tools() in astrbot/core/star/context.py"]
    NLP4["Tool Activation/Deactivation"] --> CE4["StarTools.activate_llm_tool_async() in astrbot/core/star/star_tools.py:155-170"]
    NLP5["Permission Guarding Proxy"] --> CE5["_PermissionGuardedTool in astrbot/core/provider/func_tool_manager.py:214-226"]
    
    CE1 --> Impl1["Provider.text_chat()"]
    CE2 --> Impl2["ToolLoopAgentRunner.step()"]
    CE3 --> Impl3["FunctionToolManager.add_tool()"]
    CE5 --> Impl4["FunctionToolExecutor._execute_local()"]
```
Sources: [astrbot/core/star/context.py:171-216](), [astrbot/core/star/star_tools.py:155-200](), [astrbot/core/provider/func_tool_manager.py:214-226]()

## LLM Generation Methods

The Context API exposes high-level asynchronous methods enabling tools and plugins to query LLM providers or execute agent loops directly.

Sources: [astrbot/core/star/context.py:171-216]()

### llm_generate() Method

The `llm_generate()` method provides single-shot generation capabilities without executing tool call cascades automatically.

**Title: llm_generate Execution Flow**
```mermaid
sequenceDiagram
    participant Tool as "Tool Handler"
    participant Context as "Context.llm_generate()"
    participant PM as "ProviderManager"
    participant Provider as "Provider"
    
    Tool->>Context: "llm_generate(chat_provider_id, prompt, ...)"
    Context->>PM: "get_provider_by_id(chat_provider_id)"
    PM-->>Context: "Provider instance"
    Context->>Provider: "text_chat(prompt, func_tool, contexts, ...)"
    Provider-->>Context: "LLMResponse"
    Context-->>Tool: "LLMResponse"
```
Sources: [astrbot/core/star/context.py:171-191]()

**Method Signature & Implementation Reference:**
```python
async def llm_generate(
    self,
    *,
    chat_provider_id: str,
    prompt: str | None = None,
    image_urls: list[str] | None = None,
    audio_urls: list[str] | None = None,
    tools: ToolSet | None = None,
    system_prompt: str | None = None,
    contexts: list[Message] | None = None,
    **kwargs: Any,
) -> LLMResponse:
```
Sources: [astrbot/core/star/context.py:171-191]()

### tool_loop_agent() Method

The `tool_loop_agent()` method spins up an iterative execution loop via `ToolLoopAgentRunner`, allowing the LLM to invoke tools sequentially until a terminal answer or step limit is reached.

**Title: tool_loop_agent Recursive Execution**
```mermaid
sequenceDiagram
    participant Tool as "Tool Handler"
    participant Context as "Context.tool_loop_agent()"
    participant Runner as "ToolLoopAgentRunner"
    participant Provider as "Provider"
    
    Tool->>Context: "tool_loop_agent(event, chat_provider_id, ...)"
    Context->>Runner: "Create and reset()"
    
    loop Until done or max_steps
        Context->>Runner: "step()"
        Runner->>Provider: "text_chat(with tools)"
        Provider-->>Runner: "LLMResponse"
        
        alt Has tool_calls
            Runner->>Runner: "Execute tools and add to context"
        else Final answer
            Runner-->>Context: "Final LLMResponse"
        end
    end
    
    Context-->>Tool: "Final LLMResponse"
```
Sources: [astrbot/core/star/context.py:193-216](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:12-12]()

Sources: [astrbot/core/star/context.py:193-216](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:12-12]()

## Tool Management, Security, and StarTools

Plugins register tools through `Context.add_llm_tools()` or via decorators (`@filter.llm_tool`). These tools are indexed by `FunctionToolManager` inside `ProviderManager`.

Sources: [astrbot/core/star/context.py:153-154](), [astrbot/core/provider/func_tool_manager.py:1-50]()

### Tool Activation and State Control

The `StarTools` utility class (`[astrbot/core/star/star_tools.py:20-298]()`) exposes helper routines wrapping context operations. Dynamic tool availability can be toggled using asynchronous activation routines:

```python
await cls._context.activate_llm_tool_async(name)
await cls._context.deactivate_llm_tool_async(name)
```
Sources: [astrbot/core/star/star_tools.py:155-200]()

### Permission Guarding Architecture

To protect sensitive capabilities, `FunctionToolManager` wraps registered tools in `_PermissionGuardedTool` proxies. These proxies evaluate permissions prior to calling underlying tool execution handlers.

**Title: Tool Permission and Registry Mapping**
```mermaid
graph LR
    Context["Context"] -- "provider_manager" --> ProviderManager["ProviderManager"]
    ProviderManager -- "llm_tools" --> FunctionToolManager["FunctionToolManager"]
    FunctionToolManager -- "manages" --> FunctionTool["FunctionTool"]
    FunctionToolManager -- "wraps_with" --> PermissionGuardedTool["_PermissionGuardedTool"]
    
    subgraph Code_Entities["Code Entities"]
        FunctionToolManager -- "defined_in" --> FTManagerFile["astrbot/core/provider/func_tool_manager.py"]
        FunctionTool -- "defined_in" --> FTFile["astrbot/core/agent/tool.py"]
        PermissionGuardedTool -- "logic_in" --> PGToolFile["astrbot/core/provider/func_tool_manager.py"]
    end
```
Sources: [astrbot/core/provider/func_tool_manager.py:214-226](), [astrbot/core/star/context.py:153-154](), [astrbot/core/provider/manager.py:69]()

## Model Context Protocol (MCP) Integration

The context API integrates Model Context Protocol (MCP) servers through `FunctionToolManager`. MCP client wrappers handle connection transports (such as Server-Sent Events or streamable HTTP), register remote tools into the unified `ToolSet`, and execute automatic name sanitization.

Sources: [astrbot/core/star/context.py:153](), [astrbot/core/provider/func_tool_manager.py:19-66](), [astrbot/core/provider/func_tool_manager.py:159-211]()

## Subagent Orchestration

Through `Context.subagent_orchestrator`, the framework coordinates multi-agent delegation patterns. The orchestrator links main agent runners with subagent definitions, managing prompt injection, handoff tools, and persona boundaries.

**Title: Subagent Orchestration Architecture**
```mermaid
graph TD
    Context["Context"] -- "subagent_orchestrator" --> SubAgentOrchestrator["SubAgentOrchestrator"]
    SubAgentOrchestrator -- "interacts_with" --> FunctionToolManager["FunctionToolManager"]
    SubAgentOrchestrator -- "uses" --> PersonaManager["PersonaManager"]
    
    subgraph Initialization
        AstrBotCoreLifecycle["AstrBotCoreLifecycle"] -- "_init_or_reload_subagent_orchestrator" --> SubAgentOrchestrator
    end
```
Sources: [astrbot/core/star/context.py:169](), [astrbot/core/core_lifecycle.py:99-116]()

Sources: [astrbot/core/star/context.py:169](), [astrbot/core/core_lifecycle.py:99-116]()

## Knowledge Base Integration

The `kb_manager` property exposed on `Context` provides access to vector storage, document embeddings, and retrieval-augmented generation (RAG) query pipelines. Tools can query knowledge bases dynamically during execution cycles.

Sources: [astrbot/core/star/context.py:165](), [astrbot/core/core_lifecycle.py:158-200]()

---

# Page: Agent Execution and Iteration

# Agent Execution and Iteration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/response.py](astrbot/core/agent/response.py)
- [astrbot/core/agent/runners/tool_loop_agent_runner.py](astrbot/core/agent/runners/tool_loop_agent_runner.py)
- [astrbot/core/astr_agent_run_util.py](astrbot/core/astr_agent_run_util.py)
- [astrbot/core/pipeline/process_stage/method/agent_request.py](astrbot/core/pipeline/process_stage/method/agent_request.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py)
- [astrbot/core/pipeline/process_stage/stage.py](astrbot/core/pipeline/process_stage/stage.py)
- [tests/test_astr_agent_run_util.py](tests/test_astr_agent_run_util.py)
- [tests/test_tool_loop_agent_runner.py](tests/test_tool_loop_agent_runner.py)

</details>



This page documents the agent execution loop, including the step-by-step iteration model, multi-turn tool calling, follow-up message handling, max steps enforcement, and streaming agent statistics. This covers how `ToolLoopAgentRunner` processes messages through multiple iterations until completion or reaching configured limits.

For information about agent architecture and configuration, see [6.1 Agent Architecture and Configuration](). For tool execution details, see [6.4 Tool Call Format and Execution](). For third-party agent runners, see [6.8 Third-Party Agent Runners]().

---

## Overview

AstrBot's built-in agent system uses an iterative execution model where the agent repeatedly calls the LLM, executes tools, and accumulates results until reaching a final answer or hitting the maximum step limit. The iteration logic is implemented in `ToolLoopAgentRunner` [astrbot/core/agent/runners/tool_loop_agent_runner.py:110]() and orchestrated by the pipeline's processing stage [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:162-244]().

The execution flow consists of:
1. **Initialization** - Agent runner is configured with provider, tools, and settings [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:131-155]().
2. **Step Iteration** - Agent executes a series of steps, each potentially invoking tools [astrbot/core/agent/runners/tool_loop_agent_runner.py:279-495]().
3. **State Management** - Agent transitions through `IDLE` → `RUNNING` → `DONE`/`ERROR` states [astrbot/core/agent/runners/base.py:64]().
4. **Max Step Enforcement** - Iteration stops when `max_agent_step` (default 30) is reached [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:62-72]().
5. **Statistics Tracking** - Real-time monitoring of token usage, latency, and context size [astrbot/core/agent/response.py:19-38]().

**Key Execution Constants in `ToolLoopAgentRunner`:**

| Constant | Value | Description |
| :--- | :--- | :--- |
| `TOOL_RESULT_MAX_ESTIMATED_TOKENS` | 27,500 | Max tokens allowed for a single tool result block [astrbot/core/agent/runners/tool_loop_agent_runner.py:111](). |
| `EMPTY_OUTPUT_RETRY_ATTEMPTS` | 3 | Retries for `EmptyModelOutputError` [astrbot/core/agent/runners/tool_loop_agent_runner.py:113](). |
| `REPEATED_TOOL_NOTICE_L1_THRESHOLD` | 3 | Consecutive calls to same tool triggering first warning [astrbot/core/agent/runners/tool_loop_agent_runner.py:144](). |

Sources: [astrbot/core/agent/runners/tool_loop_agent_runner.py:110-173](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:53-155](), [astrbot/core/agent/response.py:19-38]()

---

## Agent State Machine

The `ToolLoopAgentRunner` implements a state machine with distinct states defined in the `AgentState` enum [astrbot/core/agent/runners/base.py:64]().

Diagram: Agent State Transitions
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    Start["StartIteration"]
    Process["ExecutingTools"]
    Finish["FinalAnswer"]
    Fail["SystemError"]
    end

    subgraph "CodeEntitySpace"
    IDLE["AgentState.IDLE"]
    RUNNING["AgentState.RUNNING"]
    DONE["AgentState.DONE"]
    ERROR["AgentState.ERROR"]
    
    IDLE -->|reset| IDLE
    IDLE -->|step| RUNNING
    RUNNING -->|tool_execution| RUNNING
    RUNNING -->|completion_text_received| DONE
    RUNNING -->|RuntimeError_or_err_role| ERROR
    end

    Start -.-> IDLE
    Process -.-> RUNNING
    Finish -.-> DONE
    Fail -.-> ERROR
```

**State Transitions:**
* **IDLE**: Initial state after instantiation or reset. Agent is configured but has not started execution.
* **RUNNING**: Active execution state. Agent is making LLM calls and executing tools [astrbot/core/agent/runners/tool_loop_agent_runner.py:284]().
* **DONE**: Terminal state. Agent has completed successfully with a final answer [astrbot/core/agent/runners/tool_loop_agent_runner.py:182]().
* **ERROR**: Terminal state. LLM returned an error response or a tool execution failed critically [astrbot/core/agent/runners/tool_loop_agent_runner.py:414]().

Sources: [astrbot/core/agent/runners/tool_loop_agent_runner.py:180-184](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:284-295](), [astrbot/core/agent/runners/base.py:64]()

---

## Step Execution Flow

### The step() Method

The `step()` method implements a single iteration of the agent loop. Each step performs context management, LLM requests, response processing, and tool execution [astrbot/core/agent/runners/tool_loop_agent_runner.py:279-495]().

Diagram: Step Execution Flow
```mermaid
flowchart TD
    Start["step() invoked"] --> CheckState{"State == IDLE?"}
    CheckState -->|Yes| CallBeginHook["on_agent_begin() hook"]
    CheckState -->|No| TransitionRunning
    CallBeginHook --> TransitionRunning["Transition to RUNNING"]
    
    TransitionRunning --> Sanitize["Context Modalities Sanitize:<br/>sanitize_contexts_by_modalities()"]
    Sanitize --> LLMCall["_iter_llm_responses_with_fallback()"]
    
    LLMCall --> StreamLoop{"Process LLM response"}
    StreamLoop -->|Chunk| YieldChunk["Yield AgentResponse(streaming_delta)"]
    YieldChunk --> StreamLoop
    StreamLoop -->|Final| ProcessFinal["Process final LLMResponse"]
    
    ProcessFinal --> CheckError{"resp.role == 'err'?"}
    CheckError -->|Yes| SetError["Set final_llm_resp<br/>Transition to ERROR"]
    CheckError -->|No| CheckTools{"Has tool calls?"}
    
    CheckTools -->|No| SetDone["Set final_llm_resp<br/>Transition to DONE"]
    CheckTools -->|Yes| ResolveTool["_handle_function_tools()"]
    
    ResolveTool --> ExecuteTools["BaseFunctionToolExecutor.execute()"]
    ExecuteTools --> YieldToolCall["Yield AgentResponse(tool_call)"]
    YieldToolCall --> YieldToolResult["Yield AgentResponse(tool_call_result)"]
    YieldToolResult --> UpdateContext["Append tool calls + results<br/>to run_context.messages"]
    UpdateContext --> End["Step complete"]
```

**Key Implementation Details:**
* **Context Sanitization**: Before calling the LLM, `sanitize_contexts_by_modalities` ensures message content matches provider capabilities [astrbot/core/agent/runners/tool_loop_agent_runner.py:302](), [astrbot/core/provider/modalities.py:46-47]().
* **Follow-up Detection**: If a user sends a message while a tool is executing, a `FollowUpTicket` is generated [astrbot/core/agent/runners/tool_loop_agent_runner.py:95-100](). The runner utility manages these interruptions via the `FollowUpCapture` mechanism [astrbot/core/pipeline/process_stage/follow_up.py:176-210]().
* **Fallback Provider Logic**: `_iter_llm_responses_with_fallback()` attempts the primary provider and switches to fallback models if an error occurs [astrbot/core/agent/runners/tool_loop_agent_runner.py:525-560]().

Sources: [astrbot/core/agent/runners/tool_loop_agent_runner.py:279-495](), [astrbot/core/pipeline/process_stage/follow_up.py:176-210](), [astrbot/core/provider/modalities.py:46-47](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:525-560]()

---

## Agent Statistics and Monitoring

The agent system tracks and streams detailed performance metrics through the `AgentStats` class [astrbot/core/agent/response.py:19-38]().

### Tracked Metrics
* **Token Usage**: Input, output, and cached tokens [astrbot/core/agent/response.py:20]().
* **Context Size**: Total tokens sent in the current LLM request [astrbot/core/agent/response.py:21]().
* **Latency**: Start time, end time, and Time To First Token (TTFT) [astrbot/core/agent/response.py:23-25]().

### Streaming Statistics
During the agent loop, stats are yielded as `AgentResponse(type="agent_stats")` [astrbot/core/astr_agent_run_util.py:186-190](). On platforms like WebChat, these are sent directly to the UI to update the status bar [astrbot/core/astr_agent_run_util.py:187-188](). The system explicitly records the `end_time` before publishing statistics to ensure accuracy [astrbot/core/agent/runners/tool_loop_agent_runner.py:491-492]().

Sources: [astrbot/core/agent/response.py:19-38](), [astrbot/core/astr_agent_run_util.py:186-190](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:491-492]()

---

## Max Step Enforcement

The iteration is governed by the `max_step` parameter defined in `InternalAgentSubStage`, which defaults to 30 [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:62-72]().

Diagram: Max Step Enforcement Logic
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    Loop["WhileStepsLessThanMax"]
    MaxHit["ForceSummary"]
    Stop["StopSignal"]
    end

    subgraph "CodeEntitySpace"
    InternalStage["InternalAgentSubStage.process()"]
    RunAgent["run_agent()"]
    AgentRunner["ToolLoopAgentRunner"]
    MaxStepsReached["logger.warning()"]
    SummaryPrompt["MAX_STEPS_REACHED_PROMPT"]
    
    InternalStage -->|calls| RunAgent
    RunAgent -->|reaches max_step| MaxStepsReached
    RunAgent -->|reaches max_step| SummaryPrompt
    SummaryPrompt -->|next step()| AgentRunner
    end

    Loop -.-> AgentRunner
    MaxHit -.-> SummaryPrompt
```

**Max Step Enforcement Logic:**
1. **Inject Summary Prompt**: When the limit is reached, `run_agent` injects the prompt: *"工具调用次数已达到上限...总结你的任务...直接回复用户"* [astrbot/core/astr_agent_run_util.py:145-151]().
2. **Disable Tools**: The tool capability is removed (`agent_runner.req.func_tool = None`) [astrbot/core/astr_agent_run_util.py:143-144]().
3. **Final Response**: The agent performs one last step to summarize findings [astrbot/core/astr_agent_run_util.py:134-152]().

Sources: [astrbot/core/astr_agent_run_util.py:116-152](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py:62-72]()

---

## Follow-up and Interruption Handling

AstrBot allows users to interrupt a running agent with new instructions or stop signals.

### Follow-up Instructions
1. **Capture**: `try_capture_follow_up` detects if a user message arrives while an agent is active for that session [astrbot/core/pipeline/process_stage/follow_up.py:176-210]().
2. **Ticketing**: A `FollowUpTicket` is generated and processed by the runner [astrbot/core/agent/runners/tool_loop_agent_runner.py:95-100]().
3. **Resume**: The agent loop checks for tickets at the start of each step and appends the new instruction with a system notice [astrbot/core/agent/runners/tool_loop_agent_runner.py:119-125]().

### Cancellation of Stopped Agent Runs
The `ActiveEventRegistry` provides a mechanism for immediate cancellation of stopped agent runs:
* **Registry**: When an agent runner is registered, it provides a `request_stop` callback registered with `active_event_registry` [astrbot/core/pipeline/process_stage/follow_up.py:39-46](), [astrbot/core/utils/active_event_registry.py:33-41]().
* **Immediate Stop**: `request_agent_stop_all` triggers the runner's stop request immediately [astrbot/core/utils/active_event_registry.py:73-91]().
* **Internal Exception**: The runner raises `_ToolExecutionInterrupted` to abort ongoing tool logic [astrbot/core/agent/runners/tool_loop_agent_runner.py:102-103](). If a stop is requested, `run_agent` aborts the current step and yields an aborted response [astrbot/core/astr_agent_run_util.py:153-180]().

Sources: [astrbot/core/agent/runners/tool_loop_agent_runner.py:95-125](), [astrbot/core/pipeline/process_stage/follow_up.py:39-46](), [astrbot/core/pipeline/process_stage/follow_up.py:176-210](), [astrbot/core/utils/active_event_registry.py:33-41](), [astrbot/core/utils/active_event_registry.py:73-91](), [astrbot/core/agent/runners/tool_loop_agent_runner.py:102-103](), [astrbot/core/astr_agent_run_util.py:153-180]()

---

# Page: Third-Party Agent Runners

# Third-Party Agent Runners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/response.py](astrbot/core/agent/response.py)
- [astrbot/core/agent/runners/tool_loop_agent_runner.py](astrbot/core/agent/runners/tool_loop_agent_runner.py)
- [astrbot/core/astr_agent_run_util.py](astrbot/core/astr_agent_run_util.py)
- [astrbot/core/pipeline/process_stage/method/agent_request.py](astrbot/core/pipeline/process_stage/method/agent_request.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py)
- [astrbot/core/pipeline/process_stage/stage.py](astrbot/core/pipeline/process_stage/stage.py)
- [dashboard/src/assets/mdi-subset/materialdesignicons-subset.css](dashboard/src/assets/mdi-subset/materialdesignicons-subset.css)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff)
- [dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2](dashboard/src/assets/mdi-subset/materialdesignicons-webfont-subset.woff2)
- [dashboard/src/i18n/locales/en-US/features/config-metadata.json](dashboard/src/i18n/locales/en-US/features/config-metadata.json)
- [dashboard/src/i18n/locales/ru-RU/features/config-metadata.json](dashboard/src/i18n/locales/ru-RU/features/config-metadata.json)
- [dashboard/src/i18n/locales/zh-CN/features/config-metadata.json](dashboard/src/i18n/locales/zh-CN/features/config-metadata.json)
- [tests/test_astr_agent_run_util.py](tests/test_astr_agent_run_util.py)
- [tests/test_tool_loop_agent_runner.py](tests/test_tool_loop_agent_runner.py)

</details>



This page documents the third-party agent runner integration system in AstrBot, which allows the framework to delegate AI conversation execution to external agent orchestration platforms instead of using the built-in `ToolLoopAgentRunner` [astrbot/core/pipeline/process_stage/stage.py:14-31]().

## Purpose and Scope

AstrBot's built-in agent runner provides native support for knowledge bases, personas, tool calling, and context management. However, specialized third-party platforms offer visual workflow builders and complex multi-agent orchestration that users may prefer to leverage.

The third-party agent runner system enables AstrBot to:
- Route conversation processing to external platforms: **Dify**, **Coze**, **DeerFlow**, and **Alibaba Cloud Bailian (Dashscope)** [dashboard/src/i18n/locales/en-US/features/config-metadata.json:16-22]().
- Maintain compatibility with AstrBot's platform adapters and pipeline stages via the `BaseAgentRunner` interface [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:53-57]().
- Support long-running streaming responses and intermediate tool status reporting [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:63-72]().

**Technical Constraints**: When using third-party runners, certain built-in features are bypassed:
- The built-in persona system is often superseded by the remote platform's instructions [dashboard/src/i18n/locales/en-US/features/config-metadata.json:132-146]().
- Conversation history management for LLM context is typically handled by the remote provider's session IDs rather than AstrBot's local database history [dashboard/src/i18n/locales/en-US/features/config-metadata.json:39-48]().

Sources: [astrbot/core/pipeline/process_stage/stage.py:14-31](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:16-48]()

## System Architecture and Data Flow

Third-party runners are integrated into the message processing pipeline. The system determines if a third-party runner should be invoked based on the `agent_runner` configuration [dashboard/src/i18n/locales/en-US/features/config-metadata.json:4-24](). When an event enters the pipeline, it passes through the processing stages which orchestrate the runner's lifecycle [astrbot/core/pipeline/process_stage/stage.py:28-31]().

The `ThirdPartyAgentSubStage` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:155-155()] manages the execution of these runners. It initializes the appropriate runner (`DifyAgentRunner`, `CozeAgentRunner`, `DashscopeAgentRunner`, `DeerFlowAgentRunner`) based on the `runner_type` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:7-15](). The `run_third_party_agent` function [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:53-83]() iterates through the runner's step execution, yielding streaming deltas or final results. An `_RunnerResultAggregator` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:85-112]() collects these chunks. A watchdog (`_start_stream_watchdog` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:115-139]()) is also implemented to ensure streams are consumed and runners are closed to prevent resource leaks.

Diagram: Runner Execution Sequence Flow
```mermaid
sequenceDiagram
    participant ProcessStage as "ProcessStage"
    participant AgentRequestSubStage as "AgentRequestSubStage"
    participant ThirdPartyAgentSubStage as "ThirdPartyAgentSubStage"
    participant Runner as "BaseAgentRunner"
    participant ExternalAPI as "External Agent Platform API"

    ProcessStage->>AgentRequestSubStage: "process(event)"
    AgentRequestSubStage->>ThirdPartyAgentSubStage: "process(event)"
    ThirdPartyAgentSubStage->>Runner: "reset(request, context, hooks, config)"
    ThirdPartyAgentSubStage->>Runner: "step_until_done(max_step)"
    loop Streaming Response
        Runner->>ExternalAPI: "API Request"
        ExternalAPI-->>Runner: "Streaming Chunk"
        Runner-->>ThirdPartyAgentSubStage: "yield AgentResponse(type='streaming_delta')"
        ThirdPartyAgentSubStage-->>AgentRequestSubStage: "yield"
        AgentRequestSubStage-->>ProcessStage: "yield"
    end
    Runner-->>ThirdPartyAgentSubStage: "yield AgentResponse(type='llm_result')"
    ThirdPartyAgentSubStage->>ThirdPartyAgentSubStage: "_RunnerResultAggregator.finalize()"
    ThirdPartyAgentSubStage-->>AgentRequestSubStage: "Final Result"
    AgentRequestSubStage-->>ProcessStage: "Final Result"
```
Sources: [astrbot/core/pipeline/process_stage/stage.py:14-31](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:53-139]()

## Runner Implementations

### Supported Runners and Configuration
The system identifies the specific third-party provider using configuration mappings defined in metadata schemas [dashboard/src/i18n/locales/en-US/features/config-metadata.json:26-82]().

| Runner Type | Logic Reference | Primary Class |
| :--- | :--- | :--- |
| `dashscope` | Alibaba Bailian Application | `DashscopeAgentRunner` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:8-10]() |
| `dify` | Remote Dify Workflow | `DifyAgentRunner` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:15-15]() |
| `coze` | ByteDance Coze API | `CozeAgentRunner` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:7-7]() |
| `deerflow` | DeerFlow Workflow | `DeerFlowAgentRunner` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:11-14]() |

Sources: [dashboard/src/i18n/locales/en-US/features/config-metadata.json:26-82](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:7-15]()

### Execution Logic and Safety
Third-party runners adhere to pipeline processing standards and streaming timeout strategies [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:162-176]().

- **Streaming Handling**: When `streaming_response` is enabled, the runner yields intermediate chunks which are processed by `run_third_party_agent` [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:53-83]().
- **Timeout Management**: `stream_consumption_close_timeout_sec` ensures abandoned streams are closed automatically to prevent deadlocks and socket leaks [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:167-176]().

Sources: [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:53-83](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:167-176]()

## Data Mapping: Code Entity Space

This diagram bridges the configuration space to the internal classes responsible for execution using actual codebase entities.

Diagram: Entity Transformation and Code Mapping
```mermaid
graph TD
    subgraph "Configuration_Space"
        AGENT_RUNNER_CFG["astrbot_config['agent_runner']"]
        PROVIDER_SETTINGS_CFG["astrbot_config['provider_settings']"]
    end

    subgraph "Core_Logic_Entities"
        PROCESS_STAGE["ProcessStage"]
        AGENT_REQUEST_SUBSTAGE["AgentRequestSubStage"]
        THIRD_PARTY_AGENT_SUBSTAGE["ThirdPartyAgentSubStage"]
        BASE_AGENT_RUNNER["BaseAgentRunner"]
        ASTR_MESSAGE_EVENT["AstrMessageEvent"]
    end

    subgraph "Specialized_Runners"
        DASH_RUNNER["DashscopeAgentRunner"]
        DIFY_RUNNER["DifyAgentRunner"]
        COZE_RUNNER["CozeAgentRunner"]
        DEER_RUNNER["DeerFlowAgentRunner"]
    end

    PROCESS_STAGE --> AGENT_REQUEST_SUBSTAGE
    AGENT_REQUEST_SUBSTAGE -->|Determines runner_type| THIRD_PARTY_AGENT_SUBSTAGE
    AGENT_RUNNER_CFG -->|Configures| AGENT_REQUEST_SUBSTAGE
    PROVIDER_SETTINGS_CFG -->|Configures| THIRD_PARTY_AGENT_SUBSTAGE
    ASTR_MESSAGE_EVENT -->|Input to| THIRD_PARTY_AGENT_SUBSTAGE
    THIRD_PARTY_AGENT_SUBSTAGE -->|Initializes and runs| BASE_AGENT_RUNNER
    BASE_AGENT_RUNNER <|-- DASH_RUNNER
    BASE_AGENT_RUNNER <|-- DIFY_RUNNER
    BASE_AGENT_RUNNER <|-- COZE_RUNNER
    BASE_AGENT_RUNNER <|-- DEER_RUNNER
```
Sources: [astrbot/core/pipeline/process_stage/stage.py:14-31](), [astrbot/core/pipeline/process_stage/method/agent_sub_stages/third_party.py:155-161](), [dashboard/src/i18n/locales/en-US/features/config-metadata.json:4-82]()

## Conversation Management

Unlike the internal runner which uses a SQLite-backed history, third-party runners rely on external session identifiers.

### Session Persistence
AstrBot tracks external session identifiers via event extras and session bindings to ensure context continuity across platforms [dashboard/src/i18n/locales/en-US/features/config-metadata.json:26-82]().

- **Dify**: Configures workflow input variables and output keys [dashboard/src/i18n/locales/en-US/features/config-metadata.json:28-37]().
- **Coze**: Manages conversation history via `auto_save_history` and `bot_id` [dashboard/src/i18n/locales/en-US/features/config-metadata.json:39-48]().
- **Dashscope**: Utilizes application IDs and pipeline IDs for knowledge base integration [dashboard/src/i18n/locales/en-US/features/config-metadata.json:50-64]().
- **DeerFlow**: Supports assistant ID, plan mode, and thinking capabilities [dashboard/src/i18n/locales/en-US/features/config-metadata.json:66-81]().

Sources: [dashboard/src/i18n/locales/en-US/features/config-metadata.json:26-81]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/computer/booters/base.py](astrbot/core/computer/booters/base.py)
- [astrbot/core/computer/booters/boxlite.py](astrbot/core/computer/booters/boxlite.py)
- [astrbot/core/computer/booters/shell_background.py](astrbot/core/computer/booters/shell_background.py)
- [astrbot/core/computer/booters/shipyard.py](astrbot/core/computer/booters/shipyard.py)
- [astrbot/core/computer/booters/shipyard_neo.py](astrbot/core/computer/booters/shipyard_neo.py)
- [astrbot/core/computer/olayer/__init__.py](astrbot/core/computer/olayer/__init__.py)
- [astrbot/core/computer/olayer/browser.py](astrbot/core/computer/olayer/browser.py)
- [astrbot/core/computer/olayer/filesystem.py](astrbot/core/computer/olayer/filesystem.py)
- [astrbot/core/computer/olayer/shell.py](astrbot/core/computer/olayer/shell.py)
- [astrbot/core/skills/neo_skill_sync.py](astrbot/core/skills/neo_skill_sync.py)
- [astrbot/core/skills/skill_manager.py](astrbot/core/skills/skill_manager.py)
- [dashboard/src/components/shared/PersonaCapabilitiesEditor.vue](dashboard/src/components/shared/PersonaCapabilitiesEditor.vue)
- [scripts/run_pytests_ci.sh](scripts/run_pytests_ci.sh)
- [tests/test_computer_skill_sync.py](tests/test_computer_skill_sync.py)
- [tests/test_shipyard_neo_booter.py](tests/test_shipyard_neo_booter.py)
- [tests/test_skill_manager_sandbox_cache.py](tests/test_skill_manager_sandbox_cache.py)
- [tests/test_skill_metadata_enrichment.py](tests/test_skill_metadata_enrichment.py)

</details>



## Purpose and Scope
The Skills System provides AstrBot with executable capabilities that can be dynamically loaded and invoked by AI agents during tool-calling workflows. Skills are instruction bundles and code packaged as directories containing a `SKILL.md` descriptor file. The system supports **Local Skills** (user-uploaded or locally stored), **Plugin Skills**, **Built-in Skills**, and **Neo Skills** (cloud-managed skills with a promotion workflow via the Shipyard Neo platform).

The system operates under three runtime modes configured via `computer_use_runtime`:
- **`local`**: Executes directly on the host via `LocalBooter` [astrbot/core/computer/computer_client.py:20-20]().
- **`sandbox`**: Executes within isolated sandbox runtimes such as `ShipyardNeoBooter` [astrbot/core/computer/booters/shipyard_neo.py:16-17]() or `BoxliteBooter` [astrbot/core/computer/booters/boxlite.py:132-133]().
- **`none`**: Skills disabled.

Sources: [astrbot/core/skills/skill_manager.py:100-114](), [astrbot/core/computer/computer_client.py:20-20](), [astrbot/core/computer/booters/shipyard_neo.py:16-17](), [astrbot/core/computer/booters/boxlite.py:132-133]()

---

## Skills Architecture Overview

The architecture bridges domain concepts (Natural Language Space) to internal Python modules, data classes, and booters (Code Entity Space).

Title: "Skills System Architecture and Code Mapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace [User & AI Agent Concepts]"
        NLS_Local["Local Skill Bundle"]
        NLS_Neo["Neo Cloud Skill"]
        NLS_Sandbox["Sandbox Preset Skill"]
    end

    subgraph "CodeEntitySpace [Python Modules & Classes]"
        CE_Mgr["SkillManager (astrbot/core/skills/skill_manager.py)"]
        CE_Info["SkillInfo (astrbot/core/skills/skill_manager.py)"]
        CE_Sync["NeoSkillSyncManager (astrbot/core/skills/neo_skill_sync.py)"]
        CE_Booter["ShipyardNeoBooter (astrbot/core/computer/booters/shipyard_neo.py)"]
    end

    NLS_Local --> CE_Mgr
    NLS_Neo --> CE_Sync
    NLS_Sandbox --> CE_Booter
    CE_Mgr --> CE_Info
    CE_Sync --> CE_Mgr
```
Sources: [astrbot/core/skills/skill_manager.py:100-114](), [astrbot/core/skills/neo_skill_sync.py:121-132](), [astrbot/core/computer/booters/shipyard_neo.py:16-17]()

---

## Skill Structure and Metadata

### SKILL.md Specification
Every skill must contain a `SKILL.md` file. The `SkillManager` parses the YAML frontmatter from this file to extract metadata for the LLM's system prompt using `_parse_frontmatter_description()` [astrbot/core/skills/skill_manager.py:115-150](). If only a legacy `skill.md` exists, `_normalize_skill_markdown_path()` renames it to the canonical `SKILL.md` in-place [astrbot/core/skills/skill_manager.py:71-97]().

Title: "Metadata Parsing and Progressive Disclosure Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace [LLM Prompt Inventory]"
        NLP_Prompt["System Prompt Skill Summary"]
        NLP_Body["Progressive Disclosure (SKILL.md)"]
    end

    subgraph "CodeEntitySpace [Parsing & Formatting Functions]"
        CE_Parse["_parse_frontmatter_description() (astrbot/core/skills/skill_manager.py)"]
        CE_Prompt["build_skills_prompt() (astrbot/core/skills/skill_manager.py)"]
        CE_San["_sanitize_prompt_path_for_prompt() (astrbot/core/skills/skill_manager.py)"]
    end

    NLP_Prompt --> CE_Prompt
    CE_Prompt --> CE_Parse
    CE_Prompt --> CE_San
    CE_Parse --> NLP_Body
```
Sources: [astrbot/core/skills/skill_manager.py:115-150](), [astrbot/core/skills/skill_manager.py:167-182](), [astrbot/core/skills/skill_manager.py:212-224]()

### Skill Sources and Priority
AstrBot aggregates skills from multiple sources as defined in `SkillInfo`:
1. **Workspace Skills**: Request-scoped skills in `/workspace/skills` [astrbot/core/skills/skill_manager.py:29-30]().
2. **Local Skills**: Stored in `data/skills/` and discovered via `get_astrbot_skills_path()` [astrbot/core/skills/skill_manager.py:21-21]().
3. **Plugin Skills**: Bundled within plugin `skills/` directories, tracked via `star_registry` in `_collect_sync_skill_dirs()` [astrbot/core/computer/computer_client.py:102-118]().
4. **Sandbox Preset Skills**: Discovered inside sandbox runtimes, marked with `source_type="sandbox_only"` [astrbot/core/skills/skill_manager.py:109-112]().

Sources: [astrbot/core/skills/skill_manager.py:21-112](), [astrbot/core/computer/computer_client.py:102-135]()

---

## Local Skills Management

### SkillManager Operations
The `SkillManager` handles local skill lifecycles and manages sandbox skill caching via `sandbox_skills_cache.json` [astrbot/core/skills/skill_manager.py:25-26]().

| Function / Class | Role |
|------------------|------|
| `SkillInfo` | Data class representing a skill's name, description, path, active status, source type, and preset flags [astrbot/core/skills/skill_manager.py:100-114](). |
| `SkillManager.list_skills()` | Aggregates local skills and cached sandbox preset skills into `SkillInfo` objects [astrbot/core/skills/skill_manager.py:118-123](). |
| `SkillManager.build_skills_prompt()` | Generates the markdown-formatted skill inventory for the AI agent, using progressive disclosure [astrbot/core/skills/skill_manager.py:210-216](). |

### Prompt Security and Sanitization
To prevent prompt injection via crafted skill metadata, the system applies strict sanitization:
- `_sanitize_prompt_path_for_prompt()`: Strips dangerous characters and normalizes Windows paths [astrbot/core/skills/skill_manager.py:167-182]().
- `_sanitize_prompt_description()`: Removes backticks and control characters [astrbot/core/skills/skill_manager.py:185-189]().
- `_sanitize_skill_display_name()`: Validates skill names against `_SKILL_NAME_RE` [astrbot/core/skills/skill_manager.py:192-195]().

Sources: [astrbot/core/skills/skill_manager.py:25-26](), [astrbot/core/skills/skill_manager.py:100-114](), [astrbot/core/skills/skill_manager.py:167-195](), [astrbot/core/skills/skill_manager.py:210-216]()

---

## Neo Skills Platform Integration

Neo Skills provide a workflow for skill development, versioning, and cloud distribution via the `shipyard_neo` runtime.

Title: "Neo Skill Sync and Code Interaction Flow"
```mermaid
sequenceDiagram
    participant Manager as "NeoSkillSyncManager"
    participant Client as "BayClient (shipyard_neo)"
    participant FS as "Local Filesystem"
    participant SkillMgr as "SkillManager"

    Manager->>Client: "list_releases(skill_key)"
    Client-->>Manager: "Release Metadata"
    Manager->>Client: "find_active_stable_release()"
    Manager->>Client: "get_release_payload(release_id)"
    Client-->>Manager: "ZIP Payload"
    Manager->>FS: "Extract to data/skills/neo_*"
    Manager->>SkillMgr: "Update Local Inventory"
```
Sources: [astrbot/core/skills/neo_skill_sync.py:121-132](), [astrbot/core/computer/booters/shipyard_neo.py:21-22]()

---

## Sandbox Synchronization

When using a sandbox runtime, local skills must be synchronized to the isolated environment.

### Sync Implementation
1. **Collection**: `_collect_sync_skill_dirs()` scans local and plugin-provided skill directories, filtering by activated plugins in `star_registry` [astrbot/core/computer/computer_client.py:102-135]().
2. **Unpacking**: Skills are synced to `/workspace/skills` within the sandbox [astrbot/core/skills/skill_manager.py:29-30]().
3. **Execution Components**: `NeoPythonComponent`, `NeoShellComponent`, and `NeoFileSystemComponent` execute skill code within the `Sandbox` instance [astrbot/core/computer/booters/shipyard_neo.py:51-165]().

### Session Isolation and Idle Cleanup
- `_schedule_cua_idle_cleanup()` schedules container shutdown after `cua_idle_timeout` elapses [astrbot/core/computer/computer_client.py:52-89]().
- `booter.shutdown()` cleans up sandbox resources [astrbot/core/computer/booters/base.py:39-47]().

Sources: [astrbot/core/computer/computer_client.py:52-135](), [astrbot/core/computer/booters/shipyard_neo.py:51-165](), [astrbot/core/computer/booters/base.py:39-47]()

---

# Page: Plugin System (Stars)

# Plugin System (Stars)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)

</details>



The Plugin System in AstrBot provides an extensibility framework that allows developers to add custom functionality through modular components called "Stars". This system enables plugins to handle messages, register commands, integrate with LLMs as tools, and extend the bot's capabilities without modifying core code.

**Scope**: This document covers plugin architecture, discovery, registration, lifecycle management, event handling, configuration, and marketplace integration.

---

## Plugin Architecture

All plugins inherit from the `Star` base class, which provides automatic registration and common functionality. Metadata for each plugin is encapsulated in `StarMetadata` [astrbot/core/star/star.py:18-88](), which stores information like the plugin's name, version, supported platforms, and required AstrBot version [astrbot/core/star/star.py:24-70](). The metadata also tracks internationalization strings [astrbot/core/star/star.py:72-73]() and custom frontend pages [astrbot/core/star/star.py:75-76]().

Plugin registration is handled via `star_registry` and `star_map` [astrbot/core/star/star.py:9-11]().

Title: Plugin Architecture Overview
```mermaid
graph TB
    ["Star<br/>(astrbot/core/star/base.py)"] --> MyPlugin["MyPlugin(Star)<br/>User-defined plugin"]
    MyPlugin --> ["StarMetadata<br/>(astrbot/core/star/star.py)"]
    
    subgraph "Automatic Registration"
        star_registry["star_registry: list[StarMetadata]<br/>(astrbot/core/star/star.py:9)"]
        star_map["star_map: dict[str, StarMetadata]<br/>(astrbot/core/star/star.py:10)"]
    end
    
    ["Star<br/>(astrbot/core/star/base.py)"] --> star_registry
    ["Star<br/>(astrbot/core/star/base.py)"] --> star_map
    
    subgraph "Plugin Lifecycle"
        initialize["initialize()<br/>Called when plugin activates"]
        terminate["terminate()<br/>Called when plugin deactivates"]
    end
    
    ["Star<br/>(astrbot/core/star/base.py)"] --> initialize
    ["Star<br/>(astrbot/core/star/base.py)"] --> terminate
```
Sources: [astrbot/core/star/star.py:9-88](), [astrbot/core/star/star_manager.py:48-53](), [astrbot/core/star/__init__.py:4-8]()

For details, see [Plugin Architecture and Lifecycle](#7.1).

---

## Plugin Loading and Registration

The `PluginManager` [astrbot/core/star/star_manager.py:191]() discovers plugins from user and built-in plugin directories [astrbot/core/star/star_manager.py:202-209](). During loading, the system checks for `requirements.txt` and performs a pre-check to install missing dependencies via `pip_installer` using a `MissingRequirementsPlan` to minimize redundant installations [astrbot/core/star/star_manager.py:137-189]().

Title: Plugin Loading Logic
```mermaid
graph LR
    PM["PluginManager<br/>(astrbot/core/star/star_manager.py)"]
    
    subgraph "User Plugins"
        UserDir["data/plugins/"]
        PluginA["plugin_a/<br/>├── main.py<br/>├── metadata.yaml<br/>├── requirements.txt<br/>├── _conf_schema.json<br/>└── logo.png"]
    end
    
    subgraph "Built-in Plugins"
        ReservedDir["astrbot/builtin_stars/"]
        PluginB["builtin_plugin/<br/>├── main.py<br/>└── metadata.yaml"]
    end
    
    PM --> UserDir
    PM --> ReservedDir
    UserDir --> PluginA
    ReservedDir --> PluginB
```
Sources: [astrbot/core/star/star_manager.py:137-209](), [tests/test_plugin_manager.py:60-85]()

For details, see [Plugin Loading and Registration](#7.2).

---

## Event Handlers and Command Registration

Plugins use registration mechanisms to bind event hooks and commands, which are managed by the `star_handlers_registry` [astrbot/core/star/star_handler.py:14](). The system supports a wide range of event types defined in `EventType` [astrbot/core/star/star_handler.py:54]() including message events and LLM-related hooks. Metadata about registered handlers is tracked in `StarMetadata` via `star_handler_full_names` [astrbot/core/star/star.py:57-58]().

Title: Handler Registration Flow
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        UserCode["Plugin registers handlers"]
        EventDispatch["Core dispatches events"]
    end

    subgraph "Code_Entity_Space"
        shr["star_handlers_registry<br/>(astrbot/core/star/star_handler.py:14)"]
        SM["StarMetadata<br/>(astrbot/core/star/star.py:18)"]
        ET["EventType enum<br/>(astrbot/core/star/star_handler.py)"]
    end
    
    UserCode --> shr
    EventDispatch --> shr
    shr -- "filters by" --> ET
    SM -- "references" --> shr
```
Sources: [astrbot/core/star/star_manager.py:54](), [astrbot/core/star/star.py:57-58]()

For details, see [Event Handlers and Command Registration](#7.3).

---

## Plugin Configuration and Storage

Plugins define their configuration UI schemas and persistent data is managed via the plugin manager and `PluginKVStoreMixin` [astrbot/core/utils/plugin_kv_store.py:9-28](). The context interface provides seamless access to storage and state across plugin lifecycles.

Sources: [astrbot/core/utils/plugin_kv_store.py:9-28](), [astrbot/core/star/star_manager.py:191-211]()

For details, see [Plugin Configuration and Storage](#7.4).

---

## Plugin Marketplace and Installation

The marketplace allows users to install plugins from remote registries. The installation flow includes git operations via `_PluginUpdater` [astrbot/core/star/star_manager.py:195](), version validation via `PluginVersionUnsupportedError` [astrbot/core/star/star_manager.py:66](), and dependency resolution using `plan_missing_requirements_install` [astrbot/core/star/star_manager.py:142]().

Title: Installation Sequence
```mermaid
sequenceDiagram
    participant UI as "Dashboard UI (ExtensionPage.vue)"
    participant PM as "PluginManager (astrbot/core/star/star_manager.py)"
    participant Updator as "_PluginUpdater (astrbot/core/star/updater.py)"
    participant Pip as "pip_installer (astrbot/core/pip_installer.py)"
    
    UI->>PM: install_plugin()
    PM->>Updator: clone_repository()
    PM->>PM: _install_requirements_with_precheck()
    PM->>Pip: install(requirements_path)
    PM->>PM: load_plugin()
    PM-->>UI: Installation Success
```
Sources: [astrbot/core/star/star_manager.py:137-195](), [astrbot/core/star/updater.py:55]()

For details, see [Plugin Marketplace and Installation](#7.5).

---

## Hot Reload and Development

When enabled via `ASTRBOT_RELOAD=1`, the system watches for file changes in the plugin directories using `awatch` [astrbot/core/star/star_manager.py:58-60](). Upon change detection, it triggers reloading of the affected plugin modules to allow development without full system restarts.

Title: Hot Reload Discovery
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Change["User saves main.py"]
        HotReload["System reloads plugin"]
    end
    
    subgraph "Code_Entity_Space"
        Watch["awatch(path)<br/>(astrbot/core/star/star_manager.py:58)"]
        Filter["PythonFilter()<br/>(astrbot/core/star/star_manager.py:58)"]
        Reload["PluginManager.reload_plugin()<br/>(astrbot/core/star/star_manager.py)"]
    end
    
    Change --> Watch
    Watch --> Filter
    Filter --> Reload
    Reload --> HotReload
```
Sources: [astrbot/core/star/star_manager.py:57-64]()

For details, see [Hot Reload and Development](#7.6).

---

# Page: Plugin Architecture and Lifecycle

# Plugin Architecture and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [docs/en/dev/star/guides/listen-message-event.md](docs/en/dev/star/guides/listen-message-event.md)
- [docs/en/dev/star/guides/send-message.md](docs/en/dev/star/guides/send-message.md)
- [docs/zh/dev/star/guides/ai.md](docs/zh/dev/star/guides/ai.md)
- [docs/zh/dev/star/guides/listen-message-event.md](docs/zh/dev/star/guides/listen-message-event.md)
- [docs/zh/dev/star/guides/other.md](docs/zh/dev/star/guides/other.md)
- [docs/zh/dev/star/guides/send-message.md](docs/zh/dev/star/guides/send-message.md)
- [docs/zh/dev/star/guides/simple.md](docs/zh/dev/star/guides/simple.md)
- [docs/zh/dev/star/plugin.md](docs/zh/dev/star/plugin.md)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)

</details>



## Purpose and Scope

This document details the plugin system architecture in AstrBot—commonly referred to as the "Star" system. It covers plugin discovery, module loading, the `Star` base class and `StarMetadata` structures, automatic registration via Python subclass hooks, dependency management, the plugin lifecycle from initialization to termination, event handler binding, and runtime hot-reloading mechanisms.

---

## 1. Overview of the Star System

AstrBot's extensibility relies on the "Star" abstraction, where all custom plugins inherit from the `Star` base class [astrbot/core/star/base.py:19-114](). Plugins are automatically discovered, loaded, and registered through Python's `__init_subclass__` hook mechanism [astrbot/core/star/base.py:64-75](), eliminating the need for manual class registration decorators.

**Key Architecture Components:**

| Component | Code Entity / Location | Purpose |
|-----------|------------------------|---------|
| `Star` | `[astrbot/core/star/base.py:19-114]()` | Base class for all plugins, providing KV store and command parsing mixins. |
| `StarMetadata` | `[astrbot/core/star/star.py:17-88]()` | Dataclass container holding plugin metadata, version, active state, and configuration. |
| `PluginManager` | `[astrbot/core/star/star_manager.py:191-2179]()` | Orchestrates plugin lifecycle operations including discovery, requirements installation, loading, reloading, and uninstallation. |
| `star_registry` | `[astrbot/core/star/star.py:9-9]()` | Global list of all registered plugin metadata instances. |
| `star_map` | `[astrbot/core/star/star.py:10-11]()` | Dictionary mapping module paths (`__module__`) to `StarMetadata`. |
| `StarTools` | `[astrbot/core/star/star_tools.py:20-222]()` (exported via `[astrbot/core/star/__init__.py:8]()`) | Static utility class providing plugin developers with core system access. |

Sources: `[astrbot/core/star/star.py:9-88]`, `[astrbot/core/star/star_manager.py:191-215]`, `[astrbot/core/star/base.py:19-114]`

---

## 2. Plugin Discovery and File Structure

### Discovery Paths

The `PluginManager` scans two primary directories for plugins during initialization and reloading:

- **User Plugins Path:** `data/plugins/` (accessed via `self.plugin_store_path`) `[astrbot/core/star/star_manager.py:202-203]()`
- **Reserved Builtin Plugins Path:** `astrbot/builtin_stars/` (accessed via `self.reserved_plugin_path`) `[astrbot/core/star/star_manager.py:205-207]()`

Each plugin must reside in its own subdirectory containing an entry point module (`main.py` or `<dir_name>.py`) `[astrbot/core/star/star_manager.py:348-384]()`.

**Standard Plugin Directory Layout:**
```
data/plugins/my_plugin/
├── main.py              # Entry point module
├── metadata.yaml        # Plugin metadata and version requirements
├── requirements.txt     # Python package dependencies (optional)
├── _conf_schema.json    # Configuration UI schema (optional)
├── logo.png             # Plugin logo image (optional)
├── .astrbot-plugin/
│   └── i18n/            # Internationalization JSON files (optional)
└── README.md            # Plugin documentation (optional)
```

Sources: `[astrbot/core/star/star_manager.py:202-210]`, `[astrbot/core/star/star_manager.py:348-384]`, `[tests/test_plugin_manager.py:60-105]()`

### Module Discovery Architecture

Title: "Plugin Module Discovery Workflow"
```mermaid
graph TB
    Start["PluginManager._get_plugin_modules()"]
    CheckUser["data/plugins/ exists?"]
    ScanUser["Scan user plugins store"]
    CheckReserved["astrbot/builtin_stars/ exists?"]
    ScanReserved["Scan reserved plugins<br/>Mark reserved=True"]
    ForEachDir["For each plugin subdirectory"]
    CheckMainPy["main.py exists?"]
    CheckDirPy["dirname.py exists?"]
    AddModule["Add module info to list:<br/>name, module, module_path"]
    Skip["Skip directory"]
    Return["Return discovered modules list"]
    
    Start --> CheckUser
    CheckUser -->|Yes| ScanUser
    CheckUser -->|No| CheckReserved
    ScanUser --> CheckReserved
    CheckReserved -->|Yes| ScanReserved
    CheckReserved -->|No| ForEachDir
    ScanReserved --> ForEachDir
    ForEachDir --> CheckMainPy
    CheckMainPy -->|Yes| AddModule
    CheckMainPy -->|No| CheckDirPy
    CheckDirPy -->|Yes| AddModule
    CheckDirPy -->|No| Skip
    AddModule --> ForEachDir
    Skip --> ForEachDir
    ForEachDir -->|Done| Return
```

Sources: `[astrbot/core/star/star_manager.py:348-384]`

---

## 3. Star Base Class and Automatic Registration

### The Star Base Class

All plugins inherit from the `Star` base class, which provides execution context, persistent storage via key-value mixins, and command parsing capabilities `[astrbot/core/star/base.py:19-114]()`.

**Key Mixins and Attributes:**
- `CommandParserMixin`: Parses command arguments and options `[astrbot/core/star/base.py:19]()`.
- `PluginKVStoreMixin`: Provides plugin-scoped storage methods (`put_kv_data`, `get_kv_data`, `delete_kv_data`) backed by the database `[astrbot/core/utils/plugin_kv_store.py:9-28]()`.
- `self.context`: Instance of `Context` `[astrbot/core/star/context.py]` injected at instantiation `[astrbot/core/star/base.py:30-40]()`.

Sources: `[astrbot/core/star/base.py:19-114]`, `[astrbot/core/utils/plugin_kv_store.py:9-29]`

### Automatic Registration via `__init_subclass__`

When a class inherits from `Star`, Python's `__init_subclass__` hook automatically registers it into global data structures without requiring explicit decorators on the class `[astrbot/core/star/base.py:64-75]()`.

```python
def __init_subclass__(cls, **kwargs):
    super().__init_subclass__(**kwargs)
    if not star_map.get(cls.__module__):
        metadata = StarMetadata(
            star_cls_type=cls,
            module_path=cls.__module__,
        )
        star_map[cls.__module__] = metadata
        star_registry.append(metadata)
    else:
        star_map[cls.__module__].star_cls_type = cls
        star_map[cls.__module__].module_path = cls.__module__
```

**Registration Mechanics:**
- Registration occurs at import time when the module is loaded `[astrbot/core/star/base.py:64-75]()`.
- Uses `cls.__module__` as the unique mapping key in `star_map` `[astrbot/core/star/star.py:10-11]()`.
- Creates a `StarMetadata` object instantly, allowing core management systems to track the plugin prior to instantiation `[astrbot/core/star/base.py:66-72]()`.

Sources: `[astrbot/core/star/base.py:64-75]`, `[astrbot/core/star/star.py:9-12]`

---

## 4. Plugin Metadata System

### StarMetadata Structure

The `StarMetadata` dataclass contains descriptive properties, runtime states, version specs, and configuration references for a plugin `[astrbot/core/star/star.py:17-88]()`.

| Field Name | Type | Description |
|------------|------|-------------|
| `name` | `str | None` | Internal plugin identifier `[astrbot/core/star/star.py:24]()`. |
| `author` | `str | None` | Plugin author name `[astrbot/core/star/star.py:26]()`. |
| `desc` | `str | None` | Full plugin description `[astrbot/core/star/star.py:28]()`. |
| `version` | `str | None` | Plugin semantic version string `[astrbot/core/star/star.py:32]()`. |
| `repo` | `str | None` | Remote Git repository URL `[astrbot/core/star/star.py:34]()`. |
| `star_cls_type` | `type[Star] | None` | The uninstantiated `Star` subclass `[astrbot/core/star/star.py:37]()`. |
| `star_cls` | `Star | None` | The live instantiated plugin object `[astrbot/core/star/star.py:42]()`. |
| `module` | `ModuleType | None` | Imported Python module object `[astrbot/core/star/star.py:44]()`. |
| `activated` | `bool` | Running state flag (`True` when active) `[astrbot/core/star/star.py:51]()`. |
| `astrbot_version` | `str | None` | Required AstrBot PEP 440 specifier (e.g., `>=4.13.0`) `[astrbot/core/star/star.py:69-70]()`. |
| `support_platforms` | `list[str]` | Compatible platform adapter IDs `[astrbot/core/star/star.py:66-67]()`. |
| `i18n` | `dict` | Localized metadata dictionaries `[astrbot/core/star/star.py:72-73]()`. |
| `pages` | `list[dict]` | Dashboard extension pages metadata `[astrbot/core/star/star.py:75]()`. |

Sources: `[astrbot/core/star/star.py:17-88]`

---

## 5. Plugin Loading Lifecycle and Requirements Installation

### Loading Sequence and Data Flow

The `PluginManager` manages the loading process, dependency checks via `plan_missing_requirements_install`, and package installation via `pip_installer` `[astrbot/core/star/star_manager.py:137-189]()`.

Title: "Plugin Loading and Initialization Sequence"
```mermaid
sequenceDiagram
    participant PM as "PluginManager"
    participant FS as "File System"
    participant PIP as "pip_installer"
    participant SYS as "sys.modules"
    participant REG as "star_registry"
    participant CTX as "Context"
    
    Note over PM: "PluginManager.load() invoked"
    PM->>FS: "_get_plugin_modules()"
    FS-->>PM: "Discovered plugin modules list"
    
    loop "For each plugin module"
        PM->>FS: "Check requirements.txt"
        alt "requirements.txt present"
            PM->>PIP: "_install_requirements_with_precheck()"
            PIP->>PIP: "plan_missing_requirements_install()"
            PIP->>PIP: "Install missing package dependencies"
        end
        
        PM->>SYS: "__import__(module_path)"
        Note over SYS: "__init_subclass__ executed"
        SYS->>REG: "Populate/Update StarMetadata in star_map"
        SYS-->>PM: "Loaded module object"
        
        PM->>FS: "Load metadata.yaml & i18n JSON"
        PM->>FS: "Load _conf_schema.json"
        
        alt "Plugin is activated"
            PM->>REG: "metadata.star_cls = star_cls_type(context, config)"
            PM->>PM: "Bind event handlers via functools.partial"
        end
        
        PM->>REG: "metadata.activated = True"
        PM->>PM: "Validate astrbot_version compatibility"
    end
    
    PM-->>CTX: "All plugins loaded successfully"
```

Sources: `[astrbot/core/star/star_manager.py:137-189]`, `[astrbot/core/star/star_manager.py:789-1104]`

---

## 6. Event Handler Registration, Binding, and Code Entity Space Bridge

Event handlers (commands, message filters, and event hooks) are registered using decorators and stored in `star_handlers_registry` `[astrbot/core/star/star_handler.py:1-69]()`. During plugin instantiation, `PluginManager` binds these handlers to the live plugin instance using `functools.partial`.

### Natural Language Space to Code Entity Space: Event Handling

Title: "Event Routing from Natural Language to Code Entities"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["User types command /hello"]
        NL2["Incoming platform message event"]
    end

    subgraph "CodeEntitySpace"
        CE1["StarMetadata"]
        CE2["star_handlers_registry"]
        CE3["Star subclass method<br/>async def hello(self, event)"]
        CE4["PluginManager binding<br/>functools.partial"]
    end

    NL2 --> CE2
    CE1 --> CE4
    CE3 --> CE4
    CE4 --> CE2
    NL1 --> CE3
```

**Bridge Description:**
- **Natural Language Space:** Refers to user interactions, chat commands, and platform message events.
- **Code Entity Space:** Comprises `StarMetadata` instances (`[astrbot/core/star/star.py:17-88]()`), `star_handlers_registry` (`[astrbot/core/star/star_handler.py:1-69]()`), and decorated plugin methods bound via `functools.partial`.

Sources: `[astrbot/core/star/star_manager.py:972-982]`, `[astrbot/core/star/star_handler.py:1-69]`, `[astrbot/core/star/star.py:17-88]`

### Second Code-Entity Bridge: Tool Registration and Invocation

Title: "Tool Registration Bridge from Plugin Definitions to Agent Loop"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL3["User prompts agent to call a tool (e.g. weather)"]
    end

    subgraph "CodeEntitySpace"
        CE5["FunctionTool / dataclass<br/>BilibiliTool"]
        CE6["Context.add_llm_tools()"]
        CE7["llm_tools manager"]
        CE8["tool_loop_agent() execution"]
    end

    NL3 --> CE8
    CE5 --> CE6
    CE6 --> CE7
    CE7 --> CE8
```

**Bridge Description:**
- **Natural Language Space:** User queries requiring external tool execution (e.g., retrieving weather or searching videos).
- **Code Entity Space:** `FunctionTool` dataclass definitions (`[docs/zh/dev/star/guides/ai.md:37-66]()`), registration via `Context.add_llm_tools()` (`[docs/zh/dev/star/guides/ai.md:68-82]()`), and execution inside `tool_loop_agent()` (`[docs/zh/dev/star/guides/ai.md:122-144]()`).

Sources: `[docs/zh/dev/star/guides/ai.md:37-144]`

---

## 7. Hot Reload and Module Management

### Reload Architecture

The plugin system supports runtime hot reloading by purging plugin modules from `sys.modules` and re-executing discovery and loading `[astrbot/core/star/star_manager.py:58-64]`, `[astrbot/core/star/star_manager.py:733-787]()`. This can be triggered via the dashboard API or automatically monitored by `watchfiles` when `ASTRBOT_RELOAD=1`.

Title: "Plugin Hot Reload and Purge Workflow"
```mermaid
graph TB
    Start["reload(plugin_name)"]
    Lock["Acquire plugin manager lock"]
    FindMeta["Locate StarMetadata"]
    
    CallTerminate["Call plugin.terminate()"]
    Unbind["Unbind event handlers & tools"]
    
    ClearMaps["Remove from star_map & star_registry"]
    
    Purge["_purge_modules() from sys.modules"]
    
    Reload["Execute load sequence for plugin"]
    
    Start --> Lock
    Lock --> FindMeta
    FindMeta --> CallTerminate
    CallTerminate --> Unbind
    Unbind --> ClearMaps
    ClearMaps --> Purge
    Purge --> Reload
    Reload --> End["Return reload success status"]
```

### Lifecycle Hooks

- **`initialize(self)`**: Asynchronous hook invoked after instantiation and handler binding. Plugins execute initialization logic here `[astrbot/core/star/base.py:107-108]()`.
- **`terminate(self)`**: Asynchronous hook invoked prior to unloading, disabling, or reloading a plugin. Used to release external connections and resources `[astrbot/core/star/base.py:110-111]`, `[astrbot/core/star/star_manager.py:1166-1176]()`.

Sources: `[astrbot/core/star/base.py:107-114]`, `[astrbot/core/star/star_manager.py:58-64]`, `[astrbot/core/star/star_manager.py:733-787]`, `[astrbot/core/star/star_manager.py:1166-1176]`

---

# Page: Plugin Loading and Registration

# Plugin Loading and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/agent/handoff.py](astrbot/core/agent/handoff.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/subagent_orchestrator.py](astrbot/core/subagent_orchestrator.py)
- [astrbot/core/utils/core_constraints.py](astrbot/core/utils/core_constraints.py)
- [astrbot/core/utils/desktop_core_lock.py](astrbot/core/utils/desktop_core_lock.py)
- [astrbot/core/utils/pip_installer.py](astrbot/core/utils/pip_installer.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [astrbot/core/utils/requirements_utils.py](astrbot/core/utils/requirements_utils.py)
- [tests/test_pip_helper_modules.py](tests/test_pip_helper_modules.py)
- [tests/test_pip_installer.py](tests/test_pip_installer.py)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)

</details>



This page covers the technical architecture of AstrBot's plugin loading, dependency resolution, metadata parsing, version validation, and class registration systems. It details how the core discovers user and built-in plugins from the filesystem, processes `requirements.txt` via optimized pre-checks, parses `metadata.yaml` and internationalization (`i18n`) files, validates PEP 440 version compatibility, and registers plugin classes (`Star` subclasses) into global registries.

For information about plugin development and the `Star` base class API, see [7.1](). For event handler registration patterns, see [7.3](). For hot reload and development workflows, see [7.6]().

## Overview

The plugin loading lifecycle is orchestrated by the `PluginManager` class [astrbot/core/star/star_manager.py:191-192](), which coordinates discovery, environment preparation, importing, metadata extraction, version validation, instantiation, and handler binding.

Title: "Plugin Loading Pipeline Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language & System Domain"
        A["Plugin Discovery"]
        B["Dependency Resolution"]
        C["Module Import"]
        D["Metadata & i18n Parsing"]
        E["Version Validation"]
        F["Class Registration"]
        G["Handler Binding"]
    end

    subgraph "Code Entity Domain"
        H["PluginManager._get_plugin_modules()"]
        I["_install_requirements_with_precheck() / plan_missing_requirements_install()"]
        J["importlib / __import__()"]
        K["PluginManager._load_plugin_metadata() / _load_plugin_i18n()"]
        L["PluginManager._validate_astrbot_version_specifier()"]
        M["Star.__init_subclass__() / star_registry / star_map"]
        N["star_handlers_registry / functools.partial"]
    end

    A --> H
    B --> I
    C --> J
    D --> K
    E --> L
    F --> M
    G --> N
```
Sources: [astrbot/core/star/star_manager.py:137-192](), [astrbot/core/star/star.py:9-10]()

---

## Plugin Discovery and Directory Structure

Plugins reside in two primary locations managed by path utility functions [astrbot/core/star/star_manager.py:202-209]() and [astrbot/core/utils/astrbot_path.py:38]():

| Location Type | Storage Directory | Path Resolution Function |
| :--- | :--- | :--- |
| User-Installed Plugins | `data/plugins/` | `get_astrbot_plugin_path()` [astrbot/core/utils/astrbot_path.py:38]() |
| Built-in / Reserved Plugins | `astrbot/builtin_stars/` | `get_astrbot_path()` + `builtin_stars` [astrbot/core/star/star_manager.py:206-209]() |

Each plugin directory must contain an entry point module (either `main.py` or `{dirname}.py`) [astrbot/core/star/star_manager.py:638-644]().

```text
data/plugins/
├── my_plugin/
│   ├── main.py           # Primary entry point
│   ├── metadata.yaml     # Preferred metadata source
│   ├── requirements.txt  # Optional external dependencies
│   ├── _conf_schema.json # Optional configuration schema [astrbot/core/star/star_manager.py:210]()
│   ├── logo.png          # Optional plugin logo [astrbot/core/star/star_manager.py:211]()
│   └── .astrbot-plugin/
│       └── i18n/         # Internationalized JSON files [astrbot/core/star/star_manager.py:218-240]()
```

Sources: [astrbot/core/star/star_manager.py:202-211](), [astrbot/core/star/star_manager.py:218-240](), [astrbot/core/star/star_manager.py:638-644](), [astrbot/core/utils/astrbot_path.py:38]()

---

## Dependency Resolution and Installation (`requirements.txt`)

Before importing a plugin, `PluginManager` checks for the presence of a `requirements.txt` file and ensures required packages are installed using an optimized pre-check mechanism (`plan_missing_requirements_install`) [astrbot/core/star/star_manager.py:137-142]() defined in [astrbot/core/utils/requirements_utils.py:39-45]().

If only a subset of requirements is missing, `_temporary_filtered_requirements_file` generates a temporary requirements file containing strictly the missing package lines [astrbot/core/star/star_manager.py:103-136](). This filtered file is passed to `pip_installer.install()` [astrbot/core/star/star_manager.py:151](), minimizing unnecessary `pip` index resolution overhead.

Title: "Dependency Pre-check and Installation Flow"
```mermaid
graph TB
    subgraph "Code Entities"
        A["PluginManager._install_requirements_with_precheck()"]
        B["plan_missing_requirements_install()"]
        C["_temporary_filtered_requirements_file()"]
        D["pip_installer.install()"]
    end

    Start["Start Plugin Load"] --> A
    A --> B
    B -->|"Analyze Missing Packages"| Check{"Missing Names?"}
    Check -->|"None"| Done["Skip Installation"]
    Check -->|"Some Missing"| C
    Check -->|"Complex Fallback"| InstallFull["Install Full requirements.txt"]
    C --> D
    D --> Import["Proceed to Module Import"]
    InstallFull --> Import
    Done --> Import
```

Sources: [astrbot/core/star/star_manager.py:103-189](), [astrbot/core/utils/requirements_utils.py:39-45]()

---

## Metadata Parsing and Internationalization (`metadata.yaml`)

Plugin metadata is extracted via `_load_plugin_metadata()` [astrbot/core/star/star_manager.py:242-298](). The system checks for `metadata.yaml` (or `metadata.yml`) [tests/test_plugin_manager.py:158-164](). If absent, it falls back to inspecting class-level attributes or legacy methods [tests/test_plugin_manager.py:175-187]().

Internationalized metadata and UI translations are loaded from `.astrbot-plugin/i18n/*.json` using `_load_plugin_i18n()` [astrbot/core/star/star_manager.py:218-240]() and stored within the `StarMetadata.i18n` dictionary [astrbot/core/star/star.py:72]().

### `StarMetadata` Fields

The `StarMetadata` dataclass [astrbot/core/star/star.py:18-76]() defines the following core attributes:

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | `str \| None` | Unique plugin identifier |
| `author` | `str \| None` | Author name |
| `desc` | `str \| None` | Plugin description |
| `version` | `str \| None` | Semantic version string |
| `repo` | `str \| None` | Git repository URL used for updates |
| `astrbot_version` | `str \| None` | PEP 440 version specifier range (e.g., `>=4.13.0`) |
| `i18n` | `dict[str, dict]` | Localized string tables grouped by locale |
| `pages` | `list[dict]` | Registered dashboard extension pages [astrbot/core/star/star.py:75]() |

Sources: [astrbot/core/star/star.py:18-76](), [astrbot/core/star/star_manager.py:218-298](), [tests/test_plugin_manager.py:131-164]()

---

## Version Validation (PEP 440)

AstrBot validates compatibility between the running core version (`VERSION`) [astrbot/core/config/default.py:32]() and the plugin's requested `astrbot_version` constraint using `_validate_astrbot_version_specifier()` [astrbot/core/star/star_manager.py:300-332](). This function utilizes `packaging.specifiers.SpecifierSet` to evaluate version matching.

```python
# Example version specifier validation pattern
spec = SpecifierSet(plugin_astrbot_version_spec)
if Version(VERSION) not in spec:
    raise PluginVersionUnsupportedError(...)
```

Sources: [astrbot/core/star/star_manager.py:300-332](), [astrbot/core/config/default.py:32]()

---

## Plugin Registration and `__init_subclass__`

Plugins are automatically registered when their classes are defined, provided they inherit from the `Star` base class [astrbot/core/star/star.py:9-10](). 

Title: "Plugin Registration Architecture"
```mermaid
graph TB
    subgraph "Code Execution Space"
        S["class MyPlugin(Star):"] --> ISC["Star.__init_subclass__()"]
        ISC --> Reg["star_registry.append(metadata)<br/>star_map[module_path] = metadata"]
    end

    subgraph "Global State Repositories"
        Reg --> Registry["star_registry: list[StarMetadata]<br/>[astrbot/core/star/star.py:9]"]
        Reg --> Map["star_map: dict[str, StarMetadata]<br/>[astrbot/core/star/star.py:10]"]
    end

    Registry -.-> DashboardUI["Dashboard Extension Manager"]
    Map -.-> Handlers["star_handlers_registry"]
```
Sources: [astrbot/core/star/star.py:9-10](), [astrbot/core/star/star_manager.py:739-743]()

---

## Instantiation and Handler Binding

Once a plugin module is imported and its metadata validated, `PluginManager` instantiates the plugin class by injecting the `Context` instance and optional configuration [astrbot/core/star/star_manager.py:764-785](). Event handlers and LLM tools registered via decorators are subsequently bound to the plugin instance using `functools.partial` [astrbot/core/star/star_manager.py:803-806]() to ensure `self` is correctly passed during execution.

Sources: [astrbot/core/star/star_manager.py:764-830]()

---

# Page: Event Handlers and Command Registration

# Event Handlers and Command Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/event/filter/__init__.py](astrbot/api/event/filter/__init__.py)
- [astrbot/builtin_stars/astrbot/group_chat_context.py](astrbot/builtin_stars/astrbot/group_chat_context.py)
- [astrbot/builtin_stars/astrbot/main.py](astrbot/builtin_stars/astrbot/main.py)
- [astrbot/builtin_stars/builtin_commands/commands/__init__.py](astrbot/builtin_stars/builtin_commands/commands/__init__.py)
- [astrbot/builtin_stars/builtin_commands/commands/admin.py](astrbot/builtin_stars/builtin_commands/commands/admin.py)
- [astrbot/builtin_stars/builtin_commands/commands/conversation.py](astrbot/builtin_stars/builtin_commands/commands/conversation.py)
- [astrbot/builtin_stars/builtin_commands/commands/help.py](astrbot/builtin_stars/builtin_commands/commands/help.py)
- [astrbot/builtin_stars/builtin_commands/commands/provider.py](astrbot/builtin_stars/builtin_commands/commands/provider.py)
- [astrbot/builtin_stars/builtin_commands/commands/sid.py](astrbot/builtin_stars/builtin_commands/commands/sid.py)
- [astrbot/builtin_stars/builtin_commands/main.py](astrbot/builtin_stars/builtin_commands/main.py)
- [astrbot/core/astr_agent_hooks.py](astrbot/core/astr_agent_hooks.py)
- [astrbot/core/pipeline/waking_check/stage.py](astrbot/core/pipeline/waking_check/stage.py)
- [astrbot/core/star/command_management.py](astrbot/core/star/command_management.py)
- [astrbot/core/star/filter/command.py](astrbot/core/star/filter/command.py)
- [astrbot/core/star/filter/command_group.py](astrbot/core/star/filter/command_group.py)
- [astrbot/core/star/filter/custom_filter.py](astrbot/core/star/filter/custom_filter.py)
- [astrbot/core/star/filter/permission.py](astrbot/core/star/filter/permission.py)
- [astrbot/core/star/register/__init__.py](astrbot/core/star/register/__init__.py)
- [astrbot/core/star/register/star_handler.py](astrbot/core/star/register/star_handler.py)
- [astrbot/core/star/star_handler.py](astrbot/core/star/star_handler.py)
- [astrbot/core/utils/error_redaction.py](astrbot/core/utils/error_redaction.py)
- [dashboard/src/components/extension/componentPanel/components/CommandFilters.vue](dashboard/src/components/extension/componentPanel/components/CommandFilters.vue)
- [dashboard/src/components/extension/componentPanel/components/CommandTable.vue](dashboard/src/components/extension/componentPanel/components/CommandTable.vue)
- [dashboard/src/components/extension/componentPanel/components/DetailsDialog.vue](dashboard/src/components/extension/componentPanel/components/DetailsDialog.vue)
- [dashboard/src/components/extension/componentPanel/composables/useCommandActions.ts](dashboard/src/components/extension/componentPanel/composables/useCommandActions.ts)
- [dashboard/src/components/extension/componentPanel/index.vue](dashboard/src/components/extension/componentPanel/index.vue)
- [dashboard/src/components/extension/componentPanel/types.ts](dashboard/src/components/extension/componentPanel/types.ts)
- [dashboard/src/i18n/locales/en-US/features/command.json](dashboard/src/i18n/locales/en-US/features/command.json)
- [dashboard/src/i18n/locales/ru-RU/features/command.json](dashboard/src/i18n/locales/ru-RU/features/command.json)
- [dashboard/src/i18n/locales/zh-CN/features/command.json](dashboard/src/i18n/locales/zh-CN/features/command.json)
- [docs/en/dev/astrbot-config.md](docs/en/dev/astrbot-config.md)
- [docs/en/use/command.md](docs/en/use/command.md)
- [docs/zh/dev/astrbot-config.md](docs/zh/dev/astrbot-config.md)
- [docs/zh/use/command.md](docs/zh/use/command.md)
- [tests/unit/test_command_plugin_activation.py](tests/unit/test_command_plugin_activation.py)
- [tests/unit/test_group_chat_context_wiring.py](tests/unit/test_group_chat_context_wiring.py)

</details>



This page documents the event handler and command registration system used by AstrBot plugins. This system allows plugins (Stars) to respond to platform messages, LLM lifecycle events, and other system events through a declarative registration mechanism.

For general plugin architecture and lifecycle management, see [7.1](). For plugin configuration and storage, see [7.4]().

## Overview

The event handler system provides two primary capabilities:

1. **Event Handlers**: React to specific events in the message processing pipeline, such as incoming messages, LLM requests/responses, or system lifecycle events [astrbot/core/star/star_handler.py:150-186]().
2. **Command Registration**: Register text-based commands that trigger specific handler functions when users send matching messages [astrbot/core/star/register/star_handler.py:75-126]().

All handlers are registered to `star_handlers_registry`, a global instance of `StarHandlerRegistry` that maintains metadata about each handler including its event type, filters, and bound execution function [astrbot/core/star/star_handler.py:14-27]().

Sources: [astrbot/core/star/star_handler.py:14-27](), [astrbot/core/star/register/star_handler.py:75-126]()

## Event Type Taxonomy

The system categorizes events into several types, primarily handled during the message processing pipeline or system lifecycle. These are defined in the `EventType` enum [astrbot/core/star/star_handler.py:206-231]().

| Event Type | Trigger Point | Use Case |
| :--- | :--- | :--- |
| `AdapterMessageEvent` | When platform message arrives | Message commands, text processing [astrbot/core/star/star_handler.py:212]() |
| `OnLLMRequestEvent` | Before LLM provider call | Modify request, inject context [astrbot/core/star/star_handler.py:217]() |
| `OnLLMResponseEvent` | After LLM generates response | Process/modify LLM output [astrbot/core/star/star_handler.py:218]() |
| `OnDecoratingResultEvent` | Before result decoration stage | Modify final response format [astrbot/core/star/star_handler.py:219]() |
| `OnCallingFuncToolEvent` | When function tool executes | Tool execution hooks [astrbot/core/star/star_handler.py:220]() |
| `OnAfterMessageSentEvent` | After message sent to platform | Logging, analytics [astrbot/core/star/star_handler.py:221]() |
| `OnPluginErrorEvent` | When plugin raises exception | Error handling [astrbot/core/star/star_handler.py:222]() |
| `OnAstrBotLoadedEvent` | When the bot finishes loading | Initialization logic [astrbot/core/star/star_handler.py:210]() |
| `OnUsingLLMToolEvent` | When LLM selects a tool | Intercept tool usage [astrbot/core/star/star_handler.py:228]() |
| `OnLLMToolRespondEvent` | After tool execution returns | Post-process tool results [astrbot/core/star/star_handler.py:229]() |

Title: Event Lifecycle Mapping
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Msg[""When a message arrives""]
        NL_LLM_Pre[""Before AI starts thinking""]
        NL_LLM_Post[""After AI finishes talking""]
        NL_Err[""When something goes wrong""]
        NL_Tool_Select[""When a tool is selected""]
        NL_Tool_Respond[""After tool execution""]
    end

    subgraph "Code_Entity_Space"
        EventType[""Enum: EventType""]
        
        AdapterMsg[""EventType.AdapterMessageEvent""]
        LLMReq[""EventType.OnLLMRequestEvent""]
        LLMResp[""EventType.OnLLMResponseEvent""]
        PluginErr[""EventType.OnPluginErrorEvent""]
        ToolUse[""EventType.OnUsingLLMToolEvent""]
        ToolRespond[""EventType.OnLLMToolRespondEvent""]
        
        NL_Msg --> AdapterMsg
        NL_LLM_Pre --> LLMReq
        NL_LLM_Post --> LLMResp
        NL_Err --> PluginErr
        NL_Tool_Select --> ToolUse
        NL_Tool_Respond --> ToolRespond
    end

    subgraph "Registry_Space"
        Registry[""StarHandlerRegistry""]
        MD[""StarHandlerMetadata""]
        
        AdapterMsg -->|"Categorizes"| MD
        MD -->|"Stored in"| Registry
    end
```

Sources: [astrbot/core/star/star_handler.py:206-231](), [astrbot/core/star/star_handler.py:14-186]()

## Command Filters and Registration

Commands are a specialized form of `AdapterMessageEvent` handlers. They use `HandlerFilter` implementations to determine if a message should trigger the handler [astrbot/api/event/filter/__init__.py:1-41]().

### Filter Types
* **CommandFilter**: Matches a specific command name or its aliases. It handles parameter parsing and type conversion (e.g., `int`, `float`, `bool`, and `GreedyStr`) [astrbot/core/star/filter/command.py:31-171]().
* **CommandGroupFilter**: Allows nesting commands into a tree structure (e.g., `/group subcmd`) [astrbot/core/star/filter/command_group.py:12-135]().
* **PermissionTypeFilter**: Restricts command execution based on `PermissionType` (e.g., `ADMIN`, `MEMBER`) [astrbot/core/star/filter/permission.py:16-31]().
* **CustomFilter**: Base class for developer-defined logic filters, supporting logical operations like `AND` (`&`) and `OR` (`|`) [astrbot/core/star/filter/custom_filter.py:9-36]().
* **EventMessageTypeFilter**: Filters events based on `EventMessageType` (e.g., `GROUP_MESSAGE`) [astrbot/api/event/filter/__init__.py:2-5]().
* **PlatformAdapterTypeFilter**: Restricts handlers to specific `PlatformAdapterType` (e.g., `QQ_OFFICIAL`) [astrbot/api/event/filter/__init__.py:7-10]().

### Registration Logic
The `register_command` function creates a `CommandFilter` and associates it with a `StarHandlerMetadata` object via `get_handler_or_create` [astrbot/core/star/register/star_handler.py:75-126]().

Title: Command Registration Flow
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserCmd[""Register command /echo""]
        UserAlias[""Alias it to /say""]
        UserPerm[""Only for Admins""]
    end

    subgraph "Code_Entity_Space"
        RegFunc[""register_command(command_name='echo', alias={'say'})""]
        PermFunc[""register_permission_type(PermissionType.ADMIN)""]
        
        subgraph "Filter_Entities"
            CF[""CommandFilter""]
            PF[""PermissionTypeFilter""]
        end
        
        RegFunc --> CF
        PermFunc --> PF
    end

    subgraph "Registry_Space"
        SHM[""StarHandlerMetadata""]
        CF -->|"init_handler_md"| SHM
        PF -->|"event_filters.append"| SHM
    end
```

Sources: [astrbot/core/star/register/star_handler.py:75-126](), [astrbot/core/star/filter/command.py:31-49](), [astrbot/core/star/filter/command_group.py:12-36](), [astrbot/core/star/filter/permission.py:16-31]()

## Parameter Parsing and Validation

`CommandFilter` performs automatic type conversion for command arguments based on the handler function's signature, inspected via `inspect.signature` [astrbot/core/star/filter/command.py:66-80]().

| Type | Logic |
| :--- | :--- |
| `int` / `float` | Standard numeric conversion [astrbot/core/star/filter/command.py:150-153](). |
| `bool` | Converts "true/yes/1" to `True` and "false/no/0" to `False` [astrbot/core/star/filter/command.py:139-149](). |
| `GreedyStr` | Consumes all remaining text in the message as a single string. Must be the last parameter [astrbot/core/star/filter/command.py:15-16](), [astrbot/core/star/filter/command.py:102-114](). |
| `Optional[T]` | Unwraps the type to perform conversion if a value is present [astrbot/core/star/filter/command.py:155-166](). |

Sources: [astrbot/core/star/filter/command.py:93-171](), [astrbot/core/star/filter/command.py:15-16]()

## Waking Check Stage

The `WakingCheckStage` is responsible for matching incoming `AstrMessageEvent` against registered handlers during the pipeline [astrbot/core/pipeline/waking_check/stage.py:35-79]().

1. **Bot Wake Check**: Determines if the bot is addressed via `@`, reply, or `wake_prefix` [astrbot/core/pipeline/waking_check/stage.py:106-144]().
2. **Filter Execution**: Iterates through `star_handlers_registry`. For each handler, all associated `event_filters` (Command, Permission, etc.) must pass [astrbot/core/pipeline/waking_check/stage.py:167-175]().
3. **Command Parsing**: If a `CommandFilter` matches, it extracts parameters from the message string and performs type conversion using `validate_and_convert_params` [astrbot/core/star/filter/command.py:93-171]().

Sources: [astrbot/core/pipeline/waking_check/stage.py:35-175](), [astrbot/core/star/filter/command.py:93-171]()

## Advanced Handler Management

Handlers can be prioritized using `extras_configs["priority"]`. When handlers are added to the registry, they are sorted in descending order of priority [astrbot/core/star/star_handler.py:19-26]().

The `StarHandlerRegistry` also supports filtering handlers by:
* **Plugin Activation**: Only handlers from activated plugins are returned by default [astrbot/core/star/star_handler.py:164-167]().
* **Plugin Whitelist**: Handlers can be filtered based on the `plugin_set` configuration [astrbot/core/star/star_handler.py:169-184]().
* **Built-in Commands**: Built-in commands can be globally disabled via the `disable_builtin_commands` setting [astrbot/core/pipeline/waking_check/stage.py:72-74]().

### Command Structure Implementation
The system supports complex command hierarchies. The `register_command_group` function allows defining a prefix for sub-commands [astrbot/core/star/register/star_handler.py:208-244]().

* **Command Trees**: `CommandGroupFilter` provides `print_cmd_tree` to generate visual representations of available commands for help messages [astrbot/core/star/filter/command_group.py:63-103]().
* **Validation**: If a user sends a command group name without a sub-command, the system raises a `ValueError` containing the command tree [astrbot/core/star/filter/command_group.py:125-133]().

### Agent Hooks Integration
System-level hooks like `MainAgentHooks` bridge the AI agent execution loop with the plugin event system. They call `call_event_hook` to dispatch events like `OnAgentBeginEvent` and `OnLLMResponseEvent` to registered plugin handlers [astrbot/core/astr_agent_hooks.py:13-41]().

Sources: [astrbot/core/star/star_handler.py:19-26](), [astrbot/core/star/star_handler.py:150-186](), [astrbot/core/pipeline/waking_check/stage.py:72-74](), [astrbot/core/star/filter/command_group.py:63-133](), [astrbot/core/astr_agent_hooks.py:13-41]()

---

# Page: Plugin Configuration and Storage

# Plugin Configuration and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [astrbot/core/utils/shared_preferences.py](astrbot/core/utils/shared_preferences.py)
- [dashboard/src/components/shared/AstrBotConfig.vue](dashboard/src/components/shared/AstrBotConfig.vue)
- [dashboard/src/components/shared/ConfigDefaultReset.vue](dashboard/src/components/shared/ConfigDefaultReset.vue)
- [dashboard/src/components/shared/ConfigItemRenderer.vue](dashboard/src/components/shared/ConfigItemRenderer.vue)
- [dashboard/src/components/shared/ListConfigItem.vue](dashboard/src/components/shared/ListConfigItem.vue)
- [dashboard/src/components/shared/ObjectEditor.vue](dashboard/src/components/shared/ObjectEditor.vue)
- [dashboard/src/components/shared/ReadmeDialog.vue](dashboard/src/components/shared/ReadmeDialog.vue)
- [dashboard/src/components/shared/TemplateListEditor.vue](dashboard/src/components/shared/TemplateListEditor.vue)
- [dashboard/src/i18n/locales/en-US/core/common.json](dashboard/src/i18n/locales/en-US/core/common.json)
- [dashboard/src/i18n/locales/ru-RU/core/common.json](dashboard/src/i18n/locales/ru-RU/core/common.json)
- [dashboard/src/i18n/locales/zh-CN/core/common.json](dashboard/src/i18n/locales/zh-CN/core/common.json)
- [dashboard/src/utils/pluginConfigDefaults.mjs](dashboard/src/utils/pluginConfigDefaults.mjs)
- [dashboard/tests/pluginConfigDefaults.test.mjs](dashboard/tests/pluginConfigDefaults.test.mjs)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)
- [tests/unit/test_shared_preferences.py](tests/unit/test_shared_preferences.py)

</details>



This page documents how plugins store and manage their configuration settings, metadata, persistent data, and other assets. It covers the file system layout for plugin storage, configuration schema definitions, metadata formats, dynamic UI rendering, one-click defaults restoration, and runtime access through the context and dedicated storage systems.

---

## 1. Plugin Directory Structure and Layout

Each plugin resides in its own directory with a standardized structure for configuration, metadata, and assets. The `PluginManager` (`astrbot/core/star/star_manager.py`) distinguishes between user-installed plugins and built-in reserved plugins.

### Directory Layout Diagram

Title: "Plugin Filesystem and Data Flow Architecture"
```mermaid
graph TB
    subgraph "Plugin_Storage_Locations"
        STORE["PluginStore data/plugins/{root_dir_name}/"]
        RESERVED["ReservedPlugins astrbot/builtin_stars/{root_dir_name}/"]
    end
    
    subgraph "Plugin_Directory_Contents"
        MAIN["MainScript main.py or {name}.py"]
        META["MetadataFile metadata.yaml"]
        SCHEMA["SchemaFile _conf_schema.json"]
        LOGO["LogoFile logo.png"]
        PAGES["CustomPages pages/"]
        I18N["I18nDir .astrbot-plugin/i18n/"]
    end
    
    subgraph "External_Storage"
        CONFIG["ConfigFile data/config/{root_dir_name}_config.json"]
        DATA["PluginDataDir data/plugin_data/{root_dir_name}/"]
    end
    
    STORE --> MAIN
    STORE --> META
    STORE --> SCHEMA
    STORE --> PAGES
    STORE --> I18N
    
    RESERVED -.->|"Built-in"| MAIN
    
    MAIN -.->|"LoadsConfig"| CONFIG
    MAIN -.->|"UsesKVStore"| SQLiteDB["SQLiteDB via PluginKVStoreMixin"]
```
Sources: `astrbot/core/star/star_manager.py:202-212()`

### Directory Paths Reference

| Path Type | Location | Description |
|-----------|----------|-------------|
| **Plugin Store** | `data/plugins/` | User-installed plugins storage path. `[astrbot/core/star/star_manager.py:202-203]()` |
| **Reserved Plugins** | `astrbot/builtin_stars/` | Built-in system plugins that cannot be uninstalled. `[astrbot/core/star/star_manager.py:206-209]()` |
| **Plugin Config** | `data/config/` | Persistent JSON storage for individual plugin configurations. `[astrbot/core/star/star_manager.py:204-205]()` |

Sources: `astrbot/core/star/star_manager.py:202-212()`

---

## 2. Plugin Metadata and Registration

Plugin metadata provides identifying information and is stored in `metadata.yaml` (or `.yml`) or extracted from the plugin class via `StarMetadata` (`astrbot/core/star/star.py`).

### Metadata Structure

The `StarMetadata` class represents the parsed metadata for a plugin.

| Field | Type | Description |
|-------|------|-------------|
| `name` | string | Unique plugin identifier. `[astrbot/core/star/star.py:24-25]()` |
| `author` | string | Plugin author name. `[astrbot/core/star/star.py:26-27]()` |
| `desc` | string | Plugin description. `[astrbot/core/star/star.py:28-29]()` |
| `version` | string | Semantic version number. `[astrbot/core/star/star.py:32-33]()` |
| `repo` | string | Repository address for updates. `[astrbot/core/star/star.py:34-35]()` |
| `i18n` | dict | Plugin-provided internationalization grouped by locale. `[astrbot/core/star/star.py:72-73]()` |
| `pages` | list | Metadata for custom plugin dashboard pages. `[astrbot/core/star/star.py:75-76]()` |

### Registration Mechanisms

1. **Automatic Registration**: AstrBot identifies classes inheriting from `Star`. The `PluginManager` handles discovery and lifecycle management `[astrbot/core/star/star_manager.py:191-217]()`.
2. **Metadata Mapping**: Metadata is registered and stored in the `star_map` registry `[astrbot/core/star/star.py:10-10]()`.
3. **File-based Loading**: The manager inspects `metadata.yaml` or `metadata.yml` in the plugin root directory `[astrbot/core/star/star_manager.py:55-55]()`.

Sources: `astrbot/core/star/star.py:17-88()`, `astrbot/core/star/star_manager.py:1-217()`

---

## 3. Configuration System and Schema Definition

AstrBot uses a metadata-driven approach to define configuration schemas via `_conf_schema.json`.

### Configuration Schema Structure (`_conf_schema.json`)

```json
{
  "token": {
    "description": "Bot Token",
    "type": "string",
    "secret": true
  },
  "sub_config": {
    "description": "Test nested configuration",
    "type": "object",
    "hint": "xxxx",
    "items": {
      "name": {
        "description": "testsub",
        "type": "string",
        "hint": "xxxx"
      },
      "id": {
        "description": "testsub",
        "type": "int",
        "hint": "xxxx"
      },
      "time": {
        "description": "testsub",
        "type": "int",
        "hint": "xxxx",
        "default": 123
      }
    }
  }
}
```
`[docs/en/dev/star/guides/plugin-config.md:15-44]()`

Key schema properties:
* `type`: **Required**. Supports `string`, `text`, `int`, `float`, `bool`, `object`, `list`, `dict`, `template_list`, `file`. `[docs/en/dev/star/guides/plugin-config.md:47-47]()`
* `description`: A brief explanation of the configuration item. `[docs/en/dev/star/guides/plugin-config.md:48-48]()`
* `hint`: Detailed tooltip information. `[docs/en/dev/star/guides/plugin-config.md:49-49]()`
* `default`: Default value if unconfigured. `[docs/en/dev/star/guides/plugin-config.md:51-51]()`
* `items`: For `object` types, defines nested sub-schemas. `[docs/en/dev/star/guides/plugin-config.md:52-52]()`
* `secret`: For `string` and `list` of strings, masks input in the UI (e.g., API keys). `[docs/en/dev/star/guides/plugin-config.md:54-54]()`
* `options`: Provides a dropdown choice list. `[docs/en/dev/star/guides/plugin-config.md:55-55]()`
* `editor_mode`: Enables code editor mode. `[docs/en/dev/star/guides/plugin-config.md:56-56]()`
* `_special`: Triggers special UI selection components (e.g., `select_provider`, `select_persona`). `[docs/en/dev/star/guides/plugin-config.md:59-59]()`

Sources: `docs/en/dev/star/guides/plugin-config.md:1-265()`

---

## 4. Dynamic Configuration UI Generation and One-Click Defaults

The frontend dashboard dynamically parses schemas to render specialized configuration interfaces.

### Configuration UI Components Architecture

Title: "Configuration UI and Component Mapping"
```mermaid
graph TB
    subgraph "Schema_Source"
        SCHEMA_FILE["SchemaFile _conf_schema.json"]
    end

    subgraph "Frontend_Components"
        ABC["AstrBotConfigComponent AstrBotConfig.vue"]
        CIR["ConfigItemRendererComponent ConfigItemRenderer.vue"]
        OE["ObjectEditorComponent ObjectEditor.vue"]
        TLE["TemplateListEditorComponent TemplateListEditor.vue"]
        TTE["T2ITemplateEditorComponent T2ITemplateEditor.vue"]
        CDR["ConfigDefaultResetComponent ConfigDefaultReset.vue"]
    end

    SCHEMA_FILE --> ABC
    ABC --> CIR
    CIR -->|"TypeDict"| OE
    CIR -->|"TypeTemplateList"| TLE
    CIR -->|"TypeT2ITemplate"| TTE
    ABC -.->|"RestoreDefaults"| CDR
```
Sources: `dashboard/src/components/shared/AstrBotConfig.vue:155-230()`, `dashboard/src/components/shared/ConfigItemRenderer.vue:1-192()`

| Type / Special | UI Component / Behavior |
|----------------|-------------------------|
| `object` | Renders section headers and recurses into nested items. `[dashboard/src/components/shared/AstrBotConfig.vue:189-202]()` |
| `list` | Manages arrays via `ListConfigItem.vue`, including batch import. `[dashboard/src/components/shared/ListConfigItem.vue:101-105]()` |
| `dict` | Visualized using `ObjectEditor.vue` for key-value pair editing with optional `template_schema`. `[dashboard/src/components/shared/ObjectEditor.vue:1-19]()` |
| `template_list` | Visualized using `TemplateListEditor.vue` for multi-item template instantiation. `[docs/en/dev/star/guides/plugin-config.md:160-161]()` |
| `file` | Permits file uploads with type restriction via `file_types`. `[docs/en/dev/star/guides/plugin-config.md:107-117]()` |
| `select_provider` | Renders LLM provider selection dropdowns. `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-5]()` |
| `select_persona` | Renders agent persona selectors. `[dashboard/src/components/shared/ConfigItemRenderer.vue:33-34]()` |
| `editor_mode` | Renders `VueMonacoEditor` for code/JSON editing. `[dashboard/src/components/shared/ConfigItemRenderer.vue:126-134]()` |
| `t2i_template` | Renders `T2ITemplateEditor.vue` for HTML text-to-image templates. `[dashboard/src/components/shared/T2ITemplateEditor.vue:1-16]()` |

### One-Click Defaults Restoration
The `ConfigDefaultReset.vue` component enables users to restore specific configuration fields back to their schema-defined default values with a single click.

Sources: `dashboard/src/components/shared/AstrBotConfig.vue:155-230()`, `dashboard/src/components/shared/ConfigItemRenderer.vue:1-192()`, `dashboard/src/components/shared/ObjectEditor.vue:1-19()`

---

## 5. Plugin Data Persistence and Key-Value Store

### Plugin Key-Value Store

Plugins store arbitrary structured or unstructured data via `PluginKVStore` (`astrbot/core/utils/plugin_kv_store.py`) and `SharedPreferences` (`astrbot/core/utils/shared_preferences.py`), backed by the core SQLite database. This allows plugins to persist operational state across restarts without managing separate database files. Operations are handled asynchronously through a queued SQLite engine with thread-safe access caching.

Sources: `astrbot/core/utils/plugin_kv_store.py:1-20()`, `astrbot/core/utils/shared_preferences.py:29-60()`

---

## 6. Internationalization and Asset Documentation

Plugins support localization and Markdown asset files rendered inside the WebUI.

* **Internationalization (i18n)**: Located in `.astrbot-plugin/i18n/` (e.g., `zh-CN.json`, `en-US.json`) and exposed through `StarMetadata.i18n` `[astrbot/core/star/star.py:72-73]()`.
* **Documentation Dialogs**: README, changelogs, and notices are rendered using `MarkdownIt` `[dashboard/src/components/shared/ReadmeDialog.vue:17-22]()` and highlighted with `Shiki` `[dashboard/src/components/shared/ReadmeDialog.vue:199-202]()` with safe HTML sanitization via `DOMPurify` `[dashboard/src/components/shared/ReadmeDialog.vue:63-131]()`.

Sources: `astrbot/core/star/star.py:72-88()`, `dashboard/src/components/shared/ReadmeDialog.vue:17-131()`

---

# Page: Plugin Marketplace and Installation

# Plugin Marketplace and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/cli/__main__.py](astrbot/cli/__main__.py)
- [astrbot/cli/commands/__init__.py](astrbot/cli/commands/__init__.py)
- [astrbot/cli/commands/cmd_conf.py](astrbot/cli/commands/cmd_conf.py)
- [astrbot/cli/commands/cmd_password.py](astrbot/cli/commands/cmd_password.py)
- [astrbot/cli/commands/cmd_plug.py](astrbot/cli/commands/cmd_plug.py)
- [astrbot/cli/commands/cmd_run.py](astrbot/cli/commands/cmd_run.py)
- [astrbot/cli/utils/__init__.py](astrbot/cli/utils/__init__.py)
- [astrbot/cli/utils/basic.py](astrbot/cli/utils/basic.py)
- [astrbot/cli/utils/plugin.py](astrbot/cli/utils/plugin.py)
- [astrbot/cli/utils/version_comparator.py](astrbot/cli/utils/version_comparator.py)
- [dashboard/src/components/extension/MarketPluginCard.vue](dashboard/src/components/extension/MarketPluginCard.vue)
- [dashboard/src/components/extension/SkillsSection.vue](dashboard/src/components/extension/SkillsSection.vue)
- [dashboard/src/components/shared/ExtensionCard.vue](dashboard/src/components/shared/ExtensionCard.vue)
- [dashboard/src/i18n/locales/en-US/features/extension.json](dashboard/src/i18n/locales/en-US/features/extension.json)
- [dashboard/src/i18n/locales/ru-RU/features/extension.json](dashboard/src/i18n/locales/ru-RU/features/extension.json)
- [dashboard/src/i18n/locales/zh-CN/features/extension.json](dashboard/src/i18n/locales/zh-CN/features/extension.json)
- [dashboard/src/views/ExtensionPage.vue](dashboard/src/views/ExtensionPage.vue)
- [dashboard/src/views/extension/InstalledPluginsTab.vue](dashboard/src/views/extension/InstalledPluginsTab.vue)
- [dashboard/src/views/extension/MarketPluginsTab.vue](dashboard/src/views/extension/MarketPluginsTab.vue)
- [dashboard/src/views/extension/PluginDetailPage.vue](dashboard/src/views/extension/PluginDetailPage.vue)
- [dashboard/src/views/extension/useExtensionPage.js](dashboard/src/views/extension/useExtensionPage.js)
- [tests/test_cli_password.py](tests/test_cli_password.py)
- [tests/unit/test_cli_plugin_utils.py](tests/unit/test_cli_plugin_utils.py)

</details>



## Purpose and Scope

This page documents the plugin marketplace system, installation workflows from multiple sources (marketplace registry, HTTP/SSH Git URLs, and ZIP file uploads), dependency resolution, site-packages management, version compatibility validation, and update/uninstallation mechanisms. The system provides a unified interface for managing extensions, including AstrBot Plugins, MCP Servers, and Skills.

Sources: [dashboard/src/views/ExtensionPage.vue:1-184](), [dashboard/src/views/extension/useExtensionPage.js:1-100]()

---

## Plugin Registry Architecture and Source Management

The AstrBot plugin marketplace operates through a JSON-based registry system. The system supports multiple sources, allowing users to add custom URLs that return plugin list metadata [dashboard/src/views/extension/useExtensionPage.js:178-184](). 

The frontend state management encapsulated in `useExtensionPage.js` handles fetching, sorting, and filtering these plugins [dashboard/src/views/extension/useExtensionPage.js:103-112](). The dashboard provides a dedicated UI component in `MarketPluginsTab.vue` and `ExtensionPage.vue` for managing these sources, supporting custom registry URLs and dynamic switching [dashboard/src/views/ExtensionPage.vue:74-87](), [dashboard/src/views/extension/MarketPluginsTab.vue:153-161]().

Title: Plugin Registry Data Flow bridging Frontend_UI to Backend_API
```mermaid
graph TB
    subgraph "Frontend_UI_Space"
        MarketPluginsTab["MarketPluginsTab.vue"]
        ExtensionPage["ExtensionPage.vue"]
    end
    
    subgraph "State_Management_Space"
        useExtensionPage["useExtensionPage.js"]
    end
    
    subgraph "Backend_API_Space"
        pluginApiMarket["pluginApi.market()"]
        pluginApiInstall["pluginApi.install()"]
    end
    
    MarketPluginsTab --> useExtensionPage
    ExtensionPage --> useExtensionPage
    useExtensionPage --> pluginApiMarket
    useExtensionPage --> pluginApiInstall
```

Sources: [dashboard/src/views/ExtensionPage.vue:74-87](), [dashboard/src/views/extension/useExtensionPage.js:178-184](), [dashboard/src/views/extension/MarketPluginsTab.vue:153-161]()

---

## Installation Flow, Git Repository Support, and File Uploads

AstrBot supports installation from the marketplace, Git repositories (supporting generic HTTP/SSH/SCP-style URLs), and ZIP file uploads. The installation lifecycle is coordinated between the frontend handlers and backend plugin manager services.

1. **Source Resolution**: `resolveSelectedInstallPlugin` in `useExtensionPage.js` validates and extracts the correct installation source URL or archive target [dashboard/src/views/extension/useExtensionPage.js:167-170]().
2. **Generic Git Support**: Repositories can be pulled from private or custom Git servers via standard URL parsing in `ExtensionCard.vue` and `useExtensionPage.js` [dashboard/src/components/shared/ExtensionCard.vue:63-86](), [dashboard/src/views/extension/useExtensionPage.js:171-178]().
3. **Execution**: The backend downloads via utilities like `download_repository` in `astrbot/cli/utils/plugin.py`, extracts, and registers the plugin package into the designated target storage directory [dashboard/src/views/extension/useExtensionPage.js:144-146](), [astrbot/cli/utils/plugin.py:52-115]().

Title: Installation and Update Logic Flow mapping Frontend and Backend functions
```mermaid
graph LR
    subgraph "Frontend_Logic_Space"
        HandleInstall["handleInstallPlugin()"]
        CheckCompat["checkInstallVersionSupport()"]
        ResolveInstall["resolveSelectedInstallPlugin()"]
    end
    
    subgraph "Backend_Logic_Space"
        LoadMeta["load_yaml_metadata()"]
        DownloadRepo["download_repository()"]
        BuildPlugList["build_plug_list()"]
    end
    
    HandleInstall --> CheckCompat
    CheckCompat --> ResolveInstall
    ResolveInstall -- "API Call" --> LoadMeta
    LoadMeta --> DownloadRepo
    DownloadRepo --> BuildPlugList
```

Sources: [dashboard/src/views/extension/useExtensionPage.js:144-178](), [dashboard/src/components/shared/ExtensionCard.vue:63-86](), [astrbot/cli/utils/plugin.py:52-134]()

---

## Dependency Resolution and Site-Packages Management

When a plugin is installed, AstrBot manages Python package requirements via pip integration modules [astrbot/cli/utils/plugin.py:1-15]().

1. **Error Handling & Classification**: The system catches installation failures and checks plugin requirements declared via metadata or requirements files.
2. **Security & Redaction**: Sensitive configuration or authentication parameters in package arguments are safely handled prior to logging or execution.
3. **Site-Packages Targeting**: Target paths are directed to designated site-packages directories and prioritized within the runtime environment.

Sources: [astrbot/cli/utils/plugin.py:1-15]()

---

## Version Compatibility, Updates, and Uninstallation

The dashboard manages plugin version validation, force updating, and uninstallation workflows through state components in `useExtensionPage.js` and `PluginDetailPage.vue` [dashboard/src/views/extension/useExtensionPage.js:121-135](), [dashboard/src/views/extension/PluginDetailPage.vue:1-50]().

- **Compatibility Warnings**: If a plugin's version specification differs from the host requirements, `versionSupportDialog` prompts the user [dashboard/src/views/extension/useExtensionPage.js:168-171]().
- **Uninstallation**: `uninstallExtension` coordinates the deletion of plugin files alongside optional configuration items located under data directories and persistent data stores [dashboard/src/views/extension/useExtensionPage.js:124]().

Sources: [dashboard/src/views/extension/useExtensionPage.js:121-171](), [dashboard/src/views/extension/PluginDetailPage.vue:1-50]()

---

# Page: Hot Reload and Development

# Hot Reload and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [astrbot/core/utils/toml_parser.py](astrbot/core/utils/toml_parser.py)
- [scripts/prepare_release.py](scripts/prepare_release.py)
- [tests/test_httpx_socks_dependency.py](tests/test_httpx_socks_dependency.py)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)
- [tests/test_toml_parser.py](tests/test_toml_parser.py)

</details>



This page details the AstrBot hot reload system for plugins (Stars) and development workflows. The system enables developers to modify code and see changes take effect without restarting the application by monitoring file changes, purging module caches, and re-initializing plugin states.

---

## System Overview

The hot reload system is an optional development feature controlled by the `ASTRBOT_RELOAD` environment variable. It leverages the `watchfiles` library to monitor the filesystem and `PluginManager` to orchestrate the teardown and re-setup of modified components. 

**Hot Reload Architecture: File to Registry Mapping**

```mermaid
graph TD
    subgraph "Filesystem_Space"
        F1_main_py["data/plugins/my_plugin/main.py"]
        F2_star_py["astrbot/builtin_stars/echo/star.py"]
    end

    subgraph "Watcher_System"
        W1_awatch["watchfiles.awatch()"]
        WF_PythonFilter["watchfiles.PythonFilter()"]
    end

    subgraph "Code_Entity_Space"
        PM_PluginManager["PluginManager"]
        RL_reload_plugins["PluginManager.reload_plugins"]
        CL_off_plugin["PluginManager.off_plugin"]
    end

    subgraph "Global_Registries"
        SR_star_registry["star_registry"]
        SHR_star_handlers_registry["star_handlers_registry"]
        LT_llm_tools["llm_tools"]
        SM_modules["sys.modules"]
        PA_unregister["unregister_platform_adapters_by_module"]
    end

    F1_main_py & F2_star_py --> W1_awatch
    W1_awatch --> WF_PythonFilter
    WF_PythonFilter --> PM_PluginManager
    PM_PluginManager --> RL_reload_plugins
    RL_reload_plugins --> CL_off_plugin
    RL_reload_plugins -- "purges" --> SM_modules
    CL_off_plugin -- "removes_handlers" --> SHR_star_handlers_registry
    CL_off_plugin -- "removes_tools" --> LT_llm_tools
    CL_off_plugin -- "unregisters_adapters" --> PA_unregister
    CL_off_plugin -- "updates_meta" --> SR_star_registry
```

Sources: `[astrbot/core/star/star_manager.py:57-63]()`, `[astrbot/core/star/star_manager.py:191-214]()`, `[astrbot/core/star/star.py:9-10]()`, `[astrbot/core/star/star_manager.py:33-34]`, `[astrbot/core/star/star_handler.py:54]()`

---

## File Watching Mechanism

`PluginManager` initializes a background task `_watch_plugins_changes` if the reload environment variable `ASTRBOT_RELOAD` is set to `"1"`. `[astrbot/core/star/star_manager.py:60-63]`, `[astrbot/core/star/star_manager.py:213-214]()`

### Directory Monitoring
The system watches two primary locations:
1.  **User Plugins**: `self.plugin_store_path`, which defaults to the path returned by `get_astrbot_plugin_path()` (`data/plugins`). `[astrbot/core/star/star_manager.py:202-203]()`
2.  **Built-in Plugins**: `self.reserved_plugin_path`, located in the `astrbot/builtin_stars` subdirectory. `[astrbot/core/star/star_manager.py:206-209]()`

### Event Handling
When `watchfiles.awatch` detects a change using `PythonFilter`, the system processes the modification events. `[astrbot/core/star/star_manager.py:58]()`

1.  It identifies the changed file path through the `awatch` generator.
2.  It determines which plugin the file belongs to by comparing paths against plugin directories.
3.  It triggers the reload logic for the identified plugin by deactivating and re-importing the module. `[astrbot/core/star/star_manager.py:33-34]()`

Sources: `[astrbot/core/star/star_manager.py:202-209]()`, `[astrbot/core/star/star_manager.py:57-63]()`

---

## The Reload Pipeline

The reload logic orchestrates hot swapping code and is protected by synchronization locks (`self._pm_lock`) to prevent race conditions during global state modification. `[astrbot/core/star/star_manager.py:213-214]()`

### 1. Termination and Unbinding
The system terminates the existing plugin instance by calling deactivation routines, which unregisters event handlers from `star_handlers_registry` and cleans up resources. `[astrbot/core/star/star_handler.py:54]()`

### 2. Module Cache Purging
To ensure Python re-imports the new code rather than using cached versions, relevant modules are purged from `sys.modules`. `[astrbot/core/star/star_manager.py:11-18]()`

### 3. Registry Cleanup
The system clears the plugin's footprint from global registries:
*   **Handlers**: Removes entries from `star_handlers_registry`. `[astrbot/core/star/star_handler.py:54]()`
*   **LLM Tools**: Removes associated tools from `llm_tools`. `[astrbot/core/provider/register.py:34]()`
*   **Adapters**: Unregisters platform adapters via `unregister_platform_adapters_by_module`. `[astrbot/core/star/star_manager.py:33-34]()`

### 4. Re-loading
Finally, the system re-imports the module and re-runs the registration logic via the standard loading sequence. `[tests/test_plugin_manager.py:75-76]()`

**Sequence: Plugin Reload Workflow**

```mermaid
sequenceDiagram
    participant PM as PluginManager
    participant SM as sys.modules
    participant SHR as star_handlers_registry
    participant LT as llm_tools
    participant PA as unregister_platform_adapters_by_module

    PM->>PM: acquire _pm_lock
    PM->>PM: Terminate Plugin Instance
    Note right of PM: Deactivates StarHandlers
    PM->>PM: Purge Modules
    PM->>SM: del sys.modules[plugin_prefix.*]
    PM->>PM: Cleanup Registries
    PM->>SHR: remove(plugin_handlers)
    PM->>LT: remove tools for module
    PM->>PA: unregister_platform_adapters_by_module(module)
    PM->>PM: Re-import and Register
    Note right of PM: Fresh Import & Registration
    PM->>PM: release _pm_lock
```

Sources: `[astrbot/core/star/star_manager.py:213-214]()`, `[astrbot/core/star/star_manager.py:33-34]`, `[astrbot/core/star/star_handler.py:54]()`, `[astrbot/core/star/star_manager.py:11-18]`, `[astrbot/core/provider/register.py:34]()`

---

## Dashboard and Development Tools

The dashboard provides interfaces for interacting with the hot reload and plugin systems.

### Manual Reload and Recovery
*   **Failed Plugin Recovery**: If a plugin fails to load, error details are retained to facilitate subsequent recovery attempts or manual intervention via the WebUI. `[astrbot/core/star/star_manager.py:216-217]()`
*   **Manual Trigger**: Users can manually trigger reloads via the Dashboard's extension management interface.

### Plugin Page Development
AstrBot supports custom Dashboard pages within plugins. `[astrbot/core/star/star.py:75-76]()`

*   **Metadata Declaration**: Plugins declare custom pages in `metadata.yaml` or `metadata.yml`, loaded into `StarMetadata.pages`. `[tests/test_plugin_manager.py:144-156]()`, `[astrbot/core/star/star.py:75-76]()`
*   **I18n for Pages**: Plugin pages utilize the i18n system to localize titles and content via JSON files in `.astrbot-plugin/i18n/`. `[tests/test_plugin_manager.py:86-105]()`, `[astrbot/core/star/star.py:72-73]()`

**Plugin Page Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        C1_View["Plugin Page View"]
        C2_L10n["Localization"]
    end

    subgraph "Code_Entity_Space"
        META_StarMetadata["StarMetadata"]
        I18N_dict["StarMetadata.i18n"]
        PI_load_i18n["PluginManager._load_plugin_i18n"]
    end

    C1_View --> META_StarMetadata
    C2_L10n --> I18N_dict
    PI_load_i18n -- "extracts" --> I18N_dict
    I18N_dict -- "populates" --> META_StarMetadata
```

Sources: `[astrbot/core/star/star_manager.py:216-217]()`, `[tests/test_plugin_manager.py:86-105]()`, `[astrbot/core/star/star.py:72-76]()`

---

## Dependency Management during Development

When a plugin is reloaded or installed, the system manages `requirements.txt` dependencies. `[astrbot/core/star/star_manager.py:43-46]()`

1.  **Pre-check**: `plan_missing_requirements_install` identifies missing packages by comparing the environment against `requirements.txt`. `[astrbot/core/star/star_manager.py:142-143]()`
2.  **Selective Install**: Creates a temporary filtered requirements file via `_temporary_filtered_requirements_file` containing only missing packages. `[astrbot/core/star/star_manager.py:103-135]()`
3.  **Installer**: Uses `pip_installer.install` to execute updates. `[astrbot/core/star/star_manager.py:151]()`

### Workflow Tips
*   **Plugin Structure**: Follow the standard layout with `metadata.yaml` and `main.py`. `[tests/test_plugin_manager.py:60-78]()`
*   **Data Persistence**: Store persistent state in the `data/` directory (`data/plugins/config`) to prevent loss during reloads. `[astrbot/core/utils/astrbot_path:36-40]()`
*   **AstrBot Version Range**: Declare compatibility ranges in `metadata.yaml` using `astrbot_version` (PEP 440). `[astrbot/core/star/star.py:69-70]()`

Sources: `[astrbot/core/star/star_manager.py:103-189]()`, `[astrbot/core/star/star_manager.py:43-46]`, `[astrbot/core/star/star.py:69-70]()`, `[astrbot/core/utils/astrbot_path:36-40]()`

---

# Page: Dashboard and Web Interface

# Dashboard and Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FIRST_NOTICE.ja-JP.md](FIRST_NOTICE.ja-JP.md)
- [astrbot/builtin_stars/astrbot/.astrbot-plugin/i18n/ja-JP.json](astrbot/builtin_stars/astrbot/.astrbot-plugin/i18n/ja-JP.json)
- [astrbot/builtin_stars/builtin_commands/.astrbot-plugin/i18n/ja-JP.json](astrbot/builtin_stars/builtin_commands/.astrbot-plugin/i18n/ja-JP.json)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [dashboard/index.html](dashboard/index.html)
- [dashboard/src/i18n/locales/ja-JP/core/actions.json](dashboard/src/i18n/locales/ja-JP/core/actions.json)
- [dashboard/src/i18n/locales/ja-JP/core/common.json](dashboard/src/i18n/locales/ja-JP/core/common.json)
- [dashboard/src/scss/_variables.scss](dashboard/src/scss/_variables.scss)
- [main.py](main.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



This page provides a high-level overview of AstrBot's web-based management interface, which provides comprehensive control over the entire bot system. The dashboard consists of a FastAPI-based ASGI backend (`AstrBotDashboard`) served by Hypercorn [astrbot/dashboard/server.py:14](), a Vue.js frontend built with Vuetify components, and a RESTful API layer connecting them.

For deep technical details, see the child pages:
- [Dashboard Architecture](#8.1) — Backend services, Hypercorn, authentication, API routing, and OpenAPI specs.
- [Provider Management UI](#8.2) — LLM source and instance configuration via `ProviderPage.vue`.
- [Platform Configuration UI](#8.3) — Messaging platform integrations via `PlatformPage.vue`.
- [Extension Management UI](#8.4) — Plugin installation, MCP servers, and skills via `ExtensionPage.vue`.
- [Web Chat Interface](#8.5) — Built-in chat, session management, file browser, and inline GenUI via `ChatPage.vue`.
- [Dynamic Configuration Components](#8.6) — `CONFIG_METADATA`-driven UI generation and validation.
- [System Management Features](#8.7) — Diagnostics, logs, backups, and `TracePage`.
- [Internationalization and Theming](#8.8) — i18n localization, light/dark themes, and SCSS styling.

---

## Backend Architecture

The dashboard backend is implemented as an ASGI application [astrbot/dashboard/server.py:190](). The main server class `AstrBotDashboard` [astrbot/dashboard/server.py:173]() orchestrates all backend components, route handlers, middleware, and static asset resolution in coordination with the core lifecycle [astrbot/dashboard/server.py:181](). Static assets are dynamically resolved and validated through `resolve_dashboard_dist` [astrbot/core/dashboard_assets.py:179]() to ensure version compatibility between the core runtime and the WebUI package [astrbot/core/dashboard_assets.py:71]().

**Dashboard Backend Component Initialization**

```mermaid
graph TB
    subgraph "Dashboard Core [astrbot/dashboard/server.py]"
        A["AstrBotDashboard.__init__"] -- "Initializes" --> B["FastAPIAppAdapter"]
        B -- "static_folder" --> C["data_path"]
        B -- "middleware" --> D["_AuthRateLimiter"]
    end
    
    subgraph "Static Asset Resolution [astrbot/core/dashboard_assets.py]"
        E["resolve_dashboard_dist"] -- "Validates" --> F["_is_dist_compatible"]
        F -- "Checks version" --> G["_read_dashboard_version"]
    end
    
    subgraph "ASGI Routes [astrbot/dashboard/api/static_files.py]"
        H["serve_index"] -- "Returns" --> I["FileResponse"]
        J["serve_static_file"] -- "Handles" --> K["StaticFileService"]
    end
    
    A --> E
    B --> H
```
Sources: [astrbot/dashboard/server.py:173-213](), [astrbot/core/dashboard_assets.py:71-111](), [astrbot/dashboard/api/static_files.py:13-62]()

Authentication and security features include cookie-based JWT sessions (`DASHBOARD_JWT_COOKIE_NAME`) [astrbot/dashboard/services/auth_service.py:29](), rate limiting via `_AuthRateLimiter` [astrbot/dashboard/server.py:51-70](), and passwordless Desktop sessions (`/api/v1/auth/desktop-session`) [astrbot/dashboard/server.py:46](). For further details, see [Dashboard Architecture](#8.1).

Sources: [astrbot/dashboard/server.py:39-171](), [astrbot/dashboard/services/auth_service.py:29](), [main.py:86-107]()

---

## API Route System and Static File Delivery

The dashboard exposes a REST API via FastAPI [astrbot/dashboard/server.py:12]() alongside static file routes managed by `StaticFileService` [astrbot/dashboard/api/static_files.py:10](). Static files such as the Single Page Application's entry point (`index.html`) and bundled assets are served with proper cache controls [astrbot/dashboard/api/static_files.py:25](). In managed desktop environments, asset bundle identifiers trigger cache clearing policies [astrbot/dashboard/api/static_files.py:30]().

**Natural Language Space to Code Entity Space: Asset Resolution and Serving**

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["Serve Dashboard UI"]
        NL2["Resolve WebUI Bundle"]
        NL3["Rate Limit Auth Request"]
    end

    subgraph "Code Entity Space [astrbot/dashboard]"
        CE1["serve_index"] -- "Resolves via" --> CE2["StaticFileService.resolve_index_file"]
        CE3["resolve_dashboard_dist"] -- "Verifies" --> CE4["_is_dist_compatible"]
        CE5["_AuthRateLimiter.acquire"] -- "Protects" --> CE6["_RATE_LIMITED_ENDPOINTS"]
    end

    NL1 --> CE1
    NL2 --> CE3
    NL3 --> CE5
```
Sources: [astrbot/dashboard/api/static_files.py:25-36](), [astrbot/core/dashboard_assets.py:98-111](), [astrbot/dashboard/server.py:39-70]()

---

## Frontend Architecture and Major UI Sections

The frontend is a Single Page Application (SPA) built with Vue.js 3, Vuetify, and Pinia, structured around configuration-driven UI components [dashboard/src/scss/_variables.scss:1-35](). 

### UI Subsections Overview
- **Provider Management**: Configure LLM sources, instances, and model metadata. See [Provider Management UI](#8.2).
- **Platform Configuration**: Manage platform adapters like QQ, Telegram, or Discord. See [Platform Configuration UI](#8.3).
- **Extension Management**: Manage plugins, MCP servers, and skills. See [Extension Management UI](#8.4).
- **Web Chat Interface**: Built-in chat environment with streaming, workspaces, and inline GenUI. See [Web Chat Interface](#8.5).
- **Dynamic Configuration**: Generate forms dynamically using `CONFIG_METADATA`. See [Dynamic Configuration Components](#8.6).
- **System Management**: Diagnostics, logs, backups, and updates. See [System Management Features](#8.7).
- **Internationalization and Theming**: i18n localization, light/dark themes, and SCSS layout styling. See [Internationalization and Theming](#8.8).

Sources: [dashboard/src/scss/_variables.scss:1-134](), [astrbot/dashboard/api/static_files.py:1-67]()

---

# Page: Dashboard Architecture

# Dashboard Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/plugins.py](astrbot/dashboard/api/plugins.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/schemas.py](astrbot/dashboard/schemas.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [dashboard/src/api/generated/openapi-v1/sdk.gen.ts](dashboard/src/api/generated/openapi-v1/sdk.gen.ts)
- [dashboard/src/api/generated/openapi-v1/types.gen.ts](dashboard/src/api/generated/openapi-v1/types.gen.ts)
- [dashboard/src/api/v1.ts](dashboard/src/api/v1.ts)
- [dashboard/src/assets/images/astrbot_logo_mini.webp](dashboard/src/assets/images/astrbot_logo_mini.webp)
- [dashboard/src/components/shared/LanguageSwitcher.vue](dashboard/src/components/shared/LanguageSwitcher.vue)
- [dashboard/src/components/shared/Logo.vue](dashboard/src/components/shared/Logo.vue)
- [dashboard/src/components/shared/UpgradeRecoveryDialog.vue](dashboard/src/components/shared/UpgradeRecoveryDialog.vue)
- [dashboard/src/components/shared/WaitingForRestart.vue](dashboard/src/components/shared/WaitingForRestart.vue)
- [dashboard/src/i18n/locales/en-US/features/auth.json](dashboard/src/i18n/locales/en-US/features/auth.json)
- [dashboard/src/i18n/locales/ja-JP/features/chat.json](dashboard/src/i18n/locales/ja-JP/features/chat.json)
- [dashboard/src/i18n/locales/ru-RU/features/auth.json](dashboard/src/i18n/locales/ru-RU/features/auth.json)
- [dashboard/src/i18n/locales/zh-CN/features/auth.json](dashboard/src/i18n/locales/zh-CN/features/auth.json)
- [dashboard/src/main.ts](dashboard/src/main.ts)
- [dashboard/src/router/ChatBoxRoutes.ts](dashboard/src/router/ChatBoxRoutes.ts)
- [dashboard/src/router/index.ts](dashboard/src/router/index.ts)
- [dashboard/src/scss/components/_VInput.scss](dashboard/src/scss/components/_VInput.scss)
- [dashboard/src/scss/components/_VTextField.scss](dashboard/src/scss/components/_VTextField.scss)
- [dashboard/src/scss/pages/_dashboards.scss](dashboard/src/scss/pages/_dashboards.scss)
- [dashboard/src/stores/auth.ts](dashboard/src/stores/auth.ts)
- [dashboard/src/stores/personaStore.ts](dashboard/src/stores/personaStore.ts)
- [dashboard/src/stores/routerLoading.ts](dashboard/src/stores/routerLoading.ts)
- [dashboard/src/utils/desktopRuntime.ts](dashboard/src/utils/desktopRuntime.ts)
- [dashboard/src/utils/restartAstrBot.ts](dashboard/src/utils/restartAstrBot.ts)
- [dashboard/src/views/ChatBoxPage.vue](dashboard/src/views/ChatBoxPage.vue)
- [dashboard/src/views/authentication/auth/LoginPage.vue](dashboard/src/views/authentication/auth/LoginPage.vue)
- [dashboard/src/views/authentication/authForms/AuthLogin.vue](dashboard/src/views/authentication/authForms/AuthLogin.vue)
- [docs/public/openapi.json](docs/public/openapi.json)
- [main.py](main.py)
- [openspec/openapi-v1.yaml](openspec/openapi-v1.yaml)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_fastapi_v1_dashboard.py](tests/test_fastapi_v1_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



## Purpose and Scope

This document describes the web dashboard's technical architecture, covering the FastAPI/Hypercorn backend server and Vue.js/Vuetify frontend that provide AstrBot's web management interface. The dashboard enables comprehensive system management including platform configuration, provider settings, plugin management, conversation history, and real-time chat functionality.

The backend is built around FastAPI and served via Hypercorn, while the frontend is a Vue 3 Single Page Application (SPA) using Vuetify. The authentication subsystem supports JWT-based sessions, TOTP, passwordless desktop sessions, and granular API key scope validation based on the OpenAPI v1 specification.

---

## System Overview

The dashboard architecture separates concerns between a Vue 3 frontend and a FastAPI async backend, integrating tightly with AstrBot core lifecycles and database helpers.

### Dashboard Architecture and Code Entities

```mermaid
graph TB
    subgraph NaturalLanguageSpace["System Component Space"]
        Frontend["Vue 3 Frontend SPA"]
        Backend["FastAPI / Hypercorn Server"]
        Core["AstrBot Core & Database"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        LoginView["LoginPage.vue<br/>dashboard/src/views/authentication/auth/LoginPage.vue"]
        AuthStore["useAuthStore<br/>dashboard/src/stores/auth.ts"]
        ServerClass["AstrBotDashboard<br/>astrbot/dashboard/server.py"]
        FastAPIApp["create_dashboard_asgi_app<br/>astrbot/dashboard/api/app.py"]
        RateLimiter["_RateLimiterRegistry<br/>astrbot/dashboard/server.py:73"]
        Lifecycle["AstrBotCoreLifecycle<br/>astrbot/core/core_lifecycle.py"]
        Database["BaseDatabase<br/>astrbot/core/db/__init__.py"]
    end

    Frontend --> LoginView
    LoginView --> AuthStore
    AuthStore -.HTTP.-> ServerClass
    ServerClass --> FastAPIApp
    FastAPIApp --> RateLimiter
    ServerClass --> Lifecycle
    ServerClass --> Database

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

**Sources**: [dashboard/src/views/authentication/auth/LoginPage.vue:1-161](), [dashboard/src/stores/auth.ts:1](), [astrbot/dashboard/server.py:51-112](), [astrbot/dashboard/server.py:173-195]()

---

## Backend Architecture

### FastAPI Application and Hypercorn Server

The backend uses FastAPI on Hypercorn ASGI for async request handling.

1. **App Initialization**: The `AstrBotDashboard` class in `astrbot/dashboard/server.py` instantiates the FastAPI app via `create_dashboard_asgi_app` [astrbot/dashboard/server.py:190-195]().
2. **Runtime Adapter**: The app is wrapped in `FastAPIAppAdapter` for compatibility and static file serving [astrbot/dashboard/server.py:196-196]().
3. **Static Assets**: Frontend assets are resolved via `resolve_dashboard_dist` [astrbot/dashboard/server.py:185-186]() and verified on startup in `main.py` [main.py:86-108]().
4. **Logging**: Hypercorn logging is customized via `_ProxyAwareHypercornLogger` to parse `X-Forwarded-For` and `X-Real-IP` headers from reverse proxies [astrbot/dashboard/server.py:126-172]().

**Sources**: [astrbot/dashboard/server.py:126-214](), [main.py:86-108]()

### Security, Rate Limiting, and Desktop Sessions

* **Rate Limiting**: A per-IP token-bucket rate limiter (`_AuthRateLimiter`) managed by `_RateLimiterRegistry` protects sensitive endpoints like `/api/auth/login`, `/api/v1/auth/login`, and `/api/v1/auth/desktop-session` [astrbot/dashboard/server.py:39-112]().
* **Authentication Middleware**: `auth_middleware()` inspects incoming `/api/*` requests, validating JWT tokens from headers or the `astrbot_dashboard_jwt` cookie [astrbot/dashboard/server.py:215-230]().
* **CSRF and Cookies**: Cookies enforce `SameSite=Strict` [tests/test_dashboard.py:130-136]().
* **Desktop Sessions**: Passwordless session initialization via `/api/v1/auth/desktop-session` is supported for packaged desktop runtimes [astrbot/dashboard/server.py:46-46]().

**Sources**: [astrbot/dashboard/server.py:39-112](), [astrbot/dashboard/server.py:215-230](), [tests/test_dashboard.py:130-136]()

---

## Authentication and Request Flow

### Authentication Flow and Code Mapping

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant AuthLogin as "AuthLogin.vue"
    participant AuthStore as "useAuthStore<br/>dashboard/src/stores/auth.ts"
    participant FastAPI as "AstrBotDashboard<br/>astrbot/dashboard/server.py"
    participant DB as "BaseDatabase<br/>astrbot/core/db/__init__.py"

    User->>AuthLogin: "Submit Credentials"
    AuthLogin->>AuthStore: "login(username, password)"
    AuthStore->>FastAPI: "POST /api/v1/auth/login"
    FastAPI->>DB: "Verify PBKDF2 Hash"
    DB-->>FastAPI: "Validation Success"
    FastAPI-->>AuthStore: "200 OK + JWT Cookie"
    AuthStore-->>AuthLogin: "Redirect /dashboard/default"
```

* **Password Hashing**: PBKDF2 hashing via `verify_dashboard_password` [tests/test_dashboard.py:27-31]().
* **TOTP Support**: Managed through `AuthLogin.vue` across multiple stages (`account`, `totp`, `recovery`) [dashboard/src/views/authentication/authForms/AuthLogin.vue:19-41]().
* **Password State**: Maintains dashboard password state during `password_change_required` workflows [tests/test_dashboard.py:38-44]().

**Sources**: [dashboard/src/views/authentication/authForms/AuthLogin.vue:19-41](), [astrbot/dashboard/services/auth_service.py:33-33](), [tests/test_dashboard.py:27-44]()

---

## API Routing and OpenAPI v1 Specification

The dashboard exposes its REST contract via an OpenAPI v1 specification located at `openspec/openapi-v1.yaml` [openspec/openapi-v1.yaml:1-5]().

* **SDK Generation**: The frontend uses generated clients from `dashboard/src/api/generated/openapi-v1` [dashboard/src/api/v1.ts:3-58]().
* **Scope Definitions**: The specification defines scopes (`bot`, `provider`, `persona`, `im`, `config`, `chat`, `data`, `file`, `plugin`, `mcp`, `skill`) [openspec/openapi-v1.yaml:14-58]().
* **Sensitive Sub-scopes**: Sensitive sub-scopes like `config:edit_admin` (permitting modifications to `admins_id`) and `chat:admin` (permitting administrator chat privilege usage) require explicit grants [openspec/openapi-v1.yaml:31-43]().

**Sources**: [openspec/openapi-v1.yaml:1-58](), [dashboard/src/api/v1.ts:3-64]()

---

## Frontend Architecture and State Management

The frontend is structured around Vue 3, Vuetify, and Pinia stores:

| Store / Component | Role / Purpose | File Location |
| :--- | :--- | :--- |
| `useAuthStore` | Manages auth state, tokens, and onboarding checks | [dashboard/src/stores/auth.ts]() |
| `useCustomizerStore` | Controls UI themes (`light`, `dark`, `system`) | [dashboard/src/stores/customizer.ts]() |
| `LoginPage.vue` | Authentication entry and version validation | [dashboard/src/views/authentication/auth/LoginPage.vue:1-161]() |
| `AuthLogin.vue` | Multi-stage authentication form handling | [dashboard/src/views/authentication/authForms/AuthLogin.vue:19-41]() |

**Sources**: [dashboard/src/views/authentication/auth/LoginPage.vue:1-161](), [dashboard/src/views/authentication/authForms/AuthLogin.vue:19-41]()

---

## Plugin Integration and Utility Services

* **Plugin UI Injection**: `PluginManager` reads `metadata.yaml` or `metadata.yml` during loading to discover plugin-specific pages and i18n resources [tests/test_plugin_manager.py:86-173]().
* **File Operations**: Utilizes core utilities like `ensure_dir` and `remove_dir` for file management and cleanup [astrbot/core/utils/io.py:53-85]().

**Sources**: [astrbot/core/star/star_manager.py:191-217](), [tests/test_plugin_manager.py:86-173](), [astrbot/core/utils/io.py:53-85]()

---

# Page: Provider Management UI

# Provider Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/dashboard/services/config_service.py](astrbot/dashboard/services/config_service.py)
- [dashboard/src/components/chat/ProviderModelMenu.vue](dashboard/src/components/chat/ProviderModelMenu.vue)
- [dashboard/src/components/chat/RegenerateMenu.vue](dashboard/src/components/chat/RegenerateMenu.vue)
- [dashboard/src/components/provider/ProviderChatCompletionPanel.vue](dashboard/src/components/provider/ProviderChatCompletionPanel.vue)
- [dashboard/src/components/provider/ProviderModelsPanel.vue](dashboard/src/components/provider/ProviderModelsPanel.vue)
- [dashboard/src/components/provider/ProviderSourcesPanel.vue](dashboard/src/components/provider/ProviderSourcesPanel.vue)
- [dashboard/src/components/shared/ItemCard.vue](dashboard/src/components/shared/ItemCard.vue)
- [dashboard/src/composables/useProviderModelConfigDialog.ts](dashboard/src/composables/useProviderModelConfigDialog.ts)
- [dashboard/src/composables/useProviderSources.ts](dashboard/src/composables/useProviderSources.ts)
- [dashboard/src/i18n/locales/en-US/features/provider.json](dashboard/src/i18n/locales/en-US/features/provider.json)
- [dashboard/src/i18n/locales/ru-RU/features/provider.json](dashboard/src/i18n/locales/ru-RU/features/provider.json)
- [dashboard/src/i18n/locales/zh-CN/features/provider.json](dashboard/src/i18n/locales/zh-CN/features/provider.json)
- [dashboard/src/scss/_override.scss](dashboard/src/scss/_override.scss)
- [dashboard/src/utils/providerMetadata.ts](dashboard/src/utils/providerMetadata.ts)
- [dashboard/src/utils/providerUtils.js](dashboard/src/utils/providerUtils.js)
- [dashboard/src/views/ProviderPage.vue](dashboard/src/views/ProviderPage.vue)

</details>



## Purpose and Scope

The Provider Management UI provides the web-based interface for managing AI model providers in AstrBot, implemented via `dashboard/src/views/ProviderPage.vue` [dashboard/src/views/ProviderPage.vue:1-24] and orchestrated through composables like `dashboard/src/composables/useProviderSources.ts` [dashboard/src/composables/useProviderSources.ts:46-60]. It handles configuration and lifecycle management for chat completion models, agent runners, speech-to-text (STT), text-to-speech (TTS), embedding, and rerank providers [dashboard/src/views/ProviderPage.vue:10-22] [dashboard/src/composables/useProviderSources.ts:80-86]. The interface implements a two-tier configuration model separating reusable connection sources from model instances [dashboard/src/composables/useProviderSources.ts:60-67] [dashboard/src/i18n/locales/en-US/features/provider.json:94-132].

Sources: [dashboard/src/views/ProviderPage.vue:1-24](), [dashboard/src/composables/useProviderSources.ts:46-86]()

## System Architecture

The Provider Management UI follows a modular client-server architecture where the Vue.js frontend communicates with backend services through `providerApi` bindings [dashboard/src/composables/useProviderSources.ts:2] to execute CRUD operations against `config_service.py` [astrbot/dashboard/services/config_service.py:1-40].

### Component Relationship Diagram

```mermaid
graph TD
    ProviderPageVue["ProviderPage.vue"] --> useProviderSources["useProviderSources.ts"]
    ProviderPageVue --> ProviderSourcesPanelVue["ProviderSourcesPanel.vue"]
    ProviderPageVue --> ProviderModelsPanelVue["ProviderModelsPanel.vue"]
    useProviderSources --> providerApi["providerApi"]
    providerApi --> config_service_py["config_service.py"]
    config_service_py --> validate_config["validate_config"]
    config_service_py --> AstrBotConfig["AstrBotConfig"]
```

Sources: [dashboard/src/views/ProviderPage.vue:26-152](), [dashboard/src/composables/useProviderSources.ts:1-76](), [astrbot/dashboard/services/config_service.py:205-225]()

## Provider Sources vs Provider Instances

AstrBot decouples connection-level credentials from specific model configurations to let multiple models share a single API base URL, API key, or proxy endpoint.

### Provider Sources
Provider sources represent reusable connection templates defining endpoints and authentication parameters [dashboard/src/views/ProviderPage.vue:66-88]().
- **Source ID**: Unique string identifier for the connection template [dashboard/src/views/ProviderPage.vue:69]().
- **API Base**: Custom base URL for API requests [dashboard/src/views/ProviderPage.vue:71]().
- **API Key**: Authentication credential for the provider service [dashboard/src/i18n/locales/en-US/features/provider.json:115]().
- **Proxy**: Optional HTTP/HTTPS proxy address scoped to the provider source [dashboard/src/i18n/locales/en-US/features/provider.json:122]().

### Provider Instances
Provider instances map directly to target model identifiers referencing a parent source [dashboard/src/composables/useProviderSources.ts:160-192]().
- **Instance ID**: Unique identifier formatted as `sourceId/modelId` [dashboard/src/i18n/locales/en-US/features/provider.json:146-147]().
- **Model**: Target model string used for inference [dashboard/src/components/provider/ProviderModelsPanel.vue:67]().
- **Capability Badges**: Visual indicators for image input, audio input, tool calling, and reasoning derived from model metadata [dashboard/src/components/provider/ProviderModelsPanel.vue:69-110]().

Sources: [dashboard/src/composables/useProviderSources.ts:160-192](), [dashboard/src/views/ProviderPage.vue:66-88](), [dashboard/src/components/provider/ProviderModelsPanel.vue:67-110](), [dashboard/src/i18n/locales/en-US/features/provider.json:114-147]()

## UI Components and Layout

### Workbench Mode (Chat Completion)
For chat completion workflows, the interface utilizes a split workbench layout [dashboard/src/views/ProviderPage.vue:27]():
1. **Left Sidebar (`ProviderSourcesPanel.vue`)**: Renders active source entries and action triggers for creating new ones from templates [dashboard/src/components/provider/ProviderSourcesPanel.vue:2-59]().
2. **Main Configuration Pane**: Displays configuration fields using dynamic `AstrBotConfig` form generators [dashboard/src/views/ProviderPage.vue:97-118]().
3. **Model Section (`ProviderModelsPanel.vue`)**: Manages individual model instances, separating configured models from dynamically fetched available models [dashboard/src/components/provider/ProviderModelsPanel.vue:45-180]().

### Grid Mode (Other Types)
For STT, TTS, Embedding, and Rerank types, the interface switches to view modes managing these capabilities as direct provider instances [dashboard/src/views/ProviderPage.vue:154-200]().

Sources: [dashboard/src/views/ProviderPage.vue:27-146](), [dashboard/src/components/provider/ProviderSourcesPanel.vue:2-59](), [dashboard/src/components/provider/ProviderModelsPanel.vue:45-180]()

## Dynamic Configuration Rendering

Configuration forms are dynamically generated from metadata schemas defined in the backend service layer.

### Config Rendering and Validation Logic
- **Metadata-Driven**: UI components query metadata descriptors to determine input types, field descriptions, and validation rules [astrbot/dashboard/services/config_service.py:15-21]().
- **Validation Routine**: Backend functions like `validate_config()` in `config_service.py` inspect payload structures against target schemas [astrbot/dashboard/services/config_service.py:205-225]().
- **Template Resolution**: Complex structures such as `template_list` are validated against registered template maps [astrbot/dashboard/services/config_service.py:77-105]().

Sources: [astrbot/dashboard/services/config_service.py:15-105](), [astrbot/dashboard/services/config_service.py:205-225](), [dashboard/src/views/ProviderPage.vue:97-118]()

## CRUD Operations and Data Flow

Management logic and lifecycle state are handled inside `dashboard/src/composables/useProviderSources.ts` [dashboard/src/composables/useProviderSources.ts:46-76].

### Provider Source and Instance Management
- **Source Creation & Fetching**: Users create source configurations via templates and fetch available models using `fetchAvailableModels` [dashboard/src/components/provider/ProviderSourcesPanel.vue:72-106]() [dashboard/src/composables/useProviderSources.ts:70-71]().
- **Persistence**: Modifications trigger `isSourceModified` status flags and persist via `providerApi` requests [dashboard/src/views/ProviderPage.vue:76-87]() [dashboard/src/composables/useProviderSources.ts:2]().
- **Testing and Toggling**: Individual models support activation toggles via `v-switch` components and latency verification via `testProvider` [dashboard/src/components/provider/ProviderModelsPanel.vue:114-138]().

### Data Flow for Provider CRUD

```mermaid
graph TD
    UserAction["User Interaction"] --> ProviderPageVue["ProviderPage.vue"]
    ProviderPageVue --> useProviderSources["useProviderSources.ts"]
    useProviderSources --> providerApi["providerApi"]
    providerApi --> config_service_py["config_service.py"]
    config_service_py --> validate_config["validate_config"]
    validate_config --> PersistentStorage["AstrBotConfig Storage"]
```

Sources: [dashboard/src/composables/useProviderSources.ts:46-76](), [dashboard/src/components/provider/ProviderModelsPanel.vue:114-150](), [astrbot/dashboard/services/config_service.py:205-225]()

## Localization and I18n

Localization strings are managed through the internal translation structure.
- **Locale Files**: Translation catalogs reside in `dashboard/src/i18n/locales/` under `provider.json` [dashboard/src/i18n/locales/en-US/features/provider.json:1-167]() and `zh-CN/features/provider.json` [dashboard/src/i18n/locales/zh-CN/features/provider.json:1-167]().
- **Provider Types & Capabilities**: Maps identifiers to localized tab keys (`chatCompletion`, `speechToText`, etc.) and capability badges (`image`, `audio`, `toolUse`, `reasoning`) [dashboard/src/i18n/locales/en-US/features/provider.json:11-18]() [dashboard/src/i18n/locales/en-US/features/provider.json:152-161]().

Sources: [dashboard/src/i18n/locales/en-US/features/provider.json:1-167](), [dashboard/src/i18n/locales/zh-CN/features/provider.json:1-167]()

---

# Page: Platform Configuration UI

# Platform Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [changelogs/v4.27.2.md](changelogs/v4.27.2.md)
- [dashboard/src/components/platform/AddNewPlatform.vue](dashboard/src/components/platform/AddNewPlatform.vue)
- [dashboard/src/components/platform/PlatformRegistrationAction.vue](dashboard/src/components/platform/PlatformRegistrationAction.vue)
- [dashboard/src/i18n/locales/en-US/features/platform.json](dashboard/src/i18n/locales/en-US/features/platform.json)
- [dashboard/src/i18n/locales/ru-RU/features/platform.json](dashboard/src/i18n/locales/ru-RU/features/platform.json)
- [dashboard/src/i18n/locales/zh-CN/features/platform.json](dashboard/src/i18n/locales/zh-CN/features/platform.json)
- [dashboard/src/views/PlatformPage.vue](dashboard/src/views/PlatformPage.vue)
- [dashboard/src/views/authentication/auth/SetupPage.vue](dashboard/src/views/authentication/auth/SetupPage.vue)
- [dashboard/src/views/authentication/authForms/AuthSetup.vue](dashboard/src/views/authentication/authForms/AuthSetup.vue)

</details>



## Purpose and Scope

This document details the Vue.js-based user interface for managing platform adapters in AstrBot (`PlatformPage.vue`, `AddNewPlatform.vue`, `PlatformRegistrationAction.vue`) [dashboard/src/views/PlatformPage.vue:1-180](), [dashboard/src/components/platform/AddNewPlatform.vue:1-172](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:1-44](). Platform adapters integrate the core framework with external messaging services (such as QQ, Telegram, Discord, WeChat, Matrix, and Lark). The UI allows administrators to dynamically provision, configure, monitor runtime status, and define session routing policies for multiple bot instances.

For details on the underlying backend platform adapter lifecycle, see [Platform Adapter Architecture](). For API routing and authorization, see [Dashboard Architecture](). For the global metadata configuration schema, see [Configuration System]().

---

## Component Architecture and Code Entity Space

The platform management frontend is composed of a modular tree of Vue components that bind directly to backend services via REST endpoints (`botApi`). The architecture bridges user-facing interface elements to backend Python entities like `PlatformManager` [astrbot/core/platform/manager.py:22-39]() and `Platform` [astrbot/core/platform/platform.py:38-120]().

Title: "Platform UI and Backend Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserDashboard[""Bot Management Dashboard""]
        PlatformSidebar[""Sidebar Bot List""]
        ConfigEditor[""Connection & Routing Editor""]
        ScanLogin[""QR Code & Scan Registration""]
    end

    subgraph "Code Entity Space [dashboard/src/]"
        PlatformPageView[""PlatformPage.vue"<br/>dashboard/src/views/PlatformPage.vue""]
        AddNewPlatformComp[""AddNewPlatform.vue"<br/>dashboard/src/components/platform/AddNewPlatform.vue""]
        RegActionComp[""PlatformRegistrationAction.vue"<br/>dashboard/src/components/platform/PlatformRegistrationAction.vue""]
        PlatformUtilsJs[""platformUtils.js"<br/>dashboard/src/utils/platformUtils.js""]
    end

    subgraph "Backend Core Space [astrbot/core/]"
        ManagerClass[""PlatformManager"<br/>astrbot/core/platform/manager.py""]
        PlatformBase[""Platform"<br/>astrbot/core/platform/platform.py""]
        FilterEnum[""PlatformAdapterType"<br/>astrbot/core/star/filter/platform_adapter_type.py""]
    end

    UserDashboard --> PlatformPageView
    PlatformSidebar --> PlatformPageView
    ConfigEditor --> PlatformPageView
    ScanLogin --> RegActionComp

    PlatformPageView --> AddNewPlatformComp
    AddNewPlatformComp --> RegActionComp
    PlatformPageView --> PlatformUtilsJs
    
    AddNewPlatformComp -- "restApi" --> ManagerClass
    ManagerClass -- "instantiates" --> PlatformBase
    PlatformBase -- "filters" --> FilterEnum
```
Sources: [dashboard/src/views/PlatformPage.vue:1-180](), [dashboard/src/components/platform/AddNewPlatform.vue:1-172](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:46-87](), [dashboard/src/utils/platformUtils.js:10-48](), [astrbot/core/platform/manager.py:22-39](), [astrbot/core/platform/platform.py:38-120](), [astrbot/core/star/filter/platform_adapter_type.py:9-31]()

---

## PlatformPage.vue: Main Management Interface and Status Monitoring

### Page Layout and Structure

`PlatformPage.vue` implements a split-pane "Workbench" layout [dashboard/src/views/PlatformPage.vue:5-168](). The sidebar panel (`bot-list-panel`) lists all configured platform instances with their respective status indicators, while the main view hosts the dynamic configuration editor [dashboard/src/views/PlatformPage.vue:6-142](), [dashboard/src/views/PlatformPage.vue:146-168]().

### Platform Runtime Status Monitoring

The interface queries runtime statistics per platform ID via `getPlatformStat(selectedPlatform.id)` [dashboard/src/views/PlatformPage.vue:152](). These metrics are exposed by the backend `Platform` base class (`get_stats()`) and collected through `PlatformManager` [astrbot/core/platform/platform.py:92-119](), [astrbot/core/platform/manager.py:22-39]().

| UI Binding / Element | Source Code Entity | Status / Description |
|---|---|---|
| **Status Dot** | `getPlatformStatusClass(platform)` | Visual color representation of `PlatformStatus`: Green (`RUNNING`), Orange (`PENDING`), Red (`ERROR`), Grey (`STOPPED`) [dashboard/src/views/PlatformPage.vue:105-107](), [astrbot/core/platform/platform.py:20-27]() |
| **Status Label** | `getPlatformStatusLabel(platform)` | Localized string representations defined in locale feature packs (`connected`, `error`, `disabled`) [dashboard/src/views/PlatformPage.vue:108](), [dashboard/src/i18n/locales/zh-CN/features/platform.json:160-167]() |
| **Adapter Logo** | `getPlatformIconFor(platform)` | Resolved through `getPlatformIcon(name)` in `dashboard/src/utils/platformUtils.js` [dashboard/src/views/PlatformPage.vue:49](), [dashboard/src/utils/platformUtils.js:10-48]() |

Title: "Platform Status Monitoring Flow"
```mermaid
graph LR
    UI[""PlatformPage.vue"<br/>dashboard/src/views/PlatformPage.vue""] -- "polls getPlatformStat()" --> Service[""PlatformService"<br/>services/platform_service.py""]
    Service -- "queries" --> Manager[""PlatformManager"<br/>astrbot/core/platform/manager.py""]
    Manager -- "calls get_stats()" --> PlatformInst[""Platform"<br/>astrbot/core/platform/platform.py""]
    PlatformInst -- "returns PlatformStatus" --> UI
```
Sources: [dashboard/src/views/PlatformPage.vue:104-111](), [dashboard/src/views/PlatformPage.vue:152](), [dashboard/src/utils/platformUtils.js:10-48](), [astrbot/core/platform/platform.py:20-27](), [astrbot/core/platform/platform.py:92-119](), [astrbot/core/platform/manager.py:22-39]()

Sources: [dashboard/src/views/PlatformPage.vue:1-180](), [dashboard/src/utils/platformUtils.js:10-48](), [astrbot/core/platform/platform.py:20-119]()

---

## AddNewPlatform.vue and PlatformRegistrationAction.vue: Configuration Workflow

### Platform Creation Flow

The `AddNewPlatform` component guides users through adapter creation [dashboard/src/components/platform/AddNewPlatform.vue:2-180](). It handles platform categories (such as `aiocqhttp`, `qq_official`, `lark`, `dingtalk`, `weixin_oc`, and `matrix`) [dashboard/src/utils/platformUtils.js:10-121]().

For platforms supporting automated authentication, `PlatformRegistrationAction.vue` takes over by polling registration tasks via `botApi.registration` [dashboard/src/components/platform/PlatformRegistrationAction.vue:1-87](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:178-181]().

Title: "Platform Registration and Creation Workflow"
```mermaid
stateDiagram-v2
    state SelectPlatformType[""SelectPlatformType""]
    state ChooseMode[""ChooseMode""]
    state ScanMode[""ScanMode""]
    state ManualMode[""ManualMode""]
    state StartAction[""StartAction""]
    state PollStatus[""PollStatus""]
    state FlowCreated[""FlowCreated""]
    state ValidateId[""ValidateId""]
    state SaveConfig[""SaveConfig""]

    [*] --> SelectPlatformType: "User selects adapter category"
    SelectPlatformType --> ChooseMode: "Scan vs Manual configuration"
    ChooseMode --> ScanMode: "PlatformRegistrationAction.vue active"
    ChooseMode --> ManualMode: "AstrBotConfig.vue form active"
    
    ScanMode --> StartAction: "botApi.registration('start')"
    StartAction --> PollStatus: "Schedule setInterval poll"
    PollStatus --> FlowCreated: "Status becomes 'created'"
    
    ManualMode --> ValidateId: "Check platform ID for invalid characters"
    ValidateId --> SaveConfig: "Persist via AstrBotConfig"
    
    FlowCreated --> [*]
    SaveConfig --> [*]
```
Sources: [dashboard/src/components/platform/AddNewPlatform.vue:35-180](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:53-87](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:178-230]()

Sources: [dashboard/src/components/platform/AddNewPlatform.vue:1-180](), [dashboard/src/components/platform/PlatformRegistrationAction.vue:1-230]()

---

## Config Profile Routing and UMO Pattern Management

The platform configuration UI includes a dedicated session routing tab allowing different conversation sources (group IDs or direct messages) to target distinct configuration profiles [dashboard/src/i18n/locales/zh-CN/features/platform.json:17-48]().

- **Message Types**: Supports filtering by `All`, `GroupMessage`, and `FriendMessage` [dashboard/src/i18n/locales/zh-CN/features/platform.json:133-142]().
- **UMO Patterns**: Advanced rules matching via Unified Message Origin patterns (e.g., `bot-id:GroupMessage:*`) [dashboard/src/i18n/locales/zh-CN/features/platform.json:34-41]().
- **Default Profiles**: Unbound conversations fall back to the instance default profile [dashboard/src/i18n/locales/zh-CN/features/platform.json:21-23]().

Sources: [dashboard/src/i18n/locales/zh-CN/features/platform.json:17-48](), [dashboard/src/i18n/locales/en-US/features/platform.json:17-48]()

---

## Platform Adapters, Metadata, and Utility Helpers

The frontend relies heavily on utility mappings defined in `dashboard/src/utils/platformUtils.js` and backend enumeration classes to display correct assets, display names, and tutorial links.

- **Platform Logos**: `getPlatformIcon(name)` resolves adapter image assets for OneBot (`aiocqhttp`), QQ Official, WeChat (`weixin_oc`), Feishu (`lark`), DingTalk, Telegram, Discord, Slack, KOOK, Satori, Matrix, and others [dashboard/src/utils/platformUtils.js:10-48]().
- **Display Names**: `getPlatformDisplayName(platformId)` provides human-readable labels such as `aiocqhttp (OneBot v11)` and `weixin_official_account (微信公众号)` [dashboard/src/utils/platformUtils.js:101-121]().
- **Matrix Integration**: Community-maintained Matrix adapters utilize settings like `matrix_homeserver`, `matrix_user_id`, and `matrix_auth_method` [docs/zh/platform/matrix.md:38-41]().
- **Type Filtering**: Backend filtering relies on the `PlatformAdapterType` flag enum and `ADAPTER_NAME_2_TYPE` dictionary mapping [astrbot/core/star/filter/platform_adapter_type.py:9-54]().

Sources: [dashboard/src/utils/platformUtils.js:10-121](), [docs/zh/platform/matrix.md:38-41](), [astrbot/core/star/filter/platform_adapter_type.py:9-54]()

---

# Page: Extension Management UI

# Extension Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/star/command_management.py](astrbot/core/star/command_management.py)
- [dashboard/src/components/extension/MarketPluginCard.vue](dashboard/src/components/extension/MarketPluginCard.vue)
- [dashboard/src/components/extension/SkillsSection.vue](dashboard/src/components/extension/SkillsSection.vue)
- [dashboard/src/components/extension/componentPanel/components/CommandFilters.vue](dashboard/src/components/extension/componentPanel/components/CommandFilters.vue)
- [dashboard/src/components/extension/componentPanel/components/CommandTable.vue](dashboard/src/components/extension/componentPanel/components/CommandTable.vue)
- [dashboard/src/components/extension/componentPanel/components/DetailsDialog.vue](dashboard/src/components/extension/componentPanel/components/DetailsDialog.vue)
- [dashboard/src/components/extension/componentPanel/composables/useCommandActions.ts](dashboard/src/components/extension/componentPanel/composables/useCommandActions.ts)
- [dashboard/src/components/extension/componentPanel/index.vue](dashboard/src/components/extension/componentPanel/index.vue)
- [dashboard/src/components/extension/componentPanel/types.ts](dashboard/src/components/extension/componentPanel/types.ts)
- [dashboard/src/components/shared/ExtensionCard.vue](dashboard/src/components/shared/ExtensionCard.vue)
- [dashboard/src/i18n/locales/en-US/features/command.json](dashboard/src/i18n/locales/en-US/features/command.json)
- [dashboard/src/i18n/locales/en-US/features/extension.json](dashboard/src/i18n/locales/en-US/features/extension.json)
- [dashboard/src/i18n/locales/ru-RU/features/command.json](dashboard/src/i18n/locales/ru-RU/features/command.json)
- [dashboard/src/i18n/locales/ru-RU/features/extension.json](dashboard/src/i18n/locales/ru-RU/features/extension.json)
- [dashboard/src/i18n/locales/zh-CN/features/command.json](dashboard/src/i18n/locales/zh-CN/features/command.json)
- [dashboard/src/i18n/locales/zh-CN/features/extension.json](dashboard/src/i18n/locales/zh-CN/features/extension.json)
- [dashboard/src/views/ExtensionPage.vue](dashboard/src/views/ExtensionPage.vue)
- [dashboard/src/views/extension/InstalledPluginsTab.vue](dashboard/src/views/extension/InstalledPluginsTab.vue)
- [dashboard/src/views/extension/MarketPluginsTab.vue](dashboard/src/views/extension/MarketPluginsTab.vue)
- [dashboard/src/views/extension/PluginDetailPage.vue](dashboard/src/views/extension/PluginDetailPage.vue)
- [dashboard/src/views/extension/useExtensionPage.js](dashboard/src/views/extension/useExtensionPage.js)
- [tests/unit/test_command_plugin_activation.py](tests/unit/test_command_plugin_activation.py)

</details>



The Extension Management UI provides a web-based interface for browsing, installing, configuring, and managing AstrBot plugins ("Stars"), Model Context Protocol (MCP) servers, local/remote skills, and command handlers. This page details the Vue.js frontend architecture, composable state management, API integrations, and backend synchronization mechanisms powering extension control.

For backend execution details regarding plugin lifecycles, see [Plugin System (Stars)](). For related REST API endpoints, see [Plugin Marketplace and Installation]().

## Architecture and Component Orchestration

The UI is anchored by `ExtensionPage.vue` [dashboard/src/views/ExtensionPage.vue:1-29](), which acts as the top-level orchestrator and delegates state management to `useExtensionPage` [dashboard/src/views/extension/useExtensionPage.js:33](). Sub-views handle specific functional domains such as installed plugins (`InstalledPluginsTab.vue`), marketplace browsing (`MarketPluginsTab.vue`), and plugin inspection (`PluginDetailPage.vue`).

**Diagram 1: Extension Management UI Architecture & Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI_Ext[""AstrBot Plugins View""]
        UI_Market[""Plugin Marketplace""]
        UI_Mcp[""MCP Server Management""]
        UI_Skills[""Local & Neo Skills""]
        UI_Cmd[""Command Management""]
    end

    subgraph "CodeEntitySpace"
        ExtPage[""ExtensionPage.vue [dashboard/src/views/ExtensionPage.vue]""]
        UseExt[""useExtensionPage() [dashboard/src/views/extension/useExtensionPage.js]""]
        InstalledTab[""InstalledPluginsTab.vue [dashboard/src/views/extension/InstalledPluginsTab.vue]""]
        MarketTab[""MarketPluginsTab.vue [dashboard/src/views/extension/MarketPluginsTab.vue]""]
        SkillsSec[""SkillsSection.vue [dashboard/src/components/extension/SkillsSection.vue]""]
        ExtCard[""ExtensionCard.vue [dashboard/src/components/shared/ExtensionCard.vue]""]
        CmdMgmt[""command_management.py [astrbot/core/star/command_management.py]""]
    end

    UI_Ext --> ExtPage
    UI_Market --> ExtPage
    UI_Mcp --> ExtPage
    UI_Skills --> ExtPage
    UI_Cmd --> ExtPage

    ExtPage --> UseExt
    ExtPage --> InstalledTab
    ExtPage --> MarketTab
    ExtPage --> SkillsSec

    InstalledTab --> ExtCard
    UseExt -.-> CmdMgmt

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [dashboard/src/views/ExtensionPage.vue:1-29](), [dashboard/src/views/extension/useExtensionPage.js:33-75](), [dashboard/src/components/shared/ExtensionCard.vue:1-28](), [astrbot/core/star/command_management.py:51-91]()

## State Management and Composable Logic

State management is centralized in `useExtensionPage.js` [dashboard/src/views/extension/useExtensionPage.js:33](), exposing reactive variables and action handlers to view components.

### Core State Variables

| Variable | Type | Purpose | Source |
|----------|------|---------|--------|
| `activeTab` | `ref<string>` | Active tab routing (`installed`, `market`, `mcp`, `skills`, `components`) | [dashboard/src/views/extension/useExtensionPage.js:72-75]() |
| `extension_data` | `reactive` | Installed extension records and metadata | [dashboard/src/views/extension/useExtensionPage.js:87-90]() |
| `pluginMarketData` | `ref<array>` | Marketplace registry items fetched from remote sources | [dashboard/src/views/extension/useExtensionPage.js:103]() |
| `loadingDialog` | `reactive` | Execution overlay for long-running install/update tasks | [dashboard/src/views/extension/useExtensionPage.js:104-109]() |
| `conflictDialog` | `reactive` | Tracks command/handler routing conflicts | [dashboard/src/views/extension/useExtensionPage.js:48-51]() |

Sources: [dashboard/src/views/extension/useExtensionPage.js:48-115]()

## Tab System and Views

The UI organizes extension workflows into distinct tabs synchronized via route hashes [dashboard/src/views/extension/useExtensionPage.js:72-86]():
- **AstrBot Plugins (`InstalledPluginsTab.vue`)**: Manages installed plugins with pinning logic [dashboard/src/views/extension/InstalledPluginsTab.vue:170-219](), search filtering [dashboard/src/views/extension/InstalledPluginsTab.vue:251-265](), and quick actions [dashboard/src/components/shared/ExtensionCard.vue:31-43]().
- **Plugin Marketplace (`MarketPluginsTab.vue`)**: Marketplace browsing with category filters, source switching, and quick install [dashboard/src/views/extension/MarketPluginsTab.vue:153-187]().
- **Skills (`SkillsSection.vue`)**: Local and Neo remote skills interface [dashboard/src/components/extension/SkillsSection.vue:5-12]().
- **Management Behaviors / Commands**: Interacts with command routing APIs to resolve namespace collisions and manage permissions [astrbot/core/star/command_management.py:51-91]().

Sources: [dashboard/src/views/ExtensionPage.vue:19-27](), [dashboard/src/views/extension/useExtensionPage.js:72-86](), [dashboard/src/views/extension/MarketPluginsTab.vue:153-187](), [dashboard/src/components/extension/SkillsSection.vue:5-12]()

## Skills Management

The `SkillsSection.vue` component handles local and Neo skills [dashboard/src/components/extension/SkillsSection.vue:5-12]().

- **Local Skills**: Discovers script paths, monitors sandbox status (`source_type === 'sandbox_only'`, `preset`) [dashboard/src/components/extension/SkillsSection.vue:141-147](), and supports batch selection and deletion [dashboard/src/components/extension/SkillsSection.vue:56-102]().
- **Neo Skills**: Provides access to cloud-hosted skill definitions with promotion and synchronization workflows.

Sources: [dashboard/src/components/extension/SkillsSection.vue:1-195]()

## Plugin Lifecycle, Installation, and Command Management

Plugin actions are triggered from `ExtensionCard.vue` [dashboard/src/components/shared/ExtensionCard.vue:31-43]() and `MarketPluginCard.vue` [dashboard/src/components/extension/MarketPluginCard.vue:25]().

### Command Conflict Resolution & Syncing
When command registrations change or conflict, the backend manages command states through `command_management.py`:
- `sync_command_configs()`: Cleans up stale command records from the database [astrbot/core/star/command_management.py:51-61]().
- `toggle_command()`: Enables or disables specific command handlers [astrbot/core/star/command_management.py:63-91]().
- `rename_command()`: Handles command remapping and alias resolution [astrbot/core/star/command_management.py:94-143]().

**Diagram 2: Command Configuration and Conflict Synchronization Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI_Conflict[""User Resolves Command Conflicts""]
        UI_Toggle[""User Toggles Command State""]
    end

    subgraph "CodeEntitySpace"
        ExtPage[""ExtensionPage.vue [dashboard/src/views/ExtensionPage.vue]""]
        CommandApi[""commandApi.list() [dashboard/src/views/extension/useExtensionPage.js]""]
        SyncCmds[""sync_command_configs() [astrbot/core/star/command_management.py]""]
        ToggleCmd[""toggle_command() [astrbot/core/star/command_management.py]""]
        DbHelper[""db_helper [astrbot/core/db_helper]""]
    end

    UI_Conflict --> ExtPage
    ExtPage --> CommandApi
    UI_Toggle --> ToggleCmd
    ToggleCmd --> SyncCmds
    SyncCmds --> DbHelper

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [dashboard/src/views/ExtensionPage.vue:29-183](), [dashboard/src/views/extension/useExtensionPage.js:52-65](), [astrbot/core/star/command_management.py:51-91]()

### Uninstall Workflow
1. User invokes deletion from `ExtensionCard.vue` [dashboard/src/components/shared/ExtensionCard.vue:151-153]().
2. `UninstallConfirmDialog.vue` presents options to purge configuration files (`data/config`) and persistent data (`data/plugin_data`) [dashboard/src/components/shared/UninstallConfirmDialog.vue:1-5](), [dashboard/src/i18n/locales/zh-CN/features/extension.json:217-224]().
3. The parent composable dispatches the deletion request to `pluginApi`.

Sources: [dashboard/src/components/shared/ExtensionCard.vue:151-160](), [dashboard/src/components/shared/UninstallConfirmDialog.vue:1-5](), [dashboard/src/i18n/locales/zh-CN/features/extension.json:217-224]()

---

# Page: Web Chat Interface

# Web Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/platform/sources/webchat/webchat_adapter.py](astrbot/core/platform/sources/webchat/webchat_adapter.py)
- [astrbot/core/platform/sources/webchat/webchat_event.py](astrbot/core/platform/sources/webchat/webchat_event.py)
- [astrbot/core/platform/sources/webchat/webchat_queue_mgr.py](astrbot/core/platform/sources/webchat/webchat_queue_mgr.py)
- [astrbot/core/utils/t2i/template/shiki_runtime.iife.js](astrbot/core/utils/t2i/template/shiki_runtime.iife.js)
- [astrbot/core/workspace.py](astrbot/core/workspace.py)
- [astrbot/dashboard/api/bots.py](astrbot/dashboard/api/bots.py)
- [astrbot/dashboard/api/chat_projects.py](astrbot/dashboard/api/chat_projects.py)
- [astrbot/dashboard/api/files.py](astrbot/dashboard/api/files.py)
- [astrbot/dashboard/services/chatui_project_service.py](astrbot/dashboard/services/chatui_project_service.py)
- [dashboard/package.json](dashboard/package.json)
- [dashboard/pnpm-lock.yaml](dashboard/pnpm-lock.yaml)
- [dashboard/scripts/build-t2i-shiki-runtime.mjs](dashboard/scripts/build-t2i-shiki-runtime.mjs)
- [dashboard/src/components/chat/Chat.vue](dashboard/src/components/chat/Chat.vue)
- [dashboard/src/components/chat/ChatInput.vue](dashboard/src/components/chat/ChatInput.vue)
- [dashboard/src/components/chat/ChatMessageList.vue](dashboard/src/components/chat/ChatMessageList.vue)
- [dashboard/src/components/chat/ConfigSelector.vue](dashboard/src/components/chat/ConfigSelector.vue)
- [dashboard/src/components/chat/MessageList.vue](dashboard/src/components/chat/MessageList.vue)
- [dashboard/src/components/chat/ReasoningSidebar.vue](dashboard/src/components/chat/ReasoningSidebar.vue)
- [dashboard/src/components/chat/StandaloneChat.vue](dashboard/src/components/chat/StandaloneChat.vue)
- [dashboard/src/components/chat/ThreadPanel.vue](dashboard/src/components/chat/ThreadPanel.vue)
- [dashboard/src/components/chat/ThreadedMarkdownMessagePart.vue](dashboard/src/components/chat/ThreadedMarkdownMessagePart.vue)
- [dashboard/src/components/chat/WorkspaceFilesPanel.vue](dashboard/src/components/chat/WorkspaceFilesPanel.vue)
- [dashboard/src/components/chat/markdownRenderConfig.ts](dashboard/src/components/chat/markdownRenderConfig.ts)
- [dashboard/src/components/chat/message_list_comps/MarkdownMessagePart.vue](dashboard/src/components/chat/message_list_comps/MarkdownMessagePart.vue)
- [dashboard/src/components/chat/message_list_comps/ReasoningBlock.vue](dashboard/src/components/chat/message_list_comps/ReasoningBlock.vue)
- [dashboard/src/components/chat/message_list_comps/ReasoningTimeline.vue](dashboard/src/components/chat/message_list_comps/ReasoningTimeline.vue)
- [dashboard/src/components/chat/message_list_comps/RefsSidebar.vue](dashboard/src/components/chat/message_list_comps/RefsSidebar.vue)
- [dashboard/src/components/shared/ThemeAwareMarkdownCodeBlock.vue](dashboard/src/components/shared/ThemeAwareMarkdownCodeBlock.vue)
- [dashboard/src/composables/useConversations.ts](dashboard/src/composables/useConversations.ts)
- [dashboard/src/composables/useMediaHandling.ts](dashboard/src/composables/useMediaHandling.ts)
- [dashboard/src/composables/useMessages.ts](dashboard/src/composables/useMessages.ts)
- [dashboard/src/composables/useRecording.ts](dashboard/src/composables/useRecording.ts)
- [dashboard/src/composables/useSessions.ts](dashboard/src/composables/useSessions.ts)
- [dashboard/src/i18n/locales/en-US/features/chat.json](dashboard/src/i18n/locales/en-US/features/chat.json)
- [dashboard/src/i18n/locales/ru-RU/features/chat.json](dashboard/src/i18n/locales/ru-RU/features/chat.json)
- [dashboard/src/i18n/locales/zh-CN/features/chat.json](dashboard/src/i18n/locales/zh-CN/features/chat.json)
- [dashboard/src/stores/chatHeader.ts](dashboard/src/stores/chatHeader.ts)
- [dashboard/src/theme/DarkTheme.ts](dashboard/src/theme/DarkTheme.ts)
- [dashboard/src/theme/LightTheme.ts](dashboard/src/theme/LightTheme.ts)
- [dashboard/src/types/themeTypes/ThemeType.ts](dashboard/src/types/themeTypes/ThemeType.ts)
- [dashboard/src/utils/chatConfigBinding.ts](dashboard/src/utils/chatConfigBinding.ts)
- [dashboard/src/utils/shiki.js](dashboard/src/utils/shiki.js)
- [dashboard/src/utils/shikiLimitedBundle.js](dashboard/src/utils/shikiLimitedBundle.js)
- [dashboard/src/utils/streamMonacoDisabled.js](dashboard/src/utils/streamMonacoDisabled.js)
- [dashboard/src/views/ChatPage.vue](dashboard/src/views/ChatPage.vue)
- [dashboard/tests/shikiLimitedBundle.test.mjs](dashboard/tests/shikiLimitedBundle.test.mjs)
- [tests/unit/test_chatui_project_service.py](tests/unit/test_chatui_project_service.py)

</details>



The Web Chat Interface provides a browser-based chat experience within the AstrBot dashboard, enabling users to interact with the bot directly through the web UI. It implements a complete platform adapter that integrates with AstrBot's message processing pipeline, supporting text, images, audio, and file messages with real-time streaming responses via Server-Sent Events (SSE) or WebSockets, inline GenUI rendering, drag-and-drop uploads, and structured JSON cards in group-chat contexts.

## Architecture Overview

The Web Chat system consists of a Vue.js frontend, a FastAPI-based backend API, a platform adapter, and a queue-based message routing system managed by `WebChatQueueMgr`.

Title: Web Chat System Architecture
```mermaid
graph TB
    subgraph "Dashboard Frontend (Vue.js)"
        ChatPage["ChatPage.vue"]
        Chat["Chat.vue"]
        MessageList["MessageList.vue"]
        ChatInput["ChatInput.vue"]
        useMessages["useMessages.ts"]
    end
    
    subgraph "Backend API (FastAPI)"
        ChatRoute["ChatRoute"]
    end
    
    subgraph "Queue Management"
        WebChatQueueMgr["WebChatQueueMgr"]
        InputQueues["InputQueues"]
        BackQueues["BackQueues"]
    end
    
    subgraph "Platform Integration"
        WebChatAdapter["WebChatAdapter"]
        WebChatMessageEvent["WebChatMessageEvent"]
    end
    
    subgraph "Persistence"
        DB["db_helper"]
        Attachments["attachments"]
    end
    
    ChatPage --> Chat
    Chat --> MessageList
    Chat --> ChatInput
    ChatInput -.-> useMessages
    useMessages -->|"HTTP POST / SSE"| ChatRoute
    
    ChatRoute -->|"Put"| InputQueues
    
    WebChatQueueMgr -->|"Manages"| InputQueues
    WebChatQueueMgr -->|"Manages"| BackQueues
    
    WebChatAdapter -->|"Listens"| InputQueues
    WebChatAdapter -->|"Dispatch"| EventBus["EventBus"]
    
    EventBus -->|"send_by_session"| WebChatMessageEvent
    WebChatMessageEvent -->|"Put response"| BackQueues
    BackQueues -->|"Stream"| useMessages
    
    WebChatMessageEvent -->|"Save"| Attachments
    ChatRoute -->|"CRUD"| DB
```
Sources: [dashboard/src/views/ChatPage.vue:1-15](), [dashboard/src/components/chat/Chat.vue:7-185](), [astrbot/core/platform/sources/webchat/webchat_adapter.py:62-85](), [dashboard/src/composables/useMessages.ts:155-172](), [astrbot/core/platform/sources/webchat/webchat_event.py:20-27]()

## Frontend Components and State Management (`useMessages`)

The frontend separates UI presentation from message handling logic and state management across several modular components.

### UI Structure and Components
- **`ChatPage.vue`**: Top-level view container wrapping `Chat.vue` [dashboard/src/views/ChatPage.vue:1-15]().
- **`Chat.vue`**: Orchestrates sidebar navigation, session listing, project grouping via `ProjectList`, and layout toggling (`chatSidebarCollapsed`) [dashboard/src/components/chat/Chat.vue:7-185]().
- **`MessageList.vue`**: Renders message rows, supporting `ReasoningBlock` for thinking processes, `ToolCallCard` for tool execution, and specialized blocks for images, audio, video, and files [dashboard/src/components/chat/MessageList.vue:12-175]().
- **`ChatInput.vue`**: Manages composer text input, multi-line auto-resizing, staged attachments, and command suggestions [dashboard/src/components/chat/ChatInput.vue:1-175](). Integrates `ConfigSelector` for per-session model/config binding [dashboard/src/components/chat/ChatInput.vue:153-160]().
- **`StandaloneChat.vue`**: Streamlined chat component utilized in embedded views or popups, featuring global drag-and-drop overlay handling [dashboard/src/components/chat/StandaloneChat.vue:2-10]().

### useMessages Composable
Encapsulates communication logic and message state management [dashboard/src/composables/useMessages.ts:155-172]().
- **Transport Modes**: Manages both `sse` and `websocket` streams [dashboard/src/composables/useMessages.ts:5-5]().
- **Streaming State**: Tracks active server runs via `activeConnections` and computes streaming visibility via `isMessageStreaming` [dashboard/src/composables/useMessages.ts:163-225]().
- **Media Resolution**: Resolves `attachment_id` or `filename` fields into local blob URLs asynchronously using an internal `attachmentBlobCache` [dashboard/src/composables/useMessages.ts:167-235]().
- **Inline GenUI**: Automatically appends request flags via `buildChatRequestFlags` to enable inline GenUI rendering (`enable_inline_genui: true`) and streaming (`enable_streaming: true`) [dashboard/src/composables/useMessages.ts:7-17]().

Sources: [dashboard/src/views/ChatPage.vue:1-15](), [dashboard/src/components/chat/Chat.vue:7-185](), [dashboard/src/components/chat/MessageList.vue:12-175](), [dashboard/src/components/chat/ChatInput.vue:1-175](), [dashboard/src/composables/useMessages.ts:5-235]()

## Attachment Handling and Drag-and-Drop Uploads

The web chat interface provides robust multi-format attachment staging and ingestion capabilities.

- **Long-Paste Conversion**: `ChatInput.vue` monitors pasted content lengths and converts oversized raw text blocks into text file attachments when limits are exceeded.
- **Staged Preview**: Selected images, audio snippets, and files are rendered in an `attachments-preview` container before submission [dashboard/src/components/chat/ChatInput.vue:28-86]().
- **Global Drag-and-Drop**: `StandaloneChat.vue` and `Chat.vue` capture global drag events (`dragenter`, `dragleave`, `drop`), rendering a full-screen `chat-drop-overlay` prompting the user with `input.dropToUpload` to ingest files directly into the current session [dashboard/src/components/chat/StandaloneChat.vue:2-10]().

Sources: [dashboard/src/components/chat/ChatInput.vue:28-86](), [dashboard/src/components/chat/StandaloneChat.vue:2-10]()

## Platform Adapter Integration (`WebChatAdapter`, `WebChatMessageEvent`)

The `WebChatAdapter` acts as the platform gateway between incoming dashboard HTTP/WebSocket requests and AstrBot's internal message event bus.

Title: Web Chat Natural Language to Code Entity Space
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["UserPromptAndAttachments"]
    end
    
    subgraph "Code Entity Space"
        Adapter["WebChatAdapter"]
        Event["WebChatMessageEvent"]
        QueueMgr["WebChatQueueMgr"]
        Storage["db_helper"]
    end
    
    UserPrompt -->|"POST /api/chat/send"| QueueMgr
    QueueMgr -->|"convert_message"| Adapter
    Adapter -->|"instantiate"| Event
    Event -->|"send"| Storage
    Storage -->|"put_back_queue"| QueueMgr
    QueueMgr -->|"SSEWSStream"| UserPrompt
```
Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:62-85](), [astrbot/core/platform/sources/webchat/webchat_event.py:23-47]()

### Message Conversion and History Resolution
`WebChatAdapter` implements `send_by_session` and `_parse_message_parts` to convert stored storage message parts (including quoted replies) back into active `MessageChain` instances by querying `db_helper.get_platform_message_history_by_id` [astrbot/core/platform/sources/webchat/webchat_adapter.py:86-197]().

### Response Streaming and Media Persistence
`WebChatMessageEvent._send` serializes outbound message chains into specific dictionary payloads (`plain`, `image`, `record`, `file`, `json`, `end`, `complete`) and pushes them into `webchat_queue_mgr` queues [astrbot/core/platform/sources/webchat/webchat_event.py:29-163]().
- Media elements (images, voice recordings, raw files) are extracted, written to the local `/data/attachments` directory with unique timestamp identifiers via `generate_timestamp_id`, and served back to the client [astrbot/core/platform/sources/webchat/webchat_event.py:78-147]().

Sources: [astrbot/core/platform/sources/webchat/webchat_adapter.py:86-197](), [astrbot/core/platform/sources/webchat/webchat_event.py:29-163]()

## Session, Project, and Workspace Management

The web chat UI organizes conversational history through hierarchical projects, sessions, and associated filesystem workspaces.

Title: Project and Workspace Entity Relationship
```mermaid
graph TD
    subgraph "Project System"
        Project["ProjectRecord"]
        Session["SessionRecord"]
    end
    
    subgraph "Workspace System"
        Workspace["WorkspacePathService"]
        FileTree["WorkspaceFilesPanel.vue"]
    end
    
    Project -->|"contains"| Session
    Project -->|"defines"| Workspace
    Workspace -->|"manages"| LocalFiles["LocalWorkspaceDirectory"]
    FileTree -->|"visualizes"| LocalFiles
```

- **Projects & Sessions**: Managed through `useSessions.ts` and `ProjectList.vue`, supporting creation, renaming, deletion, and batch operations [dashboard/src/composables/useSessions.ts:50-158]().
- **Workspace File Browser**: The `WorkspaceFilesPanel.vue` component provides a tree view of files inside the active workspace path, supporting file filtering, refreshing, downloading, and inline code/markdown previews.

Sources: [dashboard/src/composables/useSessions.ts:50-158](), [dashboard/src/i18n/locales/en-US/features/chat.json:180-197]()

## JSON Cards in Group-Chat Context

To support rich interactions in group chats and multi-agent setups, the web chat interface handles structured JSON payloads within message components.

Title: JSON Card Processing Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
        GroupContext["GroupChatAndMultiAgentContext"]
    end
    
    subgraph "Code Entity Space"
        JsonComp["JsonComponent"]
        QueueMgr["webchat_queue_mgr"]
        FrontendRenderer["MessageList.vue"]
    end
    
    GroupContext -->|"EmitsJsonComponent"| JsonComp
    JsonComp -->|"json.dumps"| QueueMgr
    QueueMgr -->|"StreamPayload"| FrontendRenderer
    FrontendRenderer -->|"RenderUICard"| GroupContext
```

- When an agent or plugin emits a `Json` message component in a group chat context, `WebChatMessageEvent._send` serializes the structured JSON data into the back queue [astrbot/core/platform/sources/webchat/webchat_event.py:65-77]().
- The frontend `MessageList.vue` intercepts the JSON payload block and renders interactive UI cards or widgets in place of raw text dumps.

Sources: [astrbot/core/platform/sources/webchat/webchat_event.py:65-77](), [dashboard/src/components/chat/MessageList.vue:1-175]()

---

# Page: Dynamic Configuration Components

# Dynamic Configuration Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/src/components/config/AstrBotCoreConfigWrapper.vue](dashboard/src/components/config/AstrBotCoreConfigWrapper.vue)
- [dashboard/src/components/config/UnsavedChangesConfirmDialog.vue](dashboard/src/components/config/UnsavedChangesConfirmDialog.vue)
- [dashboard/src/components/shared/AstrBotConfig.vue](dashboard/src/components/shared/AstrBotConfig.vue)
- [dashboard/src/components/shared/AstrBotConfigV4.vue](dashboard/src/components/shared/AstrBotConfigV4.vue)
- [dashboard/src/components/shared/ConfigDefaultReset.vue](dashboard/src/components/shared/ConfigDefaultReset.vue)
- [dashboard/src/components/shared/ConfigItemRenderer.vue](dashboard/src/components/shared/ConfigItemRenderer.vue)
- [dashboard/src/components/shared/KnowledgeBaseSelector.vue](dashboard/src/components/shared/KnowledgeBaseSelector.vue)
- [dashboard/src/components/shared/ListConfigItem.vue](dashboard/src/components/shared/ListConfigItem.vue)
- [dashboard/src/components/shared/ObjectEditor.vue](dashboard/src/components/shared/ObjectEditor.vue)
- [dashboard/src/components/shared/PersonaQuickPreview.vue](dashboard/src/components/shared/PersonaQuickPreview.vue)
- [dashboard/src/components/shared/PersonaSelector.vue](dashboard/src/components/shared/PersonaSelector.vue)
- [dashboard/src/components/shared/PluginSetSelector.vue](dashboard/src/components/shared/PluginSetSelector.vue)
- [dashboard/src/components/shared/ProviderSelector.vue](dashboard/src/components/shared/ProviderSelector.vue)
- [dashboard/src/components/shared/ReadmeDialog.vue](dashboard/src/components/shared/ReadmeDialog.vue)
- [dashboard/src/components/shared/StyledMenu.vue](dashboard/src/components/shared/StyledMenu.vue)
- [dashboard/src/components/shared/TemplateListEditor.vue](dashboard/src/components/shared/TemplateListEditor.vue)
- [dashboard/src/i18n/locales/en-US/core/common.json](dashboard/src/i18n/locales/en-US/core/common.json)
- [dashboard/src/i18n/locales/en-US/core/shared.json](dashboard/src/i18n/locales/en-US/core/shared.json)
- [dashboard/src/i18n/locales/en-US/features/config.json](dashboard/src/i18n/locales/en-US/features/config.json)
- [dashboard/src/i18n/locales/ru-RU/core/common.json](dashboard/src/i18n/locales/ru-RU/core/common.json)
- [dashboard/src/i18n/locales/ru-RU/core/shared.json](dashboard/src/i18n/locales/ru-RU/core/shared.json)
- [dashboard/src/i18n/locales/ru-RU/features/config.json](dashboard/src/i18n/locales/ru-RU/features/config.json)
- [dashboard/src/i18n/locales/zh-CN/core/common.json](dashboard/src/i18n/locales/zh-CN/core/common.json)
- [dashboard/src/i18n/locales/zh-CN/core/shared.json](dashboard/src/i18n/locales/zh-CN/core/shared.json)
- [dashboard/src/i18n/locales/zh-CN/features/config.json](dashboard/src/i18n/locales/zh-CN/features/config.json)
- [dashboard/src/utils/pluginConfigDefaults.mjs](dashboard/src/utils/pluginConfigDefaults.mjs)
- [dashboard/src/views/ConfigPage.vue](dashboard/src/views/ConfigPage.vue)
- [dashboard/tests/pluginConfigDefaults.test.mjs](dashboard/tests/pluginConfigDefaults.test.mjs)

</details>



## Purpose and Scope

This document details the dynamic configuration rendering system used in the AstrBot dashboard. The system utilizes a metadata-driven architecture to automatically generate interactive UI forms from Python-defined configuration schemas (`CONFIG_METADATA`). This ensures a consistent user experience across platform adapters, LLM providers, plugin settings, and system configurations while maintaining strict type validation and internationalization.

For the underlying configuration logic, see [2.2. Configuration System](). For persistence and API details, see [2.2.5. Configuration API and Management]().

Sources: `[dashboard/src/components/shared/AstrBotConfig.vue:12-49]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:1-71]()`

---

## Overview

The system bridges the gap between static Python configuration definitions and dynamic Vue.js frontend components. It transforms metadata structures into reactive forms, providing:

- **Automatic UI Generation**: Components like `AstrBotConfig.vue` and `AstrBotConfigV4.vue` render appropriate inputs based on metadata types. `[dashboard/src/components/shared/AstrBotConfig.vue:185-193]()`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:263-265]()`
- **Type Safety**: Enforces constraints for strings, integers, floats, booleans, and complex structures like `template_list` and `dict`. `[dashboard/src/components/shared/ConfigItemRenderer.vue:142-201]()`
- **Conditional Rendering**: Fields can be hidden or shown based on the values of other configuration items using the `condition` metadata property. `[dashboard/src/components/shared/AstrBotConfig.vue:151-162]`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:153-161]()`
- **Specialized Selectors**: Custom renderers for providers, personas, and knowledge bases are integrated into the generic configuration flow via the `_special` attribute. `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-55]()`
- **Platform Metadata Integration**: Platform adapters define their own `CONFIG_METADATA` which is registered and rendered using these same components. `[dashboard/src/views/ConfigPage.vue:70-75]()`

Sources: `[dashboard/src/components/shared/AstrBotConfig.vue:12-49]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:1-71]`, `[dashboard/src/views/ConfigPage.vue:67-76]()`

---

## Architecture

### Component Hierarchy and Data Flow

The configuration UI is built using a recursive component structure. `AstrBotConfig` (and its V4 variant) acts as a container that iterates through metadata and delegates individual field rendering to `ConfigItemRenderer`.

Title: "Configuration Component Hierarchy"
```mermaid
flowchart TD
    subgraph "Frontend_Config_View"
        ConfigPage["ConfigPage.vue"]
        CoreWrapper["AstrBotCoreConfigWrapper.vue"]
    end

    subgraph "Core_Rendering_Logic"
        ABC["AstrBotConfigV4.vue"]
        CIR["ConfigItemRenderer.vue"]
    end

    subgraph "Specialized_Components"
        PS["ProviderSelector.vue"]
        PersS["PersonaSelector.vue"]
        KBS["KnowledgeBaseSelector.vue"]
        TLE["TemplateListEditor.vue"]
        LCI["ListConfigItem.vue"]
    end

    ConfigPage --> CoreWrapper
    CoreWrapper --> ABC
    ABC --> ABC
    ABC --> CIR
    
    CIR --> PS
    CIR --> PersS
    CIR --> KBS
    CIR --> TLE
    CIR --> LCI
```
Sources: `[dashboard/src/components/shared/AstrBotConfigV4.vue:263-265]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:1-44]`, `[dashboard/src/components/shared/AstrBotConfig.vue:220-229]()`

### Code Entity Mapping: Metadata to UI

The following diagrams bridge natural language requirements and configuration concepts to code entities across the codebase.

Title: "Concept to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Natural_Language_Concepts"
        C1["Nested_Configuration"]
        C2["LLM_Provider_Selection"]
        C3["Multiple_Items_Templates"]
        C4["Feature_Toggles"]
        C5["Batch_List_Import"]
        C6["AI_Persona_Management"]
    end

    subgraph "Code_Entity_Space"
        E1["AstrBotConfig.vue"]
        E2["ProviderSelector.vue"]
        E3["TemplateListEditor.vue"]
        E4["ConfigItemRenderer.vue"]
        E5["ListConfigItem.vue"]
        E6["PersonaSelector.vue"]
    end

    subgraph "Metadata_Keys"
        M1["type_object"]
        M2["_special_select_provider"]
        M3["type_template_list"]
        M4["type_bool"]
        M5["type_list"]
        M6["_special_select_persona"]
    end

    C1 --- E1
    E1 --- M1
    C2 --- E2
    E2 --- M2
    C3 --- E3
    E3 --- M3
    C4 --- E4
    E4 --- M4
    C5 --- E5
    E5 --- M5
    C6 --- E6
    E6 --- M6
```
Sources: `[dashboard/src/components/shared/AstrBotConfig.vue:185-193]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-6]`, `[dashboard/src/components/shared/AstrBotConfig.vue:212-227]`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:192-198]`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:33-35]()`

Title: "User Intent to Configuration Pipeline Mapping"
```mermaid
graph LR
    subgraph "User_Intent_Space"
        UI1["Search_Config_Item"]
        UI2["Save_Configuration"]
        UI3["Raw_JSON_Editing"]
        UI4["Embedding_Dimension_Detection"]
    end

    subgraph "Frontend_Entities"
        FE1["configSearchKeyword"]
        FE2["updateConfig"]
        FE3["VueMonacoEditor"]
        FE4["getEmbeddingDimensions"]
    end

    subgraph "Backend_API_Space"
        BE1["ConfigRoutingService"]
        BE2["ConfigProfileService"]
        BE3["providerApi_embeddingDimension"]
    end

    UI1 --- FE1
    UI2 --- FE2
    FE2 --- BE2
    UI3 --- FE3
    FE3 --- BE1
    UI4 --- FE4
    FE4 --- BE3
```
Sources: `[dashboard/src/views/ConfigPage.vue:27-54]()`, `[dashboard/src/views/ConfigPage.vue:80-86]`, `[dashboard/src/views/ConfigPage.vue:140-142]`, `[dashboard/src/components/shared/AstrBotConfig.vue:116-140]()`

---

## The AstrBotConfig Components

The dashboard utilizes two primary versions of the configuration renderer: `AstrBotConfig.vue` (Standard) and `AstrBotConfigV4.vue` (Enhanced for v4.x with Search support).

### Recursive Rendering
Both components support nested configuration objects. If a metadata item is of type `object`, the component renders itself recursively to handle sub-properties `[dashboard/src/components/shared/AstrBotConfig.vue:212-227]()`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:270-281]()`.

### Conditional Visibility
The `shouldShowItem` function evaluates the `condition` field in the metadata. It uses `getValueBySelector` to retrieve the current value of a dependency field and compares it against the expected value `[dashboard/src/components/shared/AstrBotConfig.vue:151-162]()`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:153-161]()`.

Sources: `[dashboard/src/components/shared/AstrBotConfig.vue:151-162]()`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:153-175]()`

---

## ConfigItemRenderer and Specialized Inputs

`ConfigItemRenderer.vue` acts as the dispatcher for individual configuration fields. It maps the `type` or `_special` metadata attributes to specific UI components.

### Field Mapping Table

| Metadata Type / Special | UI Component | Description |
| :--- | :--- | :--- |
| `_special: select_provider` | `ProviderSelector` | Selects from chat completion providers `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-6]()`. |
| `_special: select_provider_stt` | `ProviderSelector` | Selects from speech-to-text providers `[dashboard/src/components/shared/ConfigItemRenderer.vue:7-9]()`. |
| `_special: select_provider_tts` | `ProviderSelector` | Selects from text-to-speech providers `[dashboard/src/components/shared/ConfigItemRenderer.vue:10-12]()`. |
| `_special: select_providers` | `ProviderSelector` | Selects multiple chat completion providers `[dashboard/src/components/shared/ConfigItemRenderer.vue:13-20]()`. |
| `_special: select_persona` | `PersonaSelector` | Selects an AI persona `[dashboard/src/components/shared/ConfigItemRenderer.vue:25-27]()`. |
| `_special: select_knowledgebase` | `KnowledgeBaseSelector` | Selects RAG knowledge bases `[dashboard/src/components/shared/ConfigItemRenderer.vue:31-33]()`. |
| `type: list` | `v-autocomplete` | Manages a list of strings via chips `[dashboard/src/components/shared/ConfigItemRenderer.vue:90-104]()`. |
| `type: object` (nested) | `AstrBotConfig` | Recursive rendering of sub-objects `[dashboard/src/components/shared/AstrBotConfig.vue:212-227]()`. |
| `type: template_list` | `TemplateListEditor` | Manages items based on predefined templates `[dashboard/src/components/shared/AstrBotConfig.vue:6]()`. |
| `type: bool` | `v-switch` | Standard toggle switch `[dashboard/src/components/shared/ConfigItemRenderer.vue:192-198]()`. |
| `_special: get_embedding_dim` | `v-text-field` + Auto Detect | Numeric input with backend detection `[dashboard/src/components/shared/ConfigItemRenderer.vue:47-69]()`. |
| `_special: dashboard_totp_manager` | `DashboardTotpManager` | Handles TOTP security configuration `[dashboard/src/components/shared/ConfigItemRenderer.vue:40-46]()`. |

Sources: `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-77]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:192-201]()`

---

## Internationalization (i18n) and Documentation

The dynamic UI relies on the `useModuleI18n` and `useConfigTextResolver` composables for localizing configuration elements. Localization files like `config-metadata.json` provide the `description` and `hint` strings for every system key `[dashboard/src/components/shared/AstrBotConfig.vue:48-53]()`, `[dashboard/src/components/shared/AstrBotConfigV4.vue:44-46]()`.

- **Markdown Support**: `AstrBotConfigV4.vue` uses `markdown-it` to render hints, allowing for rich formatting and links within configuration tooltips `[dashboard/src/components/shared/AstrBotConfigV4.vue:48-57]()`.
- **Label Translation**: The `getTranslatedLabels` function handles complex label mappings defined as either direct arrays or i18n keys in the metadata `[dashboard/src/components/shared/AstrBotConfigV4.vue:60-78]()`.

Sources: `[dashboard/src/components/shared/AstrBotConfigV4.vue:48-78]()`, `[dashboard/src/components/shared/AstrBotConfig.vue:48-53]()`

---

## Specialized Selectors Detail

### List Management and Batch Import
`ListConfigItem.vue` provides a robust interface for managing array-type configurations:
- **Single Item Mode**: Automatically switches to a simple text field if only one item is present `[dashboard/src/components/shared/ListConfigItem.vue:3-15]`.
- **Batch Import**: Allows users to paste multiple items (one per line) via a `v-dialog` containing a `v-textarea` `[dashboard/src/components/shared/ListConfigItem.vue:143-174]()`.
- **Secret Handling**: Supports hiding sensitive values (like API keys) using a toggleable password mask `[dashboard/src/components/shared/ListConfigItem.vue:6-9]()`.

### Persona and Knowledge Base Selection
Specialized selectors provide richer interfaces than standard dropdowns:
- **KnowledgeBaseSelector**: Fetches a list of knowledge bases and allows selection with document/chunk counts `[dashboard/src/components/shared/ConfigItemRenderer.vue:31-33]()`.
- **PersonaSelector**: Integrates a folder-based tree view for organizing and selecting AI personalities `[dashboard/src/components/shared/ConfigItemRenderer.vue:25-27]()`.

### Provider Selection and Management
The `ProviderSelector` manages the association between configuration keys and LLM instances:
- **Filtering**: Can filter providers by `providerType` (e.g., `chat_completion`, `speech_to_text`, `text_to_speech`) `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-12]()`.
- **Embedding Dimension Detection**: For vector-related configurations, `AstrBotConfig.vue` triggers `providerApi.embeddingDimension` to automatically detect and fill embedding dimensions `[dashboard/src/components/shared/AstrBotConfig.vue:116-140]()`.

Sources: `[dashboard/src/components/shared/ListConfigItem.vue:3-174]()`, `[dashboard/src/components/shared/ConfigItemRenderer.vue:4-33]`, `[dashboard/src/components/shared/AstrBotConfig.vue:116-140]()`

---

# Page: System Management Features

# System Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/backup/__init__.py](astrbot/core/backup/__init__.py)
- [astrbot/core/backup/constants.py](astrbot/core/backup/constants.py)
- [astrbot/core/backup/exporter.py](astrbot/core/backup/exporter.py)
- [astrbot/core/backup/importer.py](astrbot/core/backup/importer.py)
- [astrbot/core/desktop_runtime.py](astrbot/core/desktop_runtime.py)
- [astrbot/core/event_bus.py](astrbot/core/event_bus.py)
- [astrbot/core/initial_loader.py](astrbot/core/initial_loader.py)
- [astrbot/core/log.py](astrbot/core/log.py)
- [astrbot/core/star/star_tools.py](astrbot/core/star/star_tools.py)
- [astrbot/core/utils/astrbot_path.py](astrbot/core/utils/astrbot_path.py)
- [astrbot/core/utils/runtime_env.py](astrbot/core/utils/runtime_env.py)
- [astrbot/dashboard/api/app.py](astrbot/dashboard/api/app.py)
- [astrbot/dashboard/api/auth.py](astrbot/dashboard/api/auth.py)
- [astrbot/dashboard/api/updates.py](astrbot/dashboard/api/updates.py)
- [astrbot/dashboard/services/auth_service.py](astrbot/dashboard/services/auth_service.py)
- [astrbot/dashboard/services/stat_service.py](astrbot/dashboard/services/stat_service.py)
- [astrbot/dashboard/services/update_service.py](astrbot/dashboard/services/update_service.py)
- [dashboard/src/components/shared/BackupDialog.vue](dashboard/src/components/shared/BackupDialog.vue)
- [dashboard/src/components/shared/ChangelogDialog.vue](dashboard/src/components/shared/ChangelogDialog.vue)
- [dashboard/src/components/shared/ConsoleDisplayer.vue](dashboard/src/components/shared/ConsoleDisplayer.vue)
- [dashboard/src/components/shared/PersonaCapabilityList.vue](dashboard/src/components/shared/PersonaCapabilityList.vue)
- [dashboard/src/i18n/locales/en-US/features/console.json](dashboard/src/i18n/locales/en-US/features/console.json)
- [dashboard/src/i18n/locales/en-US/features/settings.json](dashboard/src/i18n/locales/en-US/features/settings.json)
- [dashboard/src/i18n/locales/en-US/features/welcome.json](dashboard/src/i18n/locales/en-US/features/welcome.json)
- [dashboard/src/i18n/locales/ru-RU/features/console.json](dashboard/src/i18n/locales/ru-RU/features/console.json)
- [dashboard/src/i18n/locales/ru-RU/features/settings.json](dashboard/src/i18n/locales/ru-RU/features/settings.json)
- [dashboard/src/i18n/locales/ru-RU/features/trace.json](dashboard/src/i18n/locales/ru-RU/features/trace.json)
- [dashboard/src/i18n/locales/zh-CN/features/console.json](dashboard/src/i18n/locales/zh-CN/features/console.json)
- [dashboard/src/i18n/locales/zh-CN/features/settings.json](dashboard/src/i18n/locales/zh-CN/features/settings.json)
- [dashboard/src/i18n/locales/zh-CN/features/welcome.json](dashboard/src/i18n/locales/zh-CN/features/welcome.json)
- [dashboard/src/stores/common.js](dashboard/src/stores/common.js)
- [dashboard/src/views/ConsolePage.vue](dashboard/src/views/ConsolePage.vue)
- [dashboard/src/views/Settings.vue](dashboard/src/views/Settings.vue)
- [dashboard/src/views/WelcomePage.vue](dashboard/src/views/WelcomePage.vue)
- [tests/test_backup.py](tests/test_backup.py)
- [tests/test_desktop_runtime.py](tests/test_desktop_runtime.py)
- [tests/test_runtime_env.py](tests/test_runtime_env.py)
- [tests/unit/test_stat_service.py](tests/unit/test_stat_service.py)

</details>



## Purpose and Scope

This document describes the system-level management features exposed through the AstrBot dashboard and core lifecycle. These features enable administrators to update the application, manage accounts, perform backups, manage scheduled tasks (cron jobs), monitor system health, handle diagnostics, configure per-plugin log levels, and track system time.

Key components covered include:
- **Update System**: Core, dashboard, and dependency lifecycle management via `AstrBotUpdater`, `UpdateService`, and dynamic package installations (`updatesApi.installPip`) [dashboard/src/views/ConsolePage.vue:32-50]().
- **Account Management**: Security-focused credential management, TOTP (2FA), and desktop session handling via `AuthService` and `StatService` [astrbot/dashboard/services/auth_service.py:149-172](), [astrbot/dashboard/services/stat_service.py:79-100]().
- **Backup & Restore**: Data persistence, migration utilities, and system state exports using `AstrBotExporter` and `AstrBotImporter`.
- **Cron Jobs**: Scheduled task execution for proactive messaging and agentic scheduling using `CronJobManager` and `CronJobPage.vue` [dashboard/src/views/Settings.vue:70-79]().
- **System Control**: Restart functionality, process lifecycle management, and storage maintenance via `StatService` [astrbot/dashboard/services/stat_service.py:51-72]().
- **Diagnostics & Logging**: Real-time console monitoring via `ConsoleDisplayer.vue`, `LogBroker`, `LogManager`, and per-plugin logging overrides [astrbot/core/log.py:25-55](), [dashboard/src/components/shared/ConsoleDisplayer.vue:1-224]().
- **Time Management**: Effective AstrBot time display with cron job timezone inheritance [dashboard/src/views/Settings.vue:70-79]().

Sources: [dashboard/src/views/ConsolePage.vue:32-50](), [astrbot/dashboard/services/auth_service.py:149-172](), [astrbot/dashboard/services/stat_service.py:51-100](), [astrbot/core/log.py:25-55](), [dashboard/src/components/shared/ConsoleDisplayer.vue:1-224](), [dashboard/src/views/Settings.vue:70-79]()

---

## Update System Architecture

The update system is built on a tiered inheritance model, allowing for generic repository updates (plugins) and specialized application updates (core/dashboard).

### Class Hierarchy and Data Flow

The `RepoZipUpdator` provides the foundational logic for fetching GitHub release metadata and handling ZIP archives. `AstrBotUpdater` extends this to handle core-specific logic like process rebooting and environment cleanup. The `UpdateService` acts as the bridge between the FastAPI dashboard and the core updator logic.

**Update System Entity Association**

```mermaid
classDiagram
    class RepoZipUpdator {
        "File: astrbot/core/zip_updator.py"
        +fetch_release_info(url: str)
        +download_file(url: str, path: str)
        +unzip_file(zip_path: str, target_dir: str)
        +resolve_github_source_branch(repo_url: str)
    }
    class AstrBotUpdater {
        "File: astrbot/core/updater.py"
        +ASTRBOT_RELEASE_API: str
        +check_update()
        +update(latest: bool, version: str)
        +_reboot(delay: int)
        +terminate_child_processes()
    }
    class UpdateService {
        "File: astrbot/dashboard/services/update_service.py"
        +update_project(data: object)
        +check_update(update_type: str)
        +_run_update_project()
        +get_update_progress(id: str)
    }
    UpdateService --> AstrBotUpdater : "uses"
```

Sources: [astrbot/dashboard/services/update_service.py:43-61](), [astrbot/core/updater.py:18-18]()

### Update Execution Flow

The update process involves downloading source archives, extracting them to the application root, and optionally updating dependencies.

*   **Version Mismatch Detection**: The dashboard monitors version alignment between the Core and the Frontend. `UpdateService.check_update` compares `dashboard_version` with the core `VERSION` [astrbot/dashboard/services/update_service.py:74-98]().
*   **Progress Tracking**: `UpdateService` uses an `update_progress` dictionary to track stages like `downloading`, `extracting`, and `restarting` [astrbot/dashboard/services/update_service.py:60-60](), [astrbot/dashboard/services/update_service.py:175-182]().
*   **Desktop Restrictions**: Updates and restarts are restricted if the backend is managed by the AstrBot Desktop application to prevent process orphans [astrbot/dashboard/services/update_service.py:121-125](), [astrbot/dashboard/services/stat_service.py:68-69]().
*   **Console Pip Integration**: The console interface permits runtime package installation through `updatesApi.installPip` [dashboard/src/views/ConsolePage.vue:32-50]().

Sources: [astrbot/dashboard/services/update_service.py:120-156](), [astrbot/dashboard/services/update_service.py:74-98](), [astrbot/dashboard/services/stat_service.py:68-69](), [dashboard/src/views/ConsolePage.vue:32-50]()

---

## Account and Security Management

AstrBot implements a JWT-based authentication system managed by `AuthService`, with specific protections for default credentials.

### Authentication and Security Features

*   **Desktop Session Auth**: v4.27.3 introduced passwordless sessions for AstrBot Desktop. `AuthService.desktop_session` verifies a loopback client host and a secret to issue a JWT without requiring a manual login [astrbot/dashboard/services/auth_service.py:149-172]().
*   **Two-Factor Authentication (TOTP)**: `AuthService.totp_setup` manages the lifecycle of 2FA, including secret rotation, verification, and recovery code generation [astrbot/dashboard/services/auth_service.py:174-212]().
*   **API Scopes**: Access is controlled via granular scopes like `chat:admin` (allowing administrator identity impersonation) and `config:edit_admin` [astrbot/dashboard/services/auth_service.py:55-76]().
*   **Default Credential Detection**: `StatService.is_default_cred` checks if the user is still using the default "astrbot" username and password, triggering a security hint in the UI [astrbot/dashboard/services/stat_service.py:79-100]().

Sources: [astrbot/dashboard/services/auth_service.py:55-76](), [astrbot/dashboard/services/auth_service.py:149-172](), [astrbot/dashboard/services/stat_service.py:79-100]()

---

## Backup and Restore System

AstrBot provides a comprehensive backup and restore mechanism to ensure data portability and safety. The system is split into `AstrBotExporter` for creating archives and `AstrBotImporter` for restoring them.

### Data Coverage
The backup covers both structured data and binary assets:
*   **Main Database**: `PlatformStat`, `ConversationV2`, `Persona`, `PlatformSession`, `Attachment`, etc. [astrbot/core/backup/constants.py:43-57]()
*   **Knowledge Base**: `KnowledgeBase`, `KBDocument`, and `KBMedia` metadata [astrbot/core/backup/constants.py:60-64]().
*   **Directories**: Plugins, plugin data, config, T2I templates, WebChat data, and skills [astrbot/core/backup/constants.py:75-83]().

### Backup Logic and Flow

**Backup Logic to Code Entity Association**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        B1[""Create a full system backup""]
        B2[""Restore data from ZIP""]
    end

    subgraph "CodeEntitySpace"
        BS["BackupService"] -->|orchestrates| AE["AstrBotExporter"]
        BS -->|orchestrates| AI["AstrBotImporter"]
        AE -->|dumps| MD["MAIN_DB_MODELS"]
        AE -->|archives| BD["get_backup_directories()"]
        AI -->|validates| PC["ImportPreCheckResult"]
        AI -->|clears| DB["BaseDatabase"]
    end

    B1 -.-> BS
    B2 -.-> BS
```

Sources: [astrbot/core/backup/constants.py:42-87]()

### Safety and Validation
*   **Checksum Verification**: The exporter adds SHA256 checksums to the manifest for every file included in the ZIP [tests/test_backup.py:166-174]().
*   **Version Compatibility**: `AstrBotImporter` checks the major and minor versions of the backup against the current application. Major version mismatches (e.g., 3.x to 4.x) are rejected, while minor differences trigger warnings [astrbot/core/backup/importer.py:42-60](), [dashboard/src/i18n/locales/en-US/features/settings.json:212-222]().

Sources: [astrbot/core/backup/importer.py:42-60](), [tests/test_backup.py:166-174](), [dashboard/src/i18n/locales/en-US/features/settings.json:212-222]()

---

## Cron Job System

AstrBot includes a cron job system for scheduling tasks, accessible via the dashboard.

### Cron Job Management
The cron job interface provides the UI for managing scheduled tasks, search filters, and unified message origin (UMO) selection.
*   **Navigation**: The cron job page is accessible via the `/cron` route.
*   **Sidebar Integration**: It is listed under "More Features" in the sidebar.
*   **Internationalization**: The title is managed via localized strings in navigation and feature files [dashboard/src/i18n/locales/en-US/features/settings.json:1-100]()

Sources: [dashboard/src/i18n/locales/en-US/features/settings.json:1-100]()

---

## Logging and Diagnostics

### Log Management Architecture
AstrBot uses a unified logging system that forwards standard Python `logging` output to `loguru`, which then distributes it to the console, files, and the WebUI.

*   **Log Broker**: `LogBroker` caches the last 500 log entries in a `deque` and manages SSE subscribers for real-time streaming to the dashboard [astrbot/core/log.py:146-168]().
*   **Per-Plugin Controls**: `LogManager` supports per-plugin log level overrides using the `PLUGIN_LOGGER_PREFIX` (`astrbot.plugin.`) [astrbot/core/log.py:25-29](), [astrbot/core/log.py:197-198]().
*   **WebUI Rendering**: The `ConsoleDisplayer.vue` component connects to the `/api/v1/log/live` SSE endpoint using an `EventSourcePolyfill`. It maps ANSI color codes for terminal-like rendering and handles automatic exponential backoff retries [dashboard/src/components/shared/ConsoleDisplayer.vue:56-65](), [dashboard/src/components/shared/ConsoleDisplayer.vue:153-224]().

Sources: [astrbot/core/log.py:25-168](), [dashboard/src/components/shared/ConsoleDisplayer.vue:56-224]()

### Diagnostics and Telemetry Entity Association

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        D1[""Stream live application logs""]
        D2[""Clean temporary storage & cache""]
    end

    subgraph "CodeEntitySpace"
        LB["LogBroker"] -->|broadcasts| SSE["/api/v1/log/live"]
        CD["ConsoleDisplayer.vue"] -->|consumes| SSE
        SC["StorageCleaner"] -->|evaluates| SS["StatService.get_storage_status()"]
        SC -->|purges| TDIR["tempStorage"]
    end

    D1 -.-> LB
    D2 -.-> SC
```

Sources: [astrbot/core/log.py:146-168](), [astrbot/dashboard/services/stat_service.py:194-208](), [dashboard/src/components/shared/ConsoleDisplayer.vue:153-224]()

---

## Persona Import/Export

The persona system allows users to define custom AI personalities. These personas can be imported and exported for sharing and migration.
*   **UI**: Personas are managed via dedicated views within the dashboard.
*   **Sidebar**: The "Persona" entry is directly available in the main sidebar navigation.
*   **Internationalization**: Labeled consistently across locales [dashboard/src/i18n/locales/en-US/features/settings.json:1-50]().

Sources: [dashboard/src/i18n/locales/en-US/features/settings.json:1-50]()

---

## Per-Plugin Log Levels

AstrBot allows granular control over logging verbosity for individual plugins.
*   **Prefix**: Plugin loggers are identified by the `PLUGIN_LOGGER_PREFIX` (`astrbot.plugin.`) [astrbot/core/log.py:25-26]().
*   **Levels**: Supported per-plugin log levels are defined in `PLUGIN_LOG_LEVELS` ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL") [astrbot/core/log.py:28-29]().
*   **Filtering**: The `ConsoleDisplayer.vue` interface provides dynamic toggles for filtering these levels in real time [dashboard/src/components/shared/ConsoleDisplayer.vue:14-33]().

Sources: [astrbot/core/log.py:25-29](), [dashboard/src/components/shared/ConsoleDisplayer.vue:14-33]()

---

## System Control and Maintenance

### Restart Logic
Restarting replaces the current process to ensure all modules are reloaded.
1.  **Trigger**: Triggered via `StatService.restart_core()` [astrbot/dashboard/services/stat_service.py:63-71]().
2.  **Implementation**: `AstrBotCoreLifecycle.restart` signals the core to shutdown and re-exec [astrbot/dashboard/services/stat_service.py:71-71]().

### Storage Management
The `StorageCleaner` class handles disk space maintenance.
*   **Status Monitoring**: `get_storage_status` provides a breakdown of disk usage by category (logs, temp, etc.) [astrbot/dashboard/services/stat_service.py:194-202]().
*   **Cleanup**: `cleanup_storage` targets specific directories for purging [astrbot/dashboard/services/stat_service.py:203-208]().

### Time and Timezone
The dashboard displays the "Effective AstrBot Time" in the settings page.
*   **Preview**: `timezoneTimePreview` shows the local time based on the bot's configured timezone [dashboard/src/views/Settings.vue:70-79]().
*   **Cron Job Inheritance**: Scheduled tasks inherit this timezone to ensure predictable execution.

Sources: [astrbot/dashboard/services/stat_service.py:63-208](), [dashboard/src/views/Settings.vue:70-79]()

---

# Page: Internationalization and Theming

# Internationalization and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/dashboard/plugin_page_bridge.js](astrbot/dashboard/plugin_page_bridge.js)
- [dashboard/pnpm-workspace.yaml](dashboard/pnpm-workspace.yaml)
- [dashboard/src/App.vue](dashboard/src/App.vue)
- [dashboard/src/components/shared/DesktopUpdateProgress.vue](dashboard/src/components/shared/DesktopUpdateProgress.vue)
- [dashboard/src/config.ts](dashboard/src/config.ts)
- [dashboard/src/i18n/composables.ts](dashboard/src/i18n/composables.ts)
- [dashboard/src/i18n/loader.ts](dashboard/src/i18n/loader.ts)
- [dashboard/src/i18n/locales/en-US/core/header.json](dashboard/src/i18n/locales/en-US/core/header.json)
- [dashboard/src/i18n/locales/en-US/core/navigation.json](dashboard/src/i18n/locales/en-US/core/navigation.json)
- [dashboard/src/i18n/locales/en-US/features/stats.json](dashboard/src/i18n/locales/en-US/features/stats.json)
- [dashboard/src/i18n/locales/ja-JP/core/header.json](dashboard/src/i18n/locales/ja-JP/core/header.json)
- [dashboard/src/i18n/locales/ru-RU/core/header.json](dashboard/src/i18n/locales/ru-RU/core/header.json)
- [dashboard/src/i18n/locales/ru-RU/core/navigation.json](dashboard/src/i18n/locales/ru-RU/core/navigation.json)
- [dashboard/src/i18n/locales/ru-RU/features/stats.json](dashboard/src/i18n/locales/ru-RU/features/stats.json)
- [dashboard/src/i18n/locales/zh-CN/core/header.json](dashboard/src/i18n/locales/zh-CN/core/header.json)
- [dashboard/src/i18n/locales/zh-CN/core/navigation.json](dashboard/src/i18n/locales/zh-CN/core/navigation.json)
- [dashboard/src/i18n/locales/zh-CN/features/stats.json](dashboard/src/i18n/locales/zh-CN/features/stats.json)
- [dashboard/src/i18n/translations.ts](dashboard/src/i18n/translations.ts)
- [dashboard/src/i18n/types.ts](dashboard/src/i18n/types.ts)
- [dashboard/src/i18n/validator.ts](dashboard/src/i18n/validator.ts)
- [dashboard/src/layouts/full/FullLayout.vue](dashboard/src/layouts/full/FullLayout.vue)
- [dashboard/src/layouts/full/vertical-header/VerticalHeader.vue](dashboard/src/layouts/full/vertical-header/VerticalHeader.vue)
- [dashboard/src/layouts/full/vertical-sidebar/NavItem.vue](dashboard/src/layouts/full/vertical-sidebar/NavItem.vue)
- [dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue](dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue)
- [dashboard/src/layouts/full/vertical-sidebar/sidebarItem.ts](dashboard/src/layouts/full/vertical-sidebar/sidebarItem.ts)
- [dashboard/src/plugins/vuetify.ts](dashboard/src/plugins/vuetify.ts)
- [dashboard/src/router/MainRoutes.ts](dashboard/src/router/MainRoutes.ts)
- [dashboard/src/scss/components/_VButtons.scss](dashboard/src/scss/components/_VButtons.scss)
- [dashboard/src/scss/components/_VCard.scss](dashboard/src/scss/components/_VCard.scss)
- [dashboard/src/scss/components/_VField.scss](dashboard/src/scss/components/_VField.scss)
- [dashboard/src/scss/components/_VShadow.scss](dashboard/src/scss/components/_VShadow.scss)
- [dashboard/src/scss/components/_VTabs.scss](dashboard/src/scss/components/_VTabs.scss)
- [dashboard/src/scss/layout/_container.scss](dashboard/src/scss/layout/_container.scss)
- [dashboard/src/scss/layout/_sidebar.scss](dashboard/src/scss/layout/_sidebar.scss)
- [dashboard/src/scss/style.scss](dashboard/src/scss/style.scss)
- [dashboard/src/stores/customizer.ts](dashboard/src/stores/customizer.ts)
- [dashboard/src/types/desktop-bridge.d.ts](dashboard/src/types/desktop-bridge.d.ts)
- [dashboard/src/utils/sidebarCustomization.js](dashboard/src/utils/sidebarCustomization.js)
- [dashboard/src/views/PluginPagePage.vue](dashboard/src/views/PluginPagePage.vue)
- [dashboard/src/views/authentication/authForms/stages/AuthStageAccount.vue](dashboard/src/views/authentication/authForms/stages/AuthStageAccount.vue)
- [dashboard/src/views/conversation/ConversationWorkspacePage.vue](dashboard/src/views/conversation/ConversationWorkspacePage.vue)
- [dashboard/src/views/stats/StatsPage.vue](dashboard/src/views/stats/StatsPage.vue)
- [docs/en/dev/star/guides/plugin-pages.md](docs/en/dev/star/guides/plugin-pages.md)
- [docs/zh/dev/star/guides/plugin-pages.md](docs/zh/dev/star/guides/plugin-pages.md)

</details>



This page documents AstrBot's internationalization (i18n) and theming systems. These systems manage multi-language support, light/dark/system mode transitions, and UI consistency across the dashboard and plugin interfaces.

---

## Purpose and Scope

The internationalization and theming architecture provides localized text rendering, responsive layouts, dynamic styling, and runtime theme adaptation across the AstrBot Vue.js frontend dashboard. This subsystem interacts closely with state management stores `[dashboard/src/stores/customizer.ts:7-61]()` and dynamic locale loaders `[dashboard/src/i18n/loader.ts:17-233]`.

**Sources:**
- `[dashboard/src/stores/customizer.ts:7-61]()`
- `[dashboard/src/i18n/loader.ts:17-233]()`

---

## Internationalization (i18n) Architecture

AstrBot uses a modular i18n system designed to scale with features and plugins. It supports dynamic loading of translation files to minimize initial bundle size and allow for hot-reloading of language settings.

### Dynamic I18n Loader
The `I18nLoader` class `[dashboard/src/i18n/loader.ts:17-17]()` manages the lifecycle of translation modules. It categorizes translations into `core`, `features`, and `messages` `[dashboard/src/i18n/loader.ts:28-68]()`.

- **Registration**: All modules are registered in `registerModules()` with their logical name and file path, such as `core/navigation` `[dashboard/src/i18n/loader.ts:34-34]()` or `features/chat` `[dashboard/src/i18n/loader.ts:39-39]()`.
- **Loading Mechanism**: The loader attempts a dynamic `import()` using Vite's ignore syntax to load JSON files from the local filesystem `[dashboard/src/i18n/loader.ts:97-99]()`. If this fails, it falls back to a standard `fetch` request `[dashboard/src/i18n/loader.ts:113-131]()`.
- **Merging Strategy**: The `mergeModules` function handles potential path conflicts and builds a nested object structure by splitting module names into object keys `[dashboard/src/i18n/loader.ts:206-233]()`.

### Translation Composables and Logic
The system uses Vue 3 composables to provide reactive translation capabilities throughout the dashboard.

- **useI18n**: The core composable providing the `t` function for key-based translation lookups `[dashboard/src/i18n/composables.ts:48-82]()`. It supports parameter interpolation using `{key}` syntax `[dashboard/src/i18n/composables.ts:75-79]()`.
- **useLanguageSwitcher**: Manages language selection logic `[dashboard/src/i18n/composables.ts:156-180]()`.
- **Initialization**: Retrieves user preference from `localStorage` under `astrbot-locale` `[dashboard/src/i18n/composables.ts:221-229]()`.

### Natural Language to Code Entity Space: I18n Data Flow

```mermaid
graph TD
    subgraph "LocaleData[Natural Language Space]"
        ZH["locales/zh-CN/core/header.json"]
        EN["locales/en-US/core/header.json"]
    end

    subgraph "I18nCore[Code Entity Space]"
        Loader["I18nLoader (dashboard/src/i18n/loader.ts)"]
        Composables["useI18n (dashboard/src/i18n/composables.ts)"]
        TransRef["translations (Ref)"]
    end

    subgraph "UIConsumption"
        App["FullLayout.vue"]
        TFunc["t('core.header.buttons.theme.light')"]
        LangSwitcher["useLanguageSwitcher"]
    end

    ZH --> Loader
    EN --> Loader
    Loader --> Composables
    Composables --> TransRef
    TransRef --> TFunc
    LangSwitcher -->|setLocale| TransRef
    TFunc --> App
```

**Sources:**
- `[dashboard/src/i18n/loader.ts:17-233]()`
- `[dashboard/src/i18n/composables.ts:48-229]()`
- `[dashboard/src/i18n/locales/en-US/core/header.json:1-135]()`
- `[dashboard/src/i18n/locales/zh-CN/core/header.json:1-135]()`

---

## Theming and Visual Management

The dashboard uses Vuetify 3 for component styling, defined via specific theme objects and controlled by `useCustomizerStore`.

### Theme Mode Management
The dashboard supports light, dark, and system modes managed by `useCustomizerStore` `[dashboard/src/stores/customizer.ts:7-18]()`.

- **Theme State**: The `themeMode` state accepts `light`, `dark`, or `system` values `[dashboard/src/stores/customizer.ts:14-14]()`.
- **Actions**: `SET_UI_THEME` and `SET_THEME_MODE` mutate active themes and update `localStorage` keys `uiTheme` and `themeMode` `[dashboard/src/stores/customizer.ts:35-49]()`.

### Natural Language to Code Entity Space: Theme Application

```mermaid
graph TD
    subgraph "ThemeLogic[Code Entity Space]"
        Store["useCustomizerStore (dashboard/src/stores/customizer.ts)"]
        Vuetify["createVuetify (dashboard/src/plugins/vuetify.ts)"]
    end

    subgraph "VisualAssets"
        DarkTheme["PurpleThemeDark"]
        LightTheme["PurpleTheme"]
    end

    subgraph "VisualState"
        IsDark["isDark (Getter)"]
        ThemeMode["themeMode (State)"]
    end

    Store -->|SET_THEME_MODE| ThemeMode
    ThemeMode --> IsDark
    DarkTheme --> Vuetify
    LightTheme --> Vuetify
    Vuetify --> IsDark
```

**Sources:**
- `[dashboard/src/stores/customizer.ts:7-61]()`
- `[dashboard/src/plugins/vuetify.ts:1-36]()`

---

## View Mode and Sidebar Management

The dashboard supports flexible view modes, including a collapsible sidebar and specialized component defaults handled through layout components.

- **Sidebar States**: `useCustomizerStore` tracks `Sidebar_drawer`, `mini_sidebar`, and chat-specific sidebar flags `[dashboard/src/stores/customizer.ts:9-17]()`.
- **Sidebar Resizing**: `VerticalSidebar.vue` `[dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue:154-188]()` implements a resizable sidebar via `startSidebarResize` `[dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue:118-149]()`. It disables pointer events on iframes during drag operations to avoid layout interference `[dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue:123-124]()`.
- **Sidebar Items**: `sidebarItem.ts` defines navigation hierarchy using translation keys `[dashboard/src/layouts/full/vertical-sidebar/sidebarItem.ts:1-92]()`.
- **Header Dynamics**: `VerticalHeader.vue` dynamically adjusts styles based on route context and sidebar collapse states `[dashboard/src/layouts/full/vertical-header/VerticalHeader.vue:132-143]()`.

**Sources:**
- `[dashboard/src/layouts/full/vertical-sidebar/VerticalSidebar.vue:1-218]()`
- `[dashboard/src/layouts/full/vertical-sidebar/sidebarItem.ts:1-92]()`
- `[dashboard/src/layouts/full/vertical-header/VerticalHeader.vue:1-150]()`
- `[dashboard/src/layouts/full/FullLayout.vue:1-174]()`

---

# Page: Data Persistence and Storage

# Data Persistence and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)

</details>



## Purpose and Scope

This document describes the data persistence mechanisms in AstrBot, covering the structured database layer, file-based configuration, and specialized media management. AstrBot uses a multi-layered storage approach: **SQLModel (SQLAlchemy)** for structured relational data, a hierarchical **File System** for configuration and media, and specialized session managers for state synchronization. Relational data is primarily stored in SQLite, while complex objects like message chains, tool schemas, and persona instructions are handled via JSON-typed columns within the relational schema.

For specific details on schema and implementation, see the child pages:
- [Database Architecture](#9.1) — Explain SQLite setup, tables, and the database helper abstraction
- [File Storage and Directory Structure](#9.2) — Cover data paths, plugin storage, attachments, and temporary files
- [Conversation and Message History](#9.3) — Detail platform_session, platform_message_history, conversation management, and persistent group message history with LLM search tool
- [Attachment and Media Storage](#9.4) — Explain the attachments table, file uploads, and retrieval mechanisms

---

## Database Architecture

AstrBot utilizes **SQLite** as its primary relational engine, abstracted through **SQLModel** and **SQLAlchemy**. The system implements an asynchronous database helper `SQLiteDatabase` that manages connection pooling with a 30s busy timeout to ride out brief write bursts from concurrent operations [astrbot/core/db/sqlite.py:50-64](). The `BaseDatabase` abstract class provides the foundation for session management using `async_sessionmaker` [astrbot/core/db/__init__.py:34-57]().

### Code-to-Entity Mapping

The following diagram bridges high-level storage concepts to the specific Python classes and database tables defined in the codebase.

Title: "Database Code-to-Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DB["DatabaseEngine"]
        PO["DataModelsPO"]
        Stats["UsageStatistics"]
        Conv["ChatHistory"]
        Cron["ScheduledTasks"]
        Pers["AIPersonas"]
        Prefs["SharedPreferences"]
    end

    subgraph "CodeEntitySpace"
        SQLite["SQLiteDatabase"]
        BaseDB["BaseDatabase"]
        SQLM["SQLModelMetadata"]
        SP["SharedPreferences"]
        
        P_Stat["PlatformStat"]
        Pr_Stat["ProviderStat"]
        C_V2["ConversationV2"]
        P_Hist["PlatformMessageHistory"]
        Cron_T["CronJob"]
        Pers_T["Persona"]
        Proj_T["ChatUIProject"]
        Pref_T["Preference"]
    end

    DB --- SQLite
    SQLite --|> BaseDB
    PO --- SQLM
    SQLM --> P_Stat
    SQLM --> Pr_Stat
    SQLM --> C_V2
    SQLM --> P_Hist
    SQLM --> Cron_T
    SQLM --> Pers_T
    SQLM --> Proj_T
    SQLM --> Pref_T
    
    Stats --- P_Stat
    Stats --- Pr_Stat
    Conv --- C_V2
    Conv --- P_Hist
    Cron --- Cron_T
    Pers --- Pers_T
    Prefs --- SP
    SP --- Pref_T
```
Sources: [astrbot/core/db/sqlite.py:50-65](), [astrbot/core/db/po.py:19-303](), [astrbot/core/db/__init__.py:34-57]()

### Core Database Operations
The `SQLiteDatabase` class provides methods for managing platform statistics, conversation metadata, and message history. It includes forward-compatibility logic in `initialize()` to ensure legacy tables like `personas` are updated with `folder_id`, `sort_order`, and `skills` columns during startup [astrbot/core/db/sqlite.py:57-137](). It also ensures `platform_message_history` contains `llm_checkpoint_id` for conversation tracking [astrbot/core/db/sqlite.py:140-165]().

For details, see [Database Architecture](#9.1).

Sources: [astrbot/core/db/sqlite.py:57-165](), [astrbot/core/db/po.py:67-179]()

---

## File Storage and Directory Structure

AstrBot maintains a centralized data directory to store non-relational assets. The directory structure is managed to separate configuration, plugins, and temporary assets. The `SharedPreferences` system uses a JSON file as a fallback/overlay for the `Preference` table, employing an asynchronous write queue to ensure performance without blocking the main event loop.

### Storage Hierarchy
The system handles a variety of persistence needs through specific data models and file paths.

| Category | Purpose | Code Entity |
| :--- | :--- | :--- |
| **Conversations** | LLM-formatted message history | `ConversationV2` [astrbot/core/db/po.py:67-109]() |
| **Personas** | AI instruction sets and prompts | `Persona` [astrbot/core/db/po.py:145-179]() |
| **Attachments** | Metadata for images and files | `Attachment` [astrbot/core/db/po.py:253-265]() |
| **Preferences** | User/System settings & KV store | `Preference` [astrbot/core/db/po.py:214-226]() |
| **Projects** | Dashboard WebChat workspaces | `ChatUIProject` [astrbot/core/db/po.py:278-303]() |

For details, see [File Storage and Directory Structure](#9.2).

Sources: [astrbot/core/db/po.py:67-303]()

---

## Conversation and Message History

Message history is split into raw platform logs and structured LLM conversations. `ConversationV2` stores OpenAI-formatted message lists in a `JSON` column and tracks `token_usage` [astrbot/core/db/po.py:67-91](). `PlatformMessageHistory` acts as a ledger for platform events, storing raw content and optional `llm_checkpoint_id` [astrbot/core/db/po.py:236-250](). The `ConversationManager` coordinates between the database and shared preferences, maintaining session-to-conversation mappings [astrbot/core/conversation_mgr.py:19-28](). It provides methods to switch between different conversation threads within the same platform session [astrbot/core/conversation_mgr.py:126-137]().

### History Data Flow

Title: "Conversation History Data Flow"
```mermaid
sequenceDiagram
    participant P as "PlatformAdapter"
    participant CM as "ConversationManager"
    participant DB as "SQLiteDatabase"
    participant PMH as "PlatformMessageHistory"
    participant CV2 as "ConversationV2"

    P->>DB: "insert_platform_message_history()"
    DB->>PMH: "INSERT content JSON"
    
    Note over P,CV2: "LLM Interaction occurs"
    
    CM->>DB: "update_conversation()"
    DB->>CV2: "UPDATE content JSON-List"
```
Sources: [astrbot/core/db/__init__.py:200-209](), [astrbot/core/db/po.py:67-109](), [astrbot/core/db/po.py:236-250](), [astrbot/core/conversation_mgr.py:19-28]()

For details, see [Conversation and Message History](#9.3).

---

## Attachment and Media Storage

AstrBot handles media through metadata records stored in the database and physical files mapped to the local file system. The `Attachment` model tracks the file identity, size, name, and associated platform context [astrbot/core/db/po.py:253-265](). Uploaded media is processed via platform adapters and file token services, allowing seamless retrieval during agent execution or chat interactions.

For details, see [Attachment and Media Storage](#9.4).

Sources: [astrbot/core/db/po.py:253-265]()

---

# Page: Database Architecture

# Database Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/db/vec_db/base.py](astrbot/core/db/vec_db/base.py)
- [astrbot/core/db/vec_db/faiss_impl/__init__.py](astrbot/core/db/vec_db/faiss_impl/__init__.py)
- [astrbot/core/db/vec_db/faiss_impl/embedding_storage.py](astrbot/core/db/vec_db/faiss_impl/embedding_storage.py)
- [astrbot/core/db/vec_db/faiss_impl/sqlite_init.sql](astrbot/core/db/vec_db/faiss_impl/sqlite_init.sql)
- [astrbot/core/db/vec_db/faiss_impl/vec_db.py](astrbot/core/db/vec_db/faiss_impl/vec_db.py)
- [astrbot/core/exceptions.py](astrbot/core/exceptions.py)
- [astrbot/core/knowledge_base/kb_helper.py](astrbot/core/knowledge_base/kb_helper.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [tests/unit/test_faiss_vec_db.py](tests/unit/test_faiss_vec_db.py)
- [tests/unit/test_kb_upload_atomicity.py](tests/unit/test_kb_upload_atomicity.py)

</details>



## Purpose and Scope

This document describes AstrBot's persistence layer, centered around a SQLite backend managed via **SQLModel** (SQLAlchemy + Pydantic). The architecture provides high-performance asynchronous access to platform statistics, conversation history, personas, and system preferences.

The database serves as the central state store for the message processing pipeline, platform adapters, and the web dashboard.

Sources: [astrbot/core/db/sqlite.py:76-82](), [astrbot/core/db/po.py:11-38]()

---

## Database Overview

AstrBot uses **SQLite** with the `aiosqlite` driver for asynchronous I/O. The database implementation is abstracted behind the `BaseDatabase` class and specialized in `SQLiteDatabase` [astrbot/core/db/sqlite.py:76-82]().

**Database File Location:**
The database file path is typically passed to the `SQLiteDatabase` constructor, resulting in a URL format `sqlite+aiosqlite:///{db_path}` [astrbot/core/db/sqlite.py:77-79]().

**Performance Optimizations:**
To handle concurrent operations (e.g., simultaneous message processing and statistics updates), the engine is initialized with specific PRAGMA settings in `initialize()` [astrbot/core/db/sqlite.py:83-93]().
- **WAL Mode**: Write-Ahead Logging for better concurrency [astrbot/core/db/sqlite.py:87]().
- **Busy Timeout**: Set to 30 seconds in `BaseDatabase.__init__` to prevent "database is locked" errors during write bursts [astrbot/core/db/__init__.py:39-46]().
- **Synchronous NORMAL**: Balance between safety and performance [astrbot/core/db/sqlite.py:89]().
- **MMap**: Memory-mapped I/O enabled (128MB) for faster reads [astrbot/core/db/sqlite.py:92]().

Sources: [astrbot/core/db/sqlite.py:76-93](), [astrbot/core/db/__init__.py:33-57]()

---

## Code Entity Mapping

The following diagrams bridge natural language concepts to specific classes and files within the codebase.

**Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Conversation_History"]
        B["User_Personas"]
        C["Usage_Stats"]
        D["System_Config"]
        E["Scheduled_Tasks"]
        F["Platform_Sessions"]
        G["API_Keys"]
        H["Attachments"]
        I["Command_Configuration"]
        J["Web_Chat_Threads"]
        K["UMO_Aliases"]
        L["Chat_UI_Projects"]
    end

    subgraph "Code_Entity_Space"
        A1["ConversationV2_SQLModel"]
        B1["Persona_SQLModel"]
        B2["PersonaFolder_SQLModel"]
        C1["PlatformStat_SQLModel"]
        C2["ProviderStat_SQLModel"]
        D1["Preference_SQLModel"]
        E1["CronJob_SQLModel"]
        F1["PlatformSession_SQLModel"]
        F2["PlatformMessageHistory_SQLModel"]
        G1["ApiKey_SQLModel"]
        H1["Attachment_SQLModel"]
        I11["CommandConfig_SQLModel"]
        I12["CommandConflict_SQLModel"]
        J1["WebChatThread_SQLModel"]
        K1["UmoAlias_SQLModel"]
        L1["ChatUIProject_SQLModel"]
        L2["SessionProjectRelation_SQLModel"]
        
        DB["SQLiteDatabase_Class"]
        BASE["BaseDatabase_Class"]
    end

    A --- A1
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    E --- E1
    F --- F1
    F --- F2
    G --- G1
    H --- H1
    I --- I11
    I --- I12
    J --- J1
    K --- K1
    L --- L1
    L --- L2
    
    A1 & B1 & B2 & C1 & C2 & D1 & E1 & F1 & F2 & G1 & H1 & I11 & I12 & J1 & K1 & L1 & L2 -.-> DB
    DB -- "inherits" --> BASE
```
Sources: [astrbot/core/db/sqlite.py:19-38](), [astrbot/core/db/po.py:11-391](), [astrbot/core/db/__init__.py:10-29]()

**Implementation to Storage Mapping**
```mermaid
graph LR
    subgraph "Logic_Layer"
        MGR["SQLiteDatabase"]
        SESS["AsyncSessionLocal"]
    end

    subgraph "Entity_Layer_PO"
        direction TB
        PO1["ConversationV2"]
        PO2["PlatformMessageHistory"]
        PO3["Attachment"]
        PO4["ApiKey"]
        PO5["Persona"]
        PO6["CronJob"]
        PO7["Preference"]
        PO8["PlatformStat"]
        PO9["ProviderStat"]
        PO10["PersonaFolder"]
        PO11["PlatformSession"]
        PO12["UmoAlias"]
        PO13["WebChatThread"]
        PO14["CommandConfig"]
        PO15["CommandConflict"]
        PO16["ChatUIProject"]
        PO17["SessionProjectRelation"]
    end

    subgraph "Physical_Layer"
        DBF["sqlite_aiosqlite_db_path"]
    end

    MGR --> SESS
    SESS --> PO1
    SESS --> PO2
    SESS --> PO3
    SESS --> PO4
    SESS --> PO5
    SESS --> PO6
    SESS --> PO7
    SESS --> PO8
    SESS --> PO9
    SESS --> PO10
    SESS --> PO11
    SESS --> PO12
    SESS --> PO13
    SESS --> PO14
    SESS --> PO15
    SESS --> PO16
    SESS --> PO17
    PO1 & PO2 & PO3 & PO4 & PO5 & PO6 & PO7 & PO8 & PO9 & PO10 & PO11 & PO12 & PO13 & PO14 & PO15 & PO16 & PO17 --> DBF
```
Sources: [astrbot/core/db/sqlite.py:76-79](), [astrbot/core/db/__init__.py:47-57](), [astrbot/core/db/po.py:11-391]()

---

## Database Tables and Schema

AstrBot uses **SQLModel** to define its Persistent Objects (PO). All models inherit from `SQLModel` and are registered in `astrbot.core.db.po`.

### Core Tables

| Table Name | Entity Class | Purpose |
| :--- | :--- | :--- |
| `platform_stats` | `PlatformStat` | Hourly aggregated message counts per platform [astrbot/core/db/po.py:19-25](). |
| `provider_stats` | `ProviderStat` | Per-response metrics including token usage and latency [astrbot/core/db/po.py:43-46](). |
| `conversations` | `ConversationV2` | LLM conversation history (OpenAI format JSON) [astrbot/core/db/po.py:67-68](). |
| `personas` | `Persona` | System prompts, tool/skill whitelists, and instructions [astrbot/core/db/po.py:145-151](). |
| `persona_folders` | `PersonaFolder` | Hierarchical organization for personas [astrbot/core/db/po.py:112-118](). |
| `cron_jobs` | `CronJob` | Scheduled tasks and their execution status [astrbot/core/db/po.py:181-184](). |

Sources: [astrbot/core/db/po.py:19-199](), [astrbot/core/db/sqlite.py:19-38]()

---

## Database Helper Abstraction

The `BaseDatabase` class defines the interface for all persistence operations, while `SQLiteDatabase` provides the concrete implementation.

### Initialization and Migrations
On startup, `SQLiteDatabase.initialize()` ensures all tables exist via `SQLModel.metadata.create_all` [astrbot/core/db/sqlite.py:83-86](). It also performs migrations for schema changes (e.g., adding columns to the `personas` table for forward compatibility) [astrbot/core/db/sqlite.py:94-104]().

```python
# astrbot/core/db/sqlite.py:83-104
async def initialize(self) -> None:
    """Initialize the database by creating tables if they do not exist."""
    async with self.engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
        await conn.execute(text("PRAGMA journal_mode=WAL"))
        # ... PRAGMA optimizations ...
        await self._ensure_persona_folder_columns(conn)
        await self._ensure_persona_skills_column(conn)
        await self._ensure_persona_custom_error_message_column(conn)
        await self._ensure_platform_message_history_checkpoint_column(conn)
        await self._ensure_chatui_project_workspace_columns(conn)
        await self._ensure_conversation_indexes(conn)
        await conn.commit()
```
Sources: [astrbot/core/db/sqlite.py:83-104]()

### Key Methods and Data Flow

1. **Session Management**: Handled via `get_db()` which provides an `AsyncSession` context manager and ensures initialization [astrbot/core/db/__init__.py:62-69]().
2. **Statistics**: `insert_platform_stats` records usage metrics per platform [astrbot/core/db/__init__.py:91-100]().
3. **Conversation Management**: `create_conversation` and `update_conversation` handle the persistence of OpenAI-formatted message lists [astrbot/core/db/__init__.py:185-209]().
4. **Manager Layer**: The `ConversationManager` acts as a high-level wrapper, maintaining a cache of `session_conversations` and interacting with the database helper [astrbot/core/conversation_mgr.py:19-24]().

Sources: [astrbot/core/db/sqlite.py:76-82](), [astrbot/core/db/__init__.py:62-209](), [astrbot/core/conversation_mgr.py:19-24]()

---

## Statistics and Metrics

AstrBot tracks usage metrics per platform and per provider.

- **Platform Aggregation**: `insert_platform_stats` records message counts for specific platforms [astrbot/core/db/__init__.py:91-100]().
- **Provider Granularity**: `ProviderStat` records individual request data including `start_time`, `end_time`, `time_to_first_token`, `token_input_cached`, and `token_output` [astrbot/core/db/po.py:43-64]().
- **Retrieval**: `get_platform_stats` allows the dashboard to query activity over a specific offset (default 24 hours) [astrbot/core/db/__init__.py:108-110]().

Sources: [astrbot/core/db/po.py:43-64](), [astrbot/core/db/__init__.py:91-110]()

---

## Migration and Compatibility

AstrBot handles schema evolution through explicit checks during initialization and specialized migration checks.

- **Schema Evolution**: Functions like `_ensure_persona_folder_columns` [astrbot/core/db/sqlite.py:127-146]() and `_ensure_persona_skills_column` [astrbot/core/db/sqlite.py:147-158]() check `PRAGMA table_info` and use `ALTER TABLE` to add missing columns to existing databases.
- **Custom Error Message & Checkpoints**: `_ensure_persona_custom_error_message_column` adds a `custom_error_message` column to the `personas` table [astrbot/core/db/sqlite.py:159-168](). `_ensure_platform_message_history_checkpoint_column` adds `llm_checkpoint_id` to support history tracking [astrbot/core/db/sqlite.py:169-181]().
- **Index Optimization**: `_ensure_conversation_indexes` creates composite indexes on `created_at` and `inner_conversation_id` to speed up dashboard history queries [astrbot/core/db/sqlite.py:106-126]().

Sources: [astrbot/core/db/sqlite.py:106-181](), [astrbot/core/db/po.py:67-109]()

---

# Page: File Storage and Directory Structure

# File Storage and Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/backup/__init__.py](astrbot/core/backup/__init__.py)
- [astrbot/core/backup/constants.py](astrbot/core/backup/constants.py)
- [astrbot/core/backup/exporter.py](astrbot/core/backup/exporter.py)
- [astrbot/core/backup/importer.py](astrbot/core/backup/importer.py)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/star/star_tools.py](astrbot/core/star/star_tools.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/astrbot_path.py](astrbot/core/utils/astrbot_path.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/core/utils/runtime_env.py](astrbot/core/utils/runtime_env.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [dashboard/src/components/shared/BackupDialog.vue](dashboard/src/components/shared/BackupDialog.vue)
- [main.py](main.py)
- [tests/test_backup.py](tests/test_backup.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_runtime_env.py](tests/test_runtime_env.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)

</details>



## Purpose and Scope

This document details AstrBot's file storage organization, data paths, directory layout, and maintenance utilities. It covers the physical hierarchy of runtime directories, the centralized path resolution system (`astrbot_path.py`), plugin storage, temporary file caching (including `ToolImageCache`), backup paths, and storage cleanup routines via `StorageCleaner`. For database schemas and conversation history tables, see [9.1 Database Architecture]().

Sources: [astrbot/core/utils/astrbot_path.py:1-107](), [main.py:38-79]()

---

## Directory Hierarchy Overview

AstrBot organizes its file system into a structured hierarchy rooted at the application root directory. All user configurations, plugin packages, temporary caches, vector databases, and backups reside under predictable paths governed by the `astrbot.core.utils.astrbot_path` utility module [astrbot/core/utils/astrbot_path.py:1-14](). During startup (`check_env`), essential base directories are automatically provisioned with `exist_ok=True` [main.py:62-80]().

**Diagram: AstrBot Directory Structure**

```mermaid
graph TB
    Root["AstrBot Root Directory (get_astrbot_root())"]
    
    Root --> DataDir["data/ (get_astrbot_data_path())"]
    Root --> SystemTmp["system_temp/.astrbot/ (get_astrbot_system_tmp_path())"]
    
    DataDir --> Config["config/ (get_astrbot_config_path())"]
    DataDir --> Plugins["plugins/ (get_astrbot_plugin_path())"]
    DataDir --> PluginData["plugin_data/ (get_astrbot_plugin_data_path())"]
    DataDir --> Temp["temp/ (get_astrbot_temp_path())"]
    DataDir --> KB["knowledge_base/ (get_astrbot_knowledge_base_path())"]
    DataDir --> Backups["backups/ (get_astrbot_backups_path())"]
    DataDir --> WebChat["webchat/ (get_astrbot_webchat_path())"]
    DataDir --> Workspaces["workspaces/ (get_astrbot_workspaces_path())"]
    DataDir --> Skills["skills/ (get_astrbot_skills_path())"]
    DataDir --> T2ITemplates["t2i_templates/ (get_astrbot_t2i_templates_path())"]
    DataDir --> SitePackages["site-packages/ (get_astrbot_site_packages_path())"]
    DataDir --> DB["data_v4.db (SQLite)"]
    DataDir --> CmdConfig["cmd_config.json"]

    Config --> ConfigYAML["astrbot_config.yaml"]
    
    Plugins --> PluginDirs["{plugin_name}/"]
    PluginDirs --> PluginMetadata["metadata.yaml"]
    PluginDirs --> PluginCode["main.py / requirements.txt"]
    
    Backups --> ZipFiles["astrbot_backup_*.zip"]
    
    KB --> KBMetadata["kb_metadata.json"]
    KB --> VectorStore["vector_store/"]
    
    Workspaces --> UmoWorkspace["{normalized_umo}/"]
    
    Temp --> ToolImages["tool_images/"]
```

Sources: [astrbot/core/utils/astrbot_path.py:38-107](), [astrbot/core/backup/constants.py:67-83](), [main.py:62-80]()

---

## Path Utility System

The `astrbot.core.utils.astrbot_path` module provides centralized functions for obtaining standardized absolute paths. These utilities ensure consistent path resolution across different runtime environments, including standard Python environments, Docker containers, and packaged desktop runtimes (`ASTRBOT_DESKTOP_CLIENT=1`) [astrbot/core/utils/astrbot_path.py:1-36](), [astrbot/core/utils/runtime_env.py:1-10]().

### Core Path Functions

| Function | Returns | Purpose |
|----------|---------|---------|
| `get_astrbot_path()` | Project source path | Fixed to the source tree location [astrbot/core/utils/astrbot_path.py:22-26]() |
| `get_astrbot_root()` | Root path | Base directory. Overridden by `ASTRBOT_ROOT` env var, falling back to CWD or `~/.astrbot` in desktop mode [astrbot/core/utils/astrbot_path.py:29-35]() |
| `get_astrbot_data_path()` | `{root}/data/` | Primary data storage directory [astrbot/core/utils/astrbot_path.py:38-40]() |
| `get_astrbot_config_path()` | `{data}/config/` | System configuration directory [astrbot/core/utils/astrbot_path.py:43-45]() |
| `get_astrbot_plugin_path()` | `{data}/plugins/` | Plugin installation directory [astrbot/core/utils/astrbot_path.py:48-50]() |
| `get_astrbot_builtin_plugin_path()` | `{project_path}/astrbot/builtin_stars/` | Path to built-in plugins [astrbot/core/utils/astrbot_path.py:53-57]() |
| `get_astrbot_plugin_data_path()` | `{data}/plugin_data/` | Persistent storage for plugin state/data [astrbot/core/utils/astrbot_path.py:60-62]() |
| `get_astrbot_t2i_templates_path()` | `{data}/t2i_templates/` | T2I templates directory [astrbot/core/utils/astrbot_path.py:65-67]() |
| `get_astrbot_webchat_path()` | `{data}/webchat/` | WebChat data directory [astrbot/core/utils/astrbot_path.py:70-72]() |
| `get_astrbot_temp_path()` | `{data}/temp/` | Temporary file storage [astrbot/core/utils/astrbot_path.py:75-77]() |
| `get_astrbot_skills_path()` | `{data}/skills/` | Skills directory [astrbot/core/utils/astrbot_path.py:80-82]() |
| `get_astrbot_workspaces_path()` | `{data}/workspaces/` | Workspaces for agent/tool execution [astrbot/core/utils/astrbot_path.py:85-87]() |
| `get_astrbot_system_tmp_path()` | `{system_temp}/.astrbot/` | Shared system temporary directory for local tools [astrbot/core/utils/astrbot_path.py:90-92]() |
| `get_astrbot_site_packages_path()`| `{data}/site-packages/` | Third-party package installation target [astrbot/core/utils/astrbot_path.py:95-97]() |
| `get_astrbot_knowledge_base_path()` | `{data}/knowledge_base/` | Vector database and KB documents [astrbot/core/utils/astrbot_path.py:100-102]() |
| `get_astrbot_backups_path()` | `{data}/backups/` | Storage for system backup ZIP files [astrbot/core/utils/astrbot_path.py:105-107]() |

**Diagram: Path Utility Function Mapping**

```mermaid
graph LR
    subgraph "PathUtilities[astrbot_path.py]"
        GetRoot["get_astrbot_root()"]
        GetData["get_astrbot_data_path()"]
        GetConfig["get_astrbot_config_path()"]
        GetPlugins["get_astrbot_plugin_path()"]
        GetPluginData["get_astrbot_plugin_data_path()"]
        GetTemp["get_astrbot_temp_path()"]
        GetKB["get_astrbot_knowledge_base_path()"]
        GetBackups["get_astrbot_backups_path()"]
        GetWorkspaces["get_astrbot_workspaces_path()"]
        GetSkills["get_astrbot_skills_path()"]
    end
    
    subgraph "FilesystemSpace[Filesystem Storage]"
        RootPath["RootDirectory"]
        DataDir["data/"]
        ConfigDir["data/config/"]
        PluginDir["data/plugins/"]
        PluginDataDir["data/plugin_data/"]
        TempDir["data/temp/"]
        KBDir["data/knowledge_base/"]
        BackupDir["data/backups/"]
        WorkspaceDir["data/workspaces/"]
        SkillsDir["data/skills/"]
    end
    
    GetRoot --> RootPath
    GetData --> DataDir
    GetConfig --> ConfigDir
    GetPlugins --> PluginDir
    GetPluginData --> PluginDataDir
    GetTemp --> TempDir
    GetKB --> KBDir
    GetBackups --> BackupDir
    GetWorkspaces --> WorkspaceDir
    GetSkills --> SkillsDir
```

Sources: [astrbot/core/utils/astrbot_path.py:1-107]()

---

## Core Directory Details

### Plugin Storage and Management (`data/plugins/` & `data/plugin_data/`)
Plugins and their runtime states are separated into code and data directories:
- **`data/plugins/`**: Contains user-installed external plugins. Each plugin occupies its own subdirectory containing `metadata.yaml`, `main.py`, and `requirements.txt` [astrbot/core/backup/constants.py:76-77]().
- **`astrbot/builtin_stars/`**: Houses built-in system plugins shipped directly with the source distribution [astrbot/core/utils/astrbot_path.py:53-57]().
- **`data/plugin_data/`**: Provides persistent isolated storage for individual plugins to save state, local JSON files, or SQLite databases without colliding with other extensions [astrbot/core/backup/constants.py:77]().

Sources: [astrbot/core/utils/astrbot_path.py:48-62](), [astrbot/core/backup/constants.py:67-83]()

### Workspaces and Tool Execution (`data/workspaces/`)
- **`data/workspaces/`**: Allocates isolated execution directories per unified message origin (UMO) or project context for agent sandboxing, local shell sessions, and workspace file browsing [astrbot/core/utils/astrbot_path.py:85-87]().

Sources: [astrbot/core/utils/astrbot_path.py:85-87]()

### Backup and Restore (`data/backups/`)
System state persistence is managed by `AstrBotExporter` and `AstrBotImporter` using structured ZIP packages [astrbot/core/backup/constants.py:43-83](), [astrbot/core/backup/importer.py:145-172]().
- **Included Directories:** Defined in `get_backup_directories()`, which includes `plugins`, `plugin_data`, `config`, `t2i_templates`, `webchat`, `temp`, and `skills` [astrbot/core/backup/constants.py:67-83]().
- **Database Tables:** Core tables (`MAIN_DB_MODELS`) and knowledge base metadata (`KB_METADATA_MODELS`) are serialized into JSON within the archive [astrbot/core/backup/constants.py:43-64]().
- **Version Compatibility:** `AstrBotImporter` checks the backup manifest version against the running instance version to ensure safe restoration [astrbot/core/backup/importer.py:145-172](). Path validation (`_validate_path_within`) prevents path traversal attacks during extraction [astrbot/core/backup/importer.py:63-75]().

Sources: [astrbot/core/backup/constants.py:43-83](), [astrbot/core/backup/importer.py:63-75](), [astrbot/core/backup/importer.py:145-185]()

### Temporary Files and Tool Image Cache (`data/temp/`)
Transient runtime artifacts are stored under `data/temp/`:
- **`ToolImageCache` (`data/temp/tool_images/`)**: Managed by the singleton `ToolImageCache` class, this directory caches images produced by tool calls before the LLM decides whether to transmit them to end users.
- **IO Utilities (`astrbot/core/utils/io.py`)**: Helper functions such as `ensure_dir()` and `save_temp_img()` manage directory integrity and safe image persistence under the temp directory [astrbot/core/utils/io.py:63-110]().

Sources: [astrbot/core/utils/astrbot_path.py:75-77](), [astrbot/core/utils/io.py:63-110]()

---

## Storage Cleanup and Maintenance

The `StorageCleaner` utility inspects, tracks, and cleans up temporary files, logs, and caches to prevent disk exhaustion.
- **Status Reporting:** `StorageCleaner.get_status()` aggregates file counts and size bytes for logs and cache directories.
- **Cleanup Modes:** Supports selective or full cleanup (`cleanup("all" | "cache" | "logs")`), which truncates active log files and purges temporary subdirectories while ensuring directories can recover gracefully upon subsequent writes.

Sources: [main.py:62-80](), [astrbot/core/utils/io.py:53-84]()

---

## File System Interaction Summary

**Diagram: System-to-Path Mapping**

```mermaid
graph TB
    subgraph "CodeSpace[Code Entities]"
        Exporter["AstrBotExporter (exporter.py)"]
        Importer["AstrBotImporter (importer.py)"]
        IoUtils["ensure_dir / save_temp_img (io.py)"]
        MainCheck["check_env (main.py)"]
    end
    
    subgraph "PathUtilities[Path Resolvers (astrbot_path.py)]"
        GetData["get_astrbot_data_path()"]
        GetTemp["get_astrbot_temp_path()"]
        GetBackups["get_astrbot_backups_path()"]
        GetConfig["get_astrbot_config_path()"]
    end
    
    subgraph "PhysicalSpace[Filesystem]"
        DataDir["data/"]
        TempRoot["data/temp/"]
        BackupRoot["data/backups/"]
        ConfigRoot["data/config/"]
    end
    
    MainCheck --> GetData
    MainCheck --> GetTemp
    MainCheck --> GetConfig
    Exporter --> GetBackups
    Importer --> GetBackups
    IoUtils --> GetTemp
    
    GetBackups --> BackupRoot
    GetTemp --> TempRoot
    GetData --> DataDir
    GetConfig --> ConfigRoot
```

Sources: [astrbot/core/utils/astrbot_path.py:38-107](), [astrbot/core/utils/io.py:63-110](), [main.py:62-80]()

---

# Page: Conversation and Message History

# Conversation and Message History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/context/compressor.py](astrbot/core/agent/context/compressor.py)
- [astrbot/core/agent/context/config.py](astrbot/core/agent/context/config.py)
- [astrbot/core/agent/context/manager.py](astrbot/core/agent/context/manager.py)
- [astrbot/core/agent/context/round_utils.py](astrbot/core/agent/context/round_utils.py)
- [astrbot/core/agent/message.py](astrbot/core/agent/message.py)
- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/migration/migra_3_to_4.py](astrbot/core/db/migration/migra_3_to_4.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/persona_mgr.py](astrbot/core/persona_mgr.py)
- [astrbot/core/pipeline/process_stage/follow_up.py](astrbot/core/pipeline/process_stage/follow_up.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/utils/active_event_registry.py](astrbot/core/utils/active_event_registry.py)
- [astrbot/dashboard/api/conversations.py](astrbot/dashboard/api/conversations.py)
- [astrbot/dashboard/services/conversation_service.py](astrbot/dashboard/services/conversation_service.py)
- [dashboard/src/i18n/locales/en-US/features/conversation.json](dashboard/src/i18n/locales/en-US/features/conversation.json)
- [dashboard/src/i18n/locales/ru-RU/features/conversation.json](dashboard/src/i18n/locales/ru-RU/features/conversation.json)
- [dashboard/src/i18n/locales/ru-RU/features/subagent.json](dashboard/src/i18n/locales/ru-RU/features/subagent.json)
- [dashboard/src/i18n/locales/zh-CN/features/conversation.json](dashboard/src/i18n/locales/zh-CN/features/conversation.json)
- [dashboard/src/views/ConversationPage.vue](dashboard/src/views/ConversationPage.vue)
- [tests/agent/test_context_manager.py](tests/agent/test_context_manager.py)
- [tests/test_conversation_checkpoint.py](tests/test_conversation_checkpoint.py)
- [tests/test_conversation_list.py](tests/test_conversation_list.py)
- [tests/unit/test_active_event_registry.py](tests/unit/test_active_event_registry.py)

</details>



## Purpose and Scope

This document details how AstrBot manages, stores, and retrieves conversation and message history. It covers the dual-layered architecture consisting of **Platform Sessions** (`platform_session`), **Platform Message History** (`platform_message_history`), **Conversation Management** (`ConversationManager`), and persistent group history featuring integrated LLM search capabilities. This page explains database persistence, session isolation, and the lifecycle of message components, including checkpointing and conversation state routing [astrbot/core/conversation_mgr.py:1-5](), [astrbot/core/db/sqlite.py:50-75]().

Sources: [astrbot/core/conversation_mgr.py:1-5](), [astrbot/core/db/sqlite.py:50-75]()

---

## System Architecture and Data Flow

AstrBot separates physical messaging events and sessions from logical AI dialogues. The system maintains auditing records via `PlatformMessageHistoryManager` and manages active AI context states through `ConversationManager`.

Title: Conversation and Log Data Flow
```mermaid
graph TB
    subgraph "EntryPoints[Code Entity Space]"
        EventBus["EventBus"] -- "dispatch()" --> ConvMgr["ConversationManager"]
        ConvRoute["ConversationRoute"] -- "get_conversations()" --> ConvMgr
    end
    
    subgraph "LogicSpace[Logic Space]"
        ConvMgr -- "create_conversation()" --> SQLiteDB["SQLiteDatabase"]
        ConvMgr -- "session_put()" --> sp["SharedPreferences"]
        PMH_Mgr["PlatformMessageHistoryManager"] -- "insert_message_chain()" --> SQLiteDB
        GCH_Ctx["GroupChatContext"] -- "handle_message()" --> PMH_Mgr
    end
    
    subgraph "DatabaseSpace[Database Space]"
        SQLiteDB -- "SQLModel" --> DB_Conv["conversations table"]
        SQLiteDB -- "SQLModel" --> DB_Hist["platform_message_history table"]
        sp -- "SharedPreferences" --> SP_File["shared_preferences.json"]
    end

    class EventBus astrbot/core/event_bus.py
    class ConvRoute astrbot/dashboard/routes/conversation.py
    class ConvMgr astrbot/core/conversation_mgr.py
    class PMH_Mgr astrbot/core/platform_message_history_mgr.py
    class GCH_Ctx astrbot/builtin_stars/astrbot/group_chat_context.py
    class SQLiteDB astrbot/core/db/sqlite.py
    class DB_Conv ConversationV2 PO
    class DB_Hist PlatformMessageHistory PO
    class sp astrbot/core/utils/shared_preferences.py
    class SP_File shared_preferences.json
```

Sources: [astrbot/core/conversation_mgr.py:19-27](), [astrbot/core/db/sqlite.py:50-75](), [astrbot/builtin_stars/astrbot/group_chat_context.py:43-46](), [astrbot/core/utils/shared_preferences.py:29-36]()

---

## Conversation Management (`ConversationManager`)

The `ConversationManager` acts as the high-level orchestrator for AI dialogues. It maps a physical messaging session (`unified_msg_origin`) to a logical LLM history thread (`conversation_id`).

### Session vs. Conversation

- **Session (`unified_msg_origin`)**: Formatted as `platform_name:message_type:session_id`, representing the physical chat window (e.g., group or private chat) [astrbot/core/conversation_mgr.py:103-112]().
- **Conversation (`conversation_id` / `cid`)**: A UUID-based thread storing serialized LLM message turns. A single Session can switch between multiple Conversations via `sel_conv_id` stored in session-level preferences [astrbot/core/conversation_mgr.py:123-124](), [astrbot/core/conversation_mgr.py:183-188]().

### Key Functions

| Function | Description | File Reference |
|----------|-------------|----------------|
| `new_conversation` | Creates a new conversation and sets it as active for the session. | [astrbot/core/conversation_mgr.py:92-124]() |
| `switch_conversation` | Switches the active `conversation_id` for a given `unified_msg_origin`. | [astrbot/core/conversation_mgr.py:126-138]() |
| `get_conversation` | Retrieves conversation history and metadata from the database. | [astrbot/core/conversation_mgr.py:190-205]() |
| `delete_conversation` | Removes a specific conversation and clears session pointers if active. | [astrbot/core/conversation_mgr.py:139-159]() |
| `register_on_session_deleted` | Registers callback hooks for cascade cleanup upon session deletion. | [astrbot/core/conversation_mgr.py:30-43]() |
| `delete_conversations_by_user_id` | Deletes all conversations associated with a session origin. | [astrbot/core/conversation_mgr.py:160-172]() |

Sources: [astrbot/core/conversation_mgr.py:19-205]()

---

## Platform Sessions and Message History

Platform adapters track underlying connection parameters and historical messages using `PlatformSession` and `PlatformMessageHistory` database records, managed via `PlatformMessageHistoryManager`.

### Platform Sessions (`platform_session`)
The `platform_session` table tracks metadata for each active conversation window, such as display names, avatars, and configuration checkpoints.

### Platform Message History (`platform_message_history`)
The `platform_message_history` table records raw inbound and outbound messages across all platform adapters. It includes an optional `llm_checkpoint_id` column used to link LLM generation turns directly to specific platform history indices [astrbot/core/db/sqlite.py:169-181](), [astrbot/core/db/po.py:255-273]().

Title: Platform Message and Session Lifecycle
```mermaid
graph LR
    Adapter["PlatformAdapter"] --> Event["AstrMessageEvent"]
    Event --> PMHM["PlatformMessageHistoryManager"]
    PMHM -- "insert_message_chain()" --> DBHist["PlatformMessageHistory PO"]
    Event --> ConvMgr["ConversationManager"]
    ConvMgr -- "create_conversation()" --> DBConv["ConversationV2 PO"]

    class Adapter astrbot/core/platform/platform.py
    class Event astrbot/core/platform/astr_message_event.py
    class PMHM astrbot/core/platform_message_history_mgr.py
    class DBHist PlatformMessageHistory PO
    class ConvMgr astrbot/core/conversation_mgr.py
    class DBConv ConversationV2 PO
```

Sources: [astrbot/core/platform_message_history_mgr.py:1-50](), [astrbot/core/db/sqlite.py:169-181](), [astrbot/core/db/po.py:255-273]()

---

## Persistent Group History and LLM Search Integration

Group chat contexts rely on persisted group histories to provide situational awareness to the AI agent across multiple turns.

- **Message Recording**: Group messages are stored in `platform_message_history` when enabled (`group_message_history_enable`) [astrbot/builtin_stars/astrbot/main.py:154-171]().
- **Component Transformation**: Plain text, images, JSON cards, mentions, and media are normalized into structured logs [astrbot/builtin_stars/astrbot/group_chat_context.py:11-23]().
- **LLM Search Tool**: Agents can query past group messages dynamically using search tools backed by historical indexes, enabling retrieval of contextual information beyond the active context window.

Sources: [astrbot/builtin_stars/astrbot/main.py:154-187](), [astrbot/builtin_stars/astrbot/group_chat_context.py:11-200]()

---

## Database Schema and Persistence Objects

The persistence layer uses SQLModel with SQLite (configured with WAL mode and performance pragmas).

- **ConversationV2**: Stores LLM-facing conversation threads (`conversations` table). `content` contains a serialized list of OpenAI-formatted messages [astrbot/core/db/po.py:67-92]().
- **PlatformMessageHistory**: Stores raw message audit logs with `llm_checkpoint_id` references [astrbot/core/db/sqlite.py:169-181](), [astrbot/core/db/po.py:255-273]().
- **PlatformSession**: Maintains platform session metadata and state definitions.
- **Preference**: Stores key-value scope-isolated configuration data for `SharedPreferences` [astrbot/core/db/po.py:275-285]().

Sources: [astrbot/core/db/po.py:1-285](), [astrbot/core/db/sqlite.py:50-165]()

---

## Dashboard Conversation Interface

The web dashboard manages conversation data via `ConversationPage.vue`.

- **Filtering**: Multi-select filtering by platform IDs, message types, and text-based search queries [dashboard/src/views/ConversationPage.vue:10-37]().
- **UMO Display Mode**: Toggles between parsed human-readable attributes and raw UMO strings [dashboard/src/views/ConversationPage.vue:84-103]().
- **Inline Title Editing**: Allows inline renaming of conversation titles [dashboard/src/views/ConversationPage.vue:105-124]().
- **Batch Operations**: Supports batch deletion and exporting selected conversations into JSON dumps [dashboard/src/views/ConversationPage.vue:43-63]().

Sources: [dashboard/src/views/ConversationPage.vue:10-124](), [astrbot/core/db/sqlite.py:77-96]()

---

# Page: Attachment and Media Storage

# Attachment and Media Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/provider/sources/edge_tts_source.py](astrbot/core/provider/sources/edge_tts_source.py)
- [astrbot/core/provider/sources/sensevoice_selfhosted_source.py](astrbot/core/provider/sources/sensevoice_selfhosted_source.py)
- [astrbot/core/provider/sources/whisper_api_source.py](astrbot/core/provider/sources/whisper_api_source.py)
- [astrbot/core/provider/sources/whisper_selfhosted_source.py](astrbot/core/provider/sources/whisper_selfhosted_source.py)
- [astrbot/core/utils/media_utils.py](astrbot/core/utils/media_utils.py)
- [astrbot/core/utils/tencent_record_helper.py](astrbot/core/utils/tencent_record_helper.py)
- [astrbot/core/workspace.py](astrbot/core/workspace.py)
- [astrbot/dashboard/api/bots.py](astrbot/dashboard/api/bots.py)
- [astrbot/dashboard/api/chat_projects.py](astrbot/dashboard/api/chat_projects.py)
- [astrbot/dashboard/api/files.py](astrbot/dashboard/api/files.py)
- [astrbot/dashboard/services/chatui_project_service.py](astrbot/dashboard/services/chatui_project_service.py)
- [dashboard/src/components/chat/WorkspaceFilesPanel.vue](dashboard/src/components/chat/WorkspaceFilesPanel.vue)
- [dashboard/src/stores/chatHeader.ts](dashboard/src/stores/chatHeader.ts)
- [tests/test_media_utils.py](tests/test_media_utils.py)
- [tests/test_whisper_api_source.py](tests/test_whisper_api_source.py)
- [tests/unit/test_chatui_project_service.py](tests/unit/test_chatui_project_service.py)

</details>



This document describes the attachment and media storage system in AstrBot, which manages file uploads, storage, retrieval, and lifecycle for messages across messaging platforms and the webchat dashboard. The system handles images, audio recordings, video, and arbitrary file attachments through a unified mechanism involving message components, database persistence, and filesystem storage.

Sources:
- [astrbot/core/utils/media_utils.py:1-5]()
- [astrbot/dashboard/services/chat_service.py:1-50]()

## Media Component Architecture

AstrBot represents media using specialized message components. These components provide abstraction layers for different data sources (URLs, local paths, or base64) and include logic for converting between formats.

**Media Component to Code Entity Mapping**

```mermaid
graph TD
    subgraph "CodeEntitySpace:Components"
        ImageComp["Image (astrbot.core.message.components.Image)"]
        RecordComp["Record (astrbot.core.message.components.Record)"]
        FileComp["File (astrbot.core.message.components.File)"]
        PlainComp["Plain (astrbot.core.message.components.Plain)"]
        VideoComp["Video (astrbot.core.message.components.Video)"]
    end

    subgraph "NaturalLanguageSpace:Media_Types"
        Images["Photos / Pictures"]
        Voice["Voice Messages / Audio"]
        Docs["Documents / General Files"]
        Text["Plain Text / Markdown"]
        Videos["Movie / Clips"]
    end

    Images -.-> ImageComp
    Voice -.-> RecordComp
    Docs -.-> FileComp
    Text -.-> PlainComp
    Videos -.-> VideoComp

    ImageComp -- "inherits from" --> BaseComp["BaseMessageComponent"]
    RecordComp -- "inherits from" --> BaseComp
    FileComp -- "inherits from" --> BaseComp
    VideoComp -- "inherits from" --> BaseComp
```

**Key Component Features:**
- `BaseMessageComponent`: The base class for all message segments.
- `Image`: Represents an image, supporting initialization from URL, file system path, or Base64 data [tests/test_media_utils.py:86-93]().
- `Record`: Handles audio data, often used for voice messages [tests/test_media_utils.py:172-178]().
- `File`: Used for generic file attachments.
- `Video`: Represents video content.

Sources:
- [astrbot/core/message/components.py]()
- [tests/test_media_utils.py:86-178]()

## Media Utilities and Conversion

The `media_utils.py` module provides a comprehensive suite for handling media references, including downloading from URLs, base64 decoding, and format detection [astrbot/core/utils/media_utils.py:1-5]().

### Media Resolver
The `MediaResolver` class is the central entity for materializing media references into local paths or data structures [astrbot/core/utils/media_utils.py:93-182]().
- `as_path()`: An async context manager that ensures media is available as a local file, returning a `ResolvedMediaFile` object [astrbot/core/utils/media_utils.py:142-180]().
- `resolve_media_ref_to_base64_data()`: Converts various media references (URLs, paths, `base64://`, or data URIs) into `ResolvedMediaData` containing raw base64 and MIME types [astrbot/core/utils/media_utils.py:109-132]().
- `to_path()`: Resolves a media reference and returns a path string, detaching it from immediate cleanup for longer component lifetimes [astrbot/core/utils/media_utils.py:142-173]().

### Audio Conversion
AstrBot includes specialized logic for Tencent/QQ Silk audio conversion and general normalization:
- `tencent_silk_to_wav`: Decodes Silk files to 24 kHz mono PCM WAV using `pysilk` [astrbot/core/utils/tencent_record_helper.py:16-48]().
- `wav_to_tencent_silk`: Encodes WAV files back to the 0x02-prefixed Silk stream required by Tencent platforms [astrbot/core/utils/tencent_record_helper.py:51-96]().
- `convert_to_pcm_wav`: Uses `FFmpeg` or `pyffmpeg` to normalize arbitrary audio to 24 kHz mono 16-bit PCM WAV [astrbot/core/utils/tencent_record_helper.py:99-152]().

### Image Processing
The `PreProcessStage` in the message pipeline ensures that images are converted to a consistent format (JPEG) for downstream processing [astrbot/core/pipeline/preprocess_stage/stage.py:113-120]().
- `ensure_jpeg`: Converts an image to JPEG format.
- `detect_image_mime_type_async`: Asynchronously detects the MIME type of an image file [astrbot/dashboard/services/chat_service.py:34-35]().

Sources:
- [astrbot/core/utils/media_utils.py:1-225]()
- [astrbot/core/utils/tencent_record_helper.py:1-152]()
- [tests/test_media_utils.py:21-194]()
- [astrbot/core/pipeline/preprocess_stage/stage.py:113-120]()
- [astrbot/dashboard/services/chat_service.py:34-35]()

## Platform Media Handling

Platform adapters implement specific logic for uploading and downloading media, bridging the gap between internal components and platform APIs.

### Preprocessing Stage
The `PreProcessStage` is responsible for normalizing media components in incoming messages. It converts `Record` components to WAV format and `Image` components to JPEG format, ensuring a consistent local file representation for subsequent pipeline stages [astrbot/core/pipeline/preprocess_stage/stage.py:100-131]().
- `_track_temp_media`: Tracks temporary media files associated with an `AstrMessageEvent` for later cleanup [astrbot/core/pipeline/preprocess_stage/stage.py:34-49]().
- `process`: Iterates through message components, converting `Record` components to WAV and `Image` components to JPEG, and updating their `file` and `path` attributes [astrbot/core/pipeline/preprocess_stage/stage.py:100-131]().

### STT Providers
Speech-to-Text (STT) providers utilize `MediaResolver` to handle audio inputs, ensuring they are in a compatible format (e.g., WAV) before sending them to the STT service [astrbot/core/provider/sources/whisper_api_source.py:32-44]().
- `ProviderOpenAIWhisperAPI`: Uses `MediaResolver` to convert audio to WAV before sending it to the OpenAI Whisper API [astrbot/core/provider/sources/whisper_api_source.py:34-38]().
- `ProviderOpenAIWhisperSelfHost`: Resolves audio to a local WAV file for self-hosted Whisper models [astrbot/core/provider/sources/whisper_selfhosted_source.py:63-67]().
- `ProviderSenseVoiceSTTSelfHost`: Similarly uses `MediaResolver` to get a WAV file for SenseVoice self-hosted STT [astrbot/core/provider/sources/sensevoice_selfhosted_source.py:52-56]().

### TTS Providers
Text-to-Speech (TTS) providers generate audio files, often in specific formats, which may then be converted to a standard format like WAV [astrbot/core/provider/sources/edge_tts_source.py:48-106]().
- `ProviderEdgeTTS`: Generates MP3 audio using Edge TTS and then converts it to WAV using `ffmpeg` or `pyffmpeg` [astrbot/core/provider/sources/edge_tts_source.py:65-102]().

Sources:
- [astrbot/core/pipeline/preprocess_stage/stage.py:34-131]()
- [astrbot/core/provider/sources/whisper_api_source.py:32-44]()
- [astrbot/core/provider/sources/whisper_selfhosted_source.py:63-67]()
- [astrbot/core/provider/sources/sensevoice_selfhosted_source.py:52-56]()
- [astrbot/core/provider/sources/edge_tts_source.py:48-106]()

## WebChat and Dashboard Storage

The Dashboard provides a `ChatService` and `LiveChatService` to handle media uploads from the web interface [astrbot/dashboard/services/chat_service.py:1-50](), [astrbot/dashboard/services/live_chat_service.py:124-139]().

### File Uploads and Sanitization
When a user uploads a file through the dashboard, the system sanitizes the filename to prevent directory traversal and ensures correct MIME type detection [astrbot/dashboard/services/chat_service.py:48-55]().
- `sanitize_upload_filename`: Normalizes filenames and removes null bytes [astrbot/dashboard/services/chat_service.py:48-55]().
- `save_uploaded_file`: Detects the actual image type (e.g., converting a `.png` extension to `.jpg` if the content is JPEG) and saves it to the `attachments` directory [tests/unit/test_webchat_upload_image_format.py:14-50]().

### WebChat Media Retrieval
The `resolve_webchat_file` method in `ChatService` is used to locate files in the local storage based on the requested filename and provide the appropriate MIME type for the browser [tests/unit/test_webchat_upload_image_format.py:57-81]().

### Live Chat Audio
`LiveChatSession` manages real-time audio streams. It accumulates audio frames in memory and, upon the end of a speaking event, assembles them into a 16kHz mono WAV file in the system's temporary directory [astrbot/dashboard/services/live_chat_service.py:47-113]().

Sources:
- [astrbot/dashboard/services/chat_service.py:48-55]()
- [astrbot/dashboard/services/live_chat_service.py:47-113]()
- [tests/unit/test_webchat_upload_image_format.py:14-81]()

## Database Persistence

Attachments and message histories are tracked in the database using `SQLModel` entities.

### Schema Definitions
- **Attachment**: Stores metadata for files, including `attachment_id`, `file_name`, `file_path`, and `mime_type`.
- **PlatformMessageHistory**: Persists incoming and outgoing messages. The `content` column (JSON) stores the serialized `MessageChain`.
- **PlatformSession**: Manages dialogue sessions across different platforms. Recent migrations have standardized session management for WebChat users.

### Initialization and Maintenance
The `SQLiteDatabase` class handles table creation and schema migrations, such as ensuring `platform_message_history` has the `llm_checkpoint_id` column.

Sources:
- [astrbot/core/db/po.py]()
- [astrbot/core/db/sqlite.py]()
- [astrbot/core/db/migration/migra_webchat_session.py]()

## Data Flow: Code Entity Space

The following diagram illustrates the flow of a media file from an incoming platform event or dashboard upload to storage and subsequent retrieval, bridging natural language descriptions to exact code entities.

```mermaid
graph TD
    subgraph "IngressPoints"
        PlatformAdapter["PlatformAdapters"]
        WebChatUpload["ChatService.save_uploaded_file"]
        LiveChatAudio["LiveChatSession.end_speaking"]
    end

    subgraph "ProcessingLogic"
        MediaResolver["MediaResolver"]
        TencentRecordHelper["tencent_silk_to_wav"]
        PreProcessStage["PreProcessStage"]
        BotMessageAccumulator["BotMessageAccumulator"]
    end

    subgraph "PersistenceLayer"
        SQLiteDatabase["SQLiteDatabase"]
        AttachmentPO["Attachment"]
        PlatformMessageHistoryPO["PlatformMessageHistory"]
        LocalFilesystem["LocalFilesystem"]
    end

    PlatformAdapter -- "Raw Media Ref" --> MediaResolver
    WebChatUpload -- "Uploaded File" --> LocalFilesystem
    WebChatUpload -- "Metadata" --> SQLiteDatabase
    LiveChatAudio -- "Audio Frames" --> LocalFilesystem

    MediaResolver -- "If Audio" --> TencentRecordHelper
    MediaResolver -- "Materialize" --> LocalFilesystem
    MediaResolver -- "Resolved Data" --> PreProcessStage

    TencentRecordHelper -- "Converted Audio" --> LocalFilesystem

    PreProcessStage -- "Normalized Path" --> BotMessageAccumulator

    BotMessageAccumulator -- "Serialized Parts" --> PlatformMessageHistoryPO
    SQLiteDatabase -- "ORM Ops" --> AttachmentPO
    SQLiteDatabase -- "ORM Ops" --> PlatformMessageHistoryPO

    LocalFilesystem -- "Stored Files" --> AttachmentPO
    AttachmentPO -- "File Path" --> LocalFilesystem
```

Sources:
- [astrbot/core/db/sqlite.py]()
- [astrbot/core/utils/media_utils.py]()
- [astrbot/dashboard/services/chat_service.py]()
- [astrbot/dashboard/services/live_chat_service.py]()
- [astrbot/core/pipeline/preprocess_stage/stage.py]()
- [astrbot/core/db/po.py]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/handoff.py](astrbot/core/agent/handoff.py)
- [astrbot/core/subagent_orchestrator.py](astrbot/core/subagent_orchestrator.py)
- [astrbot/core/utils/core_constraints.py](astrbot/core/utils/core_constraints.py)
- [astrbot/core/utils/desktop_core_lock.py](astrbot/core/utils/desktop_core_lock.py)
- [astrbot/core/utils/pip_installer.py](astrbot/core/utils/pip_installer.py)
- [astrbot/core/utils/requirements_utils.py](astrbot/core/utils/requirements_utils.py)
- [tests/test_pip_helper_modules.py](tests/test_pip_helper_modules.py)
- [tests/test_pip_installer.py](tests/test_pip_installer.py)

</details>



This page covers advanced AstrBot features that extend beyond basic chatbot functionality. These topics are intended for technical users and developers who need fine-grained control over multi-agent orchestration, knowledge integration, session routing, and specialized execution environments.

---

## Purpose and Scope

This document explains six advanced subsystems that enable sophisticated multi-bot deployments:

1.  **Subagent Orchestration**: How the main agent delegates work to specialized subagents via handoff tools.
2.  **Knowledge Base System**: Hybrid retrieval integration for RAG (Retrieval-Augmented Generation) workflows, featuring normalized rank fusion and agentic search tools.
3.  **Persona System**: Personality and behavior customization via system prompts and tool filtering.
4.  **Session Management and UMOP Routing**: Unified Message Origin (UMO) based session isolation and per-user configuration routing.
5.  **Update and Migration System**: Version management, package verification, core dependency pinning, and database schema evolution.
6.  **Cron Job System**: Scheduled task execution and proactive agent capabilities via APScheduler integration.

---

## Subagent Orchestration

The subagent orchestration system allows the main agent to act as a coordinator that delegates tasks to specialized sub-agents. This is managed by `SubAgentOrchestrator` [astrbot/core/subagent_orchestrator.py:15-28](), which loads definitions from configuration and registers handoff tools.

The `HandoffTool` [astrbot/core/agent/handoff.py:8-30]() allows the LLM to transition the conversation to a different agent context. It supports both immediate and background task transitions via parameters defined in `HandoffTool.default_parameters` [astrbot/core/agent/handoff.py:38-60](). Subagents are instantiated as `Agent` objects [astrbot/core/subagent_orchestrator.py:83-87](), containing their own instructions, tools, and dialog histories. Each subagent can also be configured with a specific `provider_id` to use a different LLM backend [astrbot/core/subagent_orchestrator.py:60-63]().

### Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Intent["Intent: \"Analyze this code using the Coder subagent\""]
    end

    subgraph "Code Entity Space"
        SubAgentOrchestrator["astrbot/core/subagent_orchestrator.py::SubAgentOrchestrator"]
        HandoffTool["astrbot/core/agent/handoff.py::HandoffTool"]
        Agent["astrbot/core/agent/agent.py::Agent"]
        
        SubAgentOrchestrator -->|"creates"| Agent
        SubAgentOrchestrator -->|"registers"| HandoffTool
        HandoffTool -->|"wraps"| Agent
    end

    NL_Intent -.->|"Triggers Tool Call"| HandoffTool
```
Sources: [astrbot/core/agent/handoff.py:8-64](), [astrbot/core/subagent_orchestrator.py:15-104]()

For details, see [Subagent Orchestration](#10.1).

---

## Knowledge Base System

The Knowledge Base (KB) system provides advanced RAG capabilities, integrating dense and sparse retrieval with improved quality through normalized score fusion.

The `KnowledgeBaseManager` manages the lifecycle of knowledge bases, including creation, update, and deletion. The retrieval manager combines vector similarity (dense) and BM25 (sparse) retrieval via rank fusion, while built-in query tools allow the LLM to perform dynamic queries using knowledge bases.

Sources: [astrbot/core/knowledge_base/kb_mgr.py:24-185](), [astrbot/core/tools/knowledge_base_tools.py:40-142]()

For details, see [Knowledge Base System](#10.2).

---

## Persona System

The persona system manages the bot's identity, influencing its responses and tool usage. Personas are configured with specific system prompts and can filter which tools are available to the agent session.

The agent system resolves persona data during initialization to determine the specific toolset and instructions for an agent session [astrbot/core/subagent_orchestrator.py:73-77](), supporting specialized identity prompts and multimodal reminders.

Sources: [astrbot/core/agent/handoff.py:38-60](), [astrbot/core/subagent_orchestrator.py:73-77]()

For details, see [Persona System](#10.3).

---

## Session Management and UMOP Routing

AstrBot provides session isolation and configuration routing via the Unified Message Origin (`unified_msg_origin`) system. 

Every event carries a unified message origin to ensure session isolation during tool execution. Knowledge base settings and user preferences can be overridden at the session level, and shell components manage isolated execution sessions by owner ID and creator ID [astrbot/core/computer/booters/local.py:101-132]().

Sources: [astrbot/core/tools/knowledge_base_tools.py:40-56](), [astrbot/core/computer/booters/local.py:101-132]()

For details, see [Session Management and UMOP Routing](#10.4).

---

## Update and Migration System

The system ensures data integrity and dependency health through structured database migrations, package verification, and a secure update architecture. 

The `PipInstaller` [astrbot/core/utils/pip_installer.py:13-71]() handles installing and updating Python packages into the correct site-packages paths [tests/test_pip_installer.py:98-111](), while gracefully detecting dependency conflicts [astrbot/core/utils/pip_installer.py:54-62](). To prevent breaking core dependencies in production or packaged desktop clients [astrbot/core/utils/desktop_core_lock.py:70-88](), the `CoreConstraintsProvider` [astrbot/core/utils/core_constraints.py:91-104]() generates temporary constraint files that pin installed version requirements [astrbot/core/utils/core_constraints.py:96-129]().

### Code Entity Mapping (Dependency Management)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Update["Request: \"Install plugin requirements for demo-package\""]
    end

    subgraph "Code Entity Space"
        PipInstaller["astrbot/core/utils/pip_installer.py::PipInstaller"]
        ParsedPackageInput["astrbot/core/utils/requirements_utils.py::ParsedPackageInput"]
        CoreConstraintsProvider["astrbot/core/utils/core_constraints.py::CoreConstraintsProvider"]
        PipMain["pip._internal.cli.main::main"]

        PipInstaller -->|"parses input"| ParsedPackageInput
        PipInstaller -->|"applies constraints"| CoreConstraintsProvider
        CoreConstraintsProvider -->|"generates constraints file"| PipInstaller
        PipInstaller -->|"executes"| PipMain
    end

    NL_Update -.->|"Triggers installation"| PipInstaller
```
Sources: [astrbot/core/utils/pip_installer.py:1-1118](), [astrbot/core/utils/requirements_utils.py:1-511](), [astrbot/core/utils/core_constraints.py:1-129](), [astrbot/core/utils/desktop_core_lock.py:1-108](), [tests/test_pip_installer.py:98-111]()

For details, see [Update and Migration System](#10.5).

---

## Cron Job System

AstrBot features a scheduled task system managed via APScheduler integration for proactive agent behaviors and delayed task execution.

Scheduled events utilize future task tools to enable the scheduler to trigger main agent actions, inheriting the timezone configured in global settings.

### Code Entity Mapping (Cron Workflow)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Request["Request: \"Remind me to check the logs at 8 AM\""]
    end

    subgraph "Code Entity Space"
        FutureTaskTool["astrbot/core/tools/cron_tools.py::FutureTaskTool"]
        AstrMainAgent["astrbot/core/astr_main_agent.py::AstrMainAgent"]
        
        AstrMainAgent -->|"injects"| FutureTaskTool
    end

    NL_Request -.->|"Schedules via Tool"| FutureTaskTool
```
Sources: [astrbot/core/astr_main_agent.py:83-176](), [astrbot/core/tools/cron_tools.py:1-20]()

For details, see [Cron Job System](#10.6).

---

# Page: Subagent Orchestration

# Subagent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/handoff.py](astrbot/core/agent/handoff.py)
- [astrbot/core/subagent_orchestrator.py](astrbot/core/subagent_orchestrator.py)
- [astrbot/core/tools/cron_tools.py](astrbot/core/tools/cron_tools.py)
- [astrbot/core/utils/core_constraints.py](astrbot/core/utils/core_constraints.py)
- [astrbot/core/utils/desktop_core_lock.py](astrbot/core/utils/desktop_core_lock.py)
- [astrbot/core/utils/pip_installer.py](astrbot/core/utils/pip_installer.py)
- [astrbot/core/utils/requirements_utils.py](astrbot/core/utils/requirements_utils.py)
- [dashboard/src/i18n/locales/en-US/features/cron.json](dashboard/src/i18n/locales/en-US/features/cron.json)
- [dashboard/src/i18n/locales/en-US/features/subagent.json](dashboard/src/i18n/locales/en-US/features/subagent.json)
- [dashboard/src/i18n/locales/ru-RU/features/cron.json](dashboard/src/i18n/locales/ru-RU/features/cron.json)
- [dashboard/src/i18n/locales/zh-CN/features/cron.json](dashboard/src/i18n/locales/zh-CN/features/cron.json)
- [dashboard/src/i18n/locales/zh-CN/features/subagent.json](dashboard/src/i18n/locales/zh-CN/features/subagent.json)
- [dashboard/src/views/CronJobPage.vue](dashboard/src/views/CronJobPage.vue)
- [dashboard/src/views/SubAgentPage.vue](dashboard/src/views/SubAgentPage.vue)
- [tests/test_pip_helper_modules.py](tests/test_pip_helper_modules.py)
- [tests/test_pip_installer.py](tests/test_pip_installer.py)
- [tests/unit/test_cron_tools.py](tests/unit/test_cron_tools.py)

</details>



## Purpose and Scope

The subagent orchestration feature allows users to decompose complex tasks across multiple specialized agents. Instead of a single agent handling all tools and responsibilities, a main "router" agent can delegate specific domains to subagents that have focused toolsets and specialized system prompts. This avoids context window pressure on the main agent by offloading domain-specific logic and tool schemas.

The system is managed by the `SubAgentOrchestrator` class defined in `astrbot/core/subagent_orchestrator.py` [astrbot/core/subagent_orchestrator.py:15-20](). When enabled via the dashboard settings [dashboard/src/views/SubAgentPage.vue:44-51](), it transforms the flat tool structure into a hierarchical one.

Sources: [astrbot/core/subagent_orchestrator.py:15-20](), [dashboard/src/views/SubAgentPage.vue:44-51]()

## Architecture Overview

The subagent orchestrator implements a two-tier agent hierarchy where the main agent serves as the entry point and decision-maker for task delegation.

Title: "Subagent Orchestration Hierarchy"
```mermaid
graph TB
    User["UserMessage"]
    MainAgent["Agent (Main)"]
    SA1["Agent (Subagent1)"]
    SA2["Agent (Subagent2)"]
    
    TransferTools["HandoffTool"]
    MainTools["MainAgentTools"]
    
    Response["ResponseToUser"]
    
    User --> MainAgent
    MainAgent --> TransferTools
    MainAgent --> MainTools
    
    TransferTools -->|"handoff"| SA1
    TransferTools -->|"handoff"| SA2
    
    SA1 --> Response
    SA2 --> Response
    MainAgent --> Response
```

Sources: [astrbot/core/subagent_orchestrator.py:15-20](), [astrbot/core/agent/handoff.py:8-13]()

### Key Components

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Orchestrator** | `SubAgentOrchestrator` | Loads subagent definitions from config and registers handoff tools. [astrbot/core/subagent_orchestrator.py:15-20]() |
| **Handoff Tool** | `HandoffTool` | A specialized `FunctionTool` that encapsulates an `Agent` for delegation. [astrbot/core/agent/handoff.py:8-9]() |
| **Subagent** | `Agent[TContext]` | The underlying agent instance wrapped by the handoff tool. [astrbot/core/agent/handoff.py:13-13]() |
| **Executor** | `FunctionToolExecutor` | Handles the logic for switching between local, MCP, and handoff execution. |

Sources: [astrbot/core/subagent_orchestrator.py:15-20](), [astrbot/core/agent/handoff.py:8-13]()

## Data Flow: Natural Language Space to Code Entity Space

The following diagram bridges the user-facing configuration space in the dashboard to the concrete backend code entities that execute subagent handoffs.

Title: "Subagent Configuration to Code Mapping"
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        UI["SubAgentPage.vue"]
        Cfg["cfg.agents"]
    end

    subgraph CodeEntitySpace
        Orch["SubAgentOrchestrator"]
        Handoff["HandoffTool"]
        SubAgent["Agent[AstrAgentContext]"]
        PersMgr["PersonaManager"]
        Exec["FunctionToolExecutor"]
    end

    UI -- "POST /api/config" --> Orch
    Orch -- "reload_from_config()" --> Orch
    Orch -- "get_persona_v3_by_id()" --> PersMgr
    PersMgr -- "persona_data" --> SubAgent
    SubAgent -- "agent" --> Handoff
    Handoff -- "transfer_to_{name}" --> MainAgent["MainAgentToolset"]
    MainAgent -- "ToolCall" --> Exec
    Exec -- "execute()" --> Handoff
```

Sources: [dashboard/src/views/SubAgentPage.vue:150-175](), [astrbot/core/subagent_orchestrator.py:29-51](), [astrbot/core/subagent_orchestrator.py:83-94]()

## Subagent Configuration and Handoff

Each subagent is defined by its name, persona, and an optional provider override. The `SubAgentOrchestrator` processes these definitions to create `HandoffTool` instances.

### Subagent Definition Structure

Subagents are configured via the `agents` list in the configuration dictionary [astrbot/core/subagent_orchestrator.py:32-35]().

| Field | Description | Code Reference |
|-------|-------------|----------------|
| `name` | Unique identifier used for the tool name: `transfer_to_{name}`. [dashboard/src/i18n/locales/en-US/features/subagent.json:57-57]() | [astrbot/core/agent/handoff.py:26-26]() |
| `persona_id` | Links the subagent to a Persona. The subagent inherits its prompt and tools. | [astrbot/core/subagent_orchestrator.py:51-73]() |
| `public_description` | The description the Main Agent sees to decide whether to hand off. [dashboard/src/i18n/locales/en-US/features/subagent.json:63-64]() | [astrbot/core/agent/handoff.py:24-24]() |
| `provider_id` | Optional override for the LLM provider used by this subagent. | [astrbot/core/agent/handoff.py:34-34]() |

Sources: [astrbot/core/subagent_orchestrator.py:32-73](), [astrbot/core/agent/handoff.py:24-34]()

### Handoff Tool Parameters

The `HandoffTool` defines a standard schema for the Main Agent to use [astrbot/core/agent/handoff.py:38-60]():

*   **`input`**: (string) The clear and concise request to be handed off. [astrbot/core/agent/handoff.py:42-45]()
*   **`image_urls`**: (array of strings) Optional image references (HTTP URLs or local paths). [astrbot/core/agent/handoff.py:46-50]()
*   **`background_task`**: (boolean) Defaults to false. If true, indicates the task may take time or doesn't require the user to wait. [astrbot/core/agent/handoff.py:51-58]()

Sources: [astrbot/core/agent/handoff.py:38-60]()

### Execution Logic and Deduplication

The actual delegation happens within the `FunctionToolExecutor`. The orchestrator supports a `remove_main_duplicate_tools` feature [dashboard/src/views/SubAgentPage.vue:57-70](). When enabled, the main LLM's toolset is filtered to hide tools that are already handled by specialized subagents.

Subagents inherit their tools directly from their assigned Persona [astrbot/core/subagent_orchestrator.py:73-73](). The orchestrator ensures that `HandoffTool` instances are correctly registered in the `SubAgentOrchestrator.handoffs` list [astrbot/core/subagent_orchestrator.py:104-104]().

Sources: [astrbot/core/subagent_orchestrator.py:73-104](), [dashboard/src/views/SubAgentPage.vue:57-70]()

## Reloading Logic

The `SubAgentOrchestrator` supports dynamic reloading of subagent definitions. When `reload_from_config` is called, it clears existing handoffs and rebuilds the subagent toolset from the provided configuration [astrbot/core/subagent_orchestrator.py:29-37]().

Title: "Subagent Reload Flow"
```mermaid
graph TD
    UpdateReq["ConfigUpdateTrigger"]
    Reload["SubAgentOrchestrator.reload_from_config()"]
    ClearHandoffs["ClearHandoffsList"]
    LoopAgents["IterateAgentsConfig"]
    GetPersona["PersonaManager.get_persona_v3_by_id()"]
    BuildAgent["CreateAgentInstance"]
    BuildHandoff["CreateHandoffTool"]
    Register["AppendToHandoffs"]

    UpdateReq --> Reload
    Reload --> ClearHandoffs
    ClearHandoffs --> LoopAgents
    LoopAgents --> GetPersona
    GetPersona --> BuildAgent
    BuildAgent --> BuildHandoff
    BuildHandoff --> Register
    Register --> LoopAgents
```

Sources: [astrbot/core/subagent_orchestrator.py:29-104]()

---

# Page: Knowledge Base System

# Knowledge Base System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/db/vec_db/base.py](astrbot/core/db/vec_db/base.py)
- [astrbot/core/db/vec_db/faiss_impl/__init__.py](astrbot/core/db/vec_db/faiss_impl/__init__.py)
- [astrbot/core/db/vec_db/faiss_impl/document_storage.py](astrbot/core/db/vec_db/faiss_impl/document_storage.py)
- [astrbot/core/db/vec_db/faiss_impl/embedding_storage.py](astrbot/core/db/vec_db/faiss_impl/embedding_storage.py)
- [astrbot/core/db/vec_db/faiss_impl/sqlite_init.sql](astrbot/core/db/vec_db/faiss_impl/sqlite_init.sql)
- [astrbot/core/db/vec_db/faiss_impl/vec_db.py](astrbot/core/db/vec_db/faiss_impl/vec_db.py)
- [astrbot/core/exceptions.py](astrbot/core/exceptions.py)
- [astrbot/core/knowledge_base/kb_db_sqlite.py](astrbot/core/knowledge_base/kb_db_sqlite.py)
- [astrbot/core/knowledge_base/kb_helper.py](astrbot/core/knowledge_base/kb_helper.py)
- [astrbot/core/knowledge_base/kb_mgr.py](astrbot/core/knowledge_base/kb_mgr.py)
- [astrbot/core/knowledge_base/models.py](astrbot/core/knowledge_base/models.py)
- [astrbot/core/knowledge_base/parsers/util.py](astrbot/core/knowledge_base/parsers/util.py)
- [astrbot/core/knowledge_base/retrieval/__init__.py](astrbot/core/knowledge_base/retrieval/__init__.py)
- [astrbot/core/knowledge_base/retrieval/manager.py](astrbot/core/knowledge_base/retrieval/manager.py)
- [astrbot/core/knowledge_base/retrieval/rank_fusion.py](astrbot/core/knowledge_base/retrieval/rank_fusion.py)
- [astrbot/core/knowledge_base/retrieval/sparse_retriever.py](astrbot/core/knowledge_base/retrieval/sparse_retriever.py)
- [astrbot/core/knowledge_base/retrieval/tokenizer.py](astrbot/core/knowledge_base/retrieval/tokenizer.py)
- [astrbot/core/provider/sources/vllm_rerank_source.py](astrbot/core/provider/sources/vllm_rerank_source.py)
- [astrbot/core/tools/knowledge_base_tools.py](astrbot/core/tools/knowledge_base_tools.py)
- [dashboard/src/i18n/locales/en-US/features/alkaid/index.json](dashboard/src/i18n/locales/en-US/features/alkaid/index.json)
- [dashboard/src/i18n/locales/en-US/features/alkaid/knowledge-base.json](dashboard/src/i18n/locales/en-US/features/alkaid/knowledge-base.json)
- [dashboard/src/i18n/locales/en-US/features/knowledge-base/detail.json](dashboard/src/i18n/locales/en-US/features/knowledge-base/detail.json)
- [dashboard/src/i18n/locales/en-US/features/knowledge-base/document.json](dashboard/src/i18n/locales/en-US/features/knowledge-base/document.json)
- [dashboard/src/i18n/locales/en-US/features/knowledge-base/index.json](dashboard/src/i18n/locales/en-US/features/knowledge-base/index.json)
- [dashboard/src/i18n/locales/ru-RU/features/knowledge-base/detail.json](dashboard/src/i18n/locales/ru-RU/features/knowledge-base/detail.json)
- [dashboard/src/i18n/locales/ru-RU/features/knowledge-base/document.json](dashboard/src/i18n/locales/ru-RU/features/knowledge-base/document.json)
- [dashboard/src/i18n/locales/ru-RU/features/knowledge-base/index.json](dashboard/src/i18n/locales/ru-RU/features/knowledge-base/index.json)
- [dashboard/src/i18n/locales/zh-CN/features/alkaid/index.json](dashboard/src/i18n/locales/zh-CN/features/alkaid/index.json)
- [dashboard/src/i18n/locales/zh-CN/features/alkaid/knowledge-base.json](dashboard/src/i18n/locales/zh-CN/features/alkaid/knowledge-base.json)
- [dashboard/src/i18n/locales/zh-CN/features/knowledge-base/detail.json](dashboard/src/i18n/locales/zh-CN/features/knowledge-base/detail.json)
- [dashboard/src/i18n/locales/zh-CN/features/knowledge-base/document.json](dashboard/src/i18n/locales/zh-CN/features/knowledge-base/document.json)
- [dashboard/src/i18n/locales/zh-CN/features/knowledge-base/index.json](dashboard/src/i18n/locales/zh-CN/features/knowledge-base/index.json)
- [dashboard/src/views/AlkaidPage.vue](dashboard/src/views/AlkaidPage.vue)
- [dashboard/src/views/alkaid/KnowledgeBase.vue](dashboard/src/views/alkaid/KnowledgeBase.vue)
- [dashboard/src/views/alkaid/LongTermMemory.vue](dashboard/src/views/alkaid/LongTermMemory.vue)
- [dashboard/src/views/knowledge-base/DocumentDetail.vue](dashboard/src/views/knowledge-base/DocumentDetail.vue)
- [dashboard/src/views/knowledge-base/KBDetail.vue](dashboard/src/views/knowledge-base/KBDetail.vue)
- [dashboard/src/views/knowledge-base/KBList.vue](dashboard/src/views/knowledge-base/KBList.vue)
- [dashboard/src/views/knowledge-base/components/DocumentsTab.vue](dashboard/src/views/knowledge-base/components/DocumentsTab.vue)
- [dashboard/src/views/knowledge-base/components/RetrievalTab.vue](dashboard/src/views/knowledge-base/components/RetrievalTab.vue)
- [dashboard/src/views/knowledge-base/components/SettingsTab.vue](dashboard/src/views/knowledge-base/components/SettingsTab.vue)
- [tests/test_epub_parser.py](tests/test_epub_parser.py)
- [tests/test_vllm_rerank_source.py](tests/test_vllm_rerank_source.py)
- [tests/unit/test_document_storage_fts.py](tests/unit/test_document_storage_fts.py)
- [tests/unit/test_faiss_vec_db.py](tests/unit/test_faiss_vec_db.py)
- [tests/unit/test_kb_document_cleanup.py](tests/unit/test_kb_document_cleanup.py)
- [tests/unit/test_kb_name_uuid_lookup.py](tests/unit/test_kb_name_uuid_lookup.py)
- [tests/unit/test_kb_upload_atomicity.py](tests/unit/test_kb_upload_atomicity.py)
- [tests/unit/test_rank_fusion.py](tests/unit/test_rank_fusion.py)
- [tests/unit/test_sparse_retriever.py](tests/unit/test_sparse_retriever.py)

</details>



## Purpose and Scope
The Knowledge Base System provides Retrieval-Augmented Generation (RAG) capabilities for AstrBot, enabling the integration of external knowledge sources into LLM conversations. The system combines dense vector similarity search (FAISS) with sparse keyword-based ranking (SQLite FTS5 / BM25) to perform hybrid retrieval, supports document ingestion, chunking, and repair workflows, and exposes management interfaces through the Alkaid UI [astrbot/core/knowledge_base/kb_mgr.py:24-52](), [astrbot/core/knowledge_base/kb_helper.py:123-152]().

---

## 1. System Architecture and Component Data Flow

The knowledge base subsystem is managed centrally by `KnowledgeBaseManager` [astrbot/core/knowledge_base/kb_mgr.py:24](), which coordinates multiple `KBHelper` instances (representing individual collections) [astrbot/core/knowledge_base/kb_mgr.py:36](). The hybrid retrieval framework delegates searching to `RetrievalManager` [astrbot/core/knowledge_base/retrieval/manager.py:37](), combining dense vector representations and sparse token indices.

### Diagram: Natural Language to Code Entity Space — Knowledge Base Subsystem Architecture
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: Core RAG Management"]
        Manager["Knowledge Base Manager"]
        Collection["Knowledge Base Collection Helper"]
        Retrieval["Hybrid Retrieval Coordinator"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Python Modules & Classes"]
        KB_MGR["KnowledgeBaseManager<br/>astrbot/core/knowledge_base/kb_mgr.py:24"]
        KB_HELPER["KBHelper<br/>astrbot/core/knowledge_base/kb_helper.py:123"]
        RETRIEVAL_MGR["RetrievalManager<br/>astrbot/core/knowledge_base/retrieval/manager.py:37"]
        FAISS_DB["FaissVecDB<br/>astrbot/core/db/vec_db/faiss_impl/vec_db.py:15"]
        KB_SQLITE["KBSQLiteDatabase<br/>astrbot/core/knowledge_base/kb_db_sqlite.py:22"]
    end

    Manager --> KB_MGR
    Collection --> KB_HELPER
    Retrieval --> RETRIEVAL_MGR

    KB_MGR -->|["owns collection helpers"]| KB_HELPER
    KB_MGR -->|["initializes retrieval manager"]| RETRIEVAL_MGR
    KB_HELPER -->|["manages vector index"]| FAISS_DB
    KB_HELPER -->|["persists metadata"]| KB_SQLITE
```
Sources: [astrbot/core/knowledge_base/kb_mgr.py:24-36](), [astrbot/core/knowledge_base/kb_helper.py:123-143](), [astrbot/core/knowledge_base/retrieval/manager.py:37-62](), [astrbot/core/db/vec_db/faiss_impl/vec_db.py:15-35](), [astrbot/core/knowledge_base/kb_db_sqlite.py:22-52]()

---

## 2. Storage Layer and Indexing Mechanics

### Vector Index (`FaissVecDB`)
The `FaissVecDB` class [astrbot/core/db/vec_db/faiss_impl/vec_db.py:15]() implements the `BaseVecDB` interface, providing a high-performance vector search engine using the FAISS library. It manages the vector index file (`index.faiss`) via `EmbeddingStorage` and the local document chunk database (`doc.db`) via `DocumentStorage`.

*   **Embedding Generation**: Uses an `EmbeddingProvider` instance to convert text chunks into dense vectors [astrbot/core/db/vec_db/faiss_impl/vec_db.py:49-50]().
*   **Batch Insertion**: Supports `insert_batch` [astrbot/core/db/vec_db/faiss_impl/vec_db.py:59-74]() with task limits, retries, and progress callbacks.
*   **Context Enrichment**: Supports `embedding_contents` [astrbot/core/db/vec_db/faiss_impl/vec_db.py:68]()—enriched text versions used exclusively for vector generation (such as adding heading paths or parent titles) while retaining the original text content for retrieval [astrbot/core/db/vec_db/faiss_impl/vec_db.py:128-134]().
*   **Windows Compatibility**: To circumvent path encoding issues on Windows (non-ASCII paths), `EmbeddingStorage` implements a pure ASCII temporary file bridge via `_safe_temp_dir()` and `_make_temp_file()` before moving the index to its final destination [astrbot/core/db/vec_db/faiss_impl/embedding_storage.py:24-61]() and [astrbot/core/db/vec_db/faiss_impl/embedding_storage.py:106-129]().

### Relational Metadata (`KBSQLiteDatabase`)
The `KBSQLiteDatabase` class [astrbot/core/knowledge_base/kb_db_sqlite.py:22]() manages global knowledge base persistence and document relational metadata via SQLAlchemy and AsyncSession.

*   **Models**: Defined in `astrbot/core/knowledge_base/models.py`, comprising `KnowledgeBase`, `KBDocument`, and `KBMedia` [astrbot/core/knowledge_base/kb_db_sqlite.py:10-16]().
*   **Performance Optimization**: Configures SQLite connections with WAL journal mode, `synchronous=NORMAL`, memory temporary stores, and large memory-mapped I/O (`mmap_size`) [astrbot/core/knowledge_base/kb_db_sqlite.py:72-78]().
*   **Lookup Fallbacks**: Provides robust name-to-UUID resolution via `get_kb_by_name`, matching against human-readable names or falling back to raw UUIDs for backward compatibility [astrbot/core/knowledge_base/kb_mgr.py:148-166]().

Sources: [astrbot/core/db/vec_db/faiss_impl/vec_db.py:15-35](), [astrbot/core/db/vec_db/faiss_impl/embedding_storage.py:19-129](), [astrbot/core/knowledge_base/kb_db_sqlite.py:22-78](), [astrbot/core/knowledge_base/kb_mgr.py:148-166]()

---

## 3. Hybrid Retrieval Pipeline and Rank Fusion

The `RetrievalManager` [astrbot/core/knowledge_base/retrieval/manager.py:37]() executes a multi-stage search process combining dense and sparse retrievers, followed by score normalization, Rank Fusion (RRF), and cross-encoder reranking.

### Diagram: Natural Language to Code Entity Space — Retrieval Flow
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space: Search Phases"]
        Dense["Dense Vector Similarity Search"]
        Sparse["Sparse Keyword BM25 / FTS Search"]
        Fusion["Rank Fusion & Normalization"]
        Rerank["Cross-Encoder Reranking"]
    end

    subgraph CodeEntitySpace["Code Entity Space: Methods and Classes"]
        D_METHOD["RetrievalManager._dense_retrieve<br/>astrbot/core/knowledge_base/retrieval/manager.py:195"]
        S_RETRIEVE["SparseRetriever.retrieve<br/>astrbot/core/knowledge_base/retrieval/sparse_retriever.py:56"]
        FUSION_CLS["RankFusion.fuse<br/>astrbot/core/knowledge_base/retrieval/rank_fusion.py:58"]
        RERANK_METHOD["RetrievalManager._rerank<br/>astrbot/core/knowledge_base/retrieval/manager.py:182"]
    end

    Dense --> D_METHOD
    Sparse --> S_RETRIEVE
    Fusion --> FUSION_CLS
    Rerank --> RERANK_METHOD
```
Sources: [astrbot/core/knowledge_base/retrieval/manager.py:37-193](), [astrbot/core/knowledge_base/retrieval/sparse_retriever.py:56-114](), [astrbot/core/knowledge_base/retrieval/rank_fusion.py:58-205]()

### Retrieval Stages & Rank Fusion Mechanics
1.  **Dense Retrieval**: Executes vector queries across configured collection indexes (`FaissVecDB.retrieve`) [astrbot/core/knowledge_base/retrieval/manager.py:221-223]() to retrieve top-$K$ semantic matches (`top_k_dense`) [astrbot/core/knowledge_base/retrieval/manager.py:100]().
2.  **Sparse Retrieval**: Uses `SparseRetriever` [astrbot/core/knowledge_base/retrieval/sparse_retriever.py:34]() to query FTS5 virtual tables or falls back to `BM25Okapi` tokenized corpuses [astrbot/core/knowledge_base/retrieval/sparse_retriever.py:106-157]() returning top-$K$ keyword matches (`top_k_sparse`) [astrbot/core/knowledge_base/retrieval/manager.py:101]().
3.  **Relative Score Fusion & Min-Max Normalization**: `RankFusion` performs global min-max normalization on dense similarity scores and collection-local normalization on sparse BM25 scores [astrbot/core/knowledge_base/retrieval/rank_fusion.py:111-137]() before combining them using a configurable `dense_weight` factor (default `0.9`) [astrbot/core/knowledge_base/retrieval/rank_fusion.py:35-56]() and [astrbot/core/knowledge_base/retrieval/rank_fusion.py:139-146]().
4.  **Reciprocal Rank Fusion (RRF)**: Computes deterministic RRF scores with smoothing parameter $k=60$ [astrbot/core/knowledge_base/retrieval/rank_fusion.py:38]() as a tie-breaker [astrbot/core/knowledge_base/retrieval/rank_fusion.py:147-154]().
5.  **Diversification and Reranking**: Retains unique text chunks to avoid redundancy [astrbot/core/knowledge_base/retrieval/rank_fusion.py:168-201]() and delegates final selection to an optional `RerankProvider` up to `top_m_final` items [astrbot/core/knowledge_base/retrieval/manager.py:182-193]().

Sources: [astrbot/core/knowledge_base/retrieval/manager.py:64-193](), [astrbot/core/knowledge_base/retrieval/sparse_retriever.py:34-182](), [astrbot/core/knowledge_base/retrieval/rank_fusion.py:26-205](), [tests/unit/test_rank_fusion.py:52-166]()

---

## 4. Document Processing, Chunking, and Ingestion

The `KBHelper` class manages document ingestion, parsing, chunking, and repair workflows.

*   **Document Parsers**: Selects appropriate parsers (`select_parser`) for file formats such as PDF, Markdown, and URL text extracts [astrbot/core/knowledge_base/kb_helper.py:28-29]().
*   **Chunking Strategy**: Employs `RecursiveCharacterChunker` to split raw text into configured chunk sizes and overlaps [astrbot/core/knowledge_base/kb_mgr.py:10,21]() and [astrbot/core/knowledge_base/kb_mgr.py:114-115]().
*   **LLM Chunk Repair & Translation**: Optional text cleaning runs through `_repair_and_translate_chunk_with_retry` utilizing `TEXT_REPAIR_SYSTEM_PROMPT` to clean formatting issues or discard invalid segments [astrbot/core/knowledge_base/kb_helper.py:30,66-116]().
*   **Rate Limiting**: Ingestion pipelines incorporate a token-bucket `RateLimiter` to protect upstream model providers from rate exhaustion during bulk operations [astrbot/core/knowledge_base/kb_helper.py:36-64]().

Sources: [astrbot/core/knowledge_base/kb_helper.py:23-148](), [astrbot/core/knowledge_base/kb_mgr.py:10-21]()

---

## 5. Alkaid UI and Dashboard Integration

The Alkaid dashboard provides web interfaces for configuring and monitoring knowledge bases.

| UI Component | File Path | Primary Functionality |
| :--- | :--- | :--- |
| `KnowledgeBase.vue` | `dashboard/src/views/alkaid/KnowledgeBase.vue` | Main landing interface, plugin installation status checks, collection card grid, and creation dialogs with model selectors [dashboard/src/views/alkaid/KnowledgeBase.vue:10-118]() |
| `KBList.vue` | `dashboard/src/views/knowledge-base/KBList.vue` | Collection listing, document/chunk statistics, initialization error reporting, and CRUD actions [dashboard/src/views/knowledge-base/KBList.vue:17-90]() |
| `DocumentsTab.vue` | `dashboard/src/views/knowledge-base/components/DocumentsTab.vue` | Document management, multi-file upload drag-and-drop zones, upload progress tracking, and Tavily-backed URL ingestion [dashboard/src/views/knowledge-base/components/DocumentsTab.vue:5-136]() |

Sources: [dashboard/src/views/alkaid/KnowledgeBase.vue:1-118](), [dashboard/src/views/knowledge-base/KBList.vue:1-90](), [dashboard/src/views/knowledge-base/components/DocumentsTab.vue:1-136]()

---

# Page: Persona System

# Persona System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/context/compressor.py](astrbot/core/agent/context/compressor.py)
- [astrbot/core/agent/context/config.py](astrbot/core/agent/context/config.py)
- [astrbot/core/agent/context/manager.py](astrbot/core/agent/context/manager.py)
- [astrbot/core/agent/context/round_utils.py](astrbot/core/agent/context/round_utils.py)
- [astrbot/core/agent/message.py](astrbot/core/agent/message.py)
- [astrbot/core/db/migration/migra_3_to_4.py](astrbot/core/db/migration/migra_3_to_4.py)
- [astrbot/core/persona_mgr.py](astrbot/core/persona_mgr.py)
- [astrbot/core/pipeline/process_stage/follow_up.py](astrbot/core/pipeline/process_stage/follow_up.py)
- [astrbot/core/utils/active_event_registry.py](astrbot/core/utils/active_event_registry.py)
- [dashboard/src/components/folder/BaseFolderCard.vue](dashboard/src/components/folder/BaseFolderCard.vue)
- [dashboard/src/components/shared/PersonaForm.vue](dashboard/src/components/shared/PersonaForm.vue)
- [dashboard/src/i18n/locales/en-US/features/persona.json](dashboard/src/i18n/locales/en-US/features/persona.json)
- [dashboard/src/i18n/locales/ru-RU/features/persona.json](dashboard/src/i18n/locales/ru-RU/features/persona.json)
- [dashboard/src/i18n/locales/zh-CN/features/persona.json](dashboard/src/i18n/locales/zh-CN/features/persona.json)
- [dashboard/src/views/PersonaPage.vue](dashboard/src/views/PersonaPage.vue)
- [dashboard/src/views/persona/PersonaCard.vue](dashboard/src/views/persona/PersonaCard.vue)
- [dashboard/src/views/persona/PersonaManager.vue](dashboard/src/views/persona/PersonaManager.vue)
- [tests/agent/test_context_manager.py](tests/agent/test_context_manager.py)
- [tests/test_conversation_checkpoint.py](tests/test_conversation_checkpoint.py)
- [tests/unit/test_active_event_registry.py](tests/unit/test_active_event_registry.py)

</details>



## Purpose and Scope

The Persona System enables AstrBot to adopt different personalities, behaviors, and response styles by configuring customizable character profiles. Each persona defines the bot's system prompts, error messages, and behavioral characteristics, allowing a single bot instance to serve different roles or use cases. This system supports hierarchical organization via folders, granular tool/skill filtering, and integration with the Agent and Skills systems to provide a tailored AI experience [astrbot/core/persona_mgr.py:9-34](), [dashboard/src/components/shared/PersonaForm.vue:33-80]().

As of recent updates, the system includes persona portability through import and export functionality, allowing users to share and backup character configurations via the dashboard [dashboard/src/views/persona/PersonaManager.vue:33-57](), [dashboard/src/views/persona/PersonaCard.vue:201-223]().

---

## Persona Concept and Architecture

A **persona** in AstrBot is a data entity that defines the AI's identity and operational constraints. It is managed via the dashboard and persisted through the database layer using the `PersonaManager` class [astrbot/core/persona_mgr.py:22-25]().

### Core Data Structures
The system uses several key classes and types for persona management:
- **Personality (PO)**: The internal representation of a persona's behavioral data, including `prompt`, `name`, `begin_dialogs`, `tools`, `skills`, and `custom_error_message` [astrbot/core/db/po.py:9-19]().
- **PersonaManager**: The central controller responsible for resolving which persona applies to a given session, managing CRUD operations, and handling v3 persona data resolution [astrbot/core/persona_mgr.py:22-82]().
- **DEFAULT_PERSONALITY**: A hardcoded fallback `Personality` instance used when no specific identity is configured [astrbot/core/persona_mgr.py:9-19]().

### Natural Language to Code Mapping
The following diagram bridges the conceptual "Persona" with the internal code entities and dashboard components.

**Diagram: Persona Entity Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_UI_Space"
        UIPersona["UI Persona Card"] -- "PersonaCard.vue" --> PersonaItem["Persona Entity"]
        UIFolder["UI Folder"] -- "FolderCard.vue" --> FolderItem["Folder Entity"]
        UIPrompt["System Prompt"] -- "PersonaForm.vue" --> PromptInput["system_prompt"]
    end

    subgraph "Code_Entity_Space"
        PersonaAPI["personaApi (dashboard/src/api/v1/index.ts)"] -- "Requests" --> PersonaMgr["PersonaManager (astrbot/core/persona_mgr.py)"]
        PersonaMgr -- "DB Access" --> BaseDatabase["BaseDatabase (astrbot/core/db/__init__.py)"]
        PersonaForm["PersonaForm.vue"] -- "Updates" --> PersonaPO["Personality PO (astrbot/core/db/po.py)"]
        PersonaMgr -- "Resolves" --> Personality["Personality (astrbot/core/db/po.py)"]
    end

    UIPersona --> PersonaAPI
    UIFolder --> PersonaAPI
    UIPrompt --> PersonaForm
    PersonaAPI --> PersonaMgr
    PersonaMgr --> Personality
```
Sources: [astrbot/core/persona_mgr.py:22-34](), [astrbot/core/db/po.py:9-19](), [dashboard/src/views/persona/PersonaCard.vue:2-10](), [dashboard/src/components/shared/PersonaForm.vue:33-50]()

---

## Persona Configuration and Tools

Personas are configured through the `PersonaForm` component, which provides detailed control over the AI's behavior and available capabilities [dashboard/src/components/shared/PersonaForm.vue:8-80]().

### Technical Attributes
| Field | Code Reference | Description |
| :--- | :--- | :--- |
| **Persona ID** | `personaForm.persona_id` | Unique identifier; immutable during editing [dashboard/src/components/shared/PersonaForm.vue:33-41](). |
| **System Prompt** | `personaForm.system_prompt` | The core behavioral instructions for the LLM [dashboard/src/components/shared/PersonaForm.vue:43-50](). |
| **Custom Error** | `personaForm.custom_error_message` | Optional override for LLM request failures [dashboard/src/components/shared/PersonaForm.vue:52-61](). |
| **Begin Dialogs** | `personaForm.begin_dialogs` | Pre-set conversation pairs (Few-shot prompting) [dashboard/src/components/shared/PersonaForm.vue:107-121](). |
| **Tool Filter** | `personaForm.tools` | A whitelist of allowed tool names. `None` allows all [astrbot/core/persona_mgr.py:157-161](). |
| **Skill Filter** | `personaForm.skills` | A whitelist of allowed Skills. `None` allows all [astrbot/core/persona_mgr.py:158-161](). |

### Tool and Skill Integration
The Persona System allows fine-grained filtering via `PersonaCapabilitiesEditor` [dashboard/src/components/shared/PersonaForm.vue:72-79]().
- **Tool Selection**: In the UI, if `persona.tools` is `null`, the persona is treated as having all tools available [dashboard/src/views/persona/PersonaCard.vue:77-84](). In the backend, `PersonaManager.update_persona` treats `None` as "use all" and an empty list as "none" [astrbot/core/persona_mgr.py:157-161]().
- **Skill Selection**: Similarly, `persona.skills === null` indicates all skills are available [dashboard/src/views/persona/PersonaCard.vue:95-102]().

Sources: [astrbot/core/persona_mgr.py:152-178](), [dashboard/src/components/shared/PersonaForm.vue:33-143](), [dashboard/src/views/persona/PersonaCard.vue:76-111](), [dashboard/src/i18n/locales/zh-CN/features/persona.json:32-60]()

---

## Management and Resolution

Personas are organized using a hierarchical folder system managed by `PersonaManager` and visualized via `PersonaManager.vue` [astrbot/core/persona_mgr.py:22-34](), [dashboard/src/views/persona/PersonaManager.vue:67-84]().

### Persona Resolution Logic
The `PersonaManager.resolve_selected_persona` method determines which identity the bot assumes for a specific message [astrbot/core/persona_mgr.py:83-99]().
1. **Force Applied**: Checks if a specific `persona_id` is forced via `session_service_config` in `SharedPreferences` [astrbot/core/persona_mgr.py:100-112]().
2. **Conversation Setting**: If not forced, it uses the `conversation_persona_id` linked to the current chat history [astrbot/core/persona_mgr.py:113-116]().
3. **Provider Default**: Falls back to the default persona defined in the configuration [astrbot/core/persona_mgr.py:117-126]().
4. **WebChat Special**: If the platform is `webchat` and no persona is found, it defaults to `_chatui_default_` [astrbot/core/persona_mgr.py:132-136]().

### Import and Export
Personas can be ported between instances using the dashboard actions [dashboard/src/views/persona/PersonaManager.vue:33-37](), [dashboard/src/views/persona/PersonaCard.vue:44-49]().
- **Export**: The export action generates a JSON file containing `persona_id`, `system_prompt`, and `begin_dialogs` [dashboard/src/views/persona/PersonaCard.vue:201-223](). Tool and skill configurations are excluded to prevent environment mismatches [dashboard/src/i18n/locales/zh-CN/features/persona.json:92-92]().
- **Import**: `PersonaManager.vue` handles file uploads via `handleImportFile`, validating JSON structures and managing ID collisions [dashboard/src/views/persona/PersonaManager.vue:50-57](), [dashboard/src/i18n/locales/zh-CN/features/persona.json:95-99]().

**Diagram: Persona Resolution and Message Context**
```mermaid
sequenceDiagram
    participant P as "ProcessStage (astrbot/core/pipeline/stages/process_stage.py)"
    participant PM as "PersonaManager (astrbot/core/persona_mgr.py)"
    participant ACM as "AstrBotConfigManager (astrbot/core/astrbot_config_mgr.py)"
    participant SP as "SharedPreferences (astrbot/core/shared_prefs.py)"
    participant CONV as "ConversationManager (astrbot/core/conversation.py)"

    P->>PM: "resolve_selected_persona(umo, conversation_persona_id, platform_name, ...)"
    PM->>SP: "get_async(scope='umo', scope_id=umo, key='session_service_config')"
    alt "force_applied_persona_id exists"
        PM-->>P: "Return force_applied_persona_id"
    else "No force_applied_persona_id"
        alt "conversation_persona_id is not None and not '[%None]'"
            PM-->>P: "Return conversation_persona_id"
        else "conversation_persona_id is None or '[%None]'"
            PM->>ACM: "get_conf(umo)"
            ACM-->>PM: "cfg"
            PM->>PM: "Extract default persona_id from cfg.agent_runner"
            alt "platform_name == 'webchat' and persona not found and persona_id != '[%None]'"
                PM-->>P: "Return '_chatui_default_'"
            else
                PM-->>P: "Return resolved persona_id (or 'default')"
            end
        end
    end
```
Sources: [astrbot/core/persona_mgr.py:83-142](), [dashboard/src/views/persona/PersonaManager.vue:50-57](), [dashboard/src/views/persona/PersonaCard.vue:201-223]()

---

## Localization and UI Components

The Persona System UI is built with Vue 3 and Vuetify, featuring full internationalization support [dashboard/src/views/persona/PersonaCard.vue:128-161](), [dashboard/src/i18n/locales/zh-CN/features/persona.json:1-160]().

### Key UI Components
- **PersonaCard**: Displays metadata (tools/skills count) and provides context menus for edit, move, delete, and export [dashboard/src/views/persona/PersonaCard.vue:2-118]().
- **PersonaForm**: A complex dialog containing text fields for prompts and nested capability editors [dashboard/src/components/shared/PersonaForm.vue:2-174]().
- **PersonaSelector**: Allows selecting a persona across folder hierarchies using `BaseFolderItemSelector` [dashboard/src/components/shared/PersonaSelector.vue:2-20]().

### Localization
Localization keys are partitioned into `features/persona` for the management interface [dashboard/src/i18n/locales/zh-CN/features/persona.json:1-160]().

Sources: [dashboard/src/views/persona/PersonaCard.vue:2-118](), [dashboard/src/components/shared/PersonaForm.vue:2-174](), [dashboard/src/components/shared/PersonaSelector.vue:2-20](), [dashboard/src/i18n/locales/zh-CN/features/persona.json:1-160]()

---

# Page: Session Management and UMOP Routing

# Session Management and UMOP Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/db/migration/sqlite_v3.py](astrbot/core/db/migration/sqlite_v3.py)
- [astrbot/core/pipeline/context.py](astrbot/core/pipeline/context.py)
- [astrbot/core/pipeline/session_status_check/stage.py](astrbot/core/pipeline/session_status_check/stage.py)
- [astrbot/core/pipeline/waking_check/umo_auto_name.py](astrbot/core/pipeline/waking_check/umo_auto_name.py)
- [astrbot/core/platform/sources/discord/client.py](astrbot/core/platform/sources/discord/client.py)
- [astrbot/core/platform/sources/discord/components.py](astrbot/core/platform/sources/discord/components.py)
- [astrbot/core/platform/sources/discord/discord_platform_adapter.py](astrbot/core/platform/sources/discord/discord_platform_adapter.py)
- [astrbot/core/platform/sources/discord/discord_platform_event.py](astrbot/core/platform/sources/discord/discord_platform_event.py)
- [astrbot/core/platform/sources/slack/slack_adapter.py](astrbot/core/platform/sources/slack/slack_adapter.py)
- [astrbot/core/platform/sources/slack/slack_event.py](astrbot/core/platform/sources/slack/slack_event.py)
- [astrbot/core/star/session_llm_manager.py](astrbot/core/star/session_llm_manager.py)
- [astrbot/core/star/session_plugin_manager.py](astrbot/core/star/session_plugin_manager.py)
- [astrbot/core/umo_alias.py](astrbot/core/umo_alias.py)
- [dashboard/src/i18n/locales/en-US/features/session-management.json](dashboard/src/i18n/locales/en-US/features/session-management.json)
- [dashboard/src/i18n/locales/zh-CN/features/session-management.json](dashboard/src/i18n/locales/zh-CN/features/session-management.json)
- [dashboard/src/views/SessionManagementPage.vue](dashboard/src/views/SessionManagementPage.vue)
- [tests/test_discord_adapter.py](tests/test_discord_adapter.py)
- [tests/test_umo_alias.py](tests/test_umo_alias.py)

</details>



This page documents AstrBot's session management system and the UMOP (Unified Message Origin Platform) routing mechanism. These systems provide the foundation for session isolation, per-user configurations, and unified message handling across diverse messaging platforms.

---

## 1. UMOP Concept and Structure

**UMOP (Unified Message Origin)** is a unique string identifier used by AstrBot to represent a specific conversation context. It abstracts platform-specific details into a standardized format used for database lookups, configuration routing, and session tracking.

### UMOP Format Specification
The standard UMOP string follows this pattern:
`{platform_id}:{message_type}:{session_id}`

| Component | Description | Example |
|-----------|-------------|---------|
| `platform_id` | The unique ID of the platform adapter instance. | `webchat`, `aiocqhttp_1` |
| `message_type` | The category of the message (from `MessageType` enum). | `FriendMessage`, `GroupMessage` |
| `session_id` | The platform-specific identifier for the chat. | `123456789` (QQ Group), `webchat!admin!uuid` |

In the dashboard's WebChat implementation, the `sessionKey` within the UMOP is constructed as `${platformId}!${username}!${sessionId}` to ensure multi-user isolation on the same platform instance [dashboard/src/utils/chatConfigBinding.ts:48-60]().

Sources: [astrbot/core/platform/astr_message_event.py:104-106](), [dashboard/src/i18n/locales/zh-CN/features/session-management.json:39](), [dashboard/src/i18n/locales/zh-CN/features/session-management.json:52]()

### UMOP Aliases and Display Names
AstrBot allows for custom naming of UMOs, which are stored as `UmoAlias` objects in the database [astrbot/core/umo_alias.py:3](). These aliases provide more human-readable names for sessions in the dashboard and logs.

-   `auto_name`: An automatically generated name for the session, typically derived from the group name or sender's name [astrbot/core/umo_alias.py:24-51]().
-   `user_alias`: A custom name set by the user, which takes precedence over `auto_name` [astrbot/core/umo_alias.py:54-59]().

The `normalize_umo_name` function ensures names are trimmed and truncated to `MAX_UMO_NAME_LENGTH` (255 characters) [astrbot/core/umo_alias.py:8-11](). The `get_umo_display_name` function determines the effective display name, prioritizing `user_alias` over `auto_name` [astrbot/core/umo_alias.py:54-59]().

The `NameCommand` (`/name`) allows users to set or view the alias for the current session [tests/test_umo_alias.py:161-174]().

Sources: [astrbot/core/umo_alias.py:3-79](), [tests/test_umo_alias.py:38-136](), [tests/test_umo_alias.py:161-174]()

---

## 2. Session Isolation and Persistence

AstrBot maintains session state and configuration preferences at the UMOP level. This allows the bot to behave differently (different models, different plugins) for different users or groups.

### Data Flow: From Event to Session
When a platform adapter receives a raw message, it is encapsulated in an `AstrMessageEvent` [astrbot/core/platform/astr_message_event.py:35-42](). The `unified_msg_origin` property of this event is used to query session-specific settings from the database via the `SessionServiceManager` and the underlying `sp` (SharedPreferences) instance [astrbot/core/star/session_llm_manager.py:26-31]().

Title: "Message Event to Session Persistence Flow"
```mermaid
sequenceDiagram
    participant E as "AstrMessageEvent [astrbot/core/platform/astr_message_event.py]"
    participant SSM as "SessionServiceManager [astrbot/core/star/session_llm_manager.py]"
    participant SP as "SharedPreferences [astrbot/core/utils/shared_preferences.py]"

    Note over E: "Event carries unified_msg_origin (UMO)"
    E->>SSM: "is_llm_enabled_for_session(session_id) [astrbot/core/star/session_llm_manager.py:15]"
    SSM->>SP: "get_async(scope='umo', scope_id=session_id, key='session_service_config') [astrbot/core/star/session_llm_manager.py:26]"
    Note over SP: "Queries database for UMO scope via db_helper"
    SP-->>SSM: "Configuration Value (dict)"
    SSM-->>E: "Boolean Status"
```

Sources: [astrbot/core/platform/astr_message_event.py:104-113](), [astrbot/core/star/session_llm_manager.py:15-39](), [astrbot/core/utils/shared_preferences.py:29-50]()

### Per-Session Configurations (Custom Rules)
The system supports "Custom Rules" for specific sessions, which take priority over global settings [dashboard/src/i18n/locales/en-US/features/session-management.json:3](). These are stored in the database with a scope of `umo`.

Key configuration domains managed per-session include:
1.  **Service Config**: `session_service_config`. Managed by `SessionServiceManager`, it includes enablement of LLM/TTS, session-wide enablement, and custom session notes/names [astrbot/core/star/session_llm_manager.py:26-31](), [astrbot/core/star/session_llm_manager.py:173-186]().
2.  **Plugin Config**: `session_plugin_config`. Defines the specific plugin set disabled for the UMOP [astrbot/core/star/session_plugin_manager.py:26-32]().
3.  **Provider Selection**: Overriding global providers for CHAT, STT, or TTS [dashboard/src/i18n/locales/en-US/features/session-management.json:66-71]().
4.  **Knowledge Base (KB)**: `kb_config` to link specific knowledge bases and set Top K/Rerank parameters for a session [dashboard/src/i18n/locales/en-US/features/session-management.json:82-87]().

Sources: [dashboard/src/views/SessionManagementPage.vue:70-83](), [astrbot/core/star/session_llm_manager.py:26-31](), [dashboard/src/i18n/locales/en-US/features/session-management.json:59-88](), [astrbot/core/star/session_plugin_manager.py:26-32]()

---

## 3. Config Profile Routing

Beyond individual field overrides, AstrBot supports routing entire configuration profiles (Config Profiles) to specific UMOP patterns.

### UmopConfigRouter
The `UmopConfigRouter` (referenced in `AstrBotConfigManager` as `ucr`) manages the mapping between UMOP patterns and configuration profile IDs [astrbot/core/astrbot_config_mgr.py:38](). It allows for dynamic selection of an `AstrBotConfig` instance based on the incoming `unified_msg_origin` [astrbot/core/astrbot_config_mgr.py:152-165]().

Patterns support wildcards:
- `webchat:*:*` matches all messages from the WebChat platform.
- `*:GroupMessage:*` matches all group messages across all platforms.

In the dashboard, the `ConfigSelector.vue` component facilitates this by allowing users to bind a specific `config_id` to a UMOP via `configRouteApi.upsert` [dashboard/src/components/chat/ConfigSelector.vue:204-208]().

Sources: [astrbot/core/astrbot_config_mgr.py:38](), [astrbot/core/astrbot_config_mgr.py:152-165](), [dashboard/src/components/chat/ConfigSelector.vue:204-208]()

### Configuration Resolution Flow
When a message arrives, the `AstrBotConfigManager` uses the `UmopConfigRouter` to determine which `AstrBotConfig` instance should be used for processing. This allows for a hierarchical configuration system where specific UMOs can override or inherit settings from broader configuration profiles.

Title: "Configuration Resolution Diagram"
```mermaid
graph TD
    A["IncomingMessageEvent"] --> B["ExtractUMO"]
    B --> C["AstrBotConfigManager.get_conf(umo) [astrbot/core/astrbot_config_mgr.py:152]"]
    C --> D["UmopConfigRouter.get_conf_id_for_umop(umo) [astrbot/core/astrbot_config_mgr.py:121]"]
    D -- "ConfigID" --> E["LookupAstrBotConfigInstance"]
    D -- "NoSpecificRule" --> F["DefaultAstrBotConfig"]
    E --> G["ReturnSpecificAstrBotConfig"]
    F --> G
    G --> H["PipelineContext.astrbot_config [astrbot/core/pipeline/context.py:19]"]
    H --> I["MessageProcessingPipeline"]
```

Sources: [astrbot/core/astrbot_config_mgr.py:152-165](), [astrbot/core/astrbot_config_mgr.py:121](), [astrbot/core/pipeline/context.py:19]()

---

## 4. Session Status and Service Check

### Pipeline Enforcement
The `SessionStatusCheckStage` is a mandatory stage in the message processing pipeline [astrbot/core/pipeline/session_status_check/stage.py:12](). It uses `SessionServiceManager.is_session_enabled` to verify if the incoming UMOP is active [astrbot/core/pipeline/session_status_check/stage.py:24](). If disabled, it calls `event.stop_event()` to prevent further processing [astrbot/core/pipeline/session_status_check/stage.py:40]().

### LLM and TTS Gating
The `AgentRequestSubStage` checks `should_process_llm_request` before invoking AI agents [astrbot/core/pipeline/process_stage/method/agent_request.py:43-47](). Similarly, `SessionServiceManager` provides `should_process_tts_request` to gate voice synthesis [astrbot/core/star/session_llm_manager.py:144-155]().

Sources: [astrbot/core/star/session_llm_manager.py:68-79](), [astrbot/core/pipeline/session_status_check/stage.py:23-40](), [astrbot/core/pipeline/process_stage/method/agent_request.py:43-47](), [astrbot/core/star/session_llm_manager.py:144-155]()

### Session Plugin Management
The `SessionPluginManager` allows for granular control over which plugins are active in a specific UMOP [astrbot/core/star/session_plugin_manager.py:11-14](). The pipeline uses `filter_handlers_by_session` to remove event handlers belonging to disabled plugins before they are executed [astrbot/core/star/session_plugin_manager.py:49-53](). It specifically skips filtering for system-reserved plugins to ensure core functionality remains available [astrbot/core/star/session_plugin_manager.py:86-88]().

Sources: [astrbot/core/star/session_plugin_manager.py:49-102]()

---

## 5. Session Management Dashboard

The dashboard provides a dedicated UI for managing these rules and routing. The `SessionManagementPage.vue` component [dashboard/src/views/SessionManagementPage.vue:1-163]() displays a table of UMOs with their associated custom rules. It allows users to:
-   View `umo_info` including platform, message type, session ID, auto-generated name, and user alias [dashboard/src/views/SessionManagementPage.vue:51-64]().
-   See an overview of configured rules (Service, Plugin, KB, Provider) [dashboard/src/views/SessionManagementPage.vue:68-82]().
-   Edit individual rules or delete all rules for a UMO [dashboard/src/views/SessionManagementPage.vue:86-94]().
-   Perform batch operations to modify LLM/TTS status or chat/TTS providers for multiple sessions [dashboard/src/views/SessionManagementPage.vue:117-163]().

Title: "Dashboard Session Management Architecture"
```mermaid
graph TD
    UI["SessionManagementPage.vue [dashboard/src/views/SessionManagementPage.vue]"] -->| "umo_info" | UMOD["UmoDisplayComponent [dashboard/src/views/SessionManagementPage.vue:53]"]
    UI -->| "rules_overview" | CHIPS["RuleTypeChips [dashboard/src/views/SessionManagementPage.vue:69]"]
    
    subgraph "Session Rule Scopes (sp.put_async)"
        R1["session_service_config [astrbot/core/star/session_llm_manager.py:29]"]
        R2["session_plugin_config [astrbot/core/star/session_plugin_manager.py:29]"]
        R3["kb_config [dashboard/src/i18n/locales/en-US/features/session-management.json:82]"]
    end
    
    subgraph "Routing System"
        RT["UmopConfigRouter [astrbot/core/astrbot_config_mgr.py:38]"]
        CS["ConfigSelector.vue [dashboard/src/components/chat/ConfigSelector.vue]"]
    end

    UI -.->| "CRUD" | R1 & R2 & R3
    CS -.->| "UpsertPatternMapping" | RT
```

Sources: [dashboard/src/views/SessionManagementPage.vue:1-163](), [dashboard/src/views/SessionManagementPage.vue:36-83](), [dashboard/src/i18n/locales/en-US/features/session-management.json:60-87](), [astrbot/core/star/session_llm_manager.py:29](), [astrbot/core/astrbot_config_mgr.py:38](), [dashboard/src/components/chat/ConfigSelector.vue:181-193]()

---

## 6. Key Classes and Functions

| Entity | File Path | Role |
|--------|-----------|------|
| `SessionServiceManager` | `astrbot/core/star/session_llm_manager.py` | Logic for checking LLM/TTS/Session status per UMOP [astrbot/core/star/session_llm_manager.py:7-8](). |
| `SessionPluginManager` | `astrbot/core/star/session_plugin_manager.py` | Manages plugin enablement/disablement on a per-session basis [astrbot/core/star/session_plugin_manager.py:7-8](). |
| `SharedPreferences` | `astrbot/core/utils/shared_preferences.py` | Core persistence layer for UMO-scoped configurations [astrbot/core/utils/shared_preferences.py:29](). |
| `SessionStatusCheckStage` | `astrbot/core/pipeline/session_status_check/stage.py` | Pipeline stage that stops events for disabled sessions [astrbot/core/pipeline/session_status_check/stage.py:12](). |
| `UmopConfigRouter` | `astrbot/core/umop_config_router.py` | Service that manages the mapping of UMOP patterns to Config Profiles [astrbot/core/astrbot_config_mgr.py:38](). |
| `AstrBotConfigManager` | `astrbot/core/astrbot_config_mgr.py` | Manages loading and retrieving `AstrBotConfig` instances based on UMOs and `UmopConfigRouter` [astrbot/core/astrbot_config_mgr.py:32](). |
| `AstrMessageEvent` | `astrbot/core/platform/astr_message_event.py` | The core event object carrying `unified_msg_origin` [astrbot/core/platform/astr_message_event.py:35](). |
| `UmoAlias` | `astrbot/core/db/po.py` | Database model for storing UMOP aliases (auto-name and user-alias) [astrbot/core/umo_alias.py:3](). |
| `SessionManagementPage.vue` | `dashboard/src/views/SessionManagementPage.vue` | Vue component for the dashboard's session management UI [dashboard/src/views/SessionManagementPage.vue:1-163](). |

Sources: [astrbot/core/platform/astr_message_event.py:35-106](), [astrbot/core/star/session_llm_manager.py:7-186](), [astrbot/core/star/session_plugin_manager.py:7-102](), [dashboard/src/views/SessionManagementPage.vue:1-163](), [astrbot/core/pipeline/session_status_check/stage.py:12-40](), [astrbot/core/astrbot_config_mgr.py:32-39](), [astrbot/core/umo_alias.py:3]()

---

# Page: Update and Migration System

# Update and Migration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/cli/commands/cmd_init.py](astrbot/cli/commands/cmd_init.py)
- [astrbot/core/dashboard_assets.py](astrbot/core/dashboard_assets.py)
- [astrbot/core/db/migration/migra_webchat_session.py](astrbot/core/db/migration/migra_webchat_session.py)
- [astrbot/core/desktop_runtime.py](astrbot/core/desktop_runtime.py)
- [astrbot/core/updater.py](astrbot/core/updater.py)
- [astrbot/core/utils/io.py](astrbot/core/utils/io.py)
- [astrbot/dashboard/api/app.py](astrbot/dashboard/api/app.py)
- [astrbot/dashboard/api/auth.py](astrbot/dashboard/api/auth.py)
- [astrbot/dashboard/api/static_files.py](astrbot/dashboard/api/static_files.py)
- [astrbot/dashboard/api/updates.py](astrbot/dashboard/api/updates.py)
- [astrbot/dashboard/server.py](astrbot/dashboard/server.py)
- [astrbot/dashboard/services/auth_service.py](astrbot/dashboard/services/auth_service.py)
- [astrbot/dashboard/services/stat_service.py](astrbot/dashboard/services/stat_service.py)
- [astrbot/dashboard/services/static_file_service.py](astrbot/dashboard/services/static_file_service.py)
- [astrbot/dashboard/services/update_service.py](astrbot/dashboard/services/update_service.py)
- [main.py](main.py)
- [tests/test_cli_init.py](tests/test_cli_init.py)
- [tests/test_dashboard.py](tests/test_dashboard.py)
- [tests/test_desktop_runtime.py](tests/test_desktop_runtime.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_updater_socks.py](tests/test_updater_socks.py)
- [tests/unit/test_dashboard_dist_resolution.py](tests/unit/test_dashboard_dist_resolution.py)
- [tests/unit/test_stat_service.py](tests/unit/test_stat_service.py)

</details>



## Purpose and Scope

The Update and Migration System manages version upgrades, data schema migrations, and backup/restore operations for AstrBot. This system handles three primary update workflows: **AstrBot Core updates** (Python backend), **Dashboard updates** (Vue.js frontend), and **Plugin updates** (extensions). It also manages **database migrations** when schema changes occur between versions and provides a robust **backup and restore** mechanism for disaster recovery and environment migration.

The system includes a safer updater architecture with enhanced package and metadata verification to ensure integrity during the update process.

Sources: [astrbot/dashboard/services/update_service.py:43-61](), [astrbot/core/backup/importer.py:1-8]()

---

## System Architecture Overview

The update and migration system follows a layered architecture with API routes, specialized services, and UI components coordinating version checks, file operations, and system restarts.

### Component Relationships and Code Mapping

The following diagram bridges natural language functional concepts to concrete code entities in the AstrBot codebase:

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_ASSET["Dashboard Asset Resolution"]
        NL_UPDATE["Core & Plugin Updating"]
        NL_MIGRATE["Database Schema Migration"]
        NL_BACKUP["Backup & Restore"]
    end

    subgraph "Code Entity Space"
        CE_ASSET["resolve_dashboard_dist()<br/>astrbot/core/dashboard_assets.py"]
        CE_STAT["StatService<br/>astrbot/dashboard/services/stat_service.py"]
        CE_UPDATE["UpdateService<br/>astrbot/dashboard/services/update_service.py"]
        CE_UPDATER["AstrBotUpdater<br/>astrbot/core/updater.py"]
        CE_MIGRATE["migrate_webchat_session()<br/>astrbot/core/db/migration/migra_webchat_session.py"]
        CE_IMPORTER["AstrBotImporter<br/>astrbot/core/backup/importer.py"]
    end

    NL_ASSET --> CE_ASSET
    NL_ASSET --> CE_STAT
    NL_UPDATE --> CE_UPDATE
    NL_UPDATE --> CE_UPDATER
    NL_MIGRATE --> CE_MIGRATE
    NL_BACKUP --> CE_IMPORTER
```

Sources: [astrbot/dashboard/services/update_service.py:43-61](), [astrbot/core/dashboard_assets.py:179-201](), [astrbot/dashboard/services/stat_service.py:102-128]()

---

## Version Management and Dashboard Asset Resolution

### Version Constants and Storage

AstrBot maintains version information across different layers to ensure the UI and Backend are in sync:

| Component | Storage Location | Format |
|-----------|------------------|--------|
| Core Version | `astrbot/core/config/default.py` `VERSION` constant | String (e.g., `"v4.27.0"`) |
| Code Version | `astrbot/__init__.py` `__version__` | Read via AST in `StatService` [astrbot/dashboard/services/stat_service.py:143-166]() |
| Dashboard Version | `get_dashboard_version()` | Read from `dist/version` or package assets [astrbot/core/dashboard_assets.py:23-38]() |

Sources: [astrbot/dashboard/services/stat_service.py:102-128](), [astrbot/core/dashboard_assets.py:23-38]()

### Dashboard Asset Verification and Compatibility

During startup (`main.py`), AstrBot verifies and repairs dashboard static files by calling `check_dashboard_files()` [main.py:87-128](). This delegates to `AstrBotUpdater().ensure_dashboard()` and `resolve_dashboard_dist()` [astrbot/core/dashboard_assets.py:179-201]() to check if the served distribution matches the core version using `_is_dist_compatible()` [astrbot/core/dashboard_assets.py:98-111]().

Sources: [main.py:87-128](), [astrbot/core/dashboard_assets.py:71-111](), [astrbot/core/dashboard_assets.py:179-201]()

---

## AstrBot Core Update System

### UpdateService and AstrBotUpdater

The `UpdateService` acts as the bridge between the Dashboard API and the low-level `AstrBotUpdater`. It manages asynchronous update tasks and tracks progress using a `progress_id` [astrbot/dashboard/services/update_service.py:120-156]().

**Key Methods in UpdateService:**

| Method | Purpose |
|--------|---------|
| `check_update()` | Compares local versions of Core and Dashboard with remote [astrbot/dashboard/services/update_service.py:74-98]() |
| `update_project()` | Initiates an asynchronous update task `_run_update_project` [astrbot/dashboard/services/update_service.py:120-156]() |
| `get_update_progress()`| Returns the current status and percentage of a running update [astrbot/dashboard/services/update_service.py:63-72]() |

Sources: [astrbot/dashboard/services/update_service.py:63-98](), [astrbot/dashboard/services/update_service.py:120-156]()

### Core Update Execution Flow

The update process involves multiple stages: version checking, asset downloading, metadata verification, file extraction, and optional process rebooting.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Updater as "AstrBotUpdater"
    participant Assets as "astrbot/core/dashboard_assets.py"
    participant Stat as "StatService"

    Main->>Assets: "resolve_dashboard_dist(webui_dir)"
    Assets->>Assets: "_is_dist_compatible(dist_dir, VERSION)"
    alt Incompatible or Missing
        Main->>Updater: "AstrBotUpdater().ensure_dashboard()"
        Updater-->>Main: "Prepared Dashboard Path"
    end
    Main->>Stat: "get_public_versions()"
    Stat-->>Main: "Return Version Payload"
```

Sources: [main.py:112-128](), [astrbot/core/dashboard_assets.py:71-111](), [astrbot/dashboard/services/stat_service.py:129-189]()

---

## Database Migration System

AstrBot uses database migrations to evolve its schema between versions. Migration scripts, such as `migra_webchat_session.py`, execute targeted transformations on tables (e.g., creating `platform_sessions` from `platform_message_history`) [astrbot/core/db/migration/migra_webchat_session.py:1-24](). These scripts run during application startup or update phases to maintain data integrity and ensure alignment with the Object-Relational Mapping (ORM) models.

Database Migration Flow
```mermaid
graph TD
    Start["Application Startup / Update"] --> CheckDB["Check Existing Schema & Version"]
    CheckDB --> NeedMigration{"Schema Evolution Needed?"}
    NeedMigration -- "Yes" --> RunScript["Execute migrate_webchat_session() in migra_webchat_session.py"]
    RunScript --> Commit["Commit Schema & Data Changes"]
    Commit --> Finish["Proceed to Application Initialization"]
    NeedMigration -- "No" --> Finish
```

Sources: [astrbot/core/db/migration/migra_webchat_session.py:1-44]()

---

## Backup and Restore System

AstrBot features a comprehensive backup system that packages the database, configuration, and plugin data into ZIP archives.

### Backup Constants and Directories
The system defines standard entities and directories to be included in backups via `astrbot/core/backup/constants.py`.

| Category | Entities / Paths |
|----------|-------------|
| **Main DB Models** | `platform_stats`, `conversations`, `personas`, `preferences`, `attachments`, `command_configs`, etc. [astrbot/core/backup/constants.py:43-57]() |
| **Knowledge Base** | `knowledge_bases`, `kb_documents`, `kb_media` [astrbot/core/backup/constants.py:60-64]() |
| **Directories** | `plugins`, `plugin_data`, `config`, `skills`, `webchat`, `t2i_templates`, `temp` [astrbot/core/backup/constants.py:75-83]() |

Sources: [astrbot/core/backup/constants.py:43-83]()

### Restoration Logic (`AstrBotImporter`)
The `AstrBotImporter` handles the restoration of ZIP backups. It performs a "Pre-Check" to ensure version compatibility before proceeding.

1.  **Version Validation**: Extracts the major version and compares it with the current running version. Major version mismatches result in rejection [astrbot/core/backup/importer.py:42-60]().
2.  **Path Safety**: Uses path sanitization to prevent path traversal attacks (CWE-22) during extraction [astrbot/core/backup/importer.py:63-75]().
3.  **Database Replacement**: Clears existing tables defined in `MAIN_DB_MODELS` and inserts data from the backup [astrbot/core/backup/constants.py:43-57]().

Sources: [astrbot/core/backup/importer.py:145-186](), [astrbot/core/backup/constants.py:43-57]()

---

## Desktop Managed Environment

When AstrBot is running as a backend managed by the **AstrBot Desktop** application, internal update and restart mechanisms are restricted to prevent conflicts.

*   **Restart Restriction**: `StatService.restart_core()` raises a `StatServiceError` if `is_desktop_managed_backend()` is true [astrbot/dashboard/services/stat_service.py:68-69]().
*   **Update Restriction**: `UpdateService.update_project()` directs the user to update via the Desktop application instead [astrbot/dashboard/services/update_service.py:121-125]().
*   **Session Auth**: Desktop sessions use a high-entropy secret passed via environment variables for loopback-only authentication [astrbot/core/desktop_runtime.py:18-30]().

Sources: [astrbot/core/desktop_runtime.py:5-30](), [astrbot/dashboard/services/stat_service.py:63-71](), [astrbot/dashboard/services/update_service.py:120-126]()

---

# Page: Cron Job System

# Cron Job System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [astrbot/core/agent/runners/base.py](astrbot/core/agent/runners/base.py)
- [astrbot/core/astr_agent_tool_exec.py](astrbot/core/astr_agent_tool_exec.py)
- [astrbot/core/astr_main_agent.py](astrbot/core/astr_main_agent.py)
- [astrbot/core/config/agent_runner.py](astrbot/core/config/agent_runner.py)
- [astrbot/core/cron/manager.py](astrbot/core/cron/manager.py)
- [astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py](astrbot/core/pipeline/process_stage/method/agent_sub_stages/internal.py)
- [astrbot/core/tools/cron_tools.py](astrbot/core/tools/cron_tools.py)
- [dashboard/src/i18n/locales/en-US/features/cron.json](dashboard/src/i18n/locales/en-US/features/cron.json)
- [dashboard/src/i18n/locales/en-US/features/subagent.json](dashboard/src/i18n/locales/en-US/features/subagent.json)
- [dashboard/src/i18n/locales/ru-RU/features/cron.json](dashboard/src/i18n/locales/ru-RU/features/cron.json)
- [dashboard/src/i18n/locales/zh-CN/features/cron.json](dashboard/src/i18n/locales/zh-CN/features/cron.json)
- [dashboard/src/i18n/locales/zh-CN/features/subagent.json](dashboard/src/i18n/locales/zh-CN/features/subagent.json)
- [dashboard/src/views/CronJobPage.vue](dashboard/src/views/CronJobPage.vue)
- [dashboard/src/views/SubAgentPage.vue](dashboard/src/views/SubAgentPage.vue)
- [tests/unit/test_astr_agent_tool_exec.py](tests/unit/test_astr_agent_tool_exec.py)
- [tests/unit/test_astr_main_agent.py](tests/unit/test_astr_main_agent.py)
- [tests/unit/test_cron_context_compression.py](tests/unit/test_cron_context_compression.py)
- [tests/unit/test_cron_manager.py](tests/unit/test_cron_manager.py)
- [tests/unit/test_cron_tools.py](tests/unit/test_cron_tools.py)

</details>



The Cron Job System in AstrBot provides a robust mechanism for scheduling and executing automated tasks. It integrates `APScheduler` for precise timing and supports both "Basic" developer-defined tasks and "Active Agent" tasks, which allow AI agents to proactively wake up and send messages to specific conversations.

Sources: [astrbot/core/cron/manager.py:9-11](), [astrbot/core/tools/cron_tools.py:54-62]()

## System Architecture

The system is centered around the `CronJobManager` [astrbot/core/cron/manager.py:98](), which coordinates between the persistent database layer, the `AsyncIOScheduler` execution engine [astrbot/core/cron/manager.py:103](), and the AstrBot Event Bus.

### Data Flow and Code Entity Mapping

The following diagram illustrates how natural language scheduling requests (via chat or Dashboard) translate into internal code entities and execution flows, bridging Natural Language Space to Code Entity Space.

**Cron Execution Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        NL[""Remind me to check mail every morning at 8""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        FT["FutureTaskTool [astrbot/core/tools/cron_tools.py]"]
        CJM["CronJobManager [astrbot/core/cron/manager.py]"]
        DB["BaseDatabaseCronJobPO [astrbot/core/db/po.py]"]
        SCHED["AsyncIOScheduler [astrbot/core/cron/manager.py]"]
        EVT["CronMessageEvent [astrbot/core/cron/events.py]"]
    end

    NL -- "LLM Tool Call" --> FT
    FT -- "add_active_job()" --> CJM
    CJM -- "persist" --> DB
    CJM -- "add_job()" --> SCHED
    SCHED -- "On Trigger" --> CJM
    CJM -- "dispatch" --> EVT
    EVT -- "EventBus" --> Pipeline["Message Processing Pipeline"]
```
Sources: [astrbot/core/cron/manager.py:98-103](), [astrbot/core/tools/cron_tools.py:54-62](), [astrbot/core/db/po.py:17-43]()

## Implementation Details

### CronJobManager
The `CronJobManager` [astrbot/core/cron/manager.py:98]() acts as the central orchestrator. It manages the lifecycle of scheduled tasks and ensures synchronization between the database and the in-memory scheduler.

- **Initialization**: Upon `start(ctx)` [astrbot/core/cron/manager.py:110](), it loads all persistent jobs from the database and schedules them [astrbot/core/cron/manager.py:110-120]().
- **Job Types**:
    - **Basic Jobs**: System-level tasks with pre-defined Python handlers registered via `_basic_handlers` [astrbot/core/cron/manager.py:104](). These are typically used by plugins to register background logic [astrbot/core/cron/manager.py:146-171]().
    - **Active Agent Jobs**: Tasks that simulate a user message at a specific time, allowing the agent to "wake up" and process a `note` (instruction) [astrbot/core/cron/manager.py:173-202]().
- **Cron Normalization**: The system includes a utility `_normalize_crontab_day_of_week` [astrbot/core/cron/manager.py:32]() to bridge the gap between standard crontab (where 0 or 7 is Sunday) and APScheduler's numeric requirements (Monday=0) [astrbot/core/cron/manager.py:32-89](). Numeric weekday fields are expanded to weekday names (e.g., "sun", "mon", "tue") to avoid ambiguity [astrbot/core/cron/manager.py:87-89]().
- **Job Execution**: When a job triggers, it constructs a `CronMessageEvent` [astrbot/core/cron/events.py:15]() and dispatches it through the system's `EventBus`. For proactive agents, the `BACKGROUND_TASK_RESULT_WOKE_SYSTEM_PROMPT` is used to guide the LLM's behavior upon awakening [astrbot/core/astr_main_agent_resources.py:21-22]().
- **Timezone Inheritance**: Cron jobs inherit the timezone configured in the AstrBot settings. The `FutureTaskTool` retrieves the timezone from the context configuration using `context.context.context.get_config(umo=...)` when creating an active job [astrbot/core/tools/cron_tools.py:136-141]().

### Proactive Agent Capabilities
The `FutureTaskTool` [astrbot/core/tools/cron_tools.py:54]() allows LLMs to manage their own schedules. It is a built-in tool that exposes the scheduling system to the agent's reasoning loop [astrbot/core/tools/cron_tools.py:54-62](). It supports four actions: `create`, `edit`, `delete`, and `list` [astrbot/core/tools/cron_tools.py:67-71]().

When an agent creates a task, the system captures the `unified_msg_origin` (session) and `sender_id` in the job payload [astrbot/core/tools/cron_tools.py:129-134](). When the task triggers, the `CronJobManager` creates a `CronMessageEvent` that carries this context, effectively "replying" to the original conversation even if the user is offline.

**Entity Association**
| System Name | Code Entity | Description |
| :--- | :--- | :--- |
| **Scheduler Engine** | `AsyncIOScheduler` | The underlying `apscheduler` instance [astrbot/core/cron/manager.py:103]() |
| **Job Record** | `CronJob` | The Persistent Object representing a database row [astrbot/core/db/po.py:17]() |
| **Tool Interface** | `FutureTaskTool` | The `FunctionTool` exposed to LLMs for scheduling [astrbot/core/tools/cron_tools.py:54]() |
| **Wake-up Event** | `CronMessageEvent` | Specialized event type for scheduled triggers [astrbot/core/cron/events.py:15]() |

Sources: [astrbot/core/cron/manager.py:9-11](), [astrbot/core/db/po.py:17-43](), [astrbot/core/tools/cron_tools.py:54-55](), [astrbot/core/cron/events.py:15-15]()

## Dashboard Integration

The Dashboard provides a visual interface for managing these tasks via `CronJobPage.vue`. It supports:
- **Filtering**: By task name, content, or delivery target (UMO) [dashboard/src/views/CronJobPage.vue:58-81]().
- **Quick Actions**: Enabling/disabling tasks, immediate execution ("Run Now"), and deletion [dashboard/src/views/CronJobPage.vue:142-183]().
- **Complex Scheduling**: A form that abstracts cron expressions into "Daily", "Weekly", "Interval", or "One-off" modes [dashboard/src/i18n/locales/en-US/features/cron.json:116-122]().
- **Timezone Visibility**: Displays the effective AstrBot time in settings to help users align their cron schedules [dashboard/src/i18n/locales/en-US/features/cron.json:105-105]().

**Task Management Flow**
```mermaid
sequenceDiagram
    participant UI as "CronJobPage.vue"
    participant API as "FastAPI Backend"
    participant CJM as "CronJobManager [astrbot/core/cron/manager.py]"
    participant DB as "SQLiteBaseDatabase [astrbot/core/db/po.py]"

    UI->>API: "POST /api/cron/create"
    API->>CJM: "add_active_job(payload)"
    CJM->>DB: "create_cron_job()"
    CJM->>CJM: "_schedule_job(job)"
    Note over CJM: "APScheduler triggers..."
    CJM->>API: "dispatch(CronMessageEvent)"
    API->>UI: "Update Last Run status via refresh"
```
Sources: [astrbot/core/cron/manager.py:173-202](), [astrbot/core/cron/manager.py:130-145](), [dashboard/src/views/CronJobPage.vue:108-127]()

## Configuration and Constraints

- **Proactive Delivery**: Proactive messaging is only available on platforms that support it (e.g., platforms with active session management) [dashboard/src/i18n/locales/en-US/features/cron.json:10-19]().
- **Timezones**: Jobs support specific timezones (e.g., `Asia/Shanghai`). If not provided, the system defaults to the server's local time [astrbot/core/cron/manager.py:153-153](). The system displays the effective timezone in the settings UI for better clarity [dashboard/src/i18n/locales/en-US/features/cron.json:105-105]().
- **Persistence**: Jobs marked as `persistent=True` are reloaded on system restart during the `sync_from_db` phase [astrbot/core/cron/manager.py:130-145]().
- **Security**: The `FutureTaskTool` enforces that users can only `edit`, `delete`, or `list` tasks they personally created within a specific UMO [astrbot/core/tools/cron_tools.py:37-43]().
- **Tool Guidance**: The `FutureTaskTool` schema provides specific guidance to the LLM to prefer named weekdays (e.g., `mon-fri` or `sat,sun`) over numeric ranges to ensure compatibility with the normalization logic [astrbot/core/tools/cron_tools.py:76-79]().

Sources: [astrbot/core/cron/manager.py:146-167](), [astrbot/core/tools/cron_tools.py:37-43](), [astrbot/core/tools/cron_tools.py:76-79](), [astrbot/core/cron/manager.py:153-153]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [astrbot/api/star/__init__.py](astrbot/api/star/__init__.py)
- [astrbot/cli/__init__.py](astrbot/cli/__init__.py)
- [astrbot/core/config/default.py](astrbot/core/config/default.py)
- [astrbot/core/conversation_mgr.py](astrbot/core/conversation_mgr.py)
- [astrbot/core/core_lifecycle.py](astrbot/core/core_lifecycle.py)
- [astrbot/core/db/__init__.py](astrbot/core/db/__init__.py)
- [astrbot/core/db/po.py](astrbot/core/db/po.py)
- [astrbot/core/db/sqlite.py](astrbot/core/db/sqlite.py)
- [astrbot/core/pipeline/bootstrap.py](astrbot/core/pipeline/bootstrap.py)
- [astrbot/core/pipeline/stage_order.py](astrbot/core/pipeline/stage_order.py)
- [astrbot/core/platform_message_history_mgr.py](astrbot/core/platform_message_history_mgr.py)
- [astrbot/core/provider/func_tool_manager.py](astrbot/core/provider/func_tool_manager.py)
- [astrbot/core/provider/manager.py](astrbot/core/provider/manager.py)
- [astrbot/core/star/__init__.py](astrbot/core/star/__init__.py)
- [astrbot/core/star/context.py](astrbot/core/star/context.py)
- [astrbot/core/star/register/star.py](astrbot/core/star/register/star.py)
- [astrbot/core/star/star.py](astrbot/core/star/star.py)
- [astrbot/core/star/star_manager.py](astrbot/core/star/star_manager.py)
- [astrbot/core/utils/plugin_kv_store.py](astrbot/core/utils/plugin_kv_store.py)
- [changelogs/v4.24.5.md](changelogs/v4.24.5.md)
- [changelogs/v4.25.0.md](changelogs/v4.25.0.md)
- [changelogs/v4.25.1.md](changelogs/v4.25.1.md)
- [changelogs/v4.25.2.md](changelogs/v4.25.2.md)
- [changelogs/v4.25.3.md](changelogs/v4.25.3.md)
- [changelogs/v4.9.1.md](changelogs/v4.9.1.md)
- [changelogs/v4.9.2.md](changelogs/v4.9.2.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [tests/test_plugin_manager.py](tests/test_plugin_manager.py)

</details>



This glossary defines core technical terms, architectural concepts, and domain-specific jargon used throughout the AstrBot codebase. It helps onboarding engineers navigate the mapping between natural language concepts and their corresponding code entities across subsystems.

## Core Architectural Terms

### 1. UMOP (Unified Message Origin)
The `umo` (Unified Message Origin) is a unique identifier string representing a specific session context across different messaging platforms. It combines the platform name and unique identifiers (such as user or group IDs) to enforce session isolation.

*   **Implementation**: Used in session management, configuration routing, and database lookups to isolate per-user or per-group states. The `ProviderManager` uses `umo` to set or retrieve provider instances for session-specific contexts [astrbot/core/provider/manager.py:153-181]().
*   **Role**: Acts as the primary key for session-level resource reuse, conversation tracking, and configuration overrides.

Sources: [astrbot/core/provider/manager.py:153-181]()

### 2. Star (Plugin)
A "Star" is the internal nomenclature for a plugin in AstrBot. The framework employs a celestial metaphor where the core framework is the "Universe" and extensions are "Stars".

*   **Implementation**: Plugins are managed by `PluginManager` [astrbot/core/star/star_manager.py:191-215](). The `Context` class provides an interface for plugins to interact with core systems [astrbot/core/star/context.py:123-170]().
*   **Metadata**: Plugins require a configuration file (e.g., `metadata.yaml`) parsed into `StarMetadata` objects [astrbot/core/star/star_manager.py:48-55]().
*   **Lifecycle**: `PluginManager` handles loading, hot reloading, and dependency installation via `pip_installer` [astrbot/core/star/star_manager.py:24-29]().

Sources: [astrbot/core/star/star_manager.py:1-56](), [astrbot/core/star/star_manager.py:191-215](), [astrbot/core/star/context.py:123-170]()

### 3. Provider
An abstraction layer representing Large Language Models (LLMs) and auxiliary AI services (TTS, STT, Embedding, Rerank).

*   **Provider Source**: A template or adapter configuration for a specific backend API (e.g., OpenAI, Gemini, Anthropic).
*   **Provider Instance**: A concrete instance initialized from a source, stored in the configuration list `provider` [astrbot/core/config/default.py:109-110](). `ProviderManager` maintains instances across various provider types including `Provider`, `STTProvider`, `TTSProvider`, `EmbeddingProvider`, and `RerankProvider` [astrbot/core/provider/manager.py:61-70]().

Sources: [astrbot/core/config/default.py:109-110](), [astrbot/core/provider/manager.py:61-70]()

### 4. Message Component
AstrBot uses a platform-agnostic internal message representation. Incoming platform-specific messages are parsed into a `MessageChain` composed of individual component objects.

*   **Common Components**: `Plain`, `Image`, `At`, `Record`, `Reply`, `Node`, `Json`.
*   **Transformation**: Platform adapters convert raw service payloads into `AstrMessageEvent` objects [astrbot/core/star/context.py:21-22]().

Sources: [astrbot/core/star/context.py:21-22]()

---

## Natural Language to Code Entity Mapping

### Diagram 1: Message Flow & Pipeline Execution
This diagram maps natural language platform events to the core lifecycle and execution pipeline entities.

```mermaid
graph TD
    subgraph "Platform_Space"
        A["PlatformAdapter"] -->|"AstrMessageEvent"| B["AstrBotCoreLifecycle"]
    end

    subgraph "Core_Lifecycle_Space"
        B -->|"initialize()"| C["AstrBotCoreLifecycle.initialize()"]
        C --> D["PipelineScheduler"]
    end

    subgraph "Provider_Space"
        D -->|"ProviderManager"| E["ProviderManager.inst_map"]
        E -->|"get_using_provider()"| F["Provider.chat_completion()"]
    end
```
Sources: [astrbot/core/core_lifecycle.py:157-162](), [astrbot/core/provider/manager.py:61-80]()

### Diagram 2: Tool Execution & MCP Integration
This diagram links agent capability requests to tool management and MCP clients.

```mermaid
graph LR
    subgraph "Agent_Space"
        AR["ToolLoopAgentRunner"]
    end

    subgraph "Tool_System_Space"
        AR -->|"FunctionTool"| FTM["FunctionToolManager"]
        FTM -->|"FunctionTool"| FT["_PermissionGuardedTool"]
    end

    subgraph "MCP_Space"
        AR -->|"MCPClient"| MCP["_MCPServerRuntime"]
    end
```
Sources: [astrbot/core/provider/func_tool_manager.py:19-74](), [astrbot/core/star/context.py:12-13]()

---

## Domain Jargon & Abbreviations

| Term | Full Name / Definition | Relevant Code Pointer |
| :--- | :--- | :--- |
| **ACM** | `AstrBotConfigManager`: Central configuration persistence and management class. | [astrbot/core/provider/manager.py:11-11]() |
| **MCP** | Model Context Protocol: Standardized protocol for exposing external tools and context to LLMs. | [pyproject.toml:32-32]() |
| **Persona** | Bot persona configurations and system prompts, managed via `PersonaManager`. | [astrbot/core/provider/manager.py:38-42]() |
| **Sandbox** | Isolated code execution runtime (e.g., `shipyard_neo`), configured under `provider_settings.sandbox`. | [astrbot/core/config/default.py:156-172]() |
| **Handoff** | Multi-agent delegation mechanism implemented via `HandoffTool`. | [astrbot/core/star/star_manager.py:30-30]() |
| **CUA** | Computer Use Agent: Components driving GUI and OS automation tasks. | [astrbot/core/config/default.py:166-171]() |
| **GenUI** | Generated User Interface: Dynamic UI blocks generated inline by LLMs. | [astrbot/core/db/sqlite.py:22-22]() |
| **TEI** | Text Embeddings Inference: Used for dense retrieval and reranking tasks. | [pyproject.toml:63-63]() |

Sources: [pyproject.toml:32-63](), [astrbot/core/config/default.py:109-172](), [astrbot/core/provider/manager.py:11-42]()

---

## Technical Concept Details

### Configuration Metadata (`CONFIG_METADATA`)
AstrBot uses schema metadata to drive WebUI form generation. 

*   **Data Flow**: Definitions like `PERSONAL_WECHAT_CONFIG_METADATA` in `astrbot/core/config/default.py` declare types, hints, and visibility rules [astrbot/core/config/default.py:14-52]().
*   **Validation**: The backend uses these structures to validate and persist updates received from the dashboard API.

Sources: [astrbot/core/config/default.py:14-52]()

### Plugin Hot Reloading & Dependency Management
Plugins support dynamic loading and dependency resolution.

*   **Hot Reload**: When `ASTRBOT_RELOAD` is set, `PluginManager` leverages `watchfiles` (`awatch`) to track file modifications [astrbot/core/star/star_manager.py:57-63]().
*   **Dependency Precheck**: Missing packages declared in a plugin's `requirements.txt` are evaluated via `plan_missing_requirements_install` before pip invocation [astrbot/core/star/star_manager.py:43-46]().

Sources: [astrbot/core/star/star_manager.py:43-63]()