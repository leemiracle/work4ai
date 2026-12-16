<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Available Plugins · fetched 2026-11-19 -->

# Available Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/vscode/vscode-airi/package.json](integrations/vscode/vscode-airi/package.json)
- [packages/core-character/package.json](packages/core-character/package.json)
- [packages/pipelines-audio/package.json](packages/pipelines-audio/package.json)
- [packages/plugin-protocol/package.json](packages/plugin-protocol/package.json)
- [packages/plugin-sdk/package.json](packages/plugin-sdk/package.json)
- [plugins/airi-plugin-bilibili-laplace/package.json](plugins/airi-plugin-bilibili-laplace/package.json)
- [plugins/airi-plugin-claude-code/package.json](plugins/airi-plugin-claude-code/package.json)

</details>



The purpose of this section is to document the integration plugins and modules that extend AIRI's capabilities across various platforms and external tools. These include the Claude Code plugin (`@proj-airi/airi-plugin-claude-code`) [plugins/airi-plugin-claude-code/package.json:2-6](), the Bilibili Laplace chat forwarding plugin (`@proj-airi/airi-plugin-bilibili-laplace`) [plugins/airi-plugin-bilibili-laplace/package.json:2-6](), the VS Code extension (`integrations/vscode/vscode-airi`) [integrations/vscode/vscode-airi/package.json:3-8](), the native Home Assistant integration service (`apps/stage-tamagotchi/src/main/services/airi/home-assistant/`), chess game plugins, and core communication primitives via `@proj-airi/server-sdk` [plugins/airi-plugin-claude-code/package.json:17-17]().

Sources: [plugins/airi-plugin-claude-code/package.json:1-28](), [plugins/airi-plugin-bilibili-laplace/package.json:1-17](), [integrations/vscode/vscode-airi/package.json:1-81]()

---

## Plugin Host and SDK

The foundation for AIRI's extensibility is the plugin SDK infrastructure, which provides capabilities for loading, managing, and communicating with plugins across different runtimes.

### Plugin Host Architecture

The plugin system is designed around a host-client model where the host manages the lifecycle, versioning, and permissions of extensions.

- **Lifecycle Phases**: The host guides extensions through states including `setting-up`, `ready`, and handles failure or stopped conditions.
- **Permission System**: Plugin runtime checks permission scopes for kit usage, intersecting extension- and module-scoped manifests.
- **Capability Management**: The host tracks plugin capabilities via capability snapshots and allows wait operations for capability readiness.

### Desktop Plugin Integration (`stage-tamagotchi`)

In the desktop application, the plugin host is integrated into the Electron main process.

- **Tool Registry**: Manages registration of tools and toolset prompts exposed by plugins.
- **Renderer Synchronization**: The renderer layer fetches tool and prompt definitions from the main process via the `eventa` IPC system [apps/stage-tamagotchi/src/shared/eventa/home-assistant.ts:1-66]().
- **Tool Invocation**: When a tool is executed from the chat UI, the renderer proxies the invocation request to the plugin owner in the main process.

Sources: [apps/stage-tamagotchi/src/shared/eventa/home-assistant.ts:1-66]()

---

## Claude Code Plugin

The Claude Code plugin (`@proj-airi/airi-plugin-claude-code`) integrates AIRI with Anthropic's Claude Code terminal-based coding assistant [plugins/airi-plugin-claude-code/package.json:2-6](). This allows AIRI's AI character to observe and interact in the CLI environment running the `claude-code` agent.

### Implementation Details

- Built as a CLI tool using the `cac` framework for command definitions [plugins/airi-plugin-claude-code/package.json:18-18]().
- Connects to AIRI's core system through `@proj-airi/server-sdk` [plugins/airi-plugin-claude-code/package.json:17-17]().
- Entry point script is `src/run.ts`, compiled to `dist/run.js` and exposed via `tsdown` [plugins/airi-plugin-claude-code/package.json:7-9]().
- Development and runtime use `tsx` for script execution [plugins/airi-plugin-claude-code/package.json:12-12]() and rely on the official `@anthropic-ai/claude-code` package [plugins/airi-plugin-claude-code/package.json:24-24]() for Claude integration.

### Data Flow: Claude Code Integration

Title: "Claude Code Integration Data Flow"
```mermaid
graph LR
    subgraph "TerminalSpace"
        CC["AnthropicClaudeCode"]
        Plugin["airiPluginClaudeCode"]
        CC --> Plugin
    end

    subgraph "AIRICoreSpace"
        Plugin --> Server["ServerRuntime"]
        Server --> UI["StageUI"]
    end

    UI --> User["EndUser"]
```

This data flow illustrates how the Claude Code plugin acts as a bridge between the Anthropic Claude Code CLI environment and the AIRI core runtime, forwarding processed outputs and receiving commands through the server runtime which then updates the UI and ultimately interacts with the end user.

Sources: [plugins/airi-plugin-claude-code/package.json:1-28]()

---

## VS Code Plugin and Extension

The VS Code integration is composed of two parts: a VS Code extension available at `integrations/vscode/vscode-airi` and a host-side bridge plugin package.

### VS Code Extension

- Captures rich editor context including active file, cursor selections, and workspace structure [integrations/vscode/vscode-airi/package.json:49-59]().
- Defines commands such as enabling (`airi-vscode.enable`), disabling (`airi-vscode.disable`), and status checks (`airi-vscode.status`) [integrations/vscode/vscode-airi/package.json:27-40]().
- Supports configurable settings like context line counts and send intervals (`airi-vscode.contextLines`, `airi-vscode.sendInterval`) to balance performance and detail [integrations/vscode/vscode-airi/package.json:41-60]().
- Activation is bound to startup events (`onStartupFinished`), ensuring the extension fully initializes with VS Code [integrations/vscode/vscode-airi/package.json:23-25]().
- Uses `@proj-airi/server-sdk` to connect to AIRI's backend services for real-time context streaming [integrations/vscode/vscode-airi/package.json:73-73]().

### Plugin Bridge: `airi-plugin-vscode`

- Implements the counterpart plugin within AIRI's plugin host system to handle incoming VS Code context.
- Provides types and logic to manage UI bridging and state synchronization between VS Code and AIRI.

Sources: [integrations/vscode/vscode-airi/package.json:1-81]()

---

## Home Assistant and Bilibili Plugins

### Home Assistant Integration Service (`apps/stage-tamagotchi`)

While initially scaffolded as an external plugin, the Home Assistant integration is implemented as a first-class service of the Stage Tamagotchi Electron main process (`apps/stage-tamagotchi/src/main/services/airi/home-assistant/`), backed by typed tools and renderer stores [docs/ai/adr/2026-10-06-home-assistant-integration.md:20-30]().

- **Main Process Service**: `setupHomeAssistant` manages persistent configuration (`home-assistant-v1.json`) containing `baseUrl` and API tokens, while exposing IPC handlers like `homeAssistantGetConfig`, `homeAssistantSetConfig`, and `homeAssistantRequest` [apps/stage-tamagotchi/src/main/services/airi/home-assistant/index.ts:37-106](), [apps/stage-tamagotchi/src/shared/eventa/home-assistant.ts:64-66]().
- **Security & Validation**: Request validation rules enforce strict HTTP method and path allowlists (`/api/states`, `/api/states/{id}`, `/api/services/{domain}/{service}`), rejecting traversal vectors, template injections, and token-leakage edge cases [apps/stage-tamagotchi/src/main/services/airi/home-assistant/request.ts:100-111]().
- **Model Tools**: `createHomeAssistantTools` provides typed model tools (`home_assistant_list_entities`, `home_assistant_get_state`, `home_assistant_call_service`) subject to user exposure policies (`all`, `allow`, `deny`) [packages/stage-ui/src/tools/home-assistant.ts:15-19](), [packages/stage-ui/src/stores/modules/home-assistant.ts:65-71]().
- **Settings UI**: Rendered via `home-assistant.vue`, allowing users to configure instance credentials, manage exposure lists, and test entity interactions [apps/stage-tamagotchi/src/renderer/pages/settings/modules/home-assistant.vue:1-163]().

### Bilibili Laplace Plugin (`@proj-airi/airi-plugin-bilibili-laplace`)

- Designed to forward Bilibili live-stream chat messages into AIRI server channels [plugins/airi-plugin-bilibili-laplace/package.json:6-6]().
- Utilizes `@laplace.live/event-bridge-sdk` to subscribe and receive live chat events [plugins/airi-plugin-bilibili-laplace/package.json:13-13]().
- Bridges event data to AIRI through `@proj-airi/server-sdk`, enabling chat-aware AI behaviors [plugins/airi-plugin-bilibili-laplace/package.json:15-15]().

Sources: [docs/ai/adr/2026-10-06-home-assistant-integration.md:1-50](), [apps/stage-tamagotchi/src/main/services/airi/home-assistant/index.ts:37-106](), [plugins/airi-plugin-bilibili-laplace/package.json:1-17]()

---

## Game and Widget Plugins

### Chess Game Plugin

AIRI supports interactive games like chess via the chess plugin (`@proj-airi/airi-plugin-game-chess`), which demonstrates complex integration of game logic and visualization.

- **Logic**: Implements chess move validation and rules using the `chess.js` library.
- **Engine Integration**: Interfaces with chess engines to provide AI opponents and analysis.
- **UI**: Uses Vue.js along with UI components and transition animations for interactive game boards.
- **SDK Integration**: Employs the tamagotchi plugin SDK for gamelet registration and tool prompts.
- **Agentic Behavior**: Integrates with LLM packages for move decision-making and commentary generation.

Sources: [plugins/airi-plugin-claude-code/package.json:1-28]()

---

## Plugin Communication and Tool Architecture

All plugins interact with AIRI core primarily via SDKs and IPC bridges that abstract communication protocols:

- Server SDK and protocol packages provide event and capability message schemas.
- Desktop integrations coordinate tool registration via `TamagotchiToolRegistry` and expose execution handlers through Electron IPC.

### Home Assistant Request and Tool Execution Sequence Diagram

Title: "HomeAssistantToolExecutionSequence"
```mermaid
sequenceDiagram
    participant Model as "LLMModel"
    participant Tools as "createHomeAssistantTools"
    participant IPC as "HomeAssistantRequest"
    participant Main as "setupHomeAssistant"
    participant HA as "HomeAssistantInstance"

    Model->>Tools: "home_assistant_call_service"
    Tools->>IPC: "homeAssistantRequest"
    IPC->>Main: "FetchPostApiServices"
    Main->>HA: "PostApiServicesDomainService"
    HA-->>Main: "StateChangeResponse"
    Main-->>IPC: "ResponseBody"
    IPC-->>Tools: "ParsedEntityStates"
    Tools-->>Model: "ToolExecutionResult"
```

This sequence diagram illustrates how the model invokes a Home Assistant tool, which routes through client tool definitions, invokes the main process IPC service, and securely executes requests against the Home Assistant API.

Sources: [apps/stage-tamagotchi/src/main/services/airi/home-assistant/index.ts:68-106](), [packages/stage-ui/src/tools/home-assistant.ts:150-250]()

---

### Natural Language to Code Entity Mapping: Extensions and Bridges

Title: "NaturalLanguageToCodeEntityMappingExtensions"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["PlayAGameOfChess"]
        NL2["StartClaudeCodeSession"]
        NL3["BridgeBilibiliChat"]
        NL4["TurnOnLivingRoomLight"]
    end

    subgraph "CodeEntitySpace"
        CHESS["airiPluginGameChess"]
        CCP["airiPluginClaudeCode"]
        BBP["airiPluginBilibiliLaplace"]
        HAS["setupHomeAssistant"]
    end

    NL1 --> CHESS
    NL2 --> CCP
    NL3 --> BBP
    NL4 --> HAS
```

This mapping associates user intents in natural language with their respective plugin and service implementations in the codebase.

Sources: [plugins/airi-plugin-claude-code/package.json:1-28](), [plugins/airi-plugin-bilibili-laplace/package.json:1-17](), [apps/stage-tamagotchi/src/main/services/airi/home-assistant/index.ts:37-106]()

---

### Natural Language to Code Entity Mapping: Services and Stores

Title: "NaturalLanguageToCodeEntityMappingServices"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL5["ConfigureHomeAssistantCredentials"]
        NL6["FilterExposedEntities"]
        NL7["InvokeHomeAssistantTools"]
    end

    subgraph "CodeEntitySpace"
        STORE["useHomeAssistantStore"]
        CLIENT["homeAssistantRequest"]
        TOOLS["createHomeAssistantTools"]
    end

    NL5 --> STORE
    NL6 --> CLIENT
    NL7 --> TOOLS
```

This diagram illustrates how higher-level smart home activities correlate with underlying Pinia stores, Electron IPC handlers, and tool generator functions.

Sources: [apps/stage-tamagotchi/src/shared/eventa/home-assistant.ts:64-66](), [packages/stage-ui/src/stores/modules/home-assistant.ts:34-81](), [packages/stage-ui/src/tools/home-assistant.ts:104-117]()

---

**Summary:**  
The AIRI plugin ecosystem enables multi-platform extensibility ranging from CLI integration with Claude Code, live-stream chat bridging with Bilibili, gamelet integrations, VS Code editing context streaming, to native smart home control with Home Assistant. Robust IPC boundaries, security validation rules, and typed SDKs ensure secure and extensible behavior across all supported platforms.

---

