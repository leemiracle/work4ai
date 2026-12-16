<!-- source: DeepWiki mcp.deepwiki.com · repo symgraph/GhidrAssist · page 1 GhidrAssist Overview · fetched 2026-11-16 -->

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

