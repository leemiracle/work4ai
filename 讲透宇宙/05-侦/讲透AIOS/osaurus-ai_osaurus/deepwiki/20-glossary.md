<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 20 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/osaurus.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](App/osaurus.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [Packages/OsaurusCore/Managers/AgentManager.swift](Packages/OsaurusCore/Managers/AgentManager.swift)
- [Packages/OsaurusCore/Models/Agent/Agent.swift](Packages/OsaurusCore/Models/Agent/Agent.swift)
- [Packages/OsaurusCore/Package.resolved](Packages/OsaurusCore/Package.resolved)
- [Packages/OsaurusCore/Package.swift](Packages/OsaurusCore/Package.swift)
- [Packages/OsaurusCore/Resources/Guide/guide-insights.md](Packages/OsaurusCore/Resources/Guide/guide-insights.md)
- [Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift](Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift)
- [Packages/OsaurusCore/Services/Chat/SystemPromptTemplates.swift](Packages/OsaurusCore/Services/Chat/SystemPromptTemplates.swift)
- [Packages/OsaurusCore/Services/ModelRuntime.swift](Packages/OsaurusCore/Services/ModelRuntime.swift)
- [Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift](Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift)
- [Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift](Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift)
- [Packages/OsaurusCore/Tests/Chat/EnabledCapabilitiesManifestTests.swift](Packages/OsaurusCore/Tests/Chat/EnabledCapabilitiesManifestTests.swift)
- [Packages/OsaurusCore/Tests/Chat/PromptTokenTableTests.swift](Packages/OsaurusCore/Tests/Chat/PromptTokenTableTests.swift)
- [Packages/OsaurusCore/Tests/Chat/SystemPromptComposerToolResolutionTests.swift](Packages/OsaurusCore/Tests/Chat/SystemPromptComposerToolResolutionTests.swift)
- [Packages/OsaurusCore/Tests/Chat/SystemPromptDefaultIdentityTests.swift](Packages/OsaurusCore/Tests/Chat/SystemPromptDefaultIdentityTests.swift)
- [Packages/OsaurusCore/Tests/Chat/TotalPromptBudgetTests.swift](Packages/OsaurusCore/Tests/Chat/TotalPromptBudgetTests.swift)
- [Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift](Packages/OsaurusCore/Tests/Provider/OpenCodeSessionHeaderTests.swift)
- [Packages/OsaurusCore/Tests/Service/ImageGenerationBridgeContractTests.swift](Packages/OsaurusCore/Tests/Service/ImageGenerationBridgeContractTests.swift)
- [Packages/OsaurusCore/Tests/Service/MLXBatchAdapterTests.swift](Packages/OsaurusCore/Tests/Service/MLXBatchAdapterTests.swift)
- [Packages/OsaurusCore/Tests/Service/RuntimePolicySourceTests.swift](Packages/OsaurusCore/Tests/Service/RuntimePolicySourceTests.swift)
- [Packages/OsaurusCore/Tests/Tool/CapabilityToolsTests.swift](Packages/OsaurusCore/Tests/Tool/CapabilityToolsTests.swift)
- [Packages/OsaurusCore/Tools/CapabilityTools.swift](Packages/OsaurusCore/Tools/CapabilityTools.swift)
- [Packages/OsaurusCore/Tools/ToolRegistry.swift](Packages/OsaurusCore/Tools/ToolRegistry.swift)
- [Packages/OsaurusCore/Views/Agent/AgentsView.swift](Packages/OsaurusCore/Views/Agent/AgentsView.swift)
- [README.md](README.md)
- [docs/ACTIVITY_LOG.md](docs/ACTIVITY_LOG.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/DEVELOPER_TOOLS.md](docs/DEVELOPER_TOOLS.md)
- [docs/FEATURES.md](docs/FEATURES.md)
- [docs/OpenAI_API_GUIDE.md](docs/OpenAI_API_GUIDE.md)
- [docs/REMOTE_PROVIDERS.md](docs/REMOTE_PROVIDERS.md)
- [osaurus.xcworkspace/xcshareddata/swiftpm/Package.resolved](osaurus.xcworkspace/xcshareddata/swiftpm/Package.resolved)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Osaurus project. It serves as a technical reference for onboarding engineers to understand how high-level AI concepts map to specific Swift implementations.

## Core Concepts

### Agent
An **Agent** is a customizable AI assistant entity. Unlike a generic LLM chat, an Agent encapsulates a specific system prompt, a set of assigned **Skills** and **Tools**, a visual theme, and its own persistent memory layer.
*   **Implementation**: Defined by the `Agent` data model [Packages/OsaurusCore/Models/Agent/Agent.swift:1-100]() and managed by `AgentManager` [Packages/OsaurusCore/Managers/AgentManager.swift:115-120]().
*   **Code Pointer**: `Agent` configuration includes identity, theme, and capability sets [docs/FEATURES.md:28-28]().

### Agent DB
A per-agent private SQLite database that allows agents to store and query structured data.
*   **Implementation**: Enabled via `Agent.settings.dbEnabled`. It provides `db_*` tools for the agent to interact with its own storage [docs/FEATURES.md:31-31]().
*   **Quota**: Usage is governed by `storageBytesLimit` and `storageWarnPercent` [Packages/OsaurusCore/Managers/AgentManager.swift:36-43]().

### Agent Loop
The autonomous execution cycle where an agent can plan, use tools, and verify results in a multi-step process.
*   **Implementation**: `AgentToolLoop` manages the state machine for tool execution and response cycles, including iteration budgets and deduplication [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:5-10]().
*   **Work Mode**: A specialized UI and execution state for autonomous task management [docs/FEATURES.md:34-34]().

### AgentLoopPolicy & AgentLoopHooks
Configuration and callback structures that drive the `AgentToolLoop`.
*   **AgentLoopPolicy**: Defines knobs like `maxIterations`, `budgetWarningThreshold`, and `stopOnToolRejection` [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:40-73]().
*   **AgentLoopHooks**: A suite of async closures (e.g., `buildMessages`, `modelStep`, `executeTool`) that allow different surfaces (Chat UI, HTTP API) to plug into the loop driver [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:21-26]().

### Tool vs. Skill
While both extend Agent capabilities, they differ in implementation and runtime loading:
*   **Tool**: A function that the LLM can invoke. Tools can be built-in (Swift) or external (C ABI plugins).
    *   **Implementation**: `OsaurusTool` protocol [Packages/OsaurusCore/Tools/ToolRegistry.swift:115-118]().
*   **Skill**: A higher-level capability often composed of multiple tools or specific prompt behaviors. Skills are managed via `SkillManager` and loaded at runtime [docs/FEATURES.md:20-20]().
*   **Discovery**: Both are searchable via `capabilities_discover` [docs/FEATURES.md:23-23]().

### Sandbox
An isolated Linux environment (Alpine-based) used for safe code execution. It prevents autonomous agents from damaging the host macOS system while allowing them to run compilers, shell scripts, and package managers.
*   **Technology**: Powered by Apple's `Containerization` framework [README.md:83-85]().
*   **Communication**: Uses a `vsock` bridge for the `HostAPIBridgeServer` to allow the VM to request inference or memory access from the host [README.md:91-92]().

## Inference & Runtime Terms

### ModelRuntime
The central actor managing the lifecycle of local MLX `ModelContainer` instances. It handles loading, KV cache management, and memory-safe eviction.
*   **Implementation**: `ModelRuntime` actor [Packages/OsaurusCore/Services/ModelRuntime.swift:155-155]().

### KV Cache (Key-Value Cache)
A memory buffer used during inference to store previously computed hidden states, allowing the model to generate new tokens without re-processing the entire prompt.
*   **Note**: Osaurus optimizes this via byte-stable system prompts to allow paged KV-cache reuse [Packages/OsaurusCore/Package.swift:97-100]().

### MLX & MLXBatchAdapter
**MLX** is the array framework from Apple Machine Learning Research. **MLXBatchAdapter** provides the interface for processing multiple inference requests or large prompts efficiently using `BatchEngine`.
*   **Integration**: Osaurus interfaces with MLX via `vmlx-swift` and `MLXBatchAdapter` [Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift:1-10]().

### Context Budget & ContextSizeClass
Mechanisms to manage the LLM context window. `ContextBudgetManager` calculates how much space is available for memory, tools, and history based on the `ContextSizeClass` (e.g., small vs. large context models).
*   **Implementation**: `ContextSizeClass` logic is found in [Packages/OsaurusCore/Services/Chat/ContextSizeClass.swift:1-10]().

### Hard Overflow
A condition where the mandatory parts of a prompt (platform identity, persona, and recent message tail) exceed the model's total context window even after all optional memory and history blocks are evicted.
*   **Implementation**: Tracked via `overBudget` in `AgentLoopIterationInput` [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:108-113]().

### Logic Flow: User Input to Local Inference
The following diagram bridges the natural language request to the internal code entities responsible for local execution.

"Inference Pipeline: Natural Language to MLX"
```mermaid
graph TD
    User["User Input (ChatView)"] --> CS["ChatSession.send()"]
    CS --> ATL["AgentToolLoop.run()"]
    ATL --> CE["ChatEngine (Dispatch)"]
    CE --> MR["ModelRuntime.generate()"]
    MR --> BA["MLXBatchAdapter"]
    BA --> MLX["vmlx-swift (Metal/GPU)"]

    subgraph "Code Entity Space"
        CS["ChatSession [ChatSessionsManager.swift]"]
        ATL["AgentToolLoop [AgentToolLoop.swift]"]
        CE["ChatEngine [ChatEngine.swift]"]
        MR["ModelRuntime [ModelRuntime.swift]"]
        BA["MLXBatchAdapter [MLXBatchAdapter.swift]"]
    end
```
Sources: [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:5-19](), [Packages/OsaurusCore/Services/Chat/ChatEngine.swift:1-10](), [docs/FEATURES.md:13-13](), [Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift:1-10]().

## Memory & UI Components

### 4-Layer Memory
The architecture used to provide long-term context to agents without bloating the LLM's context window [README.md:101-103]().
1.  **User Edits**: Explicit facts provided by the user.
2.  **Working Memory**: Short-term entries from recent turns.
3.  **Conversation Summaries**: Distilled versions of past sessions.
4.  **Knowledge Graph**: Entities and relationships extracted from history.

### VecturaKit
The framework used for generating embeddings and performing vector searches within the memory system [docs/FEATURES.md:24-24]().

### BlockMemoizer & ExpandedBlocksStore
UI optimizations for the chat interface. `BlockMemoizer` caches rendered markdown/tool blocks, and `ExpandedBlocksStore` tracks the collapse/expand state of UI elements like thinking/tool blocks [Packages/OsaurusCore/Views/Chat/ChatView.swift:14-25]().

### CompactionWatermark
A threshold used to trigger the "compaction" of conversation history (summarizing older turns) to fit within the `ContextBudget` [Packages/OsaurusCore/Tests/Chat/CompactionWatermarkTests.swift:1-10]().

## Infrastructure & Lifecycle

### AppDelegate
The entry point for the macOS application. It manages the lifecycle, including service initialization, menu bar setup, and Sparkle updates.
*   **Implementation**: `AppDelegate` [docs/FEATURES.md:36-36]().

### Appcast & Sparkle
**Sparkle** is the framework used for software updates. The **Appcast** (`appcast.xml`) is the RSS feed that describes available versions, download URLs, and security signatures [docs/appcast.xml:1-13]().

### Osaurus Router
A managed cloud inference path that provides access to powerful remote models with a built-in billing and credit system.
*   **Implementation**: Integrated as a remote provider with specialized usage tracking [docs/FEATURES.md:43-43]().

### System Architecture
The relationship between the UI, the Core services, and the external runtime dependencies.

"System Entity Map"
```mermaid
graph LR
    subgraph "macOS App (AppKit/SwiftUI)"
        AD["AppDelegate [AppDelegate.swift]"]
        CV["ChatView [ChatView.swift]"]
        WM["ChatWindowManager"]
    end

    subgraph "OsaurusCore (Swift Package)"
        ATL["AgentToolLoop [AgentToolLoop.swift]"]
        TR["ToolRegistry [ToolRegistry.swift]"]
        MS["MemoryService [MemoryService.swift]"]
        SPC["SystemPromptComposer [SystemPromptComposer.swift]"]
    end

    subgraph "External/Sandbox"
        VM["Linux VM (Sandbox)"]
        MLX["MLX (Apple Silicon GPU)"]
    end

    AD --> ATL
    CV --> WM
    WM --> MS
    ATL --> TR
    ATL --> SPC
    TR --> VM
    ATL --> MLX
```
Sources: [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:1-20](), [Packages/OsaurusCore/Tools/ToolRegistry.swift:1-100](), [README.md:88-97](), [Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift:15-19]().

## Abbreviations & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Activity Rollup** | A summary of agent activity, often used for display in the UI or for reporting. | [Packages/OsaurusCore/Views/Agent/AgentsView.swift:1-100]() |
| **BIP39** | Mnemonic seed phrase standard used for the `OsaurusIdentity` master key. | [README.md:107-107]() |
| **BatchEngine** | The underlying engine in `vmlx-swift` that handles continuous batching of inference requests for MLX models. | [Packages/OsaurusCore/Services/ModelRuntime/MLXBatchAdapter.swift:1-10]() |
| **CapabilityLoadBuffer** | Actor that buffers tools loaded via `capabilities_load` for the execution loop. | [Packages/OsaurusCore/Tools/CapabilityTools.swift:40-40]() |
| **Capability Manifest** | A JSON representation of an agent's available tools and skills, used for prompt injection and capability discovery. | [Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift:1-10]() |
| **ContentBlock** | A UI-level representation of a piece of content in the chat, such as text, tool calls, or images. | [Packages/OsaurusCore/Views/Chat/ChatView.swift:23-23]() |
| **Convergence Loop** | A pattern where a system repeatedly checks for a desired state and takes actions to move towards it, often seen in scheduling or watcher systems. | [docs/FEATURES.md:35-35]() |
| **Directory Fingerprint** | A hash or other identifier representing the state of a directory, used by watchers to detect changes. | [docs/FEATURES.md:35-35]() |
| **dSYMs** | Debug symbol files used for crash reporting and debugging macOS applications. | [.github/workflows/build-and-release.yml:135-148]() |
| **edSignature** | EdDSA signatures used by **Sparkle** to verify application updates in the appcast. | [docs/appcast.xml:13-13]() |
| **ExecutionContext** | A context object that holds state relevant to a specific execution, particularly for background tasks or headless runs. | [docs/FEATURES.md:34-34]() |
| **FolderContext** | A security-scoped bookmark to a folder, allowing agents to access specific directories securely. | [docs/FEATURES.md:34-34]() |
| **KV Cache** | See above, under "Inference & Runtime Terms". | |
| **MLX** | See above, under "Inference & Runtime Terms". | |
| **Model Residency** | The state of a model being loaded into memory and available for inference. Managed by `ModelRuntime`. | [Packages/OsaurusCore/Services/ModelRuntime.swift:10-10]() |
| **Model Load Intent** | Specifies the purpose of a model load (e.g., `interactive`, `background`, `handoffRestore`), influencing how the `ModelRuntime` handles residency and eviction. | [Packages/OsaurusCore/Services/ModelRuntime.swift:113-125]() |
| **MCP** | Model Context Protocol. A standard for connecting AI models to data sources. | [README.md:28-28]() |
| **Native MTP** | Native Metal Performance. Refers to optimized MLX operations leveraging Apple's Metal framework for GPU acceleration. | [Packages/OsaurusCore/Package.swift:42-105]() |
| **Osaurus ID** | A permanent and public handle for a user within the Osaurus ecosystem, used for identity and collaboration. | [Packages/OsaurusCore/Resources/Localizable.xcstrings:72-102]() |
| **Osaurus Router** | See above, under "Infrastructure & Lifecycle". | |
| **PluginHostContext** | The context provided to a plugin running in the `osaurus-plugin-host` process, allowing it to interact with the main application. | [Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift:1-100]() |
| **PrivacyFilter** | On-device ML system that scrubs sensitive data (PII) before cloud transmission. | [README.md:105-107]() |
| **Project** | A grouping mechanism for chat sessions, knowledge collections, and memory namespaces under a shared scope. | [docs/FEATURES.md:44-44]() |
| **Rampart** | The on-device classifier model used by the `PrivacyFilter` for detecting sensitive information. | [docs/FEATURES.md:27-27]() |
| **Relay** | A service that allows remote access to the local Osaurus server. | [docs/FEATURES.md:42-42]() |
| **RAM Admission** | The process of admitting subagents to run, considering available memory and model residency. | [docs/FEATURES.md:44-44]() |
| **Sandbox** | See above, under "Core Concepts". | |
| **Seatbelt** | The macOS native sandbox mechanism used as a fallback when the Linux VM is unavailable. | [README.md:99-99]() |
| **Secure Channel** | E2EE system for agent-to-agent communication using X25519 and ChaCha20. | [docs/FEATURES.md:15-15]() |
| **Skill** | See above, under "Core Concepts". | |
| **SlashCommandRegistry** | A system for registering and managing slash commands (e.g., `/clear`, `/title`) within the chat interface. | [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:107-111]() |
| **SOUL.md** | Osaurus User Language. Specific prompt structures for tool interaction. | [docs/FEATURES.md:34-34]() |
| **Sparkle** | The open-source update framework used by Osaurus for self-updates. | [osarus.xcworkspace/xcshareddata/swiftpm/Package.resolved:113-119]() |
| **Subagent** | A child agent delegated a specific task by a parent agent. | [Packages/OsaurusCore/Resources/Localizable.xcstrings:134-166]() |
| **SubagentCapabilityRegistry** | Manages the capabilities available to subagents, often scoped to their specific kind (e.g., text, AppleScript). | [docs/FEATURES.md:44-44]() |
| **ToolEnvelope** | The contract for tool execution results, including output caps and compression. | [docs/FEATURES.md:34-34]() |
| **ToolCapableService** | A protocol for services that can expose tools to agents. | [docs/FEATURES.md:14-14]() |
| **VAD** | Voice Activity Detection. Used to trigger wake-word or continuous voice modes. | [docs/FEATURES.md:45-45]() |
| **vsock bridge** | A communication mechanism used by the Linux VM sandbox to interact with the macOS host. | [README.md:91-92]() |
| **Work Mode** | A specialized UI and execution state for autonomous task management, distinct from regular chat. | [docs/FEATURES.md:34-34]() |
| **Workspace** | A collaborative environment where multiple users or agents can share context, agents, and resources. | [docs/FEATURES.md:44-44]() |

Sources: [Packages/OsaurusCore/Services/Chat/AgentToolLoop.swift:1-100](), [Packages/OsaurusCore/Tools/ToolRegistry.swift:1-100](), [README.md:1-110](), [docs/FEATURES.md:1-50](), [Packages/OsaurusCore/Views/Chat/ChatView.swift:14-25](), [Packages/OsaurusCore/Tests/Chat/CompactionWatermarkTests.swift:1-10](), [Packages/OsaurusCore/Services/ModelRuntime.swift:10-125](), [Packages/OsaurusCore/Package.swift:42-105](), [Packages/OsaurusCore/Resources/Localizable.xcstrings:72-102](), [Packages/OsaurusCore/Services/Plugin/PluginHostAPI.swift:1-100](), [Packages/OsaurusCore/Views/Chat/FloatingInputCard.swift:107-111](), [osarus.xcworkspace/xcshareddata/swiftpm/Package.resolved:113-119](), [Packages/OsaurusCore/Resources/Localizable.xcstrings:134-166](), [Packages/OsaurusCore/Views/Agent/AgentsView.swift:1-100](), [Packages/OsaurusCore/Services/Chat/SystemPromptComposer.swift:1-10]().