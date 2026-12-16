<!-- source: DeepWiki mcp.deepwiki.com · repo google-gemini/gemini-cli · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelogs/index.md](docs/changelogs/index.md)
- [docs/changelogs/latest.md](docs/changelogs/latest.md)
- [docs/changelogs/preview.md](docs/changelogs/preview.md)
- [docs/cli/model-routing.md](docs/cli/model-routing.md)
- [docs/cli/model.md](docs/cli/model.md)
- [docs/cli/settings.md](docs/cli/settings.md)
- [docs/core/gemma-setup.md](docs/core/gemma-setup.md)
- [docs/core/index.md](docs/core/index.md)
- [docs/core/local-model-routing.md](docs/core/local-model-routing.md)
- [docs/core/remote-agents.md](docs/core/remote-agents.md)
- [docs/core/subagents.md](docs/core/subagents.md)
- [docs/get-started/gemini-3.md](docs/get-started/gemini-3.md)
- [docs/get-started/index.md](docs/get-started/index.md)
- [docs/index.md](docs/index.md)
- [docs/local-development.md](docs/local-development.md)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [docs/resources/faq.md](docs/resources/faq.md)
- [docs/resources/quota-and-pricing.md](docs/resources/quota-and-pricing.md)
- [docs/resources/tos-privacy.md](docs/resources/tos-privacy.md)
- [docs/sidebar.json](docs/sidebar.json)
- [packages/cli/src/config/config.test.ts](packages/cli/src/config/config.test.ts)
- [packages/cli/src/config/config.ts](packages/cli/src/config/config.ts)
- [packages/cli/src/config/settings.test.ts](packages/cli/src/config/settings.test.ts)
- [packages/cli/src/config/settings.ts](packages/cli/src/config/settings.ts)
- [packages/cli/src/config/settingsSchema.test.ts](packages/cli/src/config/settingsSchema.test.ts)
- [packages/cli/src/config/settingsSchema.ts](packages/cli/src/config/settingsSchema.ts)
- [packages/cli/src/gemini.test.tsx](packages/cli/src/gemini.test.tsx)
- [packages/cli/src/gemini.tsx](packages/cli/src/gemini.tsx)
- [packages/cli/src/ui/App.test.tsx](packages/cli/src/ui/App.test.tsx)
- [packages/cli/src/ui/App.tsx](packages/cli/src/ui/App.tsx)
- [packages/core/src/agents/cli-help-agent.test.ts](packages/core/src/agents/cli-help-agent.test.ts)
- [packages/core/src/agents/cli-help-agent.ts](packages/core/src/agents/cli-help-agent.ts)
- [packages/core/src/config/config.test.ts](packages/core/src/config/config.test.ts)
- [packages/core/src/config/config.ts](packages/core/src/config/config.ts)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [schemas/settings.schema.json](schemas/settings.schema.json)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used throughout the Gemini CLI repository. It serves as a technical reference for onboarding engineers to understand the internal language and implementation mappings of the system.

## Core Concepts

### Agent Loop Context
The `AgentLoopContext` is a foundational interface that encapsulates the state and services required for a single execution loop of the AI agent. It acts as a dependency container passed to the `GeminiClient`.

*   **Implementation:** `AgentLoopContext` [packages/core/src/config/agent-loop-context.ts:1-20]()
*   **Key Properties:** Includes references to the `Config` instance, `GeminiClient`, and current session state.
*   **Sources:** [packages/core/src/config/config.ts:114-127](), [packages/core/src/core/client.ts:113-113]()

### Approval Mode
A security setting that determines the level of user intervention required before a tool is executed. It is evaluated by the `PolicyEngine` to decide if a tool call should be blocked, allowed, or if the user should be prompted.

*   **Implementation:** `ApprovalMode` enum in [packages/core/src/policy/types.ts:151-155]()
*   **Modes:**
    *   `default`: Prompts the user for every tool execution.
    *   `auto_edit`: Automatically approves file editing tools (e.g., `edit`, `write_file`) but prompts for others.
    *   **Plan Mode**: Read-only mode where no state-changing tools are allowed. Activated via `EnterPlanModeTool` [packages/core/src/config/config.ts:54-58]().
    *   **YOLO Mode**: Automatically approves all tool executions (enabled via `--yolo` or `--approval-mode=yolo`).
*   **Sources:** [packages/cli/src/config/config.ts:86-92](), [packages/cli/src/config/settingsSchema.ts:228-240](), [packages/core/src/config/config.ts:151-166]()

### Checkpointing
A persistence mechanism that saves the state of a session at specific intervals to allow for recovery or "rewinding" the conversation.

*   **Implementation:** Managed via settings in `general.checkpointing` [packages/cli/src/config/settingsSchema.ts:134-142]().
*   **Logic:** Enables session recovery and state preservation across restarts via `cleanupCheckpoints` [packages/cli/src/gemini.tsx:68-71]().
*   **Sources:** [packages/cli/src/config/settingsSchema.ts:134-142](), [schemas/settings.schema.json:134-142]()

### GEMINI.md
A project-specific context file that provides the model with persistent memory, instructions, or project-specific rules. It is often used by the model to track progress or store long-term facts.

*   **Implementation:** `MemoryTool` and `setGeminiMdFilename`.
*   **Code Pointers:** [packages/core/src/tools/memoryTool.ts:45-51](), [packages/core/src/config/config.ts:48-51]()
*   **Sources:** [packages/cli/src/config/config.ts:18-21](), [packages/core/src/config/config.test.ts:145-167]()

### LiteRT-LM
A local, on-device routing and execution client used for lighter-weight tasks or routing decisions before hitting the full Gemini API.

*   **Implementation:** `LocalLiteRtLmClient` [packages/core/src/core/localLiteRtLmClient.ts:61-61]()
*   **Usage:** Integrated into the `Config` for local model routing and availability checks.
*   **Sources:** [packages/core/src/config/config.ts:65-65](), [packages/core/src/config/config.ts:123-134]()

### Session Management (A2A & ACP)
*   **A2A (Agent-to-Agent)**: The protocol and server architecture allowing different AI agents to communicate.
*   **ACP (Agent Client Protocol)**: A standardized protocol for IDEs and other clients to communicate with the Gemini CLI agent.
*   **Sources:** [packages/cli/src/config/config.ts:92-98](), [packages/cli/src/gemini.tsx:85-87]()

### Generalist Agent & Sub-agents
The system employs a `GeneralistAgent` as the primary entry point, which can delegate tasks to specialized `Sub-agents` or `Skills`.
*   **Implementation:** `AgentRegistry` [packages/core/src/agents/registry.ts:206-213]() and `SkillManager` [packages/core/src/skills/skillManager.ts:176-176]().
*   **Sources:** [packages/core/src/config/config.ts:170-181](), [packages/core/src/agents/types.ts:1-50]()

---

## Technical Components

### GeminiClient
The primary orchestrator for interacting with the Gemini API. It manages conversation history, triggers tool execution, and handles model switching.

*   **Class:** `GeminiClient` [packages/core/src/core/client.ts:93-95]()
*   **Responsibilities:**
    *   Maintaining `GeminiChat` sessions [packages/core/src/core/client.ts:94-96]().
    *   Firing `BeforeAgent` and `AfterAgent` hooks [packages/core/src/core/client.ts:165-240]().
    *   Interfacing with `LoopDetectionService` and `ChatCompressionService` [packages/core/src/core/client.ts:97-99]().

### GeminiChat
A low-level wrapper around the Gemini API that handles streaming, retries, and history management. It is a customized version of the standard SDK chat to handle tool response edge cases and synthetic thought signatures.

*   **Class:** `GeminiChat` [packages/core/src/core/geminiChat.ts:32-35]()
*   **Logic:** Implements `sendMessageStream` with `MID_STREAM_RETRY_OPTIONS` [packages/core/src/core/geminiChat.ts:88-103]().
*   **Sources:** [packages/core/src/core/client.ts:32-35](), [packages/core/src/core/geminiChat.ts:7-21]()

### Tool Registry
A central service for discovering, registering, and retrieving tools available to the model.

*   **Class:** `ToolRegistry` [packages/core/src/tools/tool-registry.ts:31-35]()
*   **Key Function:** `getFunctionDeclarations()` converts registered TypeScript tools into JSON schema formats compatible with the Gemini API.
*   **Sources:** [packages/core/src/config/config.ts:31-35](), [packages/core/src/config/config.test.ts:110-135]()

### MCP (Model Context Protocol)
An open standard that allows the CLI to connect to external servers (MCP Servers) to fetch data or execute tools not built directly into the core.

*   **Implementation:** `McpClientManager` [packages/core/src/tools/mcp-client-manager.ts:1-100]()
*   **Configuration:** Defined in `settings.json` under the `mcpServers` key [packages/cli/src/config/settingsSchema.ts:161-178]().
*   **Sources:** [packages/cli/src/config/settingsSchema.ts:161-178](), [packages/core/src/config/config.test.ts:123-143]()

### Context Manager
Orchestrates the lifecycle of project context, including JIT (Just-In-Time) discovery of relevant files and managing hierarchical memory.

*   **Class:** `ContextManager` [packages/core/src/context/contextManager.ts:48-52]()
*   **Implementation:** Initialized via `initializeContextManager` [packages/core/src/core/client.ts:77-80]().
*   **Sources:** [packages/core/src/core/client.ts:101-105](), [packages/core/src/config/config.ts:132-138]()

### Conseca
A specialized AI-based safety checker used to validate tool calls against safety and policy rules.
*   **Implementation:** `ConsecaSafetyChecker` [packages/core/src/policy/types.ts:155-166]()
*   **Role:** Integrated into the `PolicyEngine` to provide automated safety evaluations of proposed model actions.
*   **Sources:** [packages/core/src/config/config.ts:150-166]()

---

## Data Flow & Architecture Diagrams

### From Natural Language to Code Entity
This diagram illustrates how a user's text input is transformed into internal code entities and eventually API calls, bridging Natural Language Space to Code Entity Space.

User Prompt Processing Flow
```mermaid
graph TD
    User["User Input (Terminal)"] --> InputPrompt["InputPrompt Component (InputPrompt.tsx)"]
    InputPrompt --> useGeminiStream["useGeminiStream.ts Hook"]
    
    subgraph "Core Logic"
        useGeminiStream --> GeminiClient["GeminiClient.sendMessageStream() (client.ts)"]
        GeminiClient --> GeminiChat["GeminiChat.ts (API Wrapper)"]
        GeminiChat --> ContentGenerator["ContentGenerator.ts (SDK Wrapper)"]
    end
    
    subgraph "Context Enrichment"
        Config["Config.ts Service"] -.->|Provides System Prompt| GeminiClient
        MemoryContextManager["MemoryContextManager.ts"] -.->|Provides GEMINI.md Context| GeminiClient
        PromptProvider["PromptProvider.ts"] -.->|Generates SystemPromptOptions| GeminiClient
    end
    
    ContentGenerator --> API["Gemini API (Google GenAI SDK)"]
```
Sources: [packages/cli/src/ui/hooks/useGeminiStream.ts:216-231](), [packages/core/src/core/client.ts:93-115](), [packages/core/src/core/geminiChat.ts:10-21](), [packages/core/src/config/config.ts:130-135](), [packages/core/src/config/config.ts:142-145]()

### Tool Execution Lifecycle
This diagram maps the conceptual "Tool Call" to the specific classes and methods responsible for its lifecycle, mapping system names to code entities.

Tool Execution Mapping
```mermaid
graph LR
    subgraph "Model Response"
        API_Resp["API JSON Response"] -->|FunctionCall| Turn["Turn Class (turn.ts)"]
    end

    subgraph "Execution Pipeline"
        Turn -->|Enqueues| Scheduler["useToolScheduler.ts / CoreToolScheduler"]
        Scheduler -->|Lookup| Registry["ToolRegistry (tool-registry.ts)"]
        Registry -->|Instance| Tool["Tool Implementation (e.g., ShellTool.ts)"]
        Tool -->|Execute| OS["System/Sandbox (sandboxManager.ts)"]
    end

    subgraph "Policy & Security"
        Scheduler -->|Check| PolicyEngine["PolicyEngine (policy-engine.ts)"]
        PolicyEngine -->|Decision| Approval["ApprovalMode (policy/types.ts)"]
    end
```
Sources: [packages/core/src/core/turn.ts:22-26](), [packages/core/src/tools/tool-registry.ts:31-35](), [packages/core/src/config/config.ts:41-43](), [packages/core/src/policy/policy-engine.ts:150-160](), [packages/core/src/services/sandboxManager.ts:67-73]()

---

## Configuration & Settings Glossary

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Settings Schema** | The canonical definition of all valid settings, types, and defaults. | [packages/cli/src/config/settingsSchema.ts:159-163]() |
| **Merge Strategy** | Logic for combining settings from different scopes (REPLACE, CONCAT, UNION, SHALLOW_MERGE). | [packages/cli/src/config/settingsSchema.ts:90-99]() |
| **Model Config** | Configuration for specific LLM models, including temperature and topP. | [packages/core/src/services/modelConfigService.ts:127-140]() |
| **Workspace Trust** | A security state determining if a folder is allowed to run sensitive tools. | [packages/cli/src/config/trustedFolders.ts:57]() |
| **Telemetry Target** | The destination for logs and metrics (e.g., Clearcut or OTLP). | [packages/core/src/telemetry/index.ts:72-81]() |
| **MergedSettings** | The final resolved settings object after applying hierarchy and scope. | [packages/cli/src/config/settings.ts:31-35]() |
| **YOLO Mode** | Command-line flag `--yolo` that forces `ApprovalMode.YOLO`. | [packages/cli/src/config/config.ts:91-93]() |
| **CliArgs** | Interface representing parsed command-line arguments. | [packages/cli/src/config/config.ts:82-119]() |
| **HistoryItem** | Data structure representing a single message or tool event in UI history. | [packages/cli/src/ui/types.ts:65-73]() |
| **Clearcut** | Internal Google telemetry service used for logging events. | [packages/core/src/telemetry/index.ts:72-81]() |
| **PTY** | Pseudo-terminal used for executing shell commands with full terminal support. | [packages/cli/src/config/config.ts:29-32]() |
| **TextBuffer** | Internal representation of the terminal input line used for markdown splitting. | [packages/cli/src/ui/hooks/useGeminiStream.ts:83-85]() |
| **Worktree** | Isolated directory for agent tasks to prevent interference with local dev. | [packages/cli/src/config/config.ts:89-91]() |
| **PipelineOrchestrator** | Internal logic for orchestrating multi-turn agent interactions. | [packages/core/src/core/client.ts:114-120]() |
| **DiscoveredMCPTool** | A tool dynamically loaded from an external MCP server. | [packages/core/src/tools/mcp-tool.ts:1-30]() |
| **JIT Context** | Just-In-Time context discovery triggered by model needs. | [packages/core/src/context/contextManager.ts:48-55]() |
| **Hierarchical Memory** | Multi-layered memory system (Project, User, Session). | [packages/core/src/config/config.ts:174-178]() |
| **SlashCommand** | CLI commands starting with `/` (e.g., `/help`, `/chat`). | [packages/cli/src/ui/hooks/useGeminiStream.ts:80-83]() |
| **AtCommand** | Context references starting with `@` (e.g., `@file.txt`). | [packages/cli/src/ui/hooks/useGeminiStream.ts:80-83]() |
| **TopicTool** | Tool used to update the conversation topic for session organization. | [packages/core/src/tools/topicTool.ts:50-55]() |
| **WriteTodosTool** | Specialized tool for maintaining a `TODO.md` file in the workspace. | [packages/core/src/tools/write-todos.ts:94-98]() |
| **AgentSession** | A protocol wrapper managing the state of a single interactive session. | [packages/core/src/core/client.ts:93-120]() |
| **CompleteTaskTool** | A tool signaled to indicate the agent has finished its objective. | [packages/cli/src/ui/hooks/useGeminiStream.ts:41-45]() |
| **LiteRtServerManager** | Service managing the lifecycle of local LiteRT inference servers. | [packages/core/src/config/config.ts:65-68]() |

Sources: [packages/cli/src/config/settingsSchema.ts:1-163](), [packages/core/src/config/config.ts:1-181](), [packages/core/src/telemetry/index.ts:72-81](), [packages/cli/src/config/settings.ts:1-50](), [packages/cli/src/config/config.ts:77-119](), [packages/core/src/core/client.ts:93-120]()