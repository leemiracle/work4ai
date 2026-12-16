<!-- source: DeepWiki mcp.deepwiki.com · repo AstrBotDevs/AstrBot · page 11 Glossary · fetched 2026-11-19 -->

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