<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 8 Shared Utilities & Cross-Cutting Concerns · fetched 2026-11-16 -->

# Shared Utilities & Cross-Cutting Concerns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/LiveVoice/LiveLocale.swift](LLM/LiveVoice/LiveLocale.swift)
- [LLM/PromptLocale.swift](LLM/PromptLocale.swift)

</details>



This section covers the shared infrastructure and utility layer of PhoneClaw. These components provide foundational services—such as structured logging, bilingual localization, memory monitoring, and output cleaning—that are utilized by the Agent Engine, Live Mode, and the UI layer alike.

## 8.1 Logging & Observability
PhoneClaw uses a structured logging system, `PCLog`, to categorize system events and performance metrics. This allows for fine-grained observability into model behavior and hardware utilization.

*   **PCLog Categories**: Logs are partitioned into specific domains like `[Model]`, `[Turn]`, `[Perf]`, and `[Warn]` to facilitate filtering during debugging.
*   **Diagnostics**: The `HotfixTurnObservationRingBuffer` provides a mechanism for capturing per-turn diagnostic data, while `MemoryStats` wraps `task_vm_info` to provide real-time memory usage telemetry.

For details, see [Logging & Observability](#8.1).

**Sources**: [LLM/PCLog.swift:1-50](), [Shared/MemoryStats.swift:1-30]()

## 8.2 Memory Management & Runtime Budgets
To maintain stability on iOS devices with limited RAM, PhoneClaw implements a proactive memory management strategy.

*   **Runtime Budgets**: The system defines "tiers" of memory safety via `RuntimeBudgets`, adjusting parameters like `maxOutputTokens` and `safeHistoryDepth` based on the available `headroomMB`.
*   **OOM Prevention**: Before starting an inference task, the `preflight` budget gate checks `headroomFloorMB` to ensure the operation won't trigger an Out-Of-Memory (OOM) termination.

For details, see [Memory Management & Runtime Budgets](#8.2).

**Sources**: [Shared/MemoryStats.swift:10-45](), [Agent/RuntimeBudgets.swift:1-60]()

## 8.3 Localization & Language Services
PhoneClaw is designed as a bilingual (Chinese/English) application. Localization is split between UI strings and LLM-specific prompt assets.

### LanguageService & tr()
The `LanguageService` acts as the central authority for the app's current locale. It provides the `tr()` helper for standard UI localization and handles the resolution of "Auto" settings to concrete languages.

### PromptLocale & LiveLocale
Unlike UI strings, LLM prompts are managed through `PromptLocale` and `LiveLocale`. These structures ensure that the system instructions, persona names, and time anchors sent to the model are consistent and correctly formatted for the target language.

| Entity | Purpose | Key Property/Function |
| :--- | :--- | :--- |
| `PromptLocale` | LLM System Prompts | `defaultSystemPromptAgent` [LLM/PromptLocale.swift:34]() |
| `LiveLocale` | Live Mode Strings/Prompts | `config` [LLM/LiveVoice/LiveLocale.swift:26]() |
| `LanguageService` | App-wide locale state | `current` [LLM/PromptLocale.swift:140]() |

**Sources**: [LLM/PromptLocale.swift:1-157](), [LLM/LiveVoice/LiveLocale.swift:1-84]()

### System Mapping: Localization Flow
The following diagram illustrates how the "Natural Language Space" (User/System settings) maps to "Code Entity Space" (Swift objects).

**Localization Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserLang["User Language Setting (zh/en)"]
        SysTime["System Time Context"]
    end

    subgraph "Code Entity Space"
        LS["LanguageService.shared"]
        PL["PromptLocale.current"]
        LL["LiveLocale.zhCN.config"]
        TB["PromptBuilder.buildTimeAnchor()"]
    end

    UserLang --> LS
    LS --> PL
    LS --> LL
    SysTime --> TB
    PL -.->|"Provides Template"| TB
    LL -.->|"Provides Persona"| LM["LiveModeEngine"]
```
**Sources**: [LLM/PromptLocale.swift:136-142](), [LLM/LiveVoice/LiveLocale.swift:20-33](), [LLM/PromptLocale.swift:54-57]()

## 8.4 Output Sanitization
The `OutputSanitizer` (and related `OutputCleaner`) is a critical utility that processes raw LLM streams. Its primary role is to strip internal reasoning tokens, tool-call JSON blocks, and prompt echoes before the text reaches the user interface.

**Sources**: [Agent/OutputSanitizer.swift:1-40]()

## 8.5 SherpaOnnx Wrapper
For real-time audio tasks, PhoneClaw utilizes the `SherpaOnnx` wrapper. This utility bridges the C-based `sherpa-onnx` framework with Swift, providing high-level interfaces for ASR (Automatic Speech Recognition) and TTS (Text-to-Speech).

**Sources**: [External/SherpaOnnx.swift:1-100]()

### System Mapping: Shared Utility Interaction
This diagram shows how shared utilities support the main execution flow of the `AgentEngine`.

**Cross-Cutting Concerns in Agent Execution**
```mermaid
graph LR
    subgraph "Agent Execution"
        AE["AgentEngine"]
        TC["ToolChain"]
    end

    subgraph "Shared Utilities"
        LOG["PCLog"]
        MEM["MemoryStats"]
        SAN["OutputSanitizer"]
        LOC["PromptLocale"]
    end

    AE -->|"1. Check Memory"| MEM
    AE -->|"2. Fetch Prompts"| LOC
    AE -->|"3. Log Step"| LOG
    TC -->|"4. Clean Result"| SAN
    TC -->|"5. Log Tool"| LOG
```
**Sources**: [LLM/PCLog.swift:1-20](), [Shared/MemoryStats.swift:5-15](), [LLM/PromptLocale.swift:136-142]()

---

