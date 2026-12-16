<!-- source: DeepWiki mcp.deepwiki.com · repo kellyvv/PhoneClaw · page 1 PhoneClaw Overview · fetched 2026-11-16 -->

# PhoneClaw Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [.gitignore](.gitignore)
- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [App/PhoneClawApp.swift](App/PhoneClawApp.swift)
- [LICENSE](LICENSE)

</details>



PhoneClaw is a high-performance, on-device agentic framework designed for iOS and macOS. It enables LLMs to interact with system capabilities (Skills) such as Calendar, Contacts, and Health data entirely locally. The system is built around a multimodal orchestration engine that supports text, image, and real-time voice interaction.

## Core Goals and Philosophy

*   **Privacy First**: All inference and data processing occur on-device using LiteRT or MLX backends [Agent/AgentEngine.swift:24-40]().
*   **Agentic Flexibility**: Uses a 5-way routing architecture to handle tasks ranging from simple chat to complex multi-step planning [Agent/AgentEngine.swift:543-585]().
*   **Bilingual Native Support**: Fully integrated English and Chinese support for prompts and skill definitions [Shared/LanguageService.swift:1-20]().
*   **Resource Efficiency**: Implements strict memory headroom checks and runtime budgets to prevent OOM (Out-of-Memory) events on iOS [Agent/AgentEngine.swift:110-164]().

## System Architecture

The PhoneClaw architecture bridges the gap between high-level user intent and low-level system execution. The `AgentEngine` serves as the central orchestrator [Agent/AgentEngine.swift:246-260]().

### High-Level Relationship Diagram

This diagram illustrates how user input flows through the system to reach the Code Entity Space.

```mermaid
graph TD
    User["User Input (Text/Voice/Image)"] --> AgentEngine["AgentEngine [Agent/AgentEngine.swift]"]
    
    subgraph "Orchestration Layer"
        AgentEngine --> Router["decideRoute() [Agent/AgentEngine.swift:543]"]
        Router --> Planner["Planner [Agent/Planner.swift]"]
        Router --> ToolChain["ToolChain [Tools/ToolChain.swift]"]
    end

    subgraph "Inference Space"
        AgentEngine --> InfService["InferenceService Protocol [LLM/InferenceService.swift]"]
        InfService --> LiteRT["LiteRTBackend [LLM/LiteRT/LiteRTBackend.swift]"]
        InfService --> MLX["MLXLocalLLMService [LLM/MLX/MLXLocalLLMService.swift]"]
    end

    subgraph "Execution Space"
        ToolChain --> ToolRegistry["ToolRegistry [Tools/ToolRegistry.swift]"]
        ToolRegistry --> NativeHandlers["Native Handlers (Calendar, Health, etc.)"]
    end
```
**Sources:** [Agent/AgentEngine.swift:246-585](), [LLM/InferenceService.swift:1-15](), [Tools/ToolChain.swift:1-20]().

## Key Subsystems

### 1. Agent Engine & Routing
The `AgentEngine` classifies incoming messages into specific "routes" (VLM, Planner, Agent, Light, Preflight) to optimize for speed and capability [Agent/AgentEngine.swift:543-585](). It manages the conversation lifecycle, including history trimming and session persistence.

### 2. LLM Inference Layer
PhoneClaw supports multiple backends. The **LiteRT Backend** is the primary path for iOS, utilizing Google's LiteRT-LM [LLM/LiteRT/LiteRTBackend.swift:10-30](). The **MLX Backend** is optimized for Metal GPU performance on macOS and development environments [LLM/MLX/MLXLocalLLMService.swift:15-40]().

### 3. Skills & Tools
Capabilities are defined in `SKILL.md` files which provide the LLM with context on available tools [Skills/SkillRegistry.swift:10-25](). The `ToolRegistry` maps these to native Swift code, such as `CalendarTool` or `HealthTool`, ensuring type-safe execution [Tools/ToolRegistry.swift:1-15]().

### 4. Live Mode
A specialized real-time subsystem for voice and camera interaction. It integrates Voice Activity Detection (VAD), Automated Speech Recognition (ASR), and Text-to-Speech (TTS) into a low-latency loop [Live/LiveModeEngine.swift:1-30]().

## Data Flow: From Intent to Action

The following diagram maps the logical flow of a "Skill" execution to specific code entities.

```mermaid
sequenceDiagram
    participant U as User
    participant AE as "AgentEngine [Agent/AgentEngine.swift]"
    participant P as "Planner [Agent/Planner.swift]"
    participant TC as "ToolChain [Tools/ToolChain.swift]"
    participant TR as "ToolRegistry [Tools/ToolRegistry.swift]"

    U->>AE: "Add a meeting at 2pm"
    AE->>AE: decideRoute() -> .planner
    AE->>P: plan(input)
    P->>AE: request tool: "create_calendar_event"
    AE->>TC: execute(toolCall)
    TC->>TR: lookup("create_calendar_event")
    TR->>TC: return RegisteredTool
    TC->>TC: executeCanonical()
    TC-->>U: "Meeting added to Calendar"
```
**Sources:** [Agent/AgentEngine.swift:543-600](), [Agent/Planner.swift:45-100](), [Tools/ToolChain.swift:80-120]().

## Project Structure & Setup

For detailed technical deep-dives and setup instructions, refer to the following child pages:

*   **[Getting Started & Repository Setup](#1.1)**: Instructions on cloning the repository, managing the `LiteRT-LM` and `mlx-swift` dependencies, and configuring the Xcode workspace [App/PhoneClawApp.swift:1-32]().
*   **[Architecture Decision Records (ADRs)](#1.2)**: Documentation on why specific design patterns were chosen, such as the separation of Planning and Selection, and the use of a 5-way routing fork [doc/architecture-decisions.md]().

## Development Safeguards

The repository includes a robust `pre-commit` hook that enforces:
1.  **Skill Bilingual Sync**: Ensures Chinese and English skill definitions remain in lockstep [scripts/check-skill-sync.sh]().
2.  **CLI Harness**: Automatically runs evaluation scenarios (E2B/E4B) on any changes to the core agent logic to prevent regressions [.githooks/pre-commit:30-60]().

**Sources:** [.githooks/pre-commit:1-97](), [.gitignore:1-69]().

---

