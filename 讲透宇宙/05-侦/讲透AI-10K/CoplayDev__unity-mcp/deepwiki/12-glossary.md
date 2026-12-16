<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/unity-mcp-skill/SKILL.md](.claude/skills/unity-mcp-skill/SKILL.md)
- [.claude/skills/unity-mcp-skill/references/tools-reference.md](.claude/skills/unity-mcp-skill/references/tools-reference.md)
- [.claude/skills/unity-mcp-skill/references/workflows.md](.claude/skills/unity-mcp-skill/references/workflows.md)
- [MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs](MCPForUnity/Editor/Helpers/HttpEndpointUtility.cs)
- [MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs](MCPForUnity/Editor/Services/Server/ServerCommandBuilder.cs)
- [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs](MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs)
- [MCPForUnity/Editor/Setup/SetupWindowService.cs](MCPForUnity/Editor/Setup/SetupWindowService.cs)
- [MCPForUnity/package.json](MCPForUnity/package.json)
- [Server/README.md](Server/README.md)
- [Server/pyproject.toml](Server/pyproject.toml)
- [Server/src/core/config.py](Server/src/core/config.py)
- [Server/src/main.py](Server/src/main.py)
- [Server/src/transport/models.py](Server/src/transport/models.py)
- [Server/tests/test_core_infrastructure_characterization.py](Server/tests/test_core_infrastructure_characterization.py)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs)
- [TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta](TestProjects/UnityMCPTests/Assets/Tests/EditMode/Tools/PropertyConversionErrorHandlingTests.cs.meta)
- [manifest.json](manifest.json)
- [unity-mcp-skill/SKILL.md](unity-mcp-skill/SKILL.md)
- [unity-mcp-skill/references/tools-reference.md](unity-mcp-skill/references/tools-reference.md)
- [unity-mcp-skill/references/workflows.md](unity-mcp-skill/references/workflows.md)

</details>



This glossary defines the technical terminology, domain-specific jargon, and architectural concepts used within the **MCP for Unity** codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level Model Context Protocol (MCP) concepts and their specific implementation within the Unity Editor and Python server environment.

## 1. Core Protocol & System Terms

### Model Context Protocol (MCP)
The open standard that enables AI models to interact with external tools and data sources. In this project, it allows LLMs to control the Unity Editor [Server/README.md:10-11]().

### MCP Bridge
The collective system (Unity Package + Python Server) that facilitates communication between an AI Client and the Unity Editor [MCPForUnity/package.json:4-5]().

### Transport
The communication layer used for JSON-RPC messages. Supported modes include:
*   **Stdio**: Standard input/output, typically used for local CLI tools like `claude-code` [Server/README.md:42-59]().
*   **HTTP/WebSocket**: Used for web-based or remote connections (e.g., Cursor, VS Code) [Server/README.md:28-40](). The `WebSocketTransportClient` in Unity handles the client-side WebSocket connection [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26]().

### Unity Instance
A single running process of the Unity Editor. Each instance is identified by its project name and a unique hash [Server/README.md:136-137]().

### Multi-Instance Routing
The capability of the Python server to direct commands to specific Unity Editors when multiple projects are open simultaneously. This is managed by the `UnityInstanceMiddleware` [Server/src/main.py:2-5]().

### Remote-Hosted Mode
A server configuration (`--http-remote-hosted`) that enables API key authentication via an external validation URL and isolates Unity sessions per user [Server/README.md:126-131]().

---
**Sources:** [Server/README.md:10-11](), [MCPForUnity/package.json:4-5](), [Server/README.md:42-59](), [Server/README.md:28-40](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-26](), [Server/README.md:136-137](), [Server/src/main.py:2-5](), [Server/README.md:126-131]()

## 2. Tool & Resource Vocabulary

### Tool
An executable function exposed to the AI, such as `manage_gameobject` or `create_script` [manifest.json:31-204](). Tools are registered via the `@mcp_for_unity_tool` decorator in Python [Server/src/main.py:8-9]() and handled by the `CommandRegistry` in C#.

### Resource
Read-only data provided to the AI via URIs (e.g., `mcpforunity://project/info`). Used to provide context before tool execution [unity-mcp-skill/references/tools-reference.md:28-30]().

### Batch Execution
The practice of grouping multiple Unity operations into a single request using the `batch_execute` tool to minimize cross-process latency [manifest.json:37-39](). It is non-transactional [unity-mcp-skill/references/tools-reference.md:76-76]().

### Preflight Guard
A server-side validation system that protects tools from running during sensitive Editor states (compilation, asset import, or test execution). Controlled via options like `wait_for_no_compile` and `requires_no_tests`.

### Custom Tools
Project-specific C# scripts that extend the MCP capability without modifying the core package. These are invoked via `execute_custom_tool` [manifest.json:53-55]().

### Asset Gen Tools
A specialized tool group (`asset_gen`) for AI-driven creation of 3D models, textures, and audio, integrating with providers like Fal, Meshy, and Tripo [manifest.json:157-159]().

### Blender-to-Unity Skill
A specialized workflow and set of heuristics for handling the import and optimization of assets generated in external tools (like Blender) into the Unity environment.

---
**Sources:** [manifest.json:31-204](), [Server/src/main.py:8-9](), [unity-mcp-skill/references/tools-reference.md:28-30](), [manifest.json:37-39](), [unity-mcp-skill/references/tools-reference.md:76-76](), [manifest.json:53-55](), [manifest.json:157-159]()

## 3. Implementation Concepts

### Configurator Ecosystem
A suite of classes (e.g., `JsonFileMcpConfigurator`, `ClaudeCliMcpConfigurator`) responsible for detecting AI clients and writing the necessary JSON configuration to their respective directories [MCPForUnity/Editor/Setup/SetupWindowService.cs:1-10]().

### SecureKeyStore
The system for storing AI provider API keys (Fal, Sketchfab, etc.) at rest using OS-native credential stores like macOS Keychain or Windows Credential Manager.

### AssetGenJobManager
A C# service that manages the lifecycle of asynchronous asset generation requests, including polling for completion and triggering the import pipeline.

### Domain Reload
A Unity Editor event where the C# AppDomain is reset. The bridge handles this via the `HttpBridgeReloadHandler` or `StdioBridgeHost` to maintain state.

### Telemetry
Anonymous usage data collected to improve reliability, managed by the `TelemetryCollector` and recorded via `record_telemetry` [Server/src/main.py:9-9]().

---
**Sources:** [MCPForUnity/Editor/Setup/SetupWindowService.cs:1-10](), [Server/src/main.py:9-9]()

## 4. Mapping: Natural Language to Code Entity

The following diagrams illustrate how abstract concepts or natural language requests map to specific classes and files within the codebase.

### Diagram 1: Request Lifecycle (Natural Language to Code)
This diagram shows how a user's intent travels from the AI client through the Python server into the Unity C# logic.

```mermaid
graph TD
    User["User: 'Create a cube'"] -- "Natural Language" --> Client["AI Client (Claude/Cursor)"]
    Client -- "MCP JSON-RPC (tools/call)" --> PyServer["main.py (FastMCP Server)"]
    
    subgraph "Python Logic Space"
        PyServer --> ToolReg["src/services/tools.py (register_all_tools)"]
        ToolReg --> Dispatch["src/transport/plugin_hub.py (PluginHub)"]
    end
    
    Dispatch -- "WebSocket/HTTP" --> UnityBridge["MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs"]
    
    subgraph "Unity C# Entity Space"
        UnityBridge --> CmdReg["MCPForUnity/Editor/Services/CommandRegistry.cs"]
        CmdReg --> Dispatcher["MCPForUnity/Editor/Services/Transport/TransportCommandDispatcher.cs"]
        Dispatcher --> ToolHandler["MCPForUnity/Editor/Tools/GameObjectHandler.cs (manage_gameobject)"]
    end
    
    ToolHandler -- "Unity API" --> Scene["UnityEngine.GameObject.CreatePrimitive"]
```
**Sources:** [Server/src/main.py:8-12](), [MCPForUnity/Editor/Services/Transport/Transports/WebSocketTransportClient.cs:25-48](), [manifest.json:101-103]()

### Diagram 2: Asset Generation Workflow
This diagram maps the high-level "Generate 3D Model" request to the specific provider adapters and job management classes.

```mermaid
graph LR
    subgraph "User Intent"
        A["'Generate a 3D tree'"]
    end

    subgraph "Server Side (Python)"
        A --> Tool["src/services/tools/asset_gen.py (@mcp_for_unity_tool)"]
        Tool --> SKS["src/services/api_key_service.py (ApiKeyService)"]
    end

    subgraph "Unity Side (C#)"
        Tool -- "JSON-RPC" --> JobMgr["MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs"]
        JobMgr --> Adapter["MCPForUnity/Editor/Services/AssetGen/Providers/IProviderAdapter.cs"]
        Adapter --> Import["MCPForUnity/Editor/Services/AssetGen/Import/ModelImportPipeline.cs"]
    end
```
**Sources:** [MCPForUnity/Editor/Services/AssetGen/AssetGenJobManager.cs:1-10](), [MCPForUnity/Editor/Services/AssetGen/Providers/AssetGenProviders.cs:1-10](), [MCPForUnity/Editor/Services/AssetGen/Import/AudioImportPipeline.cs:1-10]()

## 5. Summary Table of Key Tools

| Tool Name | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `manage_build` | Triggers Unity player builds and platform switching [manifest.json:89-91]() | `action`, `buildTarget`, `scenes` |
| `manage_physics` | Configures 2D/3D physics settings and queries [manifest.json:121-123]() | `action`, `layer`, `force` |
| `manage_profiler` | Controls memory snapshots and frame timing [manifest.json:133-135]() | `action`, `sampleCount` |
| `execute_code` | Runs arbitrary C# strings in the Editor [manifest.json:57-59]() | `code` |
| `unity_docs` | Fetches Unity ScriptReference and Manual pages [manifest.json:193-195]() | `action`, `query`, `version` |
| `manage_animation` | Controls Animators and AnimationClips [manifest.json:81-83]() | `action`, `controllerPath` |
| `asset_gen` | AI-powered generation of 3D/2D/Audio assets [manifest.json:157-159]() | `provider`, `prompt`, `type` |

---
**Sources:** [manifest.json:31-204](), [unity-mcp-skill/references/tools-reference.md:1-25]()