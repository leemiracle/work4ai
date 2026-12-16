<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 5 AI-Assisted Analysis · fetched 2026-11-16 -->

# AI-Assisted Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/lauriewired/malimite/tools/AIBackend.java](src/main/java/com/lauriewired/malimite/tools/AIBackend.java)
- [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java](src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java)
- [src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java](src/main/java/com/lauriewired/malimite/ui/SearchResultsDialog.java)

</details>



This page documents the AI-assisted analysis capabilities of Malimite, which enable users to leverage artificial intelligence for analyzing and understanding decompiled code. These features help users quickly interpret, translate, and identify potential security issues in iOS/macOS applications. 

## Overview

Malimite integrates with various AI providers to enhance the reverse engineering workflow. The AI analysis features allow users to process selected code sections directly from the `AnalysisWindow` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:93-115]().

The AI backend communicates with external services (OpenAI, local models, and planned Claude integration) to perform tasks such as code translation, summarization, and vulnerability scanning.

### AI Analysis System Architecture

The following diagram bridges the **Natural Language Space** (User Prompts/Actions) to the **Code Entity Space** (Internal Classes and Methods).

```mermaid
graph TD
    User["User"] -->|"Selects Action in actionSelector"| AnalysisWindow["AnalysisWindow"]
    AnalysisWindow -->|"getCurrentProject()"| Project["Project"]
    AnalysisWindow -->|"sendToModel()"| AIBackend["AIBackend"]
    
    subgraph "Natural Language Space (Prompts)"
        AIBackend -->|"getPromptForAction()"| Prompts["Prompt Templates"]
        Prompts -->|"DEFAULT_PROMPT"| AutoFix["'Auto Fix' Action"]
        Prompts -->|"SUMMARIZE_PROMPT"| Summarize["'Summarize' Action"]
        Prompts -->|"VULNERABILITY_PROMPT"| FindVulns["'Find Vulnerabilities' Action"]
    end
    
    subgraph "Code Entity Space (Backend Logic)"
        AIBackend -->|"decrypt()"| KeyEncryption["KeyEncryption"]
        AIBackend -->|"sendOpenAIRequest()"| OpenAI["OpenAI API"]
        AIBackend -->|"sendLocalModelRequest()"| Local["Local Model (Ollama/LM Studio)"]
    end
    
    Project -->|"isSwift()"| AutoFix
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-101](), [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:159-160](), [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:117-141]()

## Sub-Topics

### [AI Models and Configuration](#5.1)
Malimite supports multiple AI providers, including OpenAI's GPT-4 variants and local models. This child page covers:
*   Configuring the `Model` objects within `AIBackend` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:22-45]().
*   Secure API key storage using `KeyEncryption.decrypt()` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:120-130]().
*   Setting the `localModelUrl` in the global `Config` [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:136-136]().

For details, see [AI Models and Configuration](#5.1).

### [AI Analysis Features](#5.2)
The tool provides specialized prompts to assist with reverse engineering tasks. This child page covers:
*   **Auto Fix**: Translating decompiled C-style code into idiomatic Swift or Objective-C [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:82-86]().
*   **Summarize**: Generating high-level descriptions of function logic [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69]().
*   **Find Vulnerabilities**: Identifying memory safety issues and logic flaws [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76]().
*   **UI Integration**: Using the `actionSelector` and `functionAssistPanel` in the `AnalysisWindow` [src/main/java/com/lauriewired/malimite/ui/AnalysisWindow.java:115-159]().

For details, see [AI Analysis Features](#5.2).

## AI Backend Implementation

The `AIBackend` class manages the lifecycle of an AI request. It handles prompt construction, provider-specific authentication, and JSON response parsing.

### AI Entity Mapping

This diagram maps the internal data structures to the external AI providers supported by the system.

```mermaid
classDiagram
    class AIBackend {
        <<Service>>
        +sendToModel(provider, modelId, inputText, config)
        +getPromptForAction(action, functionCode)
    }
    class Model {
        <<Data>>
        +String displayName
        +String provider
        +String modelId
    }
    class Config {
        <<Persistence>>
        +getOpenAIApiKey()
        +getLocalModelUrl()
    }
    class KeyEncryption {
        <<Security>>
        +decrypt(encryptedKey)
    }

    AIBackend --> Model : uses
    AIBackend --> Config : reads
    AIBackend --> KeyEncryption : invokes
    
    note for AIBackend "Routes to OPENAI_API_URL or local URL"
```

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:21-55](), [src/main/java/com/lauriewired/malimite/configuration/Config.java](), [src/main/java/com/lauriewired/malimite/security/KeyEncryption.java:13-13]()

## Summary of Analysis Actions

The behavior of the AI is governed by predefined prompts in `AIBackend`.

| Action | Prompt Variable | Logic / Target |
| :--- | :--- | :--- |
| **Auto Fix** | `DEFAULT_PROMPT` | Detects `isSwift()` to choose target language [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:83-85](). |
| **Summarize** | `SUMMARIZE_PROMPT` | Focuses on purpose and library patterns [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:65-69](). |
| **Find Vulnerabilities** | `VULNERABILITY_PROMPT` | Analyzes memory safety and auth bypasses [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:71-76](). |

Sources: [src/main/java/com/lauriewired/malimite/tools/AIBackend.java:58-77]()

---

