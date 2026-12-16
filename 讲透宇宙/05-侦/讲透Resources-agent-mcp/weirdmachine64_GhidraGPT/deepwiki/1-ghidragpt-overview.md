<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 1 GhidraGPT Overview · fetched 2026-11-16 -->

# GhidraGPT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [src/main/java/ghidragpt/GhidraGPTPlugin.java](src/main/java/ghidragpt/GhidraGPTPlugin.java)
- [src/main/java/ghidragpt/GhidraGPTPluginPackage.java](src/main/java/ghidragpt/GhidraGPTPluginPackage.java)

</details>



GhidraGPT is a Ghidra extension designed to integrate Large Language Models (LLMs) directly into the reverse engineering workflow [README.md:1-16](). It allows users to leverage models like GPT-4, Claude, and local Ollama instances to explain decompiled code, perform security audits, and automatically rewrite function metadata (names, types, and comments) within the Ghidra database [README.md:24-31]().

The plugin operates primarily on a per-function basis, using the current decompiler output as context for LLM requests [README.md:18-19]().

## System Architecture

GhidraGPT is built as a `ProgramPlugin` [src/main/java/ghidragpt/GhidraGPTPlugin.java:29-29]() that integrates with Ghidra's docking window framework and action system. The architecture is divided into three primary layers: the UI layer for user interaction, the Service layer for analysis orchestration, and the API layer for LLM communication.

### High-Level Component Relationship
This diagram illustrates how the core Java classes bridge the gap between Ghidra's internal representation of code and the natural language processing performed by LLMs.

```mermaid
graph TD
    subgraph "Ghidra Environment (Code Entity Space)"
        A["Program / Listing / Decompiler"]
    end

    subgraph "GhidraGPT Plugin Core"
        B["ghidragpt.GhidraGPTPlugin"]
        C["ghidragpt.ui.Provider"]
        D["ghidragpt.service.CodeAnalysis"]
    end

    subgraph "Natural Language Space (LLM)"
        E["ghidragpt.service.APIClient"]
        F["LLM Provider (OpenAI/Anthropic/Ollama)"]
    end

    A <--> B
    B --> C
    C --> D
    D --> E
    E <--> F
```
**Sources:** [src/main/java/ghidragpt/GhidraGPTPlugin.java:31-40](), [README.md:32-37]()

## Major Subsystems

### 1. Plugin Lifecycle & Integration
The plugin is registered via `GhidraGPTPluginPackage` [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:20-20](), which ensures it appears in the correct category within Ghidra's configuration menus [src/main/java/ghidragpt/GhidraGPTPluginPackage.java:7-14](). The `GhidraGPTPlugin` class manages the transition between program states (activation/deactivation) and ensures the user's configuration is loaded or prompted for on startup [src/main/java/ghidragpt/GhidraGPTPlugin.java:43-49]().

For details, see [Plugin Lifecycle & Ghidra Integration](#1.2).

### 2. User Interface & Console
The UI is centered around the `ghidragpt.ui.Provider`, a docking component that houses the GhidraGPT console and configuration panels [src/main/java/ghidragpt/GhidraGPTPlugin.java:45-45](). It handles the registration of context-menu actions in the Listing and Decompiler views [README.md:32-35](). Results from the LLM are streamed in real-time to a dedicated `JTextPane`-based console.

### 3. Analysis & API Services
The `CodeAnalysis` service acts as the bridge between Ghidra's decompiler and the LLM. It extracts the `HighFunction` symbols, constructs prompts using the `PromptBuilder` utility, and dispatches them to the `APIClient`. The `APIClient` supports multiple providers including OpenAI, Anthropic, and Ollama [README.md:62-76]().

### 4. Data Flow: From Decompiler to Database
This diagram maps the technical path from a code entity (a function) to the natural language transformation and back to the Ghidra database.

```mermaid
graph LR
    subgraph "Ghidra Database"
        GDB[("Function Symbols / Types")]
    end

    subgraph "Extraction & Prompting"
        DEC["Decompiler Output"]
        PB["PromptBuilder"]
    end

    subgraph "Processing"
        AC["APIClient.sendRequest()"]
        RP["ResponseParser"]
    end

    GDB --> DEC
    DEC --> PB
    PB --> AC
    AC -- "Streaming Text" --> RP
    RP -- "Structured Suggestions" --> GDB
```
**Sources:** [README.md:16-18](), [src/main/java/ghidragpt/GhidraGPTPlugin.java:112-114]()

## Getting Started
To use GhidraGPT, you must build the extension using Maven, install the resulting ZIP file into Ghidra, and configure an API key for your preferred provider [README.md:39-60]().

For details, see [Getting Started & Installation](#1.1).

## Technical Specifications
*   **Target Ghidra Version:** 12.1.x [README.md:87-87]()
*   **Required JDK:** 21+ [README.md:88-88]()
*   **Configuration Storage:** `~/.ghidragpt/config.properties` [README.md:60-60]()
*   **Security:** API keys are obfuscated using XOR (Note: this is not encryption) [README.md:60-60]()

**Sources:** [README.md:85-91](), [src/main/java/ghidragpt/GhidraGPTPlugin.java:21-28]()

---

