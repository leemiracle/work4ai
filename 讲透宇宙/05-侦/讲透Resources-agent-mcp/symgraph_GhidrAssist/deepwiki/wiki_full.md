# Page: GhidrAssist Overview

# GhidrAssist Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [data/README.txt](data/README.txt)
- [docs/index.md](docs/index.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [extension.properties](extension.properties)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [res/screenshot1.png](res/screenshot1.png)
- [src/main/help/help/TOC_Source.xml](src/main/help/help/TOC_Source.xml)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)

</details>



GhidrAssist is an advanced, LLM-powered extension for Ghidra designed to assist reverse engineers through intelligent code explanation, interactive chat, autonomous agentic investigation, and semantic knowledge graph construction [README.md:1-10](). It bridges the gap between static binary analysis and modern Large Language Models by providing a deeply integrated, service-oriented architecture within the Ghidra `CodeBrowser` environment [README.md:72-75]().

## Key Capabilities

GhidrAssist provides a suite of tools categorized into several functional areas:

*   **Code Explanation & Security Profiling**: Generates summaries for functions and instructions in both disassembly and decompiled views [README.md:12-15](). It includes a security analysis panel that identifies risk levels and API usage (e.g., Network, File I/O, Crypto) [README.md:29-34]().
*   **Interactive Chat & ReAct Agent**: Supports multi-turn conversations with persistent history [README.md:16-17](). The "ReAct" mode allows the LLM to autonomously investigate binaries by planning steps, executing tools (e.g., navigating to addresses, renaming functions), and synthesizing findings [README.md:47-52]().
*   **Graph-RAG Knowledge System**: Builds a 5-level semantic hierarchy (Statement → Block → Function → Module → Binary) stored in a hybrid SQLite and JGraphT backend [README.md:19-23](). This system enables LLM-free semantic queries and automatic module discovery via the Leiden community detection algorithm [README.md:25-27]().
*   **Model Context Protocol (MCP)**: Acts as an MCP client, allowing LLMs to interact with specialized external tools and navigate the Ghidra database through a standardized protocol [README.md:53-56]().
*   **Collaboration via SymGraph**: Enables researchers to share analysis metadata, such as symbols and graph data, across a central repository [docs/tabs/symgraph-tab.md:1-12]().

**Sources:** [README.md:1-56](), [docs/tabs/symgraph-tab.md:1-12]()

---

## High-Level Architecture

GhidrAssist follows a Model-View-Controller (MVC) pattern adapted for the Ghidra `docking` framework [docs/index.md:112-119]().

### Core Components
*   **`GhidrAssistPlugin`**: The primary entry point extending `ProgramPlugin`. It manages the plugin lifecycle and tracks program state changes [src/main/java/ghidrassist/GhidrAssistPlugin.java:29-42]().
*   **`GhidrAssistProvider`**: Integrates with Ghidra's docking framework to provide the UI panel [src/main/java/ghidrassist/GhidrAssistProvider.java:19-33]().
*   **`LlmApi`**: The central orchestrator for LLM interactions, managing the `LlmApiClient`, `LlmTaskExecutor`, and `ConversationalToolHandler` [src/main/java/ghidrassist/LlmApi.java:27-41]().
*   **`TabController`**: Coordinates events between the UI tabs and the underlying services [README.md:96]().

### System Relationship Diagram
The following diagram illustrates how the Ghidra program state is bridged to the LLM interaction space through core classes.

**GhidrAssist Core Bridging Diagram**
```mermaid
graph TD
    subgraph "Ghidra Code Space"
        A["Program"] --> B["ProgramLocation"]
        B --> C["GhidrAssistPlugin"]
    end

    subgraph "GhidrAssist Logic (Controller)"
        C -- "locationChanged()" --> D["GhidrAssistProvider"]
        D --> E["GhidrAssistUI"]
        E --> F["TabController"]
        F --> G["LlmApi"]
    end

    subgraph "Natural Language Space (LLM)"
        G --> H["LlmApiClient"]
        H --> I["APIProvider (OpenAI/Anthropic/etc)"]
        I -- "Streaming Response" --> J["ResponseProcessor"]
        J --> E
    end

    subgraph "Persistence (Code Entity Space)"
        F --> K["AnalysisDB (SQLite)"]
        F --> L["BinaryKnowledgeGraph"]
    end
```
**Sources:** [src/main/java/ghidrassist/GhidrAssistPlugin.java:54-58](), [src/main/java/ghidrassist/GhidrAssistProvider.java:35-39](), [src/main/java/ghidrassist/LlmApi.java:27-41](), [README.md:72-97]()

---

## Major Subsystems

### LLM & Tool Execution
The LLM layer is provider-agnostic, supporting OpenAI, Anthropic, and local backends like Ollama [README.md:126-141](). The `ConversationalToolHandler` manages multi-turn interactions where the LLM can invoke tools from the `ToolRegistry` [src/main/java/ghidrassist/LlmApi.java:98-105]().

### Graph-RAG & Analysis
The analysis subsystem uses `SemanticExtractor` and `SecurityFeatureExtractor` to populate the `BinaryKnowledgeGraph` [README.md:82-88](). This data is persisted in `AnalysisDB`, an SQLite database that also stores chat history and RLHF feedback [README.md:89-91]().

**Data Flow: From Code to Semantic Knowledge**
```mermaid
graph LR
    subgraph "Ghidra Native"
        NC["Native Code/Decompiler"]
    end

    subgraph "Extraction Pipeline"
        SE["SemanticExtractor"]
        SFE["SecurityFeatureExtractor"]
        CD["CommunityDetector (Leiden)"]
    end

    subgraph "Storage (AnalysisDB)"
        BKG["BinaryKnowledgeGraph (JGraphT)"]
        FTS["FTS5 Search Index"]
    end

    NC --> SE
    NC --> SFE
    SE --> BKG
    SFE --> BKG
    BKG --> CD
    BKG --> FTS
```
**Sources:** [README.md:19-40](), [README.md:82-93](), [docs/workflows/semantic-graph-workflow.md:7-13]()

---

## Detailed Documentation Sections

For deeper exploration of specific subsystems, refer to the following child pages:

*   **[Getting Started & Installation](#1.1)**: Instructions for installing the extension, enabling the plugin, and performing initial LLM configuration [docs/index.md:120-122]().
*   **[Plugin Architecture & Entry Points](#1.2)**: Detailed breakdown of `GhidrAssistPlugin` lifecycle, `GhidrAssistProvider` docking, and program-state tracking [src/main/java/ghidrassist/GhidrAssistPlugin.java:29-58]().

**Sources:** [docs/index.md:1-147](), [README.md:112-123]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [data/README.txt](data/README.txt)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [extension.properties](extension.properties)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [res/screenshot1.png](res/screenshot1.png)
- [src/main/help/help/TOC_Source.xml](src/main/help/help/TOC_Source.xml)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)

</details>



This page provides a comprehensive technical guide for installing, enabling, and configuring GhidrAssist. It covers the transition from a fresh Ghidra installation to a fully functional LLM-integrated reverse engineering environment.

## Prerequisites

Before beginning the installation, ensure the following environment requirements are met:
*   **Ghidra**: Version 11.0 or higher `[docs/getting-started.md:9-9]()`.
*   **Internet Connectivity**: Required for cloud-based LLM providers (OpenAI, Anthropic, Azure) `[docs/getting-started.md:10-10]()`.
*   **LLM Backend**: Access to either a cloud API key or a local LLM runner like Ollama or LM Studio `[README.md:128-136]()`.

## Installation Steps

GhidrAssist is distributed as a standard Ghidra Extension ZIP archive.

### 1. Extension Deployment
There are two primary methods to install the extension:
1.  **Ghidra Extension Manager**: Navigate to `File -> Install Extensions`, click the `+` icon, and select the GhidrAssist ZIP `[docs/getting-started.md:21-24]()`.
2.  **Manual Installation**: Copy the ZIP archive directly into the `<Ghidra_Install_Dir>/Extensions/Ghidra/` directory `[docs/getting-started.md:29-30]()`.

### 2. Plugin Activation
Once the extension is installed and Ghidra is restarted, the plugin must be enabled within the CodeBrowser tool:
1.  Open a binary in the **CodeBrowser**.
2.  Navigate to `File -> Configure`.
3.  Select the `Miscellaneous` category.
4.  Check the box for **GhidrAssist** `[README.md:117-117]()` `[docs/getting-started.md:38-39]()`.

### 3. Opening the Interface
The primary UI component is the `GhidrAssistProvider`, which integrates into the Ghidra Docking Framework.
*   Go to `Window -> GhidrAssist` `[README.md:118-118]()`.
*   This instantiates the `GhidrAssistPlugin` and its associated `GhidrAssistProvider` `[src/main/java/ghidrassist/GhidrAssistPlugin.java:38-42]()`.

## Initial Configuration

Configuration is managed via the **Settings Tab**, which persists data using Ghidra's `Preferences` and local SQLite databases.

### LLM Provider Setup
GhidrAssist uses a factory-like approach to handle different API protocols through the `APIProviderConfig` class.

| Provider Type | Configuration Requirements |
| :--- | :--- |
| **Ollama** | URL (default `http://localhost:11434`), Model Name `[docs/getting-started.md:87-95]()` |
| **OpenAI/Anthropic** | API Key, Model Name (e.g., `gpt-4o`, `claude-3-5-sonnet`) `[docs/getting-started.md:109-118]()` |
| **OAuth (Pro)** | "Authenticate" button triggers `OAuthCallbackServer` for token exchange `[docs/getting-started.md:146-165]()` |

### Data Persistence Paths
Upon first launch, ensure the following paths are configured in the Settings tab:
*   **Analysis DB**: Path for `ghidrassist_analysis.db` (stores Knowledge Graph and Chat History) `[README.md:90-91]()`.
*   **RLHF DB**: Path for `ghidrassist_rlhf.db` (stores reinforcement learning feedback) `[README.md:90-91]()`.

## Data Flow: Initialization & UI Wiring

The following diagram illustrates the relationship between the Ghidra environment and the core GhidrAssist components during startup.

**Component Initialization Flow**
```mermaid
sequenceDiagram
    participant G as Ghidra (CodeBrowser)
    participant P as GhidrAssistPlugin
    participant Prov as GhidrAssistProvider
    participant UI as GhidrAssistUI
    participant API as LlmApi
    participant DB as AnalysisDB

    G->>P: constructor(PluginTool)
    P->>Prov: new GhidrAssistProvider(plugin, name)
    Prov->>UI: new GhidrAssistUI(plugin)
    UI->>API: new LlmApi(config, plugin)
    P->>DB: SchemaMigrationRunner.run()
    Note over DB: Initializes SQLite tables
    Prov->>G: addLocalAction(refreshAction)
```
*Sources: [src/main/java/ghidrassist/GhidrAssistPlugin.java:38-42](), [src/main/java/ghidrassist/GhidrAssistProvider.java:25-33](), [src/main/java/ghidrassist/LlmApi.java:36-41](), [README.md:90-91]()*

## Quickstart Workflow

Once configured, the standard analysis workflow follows these steps:

1.  **Location Tracking**: As you click functions in the Decompiler or Listing, the `GhidrAssistPlugin` catches `locationChanged` events and updates the UI context `[src/main/java/ghidrassist/GhidrAssistPlugin.java:54-58]()`.
2.  **Explanation**: In the **Explain** tab, clicking "Explain Function" triggers a request via `LlmApi` using the current function's code `[docs/workflows/explain-workflow.md:31-39]()`.
3.  **Interactive Chat**: Use the **Query** tab to ask follow-up questions. You can use macros like `#func` to inject the current function's pseudo-code into the prompt `[docs/workflows/query-workflow.md:22-37]()`.

**Code Entity to LLM Space Mapping**
```mermaid
graph TD
    subgraph "Ghidra Code Entity Space"
        A["ProgramLocation (currentLocation)"]
        B["Function (getCurrentFunction)"]
        C["Address (getCurrentAddress)"]
    end

    subgraph "GhidrAssist Logic Space"
        D["GhidrAssistPlugin"]
        E["LlmApi"]
        F["ContextMacros (#func, #addr)"]
    end

    subgraph "Natural Language Space"
        G["LLM Prompt"]
        H["Streaming Markdown Response"]
    end

    A -->|updates| D
    D -->|provides context| F
    B -->|decompiled via CodeUtils| F
    F -->|interpolates| G
    G -->|sent via LlmApiClient| E
    E -->|renders| H
```
*Sources: [src/main/java/ghidrassist/GhidrAssistPlugin.java:54-80](), [src/main/java/ghidrassist/LlmApi.java:53-95](), [docs/workflows/query-workflow.md:22-37]()*

## Troubleshooting Common Issues

*   **Plugin Not Visible**: Ensure the extension is enabled in the "Install Extensions" menu AND the "Configure" menu within CodeBrowser `[docs/getting-started.md:223-228]()`.
*   **Connection Errors**: If using Ollama, verify the service is running (`ollama serve`). If using cloud providers, verify API credits and key validity `[docs/getting-started.md:211-222]()`.
*   **Database Errors**: Ensure the user has write permissions to the directory specified for `ghidrassist_analysis.db` `[README.md:119-119]()`.

*Sources: [README.md:1-142](), [src/main/java/ghidrassist/GhidrAssistPlugin.java:1-125](), [src/main/java/ghidrassist/GhidrAssistProvider.java:1-81](), [src/main/java/ghidrassist/LlmApi.java:1-181](), [docs/getting-started.md:1-234]()*

---

# Page: Plugin Architecture & Entry Points

# Plugin Architecture & Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/resources/GhidrAssistIcons.java](src/main/java/ghidrassist/resources/GhidrAssistIcons.java)
- [src/main/java/ghidrassist/ui/GhidrAssistUI.java](src/main/java/ghidrassist/ui/GhidrAssistUI.java)
- [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java](src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java)
- [src/main/resources/images/icon.png](src/main/resources/images/icon.png)
- [src/main/resources/images/icon.svg](src/main/resources/images/icon.svg)

</details>



This section details the top-level structural components of GhidrAssist and how they integrate with the Ghidra docking framework. It covers the lifecycle management of the plugin, the coordination of UI components, and the mechanisms for tracking program state and user navigation events.

## Architectural Overview

GhidrAssist follows a modular, service-oriented architecture designed to bridge Ghidra's native Java environment with external LLM capabilities. The architecture is centered around four primary components that manage the transition from Ghidra's program database to the interactive AI assistant.

| Component | Role | Implementation |
| :--- | :--- | :--- |
| **Plugin Lifecycle** | Manages activation, disposal, and Ghidra event subscriptions. | `GhidrAssistPlugin` |
| **Docking Integration** | Integrates with Ghidra's UI framework as a dockable component. | `GhidrAssistProvider` |
| **UI Container** | Orchestrates the tabbed interface and view updates. | `GhidrAssistUI` |
| **Central Orchestrator** | Bridges UI events to background services and LLM logic. | `TabController` |

### System Entity Mapping
The following diagram illustrates the relationship between Ghidra's native objects and the GhidrAssist core classes.

```mermaid
graph TD
    subgraph "Ghidra Native Space"
        G_Tool["PluginTool"]
        G_Prog["Program"]
        G_Loc["ProgramLocation"]
    end

    subgraph "GhidrAssist Code Space"
        GAP["GhidrAssistPlugin"]
        GAPR["GhidrAssistProvider"]
        GAUI["GhidrAssistUI"]
        TC["TabController"]
        LAPI["LlmApi"]
    end

    G_Tool -->|owns| GAP
    GAP -->|extends| ProgramPlugin["ghidra.app.plugin.ProgramPlugin"]
    GAP -->|instantiates| GAPR
    GAPR -->|wraps| GAUI
    GAUI -->|instantiates| TC
    TC -->|manages| LAPI
    
    G_Loc -.->|notifies| GAP
    GAP -.->|locationChanged()| GAUI
```
Sources: [src/main/java/ghidrassist/GhidrAssistPlugin.java:29-42](), [src/main/java/ghidrassist/GhidrAssistProvider.java:25-33](), [src/main/java/ghidrassist/ui/GhidrAssistUI.java:27-31]()

## GhidrAssistPlugin: The Entry Point

`GhidrAssistPlugin` serves as the primary entry point. It extends `ProgramPlugin`, allowing it to automatically track the `currentProgram` and receive `locationChanged` events from the Ghidra framework.

### Key Responsibilities
*   **Initialization**: Instantiates the `GhidrAssistProvider` and registers the plugin within the `COMMON` category [src/main/java/ghidrassist/GhidrAssistPlugin.java:22-42]().
*   **State Tracking**: Provides helper methods to retrieve the `currentProgram`, `currentAddress`, and `currentFunction` [src/main/java/ghidrassist/GhidrAssistPlugin.java:60-80]().
*   **Event Dispatching**: Captures `locationChanged` events and forwards them to the UI layer for real-time updates [src/main/java/ghidrassist/GhidrAssistPlugin.java:54-58]().
*   **Context Detection**: Determines if the user is currently interacting with the Decompiler or the Disassembler via `checkLastActiveCodeView()` [src/main/java/ghidrassist/GhidrAssistPlugin.java:86-94]().

Sources: [src/main/java/ghidrassist/GhidrAssistPlugin.java:22-94]()

## GhidrAssistProvider: Docking Integration

The `GhidrAssistProvider` extends Ghidra's `ComponentProvider`. It acts as the bridge between the Swing-based `GhidrAssistUI` and the Ghidra `PluginTool`.

### Implementation Details
*   **UI Embedding**: It encapsulates the `GhidrAssistUI` panel and returns it via `getComponent()` to be rendered in a Ghidra window [src/main/java/ghidrassist/GhidrAssistProvider.java:35-39]().
*   **Global Actions**: It defines and adds `DockingAction` objects (such as the "Refresh" action) to the Ghidra toolbar [src/main/java/ghidrassist/GhidrAssistProvider.java:41-57]().
*   **Visual Identity**: Sets the plugin icon to the `ROBOT_ICON` defined in `GhidrAssistIcons` [src/main/java/ghidrassist/GhidrAssistProvider.java:32]().

Sources: [src/main/java/ghidrassist/GhidrAssistProvider.java:19-81](), [src/main/java/ghidrassist/resources/GhidrAssistIcons.java:7]()

## GhidrAssistUI & Tab Architecture

`GhidrAssistUI` is the top-level Swing container (`JPanel`) that holds the `JTabbedPane`. It is responsible for initializing all functional tabs and wiring them to the `TabController`.

### Tabbed Interface Composition
The UI is composed of several specialized tabs, each handled by the `TabController`:
1.  **ExplainTab**: Function and line-level explanations.
2.  **QueryTab**: Interactive chat and agentic investigation.
3.  **ActionsTab**: Bulk analysis and refactoring.
4.  **SemanticGraphTab**: Visual knowledge graph and Graph-RAG tools.
5.  **SymGraphTab**: Collaboration and synchronization.
6.  **RAGManagementTab**: Document indexing and retrieval.
7.  **SettingsTab**: LLM provider and plugin configuration.

### Initialization & Wiring
```java
public GhidrAssistUI(GhidrAssistPlugin plugin) {
    super(new BorderLayout());
    this.plugin = plugin;
    this.controller = new TabController(plugin); // Central Orchestrator
    
    // ... Tab instantiation ...
    this.explainTab = new ExplainTab(controller);
    this.queryTab = new QueryTab(controller);
    
    // Wire tabs back to controller for service orchestration
    controller.setExplainTab(explainTab);
    controller.setQueryTab(queryTab);
    // ...
}
```
Sources: [src/main/java/ghidrassist/ui/GhidrAssistUI.java:27-54](), [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:18-52]()

## Data Flow: Location Change Events

One of the most critical data flows in the plugin is the propagation of the user's cursor position in Ghidra to the LLM-powered features.

### Sequence of Events
1.  **Trigger**: User clicks a function or line in the Decompiler/Listing.
2.  **Capture**: `GhidrAssistPlugin.locationChanged(ProgramLocation loc)` is called by the Ghidra framework [src/main/java/ghidrassist/GhidrAssistPlugin.java:54]().
3.  **UI Update**: The plugin calls `GhidrAssistUI.updateLocation(loc)` [src/main/java/ghidrassist/GhidrAssistPlugin.java:56]().
4.  **Orchestration**: `GhidrAssistUI` updates the `ExplainTab` offset and triggers the `TabController` to refresh analysis [src/main/java/ghidrassist/ui/GhidrAssistUI.java:90-97]().
5.  **Refinement**: The `TabController` executes `handleLocationUpdate(loc)` to refresh context-sensitive data like line explanations [src/main/java/ghidrassist/ui/GhidrAssistUI.java:95]().

### Location Update Logic
```mermaid
sequenceDiagram
    participant G as Ghidra Framework
    participant P as GhidrAssistPlugin
    participant UI as GhidrAssistUI
    participant TC as TabController
    participant SGT as SemanticGraphTab

    G->>P: locationChanged(loc)
    P->>UI: updateLocation(loc)
    UI->>UI: explainTab.updateOffset(addr)
    UI->>TC: updateAnalysis(loc)
    UI->>TC: updateSemanticGraphLocation(loc)
    TC->>SGT: updateLocation(addr, name)
    UI->>TC: handleLocationUpdate(loc)
```
Sources: [src/main/java/ghidrassist/GhidrAssistPlugin.java:54-58](), [src/main/java/ghidrassist/ui/GhidrAssistUI.java:90-97](), [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:176-186]()

## LLM Integration Entry Point: LlmApi

While the UI manages the presentation, `LlmApi` is the entry point for all LLM interactions. It is initialized within the plugin context and provides the primary interface for sending requests.

### Core Capabilities
*   **Asynchronous Requests**: `sendRequestAsync` for standard streaming chat completions [src/main/java/ghidrassist/LlmApi.java:53-95]().
*   **Conversational Tooling**: `sendConversationalToolRequest` for multi-turn tool execution (ReAct/MCP) [src/main/java/ghidrassist/LlmApi.java:101-138]().
*   **Context Management**: Integrates with `ContextWindowManager` to ensure prompts stay within token limits [src/main/java/ghidrassist/LlmApi.java:125-127]().

Sources: [src/main/java/ghidrassist/LlmApi.java:27-138]()

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/apiprovider/APIProvider.java](src/main/java/ghidrassist/apiprovider/APIProvider.java)
- [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java](src/main/java/ghidrassist/apiprovider/APIProviderConfig.java)
- [src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java](src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java)
- [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java](src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java)
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java](src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java)

</details>



The **LLM Provider Layer** is the foundational subsystem of GhidrAssist responsible for all communication with Large Language Models. It provides a unified interface that abstracts away the differences between various AI platforms (e.g., OpenAI, Anthropic, local Ollama instances), handling network transport, request serialization, streaming response aggregation, and authentication.

### Provider Abstraction & Factory Pattern

At the heart of this layer is the `APIProvider` abstract class [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-24](). It defines the contract for chat completions, streaming, and tool execution. Providers are instantiated via a `ProviderRegistry` [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:14-14]() which uses specific factories for each `ProviderType` [src/main/java/ghidrassist/apiprovider/APIProvider.java:25-38]().

#### Provider Architecture

```mermaid
graph TD
    subgraph "API Provider Framework"
        Registry["ProviderRegistry"]
        Config["APIProviderConfig"]
        Base["APIProvider (Abstract)"]
        
        Registry -- "creates" --> Base
        Config -- "configures" --> Registry
    end

    subgraph "Concrete Implementations"
        OpenAI["OpenAIPlatformApiProvider"]
        Anthropic["AnthropicPlatformApiProvider"]
        Ollama["OllamaProvider"]
        Gemini["GeminiOAuthProvider"]
    end

    Base <|-- OpenAI
    Base <|-- Anthropic
    Base <|-- Ollama
    Base <|-- Gemini

    subgraph "Capabilities"
        Chat["ChatProvider"]
        Func["FunctionCallingProvider"]
        Embed["EmbeddingProvider"]
    end

    Base ..|> Chat
    Base ..|> Func
    Base ..|> Embed
```
**Sources:** [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-105](), [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:14-139](), [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:7-53]()

---

### Key Components

| Component | Description |
| :--- | :--- |
| `APIProvider` | The base class for all LLM backends, implementing `ChatProvider` [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-24](). |
| `APIProviderConfig` | Data object holding connection details like API keys, URLs, and model names [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:13-21](). |
| `ProviderRegistry` | A singleton registry that maps `ProviderType` to its respective `APIProviderFactory` [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:16-32](). |
| `ReasoningConfig` | Manages "thinking" or "reasoning" effort levels for models like OpenAI o1 or Claude 3.7 [src/main/java/ghidrassist/apiprovider/APIProvider.java:81-94](). |
| `RetryHandler` | Implements exponential backoff and rate-limit handling for API requests [src/main/java/ghidrassist/apiprovider/APIProvider.java:65-65](). |

---

### LLM Request Flow (Code to Provider Space)

This diagram illustrates how a request from the Ghidra environment (Code Space) is transformed into an LLM-compatible format (Provider Space).

```mermaid
sequenceDiagram
    participant UI as GhidrAssistUI
    participant TC as TabController
    participant Client as LlmApiClient
    participant Factory as ProviderRegistry
    participant Provider as APIProvider (Concrete)

    UI->>TC: User submits query
    TC->>Client: executeQuery(messages)
    Client->>Factory: createProvider(config)
    Factory-->>Client: Returns OpenAI/Anthropic/etc Provider
    Client->>Provider: streamChatCompletion(messages, handler)
    Provider->>Provider: buildClient() (OkHttpClient)
    Provider->>External LLM: HTTP POST (JSON Payload)
```
**Sources:** [src/main/java/ghidrassist/apiprovider/APIProvider.java:96-98](), [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:66-80](), [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:126-132]()

---

### Supported Providers & Capabilities
GhidrAssist supports a wide range of providers, from commercial APIs to local runners. Each provider may implement different capability interfaces depending on whether they support function calling (tools), embeddings, or streaming.

For details on specific provider implementations and how they normalize tool calls, see **[Supported Providers & Capabilities](#2.1)**.

### OAuth Authentication & Token Management
For providers like Google Gemini and OpenAI (OAuth mode), GhidrAssist includes a sophisticated authentication stack. This includes a local `OAuthCallbackServer` to capture browser redirects and managers for token refresh and persistence.

For details on the OAuth handshake and credential storage, see **[OAuth Authentication & Token Management](#2.2)**.

### Resilience & Error Handling
Network communication is inherently unreliable. The provider layer includes a robust `RetryHandler` that understands different failure modes—distinguishing between transient network errors, authentication failures, and rate limits.

For details on the exception hierarchy and reasoning configurations, see **[Resilience, Error Handling & Reasoning Config](#2.3)**.

---
**Sources:**
- [src/main/java/ghidrassist/apiprovider/APIProvider.java:24-166]()
- [src/main/java/ghidrassist/apiprovider/APIProviderConfig.java:7-149]()
- [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:1-157]()
- [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:35-132]()
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:25-120]()

---

# Page: Supported Providers & Capabilities

# Supported Providers & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/apiprovider/APIProviderConfigStore.java](src/main/java/ghidrassist/apiprovider/APIProviderConfigStore.java)
- [src/main/java/ghidrassist/apiprovider/AnthropicClaudeCliProvider.java](src/main/java/ghidrassist/apiprovider/AnthropicClaudeCliProvider.java)
- [src/main/java/ghidrassist/apiprovider/AnthropicPlatformApiProvider.java](src/main/java/ghidrassist/apiprovider/AnthropicPlatformApiProvider.java)
- [src/main/java/ghidrassist/apiprovider/AzureOpenAIProvider.java](src/main/java/ghidrassist/apiprovider/AzureOpenAIProvider.java)
- [src/main/java/ghidrassist/apiprovider/CodexInstructions.java](src/main/java/ghidrassist/apiprovider/CodexInstructions.java)
- [src/main/java/ghidrassist/apiprovider/GeminiOAuthProvider.java](src/main/java/ghidrassist/apiprovider/GeminiOAuthProvider.java)
- [src/main/java/ghidrassist/apiprovider/GeminiPlatformApiProvider.java](src/main/java/ghidrassist/apiprovider/GeminiPlatformApiProvider.java)
- [src/main/java/ghidrassist/apiprovider/LMStudioProvider.java](src/main/java/ghidrassist/apiprovider/LMStudioProvider.java)
- [src/main/java/ghidrassist/apiprovider/LiteLLMProvider.java](src/main/java/ghidrassist/apiprovider/LiteLLMProvider.java)
- [src/main/java/ghidrassist/apiprovider/OllamaProvider.java](src/main/java/ghidrassist/apiprovider/OllamaProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenAIOAuthProvider.java](src/main/java/ghidrassist/apiprovider/OpenAIOAuthProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenAIPlatformApiProvider.java](src/main/java/ghidrassist/apiprovider/OpenAIPlatformApiProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java](src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java)
- [src/main/java/ghidrassist/apiprovider/XaiPlatformApiProvider.java](src/main/java/ghidrassist/apiprovider/XaiPlatformApiProvider.java)
- [src/main/java/ghidrassist/apiprovider/factory/AnthropicClaudeCliProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/AnthropicClaudeCliProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/AnthropicPlatformApiProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/AnthropicPlatformApiProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/AzureOpenAIProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/AzureOpenAIProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/GeminiPlatformApiProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/GeminiPlatformApiProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/LMStudioProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/LMStudioProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/OllamaProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/OllamaProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/OpenWebUiProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/OpenWebUiProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/XaiPlatformApiProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/XaiPlatformApiProviderFactory.java)
- [src/main/java/ghidrassist/core/ActionParser.java](src/main/java/ghidrassist/core/ActionParser.java)

</details>



GhidrAssist implements a flexible provider architecture that abstracts various Large Language Model (LLM) backends into a unified interface. This allows the plugin to support diverse sources ranging from commercial SaaS platforms (OpenAI, Anthropic, Gemini) to local inference engines (Ollama, LM Studio) and proxy services (LiteLLM, Open WebUI).

## Provider Architecture & Capability Interfaces

Every backend extends the base `APIProvider` class [src/main/java/ghidrassist/apiprovider/APIProvider.java](). Functionality is segmented through Java interfaces, allowing the core logic to query a provider's capabilities before attempting specific operations.

### Core Capability Interfaces
*   **`ChatProvider`**: The baseline interface (implied by `APIProvider`) for text-based interaction via `createChatCompletion` and `streamChatCompletion`.
*   **`FunctionCallingProvider`**: Indicates support for structured tool usage [src/main/java/ghidrassist/apiprovider/capabilities/FunctionCallingProvider.java]().
*   **`ModelListProvider`**: Allows the UI to dynamically fetch available models from the backend [src/main/java/ghidrassist/apiprovider/capabilities/ModelListProvider.java]().
*   **`EmbeddingProvider`**: Supports generating vector embeddings for the Graph-RAG subsystem [src/main/java/ghidrassist/apiprovider/capabilities/EmbeddingProvider.java]().

### Data Flow: Request Normalization
The following diagram illustrates how different provider implementations normalize disparate API formats into the internal `ChatMessage` and `ToolCall` structures.

**Provider Normalization Flow**
```mermaid
graph TD
    subgraph "Internal Space"
        TC["TabController"]
        CM["ChatMessage Object"]
        TCN["ToolCall Normalization"]
    end

    subgraph "Provider Space (Code Entities)"
        OAI["OpenAIPlatformApiProvider"]
        ANT["AnthropicPlatformApiProvider"]
        GEM["GeminiOAuthProvider"]
        LIT["LiteLLMProvider"]
    end

    TC --> CM
    CM --> OAI
    CM --> ANT
    CM --> GEM

    OAI -- "JSON (chat/completions)" --> O_API["OpenAI API"]
    ANT -- "JSON (v1/messages)" --> A_API["Anthropic API"]
    GEM -- "Code Assist Envelope" --> G_API["Google Gemini API"]

    O_API -- "delta.content" --> TCN
    A_API -- "content_block_delta" --> TCN
    G_API -- "candidates[0].content" --> TCN
```
**Sources:** [src/main/java/ghidrassist/apiprovider/OpenAIPlatformApiProvider.java:106-132](), [src/main/java/ghidrassist/apiprovider/AnthropicPlatformApiProvider.java:84-113](), [src/main/java/ghidrassist/apiprovider/GeminiOAuthProvider.java:310-340]().

---

## Concrete Provider Implementations

### 1. OpenAI Platform & Azure OpenAI
`OpenAIPlatformApiProvider` serves as the reference implementation for OpenAI-compatible APIs. It handles standard `chat/completions` endpoints and implements exponential backoff for streaming via `executeStreamingWithRetry` [src/main/java/ghidrassist/apiprovider/OpenAIPlatformApiProvider.java:137-148]().

`AzureOpenAIProvider` extends this logic but requires a `deploymentName` and utilizes the `api-key` header instead of `Authorization: Bearer` [src/main/java/ghidrassist/apiprovider/AzureOpenAIProvider.java:38-53]().

### 2. Anthropic Platform & Claude CLI
The Anthropic integration supports two distinct paths:
*   **Platform API**: Uses the Messages API (`v1/messages`). It performs complex extraction of text blocks from the Anthropic response array [src/main/java/ghidrassist/apiprovider/AnthropicPlatformApiProvider.java:95-108]().
*   **Claude CLI**: A unique provider that proxies requests through the `claude` command-line tool, allowing users to leverage their existing CLI authentication without a direct API key [src/main/java/ghidrassist/apiprovider/AnthropicClaudeCliProvider.java:24-34](). It simulates streaming by chunking the CLI output [src/main/java/ghidrassist/apiprovider/AnthropicClaudeCliProvider.java:39-40]().

### 3. OAuth Providers (OpenAI & Gemini)
These providers implement specialized authentication flows for consumer-grade subscriptions:
*   **`OpenAIOAuthProvider`**: Routes requests through `chatgpt.com/backend-api/codex` using headers that mimic the official Codex CLI, such as `originator: codex_cli_rs` [src/main/java/ghidrassist/apiprovider/OpenAIOAuthProvider.java:41-53]().
*   **`GeminiOAuthProvider`**: Wraps requests in a "Code Assist" envelope for the `cloudcode-pa.googleapis.com` internal proxy [src/main/java/ghidrassist/apiprovider/GeminiOAuthProvider.java:27-41]().

### 4. Local Engines (Ollama, LM Studio, Open WebUI)
These providers focus on local inference compatibility:
*   **`OllamaProvider`**: Communicates with the local `api/chat` endpoint. It handles the specific Ollama stream format where each line is a standalone JSON object [src/main/java/ghidrassist/apiprovider/OllamaProvider.java:131-151]().
*   **`LMStudioProvider`**: Implements the OpenAI-compatible local server format, including support for local embedding models via `v1/embeddings` [src/main/java/ghidrassist/apiprovider/LMStudioProvider.java:22-27]().

### 5. LiteLLM Proxy
The `LiteLLMProvider` is a sophisticated wrapper that detects the underlying model family (e.g., Bedrock, Anthropic, Meta) from the model name or URL [src/main/java/ghidrassist/apiprovider/LiteLLMProvider.java:55-62](). It handles "Extended Thinking" (reasoning) by translating message formats for Anthropic models even when routed through AWS Bedrock [src/main/java/ghidrassist/apiprovider/LiteLLMProvider.java:21-31]().

---

## Tool-Call Normalization

GhidrAssist uses a unified `ActionParser` to handle the variety of ways LLMs return tool calls. This is critical for the "Agentic ReAct" mode where the model must call Ghidra-specific functions.

**Tool Call Normalization Logic**
```mermaid
graph LR
    subgraph "Input Formats"
        OAI_TC["OpenAI tool_calls"]
        ANT_TU["Anthropic tool_use"]
        RAW_JSON["Embedded Markdown JSON"]
    end

    subgraph "ActionParser (Code Entity)"
        AP["ActionParser.extractToolCallsJson"]
        C_ANT["convertAnthropicToolUseToToolCalls"]
        P_JSON["preprocessJsonResponse"]
    end

    OAI_TC --> AP
    ANT_TU --> C_ANT
    C_ANT --> AP
    RAW_JSON --> P_JSON
    P_JSON --> AP

    AP --> OUT["Standardized JsonArray"]
```
**Sources:** [src/main/java/ghidrassist/core/ActionParser.java:43-81](), [src/main/java/ghidrassist/core/ActionParser.java:122-159]().

### Key Normalization Functions:
*   **`convertAnthropicToolUseToToolCalls`**: Maps Anthropic's `tool_use` blocks (with `input` objects) to OpenAI's `tool_calls` format (with `arguments` strings) [src/main/java/ghidrassist/core/ActionParser.java:122-159]().
*   **`preprocessJsonResponse`**: Uses regex `(?s)^[']{3}(\\w+)?\\s*(.*?)\\s*[']{3}$` to extract JSON payloads accidentally wrapped in Markdown code blocks by the model [src/main/java/ghidrassist/core/ActionParser.java:164-180]().

---

## Capabilities Matrix

| Provider Implementation | Chat | Stream | Tool Calling | Embeddings | Auth Type |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `OpenAIPlatformApiProvider` | ✅ | ✅ | ✅ | ✅ | API Key |
| `AnthropicPlatformApiProvider`| ✅ | ✅ | ✅ | ❌ | API Key |
| `AzureOpenAIProvider` | ✅ | ✅ | ✅ | ✅ | API Key |
| `OllamaProvider` | ✅ | ✅ | ✅ | ✅ | None/Key |
| `LiteLLMProvider` | ✅ | ✅ | ✅ | ✅ | API Key |
| `OpenAIOAuthProvider` | ✅ | ✅ | ✅ | ❌ | OAuth PKCE |
| `GeminiOAuthProvider` | ✅ | ✅ | ✅ | ❌ | OAuth |
| `AnthropicClaudeCliProvider` | ✅ | ⚠️* | ✅ | ❌ | CLI Session |

*\*Simulated via chunking.*

**Sources:** [src/main/java/ghidrassist/apiprovider/OpenAIPlatformApiProvider.java:25](), [src/main/java/ghidrassist/apiprovider/AnthropicPlatformApiProvider.java:21](), [src/main/java/ghidrassist/apiprovider/OllamaProvider.java:27](), [src/main/java/ghidrassist/apiprovider/AnthropicClaudeCliProvider.java:35](), [src/main/java/ghidrassist/apiprovider/AzureOpenAIProvider.java:23-24]().

---

# Page: OAuth Authentication & Token Management

# OAuth Authentication & Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/apiprovider/APIProvider.java](src/main/java/ghidrassist/apiprovider/APIProvider.java)
- [src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/GeminiOAuthProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/OpenAIOAuthProviderFactory.java](src/main/java/ghidrassist/apiprovider/factory/OpenAIOAuthProviderFactory.java)
- [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java](src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java)
- [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java](src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java)
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java](src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java)
- [src/main/java/ghidrassist/apiprovider/oauth/OAuthTokenManager.java](src/main/java/ghidrassist/apiprovider/oauth/OAuthTokenManager.java)
- [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java](src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java)

</details>



GhidrAssist implements OAuth 2.0 flows to support first-party subscriptions for providers like OpenAI (ChatGPT Plus/Pro) and Google Gemini. This system allows users to authenticate via official browser-based flows rather than managing static API keys. The implementation includes local redirect capture, PKCE (Proof Key for Code Exchange) for security, and automated token refresh logic.

## OAuth Architecture Overview

The OAuth subsystem is built around specialized manager classes that handle the protocol specifics for each provider. These managers interface with a local HTTP server to capture redirect codes and persist credentials as JSON within the Ghidra configuration.

### Token Management Hierarchy

The system uses distinct managers for different OAuth implementations, though they share common patterns for PKCE and state management.

*   **`OpenAIOAuthTokenManager`**: Implements the flow for OpenAI Codex API [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:34-35]().
*   **`GeminiOAuthTokenManager`**: Handles Google Gemini CLI authentication [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:35-36]().
*   **`OAuthTokenManager`**: A base implementation used for Anthropic's Claude Pro/Max flows [src/main/java/ghidrassist/apiprovider/oauth/OAuthTokenManager.java:29-30]().

### Authentication Data Flow

The following diagram illustrates the transition from user interaction in the UI to the underlying OAuth protocol entities.

**OAuth Flow: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "User Interaction (UI Space)"
        A["'Login' Button Click"] --> B["Browser Opens"]
        F["Manual Paste Fallback"]
    end

    subgraph "Protocol Logic (Code Entity Space)"
        B --> C["OAuthTokenManager.startAuthorizationFlow()"]
        C --> D["OAuthCallbackServer.start()"]
        D --> E["HttpServer (Local)"]
        
        E --> G["OAuthCallbackServer.handleCallback()"]
        G --> H["CompletableFuture code"]
        
        F --> I["OAuthTokenManager.authenticateWithCode()"]
        H --> J["OAuthTokenManager.exchangeCodeForTokens()"]
        I --> J
        
        J --> K["JSON Persistence (Provider Key)"]
    end

    style E stroke-dasharray: 5 5
```
**Sources:** [src/main/java/ghidrassist/apiprovider/oauth/OAuthTokenManager.java:106-169](), [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:25-30](), [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:158-181]()

---

## OAuthCallbackServer

The `OAuthCallbackServer` is a lightweight, transient `com.sun.net.httpserver.HttpServer` used to capture the `code` parameter sent by the OAuth provider after a successful login.

*   **Dynamic Port Selection**: It attempts to bind to default ports (1455 for OpenAI, 1456 for Anthropic) and uses a fallback range if the ports are occupied [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:28-30]().
*   **CSRF Protection**: It validates the `state` parameter returned by the provider against the `pendingState` generated at the start of the flow [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:20-22]().
*   **Provider Specifics**:
    *   `forOpenAI(String state)`: Listens on `/auth/callback` [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:23-24]().
    *   `forAnthropic(String state)`: Listens on `/callback` [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:23-24]().
    *   `forGemini(String state)`: Handles Google-specific callback structures [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:118-121]().

**Sources:** [src/main/java/ghidrassist/apiprovider/oauth/OAuthCallbackServer.java:1-25]()

---

## Token Lifecycle & Persistence

Tokens are not stored in separate database tables; instead, the entire OAuth credential set (access token, refresh token, expiry, and metadata) is serialized to a JSON string and stored in the `key` field of the `APIProviderConfig` [src/main/java/ghidrassist/apiprovider/factory/OpenAIOAuthProviderFactory.java:26-27]().

### Refresh Mechanism

The managers implement an `isTokenExpired()` check that includes a 5-minute buffer (`EXPIRY_BUFFER_MS`) [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:45-46](). When a request is made and the token is stale, the `refreshAccessToken()` method is called using a `refreshLock` to prevent concurrent refresh attempts [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:49-54]().

**Token State Management**
| Field | Purpose | Source |
| :--- | :--- | :--- |
| `accessToken` | Bearer token for API requests | [OAuthTokenManager.java:47]() |
| `refreshToken` | Used to obtain new access tokens without user login | [OAuthTokenManager.java:48]() |
| `expiresAt` | Unix timestamp (ms) of token expiration | [OAuthTokenManager.java:49]() |
| `accountId` | (OpenAI Only) Target organization/account ID | [OpenAIOAuthTokenManager.java:55]() |
| `projectId` | (Gemini Only) Google Cloud project identifier | [GeminiOAuthTokenManager.java:60]() |

---

## Implementation Details by Provider

### OpenAI (Codex)
Uses the official Codex CLI Client ID (`app_EMoamEEZ73f0CkXaXp7hrann`) [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:37](). It utilizes PKCE `S256` for the code challenge [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:134](). It also extracts the `accountId` from the JWT or account list to support organization-level subscriptions [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:29-30]().

### Google Gemini
Supports two distinct flows:
1.  **Browser Flow**: Standard redirect-based flow without PKCE, relying on the `state` parameter for CSRF [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:103-109]().
2.  **Headless Flow**: Uses PKCE `S256` and a manual redirect URI (`https://codeassist.google.com/authcode`) for environments where a local server cannot be reached [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:152-162]().

It also performs "Project Discovery" via the `loadCodeAssist` and `onboardUser` endpoints to identify the correct Google Cloud Project ID for the user [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:30-31]().

### Manual Fallback Flow
If the `OAuthCallbackServer` fails (e.g., port conflict or firewall), the system provides a fallback where the user manually pastes the authorization code into the Ghidra UI. The manager then calls `authenticateWithCode(String code)` to complete the exchange [src/main/java/ghidrassist/apiprovider/oauth/GeminiOAuthTokenManager.java:171-176]().

---

## Integration with APIProvider

OAuth-based providers are instantiated via specialized factories in the `ProviderRegistry` [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:135-136]().

**Provider Initialization Sequence**
```mermaid
sequenceDiagram
    participant PR as ProviderRegistry
    participant F as OpenAIOAuthProviderFactory
    participant P as OpenAIOAuthProvider
    participant M as OpenAIOAuthTokenManager

    PR->>F: createProvider(config)
    F->>P: new(config.key)
    Note over P: config.key contains JSON credentials
    P->>M: new(jsonCredentials)
    M->>M: loadFromJson()
    P-->>PR: return APIProvider
```
**Sources:** [src/main/java/ghidrassist/apiprovider/factory/ProviderRegistry.java:66-80](), [src/main/java/ghidrassist/apiprovider/factory/OpenAIOAuthProviderFactory.java:16-31](), [src/main/java/ghidrassist/apiprovider/oauth/OpenAIOAuthTokenManager.java:80-85]()

---

# Page: Resilience, Error Handling & Reasoning Config

# Resilience, Error Handling & Reasoning Config

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.project](.project)
- [build.gradle](build.gradle)
- [src/main/java/ghidrassist/apiprovider/APIProviderLogger.java](src/main/java/ghidrassist/apiprovider/APIProviderLogger.java)
- [src/main/java/ghidrassist/apiprovider/ErrorAction.java](src/main/java/ghidrassist/apiprovider/ErrorAction.java)
- [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java](src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java)
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java](src/main/java/ghidrassist/apiprovider/ReasoningConfig.java)
- [src/main/java/ghidrassist/apiprovider/RetryHandler.java](src/main/java/ghidrassist/apiprovider/RetryHandler.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/APIProviderException.java](src/main/java/ghidrassist/apiprovider/exceptions/APIProviderException.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/AuthenticationException.java](src/main/java/ghidrassist/apiprovider/exceptions/AuthenticationException.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/NetworkException.java](src/main/java/ghidrassist/apiprovider/exceptions/NetworkException.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/RateLimitException.java](src/main/java/ghidrassist/apiprovider/exceptions/RateLimitException.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/ResponseException.java](src/main/java/ghidrassist/apiprovider/exceptions/ResponseException.java)
- [src/main/java/ghidrassist/apiprovider/exceptions/StreamCancelledException.java](src/main/java/ghidrassist/apiprovider/exceptions/StreamCancelledException.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java)

</details>



This section documents the mechanisms GhidrAssist employs to ensure robust communication with LLM providers, handle failures gracefully, and configure advanced model reasoning behaviors. The system utilizes a structured exception hierarchy, an automated retry mechanism with exponential backoff, and a unified configuration for "extended thinking" models.

## API Provider Exception Hierarchy

GhidrAssist implements a comprehensive exception hierarchy rooted in `APIProviderException`. This structure allows the plugin to distinguish between transient failures (like network glitches) and terminal failures (like invalid API keys), enabling intelligent recovery strategies.

### Exception Classes
| Class | Purpose | Error Category |
| :--- | :--- | :--- |
| `APIProviderException` | Base class for all API errors. | Multiple [src/main/java/ghidrassist/apiprovider/exceptions/APIProviderException.java:6-24]() |
| `AuthenticationException` | Failures related to API keys or permissions. | `AUTHENTICATION` [src/main/java/ghidrassist/apiprovider/exceptions/AuthenticationException.java:6-21]() |
| `NetworkException` | Low-level connectivity issues (DNS, SSL, Timeouts). | `NETWORK` [src/main/java/ghidrassist/apiprovider/exceptions/NetworkException.java:6-46]() |
| `RateLimitException` | HTTP 429 errors from providers. | `RATE_LIMIT` [src/main/java/ghidrassist/apiprovider/exceptions/RateLimitException.java:6-24]() |
| `ResponseException` | Malformed or unexpected JSON responses. | `RESPONSE_ERROR` [src/main/java/ghidrassist/apiprovider/exceptions/ResponseException.java:1-5]() |
| `StreamCancelledException` | Thrown when a streaming response is interrupted. | `CANCELLED` [src/main/java/ghidrassist/apiprovider/exceptions/StreamCancelledException.java:1-5]() |

### Error Categories and Logic
The `ErrorCategory` enum defines whether an error should trigger an automatic retry. For example, `RATE_LIMIT` and `NETWORK` errors are flagged as retryable, whereas `AUTHENTICATION` and `CONFIGURATION` errors are not [src/main/java/ghidrassist/apiprovider/exceptions/APIProviderException.java:15-36]().

**Sources:**
- [src/main/java/ghidrassist/apiprovider/exceptions/APIProviderException.java:6-59]()
- [src/main/java/ghidrassist/apiprovider/exceptions/AuthenticationException.java:6-21]()
- [src/main/java/ghidrassist/apiprovider/exceptions/NetworkException.java:6-46]()
- [src/main/java/ghidrassist/apiprovider/exceptions/RateLimitException.java:6-24]()

---

## Retry Mechanism & Resilience

The `RetryHandler` is the central component for managing transient failures. It implements an exponential backoff strategy with randomized jitter to prevent "thundering herd" issues against API endpoints.

### Retry Logic Flow
The handler wraps operations (Suppliers, Callables, or Runnables) and monitors for `APIProviderException`.

1.  **Detection**: When an exception occurs, `shouldRetry()` checks the `ErrorCategory` [src/main/java/ghidrassist/apiprovider/RetryHandler.java:82-107]().
2.  **Backoff Calculation**: 
    *   If a `RateLimitException` provides a `retryAfterSeconds` value, the system respects it [src/main/java/ghidrassist/apiprovider/RetryHandler.java:127-130]().
    *   Otherwise, it applies a random backoff between 10 and 30 seconds [src/main/java/ghidrassist/apiprovider/RetryHandler.java:14-15]().
3.  **Execution**: The handler attempts the operation up to 50 times (default) before finally propagating the exception [src/main/java/ghidrassist/apiprovider/RetryHandler.java:13-42]().

### Resilience Data Flow
The following diagram illustrates how a request travels through the retry logic and how errors are logged.

**Title: Request Resilience and Error Logging Flow**
```mermaid
sequenceDiagram
    participant C as LlmApiClient
    participant RH as RetryHandler
    participant API as LLM_Provider_Endpoint
    participant L as APIProviderLogger

    C->>RH: executeWithRetry(operation)
    loop Up to 50 Retries
        RH->>API: call()
        alt Success
            API-->>RH: JSON Response
            RH-->>C: Result
        else Transient Error (RateLimit/Network)
            API-->>RH: APIProviderException
            RH->>L: logRetry(attempt, category)
            Note over RH: calculateWaitTime()
            RH->>RH: Thread.sleep(waitTime)
        else Terminal Error (Auth/Config)
            API-->>RH: APIProviderException
            RH->>L: logError(source, exception)
            RH-->>C: throw terminal exception
        end
    end
```
**Sources:**
- [src/main/java/ghidrassist/apiprovider/RetryHandler.java:12-137]()
- [src/main/java/ghidrassist/apiprovider/APIProviderLogger.java:13-50]()

---

## Reasoning Configuration

GhidrAssist supports models with "extended thinking" or "reasoning" capabilities (e.g., OpenAI o1, Anthropic Claude 3.7 Sonnet). The `ReasoningConfig` class abstracts the provider-specific parameters into a unified `EffortLevel` [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:11-18]().

### Effort Level Mapping
The system translates the internal `EffortLevel` (NONE, LOW, MEDIUM, HIGH) into specific API fields:

| Provider | Parameter Type | Mapping Logic |
| :--- | :--- | :--- |
| **Anthropic** | `thinking.budget_tokens` | LOW: 2k, MEDIUM: 10k, HIGH: 25k [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:60-71]() |
| **OpenAI / Azure** | `reasoning_effort` | "low", "medium", "high" strings [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:49-54]() |
| **Ollama / OpenWebUI** | `think` | Boolean or effort string [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:79-86]() |

**Sources:**
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:11-113]()

---

## Error Handling & UI Integration

GhidrAssist translates technical exceptions into user-actionable feedback through `ErrorMessageBuilder` and `ErrorAction`.

### User-Friendly Error Construction
The `ErrorMessageBuilder` generates multi-part messages consisting of a base description and a specific suggestion for the user [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java:13-22]().

*   **SSL Failures**: Suggests disabling TLS verification for local servers [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java:82-84]().
*   **Context Length**: Suggests reducing query length or switching models [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java:100-102]().
*   **Authentication**: Directs the user to the Settings tab to verify API keys [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java:76-77]().

### Error Actions
The `ErrorAction` class facilitates UI buttons within error dialogs, allowing users to quickly resolve issues.

**Title: Error Action UI Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserError["'Connection failed to OpenAI'"]
        Suggestion["'Try enabling Disable TLS Verification'"]
    end

    subgraph "Code Entity Space"
        NE["NetworkException (SSL_ERROR)"]
        EMB["ErrorMessageBuilder.buildSuggestion()"]
        EA["ErrorAction.createSettingsAction()"]
        ST["SettingsTab.java"]
    end

    UserError --> NE
    NE --> EMB
    EMB --> EA
    EA -- "Triggers" --> ST
```

**Sources:**
- [src/main/java/ghidrassist/apiprovider/ErrorMessageBuilder.java:13-113]()
- [src/main/java/ghidrassist/apiprovider/ErrorAction.java:10-101]()
- [src/main/java/ghidrassist/apiprovider/APIProviderLogger.java:97-129]()

---

# Page: Core Request Pipeline

# Core Request Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/core/LlmApiClient.java](src/main/java/ghidrassist/core/LlmApiClient.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java](src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)

</details>



The **Core Request Pipeline** governs the lifecycle of a user query as it moves from the Ghidra UI, through orchestration services, into the LLM provider layer, and back to the user as a rendered response. This pipeline is designed to handle multiple interaction modes, including standard chat, retrieval-augmented generation (RAG), and autonomous agentic investigation.

## Pipeline Architecture Overview

The pipeline follows a delegated architecture where the `TabController` acts as the primary UI event coordinator, while specialized services handle the logic of prompt construction, tool execution, and state persistence.

### High-Level Request Flow
The following diagram illustrates the path of a request through the system's core components:

**Diagram: Request Flow from UI to LLM**
```mermaid
graph TD
    subgraph "UI Space (Swing)"
        A["QueryTab / ExplainTab"] -- "User Input / Action" --> B["TabController"]
    end

    subgraph "Orchestration Space"
        B -- "Submit Query" --> C["QueryService"]
        C -- "Context / Macros / RAG" --> D["LlmApi"]
        D -- "Task Management" --> E["LlmTaskExecutor"]
    end

    subgraph "LLM Client Space"
        E -- "Execute" --> F["LlmApiClient"]
        F -- "Provider Logic" --> G["APIProvider (OpenAI/Anthropic/etc)"]
    end

    G -- "Streaming Delta" --> H["StreamingMarkdownRenderer"]
    H -- "HTML Update" --> A
```
**Sources:** [src/main/java/ghidrassist/core/TabController.java:54-65](), [src/main/java/ghidrassist/LlmApi.java:27-41](), [src/main/java/ghidrassist/services/QueryService.java:49-58]()

---

## Core Components

### TabController: The Orchestrator
The `TabController` is the central hub for all UI-driven requests. It manages the lifecycle of background tasks and ensures that the UI remains responsive during long-running LLM operations. It delegates specific domain logic to sub-controllers like `SymGraphController` and `SemanticGraphController`.
*   **Safety Scheduling:** Uses a `ScheduledExecutorService` named `safetyScheduler` to manage timeouts and prevent orphaned tasks [src/main/java/ghidrassist/core/TabController.java:110-111]().
*   **State Management:** Tracks active queries via `isQueryRunning` and `isCancelling` flags to prevent race conditions [src/main/java/ghidrassist/core/TabController.java:95-98]().
*   **Details:** For more information on UI event coordination, see [TabController & QueryService Orchestration](#3.1).

### QueryService: Business Logic & Context
The `QueryService` is responsible for preparing the data that will be sent to the LLM. It handles:
*   **Macro Processing:** Expanding Ghidra-specific macros (e.g., current function code) into the prompt [src/main/java/ghidrassist/services/QueryService.java:138-139]().
*   **RAG Injection:** Querying the Lucene index or Knowledge Graph to append relevant context [src/main/java/ghidrassist/services/QueryService.java:140-146]().
*   **Persistence:** Saving conversations to `AnalysisDB` via `ChatHistoryDAO` [src/main/java/ghidrassist/services/QueryService.java:105-113]().

### LlmApi & LlmApiClient: The Communication Layer
`LlmApi` provides a high-level interface for sending requests, while `LlmApiClient` handles the low-level provider configurations.
*   **LlmTaskExecutor:** Manages the threading for asynchronous streaming requests [src/main/java/ghidrassist/LlmApi.java:39-40]().
*   **ResponseProcessor:** Handles text filtering and sanitization of the LLM output [src/main/java/ghidrassist/LlmApi.java:38-38]().
*   **APIProvider:** The concrete implementation (e.g., OpenAI, Anthropic) that performs the actual network I/O [src/main/java/ghidrassist/core/LlmApiClient.java:22-22]().

---

## Request Execution Modes

GhidrAssist supports three primary modes of operation, each utilizing the pipeline differently:

| Mode | Pipeline Path | Description |
| :--- | :--- | :--- |
| **Standard Chat** | `TabController` → `QueryService` → `LlmApi` | Direct multi-turn conversation with the LLM. |
| **Agentic (ReAct)** | `TabController` → `ReActOrchestrator` → `ConversationalToolHandler` | Autonomous loop of "Think-Act-Observe" using tools to investigate the binary. |
| **Tool-Enabled** | `LlmApi` → `ConversationalToolHandler` → `ToolRegistry` | The LLM can call Ghidra-native or MCP tools to gather data before responding. |

**Diagram: Tool-Enhanced Request Pipeline**
This diagram shows how the pipeline bridges the "Natural Language Space" of the LLM with the "Code Entity Space" of the Ghidra database.

```mermaid
graph LR
    subgraph "Natural Language Space"
        LLM["LLM Model"]
        CTH["ConversationalToolHandler"]
    end

    subgraph "Code Entity Space (Ghidra)"
        TR["ToolRegistry"]
        NTM["NativeToolManager"]
        MCM["MCPToolManager"]
        ADB["AnalysisDB"]
    end

    LLM -- "Function Call (JSON)" --> CTH
    CTH -- "Dispatch" --> TR
    TR -- "Execute" --> NTM
    TR -- "Execute" --> MCM
    NTM -- "Read/Write" --> ADB
    ADB -- "Result" --> NTM
    NTM -- "Observation" --> CTH
    CTH -- "Context Update" --> LLM
```
**Sources:** [src/main/java/ghidrassist/LlmApi.java:128-132](), [src/main/java/ghidrassist/services/QueryService.java:96-103](), [src/main/java/ghidrassist/core/LlmApiClient.java:44-47]()

---

## Child Pages

For deep dives into the specific subsystems mentioned above, refer to the following pages:

*   **[TabController & QueryService Orchestration](#3.1)**: Detailed look at background threading, safety schedulers, and context injection.
*   **[Agentic ReAct Mode](#3.2)**: Explains the autonomous `ReActOrchestrator` loop and iteration history.
*   **[Tool Registry & Native Tools](#3.3)**: Documentation on `ToolRegistry`, Ghidra transactions, and the `ToolApprovalService`.
*   **[Context Window Management](#3.4)**: How the system monitors token usage and performs LLM-based compaction/summarization.

**Sources:** [README.md:72-97](), [src/main/java/ghidrassist/core/TabController.java:54-65]()

---

# Page: TabController & QueryService Orchestration

# TabController & QueryService Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/ResponseProcessor.java](src/main/java/ghidrassist/core/ResponseProcessor.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/services/CodeAnalysisService.java](src/main/java/ghidrassist/services/CodeAnalysisService.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)

</details>



The **Core Request Pipeline** in GhidrAssist is managed by the orchestration between the `TabController` and the `QueryService`. While `TabController` acts as the central hub for UI event coordination and task lifecycle management, `QueryService` provides the business logic for conversation persistence, context injection, and tool integration.

## TabController: UI & Event Coordinator

`TabController` is the primary mediator between the Ghidra UI components (Tabs) and the background services. It manages the lifecycle of LLM requests, handles asynchronous task execution, and ensures UI responsiveness through thread management and safety scheduling.

### Key Responsibilities
*   **UI Event Coordination**: Routes user actions from tabs (e.g., clicking "Explain Function") to the appropriate services [src/main/java/ghidrassist/core/TabController.java:56-56]().
*   **Task Lifecycle Management**: Oversees the execution of background workers and LLM API requests, ensuring they are properly initialized and cancelled [src/main/java/ghidrassist/core/TabController.java:57-57]().
*   **Safety Scheduling**: Utilizes a `ScheduledExecutorService` (the `safetyScheduler`) to force-reset UI states if background operations hang or fail to report completion [src/main/java/ghidrassist/core/TabController.java:111-111]().
*   **Sub-controller Delegation**: Decomposes complex logic into specialized controllers like `SymGraphController` and `SemanticGraphController` [src/main/java/ghidrassist/core/TabController.java:82-84]().

### Request Orchestration Flow
When a user triggers an explanation or query, `TabController` follows a standardized execution pattern managed via `OperationStateManager` and `StreamingResponseManager`.

| Function | Description | Source |
| :--- | :--- | :--- |
| `handleExplainFunction` | Retrieves function code (C or Assembly), creates an analysis request via `CodeAnalysisService`, and manages the streaming response in the Explain Tab. | [src/main/java/ghidrassist/core/TabController.java:233-242]() |
| `handleExplainLine` | Similar to function explanation but focused on the specific `Address` at the current `ProgramLocation`. | [src/main/java/ghidrassist/core/TabController.java:346-355]() |
| `handleQuerySubmit` | Processes multi-turn chat queries, including macro expansion and RAG context injection. | [src/main/java/ghidrassist/core/TabController.java:543-552]() |
| `handleLocationUpdate` | Synchronizes the UI when the user navigates in Ghidra, updating the current function context. | [src/main/java/ghidrassist/core/TabController.java:1024-1033]() |

### Threading and Safety
To prevent UI freezes, all LLM requests are sent asynchronously. The `OperationStateManager` tracks the `isQueryRunning` state [src/main/java/ghidrassist/core/OperationStateManager.java:25-25](). If a user clicks "Stop", `cancelCurrentOperation()` is called, which signals the `LlmApi` to abort the HTTP request and triggers a `scheduleSafetyReset()` to ensure the UI returns to a ready state within 5 seconds even if the network stack hangs [src/main/java/ghidrassist/core/OperationStateManager.java:122-157]().

**Sources:** [src/main/java/ghidrassist/core/TabController.java:54-124](), [src/main/java/ghidrassist/core/OperationStateManager.java:1-190]().

---

## QueryService: Conversation & Context Logic

`QueryService` is the backend engine for the Chat/Query interface. It manages the state of the current conversation and prepares the data payload sent to the LLM.

### Context Window & RAG Injection
One of the primary roles of `QueryService` is managing what information is included in the prompt.
1.  **Macro Processing**: Calls `QueryProcessor.processMacrosInQuery` to replace tokens like `$F` with the current function's code [src/main/java/ghidrassist/services/QueryService.java:138-138]().
2.  **RAG Context**: If RAG is enabled, it uses `QueryProcessor.appendRAGContext` to perform a similarity search against the Knowledge Graph and inject relevant snippets into the prompt [src/main/java/ghidrassist/services/QueryService.java:140-146]().
3.  **Context Monitoring**: Tracks token usage and notifies the UI via a `contextStatusConsumer` when the context window is nearing limits [src/main/java/ghidrassist/services/QueryService.java:86-88]().

### Conversation Persistence
Ghidrassist uses a sophisticated persistence stack to ensure chat history survives restarts:
*   **ChatSessionManager**: Manages the lifecycle of thread-safe chat sessions [src/main/java/ghidrassist/services/QueryService.java:113-113]().
*   **MessageStore**: Provides in-memory storage for the active conversation [src/main/java/ghidrassist/services/QueryService.java:109-109]().
*   **ChatHistoryDAO**: Interface for SQLite-backed persistence of messages and sessions [src/main/java/ghidrassist/services/QueryService.java:110-112]().

### Tool & Approval Integration
`QueryService` initializes the `ToolRegistry` and wires it to the `ToolApprovalService`. This ensures that any tool call generated by the LLM (e.g., `ga_rename_function`) is intercepted for user approval based on its `ToolRiskTier` [src/main/java/ghidrassist/services/QueryService.java:116-119]().

**Sources:** [src/main/java/ghidrassist/services/QueryService.java:59-152](), [src/main/java/ghidrassist/core/QueryProcessor.java:1-10]().

---

## Orchestration Architecture

The following diagram illustrates how a user request flows from the UI through the controller and service layers.

### Request Pipeline Flow
"This diagram bridges the **Natural Language Space** (User Query) to the **Code Entity Space** (Ghidra Objects & LLM Requests)."

```mermaid
graph TD
    subgraph "UI Space (GhidrAssistUI)"
        QT["QueryTab"]
        ET["ExplainTab"]
    end

    subgraph "Controller Layer (TabController)"
        TC["TabController"]
        OSM["OperationStateManager"]
        SRM["StreamingResponseManager"]
    end

    subgraph "Service Layer"
        QS["QueryService"]
        CAS["CodeAnalysisService"]
        TR["ToolRegistry"]
        TAS["ToolApprovalService"]
    end

    subgraph "Ghidra Code Space"
        PROG["Program (ExecutableSHA256)"]
        FUNC["Function (EntryPoint)"]
    end

    QT -- "handleQuerySubmit()" --> TC
    ET -- "handleExplainFunction()" --> TC
    
    TC -- "Check State" --> OSM
    TC -- "Get Context" --> QS
    TC -- "Get Code" --> CAS
    
    CAS -- "CodeUtils.getFunctionCode()" --> FUNC
    QS -- "QueryProcessor.processMacros()" --> PROG
    
    QS -- "Tool Call Execution" --> TR
    TR -- "Security Check" --> TAS
    
    TC -- "sendRequestAsync()" --> LLM["LlmApi"]
    LLM -- "Streaming Delta" --> SRM
    SRM -- "RenderUpdate" --> QT
```
**Sources:** [src/main/java/ghidrassist/core/TabController.java:65-156](), [src/main/java/ghidrassist/services/QueryService.java:90-123](), [src/main/java/ghidrassist/core/OperationStateManager.java:118-157]().

---

## Data Flow: Code to Prompt

The transformation of Ghidra code entities into LLM prompts involves several specialized utility classes.

### Code Processing Logic
| Class | Role |
| :--- | :--- |
| `CodeUtils` | Extracts decompiler output or disassembly from Ghidra's `Function` objects [src/main/java/ghidrassist/core/CodeUtils.java:13-13](). |
| `ResponseProcessor` | Filters out `<think>` blocks from streaming responses to keep the UI clean [src/main/java/ghidrassist/core/ResponseProcessor.java:9-12](). |
| `StreamingMarkdownRenderer` | Progressively converts raw Markdown chunks into HTML for real-time display in the JEditorPane [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:5-10](). |

### Entity Mapping Diagram
"This diagram shows the mapping between Ghidra's internal representation and the text-based space processed by the LLM."

```mermaid
graph LR
    subgraph "Ghidra Entity"
        GF["ghidra.program.model.listing.Function"]
        GA["ghidra.program.model.address.Address"]
    end

    subgraph "Extraction Logic"
        CU["CodeUtils"]
        QP["QueryProcessor"]
    end

    subgraph "Prompt Space"
        PC["pseudo-C Code Block"]
        ASM["Assembly Code Block"]
        RAG["RAG Context Snippets"]
    end

    GF -- "getFunctionCode()" --> CU
    GA -- "getLineCode()" --> CU
    CU -- "Markdown Wrap" --> PC
    CU -- "Markdown Wrap" --> ASM
    QP -- "FTS Search" --> RAG
    
    PC --> REQ["QueryRequest"]
    ASM --> REQ
    RAG --> REQ
```
**Sources:** [src/main/java/ghidrassist/services/CodeAnalysisService.java:34-81](), [src/main/java/ghidrassist/services/QueryService.java:130-152](), [src/main/java/ghidrassist/core/ResponseProcessor.java:28-33]().

---

# Page: Agentic ReAct Mode

# Agentic ReAct Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/agent/react/ContextSummarizer.java](src/main/java/ghidrassist/agent/react/ContextSummarizer.java)
- [src/main/java/ghidrassist/agent/react/ConversationHistoryManager.java](src/main/java/ghidrassist/agent/react/ConversationHistoryManager.java)
- [src/main/java/ghidrassist/agent/react/FindingsCache.java](src/main/java/ghidrassist/agent/react/FindingsCache.java)
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java](src/main/java/ghidrassist/agent/react/ReActOrchestrator.java)
- [src/main/java/ghidrassist/agent/react/ReActPrompts.java](src/main/java/ghidrassist/agent/react/ReActPrompts.java)
- [src/main/java/ghidrassist/agent/react/ReActResult.java](src/main/java/ghidrassist/agent/react/ReActResult.java)
- [src/main/java/ghidrassist/agent/react/TodoListManager.java](src/main/java/ghidrassist/agent/react/TodoListManager.java)
- [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java](src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java)
- [src/main/java/ghidrassist/context/ContextStatus.java](src/main/java/ghidrassist/context/ContextStatus.java)
- [src/main/java/ghidrassist/context/ContextWindowConfig.java](src/main/java/ghidrassist/context/ContextWindowConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowListener.java](src/main/java/ghidrassist/context/ContextWindowListener.java)
- [src/main/java/ghidrassist/context/ContextWindowManager.java](src/main/java/ghidrassist/context/ContextWindowManager.java)
- [src/main/java/ghidrassist/core/ConversationalToolHandler.java](src/main/java/ghidrassist/core/ConversationalToolHandler.java)

</details>



The **Agentic ReAct Mode** in GhidrAssist implements an autonomous investigation loop based on the "Reason + Act" (ReAct) paradigm. This mode allows the LLM to move beyond single-turn queries by systematically planning an investigation, executing tools to gather evidence, reflecting on discoveries, and synthesizing a final answer within the Ghidra environment.

### ReActOrchestrator Lifecycle

The `ReActOrchestrator` is the central controller for the agentic loop. It manages the transition between phases and maintains the high-level state of the investigation, including the iteration budget and findings cache [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:45-69]().

#### Investigation Phases
The orchestrator drives the conversation through four distinct phases:

1.  **Planning**: The agent receives the user objective and initial context (e.g., current function code) and proposes a 3-5 step investigation plan [src/main/java/ghidrassist/agent/react/ReActPrompts.java:57-85]().
2.  **Iteration (Think-Act-Observe)**: The agent enters a loop where it selects a task from the todo list, calls tools via the `ConversationalToolHandler`, and observes the output [src/main/java/ghidrassist/agent/react/ReActPrompts.java:91-136]().
3.  **Reflection**: After tool execution, the agent evaluates if the current findings are sufficient or if the plan needs adaptation (adding or removing tasks) [src/main/java/ghidrassist/agent/react/TodoListManager.java:124-175]().
4.  **Synthesis**: Once the objective is met or the iteration budget is exhausted, the agent generates a comprehensive final answer based on the accumulated `FindingsCache` [src/main/java/ghidrassist/agent/react/ReActResult.java:59-90]().

#### ReAct Lifecycle Flow
The following diagram illustrates how the `ReActOrchestrator` manages the transition between investigation states and interacts with internal managers.

**Investigation State Machine**
```mermaid
graph TD
    "START[Start_Request]" --> "PLAN[Planning_Phase]"
    "PLAN" --> "INIT_TODO[TodoListManager.initializeFromLLMResponse]"
    "INIT_TODO" --> "LOOP_START{Iteration_Budget_Remaining?}"
    
    "LOOP_START" -- "Yes" --> "THINK[Reasoning_Step]"
    "THINK" --> "ACT[ConversationalToolHandler.startConversation]"
    "ACT" --> "OBSERVE[FindingsCache.extractFromToolOutput]"
    "OBSERVE" --> "REFLECT[Reflection_Step]"
    "REFLECT" --> "UPDATE_TODO[TodoListManager.updateFromReflection]"
    "UPDATE_TODO" --> "LOOP_START"
    
    "LOOP_START" -- "No/Complete" --> "SYNTHESIS[Synthesis_Phase]"
    "SYNTHESIS" --> "RESULT[ReActResult.build]"
    "RESULT" --> "END[End_Analysis]"
```
Sources: `[src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:45-117]()`, `[src/main/java/ghidrassist/agent/react/TodoListManager.java:53-106]()`, `[src/main/java/ghidrassist/agent/react/FindingsCache.java:105-133]()`.

---

### ConversationalToolHandler

The `ConversationalToolHandler` manages the low-level mechanics of multi-turn tool calling. It is responsible for sending requests to the `LlmApiClient`, handling streaming responses, and executing tools registered in the `ToolRegistry` [src/main/java/ghidrassist/core/ConversationalToolHandler.java:33-44]().

#### Key Capabilities
*   **Multi-turn Loop**: It continues the conversation as long as the LLM's `finish_reason` is `tool_calls`, up to a configurable `maxToolRounds` [src/main/java/ghidrassist/core/ConversationalToolHandler.java:116-120]().
*   **Orphaned Tool Call Repair**: Before sending history to the LLM, it uses the `ContextWindowManager` to identify and remove "orphaned" tool calls—assistant messages requesting a tool without a corresponding tool result message—which often cause API errors [src/main/java/ghidrassist/context/ContextWindowManager.java:61-66]().
*   **Provider-Specific Streaming**: It normalizes tool-call deltas from different providers (OpenAI, Anthropic, etc.) into a unified format for execution [src/main/java/ghidrassist/core/ConversationalToolHandler.java:33-44]().

Sources: `[src/main/java/ghidrassist/core/ConversationalToolHandler.java:125-156]()`, `[src/main/java/ghidrassist/context/ContextWindowManager.java:61-66]()`.

---

### State and Progress Management

GhidrAssist uses specialized managers to track the agent's internal state and ensure it remains within the LLM's operational constraints.

#### TodoListManager
Tracks the evolution of the investigation plan. It parses markdown checklists from LLM responses and supports dynamic updates where the agent can "ADD" or "REMOVE" tasks based on reflection [src/main/java/ghidrassist/agent/react/TodoListManager.java:11-47](). It uses similarity heuristics to prevent duplicate tasks [src/main/java/ghidrassist/agent/react/TodoListManager.java:185-200]().

#### FindingsCache
Accumulates facts discovered during the investigation. It uses a keyword-based scoring system to rank findings by relevance (e.g., security-related terms like "vulnerability" or "buffer overflow" receive `RELEVANCE_HIGH`) [src/main/java/ghidrassist/agent/react/FindingsCache.java:18-40](). This allows the agent to prioritize the most important information during synthesis and when pruning history to fit the context window [src/main/java/ghidrassist/agent/react/FindingsCache.java:163-175]().

#### ContextWindowManager & ContextSummarizer
The `ContextWindowManager` prevents token overflow by monitoring the conversation history against a `ContextWindowConfig` [src/main/java/ghidrassist/context/ContextWindowManager.java:23-44](). When a threshold is reached (default 75%), it triggers compression:
1.  **LLM Summarization**: Uses the LLM to summarize the older parts of the conversation [src/main/java/ghidrassist/context/ContextWindowManager.java:79-84]().
2.  **Extractive Fallback**: If LLM summarization fails, it performs "emergency truncation" by removing the oldest tool pairs while preserving recent messages [src/main/java/ghidrassist/context/ContextWindowManager.java:101-113]().

The `ContextSummarizer` specifically formats the `TodoListManager` and `FindingsCache` into a compact "Continuation Prompt" that replaces the long history, allowing the agent to resume work with minimal token overhead [src/main/java/ghidrassist/agent/react/ContextSummarizer.java:67-79]().

**Agent State Management Architecture**
```mermaid
graph LR
    subgraph "Agent_Memory_Space"
        TDM["TodoListManager"]
        FC["FindingsCache"]
        CHM["ConversationHistoryManager"]
    end

    subgraph "Context_Control_Space"
        CWM["ContextWindowManager"]
        CS["ContextSummarizer"]
        TC["CharacterBasedTokenCounter"]
    end

    CHM -- "Message_History" --> CWM
    CWM -- "Threshold_Check" --> TC
    CWM -- "Compression_Needed" --> CS
    CS -- "Extract_State" --> TDM
    CS -- "Extract_Facts" --> FC
    CS -- "New_System_Prompt" --> CHM
```
Sources: `[src/main/java/ghidrassist/agent/react/TodoListManager.java:8-10]()`, `[src/main/java/ghidrassist/agent/react/FindingsCache.java:16-18]()`, `[src/main/java/ghidrassist/context/ContextWindowManager.java:23-44]()`, `[src/main/java/ghidrassist/agent/react/ContextSummarizer.java:29-61]()`.

---

### Implementation Details

| Component | Key Function / Class | Responsibility |
| :--- | :--- | :--- |
| **Orchestration** | `ReActOrchestrator` | Manages the `activeResultFuture` and drives the iteration loop [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:66](). |
| **Tool Execution** | `ConversationalToolHandler` | Handles `continueConversation` recursive calls until completion [src/main/java/ghidrassist/core/ConversationalToolHandler.java:158-160](). |
| **Relevance** | `FindingsCache.calculateRelevance` | Scores findings based on `HIGH_KEYWORDS` and `MEDIUM_KEYWORDS` [src/main/java/ghidrassist/agent/react/FindingsCache.java:139-158](). |
| **History** | `ConversationHistoryManager` | Stores `IterationChunk` objects containing message indices and summaries [src/main/java/ghidrassist/agent/react/ConversationHistoryManager.java:34-55](). |
| **UI Feedback** | `ReActProgressHandler` | Callback interface for updating the UI on iteration status and tool activity. |

#### Token Management Config
The `ContextWindowConfig` defines the following parameters for the agentic loop:
*   `maxContextTokens`: Total capacity (default 200,000) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().
*   `compressionThresholdPercent`: Trigger point for summarization (default 75%) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().
*   `preserveRecentMessages`: Number of messages never truncated (default 10) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().

Sources: `[src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:45-117]()`, `[src/main/java/ghidrassist/agent/react/FindingsCache.java:16-43]()`, `[src/main/java/ghidrassist/context/ContextWindowConfig.java:27-30]()`.

---

# Page: Tool Registry & Native Tools

# Tool Registry & Native Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/agent/react/ReActProgressHandler.java](src/main/java/ghidrassist/agent/react/ReActProgressHandler.java)
- [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java](src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java)
- [src/main/java/ghidrassist/chat/session/ChatSessionManager.java](src/main/java/ghidrassist/chat/session/ChatSessionManager.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java](src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java](src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptService.java](src/main/java/ghidrassist/chat/transcript/TranscriptService.java)
- [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java](src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java)
- [src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java](src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java)
- [src/main/java/ghidrassist/tools/api/ToolExecutionObserver.java](src/main/java/ghidrassist/tools/api/ToolExecutionObserver.java)
- [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java](src/main/java/ghidrassist/tools/approval/ToolApprovalService.java)
- [src/main/java/ghidrassist/tools/approval/ToolRiskTier.java](src/main/java/ghidrassist/tools/approval/ToolRiskTier.java)
- [src/main/java/ghidrassist/tools/native_/ActionToolProvider.java](src/main/java/ghidrassist/tools/native_/ActionToolProvider.java)
- [src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java](src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java)
- [src/main/java/ghidrassist/tools/native_/GhidraToolProvider.java](src/main/java/ghidrassist/tools/native_/GhidraToolProvider.java)
- [src/main/java/ghidrassist/tools/native_/NativeToolManager.java](src/main/java/ghidrassist/tools/native_/NativeToolManager.java)
- [src/main/java/ghidrassist/tools/registry/ToolRegistry.java](src/main/java/ghidrassist/tools/registry/ToolRegistry.java)

</details>



The **Tool Registry** is the central nervous system for LLM-driven capabilities in GhidrAssist. it unifies internal Ghidra operations (Native Tools) with external capabilities provided via the Model Context Protocol (MCP). This system ensures that every tool execution is classified by risk, observed for transcript persistence, and executed within Ghidra's transaction safety requirements.

## Architecture Overview

The `ToolRegistry` [src/main/java/ghidrassist/tools/registry/ToolRegistry.java]() serves as a facade over two primary managers:
1.  **NativeToolManager**: Manages tools implemented directly in Java within the GhidrAssist codebase [src/main/java/ghidrassist/tools/native_/NativeToolManager.java:27-27]().
2.  **MCPToolManager**: Manages tools provided by external MCP servers (e.g., filesystem access, web search, or specialized debuggers).

### Tool Execution Flow

The following diagram illustrates the flow from an LLM's request to execute a tool through the safety and observation layers.

**Tool Execution and Approval Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        LLM["LLM Agent (ReActOrchestrator)"]
    end

    subgraph "Core Orchestration"
        TR["ToolRegistry"]
        TAS["ToolApprovalService"]
        TEO["ToolExecutionObserver (TranscriptService)"]
    end

    subgraph "Code Entity Space (Native Tools)"
        NTM["NativeToolManager"]
        GTP["GhidraToolProvider"]
        ATP["ActionToolProvider"]
        DTP["DocumentToolProvider"]
        STP["SemanticToolProvider"]
    end

    LLM -- "call(tool_name, args)" --> TR
    TR -- "classify(tool)" --> TAS
    TAS -- "checkRiskTier()" --> TR
    
    TR -- "notifyStarted()" --> TEO
    
    TR -- "dispatch" --> NTM
    NTM -- "ga_get_*" --> GTP
    NTM -- "ga_rename_*" --> ATP
    NTM -- "ga_add_document" --> DTP
    NTM -- "ga_get_semantic_*" --> STP
    
    ATP -- "runTransaction" --> AE["ActionExecutor"]
    
    TR -- "notifyCompleted()" --> TEO
```
**Sources:** [src/main/java/ghidrassist/tools/registry/ToolRegistry.java](), [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:38-71](), [src/main/java/ghidrassist/tools/native_/NativeToolManager.java:70-79]().

## Native Tool Providers

Native tools are categorized by their function and the level of risk they pose to the Ghidra Program Database.

| Provider | Purpose | Key Tools | Risk Tier |
| :--- | :--- | :--- | :--- |
| **GhidraToolProvider** | Read-only context retrieval | `ga_get_current_function`, `ga_get_decompilation` | `READ_ONLY` |
| **ActionToolProvider** | Program modification | `ga_rename_function`, `ga_auto_create_struct` | `MUTATING` |
| **DocumentToolProvider** | Report generation | `ga_add_document` | `READ_ONLY` |
| **SemanticToolProvider** | Graph-RAG queries | `ga_get_semantic_analysis`, `ga_get_similar_functions` | `READ_ONLY` |

### ActionToolProvider & Transaction Safety
The `ActionToolProvider` [src/main/java/ghidrassist/tools/native_/ActionToolProvider.java:30-30]() handles tools that modify the binary. Because Ghidra requires a transaction for any database modification, these tools wrap their logic in `ActionExecutor.executeAction` [src/main/java/ghidrassist/tools/native_/ActionToolProvider.java:134-134](), which ensures that changes are committed or rolled back correctly.

### DocumentToolProvider
This provider allows the LLM to "spawn" new chat sessions containing markdown reports [src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java:16-20](). It uses a `DocumentChatHandler` [src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java:32-41]() to interface with the `ChatSessionManager` and create detached sessions for findings.

**Sources:** [src/main/java/ghidrassist/tools/native_/ActionToolProvider.java:42-88](), [src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java:82-89](), [src/main/java/ghidrassist/tools/native_/NativeToolManager.java:42-55]().

## Tool Approval & Risk Classification

The `ToolApprovalService` [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:21-21]() acts as a gatekeeper. It uses the `ToolRiskTier` [src/main/java/ghidrassist/tools/approval/ToolRiskTier.java]() classification to determine if a user must manually approve a tool call.

### Risk Tiers
- **READ_ONLY**: Automatically approved. Tools that only read data (e.g., `ga_get_current_function`).
- **MUTATING**: Requires approval. Tools that change the Ghidra database (e.g., `ga_rename_variable`).
- **EXTERNAL**: Requires approval. Tools that send data outside the local environment (e.g., SymGraph sync).
- **UNKNOWN**: Default for MCP tools; requires approval unless explicitly whitelisted.

### Deterministic Approval Engine
The service maintains a map of `pendingApprovals` [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:30-30](). When a tool requires approval, it returns a `CompletableFuture<ApprovalOutcome>` [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:38-41](), which halts the ReAct loop until the user interacts with the UI.

**Sources:** [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:164-185](), [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:73-101]().

## Observation & Persistence

The `ToolExecutionObserver` [src/main/java/ghidrassist/tools/api/ToolExecutionObserver.java]() interface allows external services to monitor the lifecycle of a tool call. The primary implementation is the `TranscriptService` [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:31-31]().

### Transcript Lifecycle
1.  **TOOL_CALL_REQUESTED**: Logged when the LLM first emits the JSON call.
2.  **APPROVAL_REQUESTED**: Logged if the `ToolApprovalService` intercepts the call.
3.  **TOOL_CALL_STARTED**: Logged when execution begins.
4.  **TOOL_CALL_COMPLETED / FAILED**: Logged with the final result or error message.

The `TranscriptRenderer` [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:21-21]() then groups these events into a single "Tool Card" in the UI using the `correlationId` [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:107-108]().

**Tool Activity Mapping**
```mermaid
sequenceDiagram
    participant TR as ToolRegistry
    participant TAS as ToolApprovalService
    participant TS as TranscriptService
    participant NT as NativeTool

    TR->>TAS: requestApproval(tool, args)
    TAS->>TS: appendApprovalRequested(correlationId)
    Note over TAS: Wait for User
    TAS-->>TR: approved
    TR->>TS: notifyToolStarted(correlationId)
    TR->>NT: execute()
    NT-->>TR: ToolResult
    TR->>TS: notifyToolCompleted(correlationId, result)
```
**Sources:** [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:31-67](), [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:86-152](), [src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java:6-20]().

## Persistence Layer Integration

Tool calls and their results are persisted in the `GHChatTranscriptEvents` table. The `TranscriptService` ensures that even if a session is closed and reopened, the tool activity can be "backfilled" from the message history [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:102-106]().

- **Legacy Migration**: The system can backfill legacy tool calls (stored as simple messages) into first-class transcript events [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:125-151]().
- **Document Metadata**: Sessions created by `DocumentToolProvider` are tracked in the `GHDocumentChatMetadata` table [src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java:26-36](), allowing them to be synchronized via SymGraph.

**Sources:** [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java:21-41](), [src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java:23-38]().

---

# Page: Context Window Management

# Context Window Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/agent/react/ConversationHistoryManager.java](src/main/java/ghidrassist/agent/react/ConversationHistoryManager.java)
- [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java](src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java)
- [src/main/java/ghidrassist/context/ContextStatus.java](src/main/java/ghidrassist/context/ContextStatus.java)
- [src/main/java/ghidrassist/context/ContextWindowConfig.java](src/main/java/ghidrassist/context/ContextWindowConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowListener.java](src/main/java/ghidrassist/context/ContextWindowListener.java)
- [src/main/java/ghidrassist/context/ContextWindowManager.java](src/main/java/ghidrassist/context/ContextWindowManager.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)

</details>



The Context Window Management subsystem is responsible for monitoring token usage during LLM interactions and ensuring that conversation history remains within the provider's context limits. It provides mechanisms for token estimation, automated history compaction via LLM-based summarization, and emergency extractive fallback strategies to prevent request failures due to context overflow.

## Architecture Overview

The system is centered around the `ContextWindowManager`, which acts as a standalone component used by orchestrators like `QueryService` and `ReActOrchestrator` to manage message buffers before they are dispatched to an LLM provider.

### Context Management Flow

The following diagram illustrates how the `ContextWindowManager` processes a conversation history within the `QueryService` pipeline.

**Figure 1: Context Management Pipeline**
```mermaid
graph TD
    subgraph "QueryService Context Loop"
        A["QueryService.executeQuery()"] --> B["ContextWindowManager.checkAndManage()"]
        B --> C["Phase 1: removeOrphanedToolCalls()"]
        C --> D["Phase 2: getStatus()"]
        D -- "Within Limits" --> E["Return Original History"]
        D -- "Threshold Exceeded" --> F["Phase 3: compressHistory()"]
        F --> G{"LLM Summarization Enabled?"}
        G -- "Yes" --> H["LLM-based Summarization"]
        G -- "No / Error" --> I["Extractive Fallback"]
        H --> J["Phase 4: emergencyTruncate() (if still over)"]
        I --> J
        J --> K["Return Compacted History"]
    end
    
    K --> L["LlmApi.sendRequest()"]
```
**Sources:** [src/main/java/ghidrassist/context/ContextWindowManager.java:54-131](), [src/main/java/ghidrassist/services/QueryService.java:156-170]()

## Key Components

### ContextWindowManager
The primary orchestrator for context lifecycle. It coordinates token counting, compression triggers, and listener notifications.
*   **`checkAndManage`**: The main entry point that executes the four-phase management pipeline (cleanup, status check, compression, and emergency truncation) [src/main/java/ghidrassist/context/ContextWindowManager.java:54-131]().
*   **`removeOrphanedToolCalls`**: Ensures that tool call messages in the history are always followed by their corresponding tool results, as many LLM providers reject "dangling" tool calls [src/main/java/ghidrassist/context/ContextWindowManager.java:233-270]().

### ContextWindowConfig
Defines the operational parameters for a management session.
*   **`maxContextTokens`**: The hard limit for the context window (default: 200,000) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().
*   **`compressionThresholdPercent`**: The percentage of the max window that triggers active compaction (default: 75%) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().
*   **`preserveRecentMessages`**: Number of recent messages to exclude from summarization to maintain immediate chat context (default: 10) [src/main/java/ghidrassist/context/ContextWindowConfig.java:28]().

### CharacterBasedTokenCounter
A heuristic implementation of the `TokenCounter` interface. Since exact tokenization depends on the specific model's BPE/SentencePiece tokenizer, GhidrAssist uses a conservative 4-characters-per-token heuristic [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java:10-16]().
*   **`countTokens(List<ChatMessage>)`**: Aggregates characters from roles, content, tool calls, and "thinking" blocks [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java:21-57]().
*   **`estimateTokensForTools`**: Estimates the overhead of tool definitions by serializing them to JSON and applying the heuristic [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java:68-82]().

## Compaction and Summarization Strategies

When `ContextStatus.needsCompression()` returns true, the system attempts to reduce the token footprint while preserving semantic meaning.

### LLM-Based Summarization
If enabled in `ContextWindowConfig`, the system sends the older portion of the conversation (excluding the `preserveRecentMessages` buffer) to the LLM with a prompt to generate a concise summary of the progress made so far [src/main/java/ghidrassist/context/ContextWindowManager.java:315-350](). This summary is then inserted as a single system or user message, replacing the original bulky message chain.

### Extractive Fallback
If LLM summarization is disabled or fails, the system falls back to extractive truncation. It preserves:
1.  The original System Prompt.
2.  The last `N` messages defined by `preserveRecentMessages`.
3.  Complete tool-call/result pairs to maintain state consistency [src/main/java/ghidrassist/context/ContextWindowManager.java:359-400]().

### Emergency Truncation
As a final safety measure, if the history is still over the limit after summarization, `emergencyTruncate` is invoked. This method aggressively truncates individual large tool results (often the source of token bloat) using the `emergencyTruncationFactor` [src/main/java/ghidrassist/context/ContextWindowManager.java:433-470]().

## Data Flow: Code Entities to Context Status

The following diagram bridges the gap between Ghidra's internal state (Program, Functions) and the context window metrics displayed in the UI.

**Figure 2: Context Entity Mapping**
```mermaid
graph LR
    subgraph "Ghidra Code Space"
        P["Program (currentProgram)"]
        F["Function (currentAddress)"]
        D["Decompiler Output"]
    end

    subgraph "Context Management Space"
        CM["ChatMessage (Role: User)"]
        TR["ChatMessage (Role: Tool)"]
        TC["CharacterBasedTokenCounter"]
        CS["ContextStatus"]
    end

    subgraph "UI Space"
        QT["QueryTab.setContextStatus()"]
        EP["ExplainTab Status Bar"]
    end

    D -- "Injected into" --> CM
    CM -- "Counted by" --> TC
    TR -- "Counted by" --> TC
    TC -- "Produces" --> CS
    CS -- "Updates" --> QT
    CS -- "Updates" --> EP
```
**Sources:** [src/main/java/ghidrassist/core/TabController.java:171-175](), [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java:21-57](), [src/main/java/ghidrassist/context/ContextStatus.java:7-30]()

## Monitoring and Listeners

The `ContextWindowListener` interface allows the UI to react to management events:
*   **`onStatusUpdated(ContextStatus status)`**: Fired whenever token usage is recalculated. The UI uses this to update the token usage percentage bar [src/main/java/ghidrassist/context/ContextWindowListener.java:7]().
*   **`onContextCompacted`**: Fired after a successful summarization or truncation, providing a summary of how many messages were removed [src/main/java/ghidrassist/context/ContextWindowListener.java:9]().

The `TabController` registers these listeners and routes updates to the `QueryTab` and `ExplainTab` via `SwingUtilities.invokeLater` to ensure thread-safe UI updates [src/main/java/ghidrassist/core/TabController.java:171-175]().

**Sources:**
*   `ContextWindowManager`: [src/main/java/ghidrassist/context/ContextWindowManager.java]()
*   `ContextWindowConfig`: [src/main/java/ghidrassist/context/ContextWindowConfig.java]()
*   `CharacterBasedTokenCounter`: [src/main/java/ghidrassist/context/CharacterBasedTokenCounter.java]()
*   `ContextStatus`: [src/main/java/ghidrassist/context/ContextStatus.java]()
*   `TabController`: [src/main/java/ghidrassist/core/TabController.java]()
*   `QueryService`: [src/main/java/ghidrassist/services/QueryService.java]()

---

# Page: Graph-RAG Knowledge System

# Graph-RAG Knowledge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/index.md](docs/index.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java](src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java)
- [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java](src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java)
- [src/main/java/ghidrassist/graphrag/nodes/NodeType.java](src/main/java/ghidrassist/graphrag/nodes/NodeType.java)
- [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java](src/main/java/ghidrassist/workers/SymGraphApplyWorker.java)

</details>



The **Graph-RAG Knowledge System** is a sophisticated semantic analysis layer that transforms a flat binary into a structured, hierarchical knowledge graph. Unlike traditional RAG (Retrieval-Augmented Generation) which relies on raw text chunks, Graph-RAG leverages the inherent structure of code—calls, data flows, and functional groupings—to provide the LLM with high-fidelity context. It combines **SQLite** for persistence, **JGraphT** for graph theory algorithms, and **FTS5** for semantic search.

### System Architecture Overview

The system bridges the gap between the "Natural Language Space" (summaries, intent, security risks) and the "Code Entity Space" (functions, addresses, call graphs).

#### Code Entity to Semantic Mapping
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["Program (SHA256)"] --> B["Function (Address)"]
        B --> C["Call Graph (Edges)"]
        B --> D["External/Import"]
    }

    subgraph "Natural Language Space (LLM/Analysis)"
        E["llmSummary"]
        F["activityProfile"]
        G["riskLevel"]
        H["Community Summary"]
    }

    B -- "Indexed by" --> K["KnowledgeNode"]
    K -- "Stores" --> E
    K -- "Analyzed as" --> F
    K -- "Classified as" --> G
    
    C -- "Mapped to" --> L["LabeledEdge"]
    
    subgraph "Storage Layer (AnalysisDB)"
        DB_N["graph_nodes table"]
        DB_E["graph_edges table"]
        DB_FTS["node_fts (FTS5)"]
    end

    K --> DB_N
    L --> DB_E
    E --> DB_FTS
```
**Sources:** [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:12-23](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:20-29](), [src/main/java/ghidrassist/AnalysisDB.java:1-50]()

---

### The 5-Level Semantic Hierarchy

The `BinaryKnowledgeGraph` organizes information into a hierarchy defined by `NodeType`. This allows the system to answer questions at varying levels of abstraction, from specific function behavior to overall binary purpose.

| Level | NodeType | Description |
| :--- | :--- | :--- |
| **2** | `BINARY` | Top-level summary of the entire program and its attack surface. |
| **1** | `MODULE` / `COMMUNITY` | Logical subsystems detected via the Leiden algorithm (e.g., "Network Stack", "File Parser"). |
| **0** | `FUNCTION` | The primary unit of analysis; contains decompiled code and LLM-generated summaries. |
| **0** | `EXTERNAL` | Imported functions (PLT stubs, library imports) used for activity profiling. |

**Sources:** [src/main/java/ghidrassist/graphrag/nodes/NodeType.java:6-43](), [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:32-37]()

---

### Core Components

#### 1. BinaryKnowledgeGraph
The central storage engine. It maintains a `memoryGraph` using the **JGraphT** library for fast traversal (BFS/DFS) while ensuring all data is persisted in the `AnalysisDB` (SQLite). It supports batch inserts and LRU caching for performance during heavy extraction tasks.
*   **Storage:** `graph_nodes` and `graph_edges` tables.
*   **Search:** Integrated **FTS5** (Full-Text Search) for querying `llmSummary` and security annotations.
*   **Sources:** [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:30-52](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:93-100]()

#### 2. Extraction & Analysis Pipeline
The system populates the graph through a multi-stage pipeline:
*   **Structure Extraction:** Maps the call graph and identifies code entities.
*   **Semantic Extraction:** Uses the LLM to generate summaries for every function.
*   **Security Feature Extraction:** Identifies risky APIs (Network, Crypto, File I/O) and assigns a `riskLevel` (LOW/MEDIUM/HIGH).
*   **For details, see [Knowledge Graph Extraction Pipeline](#4.1).**

#### 3. Community Detection
To handle large binaries, the system uses the **Leiden Algorithm** via the `CommunityDetector`. This groups related functions into "Communities" or "Modules," which are then summarized as a single unit.
*   **For details, see [Community Detection & Taint Analysis](#4.3).**

#### 4. Graph-RAG Engine
The `GraphRAGEngine` enables "LLM-free" initial queries. It uses the pre-computed summaries and graph topology to find similar functions or relevant context without consuming LLM tokens until the final synthesis phase.
*   **For details, see [Graph Query Engine & Semantic Tools](#4.2).**

---

### Data Flow: From Binary to Knowledge
The following diagram illustrates how raw Ghidra data is transformed into the semantic graph stored in `AnalysisDB`.

```mermaid
graph LR
    subgraph "Ghidra Program"
        P["Program"] --> F["Functions"]
        F --> C["Calls/Refs"]
    end

    subgraph "Extraction Layer"
        SE["StructureExtractor"]
        SM["SemanticExtractor (LLM)"]
        SFE["SecurityFeatureExtractor"]
    end

    subgraph "Persistence (SQLite)"
        GN["graph_nodes"]
        GE["graph_edges"]
        FTS["node_fts"]
    end

    F --> SE
    C --> SE
    SE --> GN
    SE --> GE

    GN -- "Function Context" --> SM
    SM -- "llmSummary" --> GN
    SM -- "Index" --> FTS

    GN -- "API Usage" --> SFE
    SFE -- "riskLevel" --> GN
```
**Sources:** [README.md:19-34](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:105-147](), [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:114-126]()

---

### Key Capabilities

*   **Semantic Search:** Querying for "encryption" or "backdoor" searches the `node_fts` table across all LLM-generated summaries.
*   **N-Hop Exploration:** Users can visualize the graph with configurable depth (N-hops) from a center node.
*   **Security Profiling:** Automatic detection of `activityProfile` (e.g., `NETWORK_CLIENT`, `FILE_WRITER`) based on static API analysis.
*   **Persistence:** All analysis is stored in `ghidrassist_analysis.db`, allowing for instant context retrieval across Ghidra sessions.

**Sources:** [README.md:35-40](), [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:65-74](), [docs/workflows/semantic-graph-workflow.md:1-15]()

---

### Child Pages

*   **[Knowledge Graph Extraction Pipeline](#4.1)**: Multi-threaded extraction, signature generation, and LLM batch processing.
*   **[Graph Query Engine & Semantic Tools](#4.2)**: LLM-free similarity queries, Map-Reduce global queries, and MCP tool definitions.
*   **[Community Detection & Taint Analysis](#4.3)**: Leiden algorithm implementation, data-flow taint propagation, and module discovery.

---

# Page: Knowledge Graph Extraction Pipeline

# Knowledge Graph Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java](src/main/java/ghidrassist/graphrag/GraphRAGEngine.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGService.java](src/main/java/ghidrassist/graphrag/GraphRAGService.java)
- [src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java](src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java)
- [src/main/java/ghidrassist/graphrag/extraction/ExtractionPrompts.java](src/main/java/ghidrassist/graphrag/extraction/ExtractionPrompts.java)
- [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java](src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java)
- [src/main/java/ghidrassist/graphrag/extraction/SecurityFeatureExtractor.java](src/main/java/ghidrassist/graphrag/extraction/SecurityFeatureExtractor.java)
- [src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java](src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java)
- [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java](src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java)
- [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java](src/main/java/ghidrassist/graphrag/nodes/EdgeType.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java](src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java](src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java)
- [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java](src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/ReindexWorker.java](src/main/java/ghidrassist/workers/ReindexWorker.java)
- [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java](src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java)

</details>



The **Knowledge Graph Extraction Pipeline** is the subsystem responsible for transforming raw binary data from Ghidra into a structured, semantic representation within the `BinaryKnowledgeGraph`. This pipeline operates in two primary stages: **Structural Extraction** (fast, LLM-free) and **Semantic Extraction** (asynchronous, LLM-powered).

## Pipeline Overview

The pipeline follows a tiered approach to populate the graph, ensuring that basic structural data is available immediately for the user, while deep semantic insights are enriched over time.

### Extraction Data Flow
The following diagram illustrates how binary data flows from Ghidra through the various extractors into the `AnalysisDB` (SQLite).

**Figure 1: Data Flow from Code Space to Knowledge Graph**
```mermaid
graph TD
    subgraph "Ghidra Code Space"
        PROG["Program (ghidra.program.model.listing.Program)"]
        DECOMP["Decompiler (ghidra.app.decompiler.DecompInterface)"]
    end

    subgraph "Extraction Pipeline"
        SE["StructureExtractor"]
        SFG["FunctionSignatureGenerator"]
        SFE["SecurityFeatureExtractor"]
        SEM["SemanticExtractor"]
    end

    subgraph "Knowledge Graph Space (AnalysisDB)"
        BKG["BinaryKnowledgeGraph"]
        FTS["FTS5 Search Index"]
    end

    PROG --> SE
    PROG --> SFG
    PROG --> SFE
    DECOMP --> SEM
    
    SE -->|Functions/Edges| BKG
    SFG -->|Masked Signatures| BKG
    SFE -->|API Risk Flags| BKG
    SEM -->|LLM Summaries| BKG
    
    BKG -->|Rebuild| FTS
```
Sources: [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:45-52](), [src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java:20-32](), [src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java:23-25]()

---

## StructureExtractor

The `StructureExtractor` is a multi-threaded component that extracts the skeleton of the binary. It identifies functions, maps the call graph, and extracts cross-references without calling an LLM [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:34-44]().

### Key Responsibilities
*   **Function Enumeration**: Iterates through all functions in the `Program` using `FunctionIterator` [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:134]().
*   **Edge Mapping**: Creates `CALLS` edges for direct/indirect calls and `REFERENCES` edges for data/code xrefs [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:13-41]().
*   **Incremental Mode**: Supports non-destructive reindexing. When `incrementalMode` is true, the extractor uses `COALESCE` in SQL queries to preserve existing LLM summaries and security flags while updating addresses or names [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:92-113]().
*   **Multi-threading**: Utilizes an `ExecutorService` with `DEFAULT_THREAD_COUNT` (half of available processors) to parallelize function processing [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:62-64]().

### Security Propagation
During structural extraction, the pipeline also identifies potential security risks by detecting calls to known "vulnerable" APIs (e.g., `strcpy`, `system`) and creating `CALLS_VULNERABLE` edges [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:94-97]().

Sources: [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java:1-171](), [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:1-125]()

---

## SemanticExtractor

The `SemanticExtractor` provides the "RAG" in Graph-RAG. it uses an LLM to generate technical summaries and classify functions into categories like `crypto`, `network`, or `io_operations` [src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java:20-32]().

### Implementation Details
*   **Batch Processing**: Processes "stale" nodes (those without summaries or whose code has changed) in parallel using `PARALLEL_WORKERS` (default 3) [src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java:44-58]().
*   **Complexity-Aware Prompting**: Uses `ExtractionPrompts` to adjust the depth of analysis. Simple functions receive brief summaries, while `very_complex` functions trigger prompts requesting detailed logic and control flow analysis [src/main/java/ghidrassist/graphrag/extraction/ExtractionPrompts.java:35-56]().
*   **Context Injection**: When summarizing a function, the extractor injects its immediate neighbors (callers and callees) into the prompt to provide the LLM with architectural context [src/main/java/ghidrassist/graphrag/extraction/ExtractionPrompts.java:45-50]().

### Semantic Queue
The `GraphRAGService` manages a `ConcurrentLinkedQueue` of `SemanticQueueEntry` objects. This allows the UI to remain responsive while the `SemanticWorker` processes LLM requests in the background [src/main/java/ghidrassist/graphrag/GraphRAGService.java:48-71]().

Sources: [src/main/java/ghidrassist/graphrag/extraction/SemanticExtractor.java:1-171](), [src/main/java/ghidrassist/graphrag/extraction/ExtractionPrompts.java:1-135](), [src/main/java/ghidrassist/graphrag/GraphRAGService.java:120-146]()

---

## FunctionSignatureGenerator

To facilitate similarity matching and cross-binary analysis, the `FunctionSignatureGenerator` creates "masked-prefix" signatures for every function [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:17-19]().

**Algorithm:**
1.  Scans up to 200 instructions starting at the function entry point [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:21]().
2.  **Masking**: Opcode bytes are preserved, but immediate values, branch targets, and memory offsets are replaced with `?` wildcards [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:68-95]().
3.  **Normalization**: Joins tokens into a space-separated hex string (e.g., `55 48 89 E5 ? ? ? ?`).

This signature allows the `GraphRAGEngine` to find similar functions even if addresses or registers have shifted [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java:131-135]().

Sources: [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:1-167]()

---

## Background Management

The `BackgroundIndexer` orchestrates the transition between the extraction phases.

**Figure 2: Indexing Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> STRUCTURE_EXTRACTION : start()
    
    state STRUCTURE_EXTRACTION {
        direction LR
        "Extract Functions" --> "Map Call Graph"
        "Map Call Graph" --> "Community Detection"
    }
    
    STRUCTURE_EXTRACTION --> SEMANTIC_EXTRACTION : runSemantic=true
    STRUCTURE_EXTRACTION --> COMPLETED : runSemantic=false
    
    state SEMANTIC_EXTRACTION {
        direction LR
        "Queue Stale Nodes" --> "Batch LLM Request"
        "Batch LLM Request" --> "Update AnalysisDB"
    }
    
    SEMANTIC_EXTRACTION --> COMPLETED
    SEMANTIC_EXTRACTION --> ERROR : API Failure
    STRUCTURE_EXTRACTION --> CANCELLED : monitor.cancel()
```

### Worker Infrastructure
*   **ReindexWorker**: Handles non-destructive updates when a user re-analyzes a program [src/main/java/ghidrassist/workers/ReindexWorker.java:11-20]().
*   **SemanticAnalysisWorker**: A `SwingWorker` that triggers the `SemanticExtractor` and rebuilds the FTS index upon completion [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java:11-31]().

Sources: [src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java:23-61](), [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java:46-85](), [src/main/java/ghidrassist/workers/ReindexWorker.java:48-93]()

---

# Page: Graph Query Engine & Semantic Tools

# Graph Query Engine & Semantic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/LlmApiClient.java](src/main/java/ghidrassist/core/LlmApiClient.java)
- [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java](src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java](src/main/java/ghidrassist/graphrag/GraphRAGEngine.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGService.java](src/main/java/ghidrassist/graphrag/GraphRAGService.java)
- [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java](src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java)
- [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java](src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java)
- [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java](src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java)
- [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java](src/main/java/ghidrassist/graphrag/nodes/EdgeType.java)
- [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java](src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java)
- [src/main/java/ghidrassist/graphrag/nodes/NodeType.java](src/main/java/ghidrassist/graphrag/nodes/NodeType.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java](src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java](src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java)
- [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java](src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java](src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java](src/main/java/ghidrassist/workers/SymGraphApplyWorker.java)

</details>



The Graph Query Engine is the retrieval and analysis backbone of GhidrAssist's Graph-RAG system. It enables "LLM-free" queries by leveraging pre-computed semantic data stored in the `BinaryKnowledgeGraph`. By decoupling expensive LLM summarization from the query path, the engine provides sub-second responses for complex relationship analysis, similarity searches, and security auditing.

## GraphRAGEngine: LLM-Free Retrieval

The `GraphRAGEngine` [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:32-39]() is the primary orchestrator for querying the knowledge graph. It specifically avoids making real-time LLM calls, instead operating on the `BinaryKnowledgeGraph` [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:30-33](), which contains cached summaries, FTS5 indices, and structural relationships.

### Key Query Strategies
*   **Semantic Analysis Lookup**: Retrieves the `SemanticAnalysis` model [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java]() for a specific address or name, including its cached LLM summary, security flags, and signature [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:52-71]().
*   **Graph-Based Similarity**: Identifies similar functions without vector embeddings by analyzing shared callers (siblings in the call graph), shared callees, and community membership [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:139-166]().
*   **Global Query (Map-Reduce)**: Implements a hierarchical query pattern where insights are gathered from communities (`MODULE` or `COMMUNITY` nodes) and reduced into a global binary summary [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:32-35]().

### Data Flow: Query to Entity
The following diagram illustrates how a natural language query directed at a tool (e.g., "Find functions similar to this one") maps to the underlying code entities via the `GraphRAGEngine`.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find similar functions to 0x401000'"]
        LLMToolCall["ga_get_similar_functions(address='0x401000')"]
    end

    subgraph "GraphRAGEngine (Logic)"
        Engine["GraphRAGEngine.getSimilarFunctions()"]
        FTS["FTS5 Keyword Match"]
        Structural["Shared Caller/Callee Analysis"]
    end

    subgraph "Code Entity Space (AnalysisDB)"
        KNode["KnowledgeNode (Type: FUNCTION)"]
        Address["Ghidra Address: 0x401000"]
        Summary["llm_summary: 'AES encryption routine'"]
        Edges["EdgeType: CALLS / REFERENCES"]
    end

    UserQuery --> LLMToolCall
    LLMToolCall --> Engine
    Engine --> KNode
    KNode --> Address
    KNode --> Summary
    Engine --> Structural
    Structural --> Edges
```
Sources: [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:139-166](), [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:32-46]()

## Semantic Query Tools (MCP)

GhidrAssist exposes the Graph-RAG capabilities to the LLM via `SemanticQueryTools`. These are defined as MCP-style tools that the agent can invoke during an investigation [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:43-54]().

| Tool Name | Purpose | Data Source |
| :--- | :--- | :--- |
| `ga_get_semantic_analysis` | Returns pre-computed summary, flags, and relationships for a function [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:93-104](). | `graph_nodes` + `graph_edges` |
| `ga_get_similar_functions` | Finds related code based on graph topology and community membership [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:107-118](). | JGraphT In-memory Graph |
| `ga_get_security_analysis` | Returns vulnerability flags and identified taint paths [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:136-147](). | `SecurityFeatureExtractor` + `TaintAnalyzer` |
| `ga_get_module_summary` | Provides high-level semantics for the subsystem containing a function [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:164-175](). | `MODULE` level nodes |
| `ga_search_semantic` | Performs keyword search across all cached LLM summaries [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:150-161](). | SQLite FTS5 `node_fts` table |

Sources: [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java:89-175]()

## GraphRAGService Singleton

The `GraphRAGService` is the central facade for the Graph-RAG subsystem [src/main/java/ghidrassist/graphrag/GraphRAGService.java:37-39](). It manages the lifecycle of indexers and coordinates background processing.

### Semantic Queue & Lazy Indexing
The service maintains a `semanticQueue` [src/main/java/ghidrassist/graphrag/GraphRAGService.java:53]() to handle "lazy" semantic analysis. When a user navigates to a function that hasn't been summarized, or when tools encounter unindexed nodes, the service:
1.  Queues the address and program hash [src/main/java/ghidrassist/graphrag/GraphRAGService.java:130-146]().
2.  Triggers a background `ScheduledExecutorService` (the `GraphRAG-SemanticWorker`) [src/main/java/ghidrassist/graphrag/GraphRAGService.java:48-52]().
3.  Invokes `SemanticExtractor` to generate summaries using the configured `APIProvider` [src/main/java/ghidrassist/graphrag/GraphRAGService.java:190-205]().

### Caching and Persistence
The service holds a reference to `AnalysisDB` [src/main/java/ghidrassist/graphrag/GraphRAGService.java:41]() and manages `activeIndexers` [src/main/java/ghidrassist/graphrag/GraphRAGService.java:42]() to ensure only one indexing operation (e.g., `StructureExtractor`) runs per binary at a time.

Sources: [src/main/java/ghidrassist/graphrag/GraphRAGService.java:37-102](), [src/main/java/ghidrassist/graphrag/GraphRAGService.java:130-184]()

## Semantic Analysis Data Model

The system uses a 5-level semantic hierarchy defined in `NodeType` [src/main/java/ghidrassist/graphrag/nodes/NodeType.java:14-43]() to represent the binary at different granularities:
*   **BINARY (Level 2)**: Global summary and entry point analysis.
*   **MODULE / COMMUNITY (Level 1)**: Logical subsystems detected via the Leiden algorithm.
*   **FUNCTION / EXTERNAL (Level 0)**: The primary unit of analysis, containing decompiled code, disassembly, and LLM-generated summaries.

### The KnowledgeNode Class
`KnowledgeNode` is the core data carrier [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:24](). It encapsulates:
*   **Identity**: UUID, Ghidra `Address`, and `binaryId` [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:32-36]().
*   **Content**: `llmSummary`, `decompiledCode`, and `signature` (masked-prefix byte signature) [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:42-47]().
*   **Security Features**: Lists of detected network APIs, File I/O, and `riskLevel` [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:59-74]().

**Graph Entity Relationship Diagram**
```mermaid
classDiagram
    class KnowledgeNode {
        +String id
        +NodeType type
        +Long address
        +String llmSummary
        +String signature
        +String category
        +float confidence
    }
    class NodeType {
        <<enumeration>>
        FUNCTION
        EXTERNAL
        MODULE
        COMMUNITY
        BINARY
    }
    class EdgeType {
        <<enumeration>>
        CALLS
        REFERENCES
        CONTAINS
        TAINT_FLOWS_TO
    }
    class SemanticAnalysis {
        +String name
        +List~String~ callers
        +List~String~ callees
        +boolean indexed
    }

    KnowledgeNode --> NodeType
    KnowledgeNode ..> SemanticAnalysis : "Transforms into"
    KnowledgeNode "1" -- "*" EdgeType : "Connected via"
```
Sources: [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:24-100](), [src/main/java/ghidrassist/graphrag/nodes/NodeType.java:14-43](), [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java]()

## Implementation Detail: Function Signatures
The `FunctionSignatureGenerator` creates "masked-prefix" signatures for `FUNCTION` nodes [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:19-21](). It scans the first 200 instructions [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:21]() and masks operands that appear to be memory addresses, RIP-relative offsets, or branch targets [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:106-130](). This allows the `GraphRAGEngine` to perform similarity matching across different versions of a binary where absolute addresses may have shifted.

Sources: [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java:19-130]()

---

# Page: Community Detection & Taint Analysis

# Community Detection & Taint Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/LlmApiClient.java](src/main/java/ghidrassist/core/LlmApiClient.java)
- [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java](src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java)
- [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java](src/main/java/ghidrassist/graphrag/community/CommunityDetector.java)
- [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java](src/main/java/ghidrassist/graphrag/nodes/EdgeType.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java)
- [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java](src/main/java/ghidrassist/workers/CommunityDetectionWorker.java)
- [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java](src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java](src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java)

</details>



This section details the advanced graph analysis capabilities of GhidrAssist, focusing on identifying logical software modules through community detection and tracing data-flow risks via automated taint analysis. These features extend the basic structural knowledge graph into a higher-level semantic and security-oriented representation.

## Community Detection

The `CommunityDetector` class implements the **Label Propagation** algorithm to discover hierarchical community structures within the binary's call graph [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:27-27](). This process groups densely connected functions into logical "communities" or "modules," which helps reverse engineers understand the high-level architecture of an unknown binary.

### Implementation Details

The detection process is managed by the `CommunityDetectionWorker`, which executes the algorithm in a background thread to maintain UI responsiveness [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java:11-11]().

1.  **Algorithm Initialization**: Each `FUNCTION` node in the `BinaryKnowledgeGraph` is initialized with a unique integer label [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:123-127]().
2.  **Iterative Propagation**: The algorithm shuffles the nodes and updates each node's label to match the most frequent label among its neighbors [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:133-143]().
3.  **Edge Filtering**: Only `CALLS` edges are considered during label propagation to ensure communities represent execution-flow clusters rather than data-reference clusters [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:152-171]().
4.  **Refinement**: Small communities (below `minCommunitySize`) are merged into larger ones to prevent over-segmentation [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:76-76]().
5.  **Persistence**: The resulting clusters are stored in the `AnalysisDB` and linked via `BELONGS_TO_COMMUNITY` edges [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:119-119]().

### Community Detection Workflow

| Step | Class/Entity | Action |
| :--- | :--- | :--- |
| Trigger | `ManualAnalysisPanel` | User clicks "Community Detection" [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:43-43]() |
| Execution | `CommunityDetectionWorker` | Orchestrates the background task [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java:56-56]() |
| Monitoring | `SwingWorkerTaskMonitor` | Bridges progress updates to the UI [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:33-36]() |
| Core Logic | `CommunityDetector` | Performs Label Propagation [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:69-70]() |

**Sources:** [src/main/java/ghidrassist/graphrag/community/CommunityDetector.java:16-116](), [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java:11-68](), [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:112-118]()

---

## Taint Analysis & Data Flow

The `TaintAnalyzer` provides a framework for tracing data flow from untrusted "Sources" to dangerous "Sinks" [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java:33-33](). It leverages the `BinaryKnowledgeGraph` to find reachable paths between nodes tagged with security-relevant attributes.

### Taint Sources and Sinks

The system defines several categories of functions that interact with the taint engine:

*   **Taint Sources**: Functions that introduce external data, such as `recv`, `fread`, `scanf`, and `getenv` [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java:39-53]().
*   **Taint Sinks**: Dangerous functions where tainted data can cause harm, including `strcpy` (buffer overflow), `system` (command injection), and `printf` (format string) [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java:56-75]().
*   **Network APIs**: Specific subsets for network-specific flow analysis, categorized into `NETWORK_SEND_APIS` (e.g., `send`, `WSASend`) and `NETWORK_RECV_APIS` (e.g., `recv`, `SSL_read`) [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java:89-119]().

### Analysis Types

#### 1. Security Analysis (General Taint)
Managed by the `SecurityAnalysisWorker`, this analysis identifies paths from any source to any sink. It generates `TAINT_FLOWS_TO` edges to represent the propagation path and `VULNERABLE_VIA` edges to highlight the specific vulnerability vector [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:85-91]().

#### 2. Network Flow Analysis
Managed by the `NetworkFlowAnalysisWorker`, this specialized pass focuses on data moving through network boundaries [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java:9-12](). It creates:
*   `NETWORK_RECV` edges: Tracing data from network input APIs into the application [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:108-109]().
*   `NETWORK_SEND` edges: Tracing application data toward network output APIs [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:103-104]().

### Code-to-Logic Mapping: Taint Propagation

The following diagram shows how the `TaintAnalyzer` bridges the gap between Ghidra's structural analysis and security-relevant data flow.

**Taint Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Security Concepts)"
        Source["Untrusted Input Source"]
        Sink["Dangerous Sink (Vulnerability)"]
        Path["Attack Surface / Taint Path"]
    end

    subgraph "Code Entity Space (TaintAnalyzer)"
        TA["TaintAnalyzer"]
        TS_Set["TAINT_SOURCES (Set<String>)"]
        TK_Set["TAINT_SINKS (Set<String>)"]
        BKG["BinaryKnowledgeGraph"]
        TFT_Edge["TAINT_FLOWS_TO (EdgeType)"]
    end

    Source -.-> TS_Set
    Sink -.-> TK_Set
    Path -.-> TFT_Edge

    TA -->|queries| BKG
    TA -->|identifies| TS_Set
    TA -->|identifies| TK_Set
    TA -->|creates| TFT_Edge
```
**Sources:** [src/main/java/ghidrassist/graphrag/analysis/TaintAnalyzer.java:39-121](), [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:81-109]()

---

## Worker Infrastructure

All heavy analysis tasks are implemented as `SwingWorker` subclasses to ensure the Ghidra UI remains responsive.

### Analysis Worker Hierarchy

| Worker Class | Responsibility | Output |
| :--- | :--- | :--- |
| `CommunityDetectionWorker` | Executes Label Propagation [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java:11]() | Community nodes and `BELONGS_TO` edges |
| `NetworkFlowAnalysisWorker` | Traces Network API usage [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java:13]() | `NETWORK_SEND`/`RECV` edges |
| `SecurityAnalysisWorker` | General source-to-sink taint [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:41-41]() | `TAINT_FLOWS_TO` edges |

### Data Flow: Worker to UI
The `SwingWorkerTaskMonitor` acts as a bridge, allowing long-running graph algorithms to report progress back to the `GhidrAssist` UI components [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-13]().

**Worker Coordination Diagram**
```mermaid
graph LR
    subgraph "UI Layer"
        MAP["ManualAnalysisPanel"]
        SGT["SemanticGraphTab"]
    end

    subgraph "Background Layer"
        CDW["CommunityDetectionWorker"]
        NFAW["NetworkFlowAnalysisWorker"]
        SWTM["SwingWorkerTaskMonitor"]
    end

    subgraph "Core Analysis"
        CD["CommunityDetector"]
        TA["TaintAnalyzer"]
    end

    MAP -->|trigger| SGT
    SGT -->|spawn| CDW
    SGT -->|spawn| NFAW
    
    CDW -->|monitor| SWTM
    NFAW -->|monitor| SWTM
    
    CDW -->|invoke| CD
    NFAW -->|invoke| TA
    
    SWTM -->|publishProgress| SGT
```
**Sources:** [src/main/java/ghidrassist/workers/CommunityDetectionWorker.java:41-47](), [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java:59-68](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:154-160]()

## Configuration & Usage

Users can trigger these analyses manually via the **Manual Analysis Panel** in the Semantic Graph Tab [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:30-36]().

*   **ReIndex Binary**: Runs the full pipeline, including structural extraction followed by security and network flow analysis [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:65-70]().
*   **Community Detection**: Can be run independently to refresh module boundaries after the graph has been modified or updated with LLM-generated semantic data [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:113-118]().

**Sources:** [src/main/java/ghidrassist/ui/tabs/semanticgraph/ManualAnalysisPanel.java:38-128](), [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:112-125]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.md](docs/getting-started.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [src/main/java/ghidrassist/core/MarkdownHelper.java](src/main/java/ghidrassist/core/MarkdownHelper.java)
- [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java](src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java)
- [src/main/java/ghidrassist/ui/GhidrAssistUI.java](src/main/java/ghidrassist/ui/GhidrAssistUI.java)
- [src/main/java/ghidrassist/ui/tabs/ExplainTab.java](src/main/java/ghidrassist/ui/tabs/ExplainTab.java)
- [src/main/java/ghidrassist/ui/tabs/QueryTab.java](src/main/java/ghidrassist/ui/tabs/QueryTab.java)
- [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java](src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java)

</details>



The GhidrAssist user interface is a tab-based container integrated into the Ghidra `Docking` framework. It provides a unified workspace for interacting with LLMs, exploring the semantic knowledge graph, and managing background analysis tasks. The UI is designed to be theme-aware, supporting both Ghidra's light and dark modes through dynamic CSS generation.

## GhidrAssistUI Container

The `GhidrAssistUI` class [src/main/java/ghidrassist/ui/GhidrAssistUI.java:13-106]() serves as the primary container for the plugin's visual components. It inherits from `JPanel` and hosts a `JTabbedPane` that organizes the various functional modules of the extension.

### Tab Inventory
The UI is divided into several specialized tabs, each managed by a dedicated class:

| Tab Name | Implementation Class | Primary Purpose |
| :--- | :--- | :--- |
| **Explain** | `ExplainTab` | Function-level summaries and security assessments. |
| **Query** | `QueryTab` | Multi-turn chat, context macros, and agentic investigation. |
| **Actions** | `ActionsTab` | Applying LLM-suggested renames and structure changes. |
| **Semantic Graph** | `SemanticGraphTab` | Visualizing and searching the Knowledge Graph. |
| **SymGraph** | `SymGraphTab` | Collaboration and symbol synchronization. |
| **RAG** | `RAGManagementTab` | Managing document indexing and retrieval. |
| **Settings** | `SettingsTab` | LLM provider and plugin configuration. |

### UI Orchestration
The `TabController` [src/main/java/ghidrassist/core/TabController.java]() acts as the central mediator between the UI and the underlying services. When a user navigates in the Ghidra CodeBrowser, `GhidrAssistUI.updateLocation()` [src/main/java/ghidrassist/ui/GhidrAssistUI.java:90-97]() propagates the `ProgramLocation` to the relevant tabs and triggers analysis updates.

**UI Component Relationship**
```mermaid
graph TD
    subgraph "Ghidra Docking Framework"
        Provider["GhidrAssistProvider"]
    end

    subgraph "UI Container Space"
        UI["GhidrAssistUI (JPanel)"]
        TC["TabController"]
    end

    subgraph "Tab Space"
        ET["ExplainTab"]
        QT["QueryTab"]
        SGT["SemanticGraphTab"]
        AT["ActionsTab"]
        RT["RAGManagementTab"]
        ST["SettingsTab"]
    end

    Provider --> UI
    UI --> TC
    UI --> ET
    UI --> QT
    UI --> SGT
    UI --> AT
    UI --> RT
    UI --> ST
    
    TC -.->|Updates| ET
    TC -.->|Updates| QT
    TC -.->|Updates| SGT
```
Sources: [src/main/java/ghidrassist/ui/GhidrAssistUI.java:13-106](), [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:21-74](), [src/main/java/ghidrassist/ui/tabs/QueryTab.java:31-114]()

## Streaming Rendering Pipeline

To provide a responsive experience during long LLM generations, GhidrAssist employs a streaming rendering pipeline. This pipeline converts raw Markdown chunks from the LLM into formatted HTML within a `JEditorPane` or `JTextPane`.

### Rendering Components
*   **`StreamingMarkdownRenderer`**: Manages the state of "committed" (stable) and "pending" (in-progress) text [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:13-169]().
*   **`MarkdownHelper`**: Handles the conversion of Markdown to HTML using the Flexmark library and applies theme-aware CSS [src/main/java/ghidrassist/core/MarkdownHelper.java:17-160]().
*   **`StreamingScrollManager`**: Ensures the UI automatically scrolls as new content arrives [src/main/java/ghidrassist/ui/tabs/QueryTab.java:90-91]().

### Theme-Aware CSS
GhidrAssist dynamically generates CSS by querying the `UIManager` for current theme colors (e.g., `Panel.background`, `Panel.foreground`). This ensures that code blocks, tables, and links remain readable regardless of whether the user is using a "FlatLaf Dark" or "Standard" Ghidra theme [src/main/java/ghidrassist/core/MarkdownHelper.java:30-79]().

**Markdown to Code Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Chunk["Markdown Chunk"]
        Block["Stable Block"]
    end

    subgraph "Code Entity Space"
        SMR["StreamingMarkdownRenderer"]
        MH["MarkdownHelper"]
        BBD["BlockBoundaryDetector"]
        JEP["JEditorPane / JTextPane"]
    end

    Chunk -->|append| SMR
    SMR -->|find boundary| BBD
    BBD -->|stable index| SMR
    SMR -->|fragment| MH
    MH -->|HTML + CSS| JEP
```
Sources: [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:57-87](), [src/main/java/ghidrassist/core/MarkdownHelper.java:30-79]()

## Tab Details

### Explain & Query Tabs
These tabs provide the primary interface for LLM interaction. The **Explain Tab** focuses on automated function documentation and security risk profiling [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:119-168](), while the **Query Tab** supports interactive multi-turn conversations and the ReAct agentic mode [src/main/java/ghidrassist/ui/tabs/QueryTab.java:116-168]().
*   For details, see [Explain Tab & Query Tab](#5.1).

### Semantic Graph Tab
Provides a multi-view interface for the Graph-RAG system. It includes a `ListViewPanel` for tabular data, a `GraphViewPanel` for interactive 2D visualization of function relationships, and a `SearchViewPanel` for semantic search [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:108-114]().
*   For details, see [Semantic Graph Tab](#5.2).

### Actions & RAG Management Tabs
The **Actions Tab** allows users to review and apply LLM-suggested modifications to the Ghidra database, such as renaming variables or creating structures. The **RAG Management Tab** provides tools for indexing external documentation into the Lucene-based retrieval system.
*   For details, see [Actions Tab & RAG Management Tab](#5.3).

### Settings & MCP Servers Tabs
The **Settings Tab** centralizes provider configuration (API keys, models, URLs) and plugin-wide analysis options [src/main/java/ghidrassist/ui/tabs/SettingsTab.java](). The **MCP Servers Tab** manages connections to Model Context Protocol servers for extending LLM capabilities.
*   For details, see [Settings Tab & MCP Servers Tab](#5.4).

Sources: [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:1-170](), [src/main/java/ghidrassist/ui/tabs/QueryTab.java:1-170](), [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:1-165](), [docs/getting-started.md:41-45]()

---

# Page: Explain Tab & Query Tab

# Explain Tab & Query Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/getting-started.md](docs/getting-started.md)
- [docs/tabs/explain-tab.md](docs/tabs/explain-tab.md)
- [docs/tabs/query-tab.md](docs/tabs/query-tab.md)
- [docs/tabs/semantic-graph-tab.md](docs/tabs/semantic-graph-tab.md)
- [docs/workflows/explain-workflow.md](docs/workflows/explain-workflow.md)
- [docs/workflows/query-workflow.md](docs/workflows/query-workflow.md)
- [src/main/java/ghidrassist/core/MarkdownHelper.java](src/main/java/ghidrassist/core/MarkdownHelper.java)
- [src/main/java/ghidrassist/core/streaming/RenderUpdate.java](src/main/java/ghidrassist/core/streaming/RenderUpdate.java)
- [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java](src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java)
- [src/main/java/ghidrassist/core/streaming/StreamingScrollManager.java](src/main/java/ghidrassist/core/streaming/StreamingScrollManager.java)
- [src/main/java/ghidrassist/ui/tabs/ExplainTab.java](src/main/java/ghidrassist/ui/tabs/ExplainTab.java)
- [src/main/java/ghidrassist/ui/tabs/QueryTab.java](src/main/java/ghidrassist/ui/tabs/QueryTab.java)

</details>



The **Explain Tab** and **Query Tab** constitute the primary interactive surfaces of GhidrAssist. The Explain Tab focuses on persistent, function-level documentation and automated security analysis, while the Query Tab provides a multi-turn conversational interface for free-form investigation, supporting context macros, RAG, and agentic tool use.

## Explain Tab

The `ExplainTab` is designed to build a documented understanding of a binary by generating and storing LLM-powered explanations for functions and disassembly lines [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:3-20](). It integrates a security analysis panel that visualizes risk assessments and API usage profiles derived from the binary's code [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:39-46]().

### Function & Line Explanation
The tab provides two primary analysis modes:
*   **Explain Function**: Triggers a full analysis of the current function at the cursor [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:103]().
*   **Explain Line**: Performs statement-level analysis for specific disassembly lines [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:104-106]().

### Security Info Panel
The security panel (`securityInfoPanel`) remains hidden until analysis data is available [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:168](). It displays:
*   **Risk Level**: A categorical assessment (Low, Medium, High) [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:128-129]().
*   **Activity Profile**: Behavior categories such as "Network Communication" [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:131]().
*   **API Lists**: Text areas dedicated to Network and File I/O APIs detected within the function scope [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:144-165]().

### Edit Mode Lifecycle
Users can modify generated explanations using a `CardLayout` that toggles between a view mode (`JEditorPane`) and an edit mode (`JTextArea`) [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:111-117](). Edits are persisted in the `AnalysisDB` and are protected from being overwritten by subsequent automated analyses [docs/tabs/explain-tab.md:64]().

### Component Architecture: Explain Tab
The following diagram illustrates how `ExplainTab` interacts with the `TabController` and the underlying data storage.

| Component | Role |
| :--- | :--- |
| `ExplainTab` | UI container for explanations and security metadata [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:21](). |
| `TabController` | Orchestrates LLM requests and handles hyperlink events [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:23](). |
| `MarkdownHelper` | Converts LLM Markdown to theme-aware HTML [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:24](). |
| `StreamingScrollManager` | Manages auto-scrolling during response generation [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:64](). |

**Sources:** [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:21-168](), [docs/tabs/explain-tab.md:9-64]()

---

## Query Tab

The `QueryTab` provides a conversational interface for multi-turn chats with an LLM [src/main/java/ghidrassist/ui/tabs/QueryTab.java:31-40](). It serves as the hub for advanced features like Retrieval-Augmented Generation (RAG), Model Context Protocol (MCP) tools, and autonomous ReAct agents.

### Chat Management & Persistence
The tab features a `chatHistoryTable` that displays saved sessions [src/main/java/ghidrassist/ui/tabs/QueryTab.java:53-54](). Conversations are persisted in the `AnalysisDB` via `QueryService` and `ChatSessionManager`, allowing them to span multiple Ghidra sessions [docs/tabs/query-tab.md:42]().

### Context Macros
Users can inject Ghidra-specific context into queries using macros:
*   `#func`: Current function decompiler/disassembly [src/main/java/ghidrassist/ui/tabs/QueryTab.java:74]().
*   `#line`: Current disassembly line [src/main/java/ghidrassist/ui/tabs/QueryTab.java:73]().
*   `#addr`: Current hex address [src/main/java/ghidrassist/ui/tabs/QueryTab.java:75]().
*   `#range(start, end)`: Data within a specified address range [src/main/java/ghidrassist/ui/tabs/QueryTab.java:76]().

### Enhancement Options
The UI includes checkboxes to toggle advanced capabilities:
*   **Use RAG**: Includes document context from the indexed knowledge base [src/main/java/ghidrassist/ui/tabs/QueryTab.java:117-118]().
*   **Use MCP Tools**: Enables the LLM to call external or native tools [src/main/java/ghidrassist/ui/tabs/QueryTab.java:120-122]().
*   **Agentic Mode (ReAct)**: Enables an autonomous investigation loop [src/main/java/ghidrassist/ui/tabs/QueryTab.java:124-128]().

### Tool Approval Panel
When tool calling is active, the `approvalPanel` manages user oversight [src/main/java/ghidrassist/ui/tabs/QueryTab.java:149-156](). It allows users to:
*   **Allow Once**: Approve a single tool execution [src/main/java/ghidrassist/ui/tabs/QueryTab.java:157]().
*   **Allow for Session**: Automatically approve all subsequent tool calls for the current session [src/main/java/ghidrassist/ui/tabs/QueryTab.java:158]().
*   **Deny**: Block the tool execution [src/main/java/ghidrassist/ui/tabs/QueryTab.java:159]().

### Data Flow: Query Submission
Title: Query Submission and Tool Approval Flow
```mermaid
graph TD
    User["User Input"] --> QT["QueryTab.submitButton"]
    QT --> TC["TabController.handleQuerySubmit"]
    TC --> QS["QueryService.processQuery"]
    QS --> LLM["LLM Provider"]
    LLM -- "Tool Call Request" --> TAS["ToolApprovalService"]
    TAS --> QT_AP["QueryTab.approvalPanel"]
    QT_AP -- "User Approval" --> CTH["ConversationalToolHandler"]
    CTH -- "Execution" --> TR["ToolRegistry"]
```
**Sources:** [src/main/java/ghidrassist/ui/tabs/QueryTab.java:143-167](), [docs/tabs/query-tab.md:9-91]()

---

## Rendering & Presentation Layer

GhidrAssist uses a specialized rendering pipeline to handle streaming LLM responses within the Swing `JEditorPane` environment.

### StreamingMarkdownRenderer
The `StreamingMarkdownRenderer` implements a "committed/pending" model for efficient DOM updates [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:9-13](). 
1.  **Committed Markdown**: Stable blocks of text that have already been rendered to HTML [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:15]().
2.  **Pending Markdown**: The currently arriving chunk of text that may still be incomplete (e.g., an open code block) [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:16]().
3.  **BlockBoundaryDetector**: Identifies stable boundaries to promote text from pending to committed status [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:64]().

### MarkdownHelper & Theme-Aware CSS
The `MarkdownHelper` class manages the conversion of Markdown to HTML using the Flexmark library [src/main/java/ghidrassist/core/MarkdownHelper.java:3-10](). It generates theme-aware CSS by deriving colors from the current `UIManager` theme, ensuring compatibility with both light and dark Ghidra themes [src/main/java/ghidrassist/core/MarkdownHelper.java:30-36]().

### BiDi Corruption Workaround
The system includes a workaround for `JEditorPane` HTML document corruption. During incremental updates, the `RenderUpdate` can trigger a full replacement of the document body if the internal DOM structure becomes inconsistent during streaming [src/main/java/ghidrassist/core/streaming/RenderUpdate.java:48-50]().

### RLHF Feedback Injection
The `MarkdownHelper` injects feedback links (thumbs up/down) into the generated HTML [src/main/java/ghidrassist/core/MarkdownHelper.java:131-132](). These links are handled by the `TabController` to record user feedback in the `RLHFDatabase` [src/main/java/ghidrassist/core/MarkdownHelper.java:135]().

### Component Architecture: Rendering Pipeline
Title: Markdown Rendering and UI Presentation
```mermaid
graph LR
    subgraph "Logic Space"
        SMR["StreamingMarkdownRenderer"]
        MH["MarkdownHelper"]
        BBD["BlockBoundaryDetector"]
    end

    subgraph "UI Space"
        JEP["JEditorPane (responseTextPane)"]
        SSM["StreamingScrollManager"]
    end

    SMR -- "detects boundaries" --> BBD
    SMR -- "converts fragment" --> MH
    MH -- "getThemeAwareCSS" --> CSS["UIManager Colors"]
    SMR -- "RenderUpdate" --> JEP
    JEP -- "auto-scroll" --> SSM
```
**Sources:** [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:13-87](), [src/main/java/ghidrassist/core/MarkdownHelper.java:30-136](), [src/main/java/ghidrassist/core/streaming/RenderUpdate.java:8-15]()

---

## Technical Summary Table

| Feature | Implementation Class | Primary Responsibility |
| :--- | :--- | :--- |
| **Explanation View** | `ExplainTab` | Renders function summaries and security panels [src/main/java/ghidrassist/ui/tabs/ExplainTab.java:21](). |
| **Chat Interface** | `QueryTab` | Manages multi-turn conversations and context macros [src/main/java/ghidrassist/ui/tabs/QueryTab.java:31](). |
| **Incremental Rendering** | `StreamingMarkdownRenderer` | Handles stable vs. pending markdown fragments [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java:13](). |
| **Theme Support** | `MarkdownHelper` | Generates CSS based on `UIManager` properties [src/main/java/ghidrassist/core/MarkdownHelper.java:30](). |
| **Scroll Control** | `StreamingScrollManager` | Preserves scroll position unless at the bottom [src/main/java/ghidrassist/core/streaming/StreamingScrollManager.java:13](). |

**Sources:** [src/main/java/ghidrassist/ui/tabs/ExplainTab.java](), [src/main/java/ghidrassist/ui/tabs/QueryTab.java](), [src/main/java/ghidrassist/core/MarkdownHelper.java](), [src/main/java/ghidrassist/core/streaming/StreamingMarkdownRenderer.java]()

---

# Page: Semantic Graph Tab

# Semantic Graph Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.project](.project)
- [build.gradle](build.gradle)
- [docs/index.md](docs/index.md)
- [docs/tabs/symgraph-tab.md](docs/tabs/symgraph-tab.md)
- [docs/workflows/semantic-graph-workflow.md](docs/workflows/semantic-graph-workflow.md)
- [src/main/java/ghidrassist/apiprovider/RetryHandler.java](src/main/java/ghidrassist/apiprovider/RetryHandler.java)
- [src/main/java/ghidrassist/core/SemanticGraphController.java](src/main/java/ghidrassist/core/SemanticGraphController.java)
- [src/main/java/ghidrassist/services/AnalysisDataService.java](src/main/java/ghidrassist/services/AnalysisDataService.java)
- [src/main/java/ghidrassist/ui/GhidrAssistUI.java](src/main/java/ghidrassist/ui/GhidrAssistUI.java)
- [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java](src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/SearchViewPanel.java)

</details>



The **Semantic Graph Tab** provides a structured, multi-dimensional view of the program's knowledge graph. It bridges the gap between raw disassembly and high-level semantic understanding by visualizing function relationships, security properties, and LLM-generated summaries. The tab is organized into four specialized sub-panels: **List View**, **Visual Graph**, **Search**, and **Manual Analysis**.

## Architecture and Orchestration

The semantic graph subsystem follows a Model-View-Controller (MVC) pattern where the `SemanticGraphTab` acts as the primary container, and the `SemanticGraphController` manages data flow and background execution.

### SemanticGraphController
The `SemanticGraphController` is the central orchestrator for graph operations. It manages the lifecycle of several specialized background workers and interfaces with the `AnalysisDB` to persist graph data [src/main/java/ghidrassist/core/SemanticGraphController.java:35-52]().

Key responsibilities include:
*   **Navigation**: Resolving user input (addresses or function names) to navigate the Ghidra CodeBrowser via `GoToService` [src/main/java/ghidrassist/core/SemanticGraphController.java:65-121]().
*   **Worker Management**: Coordinating asynchronous tasks for indexing, semantic analysis, and security auditing [src/main/java/ghidrassist/core/SemanticGraphController.java:41-47]().
*   **Graph Lifecycle**: Handling the reset and reindexing of the `BinaryKnowledgeGraph` [src/main/java/ghidrassist/core/SemanticGraphController.java:128-153]().

### Component Hierarchy
The `SemanticGraphTab` initializes a `JTabbedPane` containing the specialized sub-views [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:66-72]().

| Class | Role |
| :--- | :--- |
| `ListViewPanel` | Tabular display of callers, callees, and security flags. |
| `GraphViewPanel` | Interactive Java2D rendering of the semantic network. |
| `SearchViewPanel` | Semantic and full-text search interface. |
| `ManualAnalysisPanel` | Control center for triggering specific analysis workers. |

**Sources:** [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:18-45](), [src/main/java/ghidrassist/core/SemanticGraphController.java:35-52]()

---

## Visual Graph Rendering (`GraphViewPanel`)

The `GraphViewPanel` provides an interactive visualization of the knowledge graph using a custom Java2D rendering engine. It implements a Breadth-First Search (BFS) layout to organize nodes based on their distance from a selected center node.

### Rendering Engine and Layout
The panel uses a `GraphCanvas` inner class that handles coordinate transformations (zoom/pan) and anti-aliased rendering [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:138-177]().

*   **BFS Layout**: Nodes are arranged in layers based on "N-Hops" from the center node.
*   **Edge Visualization**: Edges are rendered as cubic Bezier curves (`CubicCurve2D`) with arrows indicating direction [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:10-12]().
*   **SummaryPane**: A side panel uses `MarkdownHelper` to render LLM-generated function summaries for the currently selected node [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:65-69]().

### Edge Type Color Coding
Visual distinctions are made between different relationship types to aid in rapid analysis:

| Edge Type | Color Constant | Hex Code |
| :--- | :--- | :--- |
| `CALLS` | `EDGE_CALLS` | `#22D3EE` |
| `REFERENCES` | `EDGE_REFS` | `#60A5FA` |
| `VULNERABLE` | `EDGE_VULN` | `#DC2626` |
| `TAINT` | `EDGE_TAINT` | `#F97316` |
| `NETWORK` | `EDGE_NETWORK` | `#06B6D4` |

**Sources:** [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:106-114](), [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:138-166]()

---

## List and Search Views

### ListViewPanel
The `ListViewPanel` provides a high-density textual interface for the graph. It is split into two columns:
1.  **Relationships (Left)**: Contains `JList` components for `callersList` and `calleesList`, and a `JTable` for detailed edge properties [src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java:24-31]().
2.  **Node Details (Right)**: Displays dynamic security flags (e.g., `BUFFER_OVERFLOW_RISK`, `CRYPTO_OPERATION`) and an editable LLM summary [src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java:33-38]().

### SearchViewPanel
The `SearchViewPanel` enables querying the graph using both metadata and semantic content. It allows users to find functions based on their purpose as described in LLM-generated summaries.

---

## Data Flow: Code to Semantic Space

The following diagram illustrates how raw code entities from the Ghidra `Program` are transformed into the semantic nodes and edges displayed in the UI.

### Entity Transformation Pipeline
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["Function (entryPoint)"]
        B["Reference (XRef)"]
        C["Instruction (Call/Jump)"]
    end

    subgraph "Semantic Processing (Controller/Workers)"
        D["ReindexWorker"]
        E["SemanticAnalysisWorker"]
        F["SecurityAnalysisWorker"]
    end

    subgraph "Natural Language Space (UI)"
        G["KnowledgeNode (Summary)"]
        H["EdgeType (CALLS_VULNERABLE)"]
        I["SecurityFlag (INTEGER_OVERFLOW_RISK)"]
    end

    A --> D
    B --> D
    C --> F
    D --> G
    E --> G
    F --> H
    F --> I
    G --> J["GraphViewPanel (Visual)"]
    G --> K["ListViewPanel (Textual)"]
```
**Sources:** [src/main/java/ghidrassist/core/SemanticGraphController.java:159-210](), [src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java:45-60]()

---

## Background Analysis Infrastructure

Operations in the Semantic Graph tab are non-blocking, utilizing `SwingWorker` implementations to maintain UI responsiveness.

### Analysis Workers
The `SemanticGraphController` manages the following workers:
*   **ReindexWorker**: Extracts the initial structure (functions and call edges) from the binary [src/main/java/ghidrassist/core/SemanticGraphController.java:159-173]().
*   **SemanticAnalysisWorker**: Dispatches batches of functions to the LLM to generate natural language summaries [src/main/java/ghidrassist/core/SemanticGraphController.java:43]().
*   **CommunityDetectionWorker**: Groups related functions into modules using graph algorithms (e.g., Leiden or Label Propagation) [src/main/java/ghidrassist/core/SemanticGraphController.java:47]().
*   **NetworkFlowAnalysisWorker**: Traces data flow through network-related APIs (send/recv) [src/main/java/ghidrassist/core/SemanticGraphController.java:46]().

### Navigation Flow
```mermaid
sequenceDiagram
    participant UI as SemanticGraphTab
    participant CTRL as SemanticGraphController
    participant DB as AnalysisDB
    participant GH as Ghidra GoToService

    UI->>CTRL: handleGo("0x123456")
    CTRL->>CTRL: parseAddress("0x123456")
    CTRL->>GH: goTo(Address)
    GH-->>UI: updateLocation(ProgramLocation)
    UI->>DB: getKnowledgeNode(address)
    DB-->>UI: KnowledgeNode
    UI->>UI: refreshCurrentView()
```
**Sources:** [src/main/java/ghidrassist/core/SemanticGraphController.java:65-121](), [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:176-186]()

---

## User Operations and State Management

### Graph Management
The tab provides buttons for destructive and constructive graph operations:
*   **Reset Graph**: Clears all persisted graph data for the current binary in `AnalysisDB` [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:75-76]().
*   **ReIndex Binary**: Rebuilds the structure, semantic, security, and network analysis layers [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:78-79]().
*   **Semantic Analysis**: Triggers the LLM to generate summaries for stale or unindexed nodes [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:81-82]().

### Visual Controls
In the `GraphViewPanel`, users can control the scope of the visualization:
*   **N-Hops Spinner**: Limits the depth of the BFS traversal from the center node [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:54]().
*   **Filter Checkboxes**: Toggle visibility of specific edge types like `showCalls`, `showVuln`, and `showNetwork` [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:55-57]().
*   **Zoom Controls**: Standard Zoom In/Out/Fit functionality implemented via `AffineTransform` [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:60-63]().

**Sources:** [src/main/java/ghidrassist/ui/tabs/SemanticGraphTab.java:137-165](), [src/main/java/ghidrassist/ui/tabs/semanticgraph/GraphViewPanel.java:38-70]()

---

# Page: Actions Tab & RAG Management Tab

# Actions Tab & RAG Management Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tabs/actions-tab.md](docs/tabs/actions-tab.md)
- [docs/tabs/rag-tab.md](docs/tabs/rag-tab.md)
- [src/main/java/ghidrassist/apiprovider/LMStudioProvider.java](src/main/java/ghidrassist/apiprovider/LMStudioProvider.java)
- [src/main/java/ghidrassist/apiprovider/OllamaProvider.java](src/main/java/ghidrassist/apiprovider/OllamaProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java](src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java)
- [src/main/java/ghidrassist/core/ActionConstants.java](src/main/java/ghidrassist/core/ActionConstants.java)
- [src/main/java/ghidrassist/core/ActionExecutor.java](src/main/java/ghidrassist/core/ActionExecutor.java)
- [src/main/java/ghidrassist/core/ActionParser.java](src/main/java/ghidrassist/core/ActionParser.java)
- [src/main/java/ghidrassist/core/RAGDocumentInfo.java](src/main/java/ghidrassist/core/RAGDocumentInfo.java)
- [src/main/java/ghidrassist/core/RAGEngine.java](src/main/java/ghidrassist/core/RAGEngine.java)
- [src/main/java/ghidrassist/core/SearchResult.java](src/main/java/ghidrassist/core/SearchResult.java)
- [src/main/java/ghidrassist/db/migration/V7_LlmRenames.java](src/main/java/ghidrassist/db/migration/V7_LlmRenames.java)
- [src/main/java/ghidrassist/services/ActionAnalysisService.java](src/main/java/ghidrassist/services/ActionAnalysisService.java)
- [src/main/java/ghidrassist/services/RAGManagementService.java](src/main/java/ghidrassist/services/RAGManagementService.java)
- [src/main/java/ghidrassist/ui/tabs/ActionsTab.java](src/main/java/ghidrassist/ui/tabs/ActionsTab.java)
- [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java](src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java)

</details>



This section documents the subsystems responsible for automated code refactoring and external document knowledge retrieval. The **Actions Tab** provides a structured interface for applying LLM-suggested modifications (renames, retypes) to the Ghidra database, while the **RAG Management Tab** handles the ingestion and search of external documentation via a Lucene-based hybrid search engine.

## Actions Tab & Automated Analysis

The Actions Tab allows users to select specific analysis tasks (e.g., "Rename Function", "Auto Create Struct") and view suggested changes in a tabular format before applying them to the program [src/main/java/ghidrassist/ui/tabs/ActionsTab.java:15-31]().

### ActionAnalysisService
This service orchestrates the lifecycle of an action request. It extracts the decompiled code of the target function using `CodeUtils.getFunctionCode` [src/main/java/ghidrassist/services/ActionAnalysisService.java:47-50](), retrieves the relevant prompt template from `ActionConstants` [src/main/java/ghidrassist/services/ActionAnalysisService.java:91-93](), and dispatches an asynchronous request to the configured LLM provider [src/main/java/ghidrassist/services/ActionAnalysisService.java:97-98]().

### ActionParser
Since different LLM providers (OpenAI, Anthropic, Ollama) return tool calls in varying formats, the `ActionParser` serves as a normalization layer.
*   **Multi-stage Extraction**: It first attempts to parse the response as raw JSON [src/main/java/ghidrassist/core/ActionParser.java:45-50](). If that fails, it looks for OpenAI-style `choices` [src/main/java/ghidrassist/core/ActionParser.java:54-67]() or Anthropic-style `content` blocks [src/main/java/ghidrassist/core/ActionParser.java:84-93]().
*   **Normalization**: It converts Anthropic `tool_use` blocks into standard OpenAI-style `tool_calls` for the UI [src/main/java/ghidrassist/core/ActionParser.java:122-159]().
*   **Regex Fallback**: If the response is wrapped in Markdown code blocks, it uses regex patterns to extract the JSON payload [src/main/java/ghidrassist/core/ActionParser.java:168-175]().

### ActionExecutor & Provenance
The `ActionExecutor` performs the actual modifications within Ghidra transactions [src/main/java/ghidrassist/core/ActionExecutor.java:56-80](). 
*   **Auto Create Struct**: Uses `FillOutStructureHelper` and the Ghidra decompiler to automatically define structures based on pointer offset access patterns identified by the LLM [src/main/java/ghidrassist/core/ActionExecutor.java:164-173]().
*   **Provenance Tracking**: When a rename is executed, the service records the change in the `llm_renames` table [src/main/java/ghidrassist/core/ActionExecutor.java:97-100](). This allows the SymGraph collaboration system to distinguish between user-defined symbols and AI-generated suggestions [src/main/java/ghidrassist/db/migration/V7_LlmRenames.java:8-11]().

### Action Request Flow
The following diagram illustrates the flow from a user selecting an action to the modification of the Ghidra Program Database.

**Action Execution Workflow**
```mermaid
sequenceDiagram
    participant UI as ActionsTab
    participant SVC as ActionAnalysisService
    participant LLM as APIProvider
    participant PARSE as ActionParser
    participant EXEC as ActionExecutor
    participant DB as ProgramDB

    UI->>SVC: createAnalysisRequest(Function, selectedActions)
    SVC->>LLM: sendRequestAsyncWithFunctions(prompt, templates)
    LLM-->>SVC: Raw Response (JSON/Markdown)
    SVC->>PARSE: parseAndDisplay(response, tableModel)
    PARSE-->>UI: Populate Results Table
    UI->>SVC: applyActions(model, program)
    SVC->>EXEC: executeAction(action, args)
    EXEC->>DB: startTransaction("Execute Action")
    EXEC->>DB: setName() / setDataType()
    EXEC->>DB: endTransaction()
```
Sources: [src/main/java/ghidrassist/services/ActionAnalysisService.java:38-101](), [src/main/java/ghidrassist/core/ActionParser.java:28-38](), [src/main/java/ghidrassist/core/ActionExecutor.java:86-122]()

## RAG Management Tab & Knowledge Engine

The RAG (Retrieval-Augmented Generation) subsystem enables GhidrAssist to ground its answers in external technical documentation, such as PDF manuals or header files.

### RAGEngine Architecture
The `RAGEngine` implements a hybrid search strategy using Apache Lucene [src/main/java/ghidrassist/core/RAGEngine.java:28-31]().
*   **Chunking**: Large documents are split into smaller segments for indexing [src/main/java/ghidrassist/core/RAGEngine.java:147-150]().
*   **Embedding Cache**: To avoid redundant API calls, embeddings are stored in a Guava cache (`embeddingCache`) [src/main/java/ghidrassist/core/RAGEngine.java:35-38]() and persisted in the Lucene index as serialized strings [src/main/java/ghidrassist/core/RAGEngine.java:170-173]().
*   **Hybrid Search**: Combines traditional BM25 keyword scoring with vector similarity (Cosine Similarity) calculated via the `APIProvider.getEmbeddings` method [src/main/java/ghidrassist/core/RAGEngine.java:156-159]().

### RAGManagementService
This service provides the interface between the `RAGManagementTab` UI and the `RAGEngine`. It handles:
*   **Ingestion**: `addDocuments(File[])` triggers the `RAGEngine.ingestDocuments` pipeline [src/main/java/ghidrassist/services/RAGManagementService.java:22-28]().
*   **Stats**: Aggregates counts of files, chunks, and embeddings for the `statsLabel` [src/main/java/ghidrassist/services/RAGManagementService.java:65-70]().
*   **Search Modes**: Exposes `searchHybrid`, `searchSemantic`, and `searchKeyword` methods [src/main/java/ghidrassist/services/RAGManagementService.java:91-107]().

### Knowledge Space Mapping
The following diagram bridges the "Natural Language Space" (user queries and documents) to the "Code Entity Space" (Lucene index and embeddings).

**RAG Data Flow & Storage**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DOC["External Documents (PDF/TXT)"]
        QUERY["User Search Query"]
    end

    subgraph "RAGEngine (Processing)"
        CHUNK["chunkContent()"]
        EMB_SVC["APIProvider.getEmbeddings()"]
        CACHE["embeddingCache (Guava)"]
    end

    subgraph "Code Entity Space (Lucene Index)"
        LUCENE_DIR["FSDirectory (indexDirectory)"]
        FIELD_CONT["TextField: 'content'"]
        FIELD_EMB["StoredField: 'embedding'"]
        FIELD_META["StringField: 'filename'"]
    end

    DOC --> CHUNK
    CHUNK --> EMB_SVC
    EMB_SVC --> CACHE
    CACHE --> FIELD_EMB
    CHUNK --> FIELD_CONT
    FIELD_EMB --> LUCENE_DIR
    FIELD_CONT --> LUCENE_DIR
    FIELD_META --> LUCENE_DIR
    QUERY --> EMB_SVC
```
Sources: [src/main/java/ghidrassist/core/RAGEngine.java:28-114](), [src/main/java/ghidrassist/core/RAGEngine.java:139-175](), [src/main/java/ghidrassist/services/RAGManagementService.java:75-107]()

## Implementation Details

### Action Templates
The system uses predefined templates to define the schema of tools exposed to the LLM. These are defined in `ActionConstants`.

| Action Name | Description | Parameters |
| :--- | :--- | :--- |
| `rename_function` | Renames a function | `new_name` |
| `rename_variable` | Renames a variable in a function | `func_name`, `var_name`, `new_name` |
| `retype_variable` | Changes a variable's data type | `func_name`, `var_name`, `new_type` |
| `auto_create_struct` | Infers a structure from variable usage | `func_name`, `var_name` |

Sources: [src/main/java/ghidrassist/core/ActionConstants.java:8-42]()

### LLM Response Normalization
The `ActionParser` handles the complexity of varied provider responses:

```java
// Example of normalization logic in ActionParser
if (message.has("tool_calls")) {
    // OpenAI style
    return message.get("tool_calls"); 
} else if (message.has("content")) {
    // Anthropic style conversion
    return convertAnthropicToolUseToToolCalls(message.getAsJsonArray("content"));
}
```
Sources: [src/main/java/ghidrassist/core/ActionParser.java:62-78]()

### RAG Search Logic
The `RAGManagementService` dispatches search requests based on the user's selection in the `searchTypeCombo` [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java:68](). Hybrid search is the default, which merges keyword results from Lucene's `BM25Similarity` with vector distance calculations [src/main/java/ghidrassist/services/RAGManagementService.java:91-107]().

Sources: [src/main/java/ghidrassist/services/RAGManagementService.java:91-107](), [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java:164-170]()

---

# Page: Settings Tab & MCP Servers Tab

# Settings Tab & MCP Servers Tab

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/settings-tab-full.png](docs/screenshots/settings-tab-full.png)
- [docs/tabs/settings-tab.md](docs/tabs/settings-tab.md)
- [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java](src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java](src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java](src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java](src/main/java/ghidrassist/ui/tabs/MCPServersTab.java)
- [src/main/java/ghidrassist/ui/tabs/SettingsTab.java](src/main/java/ghidrassist/ui/tabs/SettingsTab.java)

</details>



The **Settings Tab** and **MCP Servers Tab** serve as the central configuration hub for GhidrAssist. These components manage LLM provider credentials, Model Context Protocol (MCP) server lifecycles, SymGraph cloud synchronization, and local persistence paths. The implementation utilizes `SwingWorker` for asynchronous validation and `GSON` for complex configuration persistence within Ghidra's preference system.

## SettingsTab Implementation

The `SettingsTab` class [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:43-43]() provides a unified interface for global plugin configuration. It organizes settings into six logical sections: LLM Providers, MCP Servers, SymGraph, System Prompt, Database Paths, and Analysis Options [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:33-42]().

### LLM Provider Management
Providers are stored as a JSON list in Ghidra preferences under the key `GhidrAssist.APIProviders` [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:111-114](). The UI uses a `DefaultTableModel` to display configured backends and a `JComboBox` to select the active provider [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:138-171]().

Key features include:
*   **Reasoning Effort:** A dropdown for models supporting extended thinking (e.g., OpenAI o1, Claude 3.7), mapping "None", "Low", "Medium", and "High" to token limits [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:151-158]().
*   **Async Validation:** When the "Test" button is clicked, an `activeLlmTestWorker` (SwingWorker) is spawned to verify connectivity without freezing the Ghidra UI [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:94-94]().
*   **OAuth Integration:** Supports OAuth flows for OpenAI and Gemini via `OpenAIOAuthTokenManager` and `GeminiOAuthTokenManager` [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:25-27]().

### SymGraph & Database Configuration
*   **SymGraph:** Configures the `SymGraphService` URL and API Key for symbol sharing [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:63-70]().
*   **Database Paths:** Allows users to override the default locations for the Analysis DB (`ghidrassist_analysis.db`), RLHF DB (`ghidrassist_rlhf.db`), and the Lucene RAG index [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:77-80]().

### System Prompt
The system prompt is managed via a `JTextArea` [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:73-73](). Changes are persisted via the `saveButton`, while `revertButton` restores the factory default prompt [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:74-75]().

## MCP Servers Tab & Registry

GhidrAssist implements the Model Context Protocol to extend the LLM's capabilities with external tools.

### MCPServerConfig
The `MCPServerConfig` class [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:14-14]() is a data model supporting three transport types:
1.  **SSE (Server-Sent Events):** For standard remote MCP servers [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:17-17]().
2.  **STREAMABLE_HTTP:** For HTTP-based tool providers [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:18-18]().
3.  **STDIO (CLI Process):** For local servers launched as child processes [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:19-19]().

For **STDIO** transports, the configuration includes the `command`, `args` (as a list), `env` (environment variables), and `cwd` (working directory) [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:59-62]().

### MCPServerRegistry
The `MCPServerRegistry` [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:19-19]() is a singleton that manages the persistence of server configurations using the `GhidrAssist.MCPServers` preference key [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:22-22]().

*   **Lifecycle Events:** The `MCPServerRegistryHandler` interface allows the UI to react to `onServerAdded`, `onServerRemoved`, and `onServerUpdated` events [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:30-35]().
*   **Default Servers:** On first run, `initializeDefaults()` creates a disabled entry for the `GhidrAssistMCP` server [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:196-210]().

### MCPServerDialog
The `MCPServerDialog` [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:32-32]() provides a dynamic form that toggles fields based on the selected transport.
*   If **Network Transport** (SSE/HTTP) is selected, it shows the `urlField` [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:143-150]().
*   If **STDIO** is selected, it displays `commandField`, `argsField`, `cwdField`, and `envArea` (for JSON-formatted environment variables) [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:152-190]().

## Technical Architecture Diagrams

### Configuration Data Flow
This diagram shows how user input in the UI is transformed into persistent storage and runtime configurations.

Title: Settings Persistence and Runtime Injection
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI["SettingsTab / MCPServersTab"]
        Dialog["MCPServerDialog"]
    end

    subgraph "Code Entity Space (Logic & Storage)"
        Registry["MCPServerRegistry"]
        Config["MCPServerConfig"]
        APIConfig["APIProviderConfig"]
        GPreferences["ghidra.framework.preferences.Preferences"]
        Controller["TabController"]
    end

    UI -->|Updates| APIConfig
    Dialog -->|Builds| Config
    Config -->|Register| Registry
    Registry -->|GSON Serialize| GPreferences
    APIConfig -->|GSON Serialize| GPreferences
    
    GPreferences -->|Load on Startup| Registry
    Controller -->|Read Active Provider| GPreferences
```
Sources: [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:110-125](), [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:71-77](), [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:211-216]()

### MCP Server Connectivity Logic
This diagram bridges the UI "Test Connection" action to the underlying transport validation.

Title: MCP Connection Validation Workflow
```mermaid
graph LR
    subgraph "UI Space"
        BTN["testButton (MCPServersTab)"]
        Worker["activeTestWorker (SwingWorker)"]
    end

    subgraph "Code Space"
        Config["MCPServerConfig"]
        Client["MCPClientAdapter"]
        Transport{"TransportType"}
    end

    BTN -->|Execute| Worker
    Worker -->|Read| Config
    Config --> Transport
    Transport -->|STDIO| Process["ProcessBuilder Check"]
    Transport -->|SSE/HTTP| Network["HTTP Client Probe"]
    Process -->|Result| Worker
    Network -->|Result| Worker
    Worker -->|Update UI| BTN
```
Sources: [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:151-184](), [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:180-186]()

## Summary of Key Classes

| Class | Responsibility |
| :--- | :--- |
| `SettingsTab` | Main UI for global settings, LLM providers, and DB paths. |
| `MCPServersTab` | Specialized UI for managing Model Context Protocol server lists. |
| `MCPServerRegistry` | Singleton managing persistence and state of MCP server configs. |
| `MCPServerConfig` | Data object defining connection parameters (Transport, URL, Cmd, Env). |
| `MCPServerDialog` | Modal dialog for creating/editing MCP server entries with validation. |
| `MCPServersTableModel` | Table adapter for displaying `MCPServerConfig` objects. |

Sources: [src/main/java/ghidrassist/ui/tabs/SettingsTab.java:43-43](), [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:16-16](), [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:19-19](), [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:14-14](), [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:32-32]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java](src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPTool.java](src/main/java/ghidrassist/mcp2/tools/MCPTool.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java](src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java](src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java)

</details>



GhidrAssist implements the **Model Context Protocol (MCP)**, allowing it to act as an MCP client that can consume tools, resources, and prompts from external MCP servers. This integration enables the LLM to interact with external systems—such as web search, file systems, or specialized analysis engines—seamlessly alongside Ghidra's native capabilities.

## Architecture Overview

GhidrAssist acts as a multi-client orchestrator. It manages connections to multiple MCP servers simultaneously, aggregates their tools, and exposes them to the central `ToolRegistry`. The integration is built on the official MCP Java SDK, providing robust support for various transport protocols.

### System Connectivity Bridge

The following diagram illustrates how the MCP subsystem bridges the Natural Language Space (LLM queries) to the Code Entity Space (External Tools/Data).

**MCP Tool Flow Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Chat Query"]
        LLM["LLM (OpenAI/Anthropic)"]
    end

    subgraph "GhidrAssist Core"
        TR["ToolRegistry"]
        MTM["MCPToolManager"]
        MCA["MCPClientAdapter"]
    end

    subgraph "External Code/Tool Space"
        Server1["MCP Server (STDIO)"]
        Server2["MCP Server (SSE)"]
        Tools["External Tools (e.g., Brave Search, Filesystem)"]
    end

    UserQuery --> LLM
    LLM -- "Function Call" --> TR
    TR -- "Dispatch" --> MTM
    MTM -- "Route by Prefix" --> MCA
    MCA -- "JSON-RPC" --> Server1
    MCA -- "JSON-RPC" --> Server2
    Server1 --> Tools
    Server2 --> Tools
```
**Sources:** [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32-38](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:41-50]()

---

## Key Components

### MCPToolManager
The `MCPToolManager` is a singleton that implements the `ToolProvider` interface [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32](). It is responsible for:
*   **Initialization**: Connecting to all enabled servers defined in the registry [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-182]().
*   **Tool Aggregation**: Collecting `MCPTool` definitions from all active clients and wrapping them in `MCPToolAdapter` instances [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:81-86]().
*   **Execution Routing**: Receiving tool execution requests and dispatching them to the correct `MCPClientAdapter` based on the tool's server prefix [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:89-114]().

### MCPClientAdapter
This component wraps the official `McpAsyncClient` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:44](). It handles the lifecycle of a connection to a specific server, including:
*   **Transport Creation**: Supporting `STDIO`, `SSE`, and `STREAMABLE_HTTP` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:128-146]().
*   **Discovery**: Fetching tools, resources, and prompts immediately after a successful connection [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:100-103]().

### Data Models & Adapters
*   **MCPTool**: A server-agnostic representation of a tool following the MCP specification [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:12](). It can convert its schema into an OpenAI-compatible function calling format [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:73-94]().
*   **MCPToolAdapter**: Implements the unified `Tool` interface used by GhidrAssist's `ToolRegistry`. It prefixes tool names with the server name (e.g., `server.tool_name`) to prevent namespace collisions between different servers [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java:13-27]().

---

## Tool Registration & Discovery

When a program is loaded or the plugin is initialized, the `MCPToolManager` triggers the discovery process.

| Step | Component | Action |
| :--- | :--- | :--- |
| 1 | `MCPServerRegistry` | Provides list of enabled server configurations. |
| 2 | `MCPToolManager` | Spawns `MCPClientAdapter` for each configuration. |
| 3 | `MCPClientAdapter` | Establishes transport and calls `listTools`. |
| 4 | `MCPToolManager` | Prefixes names and registers them into the global `ToolRegistry`. |

**Sources:** [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-185](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:77-106]()

---

## Detailed Subsystems

For deeper technical details on specific areas of the MCP integration, see the following child pages:

### [MCP Server Configuration & Registry](#6.1)
Covers how servers are defined, stored, and managed.
*   **Transport Types**: Details on `STDIO` (local processes), `SSE` (Server-Sent Events), and `STREAMABLE_HTTP`.
*   **Persistence**: How `MCPServerRegistry` saves configurations to JSON.
*   **UI**: The `MCPServersTab` and `MCPServerDialog` for adding/editing servers.

### [MCP Protocol & Tool Execution](#6.2)
Covers the runtime behavior of the protocol.
*   **Connection Lifecycle**: How `MCPClientAdapter` manages the async connection state.
*   **Execution Dispatch**: The path of a tool call from the LLM's JSON response to the external server's execution.
*   **Error Handling**: How transport failures or tool timeouts are reported back to the conversation loop.

---

# Page: MCP Server Configuration & Registry

# MCP Server Configuration & Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/mcp2/prompts/MCPPrompt.java](src/main/java/ghidrassist/mcp2/prompts/MCPPrompt.java)
- [src/main/java/ghidrassist/mcp2/prompts/MCPPromptArgument.java](src/main/java/ghidrassist/mcp2/prompts/MCPPromptArgument.java)
- [src/main/java/ghidrassist/mcp2/resources/MCPResource.java](src/main/java/ghidrassist/mcp2/resources/MCPResource.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java](src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java](src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java](src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java](src/main/java/ghidrassist/ui/tabs/MCPServersTab.java)

</details>



The Model Context Protocol (MCP) integration in GhidrAssist allows users to extend the LLM's capabilities by connecting to external tool servers. This page details the configuration models, the persistent registry for managing these connections, and the UI components used for server administration.

## MCPServerConfig: The Connection Model

The `MCPServerConfig` class serves as a union-like data structure that accommodates different transport mechanisms. It defines how GhidrAssist connects to an MCP server, whether it is a remote network service or a local command-line process [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:14-14]().

### Transport Types
GhidrAssist supports three primary transport mechanisms defined in the `TransportType` enum [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:16-19]():

| Transport Type | Description | Key Fields |
| :--- | :--- | :--- |
| `SSE` | Server-Sent Events over HTTP | `url` |
| `STREAMABLE_HTTP` | Standard HTTP with streaming response support | `url` |
| `STDIO` | Local CLI process using standard input/output | `command`, `args`, `env`, `cwd` |

### Field Categorization
Depending on the selected `TransportType`, different fields in `MCPServerConfig` are utilized:

*   **Common Fields**: `name`, `enabled`, `connectionTimeout`, `requestTimeout` [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:52-57]().
*   **Network Fields**: `url` (normalized to include protocol via `getBaseUrl()`) [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:100-106](), [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:191-199]().
*   **STDIO Fields**: `command` (the executable), `args` (list of strings), `env` (map of environment variables), and `cwd` (working directory) [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:59-62]().

**Sources**: [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:14-210]()

## MCPServerRegistry: Persistence & Lifecycle

`MCPServerRegistry` is a singleton class responsible for managing the lifecycle of MCP server configurations and persisting them to Ghidra's preference system [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:19-21]().

### Persistence Mechanism
Configurations are stored as a JSON array under the Ghidra preference key `GhidrAssist.MCPServers` [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:22-22](). 
*   **Loading**: On initialization, `loadServers()` retrieves the JSON string from `Preferences`, deserializes it using GSON, and performs validation [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:215-226]().
*   **Saving**: Any modification (add, remove, update) triggers `saveServers()`, which serializes the current list back to preferences [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:72-72]().

### Event Handling
The registry supports an `MCPServerRegistryHandler` interface to notify other components (like the UI or the `MCPToolManager`) when configurations change [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:30-35]().

### Data Flow: Configuration Persistence
The following diagram illustrates how configuration data moves from the UI through the Registry into Ghidra's persistent storage.

Title: MCP Configuration Data Flow
```mermaid
graph TD
    subgraph "UI Space"
        Dialog["MCPServerDialog"]
        Tab["MCPServersTab"]
    end

    subgraph "Logic Space"
        Registry["MCPServerRegistry (Singleton)"]
        Config["MCPServerConfig (POJO)"]
    end

    subgraph "Persistence Space"
        GPrefs["Ghidra Preferences (JSON)"]
    end

    Dialog -- "isValid()" --> Config
    Config -- "addServer()" --> Registry
    Registry -- "saveServers()" --> GPrefs
    GPrefs -- "loadServers()" --> Registry
    Registry -- "onServersChanged()" --> Tab
```
**Sources**: [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java:19-226](), [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:28-34]()

## UI Components: MCPServersTab & MCPServerDialog

The MCP configuration UI is split between a management table and a detailed configuration dialog.

### MCPServersTab
The `MCPServersTab` provides a tabular view of all configured servers [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:16-21](). It includes:
*   **Server Table**: Displays Name, Target (URL or Command), Enabled status, and Transport type [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:46-49]().
*   **Connectivity Testing**: The `testConnection()` method spawns a `SwingWorker` to verify if a server is reachable before the user commits to using it in a session [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:151-184]().

### MCPServerDialog
The `MCPServerDialog` is a modal window for creating or editing `MCPServerConfig` objects [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:32-35]().
*   **Dynamic UI**: The dialog calls `updateTransportFields()` to show/hide fields based on the selected `TransportType`. For example, selecting `STDIO` hides the `URL` field and shows `Command`, `Arguments`, and `Environment JSON` fields [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:223-223]().
*   **Shell Argument Parsing**: Arguments are entered as a single string and parsed into a `List<String>` for the config object [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:40-40]().
*   **Environment JSON**: Environment variables are managed as a JSON object string in the UI and converted to a `Map<String, String>` [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:98-98]().

### UI Entity Mapping
This diagram maps the visual UI elements to their corresponding code entities and data fields.

Title: UI to Code Entity Mapping
```mermaid
graph LR
    subgraph "MCPServerDialog (UI)"
        txtName["Name Field"]
        cmbTransport["Transport Dropdown"]
        txtUrl["URL Field"]
        txtCmd["Command Field"]
        txtEnv["Environment JSON Area"]
    end

    subgraph "MCPServerConfig (Code)"
        cfgName["name: String"]
        cfgTrans["transport: TransportType"]
        cfgUrl["url: String"]
        cfgCmd["command: String"]
        cfgEnv["env: Map<String, String>"]
    end

    txtName --> cfgName
    cmbTransport --> cfgTrans
    txtUrl --> cfgUrl
    txtCmd --> cfgCmd
    txtEnv -- "Gson.fromJson()" --> cfgEnv
```
**Sources**: [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java:79-111](), [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java:52-62]()

## Connectivity Testing Logic

The `testConnection()` function in `MCPServersTab` performs basic validation and connectivity checks [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:151-184]():

1.  **Validation**: Ensures required fields (URL for network, Command for STDIO) are present [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:164-181]().
2.  **Asynchronous Execution**: Uses a `SwingWorker` to prevent UI freezing during network I/O or process startup [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:184-184]().
3.  **Result Reporting**: Updates the UI with a success or failure message based on the background task result.

**Sources**: [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java:151-200]()

---

# Page: MCP Protocol & Tool Execution

# MCP Protocol & Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java](src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPTool.java](src/main/java/ghidrassist/mcp2/tools/MCPTool.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java](src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java)
- [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java](src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java)

</details>



This page documents the implementation of the Model Context Protocol (MCP) within GhidrAssist. It covers how the plugin acts as an MCP client, manages connections to external MCP servers, and integrates discovered tools into the unified tool execution pipeline.

## MCP Client Architecture

GhidrAssist implements the MCP client role using an adapter pattern that wraps the official MCP SDK. The `MCPClientAdapter` manages the lifecycle of a connection to a single MCP server, supporting multiple transport layers.

### Connection Lifecycle & Transport
The `MCPClientAdapter` initializes a `McpAsyncClient` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:44-44]() based on the `MCPServerConfig` [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:43-43](). It supports three primary transport types:

| Transport Type | Implementation Class | Description |
| :--- | :--- | :--- |
| `STDIO` | `StdioClientTransport` | Launches a local process and communicates via stdin/stdout. |
| `SSE` | `HttpClientSseClientTransport` | Connects to a remote server using Server-Sent Events. |
| `STREAMABLE_HTTP` | `HttpClientStreamableHttpTransport` | Uses a bidirectional HTTP-based stream. |

When `connect()` is called [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:77-123](), the adapter creates the transport, initializes the client, and performs discovery for tools, resources, and prompts [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:101-103]().

### Diagram: MCP Connection & Discovery
This diagram shows how the `MCPClientAdapter` bridges the GhidrAssist environment with external MCP servers.

```mermaid
sequenceDiagram
    participant MTM as "MCPToolManager"
    participant MCA as "MCPClientAdapter"
    participant SDK as "McpAsyncClient (SDK)"
    participant SRV as "External MCP Server"

    MTM->>MCA: connect()
    MCA->>SDK: initialize()
    SDK->>SRV: List Tools Request
    SRV-->>SDK: Tool Definitions (JSON)
    SDK-->>MCA: List<McpSchema.Tool>
    MCA->>MCA: discoverTools()
    MCA->>MTM: onToolsDiscovered(List<MCPTool>)
```
Sources: [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:77-123](), [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-200]()

## Tool Management & Dispatching

The `MCPToolManager` is the central orchestrator for all MCP-related activities. It implements the `ToolProvider` interface [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32-32](), allowing it to register tools into the global `ToolRegistry`.

### Data Models
*   **`MCPTool`**: A server-agnostic representation of a tool discovered via the protocol [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:12-12](). It stores the tool's name, description, and JSON input schema [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:14-17]().
*   **`MCPToolAdapter`**: Wraps an `MCPTool` to provide a prefixed name (e.g., `servername.toolname`) [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java:13-16](). This prevents naming collisions between different MCP servers or native tools.

### Execution Flow
When a tool is executed via `executeTool(name, args)` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:89-114](), the manager:
1.  Locates the `MCPTool` and its associated `MCPClientAdapter` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:90-96]().
2.  Strips the server prefix to get the `originalToolName` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:103-103]().
3.  Delegates the execution to the `MCPClientAdapter` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:105-105]().
4.  Returns a `CompletableFuture<ToolResult>` containing the server's response [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:106-109]().

### Diagram: Tool Execution Dispatch
This diagram maps the logical execution of an MCP tool to the specific classes and methods in the codebase.

```mermaid
graph TD
    subgraph "GhidrAssist Core"
        CTH["ConversationalToolHandler"] -- "calls" --> TR["ToolRegistry"]
    end

    subgraph "MCP Subsystem"
        TR -- "dispatches to" --> MTM["MCPToolManager::executeTool"]
        MTM -- "finds" --> MTA["MCPToolAdapter"]
        MTM -- "delegates to" --> MCA["MCPClientAdapter::executeTool"]
        MCA -- "SDK call" --> SDK["McpAsyncClient::callTool"]
    end

    subgraph "External"
        SDK -- "JSON-RPC" --> EXT["MCP Server Process/URL"]
    end

    MTA -. "references" .-> MT["MCPTool"]
```
Sources: [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:89-114](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:232-260](), [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java:13-27]()

## Implementation Details

### Server Initialization
The `MCPToolManager` initializes connections asynchronously to avoid blocking the Event Dispatch Thread (EDT) [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:168-170](). It retrieves enabled servers from the `MCPServerRegistry` and attempts to connect to each [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:171-180]().

### Error Handling
Errors during connection or execution are captured and propagated through the `MCPToolManagerHandler` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:45-50](). If a tool execution fails, the manager catches the exception and returns a `ToolResult.error()` [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:110-113]().

### JSON Schema Conversion
To facilitate LLM function calling, `MCPTool` provides a `toFunctionSchema()` method [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:73-94](). This converts the MCP-standard `inputSchema` (a `JsonObject`) into a `Map<String, Object>` structure compatible with OpenAI-style function definitions [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:111-120]().

### Key Classes and Roles

| Class | Role |
| :--- | :--- |
| `MCPToolManager` | Singleton manager for all MCP servers and tools; implements `ToolProvider`. |
| `MCPClientAdapter` | Wrapper for the official MCP SDK; handles `STDIO`/`SSE`/`HTTP` transports. |
| `MCPTool` | POJO representing a tool's metadata and schema as defined by the MCP spec. |
| `MCPToolAdapter` | Adapter that adds server-name prefixing to `MCPTool` for the `ToolRegistry`. |

Sources: [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:32-54](), [src/main/java/ghidrassist/mcp2/protocol/MCPClientAdapter.java:41-65](), [src/main/java/ghidrassist/mcp2/tools/MCPTool.java:12-28](), [src/main/java/ghidrassist/mcp2/tools/MCPToolAdapter.java:13-27]()

---

# Page: SymGraph Collaboration System

# SymGraph Collaboration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/SymGraphController.java](src/main/java/ghidrassist/core/SymGraphController.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java](src/main/java/ghidrassist/services/symgraph/SymGraphModels.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java](src/main/java/ghidrassist/services/symgraph/SymGraphService.java)
- [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java](src/main/java/ghidrassist/ui/tabs/SymGraphTab.java)
- [src/main/java/ghidrassist/workers/SymGraphPullWorker.java](src/main/java/ghidrassist/workers/SymGraphPullWorker.java)

</details>



The **SymGraph Collaboration System** is a cloud-synchronization framework within GhidrAssist that enables reverse engineers to share binary analysis metadata, symbols, and knowledge graph structures. It provides a centralized repository for analysis results, allowing teams to push local discoveries and pull updates from others, complete with conflict resolution and versioning.

## System Overview

SymGraph bridges the gap between individual Ghidra projects and a shared knowledge base. It uses a REST API to communicate with a central service, handling complex data structures like function signatures, variables, types, and the semantic relationships stored in the [Graph-RAG Knowledge System](#4).

### Key Capabilities
*   **Symbol Sharing**: Synchronize function names, variable names, data types, and comments [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:137-146]().
*   **Graph Synchronization**: Export and import entire semantic graph structures, including nodes, edges, and community assignments [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:147-155]().
*   **Binary Fingerprinting**: Uses SHA256 and GNU BuildID to ensure metadata is applied to the correct binary [src/main/java/ghidrassist/core/SymGraphController.java:96-100]().
*   **Conflict Resolution**: A 4-phase pull pipeline that identifies differences between local and remote analysis, allowing users to select specific changes to apply [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:178-185]().

### High-Level Architecture

The following diagram illustrates the interaction between the Ghidra environment and the SymGraph cloud service.

**SymGraph Communication Flow**
```mermaid
graph TD
    subgraph "Ghidra Client"
        A["SymGraphTab (UI)"] -- "User Actions" --> B["SymGraphController"]
        B -- "Async Tasks" --> C["SymGraphPullWorker"]
        B -- "Async Tasks" --> D["SymGraphApplyWorker"]
        C -- "Conflict Detection" --> A
    end

    subgraph "Cloud Service"
        E["SymGraphService (REST Client)"] -- "HTTP/JSON" --> F["SymGraph API"]
        F -- "Persistence" --> G[("Remote Database")]
    end

    B -- "API Calls" --> E
    C -- "Fetch Data" --> E
    D -- "Apply Changes" --> H["Ghidra Program DB"]
```
**Sources:** [src/main/java/ghidrassist/core/SymGraphController.java:41-60](), [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-43](), [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:24-30]()

---

## Component Breakdown

### 1. SymGraph Controller & Service
The `SymGraphController` acts as the primary orchestrator for the collaboration subsystem. It manages the state of push/pull operations and interfaces with the `SymGraphService`, which handles the low-level REST communication.

*   **Push Pipeline**: Validates binary identity, creates a new `BinaryRevision`, and transmits chunked symbols and graph data [src/main/java/ghidrassist/core/SymGraphController.java:52-60]().
*   **Service Layer**: Implements exponential backoff for rate limiting, TLS bypass for internal deployments, and URI normalization [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:38-40, 72-79]().

For details, see **[SymGraph Controller & Service](#7.1)**.

### 2. Data Models & Workers
The system relies on a set of robust data models defined in `SymGraphModels` to represent the complex state of a binary's analysis.

*   **Data Models**: Includes `Symbol`, `GraphExport`, `ConflictEntry`, and `BinaryRevision` [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:111, 137, 260]().
*   **Pull Worker**: A background task that fetches remote data in four phases: Symbols, Graph Data, Documents, and Conflict Building [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:111-185]().
*   **Apply Worker**: Responsible for the transactional application of selected changes to the Ghidra database [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:22]().

For details, see **[SymGraph Data Models, UI & Workers](#7.2)**.

---

## Data Transformation Mapping

This diagram maps the natural language concepts of "Sharing Analysis" to the specific code entities that handle the data transformation.

**Collaboration Data Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Share my function names'"]
        NL2["'Update from team'"]
        NL3["'Resolve conflicts'"]
    end

    subgraph "Code Entity Space"
        CE1["SymGraphModels.Symbol"]
        CE2["SymGraphPullWorker"]
        CE3["SymGraphModels.ConflictEntry"]
        CE4["SymGraphService.pushSymbols()"]
    end

    NL1 --> CE4
    CE4 --> CE1
    NL2 --> CE2
    CE2 --> CE3
    NL3 --> CE3
```
**Sources:** [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:137-146](), [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:178-185](), [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:310-315]()

## UI Integration

The `SymGraphTab` provides a unified interface for managing the collaboration lifecycle. It features an overview panel for binary status, a "Fetch" tab for pulling updates with a detailed conflict table, and a "Push" tab for publishing local analysis [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:56-127]().

| UI Component | Code Reference | Purpose |
| :--- | :--- | :--- |
| **Conflict Table** | `conflictTable` | Displays differences between local and remote symbols [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:81]() |
| **Push Config** | `PushScope` | Toggle between full binary or current function scope [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:34-36]() |
| **Merge Policy** | `graphMergePolicy` | Defines how to handle graph node collisions (upsert, replace, etc.) [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:140]() |

**Sources:** [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:24-143](), [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:10-50]()

---

# Page: SymGraph Controller & Service

# SymGraph Controller & Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/SymGraphController.java](src/main/java/ghidrassist/core/SymGraphController.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java](src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java)
- [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java](src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java)
- [src/main/java/ghidrassist/graphrag/nodes/NodeType.java](src/main/java/ghidrassist/graphrag/nodes/NodeType.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java](src/main/java/ghidrassist/services/symgraph/SymGraphService.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)
- [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java](src/main/java/ghidrassist/workers/SymGraphApplyWorker.java)

</details>



The SymGraph system provides a cloud-synchronization layer for GhidrAssist, enabling collaborative reverse engineering through the sharing of symbols, binary analysis metadata, and knowledge graph structures. The architecture consists of a central orchestrator (`SymGraphController`) and a REST-based communication layer (`SymGraphService`).

## SymGraphController

`SymGraphController` is the central orchestrator for all symbol sharing and graph synchronization operations [src/main/java/ghidrassist/core/SymGraphController.java:41-41](). It manages the state of push/pull pipelines, coordinates background workers, and interacts with the `SymGraphTab` UI.

### Push Pipeline
The push pipeline follows a structured sequence to ensure data integrity and binary consistency:
1.  **Binary Verification**: Computes the program SHA256 and checks if the binary exists on the server [src/main/java/ghidrassist/core/SymGraphController.java:96-113]().
2.  **Revision Creation**: Creates a new `BinaryRevision` to track the current state [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:214-214]().
3.  **Metadata Patching**: Updates program metadata and visibility settings.
4.  **Chunked Transmission**: Symbols and graph nodes are transmitted in batches of 500 to the `SymGraphService` to avoid request timeouts [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:35-35]().
5.  **Graph Import**: Finalizes the push by committing the `GraphExport` data [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:132-132]().

### Pull Pipeline
The pull pipeline is implemented as a multi-stage background process:
1.  **SymGraphPullWorker**: Fetches symbols, documents, and graph data from the remote repository [src/main/java/ghidrassist/core/SymGraphController.java:23-23]().
2.  **Conflict Resolution**: Compares remote symbols against local Ghidra listing to identify discrepancies [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:74-74]().
3.  **SymGraphApplyWorker**: Applies selected changes to the Ghidra database within a program transaction [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:111-112]().

**Sources**: [src/main/java/ghidrassist/core/SymGraphController.java:41-74](), [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:35-35](), [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:37-112]()

## SymGraphService

`SymGraphService` manages the low-level REST API interactions using `OkHttpClient` [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-43](). It handles authentication, network resilience, and data serialization.

### Network Resilience & Security
-   **Exponential Backoff**: Implements retries for `429 Rate Limit` responses, starting at 1 second and scaling to 30 seconds [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:38-40]().
-   **TLS Bypass**: For internal/private deployments (e.g., `10.x.x.x` or `192.168.x.x`), the service can be configured to bypass certificate validation via `GhidrAssist.SymGraphDisableTls` [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:73-79]().
-   **Chunking**: Large datasets are automatically split into manageable chunks for transmission [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:35-35]().

### API Operations
The service provides methods for:
-   `queryBinary(sha256)`: Checks for existing analysis [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:169-183]().
-   `pushSymbols(revisionId, symbols)`: Uploads symbol metadata [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:20-20]().
-   `pullGraph(revisionId)`: Downloads knowledge graph exports [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:132-132]().

**Sources**: [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-108](), [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:20-214]()

## Binary Fingerprinting

SymGraph uses the SHA256 hash of the binary's file bytes as the primary identifier [src/main/java/ghidrassist/core/SymGraphController.java:96-96](). 

### Symbol Filtering
To ensure only meaningful data is shared, `SymGraphUtils` provides logic to distinguish between user-defined symbols and auto-generated ones.
-   **Default Name Detection**: Uses regex patterns to identify default names from Ghidra (`FUN_*`, `DAT_*`), Binary Ninja (`sub_*`), IDA Pro, and radare2 [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:25-39]().
-   **Namespace Handling**: Correctly qualifies names (e.g., `Namespace::Function`) while ignoring Ghidra internal namespaces like `<EXTERNAL>` [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:87-114]().

**Sources**: [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:15-67](), [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:87-132]()

## Data Flow Diagrams

### SymGraph Operation Pipeline
The following diagram illustrates the flow from the UI through the controller to the background workers and service layer.

Title: SymGraph Controller Pipeline
```mermaid
graph TD
    subgraph "UI Space"
        Tab["SymGraphTab"]
    end

    subgraph "Controller Space"
        Ctrl["SymGraphController"]
        Exec["WorkerExecutor"]
    end

    subgraph "Worker Space"
        PullW["SymGraphPullWorker"]
        ApplyW["SymGraphApplyWorker"]
    end

    subgraph "Service Space"
        Svc["SymGraphService"]
        DB["AnalysisDB"]
    end

    Tab -- "handleQuery()" --> Ctrl
    Ctrl -- "queryBinary()" --> Svc
    Tab -- "handlePull()" --> Ctrl
    Ctrl -- "executeSimple()" --> Exec
    Exec -- "spawn" --> PullW
    PullW -- "fetchSymbols()" --> Svc
    PullW -- "buildConflictEntries()" --> Ctrl
    Tab -- "handleApply()" --> Ctrl
    Ctrl -- "execute()" --> Exec
    Exec -- "spawn" --> ApplyW
    ApplyW -- "applySymbol()" --> DB
```
**Sources**: [src/main/java/ghidrassist/core/SymGraphController.java:41-90](), [src/main/java/ghidrassist/core/WorkerExecutor.java:148-212](), [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:105-164]()

### Knowledge Node Synchronization
This diagram bridges the semantic graph nodes in the code to the transmission format used by the service.

Title: Knowledge Node Sync Mapping
```mermaid
graph LR
    subgraph "Code Entity Space"
        KN["KnowledgeNode"]
        NT["NodeType"]
        BKG["BinaryKnowledgeGraph"]
    end

    subgraph "Data Model Space"
        GE["GraphExport"]
        RS["Symbol"]
    end

    subgraph "Network Space"
        API["SymGraph API /api/v1/graph"]
    end

    BKG -- "fetchNodeFromDB()" --> KN
    KN -- "getType()" --> NT
    KN -- "serialize" --> GE
    GE -- "JSON Chunk" --> API
    RS -- "JSON Chunk" --> API
```
**Sources**: [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java:24-116](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:119-131](), [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:132-150]()

## Implementation Details

### Merge Policies
When applying graph data via `SymGraphApplyWorker`, three policies are supported:
| Policy | Behavior |
| :--- | :--- |
| `upsert` | Updates existing nodes and inserts new ones. |
| `prefer_local` | Only inserts nodes that do not exist locally. |
| `replace` | Overwrites local analysis with remote data. |

**Sources**: [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:79-82]()

### Chunked Transmission Implementation
Chunking is handled in the `SymGraphService` to prevent `RequestBody` size limits.
```java
// Logic simplified from SymGraphService.java
private static final int CHUNK_SIZE = 500; 
// Loops through nodes/symbols and sends in batches
```
**Sources**: [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:35-35]()

---

# Page: SymGraph Data Models, UI & Workers

# SymGraph Data Models, UI & Workers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java](src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java)
- [src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java](src/main/java/ghidrassist/graphrag/nodes/KnowledgeNode.java)
- [src/main/java/ghidrassist/graphrag/nodes/NodeType.java](src/main/java/ghidrassist/graphrag/nodes/NodeType.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java](src/main/java/ghidrassist/services/symgraph/SymGraphModels.java)
- [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java](src/main/java/ghidrassist/ui/tabs/SymGraphTab.java)
- [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java](src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java)
- [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java](src/main/java/ghidrassist/workers/SymGraphApplyWorker.java)
- [src/main/java/ghidrassist/workers/SymGraphPullWorker.java](src/main/java/ghidrassist/workers/SymGraphPullWorker.java)

</details>



The SymGraph system facilitates collaborative reverse engineering by synchronizing symbols, metadata, and graph-based semantic analysis between Ghidra clients and a central repository. This page details the data structures, the user interface components of the `SymGraphTab`, and the background worker pipelines that handle data synchronization and application.

## SymGraph Data Models

The SymGraph subsystem relies on a set of POJOs (Plain Old Java Objects) defined in `SymGraphModels` to represent the entities exchanged via the REST API.

### Core Entities
| Class | Description | Key Fields |
|:---|:---|:---|
| `Symbol` | Represents a unit of analysis (Function, Variable, Comment, etc.). | `address`, `symbolType`, `name`, `confidence`, `provenance`, `content` |
| `GraphExport` | A container for transferring a subgraph or full knowledge graph. | `nodes`, `edges`, `binaryId`, `version` |
| `ConflictEntry` | Represents a comparison between a local Ghidra symbol and a remote SymGraph symbol. | `address`, `localSymbol`, `remoteSymbol`, `action` (`NEW`, `CONFLICT`, `SAME`) |
| `BinaryRevision` | Metadata for a specific version of a binary's analysis in the repository. | `version`, `createdAt`, `ownerUsername`, `latest` |
| `DocumentSummary` | Metadata for associated documentation or LLM-generated reports. | `id`, `title`, `author`, `createdAt` |

### Enums and Constants
*   **`ConflictAction`**: Categorizes the state of a symbol during a pull operation: `NEW` (remote only), `CONFLICT` (different values), or `SAME` (identical) [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:15-29]().
*   **`PushScope`**: Defines the extent of a push operation: `FULL_BINARY` or `CURRENT_FUNCTION` [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:34-47]().

**Sources:** [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:10-185]().

---

## SymGraphTab UI

The `SymGraphTab` is the primary interface for managing synchronization. It is organized into three functional areas: Overview, Fetch (Pull), and Push.

### UI Components and Management
*   **Conflict Table**: A `JTable` using `ConflictEntry` data to display differences between local and remote states. It allows users to selectively apply changes [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:81-82]().
*   **Filter Checkboxes**: Users can filter the conflict table by status (e.g., `filterConflictsCheck`, `filterNewCheck`) to manage large symbol sets [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:78-80]().
*   **Push Configuration**: Radio buttons (`fullBinaryRadio`, `currentFunctionRadio`) and checkboxes for specific metadata types (Functions, Variables, Types, Comments, Graph) [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:98-105]().
*   **Merge Policy Selector**: A dropdown to define how graph data is integrated: `upsert` (default), `prefer_local`, or `replace` [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:27-29]().

### UI State to Code Mapping
The following diagram maps UI conceptual actions to the underlying code entities.

**SymGraph UI Interaction Flow**
```mermaid
graph TD
    subgraph "UI Space (SymGraphTab)"
        [UI_Pull_Button] --> [UI_Conflict_Table]
        [UI_Push_Button] --> [UI_Preview_Panel]
        [UI_Merge_Policy] --> [Policy_Selection]
    end

    subgraph "Code Entity Space"
        [UI_Pull_Button] -- "triggers" --> [SymGraphPullWorker]
        [UI_Conflict_Table] -- "renders" --> [ConflictEntry]
        [UI_Push_Button] -- "executes" --> [SymGraphController_push]
        [Policy_Selection] -- "passed to" --> [SymGraphApplyWorker]
    end

    [SymGraphPullWorker] -- "produces" --> [ConflictEntry]
    [SymGraphApplyWorker] -- "updates" --> [Program_DB]
```
**Sources:** [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java:24-151](), [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:18-71]().

---

## SymGraphPullWorker: The 4-Phase Pipeline

The `SymGraphPullWorker` is a `SwingWorker` that fetches data from the remote repository without blocking the Ghidra UI. It operates in four distinct phases.

| Phase | Description | Progress Range |
|:---|:---|:---|
| **1. Fetch Symbols** | Iterates through requested `symbolTypes` and calls `symGraphService.getSymbols()` for each [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:111-134](). | 0% - 60% |
| **2. Fetch Graph** | If `includeGraph` is true, retrieves the knowledge graph via `symGraphService.exportGraph()` [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:147-155](). | 60% - 70% |
| **3. Fetch Documents** | Retrieves associated documentation summaries [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:163-170](). | 70% - 85% |
| **4. Build Conflicts** | Compares remote symbols against the local `Program` listing to identify new or conflicting entries [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:178-185](). | 85% - 100% |

**Sources:** [src/main/java/ghidrassist/workers/SymGraphPullWorker.java:107-185]().

---

## SymGraphApplyWorker: Database Integration

The `SymGraphApplyWorker` takes the resolved `ConflictEntry` list and `GraphExport` data and applies them to the Ghidra Program database and the local `AnalysisDB`.

### Execution Logic
1.  **Transaction Management**: Opens a Ghidra program transaction named "Apply SymGraph Symbols" [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:111]().
2.  **Graph Merging**: Updates the local `BinaryKnowledgeGraph` via `mergeGraphData()`. It respects the chosen `mergePolicy` (e.g., `REPLACE` deletes existing nodes before inserting) [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:114-120]().
3.  **Symbol Application**: Iterates through `ConflictEntry` objects. The `applySymbol()` method dispatches to specific logic based on the symbol type (Function names, Parameter names, Comments, or Data Types) [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:128-143]().

### Data Flow: Remote to Local DB
The diagram below illustrates how data moves from the SymGraph model space into the Ghidra and AnalysisDB storage.

**Data Application Flow**
```mermaid
graph LR
    subgraph "SymGraph Space"
        [remote_Symbol]
        [remote_GraphNode]
    end

    subgraph "Application Logic (SymGraphApplyWorker)"
        [applySymbol_func]
        [mergeGraphData_func]
    end

    subgraph "Ghidra / Local Storage"
        [Ghidra_Listing]
        [AnalysisDB_graph_nodes]
    end

    [remote_Symbol] --> [applySymbol_func]
    [remote_GraphNode] --> [mergeGraphData_func]
    [applySymbol_func] -- "updates" --> [Ghidra_Listing]
    [mergeGraphData_func] -- "SQL INSERT/UPDATE" --> [AnalysisDB_graph_nodes]
```

### Key Functions
*   **`applySymbol(ConflictEntry)`**: The core dispatcher for modifying Ghidra's `Listing` [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:172-185]().
*   **`mergeGraphData()`**: Handles the persistence of `KnowledgeNode` objects into the SQLite `graph_nodes` table [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:117]().
*   **`SwingWorkerTaskMonitor`**: A bridge class that allows Ghidra's standard `TaskMonitor` to report progress through the `SwingWorker`'s `publish/process` mechanism [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-36]().

**Sources:** [src/main/java/ghidrassist/workers/SymGraphApplyWorker.java:37-185](), [src/main/java/ghidrassist/graphrag/BinaryKnowledgeGraph.java:30-100](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-36]().

---

# Page: Data Persistence Layer

# Data Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/core/RAGDocumentInfo.java](src/main/java/ghidrassist/core/RAGDocumentInfo.java)
- [src/main/java/ghidrassist/core/RAGEngine.java](src/main/java/ghidrassist/core/RAGEngine.java)
- [src/main/java/ghidrassist/core/SearchResult.java](src/main/java/ghidrassist/core/SearchResult.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/services/RAGManagementService.java](src/main/java/ghidrassist/services/RAGManagementService.java)
- [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java](src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java)

</details>



The Data Persistence Layer in GhidrAssist provides a robust storage architecture for program analysis, chat history, Graph-RAG metadata, and external document indexing. It manages two primary SQLite databases and a Lucene-based search index, coordinated by a versioned migration framework to ensure schema stability across updates.

### Storage Architecture Overview

GhidrAssist separates data into three distinct storage systems based on the nature of the data and the required access patterns:

1.  **AnalysisDB (SQLite):** The primary repository for program-specific metadata, including the Binary Knowledge Graph, function summaries, security analysis, and chat history.
2.  **RLHFDatabase (SQLite):** A specialized database for Reinforcement Learning from Human Feedback (RLHF), storing user ratings and feedback on LLM-generated content.
3.  **Lucene RAG Index:** A filesystem-based index for external documentation (PDFs, text files, etc.), supporting hybrid keyword and semantic search.

#### System Persistence Mapping

The following diagram illustrates how GhidrAssist maps logical code entities to physical storage structures.

**Entity to Storage Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Ghidra)"
        A["Program / Binary"]
        B["Function (Address)"]
        C["Decompiled Code"]
    end

    subgraph "Persistence Layer (AnalysisDB)"
        D[("graph_nodes")]
        E[("graph_edges")]
        F[("GHAnalysis")]
        G[("node_fts")]
    end

    subgraph "Search Space (Lucene)"
        H[("RAGEngine Index")]
    end

    A -- "binary_id" --> D
    B -- "address" --> D
    C -- "decompiled_code" --> D
    D -- "FTS5 Virtual Table" --> G
    A -- "program_hash" --> F
    
    I["External Docs"] -- "ingestDocuments" --> H
```
**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:61-125](), [src/main/java/ghidrassist/core/RAGEngine.java:139-170]()

---

### AnalysisDB & RLHFDatabase

The `AnalysisDB` class is the central manager for the SQLite connection. It handles the lifecycle of the database file, which defaults to `ghidrassist_analysis.db` [src/main/java/ghidrassist/AnalysisDB.java:27](). 

*   **AnalysisDB:** Contains tables for `graph_nodes`, `graph_edges`, and `graph_communities` to support Graph-RAG operations [src/main/java/ghidrassist/AnalysisDB.java:62-117](). It also stores chat sessions and messages for persistence across Ghidra restarts.
*   **RLHFDatabase:** Separated to track user feedback (thumbs up/down) on specific LLM responses, allowing for future fine-tuning or prompt optimization.

For detailed schema definitions and table operations, see **[AnalysisDB Schema & Operations](#8.1)**.

**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:25-59]()

---

### Schema Migration Framework

GhidrAssist uses a structured migration framework to evolve the database schema without data loss. The `SchemaMigrationRunner` orchestrates this process by detecting the current version via `PRAGMA user_version` and applying a sequence of `SchemaMigration` implementations [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:18-51]().

**Migration Workflow**
```mermaid
sequenceDiagram
    participant DB as AnalysisDB
    participant SMR as SchemaMigrationRunner
    participant SVD as SchemaVersionDetector
    participant SM as SchemaMigration (V1-V13)

    DB->>SMR: runMigrations()
    SMR->>SVD: detectVersion()
    SVD-->>SMR: currentVersion (e.g., V9)
    SMR->>SM: migrate(connection) for V10+
    Note over SM: ALTER TABLE graph_nodes...
    SM-->>SMR: success
    SMR->>SVD: setUserVersion(10)
    SMR-->>DB: migrations complete
```
**Sources:** [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:59-80](), [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:45-54]()

Key features of the migration framework include:
*   **Fingerprinting:** If `user_version` is missing, the `SchemaVersionDetector` identifies the version by checking for the existence of specific columns (e.g., `network_apis` or `user_edited`) [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:91-126]().
*   **Recovery Strategy:** Failed migrations trigger a "backup-and-recreate" strategy where affected tables are renamed with a `_bak` suffix before attempting a fresh schema application [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:127-154]().

For the complete history of schema changes (V1–V13), see **[Schema Migration Framework](#8.2)**.

---

### Lucene RAG Index

The `RAGEngine` manages a separate persistence layer for non-code documentation using Apache Lucene. Unlike the SQLite-based Graph-RAG, this system focuses on unstructured text ingestion and retrieval.

| Component | Responsibility |
| :--- | :--- |
| **IndexWriter** | Handles document ingestion and `FSDirectory` management [src/main/java/ghidrassist/core/RAGEngine.java:61-66](). |
| **Embedding Cache** | Stores `double[]` vectors in a Guava cache to accelerate semantic search [src/main/java/ghidrassist/core/RAGEngine.java:35-38](). |
| **Hybrid Search** | Combines BM25 (keyword) and Vector (semantic) scores for retrieval [src/main/java/ghidrassist/services/RAGManagementService.java:91-93](). |

Documents are processed into chunks, and their embeddings are serialized into `StoredField` entries within the Lucene index to ensure persistence across sessions [src/main/java/ghidrassist/core/RAGEngine.java:161-172]().

For details on the search pipeline and document management, see **[Chat Persistence & Transcript System](#8.3)**.

**Sources:** [src/main/java/ghidrassist/core/RAGEngine.java:28-46](), [src/main/java/ghidrassist/services/RAGManagementService.java:17-30]()

---

# Page: AnalysisDB Schema & Operations

# AnalysisDB Schema & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/GAUtils.java](src/main/java/ghidrassist/GAUtils.java)
- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)

</details>



The `AnalysisDB` class serves as the central persistence layer for GhidrAssist, managing a JDBC-connected SQLite database that stores binary analysis metadata, chat histories, Graph-RAG structures, and user feedback. It implements a versioned schema migration system to ensure data integrity across plugin updates and maintains a specialized Full-Text Search (FTS5) index for semantic discovery.

## Database Initialization & Connection

The database connection is established via JDBC using the SQLite driver. The file path is configurable via Ghidra preferences, defaulting to `ghidrassist_analysis.db` [src/main/java/ghidrassist/AnalysisDB.java:25-37]().

### Connection Lifecycle
1.  **Preference Check**: Retrieves the path from `GhidrAssist.AnalysisDBPath` [src/main/java/ghidrassist/AnalysisDB.java:35-36]().
2.  **Driver Initialization**: Opens the connection via `DriverManager.getConnection("jdbc:sqlite:" + dbPath)` [src/main/java/ghidrassist/AnalysisDB.java:42-42]().
3.  **Migration Execution**: Triggers the `SchemaMigrationRunner` to apply versioned updates [src/main/java/ghidrassist/AnalysisDB.java:51-52]().
4.  **Integrity Validation**: Performs legacy checks for chat tables and ensures Graph-RAG schema consistency [src/main/java/ghidrassist/AnalysisDB.java:54-59]().

## Schema Migration Framework

GhidrAssist uses a structured migration system to evolve the database schema without data loss. The `SchemaMigrationRunner` orchestrates this process by detecting the current version and applying sequential `SchemaMigration` implementations [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:18-29]().

### Version Detection & Recovery
The `SchemaVersionDetector` identifies the database state using two methods:
1.  **PRAGMA user_version**: The primary method for version tracking [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:46-50]().
2.  **Fingerprinting**: For legacy databases, it checks for the existence of specific tables (e.g., `GHAnalysis`) or columns (e.g., `network_apis`) to infer the version [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:91-126]().

If a migration fails, the system attempts a **Recovery Strategy**: it backs up the affected tables by renaming them with a `_bak` suffix and recreates the canonical schema [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:127-180]().

### Core Tables & Entities

| Table Name | Purpose | Key Columns |
| :--- | :--- | :--- |
| `graph_nodes` | Stores binary entities (functions, data). | `id`, `address`, `binary_id`, `llm_summary`, `security_flags`, `category` |
| `graph_edges` | Defines relationships (calls, data flow). | `source_id`, `target_id`, `type`, `weight` |
| `graph_communities` | Hierarchical clusters of nodes. | `level`, `binary_id`, `parent_community_id`, `summary` |
| `GHChatMessages` | Persisted chat interactions. | `session_id`, `role`, `content`, `timestamp` |
| `llm_renames` | Tracks symbol changes suggested by LLM. | `address`, `old_name`, `new_name`, `confidence` |
| `GHLineExplanations` | Cache for specific assembly line insights. | `address`, `explanation`, `context_hash` |

**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:62-124](), [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:18-30]().

## Graph-RAG Operations

The Graph-RAG subsystem relies on a tightly synchronized set of tables and a virtual FTS5 table for semantic search.

### FTS5 Management and Repair
The `node_fts` virtual table enables full-text indexing of function signatures and LLM-generated summaries [src/main/java/ghidrassist/AnalysisDB.java:118-124]().
*   **Sync Checks**: The system compares the count of `graph_nodes` with summaries against the `node_fts` count. If the FTS index is less than 80% populated relative to the nodes, a rebuild is triggered [src/main/java/ghidrassist/AnalysisDB.java:170-189]().
*   **Rebuild Pattern**: Uses the SQLite rebuild command: `INSERT INTO node_fts(node_fts) VALUES('rebuild')` [src/main/java/ghidrassist/AnalysisDB.java:191-191]().

### Data Flow: Analysis to Persistence
The following diagram illustrates how code entities from Ghidra are transformed into persistent database records.

**Code Entity to Database Mapping**
```mermaid
graph TD
    subgraph "Ghidra Code Space"
        A["ghidra.program.model.listing.Function"]
        B["ghidra.program.model.address.Address"]
    end

    subgraph "AnalysisDB Persistence"
        N["graph_nodes (Table)"]
        F["node_fts (Virtual Table)"]
        R["llm_renames (Table)"]
    end

    A -->|"StructureExtractor"| N
    A -->|"SemanticExtractor (LLM)"| N
    N -->|"Trigger/Manual Sync"| F
    B -->|"ActionExecutor"| R
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:62-124](), [src/main/java/ghidrassist/db/migration/V7_LlmRenames.java:23-28]().

## Chat & Interaction Persistence

Chat data is partitioned into sessions and messages, managed by the `ChatSessionManager` and `MessageRepository`.

### Upsert Patterns
GhidrAssist frequently uses "upsert" (Update or Insert) patterns to maintain state without duplicating records.
*   **Analysis State**: `GHAnalysis` records are updated based on the program hash to ensure only the latest analysis metadata exists per binary.
*   **Context Storage**: `GHContext` stores the current LLM context window state, allowing sessions to resume across Ghidra restarts.

### Interaction Logic
```mermaid
graph LR
    subgraph "UI Components"
        QT["QueryTab"]
        ET["ExplainTab"]
    end

    subgraph "Logic Layer"
        TC["TabController"]
        QS["QueryService"]
    end

    subgraph "Data Layer (AnalysisDB)"
        CS["GHChatSessions"]
        CM["GHChatMessages"]
    end

    QT -->|"handleQuerySubmit"| TC
    TC -->|"addAssistantResponse"| QS
    QS -->|"INSERT/UPDATE"| CS
    QS -->|"INSERT"| CM
```
**Sources:** [src/main/java/ghidrassist/core/StreamingResponseManager.java:168-181](), [src/main/java/ghidrassist/AnalysisDB.java:55-55]().

## RLHF & Feedback Database

Separate from the primary analysis data, the `RLHFDatabase` (Reinforcement Learning from Human Feedback) manages the `feedback` table. This is used to store user "thumbs-up/down" ratings on LLM responses, which are later injected into the prompt context to improve model performance.

*   **Feedback Storage**: Captured via `FeedbackService` [src/main/java/ghidrassist/core/StreamingResponseManager.java:169-169]().
*   **Cache Pattern**: The system caches the `lastPrompt` and `finalResponse` to associate feedback with the exact interaction that generated it.

## Graph Cache
To improve performance during graph traversal and community detection, `AnalysisDB` maintains a `graphCache` [src/main/java/ghidrassist/AnalysisDB.java:32-32]().
*   **Key**: Program hash (String).
*   **Value**: `BinaryKnowledgeGraph` instance.
*   **Purpose**: Prevents redundant SQLite queries when navigating the call graph or applying hierarchical summaries in the Semantic Graph Tab.

**Sources:** [src/main/java/ghidrassist/AnalysisDB.java:25-59](), [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:59-80](), [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:45-54]().

---

# Page: Schema Migration Framework

# Schema Migration Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigration.java](src/main/java/ghidrassist/db/migration/SchemaMigration.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/db/migration/V11_TranscriptAndApprovalSchema.java](src/main/java/ghidrassist/db/migration/V11_TranscriptAndApprovalSchema.java)
- [src/main/java/ghidrassist/db/migration/V12_TranscriptMessageLinkage.java](src/main/java/ghidrassist/db/migration/V12_TranscriptMessageLinkage.java)
- [src/main/java/ghidrassist/db/migration/V13_TranscriptConversationDedup.java](src/main/java/ghidrassist/db/migration/V13_TranscriptConversationDedup.java)
- [src/main/java/ghidrassist/db/migration/V1_BaseSchema.java](src/main/java/ghidrassist/db/migration/V1_BaseSchema.java)
- [src/main/java/ghidrassist/db/migration/V2_GraphRAGCore.java](src/main/java/ghidrassist/db/migration/V2_GraphRAGCore.java)
- [src/main/java/ghidrassist/db/migration/V3_SecurityColumns.java](src/main/java/ghidrassist/db/migration/V3_SecurityColumns.java)
- [src/main/java/ghidrassist/db/migration/V4_UserEditedColumn.java](src/main/java/ghidrassist/db/migration/V4_UserEditedColumn.java)
- [src/main/java/ghidrassist/db/migration/V5_UniqueAddressIndex.java](src/main/java/ghidrassist/db/migration/V5_UniqueAddressIndex.java)
- [src/main/java/ghidrassist/db/migration/V6_LineExplanations.java](src/main/java/ghidrassist/db/migration/V6_LineExplanations.java)
- [src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java](src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java)

</details>



The Schema Migration Framework provides a versioned, transactional, and resilient system for evolving the `AnalysisDB` SQLite database. It ensures that as new features are added to GhidrAssist (such as Graph-RAG, Security Analysis, or Agentic Transcripts), the underlying database schema is updated safely without data loss, while maintaining compatibility with legacy databases through fingerprinting.

## Architecture Overview

The framework is orchestrated by the `SchemaMigrationRunner`, which utilizes `SchemaVersionDetector` to identify the current state and sequentially applies implementations of the `SchemaMigration` interface.

### Migration Orchestration Flow

The following diagram illustrates the relationship between the database initialization and the migration components.

**Database Migration Entity Relationship**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["AnalysisDB"] -- "instantiates" --> B["SchemaMigrationRunner"]
        B -- "uses" --> C["SchemaVersionDetector"]
        B -- "manages" --> D["SchemaMigration (Interface)"]
        D <|-- V1["V1_BaseSchema"]
        D <|-- V2["V2_GraphRAGCore"]
        D <|-- V13["V13_TranscriptConversationDedup"]
    end

    subgraph "Natural Language Space"
        S["SQLite Database"] -- "PRAGMA user_version" --> C
        S -- "Table Fingerprinting" --> C
        B -- "Transaction Wrapped Apply" --> S
    end

    A["AnalysisDB"] -- "calls runMigrations()" --> B
```
Sources: [src/main/java/ghidrassist/AnalysisDB.java:51-52](), [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:18-29]()

## Core Components

### SchemaMigrationRunner
The central orchestrator responsible for registering migrations and executing them in sequence [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:18-29]().
*   **Sequential Execution**: Migrations are sorted by version number using `Comparator.comparingInt(SchemaMigration::getVersion)` [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:50-51]().
*   **Transactional Integrity**: Each migration is wrapped in a manual transaction (`connection.setAutoCommit(false)`) [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:94-102]().
*   **Recovery Strategy**: If a migration fails, the runner attempts an `attemptRecovery` strategy. For Graph-RAG migrations (V2+), it backs up existing tables with a `_bak` suffix and recreates them from scratch to ensure a clean state [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:127-141]().

### SchemaVersionDetector
Determines the current database version using a two-tier approach [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:45-54]():
1.  **PRAGMA user_version**: Checks the built-in SQLite user version [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:62-70]().
2.  **Fingerprinting**: If `user_version` is 0 (legacy), it inspects the existence of specific tables (e.g., `GHAnalysis`, `graph_nodes`) and columns (e.g., `network_apis`, `category`) to infer the version [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:91-126]().

### SchemaMigration Interface
Defines the contract for every versioned update [src/main/java/ghidrassist/db/migration/SchemaMigration.java:10-32]():
*   `getVersion()`: Returns the target version number.
*   `getDescription()`: Provides a human-readable log entry.
*   `migrate(Connection connection)`: Executes the SQL DDL/DML statements.

Sources: [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:89-118](), [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java:15-36]()

## Versioned Migrations (V1–V13)

The framework currently supports 13 distinct migration steps.

| Version | Name | Description | Key Changes |
| :--- | :--- | :--- | :--- |
| **V1** | `BaseSchema` | Core Infrastructure | Creates `GHAnalysis`, `GHContext`, `GHChatHistory`, and `GHChatMessages` [src/main/java/ghidrassist/db/migration/V1_BaseSchema.java:25-76](). |
| **V2** | `GraphRAGCore` | Knowledge Graph | Creates `graph_nodes`, `graph_edges`, `graph_communities`, and `node_fts` (FTS5) [src/main/java/ghidrassist/db/migration/V2_GraphRAGCore.java:26-114](). |
| **V3** | `SecurityColumns` | Security Profiling | Adds `network_apis`, `file_io_apis`, `risk_level`, etc., to `graph_nodes` [src/main/java/ghidrassist/db/migration/V3_SecurityColumns.java:25-42](). |
| **V4** | `UserEditedColumn` | UI Protection | Adds `user_edited` to `graph_nodes` to prevent LLM overwrites of manual edits [src/main/java/ghidrassist/db/migration/V4_UserEditedColumn.java:25-34](). |
| **V5** | `UniqueAddressIndex` | Data Integrity | Adds unique index on `(binary_id, address)` and cleans up duplicates [src/main/java/ghidrassist/db/migration/V5_UniqueAddressIndex.java:29-43](). |
| **V6** | `LineExplanations` | Granular Analysis | Creates `GHLineExplanations` table for line-by-line LLM commentary. |
| **V7** | `LlmRenames` | Provenance | Creates `llm_renames` to track symbol changes suggested by the LLM. |
| **V8** | `DocumentChatMetadata` | RAG Context | Creates `GHDocumentChatMetadata` for managing external documentation. |
| **V9** | `FunctionCodeFields` | Search Optimization | Adds `signature`, `decompiled_code`, and `disassembly` to `graph_nodes`; rebuilds FTS5 [src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java:23-83](). |
| **V10** | `GraphNodeCategory` | Semantic Grouping | Adds `category` column to `graph_nodes` [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java:23-30](). |
| **V11** | `TranscriptAndApproval` | Agentic Logging | Creates `GHChatTranscriptEvents`, `GHChatArtifacts`, and `GHChatApprovalGrants` [src/main/java/ghidrassist/db/migration/V11_TranscriptAndApprovalSchema.java:23-77](). |
| **V12** | `TranscriptLinkage` | UI/DB Sync | Links transcript events to standard chat messages. |
| **V13** | `TranscriptDedup` | Storage Efficiency | Implements deduplication logic for conversation history. |

Sources: [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:34-47](), [src/main/java/ghidrassist/db/migration/V1_BaseSchema.java:12-23](), [src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java:10-21]()

## Data Flow: Schema Evolution

The migration process follows a strict linear path during `AnalysisDB` initialization.

**Migration Logic Flow**
```mermaid
sequenceDiagram
    participant DB as AnalysisDB
    participant R as SchemaMigrationRunner
    participant D as SchemaVersionDetector
    participant M as SchemaMigration (V_X)

    DB->>R: runMigrations()
    R->>D: detectVersion()
    D-->>R: returns currentVersion (e.g., 2)
    R->>R: getTargetVersion() (e.g., 13)
    
    loop for each Migration from currentVersion + 1 to Target
        R->>M: migrate(connection)
        alt Success
            M-->>R: OK
            R->>D: setUserVersion(X)
            R->>R: recordMigration(X)
            R->>DB: commit()
        else Failure
            R->>DB: rollback()
            R->>R: attemptRecovery()
            Note over R: Backup tables & retry
        end
    end
```

### FTS5 Synchronization
Specific migrations (like V2 and V9) handle the creation and synchronization of the `node_fts` virtual table. This includes the definition of triggers (`graph_nodes_ai`, `graph_nodes_ad`, `graph_nodes_au`) that keep the Full-Text Search index updated whenever the `graph_nodes` table is modified [src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java:63-78]().

Sources: [src/main/java/ghidrassist/AnalysisDB.java:51-59](), [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java:59-80](), [src/main/java/ghidrassist/db/migration/V9_FunctionCodeFields.java:53-82]()

---

# Page: Chat Persistence & Transcript System

# Chat Persistence & Transcript System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/agent/react/ReActProgressHandler.java](src/main/java/ghidrassist/agent/react/ReActProgressHandler.java)
- [src/main/java/ghidrassist/chat/ChangeType.java](src/main/java/ghidrassist/chat/ChangeType.java)
- [src/main/java/ghidrassist/chat/ChatChange.java](src/main/java/ghidrassist/chat/ChatChange.java)
- [src/main/java/ghidrassist/chat/ChatEditManager.java](src/main/java/ghidrassist/chat/ChatEditManager.java)
- [src/main/java/ghidrassist/chat/PersistedChatMessage.java](src/main/java/ghidrassist/chat/PersistedChatMessage.java)
- [src/main/java/ghidrassist/chat/message/MessageRepository.java](src/main/java/ghidrassist/chat/message/MessageRepository.java)
- [src/main/java/ghidrassist/chat/message/MessageStore.java](src/main/java/ghidrassist/chat/message/MessageStore.java)
- [src/main/java/ghidrassist/chat/message/ThreadSafeMessageStore.java](src/main/java/ghidrassist/chat/message/ThreadSafeMessageStore.java)
- [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java](src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java)
- [src/main/java/ghidrassist/chat/persistence/SqliteTransactionManager.java](src/main/java/ghidrassist/chat/persistence/SqliteTransactionManager.java)
- [src/main/java/ghidrassist/chat/persistence/TransactionManager.java](src/main/java/ghidrassist/chat/persistence/TransactionManager.java)
- [src/main/java/ghidrassist/chat/session/ChatSession.java](src/main/java/ghidrassist/chat/session/ChatSession.java)
- [src/main/java/ghidrassist/chat/session/ChatSessionRepository.java](src/main/java/ghidrassist/chat/session/ChatSessionRepository.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptArtifactStore.java](src/main/java/ghidrassist/chat/transcript/TranscriptArtifactStore.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptEvent.java](src/main/java/ghidrassist/chat/transcript/TranscriptEvent.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java](src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java](src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java)
- [src/main/java/ghidrassist/chat/transcript/TranscriptService.java](src/main/java/ghidrassist/chat/transcript/TranscriptService.java)
- [src/main/java/ghidrassist/chat/util/RoleNormalizer.java](src/main/java/ghidrassist/chat/util/RoleNormalizer.java)
- [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java](src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java)
- [src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java](src/main/java/ghidrassist/db/migration/V8_DocumentChatMetadata.java)
- [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java](src/main/java/ghidrassist/tools/approval/ToolApprovalService.java)
- [src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java](src/main/java/ghidrassist/tools/native_/DocumentToolProvider.java)

</details>



The Chat Persistence & Transcript System provides the durable storage layer for user conversations and the high-fidelity rendering pipeline for the "Query" and "Explain" tabs. It bridges the gap between raw LLM message objects and a structured, HTML-rendered timeline that supports tool execution tracking, agentic progress, and manual user edits.

## Persistence Stack Architecture

GhidrAssist employs a layered persistence architecture to ensure thread safety and data integrity across the SQLite `AnalysisDB`.

### Data Flow & Component Mapping

The following diagram maps the high-level persistence concepts to their concrete implementation classes.

**Persistence Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation"]
        B["Individual Message"]
        C["Database Transaction"]
        D["User Role"]
    end

    subgraph "Code Entity Space"
        A --- E["ChatSession"]
        B --- F["PersistedChatMessage"]
        C --- G["SqliteTransactionManager"]
        D --- H["RoleNormalizer"]
    end

    E --- I["ChatSessionRepository"]
    F --- J["MessageRepository"]
    I --- K["ChatHistoryDAO"]
    J --- K["ChatHistoryDAO"]
    K --- G
    
    Sources: [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java:19-20](), [src/main/java/ghidrassist/chat/persistence/SqliteTransactionManager.java:1-20]()
```

### Key Components

*   **ChatSessionManager & ChatSession**: Represents a unique conversation thread associated with a specific program hash [src/main/java/ghidrassist/chat/session/ChatSession.java:1-20]().
*   **MessageStore / ThreadSafeMessageStore**: Acts as the single source of truth for in-memory messages during an active session. It uses a `ReadWriteLock` to allow concurrent reads (for UI rendering) while blocking for writes (during LLM streaming) [src/main/java/ghidrassist/chat/message/ThreadSafeMessageStore.java:25-30]().
*   **ChatHistoryDAO**: The unified Data Access Object implementing both `MessageRepository` and `ChatSessionRepository`. It handles the raw SQL for `GHChatHistory` and `GHChatMessages` tables [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java:19-21]().
*   **RoleNormalizer**: Standardizes role strings (e.g., "human" -> "user", "bot" -> "assistant") across different LLM provider schemas [src/main/java/ghidrassist/chat/util/RoleNormalizer.java:1-15]().

Sources: [src/main/java/ghidrassist/chat/message/ThreadSafeMessageStore.java:25-30](), [src/main/java/ghidrassist/chat/persistence/ChatHistoryDAO.java:19-21](), [src/main/java/ghidrassist/chat/util/RoleNormalizer.java:1-15]()

---

## Transcript System

The Transcript System is an append-only event log used to render complex interactions (like Agentic ReAct loops) that simple message lists cannot represent.

### Transcript Rendering Pipeline

The `TranscriptService` converts discrete `TranscriptEvent` objects into a structured HTML timeline via the `TranscriptRenderer`.

**Transcript Event Flow**
```mermaid
sequenceDiagram
    participant TS as TranscriptService
    participant AS as TranscriptArtifactStore
    participant TR as TranscriptRenderer
    participant UI as QueryTab (HTML)

    TS->>TS: appendEvent(kind, content)
    TS->>AS: storeLargeArtifact(artifactId, data)
    TS->>TR: renderFragment(events)
    TR->>TR: applyThemeCSS()
    TR->>TR: detectToolGroups(correlationId)
    TR-->>UI: HTML Document
    
    Sources: [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:29-31](), [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:21-30]()
```

### Transcript Components

| Class | Responsibility |
| :--- | :--- |
| `TranscriptService` | Manages the `GHChatTranscriptEvents` table. Provides methods to backfill events from legacy messages and link messages to specific transcript entries [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:31-100](). |
| `TranscriptEventKind` | Enum defining event types: `USER_MESSAGE`, `TOOL_CALL_REQUESTED`, `APPROVAL_REQUESTED`, `TODO_UPDATED`, etc [src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java:6-20](). |
| `TranscriptRenderer` | Generates HTML/CSS for the UI. It groups related tool events (Request -> Approval -> Execution -> Result) into single expandable "cards" using a `correlationId` [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:48-55](). |
| `TranscriptArtifactStore` | Filesystem-backed storage for large tool outputs or document snapshots that are too large for the SQLite database [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:87-89](). |

Sources: [src/main/java/ghidrassist/chat/transcript/TranscriptService.java:31-100](), [src/main/java/ghidrassist/chat/transcript/TranscriptRenderer.java:48-55](), [src/main/java/ghidrassist/chat/transcript/TranscriptEventKind.java:6-20]()

---

## Chat Editing & Streaming

### ChatEditManager
The `ChatEditManager` enables users to modify conversation history. It generates Markdown with hidden HTML comments called "Chunk Markers" [src/main/java/ghidrassist/chat/ChatEditManager.java:20-22]().

1.  **Generation**: `generateEditableContent` wraps every `PersistedChatMessage` in `<!-- CHUNK:id -->` tags [src/main/java/ghidrassist/chat/ChatEditManager.java:41-43]().
2.  **Detection**: When the user saves, `parseEditedContent` compares the new text against the `originalChunks` map to identify `DELETED`, `MODIFIED`, or `ADDED` changes [src/main/java/ghidrassist/chat/ChatEditManager.java:80-134]().

### BlockBoundaryDetector
To provide a smooth streaming experience without UI flickering or "broken" markdown rendering (e.g., partial tables), the `BlockBoundaryDetector` identifies stable points in incoming text [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java:10-26]().

*   **Logic**: It scans for newlines and checks if the preceding block is "closed" (e.g., matching triple backticks for code fences or a blank line after a paragraph) [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java:37-70]().
*   **Stability**: Only content up to the `findLastStableBoundary` is sent to the heavy Markdown-to-HTML renderer [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java:26-32]().

Sources: [src/main/java/ghidrassist/chat/ChatEditManager.java:20-22](), [src/main/java/ghidrassist/chat/ChatEditManager.java:80-134](), [src/main/java/ghidrassist/core/streaming/BlockBoundaryDetector.java:10-70]()

---

## Tool Approval Persistence

The `ToolApprovalService` integrates with the transcript system to persist security decisions.

*   **Request**: When a tool is classified as `MUTATING` or `EXTERNAL`, the service calls `transcriptService.appendApprovalRequested` [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:67-68]().
*   **Decision**: User decisions (Allow Once, Allow Session, Deny) are stored via `appendApprovalDecision` [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:84-94]().
*   **Session Grants**: Grants with `SCOPE_SESSION` are cached in the `ToolApprovalService` memory map and checked before subsequent tool calls to minimize user interruption [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:49-53]().

Sources: [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:67-94]()

---

# Page: Background Workers & Utilities

# Background Workers & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)
- [src/main/java/ghidrassist/workers/AnalysisWorker.java](src/main/java/ghidrassist/workers/AnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java](src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java)

</details>



GhidrAssist relies on a robust infrastructure of background workers and shared utilities to maintain a responsive UI while performing heavy computational tasks like Graph-RAG indexing, semantic analysis, and LLM orchestration. This system abstracts the complexities of Ghidra's threading model and provides unified state management across different plugin components.

### System Overview

The background infrastructure is divided into two primary categories:
1.  **Worker Infrastructure**: A collection of `SwingWorker` implementations and execution managers that handle long-running analysis tasks.
2.  **Shared Utilities**: A set of managers and helper classes that coordinate UI state, streaming LLM responses, and Ghidra-specific code manipulations.

### Background Worker Architecture

GhidrAssist uses the `AnalysisWorker` base class to standardize background operations [src/main/java/ghidrassist/workers/AnalysisWorker.java:12-12](). This architecture ensures that heavy lifting—such as community detection or security analysis—does not block the Event Dispatch Thread (EDT), keeping the Ghidra UI responsive.

The `WorkerExecutor` serves as the central dispatcher, using a builder pattern to configure callbacks for progress, completion, and failure [src/main/java/ghidrassist/core/WorkerExecutor.java:16-16](). It bridges these background workers to the UI through the `ProgressUI` interface [src/main/java/ghidrassist/core/WorkerExecutor.java:22-22]().

#### Worker Interaction Flow

The following diagram illustrates how a UI controller initiates a background task and receives updates.

**Worker Execution Pattern**
```mermaid
graph TD
    subgraph "UI Space (EDT)"
        [Controller] -- "configures" --> [ExecutionConfig]
        [ExecutionConfig] -- "passed to" --> [WorkerExecutor]
        [WorkerExecutor] -- "starts" --> [AnalysisWorker]
        [AnalysisWorker] -- "publishProgress()" --> [ProgressUpdate]
        [ProgressUpdate] -- "process()" --> [ProgressUI_Update]
    end

    subgraph "Background Space"
        [AnalysisWorker] -- "doInBackground()" --> [Ghidra_Task]
        [Ghidra_Task] -- "updates" --> [SwingWorkerTaskMonitor]
    end

    [SwingWorkerTaskMonitor] -- "callbacks" --> [AnalysisWorker]
```
**Sources:** [src/main/java/ghidrassist/core/WorkerExecutor.java:148-212](), [src/main/java/ghidrassist/workers/AnalysisWorker.java:68-78](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-36]()

For a deep dive into specific worker implementations like `SemanticAnalysisWorker` or `SymGraphPullWorker`, see **[Worker Classes & Task Infrastructure](#9.1)**.

### Shared Utilities & State Management

The utility layer provides the "glue" that connects the various tabs and services. Key components include:

*   **OperationStateManager**: Tracks the lifecycle of LLM queries and agentic investigations. it prevents race conditions by managing `isQueryRunning` and `isCancelling` flags [src/main/java/ghidrassist/core/OperationStateManager.java:25-28]().
*   **StreamingResponseManager**: Orchestrates `StreamingMarkdownRenderer` instances to provide real-time UI updates as the LLM generates text [src/main/java/ghidrassist/core/StreamingResponseManager.java:23-23]().
*   **SymGraphUtils**: Provides cross-tool compatibility logic, such as `isDefaultName`, which uses regex patterns to distinguish between auto-generated symbols (e.g., `FUN_`, `sub_`, `DAT_`) and user-defined ones [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:25-67]().

#### UI State Coordination

The `OperationStateManager` is responsible for coordinating the "Stop" and "Submit" button states across the `ExplainTab`, `QueryTab`, and `ActionsTab` [src/main/java/ghidrassist/core/OperationStateManager.java:38-40]().

**State Management Logic**
```mermaid
graph LR
    [OperationStateManager] -- "manages" --> [currentLlmApi]
    [OperationStateManager] -- "manages" --> [currentOrchestrator]
    
    [OperationStateManager] -- "cancelCurrentOperation()" --> [StreamingResponseManager]
    [StreamingResponseManager] -- "cancelAllRenderers()" --> [UI_Tabs]
    
    [OperationStateManager] -- "setUIState()" --> [ExplainTab]
    [OperationStateManager] -- "setUIState()" --> [QueryTab]
    
    subgraph "Safety Mechanism"
        [OperationStateManager] -- "schedule()" --> [safetyScheduler]
        [safetyScheduler] -- "forceReset() after 5s" --> [OperationStateManager]
    end
```
**Sources:** [src/main/java/ghidrassist/core/OperationStateManager.java:122-157](), [src/main/java/ghidrassist/core/OperationStateManager.java:180-189](), [src/main/java/ghidrassist/core/StreamingResponseManager.java:68-72]()

For details on utility classes, decompiler helpers, and persistence services, see **[Shared Utilities & State Management](#9.2)**.

### Component Summary

| Class | Responsibility | Key Methods |
| :--- | :--- | :--- |
| `SwingWorkerTaskMonitor` | Bridges Ghidra's `TaskMonitor` to `SwingWorker` progress. | `checkCancelled()`, `setProgress()` |
| `WorkerExecutor` | Standardizes worker lifecycle and UI feedback. | `execute()`, `executeSimple()` |
| `OperationStateManager` | Global lock and cancellation manager for LLM tasks. | `cancelCurrentOperation()`, `setUIState()` |
| `StreamingResponseManager`| Manages markdown renderers for streaming chat. | `createConversationHandler()`, `cancelAllRenderers()` |
| `SymGraphUtils` | Logic for symbol filtering and name qualification. | `isDefaultName()`, `getQualifiedFunctionName()` |

**Sources:** [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-10](), [src/main/java/ghidrassist/core/WorkerExecutor.java:16-16](), [src/main/java/ghidrassist/core/OperationStateManager.java:22-22](), [src/main/java/ghidrassist/core/StreamingResponseManager.java:23-23](), [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:15-15]()

---

# Page: Worker Classes & Task Infrastructure

# Worker Classes & Task Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java](src/main/java/ghidrassist/graphrag/extraction/BackgroundIndexer.java)
- [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java](src/main/java/ghidrassist/graphrag/nodes/EdgeType.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)
- [src/main/java/ghidrassist/workers/AnalysisWorker.java](src/main/java/ghidrassist/workers/AnalysisWorker.java)
- [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java](src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/ReindexWorker.java](src/main/java/ghidrassist/workers/ReindexWorker.java)
- [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java](src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java)

</details>



The worker infrastructure in GhidrAssist provides a standardized way to execute long-running binary analysis and synchronization tasks without blocking the Ghidra UI thread. It leverages the Java `SwingWorker` pattern, enhanced with a custom callback system and a bridge to Ghidra's native `TaskMonitor` interface.

## Core Infrastructure

The infrastructure is built around a base abstraction that manages progress reporting, error handling, and cancellation state.

### AnalysisWorker Base Class
`AnalysisWorker<R>` is the abstract base class for all background tasks [src/main/java/ghidrassist/workers/AnalysisWorker.java:12-12](). It wraps `SwingWorker` and provides a robust callback mechanism for the UI to respond to different lifecycle stages of a background task.

| Callback | Description | Execution Thread |
| :--- | :--- | :--- |
| `setProgressCallback` | Receives `ProgressUpdate` objects containing percentage and status message [src/main/java/ghidrassist/workers/AnalysisWorker.java:25-27](). | Event Dispatch Thread (EDT) |
| `setCompletedCallback` | Executed when `doInBackground` returns successfully [src/main/java/ghidrassist/workers/AnalysisWorker.java:32-34](). | EDT |
| `setCancelledCallback` | Executed if `requestCancel()` was called [src/main/java/ghidrassist/workers/AnalysisWorker.java:38-40](). | EDT |
| `setFailedCallback` | Executed if an exception occurs during background execution [src/main/java/ghidrassist/workers/AnalysisWorker.java:46-48](). | EDT |

### WorkerExecutor & ProgressUI
The `WorkerExecutor` utility [src/main/java/ghidrassist/core/WorkerExecutor.java:16-16]() eliminates boilerplate when launching workers. It uses an `ExecutionConfig` builder to wire UI components to worker callbacks [src/main/java/ghidrassist/core/WorkerExecutor.java:58-58]().

UI components (like tabs) implement the `ProgressUI` interface [src/main/java/ghidrassist/core/WorkerExecutor.java:22-22](), allowing the executor to automatically manage progress bar visibility and button states (e.g., toggling between "Run" and "Stop").

**Sources:** [src/main/java/ghidrassist/workers/AnalysisWorker.java:1-102](), [src/main/java/ghidrassist/core/WorkerExecutor.java:1-212]()

---

## Task Monitor Bridge

Ghidra's internal analysis tools (like `StructureExtractor`) require a `ghidra.util.task.TaskMonitor`. To allow these tools to report progress back to the `AnalysisWorker` system, GhidrAssist uses the `SwingWorkerTaskMonitor`.

### SwingWorkerTaskMonitor
This class implements `TaskMonitor` [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:10-10]() and acts as a bridge:
1.  **Progress Updates:** Calls to `setProgress` or `setMessage` on the monitor are forwarded to a `ProgressCallback` [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:23-25](), which typically calls `publishProgress` on the parent worker.
2.  **Cancellation:** Calls to `isCancelled()` on the monitor check a `Supplier<Boolean>` provided by the `AnalysisWorker` [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:39-41]().

**Sources:** [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:1-161]()

---

## Specialized Worker Implementations

### Graph-RAG & Analysis Workers
These workers manage the population and analysis of the `BinaryKnowledgeGraph`.

*   **`ReindexWorker`**: Performs a non-destructive reindex of the binary structure [src/main/java/ghidrassist/workers/ReindexWorker.java:21-21](). It marks existing nodes as stale to preserve LLM-generated summaries while updating addresses and call edges [src/main/java/ghidrassist/workers/ReindexWorker.java:55-56]().
*   **`NetworkFlowAnalysisWorker`**: Executes `TaintAnalyzer` to trace data flow between network APIs [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java:13-13](). It generates `NETWORK_SEND` and `NETWORK_RECV` edges [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:103-109]().
*   **`CommunityDetectionWorker`**: (Referenced in 4.3) Runs clustering algorithms to group functions into logical modules.
*   **`SecurityAnalysisWorker`**: (Referenced in 4.3) Identifies potential vulnerability paths based on sink reachability.

### SymGraph Synchronization Workers
These workers handle cloud-based collaboration via the SymGraph service.

*   **`SymGraphPullWorker`**: Implements a 4-phase pipeline to fetch remote symbols, compare them against local Ghidra database state, and prepare conflict entries for user review.
*   **`SymGraphApplyWorker`**: Executes the actual application of selected symbols and graph nodes into the Ghidra `Program` database within a transaction.

**Sources:** [src/main/java/ghidrassist/workers/ReindexWorker.java:1-94](), [src/main/java/ghidrassist/workers/NetworkFlowAnalysisWorker.java:1-97](), [src/main/java/ghidrassist/graphrag/nodes/EdgeType.java:1-199]()

---

## Data Flow & Lifecycle

### Worker Execution Flow
The following diagram illustrates the lifecycle of a background task from the UI trigger to completion.

**Title: Background Task Execution Lifecycle**
```mermaid
sequenceDiagram
    participant UI as "ProgressUI (e.g., ExplainTab)"
    participant WE as "WorkerExecutor"
    participant AW as "AnalysisWorker (e.g., ReindexWorker)"
    participant STM as "SwingWorkerTaskMonitor"
    participant SE as "StructureExtractor"

    UI->>WE: execute(ExecutionConfig)
    WE->>AW: setProgressCallback()
    WE->>AW: setCompletedCallback()
    WE->>AW: execute()
    AW->>UI: setRunning(true)
    
    Note over AW: doInBackground() starts
    
    AW->>STM: new SwingWorkerTaskMonitor(callback, cancelSupplier)
    AW->>SE: indexStructureSync(program, STM)
    
    loop Extraction
        SE->>STM: setProgress(val)
        STM->>AW: onProgress()
        AW->>WE: publishProgress()
        WE->>UI: showProgress(percentage, msg)
    end
    
    AW-->>WE: return Result
    WE->>UI: hideProgress()
    WE->>UI: setRunning(false)
    WE->>UI: refreshView()
```
**Sources:** [src/main/java/ghidrassist/core/WorkerExecutor.java:148-212](), [src/main/java/ghidrassist/workers/ReindexWorker.java:63-75](), [src/main/java/ghidrassist/workers/AnalysisWorker.java:81-100]()

### Cancellation Mechanism
Cancellation is cooperative. The UI requests cancellation, which sets a flag that the background logic must check.

**Title: Cooperative Cancellation Data Flow**
```mermaid
graph TD
    subgraph "UI Space"
        btn["Stop Button"] --> os["OperationStateManager"]
    end

    subgraph "Worker Infrastructure"
        os --> |"requestCancel()"| aw["AnalysisWorker"]
        aw --> |"cancelled = true"| stm["SwingWorkerTaskMonitor"]
    end

    subgraph "Logic Space"
        stm --> |"isCancelled()"| se["StructureExtractor"]
        se --> |"throw CancelledException"| aw
        aw --> |"done()"| ui_reset["UI Reset via Callback"]
    end
```
**Sources:** [src/main/java/ghidrassist/core/OperationStateManager.java:122-157](), [src/main/java/ghidrassist/workers/AnalysisWorker.java:53-56](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:39-41](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:95-99]()

## Progress Update Model

The `ProgressUpdate` class [src/main/java/ghidrassist/workers/ProgressUpdate.java]() is a simple POJO used to pass data from the background thread to the EDT.

| Field | Purpose |
| :--- | :--- |
| `current` | Current progress value [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:156-156](). |
| `total` | Maximum progress value (for percentage calculation) [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:157-157](). |
| `message` | Status text displayed to the user [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:158-158](). |

**Sources:** [src/main/java/ghidrassist/workers/AnalysisWorker.java:68-70](), [src/main/java/ghidrassist/workers/SwingWorkerTaskMonitor.java:154-160]()

---

# Page: Shared Utilities & State Management

# Shared Utilities & State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidrassist/GAUtils.java](src/main/java/ghidrassist/GAUtils.java)
- [src/main/java/ghidrassist/core/CodeUtils.java](src/main/java/ghidrassist/core/CodeUtils.java)
- [src/main/java/ghidrassist/core/OperationStateManager.java](src/main/java/ghidrassist/core/OperationStateManager.java)
- [src/main/java/ghidrassist/core/SemanticGraphController.java](src/main/java/ghidrassist/core/SemanticGraphController.java)
- [src/main/java/ghidrassist/core/StreamingResponseManager.java](src/main/java/ghidrassist/core/StreamingResponseManager.java)
- [src/main/java/ghidrassist/core/WorkerExecutor.java](src/main/java/ghidrassist/core/WorkerExecutor.java)
- [src/main/java/ghidrassist/services/AnalysisDataService.java](src/main/java/ghidrassist/services/AnalysisDataService.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java](src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java)
- [src/main/java/ghidrassist/ui/EnhancedErrorDialog.java](src/main/java/ghidrassist/ui/EnhancedErrorDialog.java)
- [src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java](src/main/java/ghidrassist/ui/tabs/semanticgraph/ListViewPanel.java)

</details>



This section covers the foundational utility classes and state management services that support the GhidrAssist plugin. These components provide standardized methods for Ghidra code extraction, track the lifecycle of asynchronous LLM requests, manage UI responsiveness during long-running operations, and persist program-specific analysis context.

## 1. Code & Symbol Utilities

GhidrAssist relies on `CodeUtils` and `SymGraphUtils` to bridge the gap between Ghidra's internal representation of binary data and the textual/semantic format required by LLMs.

### CodeUtils
`CodeUtils` provides helper methods for extracting code from the Ghidra database. It handles the complexity of the Ghidra decompiler and listing views to provide clean strings for prompt injection.

*   **Function Decompilation**: Uses `DecompInterface` to generate C-style code for a given `Function` [src/main/java/ghidrassist/core/CodeUtils.java:69-85]().
*   **Disassembly Extraction**: Iterates through instructions in a function body to produce a formatted assembly listing [src/main/java/ghidrassist/core/CodeUtils.java:92-103]().
*   **Line Context**: The `LineContext` inner class captures a specific line at an `Address` along with surrounding lines to provide the LLM with immediate context for "Explain Line" operations [src/main/java/ghidrassist/core/CodeUtils.java:30-61]().

### SymGraphUtils
`SymGraphUtils` focuses on symbol name analysis, specifically identifying auto-generated names to filter them out during synchronization or analysis.

*   **Default Name Detection**: Uses a set of regex patterns (`DEFAULT_NAME_PATTERNS`) to identify names like `FUN_`, `sub_`, `DAT_`, and various decompiler-generated variables (`uVar`, `lVar`) [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:25-49]().
*   **Qualified Names**: Resolves fully qualified function names (e.g., `Namespace::FunctionName`) by walking up the Ghidra namespace hierarchy [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:87-131]().

**Sources:**
* [src/main/java/ghidrassist/core/CodeUtils.java:17-17]()
* [src/main/java/ghidrassist/services/symgraph/SymGraphUtils.java:15-15]()

---

## 2. Operation State & Streaming Management

The plugin must maintain a responsive UI while handling asynchronous, streaming network requests. This is managed by the `OperationStateManager` and `StreamingResponseManager`.

### OperationStateManager
This class tracks the "Running" vs "Idle" state of the plugin's primary query pipelines. It prevents concurrent conflicting requests and manages the cancellation lifecycle.

*   **UI Locking**: Disables/enables UI components via `setUIState` and `setLineExplainUIState` based on whether a query is active [src/main/java/ghidrassist/core/OperationStateManager.java:212-248]().
*   **Cancellation**: Coordinates the shutdown of the `ReActOrchestrator`, `LlmApi` requests, and `StreamingResponseManager` renderers [src/main/java/ghidrassist/core/OperationStateManager.java:122-157]().
*   **Safety Reset**: Implements a `ScheduledExecutorService` that forces a UI reset if a cancellation takes longer than 5 seconds, preventing the plugin from becoming permanently stuck [src/main/java/ghidrassist/core/OperationStateManager.java:180-189]().

### StreamingResponseManager
This manager handles the complex logic of updating the UI in real-time as tokens arrive from the LLM.

*   **Renderer Management**: Tracks active `StreamingMarkdownRenderer` instances for the Query, Explain, and Line Explain tabs [src/main/java/ghidrassist/core/StreamingResponseManager.java:28-30]().
*   **Handler Factory**: The `createConversationHandler` method generates an `LlmResponseHandler` that buffers partial responses, calculates deltas, and pushes updates to the UI via `SwingUtilities.invokeLater` [src/main/java/ghidrassist/core/StreamingResponseManager.java:93-182]().

**State Transition Logic**
Title: Operation Lifecycle and State Transitions
```mermaid
graph TD
    "UI_Idle" -- "handleQuerySubmit" --> "OperationStateManager::setUIState(true)"
    "OperationStateManager::setUIState(true)" --> "LlmApi::sendRequest"
    "LlmApi::sendRequest" -- "onUpdate(chunk)" --> "StreamingResponseManager::onChunkReceived"
    "StreamingResponseManager::onChunkReceived" -- "SwingUtilities" --> "MarkdownRenderer::render"
    "MarkdownRenderer::render" --> "QueryTab::applyRenderUpdate"
    "QueryTab::applyRenderUpdate" -- "Complete" --> "OperationStateManager::setUIState(false)"
    "UI_Idle" -- "Cancel_Click" --> "OperationStateManager::cancelCurrentOperation"
    "OperationStateManager::cancelCurrentOperation" --> "LlmApi::cancelCurrentRequest"
    "OperationStateManager::cancelCurrentOperation" -- "5s_Timeout" --> "OperationStateManager::forceReset"
```

**Sources:**
* [src/main/java/ghidrassist/core/OperationStateManager.java:22-22]()
* [src/main/java/ghidrassist/core/StreamingResponseManager.java:23-23]()

---

## 3. Analysis Data & Persistence Services

GhidrAssist maintains persistent state across sessions and programs using specialized services that wrap the `AnalysisDB` (SQLite).

### AnalysisDataService
This service manages program-specific configuration and context. It uses the executable's SHA-256 hash to ensure that context (like system prompts or reasoning effort) is correctly associated with the target binary.

| Method | Description | Source |
| :--- | :--- | :--- |
| `saveContext` | Persists a custom system prompt for the current program. | [AnalysisDataService.java:37]() |
| `getContext` | Retrieves the stored prompt or falls back to the global default. | [AnalysisDataService.java:50]() |
| `saveReasoningEffort` | Stores the o1/Claude reasoning effort level (none/low/med/high). | [AnalysisDataService.java:111]() |
| `saveMaxToolCalls` | Configures the limit for Agentic/ReAct tool iterations. | [AnalysisDataService.java:136]() |

### FeedbackService (RLHF)
The `FeedbackService` provides the backend for the thumbs-up/down UI. It caches the last prompt and response interaction [src/main/java/ghidrassist/core/StreamingResponseManager.java:169-170]() and stores user feedback in the `RLHFDatabase` for future model tuning or evaluation.

**Data Flow: Program Context Persistence**
Title: Persistence of Program-Specific Context
```mermaid
graph LR
    subgraph "Ghidra Space"
        "GhidrAssistPlugin" -- "getExecutableSHA256" --> "Program"
    end
    
    subgraph "Service Layer"
        "AnalysisDataService" -- "uses" --> "AnalysisDB"
    end
    
    subgraph "Database (SQLite)"
        "AnalysisDB" -- "upsertContext(hash, text)" --> "gh_context_table"
    end

    "GhidrAssistPlugin" --> "AnalysisDataService"
```

**Sources:**
* [src/main/java/ghidrassist/services/AnalysisDataService.java:12-12]()
* [src/main/java/ghidrassist/AnalysisDB.java:1-1]() (referenced)

---

## 4. Worker Infrastructure

To avoid freezing the Ghidra UI (Swing Thread), complex operations are offloaded to background workers.

### WorkerExecutor
The `WorkerExecutor` is a utility class that standardizes the execution of `AnalysisWorker` subclasses (which extend `SwingWorker`). It handles the boilerplate of setting up progress callbacks, completion handlers, and error reporting [src/main/java/ghidrassist/core/WorkerExecutor.java:16-16]().

### SemanticGraphController
This controller orchestrates graph-related background tasks. It manages a suite of volatile workers to ensure only one type of analysis runs at a time:
*   `ReindexWorker`: Extracts structure and call graphs [src/main/java/ghidrassist/core/SemanticGraphController.java:42]().
*   `SemanticAnalysisWorker`: Generates LLM summaries for functions [src/main/java/ghidrassist/core/SemanticGraphController.java:43]().
*   `SecurityAnalysisWorker`: Identifies risks and sensitive API usage [src/main/java/ghidrassist/core/SemanticGraphController.java:44]().

**Sources:**
* [src/main/java/ghidrassist/core/WorkerExecutor.java:148-212]()
* [src/main/java/ghidrassist/core/SemanticGraphController.java:35-52]()

---

## 5. General Utilities

### GAUtils
A small utility class providing OS detection and path resolution. It is primarily used to determine the default storage location for the Lucene RAG index across Windows, macOS, and Linux [src/main/java/ghidrassist/GAUtils.java:23-45]().

### EnhancedErrorDialog
Provides a standardized UI for displaying `APIProviderException` details. It allows users to toggle "Technical Details" (stack traces/API responses) and offers suggested `ErrorAction` buttons (e.g., "Open Settings" for authentication errors) [src/main/java/ghidrassist/ui/EnhancedErrorDialog.java:17-33]().

**Sources:**
* [src/main/java/ghidrassist/GAUtils.java:5-5]()
* [src/main/java/ghidrassist/ui/EnhancedErrorDialog.java:17-17]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/main/java/ghidrassist/AnalysisDB.java](src/main/java/ghidrassist/AnalysisDB.java)
- [src/main/java/ghidrassist/GhidrAssistPlugin.java](src/main/java/ghidrassist/GhidrAssistPlugin.java)
- [src/main/java/ghidrassist/GhidrAssistProvider.java](src/main/java/ghidrassist/GhidrAssistProvider.java)
- [src/main/java/ghidrassist/LlmApi.java](src/main/java/ghidrassist/LlmApi.java)
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java](src/main/java/ghidrassist/agent/react/ReActOrchestrator.java)
- [src/main/java/ghidrassist/apiprovider/LMStudioProvider.java](src/main/java/ghidrassist/apiprovider/LMStudioProvider.java)
- [src/main/java/ghidrassist/apiprovider/OllamaProvider.java](src/main/java/ghidrassist/apiprovider/OllamaProvider.java)
- [src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java](src/main/java/ghidrassist/apiprovider/OpenWebUiProvider.java)
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java](src/main/java/ghidrassist/apiprovider/ReasoningConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowConfig.java](src/main/java/ghidrassist/context/ContextWindowConfig.java)
- [src/main/java/ghidrassist/context/ContextWindowManager.java](src/main/java/ghidrassist/context/ContextWindowManager.java)
- [src/main/java/ghidrassist/core/ActionParser.java](src/main/java/ghidrassist/core/ActionParser.java)
- [src/main/java/ghidrassist/core/ConversationalToolHandler.java](src/main/java/ghidrassist/core/ConversationalToolHandler.java)
- [src/main/java/ghidrassist/core/RAGDocumentInfo.java](src/main/java/ghidrassist/core/RAGDocumentInfo.java)
- [src/main/java/ghidrassist/core/RAGEngine.java](src/main/java/ghidrassist/core/RAGEngine.java)
- [src/main/java/ghidrassist/core/SearchResult.java](src/main/java/ghidrassist/core/SearchResult.java)
- [src/main/java/ghidrassist/core/SymGraphController.java](src/main/java/ghidrassist/core/SymGraphController.java)
- [src/main/java/ghidrassist/core/TabController.java](src/main/java/ghidrassist/core/TabController.java)
- [src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java](src/main/java/ghidrassist/db/migration/SchemaMigrationRunner.java)
- [src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java](src/main/java/ghidrassist/db/migration/SchemaVersionDetector.java)
- [src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java](src/main/java/ghidrassist/db/migration/V10_GraphNodeCategory.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java](src/main/java/ghidrassist/graphrag/GraphRAGEngine.java)
- [src/main/java/ghidrassist/graphrag/GraphRAGService.java](src/main/java/ghidrassist/graphrag/GraphRAGService.java)
- [src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java](src/main/java/ghidrassist/graphrag/extraction/FunctionSignatureGenerator.java)
- [src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java](src/main/java/ghidrassist/graphrag/extraction/StructureExtractor.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java](src/main/java/ghidrassist/graphrag/query/SemanticAnalysis.java)
- [src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java](src/main/java/ghidrassist/graphrag/query/SemanticQueryTools.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java](src/main/java/ghidrassist/mcp2/server/MCPServerConfig.java)
- [src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java](src/main/java/ghidrassist/mcp2/server/MCPServerRegistry.java)
- [src/main/java/ghidrassist/services/QueryService.java](src/main/java/ghidrassist/services/QueryService.java)
- [src/main/java/ghidrassist/services/RAGManagementService.java](src/main/java/ghidrassist/services/RAGManagementService.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java](src/main/java/ghidrassist/services/symgraph/SymGraphModels.java)
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java](src/main/java/ghidrassist/services/symgraph/SymGraphService.java)
- [src/main/java/ghidrassist/tools/approval/ToolRiskTier.java](src/main/java/ghidrassist/tools/approval/ToolRiskTier.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java](src/main/java/ghidrassist/ui/tabs/MCPServerDialog.java)
- [src/main/java/ghidrassist/ui/tabs/MCPServersTab.java](src/main/java/ghidrassist/ui/tabs/MCPServersTab.java)
- [src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java](src/main/java/ghidrassist/ui/tabs/RAGManagementTab.java)
- [src/main/java/ghidrassist/ui/tabs/SymGraphTab.java](src/main/java/ghidrassist/ui/tabs/SymGraphTab.java)
- [src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java](src/main/java/ghidrassist/workers/SemanticAnalysisWorker.java)
- [src/main/java/ghidrassist/workers/SymGraphPullWorker.java](src/main/java/ghidrassist/workers/SymGraphPullWorker.java)

</details>



This page provides definitions for the domain-specific terminology, architectural components, and abbreviations used throughout the GhidrAssist codebase.

## Core Architectural Terms

| Term | Definition | Primary Code Pointer |
|:---|:---|:---|
| **TabController** | The central orchestrator for UI events and background tasks. It delegates specialized logic to sub-controllers like `SymGraphController`. | [src/main/java/ghidrassist/core/TabController.java:65-119]() |
| **LlmApi** | The high-level interface for sending prompts to LLMs, managing the `LlmApiClient`, and coordinating conversational handlers. | [src/main/java/ghidrassist/LlmApi.java:27-41]() |
| **LlmApiClient** | Handles the low-level communication with various LLM providers (OpenAI, Anthropic, Ollama, etc.) and manages provider availability. | [src/main/java/ghidrassist/core/LlmApiClient.java:1-20]() |
| **QueryService** | Manages chat sessions, persistence, and the integration of RAG context into user queries. | [src/main/java/ghidrassist/services/QueryService.java:59-123]() |
| **AnalysisDB** | A SQLite database used for persisting chat history, Graph-RAG metadata, and RLHF feedback. | [src/main/java/ghidrassist/AnalysisDB.java:25-37]() |

**Sources:**
- [src/main/java/ghidrassist/core/TabController.java:65-119]()
- [src/main/java/ghidrassist/LlmApi.java:27-41]()
- [src/main/java/ghidrassist/services/QueryService.java:59-123]()
- [src/main/java/ghidrassist/AnalysisDB.java:25-37]()

---

## Agentic & Tool Concepts

### ReAct (Reason + Act)
An autonomous investigation loop where the LLM follows a structured cycle of "Thinking" (planning), "Acting" (executing tools), and "Observing" (analyzing results).

**Implementation Flow:**
The `ReActOrchestrator` manages the lifecycle of these iterations, using a `TodoListManager` to track progress and a `FindingsCache` to store discovered knowledge.

### Conversational Tool Handler
A specialized handler that manages multi-turn tool calling. It monitors the `finish_reason` from the LLM to decide whether to execute a tool or return the final response to the user.

**Sources:**
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:45-68]()
- [src/main/java/ghidrassist/core/ConversationalToolHandler.java:33-57]()
- [src/main/java/ghidrassist/LlmApi.java:98-122]()

### Tool Registry
A unified registry that aggregates tools from multiple providers, allowing the LLM to interact with Ghidra and external systems.

| Component | Role | Code Pointer |
|:---|:---|:---|
| **ToolRegistry** | The central container for all available tools. | [src/main/java/ghidrassist/tools/registry/ToolRegistry.java:1-20]() |
| **NativeToolManager** | Manages tools built directly into the plugin (e.g., `ga_get_function_code`). | [src/main/java/ghidrassist/tools/native_/NativeToolManager.java:1-20]() |
| **MCPToolManager** | Manages tools provided by external Model Context Protocol servers. | [src/main/java/ghidrassist/mcp2/tools/MCPToolManager.java:1-20]() |
| **ToolApprovalService** | Intercepts tool calls to require user confirmation based on `ToolRiskTier`. | [src/main/java/ghidrassist/tools/approval/ToolApprovalService.java:1-20]() |

**Sources:**
- [src/main/java/ghidrassist/services/QueryService.java:90-123]()
- [src/main/java/ghidrassist/agent/react/ReActOrchestrator.java:122-147]()

---

## Graph-RAG System

The Graph-RAG system combines Knowledge Graphs with Retrieval-Augmented Generation to provide context-aware analysis.

### Semantic Hierarchy
The knowledge graph represents the binary at five levels of abstraction:
1. **Statement**: Individual instructions.
2. **Block**: Basic blocks of code.
3. **Function**: Subroutines and methods.
4. **Module**: Logical groups of functions (discovered via `CommunityDetector`).
5. **Binary**: The entire executable.

### Community Detection
The process of grouping related functions into logical "modules" using the **Leiden Algorithm**. This allows the system to summarize high-level behavior without analyzing every function individually.

**Knowledge Graph Data Flow:**
The following diagram bridges the natural language request for "semantic search" to the underlying code entities.

**Diagram: Semantic Search Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'What does the networking module do?'"]
    end

    subgraph "Code Entity Space"
        ST["SemanticQueryTools"]
        GRE["GraphRAGEngine"]
        FTS["AnalysisDB (node_fts table)"]
        BKG["BinaryKnowledgeGraph"]
    end

    UserQuery --> ST
    ST -- "calls ga_get_module_summary" --> GRE
    GRE -- "queries FTS5" --> FTS
    FTS -- "returns node_id" --> BKG
    BKG -- "retrieves llm_summary" --> GRE
    GRE --> UserQuery
```

**Sources:**
- [README.md:19-28]()
- [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
- [src/main/java/ghidrassist/graphrag/GraphRAGEngine.java:1-20]()

---

## SymGraph Collaboration

SymGraph is the cloud-based synchronization layer for sharing analysis metadata between different users or instances.

| Term | Definition |
|:---|:---|
| **PushScope** | Determines if a push operation targets the `FULL_BINARY` or just the `CURRENT_FUNCTION`. |
| **ConflictAction** | Used during a pull operation to determine if a symbol is `NEW`, `CONFLICT`, or the `SAME`. |
| **BinaryRevision** | A versioned snapshot of metadata (symbols, comments, graph nodes) stored in the SymGraph service. |

**Diagram: SymGraph Sync Pipeline**
```mermaid
graph LR
    subgraph "Ghidra Client"
        SGC["SymGraphController"]
        SAPW["SymGraphApplyWorker"]
        ADB["AnalysisDB"]
    end

    subgraph "SymGraph Cloud"
        SGS["SymGraphService"]
        API["SymGraph REST API"]
    end

    SGC -- "handleQuery()" --> SGS
    SGS -- "GET /api/v1/binaries/{sha256}" --> API
    API -- "QueryResult" --> SGC
    SGC -- "start pull" --> SAPW
    SAPW -- "update symbols" --> ADB
```

**Sources:**
- [src/main/java/ghidrassist/core/SymGraphController.java:41-74]()
- [src/main/java/ghidrassist/services/symgraph/SymGraphService.java:31-57]()
- [src/main/java/ghidrassist/services/symgraph/SymGraphModels.java:15-47]()

---

## Miscellaneous Domain Terms

*   **FTS5**: SQLite's Full-Text Search extension, used in `AnalysisDB` to index `llm_summary` and `security_flags` for fast retrieval. [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
*   **Reasoning Effort**: A configuration for models (like OpenAI o1 or Claude) that support "extended thinking," allowing users to choose between `Low`, `Medium`, or `High` effort. [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:1-20]()
*   **MCP (Model Context Protocol)**: An open protocol that enables LLMs to use tools provided by external servers. [README.md:53-56]()
*   **RLHF (Reinforcement Learning from Human Feedback)**: The system for collecting user "thumbs-up/down" feedback on LLM responses to improve future models. [README.md:69-70]()
*   **Context Window**: The maximum number of tokens an LLM can process in one turn. Managed by `ContextWindowManager`. [src/main/java/ghidrassist/context/ContextWindowManager.java:1-20]()

**Sources:**
- [src/main/java/ghidrassist/AnalysisDB.java:118-124]()
- [src/main/java/ghidrassist/apiprovider/ReasoningConfig.java:1-20]()
- [README.md:53-70]()
- [src/main/java/ghidrassist/context/ContextWindowManager.java:1-20]()