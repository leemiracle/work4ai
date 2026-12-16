<!-- source: DeepWiki mcp.deepwiki.com · repo RevEngAI/plugin-ghidra · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java)
- [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java](src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java)

</details>



The RevEng.AI Ghidra Plugin integrates the RevEng.AI binary analysis platform directly into the Ghidra reverse engineering suite [README.md:9-14](). It bridges local Ghidra program state with cloud-hosted AI models, enabling features such as binary similarity matching, AI-powered code decompilation, conversational agent assistance, and bidirectional portal synchronization [README.md:33-42]().

## Core Feature Set

The plugin provides a comprehensive toolset for analyzing stripped and unstripped binaries:
* **Binary Similarity & Matching:** Upload binaries to the RevEng.AI portal, compute function embeddings, and perform individual or batch function matching against a global dataset to recover function names and signatures [README.md:35-37, 114-144]().
* **AI Decompilation:** Request natural language explanations, summary tokens, and semantic insights for target functions [README.md:38]().
* **Agent Chat:** Interact with an LLM-powered conversational agent that can query analysis context, rename functions, and re-type symbols directly within the workspace [README.md:39]().
* **Portal Synchronization & Auto-Unstrip:** Pull server-side names, function signatures, and data types from portal analyses, or push local edits upstream [README.md:40-41]().

Sources: [README.md:9-42](), [README.md:114-144]()

## High-Level Architecture and Plugin Layout

The extension is structured around five core Ghidra plugins that share a common package infrastructure and communicate through the centralized `GhidraRevengService` [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-64](). Configuration is persisted locally in `reai.json` or managed via Ghidra tool preferences under the `RevEngAI Options` category [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:44-55](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:27-29]().

### Diagram: Feature-to-Code Entity Mapping
This diagram maps the high-level user features of the RevEng.AI plugin to their underlying Ghidra plugin classes and service implementations in the codebase.

```mermaid
graph TD
    UserFeature["User Feature Space"] -->|Binary Analysis| AnalysisManagementPlugin["AnalysisManagementPlugin"]
    UserFeature -->|Similarity & Matching| BinarySimilarityPlugin["BinarySimilarityPlugin"]
    UserFeature -->|Conversational Agent| AgentChatPlugin["AgentChatPlugin"]
    UserFeature -->|API & Credentials| ReaiAPIServicePlugin["ReaiAPIServicePlugin"]
    UserFeature -->|Event Logging| LoggingPlugin["LoggingPlugin"]

    AnalysisManagementPlugin --> GhidraRevengService["GhidraRevengService"]
    BinarySimilarityPlugin --> GhidraRevengService
    AgentChatPlugin --> GhidraRevengService
    ReaiAPIServicePlugin -->|Provides Service| GhidraRevengService

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [README.md:33-42](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34]()

### Diagram: Configuration and Setup Lifecycle
This diagram illustrates the control flow when initializing API credentials and persistence through `ReaiAPIServicePlugin` and `ReaiPluginPackage`.

```mermaid
graph TD
    Start["Ghidra Tool Launch"] --> Init["ReaiAPIServicePlugin(PluginTool tool)"]
    Init --> CheckConfig["getApiInfoFromConfig()"]
    CheckConfig -->|Found ~/.reai/reai.json| LoadConfig["ApiInfo.fromConfig(DEFAULT_CONFIG_PATH)"]
    CheckConfig -->|Not Found| CheckOptions["getApiInfoFromToolOptions()"]
    CheckOptions -->|Missing| RunWizard["runSetupWizard()"]
    RunWizard --> SetupDialog["SetupWizardManager"]
    SetupDialog --> SaveState["Persist to reai.json & Tool Options"]
    LoadConfig --> BuildService["new GhidraRevengService(apiInfo)"]
    CheckOptions -->|Valid| BuildService
    SaveState --> BuildService
    BuildService --> Register["registerServiceProvided(GhidraRevengService.class)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:41-64](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiPluginPackage.java:27-30]()

## Child Pages

For detailed documentation on specific subsystems, refer to the following child pages:
* **[Getting Started and Configuration](#1.1)** — Installation into Ghidra, enabling the five required plugins, setup wizard flow, API key and host configuration, and `reai.json` persistence.
* **[Plugin Architecture and Registration](#1.2)** — Technical details on how the plugins (`ReaiAPIServicePlugin`, `LoggingPlugin`, `AnalysisManagementPlugin`, `BinarySimilarityPlugin`, `AgentChatPlugin`) declare services, handle tool events, and structure package metadata.

Sources: [README.md:43-80](), [src/main/java/ai/reveng/toolkit/ghidra/plugins/ReaiAPIServicePlugin.java:27-34]()

---

