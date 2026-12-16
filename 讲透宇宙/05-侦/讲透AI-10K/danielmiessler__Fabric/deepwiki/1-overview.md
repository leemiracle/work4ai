<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [docs/Project-Restructured.md](docs/Project-Restructured.md)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [scripts/pattern_descriptions/README_Pattern_Descriptions_and_Tags_MGT.md](scripts/pattern_descriptions/README_Pattern_Descriptions_and_Tags_MGT.md)

</details>



## Purpose and Scope

Fabric is an open-source AI augmentation framework designed to integrate AI capabilities into daily workflows through standardized, reusable prompts called **Patterns** [README.md:19-30](). This document provides a high-level technical overview of Fabric's architecture, core capabilities, and design philosophy, serving as a map for the system's structure and component interactions.

This is a parent page. For detailed information about specific subsystems, refer to the child pages:
- [Installation and Getting Started](#1.1) — Guide users through installation methods (Go install, Nix, pre-built binaries, one-line installer scripts, Windows Scoop), initial setup, and first commands.
- [Core Architecture and Design](#1.2) — Explain the overall system architecture, the `Chatter` orchestrator, plugin registry, and data flow patterns.
- [Key Concepts](#1.3) — Define essential terminology: Patterns, Contexts, Sessions, Vendors, Models, Strategies, and how they interrelate.

Sources: [README.md:19-30](), [README.md:55-68]()

---

## Core Philosophy

Fabric addresses AI's **integration problem** rather than its capabilities problem [README.md:62-63](). The framework organizes AI prompts by real-world tasks, enabling users to collect, organize, and execute AI solutions consistently across multiple interfaces and providers.

**Key Design Principles:**

| Principle | Implementation | Code Reference |
|-----------|----------------|----------------|
| **Task-oriented Patterns** | Prompts organized by use case (e.g., `summarize`, `extract_wisdom`) | [README.md:65-67]() |
| **Provider Abstraction** | Unified interface (`ai.Vendor`) supporting multi-provider AI backends | [README.md:29-30]() |
| **Multi-interface Access** | CLI, SvelteKit Web UI, REST API, and Ollama-compatible server | [README.md:44-46]() |
| **Session Continuity** | Conversation history preserved in file-system database | [README.md:66-68]() |
| **Extensibility** | Plugin architecture for vendors, templates, and extensions | [internal/plugins/ai/openai_compatible/providers_config.go:22-47]() |

Sources: [README.md:55-68](), [internal/plugins/ai/openai_compatible/providers_config.go:22-47]()

---

## High-Level Architecture

### System Component Map (Natural Language to Code Entity Space)

```mermaid
graph TB
    subgraph "User Access Layer"
        CLI["CLI Binary <cmd/fabric/main.go>"]
        WebUI["SvelteKit Frontend <web/>"]
        RestAPI["REST API Server <internal/server/server.go>"]
    end
    
    subgraph "Core Orchestration"
        Chatter["Chatter Engine <internal/chat/chat.go>"]
        PluginRegistry["Plugin Registry <internal/plugins/plugins.go>"]
    end
    
    subgraph "Plugin and Vendor Layer"
        VendorInterface["Vendor Interface <internal/plugins/ai/ai.go>"]
        OpenAIPlugin["OpenAI Plugin <internal/plugins/ai/openai/>"]
        AnthropicPlugin["Anthropic Plugin <internal/plugins/ai/anthropic/>"]
        OpenAICompatible["OpenAI Compatible <internal/plugins/ai/openai_compatible/>"]
    end
    
    subgraph "Data Storage"
        FSDB["File System DB <internal/plugins/db/fsdb/fsdb.go>"]
        PatternFiles["Pattern Storage <~/.config/fabric/patterns/>"]
        SessionFiles["Session Storage <~/.config/fabric/sessions/>"]
    end
    
    CLI --> PluginRegistry
    PluginRegistry --> Chatter
    WebUI --> RestAPI
    RestAPI --> Chatter
    Chatter --> FSDB
    Chatter --> VendorInterface
    
    VendorInterface -.implements.- OpenAIPlugin
    VendorInterface -.implements.- AnthropicPlugin
    VendorInterface -.implements.- OpenAICompatible
    
    FSDB --> PatternFiles
    FSDB --> SessionFiles
```

Sources: [README.md:19-30](), [docs/Project-Restructured.md:29-47]()

---

## Core Components

### Chatter: The Orchestration Engine

The `Chatter` struct orchestrates all AI interactions. It coordinates session building, vendor communication, and response handling across supported models.

For architectural details, see [Core Architecture and Design](#1.2).

Sources: [README.md:83-101]()

### Plugin Registry: Managing Vendors and Tools

Fabric initializes all storage plugins, pattern loaders, language helpers, and AI vendor integrations (including OpenAI, Anthropic, Gemini, Ollama, Codex, and 150+ OpenAI-compatible providers) through its plugin registry framework.

Sources: [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]()

---

## Data Flow Architecture

### Request Processing Pipeline (Natural Language to Code Entity Space)

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI Binary <cmd/fabric/main.go>"
    participant Chatter as "Chatter Engine <internal/chat/chat.go>"
    participant Vendor as "Vendor Plugin <internal/plugins/ai/ai.go>"
    
    User->>CLI: "fabric -p summarize"
    CLI->>Chatter: "Execute Request via registry.GetChatter()"
    Chatter->>Chatter: "BuildChatRequest() & BuildChatOptions()"
    Chatter->>Vendor: "SendStream() or Send()"
    loop Stream / Response
        Vendor-->>Chatter: "domain.StreamUpdate"
        Chatter-->>User: "Print result / write output file"
    end
```

Sources: [docs/Project-Restructured.md:29-47]()

---

## AI Provider Layer

Fabric supports a diverse multi-provider AI architecture via the `ai.Vendor` interface and plugin registry [README.md:29-30](). The plugin system abstracts provider-specific APIs, allowing seamless integration across native cloud SDKs, local execution runtimes, and specialized CLI tools.

### Provider Categories

- **Native SDKs**: OpenAI, Anthropic Claude (including Claude Opus 4.7), Google Gemini [README.md:86-97]().
- **Local Runtimes**: Ollama, LM Studio, Apple Foundation Models, llama.cpp [README.md:99-109]().
- **Specialized Integrations**: OpenAI Codex plugin, Microsoft 365 Copilot, Azure AI Gateway, AWS Bedrock [README.md:87-90]().
- **OpenAI-Compatible Providers**: 150+ providers managed via `openai_compatible` [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98](). This includes providers like Abacus, Z AI, OpenCode Zen, OpenCode Go, TrustedRouter, OrcaRouter, Eden AI, Infermatic, MiniMax, Aliyun DashScope, Zhipu AI, ByteDance Ark, and llmman [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98]().

For details on configuration and usage, see [Key Concepts](#1.3).

Sources: [README.md:86-102](), [internal/plugins/ai/openai_compatible/providers_config_test.go:16-98]()

---

## Summary

Fabric's architecture consists of four primary layers:
1. **Access Layer**: Multi-interface support via CLI binaries, REST API servers, and Web UIs [README.md:44-46]().
2. **Orchestration Layer**: The `Chatter` component coordinating messages, prompts, and sessions.
3. **Plugin Layer**: Abstracted AI vendors initialized via the plugin registry [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]().
4. **Data Layer**: File-system-based persistence.

For deeper details, proceed to [Core Architecture and Design](#1.2), [Key Concepts](#1.3), or [Installation and Getting Started](#1.1).

Sources: [README.md:44-68](), [internal/plugins/ai/openai_compatible/providers_config_test.go:16-39]()

---

