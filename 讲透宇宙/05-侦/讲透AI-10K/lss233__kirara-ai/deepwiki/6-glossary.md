<!-- source: DeepWiki mcp.deepwiki.com · repo lss233/kirara-ai · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [kirara_ai/ioc/container.py](kirara_ai/ioc/container.py)
- [kirara_ai/llm/format/request.py](kirara_ai/llm/format/request.py)
- [kirara_ai/llm/format/response.py](kirara_ai/llm/format/response.py)
- [kirara_ai/media/manager.py](kirara_ai/media/manager.py)
- [kirara_ai/memory/composes/__init__.py](kirara_ai/memory/composes/__init__.py)
- [kirara_ai/memory/composes/base.py](kirara_ai/memory/composes/base.py)
- [kirara_ai/memory/composes/builtin_composes.py](kirara_ai/memory/composes/builtin_composes.py)
- [kirara_ai/memory/memory_manager.py](kirara_ai/memory/memory_manager.py)
- [kirara_ai/memory/registry.py](kirara_ai/memory/registry.py)
- [kirara_ai/plugins/llm_preset_adapters/claude_adapter.py](kirara_ai/plugins/llm_preset_adapters/claude_adapter.py)
- [kirara_ai/web/api/workflow/models.py](kirara_ai/web/api/workflow/models.py)
- [kirara_ai/web/api/workflow/routes.py](kirara_ai/web/api/workflow/routes.py)
- [kirara_ai/workflow/core/execution/exceptions.py](kirara_ai/workflow/core/execution/exceptions.py)
- [kirara_ai/workflow/core/workflow/__init__.py](kirara_ai/workflow/core/workflow/__init__.py)
- [kirara_ai/workflow/core/workflow/base.py](kirara_ai/workflow/core/workflow/base.py)
- [kirara_ai/workflow/core/workflow/builder.py](kirara_ai/workflow/core/workflow/builder.py)
- [pyproject.toml](pyproject.toml)

</details>



This page serves as a comprehensive reference manual defining codebase-specific terms, architectural entities, classes, protocols, and conceptual identifiers used throughout the `kirara-ai` framework, complete with direct code pointers and structural relationships.

---

## 1. Core Architecture & Dependency Injection

### DependencyContainer & ScopedContainer
The `DependencyContainer` is the core Inversion of Control (IoC) container responsible for registering, managing, and resolving component dependencies across the application lifecycle. `ScopedContainer` extends or scopes container resolution for request-specific or session-specific contexts (such as web requests or workflow executions).
- Code pointers: `kirara_ai/ioc/container.py` [kirara_ai/ioc/container.py:1-50]()

### GlobalConfig
The top-level configuration aggregate class loaded from `config.yaml`, holding sub-configurations for memory (`GlobalConfig.memory`), LLM backends, web server settings, and logging.
- Code pointers: `kirara_ai/config/global_config.py:1-50]`, `kirara_ai/memory/memory_manager.py:28-28`

### Kirara Registry
A generalized pattern of registries (`BlockRegistry`, `WorkflowRegistry`, `ScopeRegistry`, `ComposerRegistry`, `DecomposerRegistry`) used throughout the framework to dynamically discover, register, and instantiate components by string keys or types.
- Code pointers: `kirara_ai/workflow/core/block/registry.py:1-40]`, `kirara_ai/memory/registry.py:1-30]()`

```mermaid
tocrt
title "Architecture and IoC Mapping"
graph TD
    subgraph "IoC & Config Space"
    A["DependencyContainer"] -->|manages| B["GlobalConfig"]
    A -->|resolves| C["Kirara Registry"]
    end
    subgraph "Registry Space"
    C -->|contains| D["BlockRegistry"]
    C -->|contains| E["WorkflowRegistry"]
    C -->|contains| F["ScopeRegistry"]
    end
```
Sources: `kirara_ai/ioc/container.py:1-50]`, `kirara_ai/config/global_config.py:1-50]`, `kirara_ai/workflow/core/block/registry.py:1-40]()`

---

## 2. Workflow & Execution Engine

### Block
The atomic unit of execution in a workflow. Every node in a workflow graph inherits from `Block`, defining input/output ports and executing specific business logic (e.g., LLM generation, message parsing, conditioning).
- Code pointers: `kirara_ai/workflow/core/block/__init__.py:1-20]`, `kirara_ai/workflow/core/workflow/builder.py:11-12]()`

### Wire
Represents a directed data connection between an output port of a source block (`source_block`, `source_output`) and an input port of a target block (`target_block`, `target_input`).
- Code pointers: `kirara_ai/workflow/core/workflow/base.py:20-32]()`

### WorkflowBuilder
A fluent domain-specific language (DSL) builder used to programmatically construct, configure, chain, parallelize, and serialize workflow graph structures into YAML definitions.
- Code pointers: `kirara_ai/workflow/core/workflow/builder.py:95-174]()`

### DispatchRule
Configuration rules and matching logic that evaluate incoming instant messaging (IM) events (such as keywords, sender IDs, or platform types) to automatically route messages to appropriate target workflows.
- Code pointers: `kirara_ai/workflow/core/workflow/builder.py:1-100]()`

```mermaid
tocrt
title "Workflow Entity Space"
graph LR
    A["WorkflowBuilder"] -->|builds| B["Workflow"]
    B -->|contains| C["Block"]
    B -->|contains| D["Wire"]
    E["DispatchRule"] -->|routes to| B
```
Sources: `kirara_ai/workflow/core/workflow/base.py:11-32]`, `kirara_ai/workflow/core/workflow/builder.py:95-174]()`

---

## 3. Instant Messaging & LLM Abstraction

### IMAdapter
The abstract protocol and manager layer (`IMManager`) responsible for integrating various instant messaging platforms (Telegram, WeChat, QQ, HTTP legacy) into a unified message format (`IMMessage`).
- Code pointers: `README.md:96-109]`, `kirara_ai/im/message.py:1-30]()`

### LLMBackendAdapter
The unified protocol interface that wraps different Large Language Model providers. It handles chat requests (`LLMChatRequest`), responses (`LLMChatResponse`), tool declarations, and streaming.
- Code pointers: `kirara_ai/llm/adapter.py:1-40]`, `kirara_ai/llm/format/request.py:11-38]()`

### Preset
Pre-bundled provider adapters and configurations (such as OpenAI, Claude, Gemini, Ollama, DeepSeek) residing in the plugin preset system that implement specific vendor API payloads and response parsing.
- Code pointers: `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-115]()`

### session_id
A unique string identifier used to partition and scope conversations, memory persistence, and client states across different platforms and chats (e.g., `friend-default_session`, `friend-123456`).
- Code pointers: `README.md:131-142]()`

```mermaid
tocrt
title "IM and LLM Integration Space"
graph TD
    A["IMManager"] -->|drives| B["IMAdapter"]
    B -->|produces| C["IMMessage"]
    C -->|triggers| D["Workflow"]
    D -->|invokes| E["LLMBackendAdapter"]
    E -->|uses| F["Preset"]
```
Sources: `README.md:96-142]`, `kirara_ai/llm/adapter.py:1-40]`, `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:72-115]()`

---

## 4. Media & Memory Management

### MediaManager
The subsystem responsible for registering, downloading, storing, and tracking media assets (images, audio, files) across local storage (`data/media/files`) and metadata files (`data/media/metadata`).
- Code pointers: `kirara_ai/media/manager.py:25-44]()`

### media_id
A unique content-addressable identifier generated via SHA-1 hashing of the binary media content, serving as the primary key in the media registry.
- Code pointers: `kirara_ai/media/manager.py:162-168]()`

### MemoryEntry
The structured record representation of a conversational turn or event stored within the memory subsystem, holding a sender (`ChatSender`), content string, timestamp, and metadata dictionary (such as `_media_ids` and tool calls).
- Code pointers: `kirara_ai/memory/composes/builtin_composes.py:47-56]()`

### Composer / Decomposer
Components responsible for serializing raw conversational objects (IM messages, LLM responses) into unified `MemoryEntry` instances (`MemoryComposer`), and reconstructing them back into model-consumable message lists (`MemoryDecomposer`).
- Code pointers: `kirara_ai/memory/composes/builtin_composes.py:16-95]`, `kirara_ai/memory/memory_manager.py:13-38]()`

```mermaid
tocrt
title "Media and Memory Flow"
graph LR
    A["MediaManager"] -->|generates| B["media_id"]
    C["MemoryComposer"] -->|produces| D["MemoryEntry"]
    D -->|managed by| E["MemoryManager"]
    E -->|uses| F["MemoryDecomposer"]
```
Sources: `kirara_ai/media/manager.py:25-168]`, `kirara_ai/memory/memory_manager.py:13-38]`, `kirara_ai/memory/composes/builtin_composes.py:16-95]()`

---

## 5. Plugins, Observability, and UI

### WebUI
The web-based management interface powered by Quart/FastAPI backend routes and frontend assets, providing workflow editing, model management, plugin marketplaces, and diagnostics.
- Code pointers: `README.md:58-75]`, `kirara_ai/web/api/workflow/routes.py:1-40]()`

### MCP (Model Context Protocol)
The integration module supporting MCP servers, managers, and tools that allow LLMs to dynamically interact with external contexts and execution capabilities.
- Code pointers: `pyproject.toml:55-55]()`

### Tracer
The observability subsystem (`LLMTracer`, tracing manager, and decorators) that records, logs, and exposes LLM execution telemetry, token usage, and latency metrics via REST APIs.
- Code pointers: `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:17-17]`

### frpc
The bundled intranet-penetration plugin that manages `frpc` binaries, configurations, and administrative routes to expose local development instances to external webhook platforms.
- Code pointers: `.gitignore:24-24]`

```mermaid
tocrt
title "WebUI, Plugins, and Tracing Space"
graph TD
    A["WebUI"] -->|calls REST API| B["Workflow Routes"]
    C["MCP"] -->|provides tools| D["LLMBackendAdapter"]
    E["Tracer"] -->|monitors| D
    F["frpc"] -->|exposes| A
```
Sources: `README.md:58-94]`, `pyproject.toml:55-59]`, `kirara_ai/web/api/workflow/routes.py:1-40]`, `kirara_ai/plugins/llm_preset_adapters/claude_adapter.py:17-17]`