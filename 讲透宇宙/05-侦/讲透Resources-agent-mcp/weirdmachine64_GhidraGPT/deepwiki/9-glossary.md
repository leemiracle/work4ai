<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ghidragpt.theme.properties](data/ghidragpt.theme.properties)
- [pom.xml](pom.xml)
- [src/main/java/ghidragpt/config/ConfigurationManager.java](src/main/java/ghidragpt/config/ConfigurationManager.java)
- [src/main/java/ghidragpt/service/APIClient.java](src/main/java/ghidragpt/service/APIClient.java)
- [src/main/java/ghidragpt/service/CodeAnalysis.java](src/main/java/ghidragpt/service/CodeAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionAnalysis.java](src/main/java/ghidragpt/service/FunctionAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionRewrite.java](src/main/java/ghidragpt/service/FunctionRewrite.java)
- [src/main/java/ghidragpt/service/VariableAnalysis.java](src/main/java/ghidragpt/service/VariableAnalysis.java)
- [src/main/java/ghidragpt/ui/Console.java](src/main/java/ghidragpt/ui/Console.java)
- [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java](src/main/java/ghidragpt/utils/GhidraFunctionModifier.java)
- [src/main/java/ghidragpt/utils/PromptBuilder.java](src/main/java/ghidragpt/utils/PromptBuilder.java)
- [src/main/java/ghidragpt/utils/ResponseParser.java](src/main/java/ghidragpt/utils/ResponseParser.java)
- [src/main/java/ghidragpt/utils/SuggestionApplier.java](src/main/java/ghidragpt/utils/SuggestionApplier.java)

</details>



This glossary defines technical terms, framework concepts, and implementation-specific jargon used within the GhidraGPT codebase. It serves as a reference for engineers to map natural language concepts to specific code entities and Ghidra API interactions.

## Core Concepts & Architecture

The following diagram illustrates the relationship between Ghidra's native entities and the GhidraGPT service layer.

**System Architecture: Code Entity Mapping**
```mermaid
graph TD
    subgraph "Ghidra Code Space"
        A["Program"] -- "contains" --> B["Function"]
        B -- "analyzed by" --> C["DecompInterface"]
        C -- "produces" --> D["HighFunction"]
        D -- "contains" --> E["HighSymbol / HighVariable"]
    end

    subgraph "GhidraGPT Service Space"
        F["CodeAnalysis"] -- "orchestrates" --> G["FunctionRewrite"]
        G -- "extracts" --> H["FunctionAnalysis"]
        G -- "extracts" --> I["VariableAnalysis"]
        H -- "uses" --> J["PromptBuilder"]
        G -- "invokes" --> K["APIClient"]
    end

    subgraph "Database Mutation"
        L["GhidraFunctionModifier"]
        M["SuggestionApplier"]
    end

    B -.-> H
    E -.-> I
    K -- "JSON Response" --> N["ResponseParser"]
    N -- "Applied via" --> L
    N -- "Applied via" --> M
    L -- "updates" --> B
    M -- "updates" --> E
```
**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java:23-35](), [src/main/java/ghidragpt/service/FunctionRewrite.java:56-77](), [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-31](), [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:14-21]()

### Terms

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Audit** | A security-focused analysis workflow that scans decompiled C for common vulnerabilities like buffer overflows. | [src/main/java/ghidragpt/service/CodeAnalysis.java:73-154]() |
| **DecompInterface** | The Ghidra API entry point for converting low-level assembly/P-Code into high-level C code. | [src/main/java/ghidragpt/service/FunctionRewrite.java:69-71]() |
| **FunctionAnalysis** | A domain model that encapsulates function metadata (complexity, signature, variables) for prompt engineering. | [src/main/java/ghidragpt/service/FunctionAnalysis.java:12-31]() |
| **HighFunction** | The decompiler's representation of a function, including recovered data flow and symbols. | [src/main/java/ghidragpt/service/FunctionRewrite.java:102]() |
| **HighVariable** | A variable identified by the decompiler, which may be a register, stack slot, or memory location. | [src/main/java/ghidragpt/service/VariableAnalysis.java:8-16]() |
| **Rewrite** | The process of renaming functions/variables and updating types based on LLM suggestions. | [src/main/java/ghidragpt/service/FunctionRewrite.java:81-160]() |
| **SSE (Server-Sent Events)** | The protocol used for token-by-token streaming from LLM providers. | [src/main/java/ghidragpt/service/APIClient.java:171-182]() |
| **XOR Obfuscation** | The method used to hide API keys in `config.properties` using a static key. | [src/main/java/ghidragpt/config/ConfigurationManager.java:27-111]() |

---

## LLM Integration & Data Flow

GhidraGPT bridges the gap between Ghidra's static analysis and Natural Language Models by transforming binary metadata into structured prompts.

**Data Flow: From Decompiler to Console**
```mermaid
sequenceDiagram
    participant G as Ghidra (Decompiler)
    participant FR as FunctionRewrite
    participant PB as PromptBuilder
    participant AC as APIClient
    participant C as Console (UI)
    participant RP as ResponseParser
    participant GM as GhidraFunctionModifier

    G->>FR: Provide C Code & HighFunction
    FR->>PB: createFunctionAnalysisPrompt()
    PB-->>FR: Structured Text Prompt
    FR->>AC: sendRequest(prompt, callback)
    AC-->>C: appendStreamingText(chunk)
    AC->>FR: Full JSON String
    FR->>RP: parseVariableSuggestions()
    RP-->>FR: List<VariableSuggestion>
    FR->>GM: updateFunctionName / updateFunctionComment
    GM->>G: Transactional DB Update
```
**Sources:** [src/main/java/ghidragpt/service/FunctionRewrite.java:113-160](), [src/main/java/ghidragpt/ui/Console.java:166-180](), [src/main/java/ghidragpt/utils/SuggestionApplier.java:44-62](), [src/main/java/ghidragpt/utils/GhidraFunctionModifier.java:26-47]()

### Analysis Metadata Definitions

*   **Function Complexity**: A heuristic-based classification (SIMPLE, MODERATE, COMPLEX, VERY_COMPLEX) derived from instruction count and parameter count [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]().
*   **Variable Category**: A classification of symbols to help the LLM prioritize renaming. Categories include `TEMPORARY` (e.g., `uVar1`), `STACK` (e.g., `local_10`), and `WELL_NAMED` [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]().
*   **Needs Analysis**: A gating logic in `FunctionAnalysis` that determines if a function is trivial enough to skip analysis (e.g., simple getters) [src/main/java/ghidragpt/service/FunctionAnalysis.java:90-94]().

---

## UI & Configuration Components

### Console Messaging Types
The `ghidragpt.ui.Console` uses a `MessageType` enum to style output [src/main/java/ghidragpt/ui/Console.java:162-164]():
*   **HEADER**: Purple bold text for analysis start [src/main/java/ghidragpt/ui/Console.java:101-104]().
*   **FUNCTION**: Bright cyan for the target function name [src/main/java/ghidragpt/ui/Console.java:76-79]().
*   **ERROR**: Bright red for API or parsing failures [src/main/java/ghidragpt/ui/Console.java:86-89]().

### Configuration Persistence
Settings are managed by `ConfigurationManager` and stored in `~/.ghidragpt/config.properties` [src/main/java/ghidragpt/config/ConfigurationManager.java:16-17](). 
*   **api.key.encrypted**: The obfuscated API key [src/main/java/ghidragpt/config/ConfigurationManager.java:18]().
*   **api.provider**: The selected `GPTProvider` enum value (e.g., `OPENAI`, `OLLAMA`) [src/main/java/ghidragpt/config/ConfigurationManager.java:118-125]().
*   **XOR_KEY**: A static string used for byte-level XOR operations to prevent plain-text key exposure in the home directory [src/main/java/ghidragpt/config/ConfigurationManager.java:27]().

---

## Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **DTO** | Data Transfer Object | Used for JSON serialization in `APIClient` (e.g., `VariableSuggestion`). |
| **JDK** | Java Development Kit | Version 21+ required for Ghidra 12.1.x compatibility. |
| **LLM** | Large Language Model | The backend AI providing analysis (GPT-4, Claude, etc.). |
| **SSE** | Server-Sent Events | Used for real-time streaming of tokens to the `Console`. |

**Sources:** [README.md:87-90](), [src/main/java/ghidragpt/service/APIClient.java:182-190](), [src/main/java/ghidragpt/utils/SuggestionApplier.java:29-39]()