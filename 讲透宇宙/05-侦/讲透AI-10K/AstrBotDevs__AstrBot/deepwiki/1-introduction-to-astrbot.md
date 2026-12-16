<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 1 Introduction to AstrBot · fetched 2026-11-19 -->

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

