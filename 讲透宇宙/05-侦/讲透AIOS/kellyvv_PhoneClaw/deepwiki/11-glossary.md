<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/ChatMessage.swift](Agent/Engine/ChatMessage.swift)
- [Agent/Engine/OutputCleaner.swift](Agent/Engine/OutputCleaner.swift)
- [Agent/Engine/Planner.swift](Agent/Engine/Planner.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)
- [LLM/Backends/LiteRT/LiteRTBackend.swift](LLM/Backends/LiteRT/LiteRTBackend.swift)
- [LLM/Core/InferenceService.swift](LLM/Core/InferenceService.swift)
- [LLM/Core/RuntimePolicy.swift](LLM/Core/RuntimePolicy.swift)
- [LLM/MLX/Core/MemoryStats.swift](LLM/MLX/Core/MemoryStats.swift)
- [LLM/MLX/MLXLocalLLMService.swift](LLM/MLX/MLXLocalLLMService.swift)
- [LLM/Models/PredefinedModels.swift](LLM/Models/PredefinedModels.swift)
- [LLM/PromptBuilder.swift](LLM/PromptBuilder.swift)
- [Live/Core/LiveModeEngine.swift](Live/Core/LiveModeEngine.swift)

</details>



This page defines codebase-specific terms, abbreviations, and domain concepts used throughout PhoneClaw. It serves as a bridge between high-level agentic concepts and their concrete implementation in the Swift codebase.

## 1. Core Agent & Orchestration

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AgentEngine** | The central orchestrator that manages chat sessions, model lifecycle, and input routing. | [Agent/AgentEngine.swift:20-43]() |
| **Route** | One of five execution paths (`vlm`, `planner`, `agent`, `light`, `preflight`) determined by the user's intent and input types. | [Agent/Engine/Router.swift:151-160]() |
| **Sticky Routing** | A mechanism where a conversation remains "stuck" to a previously matched skill if the current turn is a follow-up. | [Agent/Engine/Router.swift:15-19]() |
| **Planner** | A subsystem that decomposes complex requests into a multi-step `ExecutionPlan`. | [Agent/Engine/Planner.swift:14-18]() |
| **ToolChain** | The logic responsible for extracting tool calls from LLM output and executing native Swift handlers. | [Agent/Engine/ToolChain.swift:22-40]() |

### System Data Flow: Input to Route
This diagram illustrates how `AgentEngine` decides which subsystem should handle a user message.

```mermaid
graph TD
    User["User Input"] --> AE["AgentEngine.processInput()"]
    AE --> Match["matchedSkillIds(for:)"]
    Match --> Decision{"decideRoute()"}
    
    Decision -- "images.count > 0" --> VLM["VLM Route"]
    Decision -- "requires Multi-Skill" --> Planner["Planner Subsystem"]
    Decision -- "matchedSkillIds > 0" --> Agent["Agent Route"]
    Decision -- "Default" --> Light["Light Route (Chat)"]

    subgraph "Code Entities"
        Decision
        Match
    end
```
**Sources:** [Agent/Engine/Router.swift:149-160](), [Agent/AgentEngine.swift:20-43]()

---

## 2. Skills & Tools

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Skill** | A high-level capability (e.g., Calendar) defined by a `SKILL.md` file and its metadata. | [Agent/Engine/Router.swift:20-41]() |
| **Tool** | A specific function call (e.g., `create-event`) that an agent can invoke. | [Agent/Engine/ToolChain.swift:26-38]() |
| **RegisteredTool** | A Swift struct defining the contract (parameters, description) for a tool. | [Agent/Engine/ToolChain.swift:26-26]() |
| **CanonicalToolResult** | A standardized structure for tool outputs, ensuring the LLM receives consistent feedback. | [Agent/Engine/ToolChain.swift:12-14]() |
| **Trigger** | A keyword or phrase defined in `SKILL.md` that initiates skill matching. | [Agent/Engine/Router.swift:35-37]() |

### Code Mapping: Skill Resolution
How the system resolves a text-based tool call back to a Swift execution handler.

```mermaid
graph LR
    LLM_Output["LLM JSON Output"] -- "parseJSONObject" --> Payload["Tool Payload"]
    Payload -- "canonicalToolName" --> ToolName["Tool ID (e.g. calendar-create)"]
    ToolName -- "toolRegistry.find()" --> RegTool["RegisteredTool (Swift Struct)"]
    RegTool -- "executeCanonical()" --> Native["Native iOS Frameworks"]

    subgraph "Agent/Engine/ToolChain.swift"
        Payload
        ToolName
    end
    subgraph "Skill/Tool Registry"
        RegTool
    end
```
**Sources:** [Agent/Engine/ToolChain.swift:102-123](), [Agent/Engine/ToolChain.swift:179-185]()

---

## 3. LLM & Inference Layer

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **InferenceService** | The protocol abstracting the LLM backend (LiteRT vs MLX). | [LLM/Core/InferenceService.swift:31-159]() |
| **LiteRTBackend** | The primary on-device inference engine using Google LiteRT-LM. | [LLM/Backends/LiteRT/LiteRTBackend.swift:22-30]() |
| **KV Cache Reuse** | Persisting the Key-Value cache across turns to reduce Time-to-First-Token (TTFT). | [LLM/Backends/LiteRT/LiteRTBackend.swift:15-16]() |
| **EngineMode** | Determines if vision/audio encoders are loaded into memory (`textOnly` vs `multimodal`). | [LLM/Backends/LiteRT/LiteRTBackend.swift:53-59]() |
| **ModelDescriptor** | Metadata defining model capabilities, download URLs, and file paths. | [LLM/Models/PredefinedModels.swift:8-49]() |

### Runtime Constraints Table
The system enforces different constraints based on the model and hardware profile.

| Metric | Gemma 4 E2B (LiteRT) | Gemma 4 E4B (LiteRT) | Source |
| :--- | :--- | :--- | :--- |
| **KV Cache Size** | 4096 tokens | 2048 tokens | [LLM/Models/PredefinedModels.swift:36-81]() |
| **Input Budget** | 3000 tokens | 1300 tokens | [LLM/Models/PredefinedModels.swift:45-83]() |
| **Output Budget** | 900 tokens | 600 tokens | [LLM/Models/PredefinedModels.swift:46-84]() |
| **Weights Size** | ~2.4 GB | ~3.4 GB | [LLM/Models/PredefinedModels.swift:12-53]() |

---

## 4. Memory & Safety

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Headroom** | The amount of available memory (MB) before hitting the OS Jetsam limit. | [LLM/MLX/Core/MemoryStats.swift:27-41]() |
| **Jetsam** | The iOS process killer that terminates apps exceeding memory limits. | [LLM/MLX/Core/MemoryStats.swift:11-23]() |
| **RuntimePolicy** | Logic that adjusts history depth and token limits based on current headroom. | [LLM/Core/RuntimePolicy.swift:11-54]() |
| **OutputSanitizer** | A post-processing utility that strips internal JSON or prompt echoes from the UI. | [Agent/Engine/OutputCleaner.swift:84-92]() |
| **Semantic Boundary** | Logic used to find the last complete sentence to avoid showing partial text during safety truncation. | [Agent/Engine/OutputCleaner.swift:137-147]() |

**Sources:** [LLM/MLX/Core/MemoryStats.swift](), [LLM/Core/RuntimePolicy.swift](), [Agent/Engine/OutputCleaner.swift]()

---

## 5. Live Mode Concepts

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **VAD** | Voice Activity Detection; determines when a user starts/stops speaking. | [Live/Core/LiveModeEngine.swift]() |
| **ASR** | Automatic Speech Recognition; converts voice to text (WhisperKit/Sherpa). | [Live/Core/LiveModeEngine.swift]() |
| **TTS** | Text-to-Speech; converts assistant responses back to audio. | [Live/Core/LiveModeEngine.swift]() |
| **Turn Controller** | A state machine managing the lifecycle of a single voice interaction. | [Live/Core/LiveModeEngine.swift]() |

**Sources:** [Live/Core/LiveModeEngine.swift]()