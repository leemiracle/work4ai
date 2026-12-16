# Page: PhoneClaw Overview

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

# Page: Getting Started & Repository Setup

# Getting Started & Repository Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.githooks/pre-commit](.githooks/pre-commit)
- [.gitignore](.gitignore)
- [AudioTest/Package.resolved](AudioTest/Package.resolved)
- [AudioTest/Package.swift](AudioTest/Package.swift)
- [Info.plist](Info.plist)

</details>



This page provides technical instructions for configuring the PhoneClaw development environment, managing its hybrid dependency system, and utilizing the pre-commit validation pipeline.

## Repository Configuration

PhoneClaw uses a combination of CocoaPods, Swift Package Manager (SPM), and manual vendoring to manage its complex requirements for on-device ML (LiteRT) and Metal-accelerated inference (MLX).

### Workspace & Dependencies
The project is centered around `PhoneClaw.xcworkspace`. Dependencies are partitioned as follows:

| Type | Path | Description |
| :--- | :--- | :--- |
| **CocoaPods** | `Pods/` | Manages high-level iOS dependencies. `Podfile.lock` is tracked to ensure environment parity [ .gitignore:11-14 ](). |
| **Local SPM** | `LocalPackages/` | Contains `PhoneClawEngine`, which wraps the LiteRT-LM C++ binaries for Swift consumption [ .gitignore:60-61 ](). |
| **Vendored Packages** | `Packages/` | Includes `mlx-swift` and `InferenceKit`. These are marked as `linguist-vendored` to exclude them from GitHub language statistics [ .gitattributes:1-3 ](). |
| **External Binary** | `Frameworks/` | Stores `.xcframework` files for ONNX Runtime and Sherpa-ONNX. These are explicitly excluded from general `.a` / `.dylib` ignore rules [ .gitignore:54-65 ](). |

### Git Attributes & Large Files
The repository enforces strict rules for binary assets and vendored code:
* **Vendoring:** `Packages/**` and `Pods/**` are flagged as vendored code [ .gitattributes:1-3 ]().
* **Model Exclusion:** Weights (`.safetensors`, `.gguf`, `.litertlm`) are ignored at the root `/Models/` directory to prevent accidental commits of multi-gigabyte files [ .gitignore:1-9 ]().
* **Static Libraries:** While most `.a` files are ignored, specific paths within `Frameworks/` and `LocalPackages/` are whitelisted to ensure the project remains buildable after a fresh clone [ .gitignore:62-64 ]().

## Environment Setup Flow

### 1. Prerequisites
* **Xcode 16.0+**: Required for Swift 6 features and latest SDKs [ AudioTest/Package.swift:1 ]().
* **CocoaPods**: Install via `gem install cocoapods`.
* **Git LFS**: (Optional, if used for large assets in the future).

### 2. Initialization
```bash
git clone https://github.com/kellyvv/PhoneClaw.git
cd PhoneClaw
pod install
git config core.hooksPath .githooks
```
The command `git config core.hooksPath .githooks` is critical; it redirects Git to use the version-controlled hooks in the repository rather than the local `.git/hooks` directory [ .githooks/pre-commit:13 ]().

### 3. Build Targets
* **PhoneClaw (App):** The primary iOS target. Requires an `arm64` device [ Info.plist:43-46 ]().
* **PhoneClawCLI:** A macOS-based test harness used for evaluating agent performance (E2B/E4B models) [ .githooks/pre-commit:64-72 ]().
* **AudioTest:** A standalone macOS CLI for validating the Gemma 4 MLX audio pipeline without the full iOS stack [ AudioTest/Package.swift:4-6 ]().

## Pre-commit Pipeline & Guarded Paths

PhoneClaw implements a rigorous pre-commit hook located at `.githooks/pre-commit` to ensure code quality and bilingual synchronization.

### Guarded Paths
The hook monitors specific directories. Any staged changes in these paths trigger the CLI harness evaluation [ .githooks/pre-commit:37-45 ]():
* `Agent/`
* `LLM/`
* `Skills/Library/`
* `Tools/`
* `PhoneClawCLI/`

### Validation Logic
The pre-commit process follows a two-stage gate:

1.  **Skill Bilingual Sync:** Always runs if `scripts/check-skill-sync.sh` exists. It ensures that changes to Chinese skill definitions are reflected in English counterparts and that SHA256 anchors match [ .githooks/pre-commit:19-28 ]().
2.  **CLI Harness:** If guarded paths are touched, the hook runs `./run.sh test` for both `e2b` (default) and `e4b` (advanced) models [ .githooks/pre-commit:67-72 ](). It searches for the "ALL GREEN" string in the logs to permit the commit [ .githooks/pre-commit:78-84 ]().

### Data Flow: Pre-commit Guard
The following diagram illustrates the decision logic within the pre-commit hook.

**Title: Pre-commit Validation Flow**
```mermaid
graph TD
    Start["git commit"] --> SyncCheck["check-skill-sync.sh --staged-only"]
    SyncCheck -- "Fail" --> Reject["Reject Commit"]
    SyncCheck -- "Pass" --> PathCheck{"Guarded Paths Touched?"}
    
    PathCheck -- "No" --> Accept["Accept Commit"]
    PathCheck -- "Yes" --> SkipCheck{"PHONECLAW_SKIP_HARNESS set?"}
    
    SkipCheck -- "Yes" --> Accept
    SkipCheck -- "No" --> RunE2B["PhoneClawCLI test e2b"]
    
    RunE2B -- "Fail" --> Reject
    RunE2B -- "Pass" --> RunE4B["PhoneClawCLI test e4b"]
    
    RunE4B -- "Fail" --> Reject
    RunE4B -- "Pass" --> GreenCheck{"'ALL GREEN' in Logs?"}
    
    GreenCheck -- "No" --> Reject
    GreenCheck -- "Yes" --> Accept
```
**Sources:** [ .githooks/pre-commit:15-96 ]()

## Environment Variables

Developers can bypass specific checks using environment variables during the commit process:

| Variable | Effect |
| :--- | :--- |
| `PHONECLAW_SKIP_SKILL_SYNC=1` | Skips the bilingual markdown synchronization check [ .githooks/pre-commit:6 ](). |
| `PHONECLAW_SKIP_HARNESS=1` | Skips the `PhoneClawCLI` model evaluation suite [ .githooks/pre-commit:32-35 ](). |

## Project Capabilities & Permissions

The `Info.plist` defines the required privacy permissions for the agent's native tools. Developers must ensure these are described accurately to pass App Store review and functional testing.

| Permission | Key | Purpose |
| :--- | :--- | :--- |
| **Calendar** | `NSCalendarsUsageDescription` | Creating and reading events [ Info.plist:23-26 ](). |
| **Camera** | `NSCameraUsageDescription` | Real-time perception in Live Mode [ Info.plist:27-28 ](). |
| **Contacts** | `NSContactsUsageDescription` | Managing contact information [ Info.plist:29-30 ](). |
| **Health** | `NSHealthShareUsageDescription` | Generating insights from steps/sleep data [ Info.plist:31-32 ](). |
| **Microphone** | `NSMicrophoneUsageDescription` | Voice recording and ASR [ Info.plist:33-34 ](). |
| **Reminders** | `NSRemindersUsageDescription` | Accessing and creating reminders [ Info.plist:35-38 ](). |

### Code-to-System Mapping: Permissions and Tools
The following diagram maps the `Info.plist` requirements to the logical subsystems they enable.

**Title: Permission to Subsystem Mapping**
```mermaid
graph LR
    subgraph "Info.plist (System Space)"
        NSMicrophone["NSMicrophoneUsageDescription"]
        NSCamera["NSCameraUsageDescription"]
        NSHealth["NSHealthShareUsageDescription"]
        NSCalendar["NSCalendarsUsageDescription"]
    end

    subgraph "Code Entity Space"
        LiveMode["LiveModeEngine"]
        HealthTool["Health native handler"]
        CalendarTool["Calendar native handler"]
    end

    NSMicrophone --> LiveMode
    NSCamera --> LiveMode
    NSHealth --> HealthTool
    NSCalendar --> CalendarTool
```
**Sources:** [ Info.plist:23-38 ](), [ AudioTest/Package.swift:4-6 ]()

**Sources:**
* [ .gitattributes:1-4 ]()
* [ .githooks/pre-commit:1-97 ]()
* [ .gitignore:1-69 ]()
* [ AudioTest/Package.swift:1-36 ]()
* [ Info.plist:1-53 ]()

---

# Page: Architecture Decision Records (ADRs)

# Architecture Decision Records (ADRs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/Planner.swift](Agent/Engine/Planner.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)

</details>



This page documents the foundational design decisions of the PhoneClaw architecture. These decisions prioritize reliability on resource-constrained mobile hardware, deterministic routing, and a clean separation between planning and execution.

## 5-Way Routing Fork vs. Unified ReAct Loop

PhoneClaw does not use a single, unified ReAct (Reasoning and Acting) loop for all queries. Instead, it employs a deterministic 5-way routing fork to select the most efficient processing path.

### Decision
The `AgentEngine` classifies every user input into one of five distinct routes: **VLM**, **Planner**, **Agent**, **Light**, or **Preflight**.

### Rationale
1.  **Efficiency**: Small Language Models (SLMs) like Gemma 2B often struggle with complex tool-use logic in a generalized prompt. By routing to a "Light" path for chat, we save context window and compute.
2.  **Deterministic Skill Activation**: Skills are triggered based on `SKILL.md` definitions rather than LLM intuition alone, reducing hallucinations.
3.  **Memory Management**: Different routes have different memory budgets. The "Light" route can afford more history than the "Planner" route [Agent/AgentEngine.swift:143-164]().

### Implementation
The routing logic is encapsulated in `decideRoute` and `matchedSkillIds` [Agent/Engine/Router.swift:20-59, 151-160]().

**Routing Logic Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
    Input["User Message"]
    end

    subgraph "Code Entity Space (AgentEngine)"
    Input --> MS["matchedSkillIds()"]
    MS --> Sticky["recentActiveSkillId() check"]
    Sticky --> DR["decideRoute()"]
    
    DR -- "Images Present" --> VLM["VLM Route"]
    DR -- "Multi-Skill Match" --> Planner["Planner Route"]
    DR -- "Single Skill Match" --> Agent["Agent Route"]
    DR -- "No Skill Match" --> Light["Light Route"]
    end
```
Sources: [Agent/Engine/Router.swift:20-59](), [Agent/Engine/Router.swift:151-160]()

---

## Separate Selection and Planning Calls

When a multi-skill intent is detected, PhoneClaw splits the process into two distinct LLM inferences: **Skill Selection** and **Execution Planning**.

### Decision
The system first calls the LLM to identify *which* skills are needed (`SkillSelection`), and then performs a second call to generate the specific `ExecutionPlan` steps.

### Rationale
*   **Context Window Constraints**: Providing descriptions for all available tools in a single prompt exceeds the 2048-token KV cache limit of on-device models.
*   **Validation**: Separating these allows the `AgentEngine` to validate that the selected skills are actually enabled and registered before asking the model to generate tool arguments [Agent/Engine/Planner.swift:140-173]().

### Data Flow

| Step | Entity | Input | Output |
| :--- | :--- | :--- | :--- |
| 1 | `parseSkillSelection` | User Query + All Skill Triggers | `SkillSelection` (List of Skill IDs) |
| 2 | `validateSkillSelection` | `SkillSelection` | Filtered/Enabled Skill IDs |
| 3 | `parseExecutionPlan` | User Query + Specific Tool Definitions | `ExecutionPlan` (Ordered Steps) |

Sources: [Agent/Engine/Planner.swift:102-139](), [Agent/Engine/Planner.swift:140-173]()

---

## Tool Termination via `parseToolCall == nil`

PhoneClaw uses a specific parsing signal to determine when an agent loop should conclude and return a final answer to the user.

### Decision
The loop continues as long as `ToolCallParser` finds valid `<tool_call>` tags. Termination is triggered when the LLM output, after cleaning, no longer contains a parsable tool call.

### Rationale
This "Natural Termination" allows the model to decide if it needs more information (another tool call) or if the current tool results are sufficient to synthesize a final answer. It avoids hard-coding a maximum number of turns, though a safety ceiling is maintained in the `AgentEngine` loop.

### Logic in `ToolChain`
The `extractToolCallForLoadedSkills` function attempts to find a JSON payload. If the model returns a plain text clarification or a final answer instead of a JSON object, the system transitions out of the tool-execution state [Agent/Engine/ToolChain.swift:78-123]().

Sources: [Agent/Engine/ToolChain.swift:108-119](), [Agent/Engine/ToolChain.swift:138-155]()

---

## Sticky Routing for Multi-Turn Coherence

### Decision
The system implements **Sticky Routing**, where the context of a previous skill is preserved across turns even if the subsequent user message doesn't contain explicit triggers.

### Rationale
Users often provide follow-up information (e.g., "Make it 3 PM instead"). Without sticky routing, this message would lack keywords like "Calendar" and would fall into the "Light" route, failing to update the event.

### Implementation
The `recentActiveSkillId()` function scans the conversation history backwards, stopping at the previous user message boundary to identify if a skill was recently active [Agent/Engine/Router.swift:81-112]().

**Sticky Routing Boundary Diagram**

```mermaid
sequenceDiagram
    participant U as User
    participant AE as AgentEngine
    participant R as Router
    
    U->>AE: "Create a meeting at 2pm"
    AE->>R: matchedSkillIds() -> ["calendar"]
    Note over AE: Executes Calendar Skill
    
    U->>AE: "Actually, make it 3pm"
    AE->>R: matchedSkillIds()
    R->>R: No keywords found
    R->>R: recentActiveSkillId()
    Note right of R: Scans back to last User Turn
    R-->>AE: Returns "calendar" (Sticky)
```
Sources: [Agent/Engine/Router.swift:48-59](), [Agent/Engine/Router.swift:81-112]()

---

## Preflight Budget Gate

### Decision
Before any inference starts, a `Preflight` check calculates the required memory and token budget.

### Rationale
On iOS, apps are subject to strict memory limits (OOM). Loading a large model and a long KV cache simultaneously can trigger a system kill. The preflight gate ensures the engine only proceeds if `MemoryStats.headroomMB` is sufficient for the requested route [Agent/AgentEngine.swift:58-72]().

### Implementation
The `HotfixBudgetPlanner` (or `LegacyBudgetPlanner`) calculates the `BudgetDecision` based on the estimated prompt tokens and the model's capabilities [Agent/AgentEngine.swift:110-164]().

Sources: [Agent/AgentEngine.swift:120-141](), [Agent/AgentEngine.swift:143-164]()

---

# Page: Agent Engine

# Agent Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/ChatMessage.swift](Agent/Engine/ChatMessage.swift)
- [Agent/Engine/SessionStore.swift](Agent/Engine/SessionStore.swift)

</details>



The `AgentEngine` is the central orchestration layer of PhoneClaw. It serves as the bridge between user interaction (via the UI or Live Mode) and the underlying LLM inference backends. Its primary responsibility is to manage the lifecycle of a request: from receiving raw input and classifying intent to executing tools and sanitizing final outputs for the user.

### Orchestration Flow

`AgentEngine` coordinates several subsystems to transform a user message into a meaningful response. It maintains the conversation state, manages memory budgets to prevent OOM (Out-of-Memory) errors on iOS, and handles the iterative loop of tool execution.

#### Request Lifecycle Diagram
This diagram illustrates how `AgentEngine` routes a request through various code entities.

```mermaid
graph TD
    User["User Input"] --> AE["AgentEngine.processInput()"]
    AE --> Router["decideRoute()"]
    
    Router -- "Route.VLM" --> VLM["InferenceService (Multimodal)"]
    Router -- "Route.Planner" --> Planner["Planner.plan()"]
    Router -- "Route.Agent" --> Agent["InferenceService (Tool Use)"]
    Router -- "Route.Light" --> Light["InferenceService (Chat)"]
    
    Planner --> TC["ToolChain.execute()"]
    Agent --> TC
    
    TC --> TR["ToolRegistry.lookup()"]
    TR --> Handlers["Native Tool Handlers (Calendar, etc.)"]
    
    Handlers --> AE
    AE --> OC["OutputCleaner.clean()"]
    OC --> UI["SwiftUI View / Live Mode"]
```
**Sources:** [Agent/AgentEngine.swift:425-450](), [Agent/AgentEngine.swift:510-530]()

---

### Core Components

The engine is decomposed into several specialized subsystems. While `AgentEngine` acts as the coordinator, the logic for specific behaviors is delegated to these components:

#### 1. Routing & Intent Classification
The engine uses a 5-way routing fork to determine the most efficient processing path. It evaluates the user's message against active skill triggers and context to choose between specialized routes like `VLM` (for images), `Planner` (for complex multi-step tasks), or `Light` (for simple conversation).
*   **Key Entity:** `decideRoute` function.
*   **Details:** See [Routing & Intent Classification](#2.1).

#### 2. Planner: Multi-Skill Orchestration
When a request requires multiple tools or complex reasoning, the `Planner` takes over. It decomposes the request into an `ExecutionPlan`, manages dependencies between steps, and synthesizes a final answer once all tools have reported back.
*   **Key Entity:** `Planner` class and `ExecutionPlan` struct.
*   **Details:** See [Planner: Multi-Skill Orchestration](#2.2).

#### 3. Tool Chain & Tool Call Parsing
The `ToolChain` is responsible for the iterative execution of LLM-generated tool calls. It uses the `ToolCallParser` to extract JSON commands from the LLM stream, validates them against the `ToolRegistry`, and executes native Swift handlers.
*   **Key Entity:** `ToolChain`, `ToolCallParser`, and `RegisteredTool`.
*   **Details:** See [Tool Chain & Tool Call Parsing](#2.3).

#### 4. Session & Conversation Management
`AgentEngine` manages the persistence of chat history. Sessions are stored as `ChatSessionRecord` objects in a dedicated directory, with an index maintained for fast loading in the UI. It also handles automatic title generation and message summarization.
*   **Key Entity:** `ChatSessionRecord` and `SessionStore.swift` extensions.
*   **Details:** See [Session & Conversation Management](#2.4).

#### 5. Output Cleaning & Safety
Before a response is displayed to the user, it passes through a cleaning pipeline. This removes internal "thinking" blocks, raw tool-call JSON, and formatting artifacts, ensuring a clean natural language experience.
*   **Key Entity:** `OutputCleaner` and `OutputSanitizer`.
*   **Details:** See [Output Cleaning & Safety](#2.5).

---

### Memory & Budget Management

Because PhoneClaw runs on-device, `AgentEngine` strictly monitors memory usage via `ConversationMemoryPolicy`. It calculates a `BudgetDecision` before each inference call to ensure the combined prompt, history, and reserved output tokens do not exceed the hardware's headroom.

| Feature | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Budget Planning** | `ContextBudgetPlanner` | Estimates token usage before calling LLM [Agent/AgentEngine.swift:110-118]() |
| **History Trimming** | `ConversationMemoryPolicy` | Slices message history to fit KV cache limits [Agent/AgentEngine.swift:166-175]() |
| **Hotfix Flags** | `HotfixFeatureFlags` | Toggles experimental features like image re-grounding [Agent/AgentEngine.swift:65-89]() |

---

### Data Structures and Code Entities
This diagram bridges the natural language concepts to the specific Swift types used in the `AgentEngine`.

```mermaid
classDiagram
    class AgentEngine {
        +messages: [ChatMessage]
        +currentSessionID: UUID
        +processInput(content: String)
        +decideRoute() Route
    }
    class ChatMessage {
        +role: Role
        +content: String
        +images: [ChatImageAttachment]
        +skillName: String?
    }
    class ModelConfig {
        +maxTokens: Int
        +temperature: Double
        +preferredBackend: String
    }
    class ChatSessionRecord {
        +id: UUID
        +messages: [ChatMessage]
        +updatedAt: Date
    }

    AgentEngine "1" *-- "many" ChatMessage : manages
    AgentEngine "1" *-- "1" ModelConfig : configured by
    AgentEngine ..> ChatSessionRecord : persists to disk
```
**Sources:** [Agent/AgentEngine.swift:20-43](), [Agent/Engine/ChatMessage.swift:3-44](), [Agent/Engine/SessionStore.swift:5-11]()

**Sources:**
- `Agent/AgentEngine.swift`: Orchestration, Budgeting, and Configuration.
- `Agent/Engine/ChatMessage.swift`: Message and Role definitions.
- `Agent/Engine/SessionStore.swift`: Persistence and Session Indexing.

---

# Page: Routing & Intent Classification

# Routing & Intent Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)

</details>



The `AgentEngine` employs a multi-stage routing logic to classify incoming user messages into one of five distinct execution paths. This classification ensures that the system allocates the appropriate computational resources and context—ranging from a lightweight text response to a complex multi-skill execution plan—based on the user's intent and the presence of multimodal data.

## The 5-Way Routing Fork

The routing decision is primarily driven by `decideRoute` [Agent/Engine/Router.swift:151-160](), which evaluates Boolean flags derived from the input message and session history.

| Route | Logic Condition | Description |
| :--- | :--- | :--- |
| **VLM** | `requiresMultimodal == true` | Triggered when images or files are attached. Uses the Vision-Language Model path. |
| **Planner** | `shouldUsePlanner == true` | Triggered when multiple skills are matched (e.g., "Add a reminder and check my calendar"). |
| **Agent** | `shouldUseFullAgentPrompt == true` | Triggered when exactly one skill is matched. Enters the ReAct loop for tool execution. |
| **Light** | Default Fallback | Used for general conversation, chit-chat, or questions that don't trigger any skills. |
| **Preflight** | Budget Check | A preliminary check for memory headroom and context window limits before inference. |

### Routing Decision Flow

The following diagram illustrates how `AgentEngine` maps natural language inputs to specific code routes.

**Intent to Route Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Message"]
        Img["Image Attachment"]
        MultiSkill["'Add reminder and email'"]
        SingleSkill["'What is on my calendar?'"]
        ChitChat["'Hello'"]
    end

    subgraph "Code Entity Space (Agent/Engine/Router.swift)"
        DR["decideRoute()"]
        MSI["matchedSkillIds()"]
        SUTP["shouldUseToolingPrompt()"]
    end

    Input --> MSI
    Img -->|"requiresMultimodal"| DR
    MultiSkill -->|"count > 1"| DR
    SingleSkill -->|"count == 1"| DR
    ChitChat -->|"count == 0"| DR

    DR -->|"vlm"| VLM[VLM Path]
    DR -->|"planner"| Planner[Planner Subsystem]
    DR -->|"agent"| Agent[Agent Subsystem]
    DR -->|"light"| Light[Light Path]
```
Sources: [Agent/Engine/Router.swift:142-160](), [Agent/AgentEngine.swift:20-43]()

## Skill Trigger Matching

The `matchedSkillIds(for:)` function is the core of intent classification [Agent/Engine/Router.swift:20-59](). It is zero-hardcoded; it relies entirely on the `triggers` and `allowedTools` defined in the `SKILL.md` files of registered skills.

1.  **Keyword Matching**: It checks if the `normalizedQuestion` contains the skill name or its ID [Agent/Engine/Router.swift:27-32]().
2.  **Trigger Phrases**: It iterates through the `triggers` list in the skill's metadata [Agent/Engine/Router.swift:35-37]().
3.  **Tool Reference**: It checks if the user explicitly mentioned a tool name (e.g., "create-event") [Agent/Engine/Router.swift:38-40]().

Sources: [Agent/Engine/Router.swift:20-46]()

## Sticky Routing & Semantic Boundaries

To support natural multi-turn conversations (e.g., User: "Check my calendar", Assistant: "You have one event", User: "Delete it"), PhoneClaw implements **Sticky Routing** [Agent/Engine/Router.swift:15-19]().

### `recentActiveSkillId()`
If a user message contains no explicit triggers, the engine scans the recent history for an "active" skill context using `recentActiveSkillId()` [Agent/Engine/Router.swift:81-112]().

*   **Semantic Boundary**: The scan only looks back until it hits the *previous* user message. This ensures that the context is limited to the immediate prior turn and does not bleed over from unrelated topics earlier in the session [Agent/Engine/Router.swift:85-88]().
*   **Anchor Points**: It searches for messages with the `.skillResult`, `.system`, or `.assistant` roles that contain a `skillName` tag [Agent/Engine/Router.swift:95-98]().
*   **Device Skill Restriction**: Only `type: device` skills (like Calendar or Reminders) participate in sticky routing. Content-transformation skills (like Translate) are excluded to prevent "pollution" of subsequent chit-chat [Agent/Engine/Router.swift:76-78]().

**Sticky Routing Logic**
```mermaid
sequenceDiagram
    participant U as User
    participant AE as AgentEngine (Router.swift)
    participant SR as SkillRegistry

    U->>AE: "What's on my calendar?"
    Note over AE: matchedSkillIds matches "calendar"
    AE->>U: [Shows Calendar Card]
    
    U->>AE: "Delete the second one"
    AE->>AE: matchedSkillIds is EMPTY
    AE->>AE: call recentActiveSkillId()
    AE->>AE: Scan back to last User turn
    AE->>SR: canonicalSkillId(for: "calendar")
    SR-->>AE: "calendar"
    AE->>AE: Sticky Match Found: "calendar"
    Note over AE: Route to Agent (not Light)
```
Sources: [Agent/Engine/Router.swift:48-59](), [Agent/Engine/Router.swift:81-112]()

## Implementation Details

### Data Flow in `processInput`
The routing logic is executed at the beginning of the `processInput` pipeline in `AgentEngine`.

1.  **Normalization**: The input string is lowercased and trimmed [Agent/Engine/Router.swift:21]().
2.  **Skill Discovery**: `matchedSkillIds` returns a unique list of potential skills [Agent/Engine/Router.swift:58]().
3.  **Flag Setting**:
    *   `shouldUsePlanner`: `matchedSkillIds.count > 1`
    *   `shouldUseFullAgentPrompt`: `matchedSkillIds.count == 1`
4.  **Route Execution**: The engine selects the `PromptBuilder` and inference parameters based on the route string returned by `decideRoute` [Agent/Engine/Router.swift:151-160]().

### Canonical Skill Selection
When the LLM (specifically the Planner) returns a raw string identifying a skill or tool, `canonicalSkillSelectionEntry` [Agent/Engine/Router.swift:114-138]() is used to resolve it back to a valid `skillId`. It handles:
*   Direct Skill IDs [Agent/Engine/Router.swift:118-121]().
*   Tool names with underscores/hyphens normalization [Agent/Engine/Router.swift:123-128]().
*   Mapping tool names back to their parent skill [Agent/Engine/Router.swift:130-135]().

Sources: [Agent/Engine/Router.swift:114-138](), [Agent/AgentEngine.swift:203-210]()

---

# Page: Planner: Multi-Skill Orchestration

# Planner: Multi-Skill Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/Planner.swift](Agent/Engine/Planner.swift)

</details>



The Planner is a high-level orchestration subsystem within the `AgentEngine` responsible for decomposing complex, multi-step user requests into a structured `ExecutionPlan`. Unlike the single-turn `Light` route or the direct tool-calling `Agent` route, the Planner uses a multi-stage LLM pipeline to select necessary skills, sequence dependencies, and synthesize a final answer from multiple tool outputs.

## Multi-Stage Planning Workflow

The Planner operates through a series of discrete LLM calls and validation steps to ensure reliability and prevent "hallucinated" tool usage.

### 1. Skill Selection
The engine first identifies which skills are relevant to the user's goal. It filters available skills based on the `candidateSkillIds` provided by the router and the global `skillEntries` registry [Agent/Engine/Planner.swift:40-47](). The LLM returns a `SkillSelection` object containing the goal and required skill IDs [Agent/Engine/Planner.swift:20-24]().

### 2. Plan Generation & Validation
Once skills are selected, the Planner generates an `ExecutionPlan` consisting of multiple `ExecutionPlanStep` objects [Agent/Engine/Planner.swift:6-18](). Each step defines:
*   `skill`: The target skill (e.g., "Calendar").
*   `tool`: The specific function to call (e.g., "create_event").
*   `dependsOn`: A list of IDs for previous steps whose output is required for this step [Agent/Engine/Planner.swift:6-12]().

The `validateExecutionPlan` function enforces strict constraints:
*   Maximum of 4 steps per plan [Agent/Engine/Planner.swift:185]().
*   Maximum of 3 unique skills per plan [Agent/Engine/Planner.swift:195]().
*   Circular dependency detection and ID uniqueness [Agent/Engine/Planner.swift:191-205]().

### 3. Step Execution Loop
The Planner iterates through steps, resolving dependencies by injecting results from previous steps into the prompt for the current step. It uses the `ToolChain` to execute the actual Swift handlers for each tool.

### 4. Answer Synthesis
After all steps are completed (or a failure occurs), the results are aggregated into an `ExecutedPlanStep` collection and passed back to the LLM to synthesize a natural language response [Agent/Engine/Planner.swift:26-30]().

## Architectural Overview

The following diagram illustrates the flow from a natural language request to the internal code entities that manage the planning lifecycle.

### Natural Language to Execution Plan
```mermaid
graph TD
    UserRequest["User Request (e.g., 'Check my schedule and email Bob')"] --> AgentEngine["AgentEngine.processInput()"]
    AgentEngine --> RouteDecider["AgentEngine.decideRoute()"]
    RouteDecider -- "Route: .planner" --> PlannerLogic["Planner Logic (Agent/Engine/Planner.swift)"]
    
    subgraph "Planning Phase"
        PlannerLogic --> SkillSel["SkillSelection (LLM Call)"]
        SkillSel --> ValidateSel["validateSkillSelection()"]
        ValidateSel --> ExecPlan["ExecutionPlan (LLM Call)"]
        ExecPlan --> ValidatePlan["validateExecutionPlan()"]
    end

    subgraph "Execution Phase"
        ValidatePlan --> StepLoop["Step Execution Loop"]
        StepLoop --> ToolChain["ToolChain.execute()"]
        ToolChain --> ToolRegistry["ToolRegistry.lookup()"]
    end

    StepLoop --> Synthesis["Answer Synthesis (LLM Call)"]
    Synthesis --> FinalOutput["Final Assistant Response"]
```
**Sources:** [Agent/Engine/Planner.swift:102-210](), [Agent/AgentEngine.swift:203-215]()

## Data Structures

The Planner relies on internal structs to maintain state throughout the multi-turn execution process.

| Struct | Purpose | Key Fields |
| :--- | :--- | :--- |
| `ExecutionPlanStep` | Defines a single atomic action. | `id`, `skill`, `tool`, `dependsOn` |
| `ExecutionPlan` | The full sequence of steps to reach a goal. | `goal`, `steps`, `needsClarification` |
| `SkillSelection` | The initial mapping of intent to skills. | `requiredSkills`, `goal` |
| `ExecutedPlanStep` | Result of a completed step. | `toolResult`, `toolResultSummary` |

**Sources:** [Agent/Engine/Planner.swift:6-30]()

## Implementation Details

### Dependency Resolution
The Planner ensures that steps are executed in an order that satisfies the `dependsOn` requirements. If a step depends on `step_1`, the output of `step_1` is retrieved from the conversation history and provided as context to the LLM when generating arguments for the current step.

### Skill Summary Construction
To help the LLM choose the right tools, `buildAvailableSkillsSummary` generates a formatted string of enabled skills and their descriptions. It can produce a `compact` version for prompt efficiency [Agent/Engine/Planner.swift:36-63]().

### Context Summarization
The `recentPlannerContextSummary` function extracts the last few `skillResult` messages from the `ChatSession` to provide the LLM with immediate context of what has already been accomplished [Agent/Engine/Planner.swift:65-98]().

## Execution Flow: Code Entity Space

This diagram maps the logical steps of the Planner to the specific functions and classes in the codebase.

```mermaid
sequenceDiagram
    participant AE as AgentEngine
    participant PL as Planner (Planner.swift)
    participant TC as ToolChain
    participant TR as ToolRegistry

    AE->>PL: parseSkillSelection(text)
    PL-->>AE: SkillSelection
    AE->>PL: validateSkillSelection(selection, candidates)
    
    Note over AE, PL: If valid, proceed to Planning
    
    AE->>PL: parseExecutionPlan(text)
    PL-->>AE: ExecutionPlan
    AE->>PL: validateExecutionPlan(plan, candidates)
    
    loop For Each Step in ExecutionPlan
        AE->>TC: execute(toolName, arguments)
        TC->>TR: getHandler(toolName)
        TR-->>TC: RegisteredTool
        TC-->>AE: CanonicalToolResult
    end
    
    AE->>AE: synthesizeFinalAnswer(allResults)
```
**Sources:** [Agent/Engine/Planner.swift:102-138](), [Agent/Engine/Planner.swift:175-210](), [Agent/AgentEngine.swift:110-118]()

## Error Handling and Clarification
The Planner includes a `needs_clarification` field in both `SkillSelection` and `ExecutionPlan` [Agent/Engine/Planner.swift:17, 23](). If the LLM determines that the user's request is ambiguous or missing required parameters (e.g., "Set a reminder" without a time), the Planner can halt execution and return the clarification string to the user instead of attempting to execute an incomplete plan [Agent/Engine/Planner.swift:144-150]().

**Sources:** [Agent/Engine/Planner.swift:140-183]()

---

# Page: Tool Chain & Tool Call Parsing

# Tool Chain & Tool Call Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/Engine/OutputCleaner.swift](Agent/Engine/OutputCleaner.swift)
- [Agent/Engine/ToolCallParser.swift](Agent/Engine/ToolCallParser.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)

</details>



The Tool Chain and Tool Call Parsing subsystem is responsible for bridging the gap between LLM-generated text and native Swift function execution. This process involves extracting structured JSON from raw model output, normalizing tool names to resolve hallucinations, validating arguments against strict contracts, and executing the underlying native handlers to produce a canonical result.

## Tool Call Extraction and Normalization

The `AgentEngine` uses a multi-stage parsing approach to ensure that tool calls are robustly extracted even if the LLM fails to provide perfectly formatted JSON.

### Parsing Flow
1.  **Raw Extraction**: `rawParseToolCalls(_:)` uses regular expressions to find content within `<tool_call>` tags or identify raw JSON blocks [Agent/Engine/ToolCallParser.swift:160-165]().
2.  **JSON Sanitization**: `parseJSONObject(_:)` attempts to strip Markdown code blocks (e.g., ` ```json `) and locate the first `{` and last `}` to isolate the JSON payload [Agent/Engine/ToolCallParser.swift:75-106]().
3.  **Name Normalization**: The `canonicalToolName(_:arguments:preferredSkillId:)` function handles common LLM errors, such as using underscores instead of hyphens or omitting skill-prefixed names. It also resolves aliases via the `ToolRegistry` [Agent/Engine/ToolCallParser.swift:7-34]().
4.  **White-list Validation**: Tools are checked against `protocolTools` (internal sentinels like `load_skill`) and the `toolRegistry`. Any tool not explicitly registered is dropped to prevent "hallucination penetration" [Agent/Engine/ToolCallParser.swift:145-158]().

### Data Flow: Text to Tool Call
The following diagram illustrates how raw LLM output is transformed into a validated tool call.

**Tool Call Parsing Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM Engine"
    participant AE as "AgentEngine (ToolCallParser)"
    participant TR as "ToolRegistry"
    participant SR as "SkillRegistry"

    LLM->>AE: Raw Text (with <tool_call>)
    AE->>AE: rawParseToolCalls()
    AE->>AE: parseJSONObject()
    AE->>TR: canonicalName(for: "raw_name")
    TR-->>AE: "canonical-name"
    AE->>SR: canonicalSkillId(for: preferredSkill)
    AE->>AE: normalizeLoadSkillArguments() (if load_skill)
    AE->>TR: find(name: "canonical-name")
    alt Tool Valid
        AE-->>AE: Return [(name, arguments)]
    else Tool Invalid/Unknown
        AE-->>AE: Drop Call / Log Warning
    end
```
Sources: [Agent/Engine/ToolCallParser.swift:160-184](), [Agent/Engine/ToolCallParser.swift:7-34](), [Agent/Engine/ToolCallParser.swift:108-143]()

## The Tool Execution Chain

The `ToolChain` manages the lifecycle of a tool execution, from argument extraction to result canonicalization.

### Single Skill Tool Extraction
When the agent is locked into a specific skill, it uses specialized prompts to extract arguments. The `extractToolCallForLoadedSkills` function orchestrates this by:
1.  Determining if the tool is parameterless (auto-call) [Agent/Engine/ToolChain.swift:42-64]().
2.  Building a `singleToolArgumentsPrompt` if only one tool is available [Agent/Engine/ToolChain.swift:97-106]().
3.  Handling "clarification" requests where the LLM determines it needs more info from the user before calling a tool [Agent/Engine/ToolChain.swift:111-114]().

### Canonical Tool Results
Every tool execution must return a `CanonicalToolResult`. This structure ensures that the LLM receives a consistent summary of the tool's outcome, while the UI receives structured data for rendering (e.g., skill cards).

| Property | Description |
| :--- | :--- |
| `summary` | A natural language summary of the result for the LLM to process. |
| `payload` | The raw JSON response from the native handler. |
| `isSuccess` | Boolean indicating if the operation completed without error. |

Sources: [Agent/Engine/ToolChain.swift:12-20](), [Agent/Engine/ToolChain.swift:78-123](), [Agent/Engine/ToolChain.swift:187-195]()

## Implementation Mapping

This diagram bridges the conceptual "Natural Language Space" of the LLM to the "Code Entity Space" within the `AgentEngine`.

**System Architecture: Tool Parsing & Execution**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["Raw LLM Response"] -- "contains JSON/Tags" --> B["tool_call"]
    end

    subgraph "Code Entity Space (Swift)"
        B --> C["AgentEngine.parseAllToolCalls()"]
        C --> D["ToolCallParser.swift"]
        D --> E["ToolRegistry.find()"]
        
        E -- "Validated" --> F["AgentEngine.executeToolChain()"]
        F --> G["RegisteredTool.executeCanonical()"]
        
        G --> H["Native Handlers (Calendar, etc.)"]
        H --> I["CanonicalToolResult"]
    end

    subgraph "Validation Logic"
        E -.-> J["RegisteredTool.parameters"]
        E -.-> K["RegisteredTool.requiredParameters"]
    end
```
Sources: [Agent/Engine/ToolCallParser.swift:164-184](), [Agent/Engine/ToolChain.swift:26-38](), [Agent/Engine/ToolChain.swift:187-195]()

## Output Cleaning and Safety

After tool execution or during streaming, the `OutputCleaner` extension filters the text to prevent internal logic from leaking into the UI.

### Key Cleaning Functions
-   **`looksLikeStructuredIntermediateOutput`**: Detects if the model is echoing JSON keys like `tool_name` or `final_answer` instead of speaking to the user [Agent/Engine/OutputCleaner.swift:7-58]().
-   **`looksLikePromptEcho`**: Identifies phrases from the system prompt (e.g., "根据已加载的 Skill") that the model might have accidentally repeated [Agent/Engine/OutputCleaner.swift:60-80]().
-   **`normalizeSafetyTruncation`**: Handles cases where the model's output is cut off due to safety filters or token limits, ensuring the UI displays a clean break or a warning icon (`⚠️`) [Agent/Engine/OutputCleaner.swift:96-112]().

### Sentence Boundary Detection
To avoid showing half-finished sentences when a response is truncated, `trimIncompleteTrailingBlock` uses `lastSentenceBoundary` to find the last punctuation mark (`。`, `！`, `?`, etc.) and trims the trailing fragment if it is within a specific character threshold [Agent/Engine/OutputCleaner.swift:114-147]().

Sources: [Agent/Engine/OutputCleaner.swift:84-92](), [Agent/Engine/OutputCleaner.swift:114-135](), [Agent/Engine/OutputCleaner.swift:137-147]()

---

# Page: Session & Conversation Management

# Session & Conversation Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/Engine/ChatAttachments.swift](Agent/Engine/ChatAttachments.swift)
- [Agent/Engine/ChatMessage.swift](Agent/Engine/ChatMessage.swift)
- [Agent/Engine/SessionStore.swift](Agent/Engine/SessionStore.swift)

</details>



The session management system in PhoneClaw handles the persistence, retrieval, and summarization of user conversations. It ensures that multimodal chat history (including text, images, and audio) is reliably stored on disk, indexed for quick access in the UI, and managed efficiently to survive app restarts.

## Data Models

The core of the conversation system is built around three primary structures: `ChatMessage`, `ChatSessionRecord`, and `ChatSessionSummary`.

### ChatMessage
Represents a single turn in a conversation. It supports multiple roles (`user`, `assistant`, `system`, `skillResult`) and carries multimodal attachments.
*   **Images**: Stored as `ChatImageAttachment`, which handles resizing to a maximum dimension of 1024px and JPEG compression [Agent/Engine/ChatAttachments.swift:7-11]().
*   **Audio**: Stored as `ChatAudioAttachment`, which includes WAV data and a generated waveform for UI rendering [Agent/Engine/ChatAttachments.swift:90-95]().

### ChatSessionRecord
The full representation of a session as saved to disk. It contains the session metadata and the complete array of `ChatMessage` objects [Agent/Engine/SessionStore.swift:5-11]().

### ChatSessionSummary
A lightweight structure used for the session list UI. It contains the title, a short preview, and the last update timestamp [Agent/Engine/ChatMessage.swift:46-51]().

**Sources:** [Agent/Engine/ChatMessage.swift:3-51](), [Agent/Engine/ChatAttachments.swift:7-129](), [Agent/Engine/SessionStore.swift:5-11]()

---

## Storage Architecture & Directory Layout

PhoneClaw uses a flat-file JSON storage strategy. Each session is stored in its own file, named by its UUID, while a global `index.json` maintains the list of summaries for fast loading.

### Directory Structure
Sessions are stored in the Application Support directory under a `sessions/` subdirectory [Agent/Engine/SessionStore.swift:198-201]().

| File / Directory | Description |
| :--- | :--- |
| `sessions/` | Root directory for all session data. |
| `sessions/index.json` | A JSON array of `ChatSessionSummary` objects. |
| `sessions/{UUID}.json` | The full `ChatSessionRecord` for a specific session. |

### Data Flow: Persistence and Indexing

The following diagram illustrates how the `AgentEngine` transitions from in-memory state to disk persistence.

**Session Persistence Flow**
```mermaid
graph TD
    subgraph "In-Memory (AgentEngine)"
        "messages"["messages: [ChatMessage]"]
        "currID"["currentSessionID: UUID"]
    end

    subgraph "Persistence Logic"
        "makeSummary"["makeSessionSummary()"]
        "createRecord"["ChatSessionRecord"]
        "jsonEnc"["JSONEncoder (ISO8601)"]
    end

    subgraph "Disk (File System)"
        "indexFile"["index.json"]
        "sessionFile"["{UUID}.json"]
    end

    "messages" --> "makeSummary"
    "currID" --> "makeSummary"
    "messages" --> "createRecord"
    "makeSummary" --> "createRecord"
    
    "createRecord" --> "jsonEnc"
    "jsonEnc" -->|"atomic write"| "sessionFile"
    "makeSummary" -->|"persistSessionsIndex()"| "indexFile"
```
**Sources:** [Agent/Engine/SessionStore.swift:27-57](), [Agent/Engine/SessionStore.swift:176-186](), [Agent/Engine/SessionStore.swift:204-205]()

---

## Session Lifecycle Management

### Starting and Loading Sessions
When the app starts, `AgentEngine` calls `loadPersistedSessions()` [Agent/Engine/SessionStore.swift:61]().
1.  It attempts to load the `index.json` to populate `sessionSummaries` [Agent/Engine/SessionStore.swift:68]().
2.  It restores the `currentSessionID` from `UserDefaults` [Agent/Engine/SessionStore.swift:87]().
3.  If a record exists for that ID, it loads the messages; otherwise, it falls back to the most recent session or creates a new one [Agent/Engine/SessionStore.swift:70-95]().

### Scheduled Saving
To prevent performance degradation during active generation, saving is debounced. `scheduleSessionSave()` cancels any pending save task and schedules a new one with a 350ms delay [Agent/Engine/SessionStore.swift:17-25](). This ensures that disk I/O occurs only after a burst of activity (like streaming tokens) has paused.

### Automatic Summarization
The system automatically generates titles and previews via `makeSessionSummary()` [Agent/Engine/SessionStore.swift:108]():
*   **Title**: Derived from the first user message (up to 24 characters) [Agent/Engine/SessionStore.swift:129-134]().
*   **Preview**: Derived from the last meaningful message (up to 80 characters) [Agent/Engine/SessionStore.swift:147-152]().
*   **Multimodal Fallbacks**: If the message contains only attachments, titles like "Image & Voice Chat" are used [Agent/Engine/SessionStore.swift:135-143]().

**Sources:** [Agent/Engine/SessionStore.swift:17-104](), [Agent/Engine/SessionStore.swift:108-163]()

---

## Multimodal Attachment Handling

Attachments are processed and stored alongside text content.

### Image Processing
The `ChatImageAttachment` initializer performs several normalization steps [Agent/Engine/ChatAttachments.swift:21-37]():
1.  **Downscaling**: Images are resized so the longest side does not exceed 1024px using `UIGraphicsImageRenderer` [Agent/Engine/ChatAttachments.swift:40-60]().
2.  **Compression**: Images are converted to JPEG with a compression quality of 0.78 to balance detail and storage size [Agent/Engine/ChatAttachments.swift:11-24]().

### Audio Processing
The `ChatAudioAttachment` handles raw PCM data conversion [Agent/Engine/ChatAttachments.swift:111-129]():
1.  **WAV Construction**: Converts `[Float]` PCM samples to 16-bit linear PCM WAV format [Agent/Engine/ChatAttachments.swift:167-204]().
2.  **Waveform Generation**: Samples the PCM data into 36 "buckets" representing peak amplitudes for visual rendering in the chat UI [Agent/Engine/ChatAttachments.swift:139-165]().

**Sources:** [Agent/Engine/ChatAttachments.swift:10-88](), [Agent/Engine/ChatAttachments.swift:139-204]()

---

## Implementation Reference

The following diagram maps the logical operations of session management to the specific functions within `AgentEngine`.

**Code Entity Mapping: Session Management**
```mermaid
classDiagram
    class AgentEngine {
        +UUID currentSessionID
        +Array messages
        +Array sessionSummaries
        +loadPersistedSessions()
        +scheduleSessionSave()
        +saveCurrentSession()
        +makeSessionSummary()
        +persistSessionsIndex()
    }

    class ChatSessionRecord {
        +UUID id
        +String title
        +Array messages
    }

    class SessionStore_Swift {
        <<file>>
        ensureSessionsDirectory()
        sessionFileURL()
        sessionsIndexURL()
    }

    AgentEngine ..> ChatSessionRecord : encodes/decodes
    AgentEngine ..> SessionStore_Swift : uses for paths
    AgentEngine --> ChatMessage : manages
```
**Sources:** [Agent/Engine/SessionStore.swift:5-11](), [Agent/Engine/SessionStore.swift:13-205](), [Agent/Engine/ChatMessage.swift:3-11]()

---

# Page: Output Cleaning & Safety

# Output Cleaning & Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/OutputCleaner.swift](Agent/Engine/OutputCleaner.swift)

</details>



The **Output Cleaning & Safety** pipeline in PhoneClaw serves as a post-processing layer that transforms raw Large Language Model (LLM) responses into user-friendly chat messages. Its primary responsibilities include stripping internal tool-call JSON, removing prompt echoes (where the model repeats its instructions), and normalizing text when safety truncations occur due to context limits.

## Overview and Data Flow

The pipeline operates within the `AgentEngine` and relies on the `OutputSanitizer` utility to perform structural stripping. It ensures that internal "thinking" processes or structured data intended for the `ToolChain` do not leak into the final user interface.

### Output Processing Pipeline

The following diagram illustrates how raw text from the `InferenceService` is transformed before reaching the `ResponseUI`.

**Diagram: Output Cleaning Data Flow**
```mermaid
graph TD
    subgraph "LLM Inference Space"
        A["LLM Raw Stream"] --> B["AgentEngine.processStream()"]
    end

    subgraph "Output Cleaning Space"
        B --> C["OutputSanitizer.sanitize()"]
        C --> D["AgentEngine.normalizeSafetyTruncation()"]
        D --> E["AgentEngine.trimIncompleteTrailingBlock()"]
    end

    subgraph "Natural Language Space (UI)"
        E --> F["ChatMessage.content"]
        F --> G["ResponseUI / MarkdownView"]
    end

    subgraph "Code Entity Space"
        B1["Agent/AgentEngine.swift"]
        C1["Agent/Engine/OutputCleaner.swift"]
        C2["Shared/OutputSanitizer.swift"]
    end

    B -.-> B1
    C -.-> C1
    C -.-> C2
```
**Sources:** [Agent/Engine/OutputCleaner.swift:84-92](), [Agent/AgentEngine.swift:203-210]()

---

## Structural Cleaning

PhoneClaw uses heuristics to identify and remove content that looks like internal system logic rather than natural language.

### Structured Intermediate Output Detection
The function `looksLikeStructuredIntermediateOutput` identifies if the LLM is outputting JSON fragments or tool-related blocks instead of a final answer. It checks for:
*   Markdown code blocks starting with ` ```json ` [Agent/Engine/OutputCleaner.swift:11-13]().
*   Regex patterns matching JSON keys (e.g., `"key":`) [Agent/Engine/OutputCleaner.swift:15-26]().
*   Suspicious internal fragments like `tool_name`, `result_for_user_name`, or `arguments_for_tool_no_skill` [Agent/Engine/OutputCleaner.swift:28-38]().
*   Specific dictionary keys such as `final_answer`, `tool_call`, or `next_action` [Agent/Engine/OutputCleaner.swift:50-55]().

### Prompt Echo Detection
The `looksLikePromptEcho` function prevents the model from repeating its system instructions to the user. It triggers if the response contains phrases found in the system prompt, such as:
*   "根据已加载的 Skill" (Based on loaded skills)
*   "不要将任何关于工具、系统或该请求的描述变成 Markdown 代码"
*   Technical placeholders like `package_name` or `text_for_user` [Agent/Engine/OutputCleaner.swift:68-80]().

**Sources:** [Agent/Engine/OutputCleaner.swift:7-80]()

---

## Safety Truncation & Normalization

When an LLM response is truncated due to token limits (e.g., hitting the `maxTokens` budget), the engine often appends a safety warning. The cleaning pipeline ensures this truncation doesn't leave the user with a broken sentence followed by a warning.

### Truncation Logic
The `normalizeSafetyTruncation` function identifies the `> ⚠️ ` warning marker [Agent/Engine/OutputCleaner.swift:96-100](). If a warning is present, it attempts to trim the preceding text to the last complete sentence or paragraph to maintain readability.

### Sentence Boundary Detection
The system looks for sentence endings (`。`, `！`, `？`, `.`, `!`, `?`) to find a logical stopping point [Agent/Engine/OutputCleaner.swift:137-147](). 

| Feature | Logic | Threshold |
| :--- | :--- | :--- |
| **Paragraph Trimming** | Trims to last `\n\n` if the trailing fragment is short. | ≤ 280 chars [Agent/Engine/OutputCleaner.swift:118-123]() |
| **Sentence Trimming** | Trims to last punctuation if the trailing fragment is short. | ≤ 220 chars [Agent/Engine/OutputCleaner.swift:126-132]() |

**Sources:** [Agent/Engine/OutputCleaner.swift:96-147]()

---

## Implementation Details

The cleaning logic is split between streaming updates (for real-time UI) and final processing.

### Key Functions
*   **`cleanOutputStreaming(_:)`**: Used during the inference loop. It applies `OutputSanitizer.sanitize` with `.chatUI` mode and performs safety normalization [Agent/Engine/OutputCleaner.swift:84-87]().
*   **`cleanOutput(_:)`**: Used once the inference is complete. It performs a final sanitization pass to ensure no trailing structural markers remain [Agent/Engine/OutputCleaner.swift:89-92]().

### Integration with AgentEngine
The `AgentEngine` utilizes these cleaners within its main processing loops. The following diagram shows the relationship between the `AgentEngine` state and the cleaning utilities.

**Diagram: Cleaner Integration**
```mermaid
classDiagram
    class AgentEngine {
        +cleanOutput(text: String) String
        +cleanOutputStreaming(text: String) String
        -normalizeSafetyTruncation(text: String) String
    }
    class OutputSanitizer {
        <<Utility>>
        +sanitize(text: String, mode: SanitizeMode)
        +sanitizeFinal(text: String, mode: SanitizeMode)
    }
    class ModelConfig {
        +maxTokens: Int
        +enableThinking: Bool
    }

    AgentEngine ..> OutputSanitizer : "uses"
    AgentEngine --> ModelConfig : "reads limits"
```
**Sources:** [Agent/AgentEngine.swift:21-43](), [Agent/Engine/OutputCleaner.swift:3-5]()

### Summary of Sanitization Rules
| Pattern Type | Action | Code Reference |
| :--- | :--- | :--- |
| Internal JSON | Stripped | [Agent/Engine/OutputCleaner.swift:11-26]() |
| Thinking Blocks | Hidden/Stripped | [Agent/Engine/OutputCleaner.swift:50-55]() |
| Prompt Echoes | Entire response rejected/cleaned | [Agent/Engine/OutputCleaner.swift:60-80]() |
| Incomplete Sentences | Trimmed (if near truncation) | [Agent/Engine/OutputCleaner.swift:114-135]() |

**Sources:** [Agent/Engine/OutputCleaner.swift:1-150]()

---

# Page: LLM Inference Layer

# LLM Inference Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/Core/InferenceService.swift](LLM/Core/InferenceService.swift)
- [LLM/Core/LLMTypes.swift](LLM/Core/LLMTypes.swift)
- [LLM/Core/RuntimePolicy.swift](LLM/Core/RuntimePolicy.swift)
- [LLM/LLMEngine.swift](LLM/LLMEngine.swift)

</details>



The LLM Inference Layer is the foundational subsystem responsible for executing large language models on-device. It provides a backend-neutral abstraction that allows the higher-level [Agent Engine](#2) and [Live Mode (Real-Time Voice & Camera)](#5) to interact with different inference frameworks without coupled dependencies.

The layer supports text-only, multimodal (vision and audio), and real-time streaming inference. It currently supports two primary backends: **LiteRT** for production iOS performance and **MLX** for macOS development and research.

## Inference Abstraction

The architecture relies on a strict separation between the "Natural Language Space" (where prompts are built) and the "Inference Space" (where tokens are generated). This is achieved through the `InferenceService` protocol.

### InferenceService Protocol
The `InferenceService` protocol [LLM/Core/InferenceService.swift:31-159]() is the primary entry point for all model interactions. It abstracts away framework-specific details like KV cache management, session state, and hardware acceleration.

| Feature | Description |
| :--- | :--- |
| **Lifecycle** | `load(modelID:)`, `unload()`, and `cancel()` manage the model's memory footprint [LLM/Core/InferenceService.swift:36-42](). |
| **Generation** | Supports standard `generate`, `generateMultimodal`, and `generateLive` paths [LLM/Core/InferenceService.swift:58-94](). |
| **KV Cache** | Optional support for persistent sessions and KV cache reuse via `kvSessionActive` and `resetKVSession()` [LLM/Core/InferenceService.swift:120-140](). |
| **State** | Provides `@Observable` properties for `isLoaded`, `isGenerating`, and `statusMessage` [LLM/Core/InferenceService.swift:99-108](). |

### Core Data Types
To maintain backend neutrality, all parameters use value types defined in `LLMTypes.swift`.
- `AudioInput`: Encapsulates raw PCM samples or WAV data for multimodal processing [LLM/Core/LLMTypes.swift:17-30]().
- `InferenceStats`: Tracks performance metrics like Time to First Token (TTFT) and throughput [LLM/Core/LLMTypes.swift:101-110]().
- `PromptPlan`: Describes how a prompt should be handled (e.g., whether to reuse KV cache) [LLM/Core/LLMTypes.swift:187-207]().

**Sources:** [LLM/Core/InferenceService.swift:31-159](), [LLM/Core/LLMTypes.swift:1-110]()

## Inference Architecture

The following diagram illustrates how the abstract `InferenceService` bridges the high-level orchestration to the concrete hardware-accelerated backends.

### System-to-Code Mapping: Inference Flow
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Engine)"
        A["AgentEngine"] -- "calls" --> B["InferenceService"]
        P["PromptBuilder"] -- "prepares" --> PL["PromptPlan"]
    end

    subgraph "Inference Abstraction (Core)"
        B["InferenceService (Protocol)"]
        LTB["LiteRTBackend"] -. "implements" .-> B
        MLX["MLXLocalLLMService"] -. "implements" .-> B
    end

    subgraph "Code Entity Space (Backends)"
        LTB -- "wraps" --> PLE["PhoneClawEngine (Swift Package)"]
        PLE -- "FFI" --> CLT["CLiteRTLM (C API)"]
        
        MLX -- "uses" --> IK["InferenceKit"]
        IK -- "executes" --> MXS["mlx-swift"]
    end

    subgraph "Hardware"
        CLT -- "Metal/CPU" --> GPU["iOS GPU/NPU"]
        MXS -- "Metal" --> MGPU["Apple Silicon GPU"]
    end
```
**Sources:** [LLM/Core/InferenceService.swift:31-159](), [LLM/LLMEngine.swift:8-21]()

## Concrete Backends

### LiteRT Backend (Primary iOS Path)
The `LiteRTBackend` is the production-grade implementation for iOS. It utilizes Google's LiteRT-LM (formerly TFLite) to provide highly optimized inference with support for GPU acceleration and advanced KV cache reuse. It handles switching between `textOnly` and `multimodal` modes to manage the ~800MB memory overhead of vision/audio encoders.

For details, see [LiteRT Backend (Primary iOS Path)](#3.1).

### MLX Backend (macOS / Development Path)
The `MLXLocalLLMService` provides a backend for Apple Silicon GPUs using the MLX framework. This is primarily used for macOS development and testing the Gemma 4 multimodal model. It includes a custom implementation of the language, vision, and audio towers.

For details, see [MLX Backend (macOS / Development Path)](#3.2).

**Sources:** [LLM/Core/InferenceService.swift:65-66](), [LLM/LLMEngine.swift:8-21]()

## Runtime Policy & Safety

Inference is governed by a `RuntimePolicy` that ensures the app does not exceed device memory limits (OOM).

- **Headroom Monitoring**: The system queries `safeHistoryDepth(headroomMB:)` to truncate conversation history based on available RAM [LLM/Core/RuntimePolicy.swift:27-33]().
- **Memory Floor**: If `headroomMB` falls below `headroomFloorMB`, inference is terminated to prevent system-level termination [LLM/Core/RuntimePolicy.swift:41-41]().
- **Capability Gating**: Higher-level features (like Live Mode or Structured Planning) are only enabled if the model reports the required `ModelCapabilities` [LLM/Core/RuntimePolicy.swift:44-54]().

### Model Capability Mapping
```mermaid
graph LR
    M["ModelDescriptor"] --> C["ModelCapabilities"]
    C -->|"supportsVision"| V["VLM Route"]
    C -->|"supportsLive"| L["Live Mode"]
    C -->|"supportsThinking"| T["Thinking UI"]
    
    subgraph "RuntimePolicy Logic"
        RP["RuntimePolicy"]
        RP -- "maxOutputTokens" --> S["Sampling Config"]
        RP -- "safeHistoryDepth" --> H["History Trimming"]
    end
```
**Sources:** [LLM/Core/RuntimePolicy.swift:11-54](), [LLM/Core/LLMTypes.swift:230-235]()

## Related Components

- **[Model Catalog & Installation](#3.3)**: Manages the downloading and tracking of model files (`.litertlm` or MLX directories).
- **[Prompt Builder & Locale](#3.4)**: Responsible for formatting the raw strings and turn markers (e.g., `<|turn>user\n...<turn|>`) that the `InferenceService` consumes.
- **[Gemma 4 Model Architecture (MLX)](#3.2.1)**: Deep dive into the transformer implementation for the MLX backend.

**Sources:** [LLM/Core/LLMTypes.swift:220-225](), [LLM/Core/InferenceService.swift:55-57]()

---

# Page: LiteRT Backend (Primary iOS Path)

# LiteRT Backend (Primary iOS Path)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/Backends/LiteRT/AudioBypassTest.swift](LLM/Backends/LiteRT/AudioBypassTest.swift)
- [LLM/Backends/LiteRT/LiteRTBackend.swift](LLM/Backends/LiteRT/LiteRTBackend.swift)
- [LLM/Backends/LiteRT/LiteRTCatalog.swift](LLM/Backends/LiteRT/LiteRTCatalog.swift)

</details>



The LiteRT Backend is the primary on-device inference path for PhoneClaw on iOS. It utilizes the **Google LiteRT-LM** (formerly TFLite) framework to execute large language models (LLMs) and multimodal models (Gemma 4). This backend is optimized for mobile performance, featuring KV cache reuse to minimize Time-to-First-Token (TTFT) and a lazy loading mechanism for multimodal encoders to manage memory constraints on iOS devices.

### Architecture Overview

The backend is centered around the `LiteRTBackend` class, which implements the `InferenceService` protocol. It wraps the `LiteRTLMEngine` provided by the `PhoneClawEngine` Swift package.

#### Key Components
*   **LiteRTBackend**: The high-level coordinator that manages model lifecycle, session state, and sampling configurations [LLM/Backends/LiteRT/LiteRTBackend.swift:22-23]().
*   **LiteRTLMEngine**: The low-level engine (from `PhoneClawEngine`) that interfaces with the LiteRT runtime [LLM/Backends/LiteRT/LiteRTBackend.swift:69]().
*   **EngineMode**: A state-driven mechanism to toggle between `textOnly` and `multimodal` capabilities to optimize memory usage [LLM/Backends/LiteRT/LiteRTBackend.swift:53-56]().
*   **LiteRTCatalog**: Manages the registry of available LiteRT models and tracks which model is currently loaded [LLM/Backends/LiteRT/LiteRTCatalog.swift:9-10]().

### Data Flow: Inference Request

The following diagram illustrates how a request flows through the `LiteRTBackend` to the underlying engine.

**LiteRT Inference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt / Images / Audio"]
    end

    subgraph "Code Entity Space: LiteRTBackend"
        B["generateStreaming(prompt:history:)"]
        C["generateMultimodal(prompt:images:audio:)"]
        D{"EngineMode Check"}
        E["load(modelID:mode:)"]
        F["LiteRTLMEngine.generate()"]
        G["LiteRTLMEngine.multimodal()"]
    end

    A --> B
    A --> C
    B --> D
    C --> D
    D -- "Mode Mismatch" --> E
    D -- "Text Request" --> F
    D -- "Multimodal Request" --> G
    F --> H["Streamed Text Chunks"]
    G --> H
```
Sources: [LLM/Backends/LiteRT/LiteRTBackend.swift:153-157](), [LLM/Backends/LiteRT/LiteRTBackend.swift:234-240](), [LLM/Backends/LiteRT/LiteRTBackend.swift:458-465]()

### Engine Modes and Memory Management

To avoid Out-of-Memory (OOM) issues on iOS, particularly with 4B parameter models, the backend uses a "Lazy Multimodal Loading" strategy [LLM/Backends/LiteRT/LiteRTBackend.swift:39-56]().

| Mode | Vision Encoder (SigLIP) | Audio Encoder (USM) | Memory Impact | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| `.textOnly` | Not Loaded | Not Loaded | ~800 MB Saved | Standard Chat / Tools |
| `.multimodal` | GPU Loaded | CPU Loaded | High | Live Mode / Image Analysis |

The backend defaults to `textOnly`. Upon receiving the first multimodal request, it performs a "sticky" upgrade to `multimodal` mode, which involves an engine reload (~6-7 seconds) [LLM/Backends/LiteRT/LiteRTBackend.swift:51-56]().

### KV Cache Reuse

The `LiteRTBackend` implements persistent sessions to reduce TTFT. Instead of re-processing the entire conversation history for every turn, it uses `openSession()` to maintain a KV cache [LLM/Backends/LiteRT/LiteRTBackend.swift:11-16]().

1.  **First Turn**: The backend sends the full prompt. `sessionHasContext` is set to `true` [LLM/Backends/LiteRT/LiteRTBackend.swift:78]().
2.  **Subsequent Turns**: The backend calculates a "delta" (the new user message) and sends only this increment to the engine [LLM/Backends/LiteRT/LiteRTBackend.swift:15-16]().
3.  **Result**: TTFT is reduced from ~15-20 seconds to ~1-2 seconds on typical iOS hardware [LLM/Backends/LiteRT/LiteRTBackend.swift:16]().

### Implementation Details

#### Sampling Configuration
The backend allows fine-tuning of the generation process via standard LLM parameters:
*   `samplingTopK`: Default 40 [LLM/Backends/LiteRT/LiteRTBackend.swift:34]().
*   `samplingTopP`: Default 0.95 [LLM/Backends/LiteRT/LiteRTBackend.swift:35]().
*   `samplingTemperature`: Default 1.0 [LLM/Backends/LiteRT/LiteRTBackend.swift:36]().

#### Backend Selection (CPU vs GPU)
Users can select the preferred backend for the language model portion. While the vision encoder usually runs on GPU, the LM can run on CPU to save memory on devices with limited RAM (e.g., those using Sideloadly with lower memory limits) [LLM/Backends/LiteRT/LiteRTBackend.swift:61-64]().

**Backend Component Relationships**
```mermaid
classDiagram
    class InferenceService {
        <<interface>>
        +load(modelID)
        +generateStreaming(prompt)
    }
    class LiteRTBackend {
        -LiteRTLMEngine engine
        -EngineMode currentEngineMode
        -Bool kvSessionActive
        +setPreferredBackend(string)
    }
    class LiteRTLMEngine {
        <<PhoneClawEngine>>
        +load()
        +generate()
        +multimodal()
        +audioStreaming()
    }
    class LiteRTCatalog {
        +selectedModel: ModelDescriptor
        +capabilities(modelID)
    }

    InferenceService <|-- LiteRTBackend
    LiteRTBackend *-- LiteRTLMEngine
    LiteRTBackend ..> LiteRTCatalog : syncs load state
```
Sources: [LLM/Backends/LiteRT/LiteRTBackend.swift:22-23](), [LLM/Backends/LiteRT/LiteRTBackend.swift:69](), [LLM/Backends/LiteRT/LiteRTCatalog.swift:9-10]()

### Testing and Debugging
A specialized `AudioBypassTest` utility exists to verify the raw performance of the LiteRT engine's audio processing outside of the main application pipeline [LLM/Backends/LiteRT/AudioBypassTest.swift:7-11](). This tool compares non-streaming (`engine.audio()`) vs streaming (`engine.audioStreaming()`) output to diagnose potential chunk loss in the callback layer [LLM/Backends/LiteRT/AudioBypassTest.swift:10-11]().

Sources:
* `LLM/Backends/LiteRT/LiteRTBackend.swift`
* `LLM/Backends/LiteRT/LiteRTCatalog.swift`
* `LLM/Backends/LiteRT/AudioBypassTest.swift`

---

# Page: MLX Backend (macOS / Development Path)

# MLX Backend (macOS / Development Path)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/MLX/Core/BundledModel.swift](LLM/MLX/Core/BundledModel.swift)
- [LLM/MLX/Core/GPULifecycle.swift](LLM/MLX/Core/GPULifecycle.swift)
- [LLM/MLX/Core/MLXTokenizersLoader.swift](LLM/MLX/Core/MLXTokenizersLoader.swift)
- [LLM/MLX/Core/MemoryStats.swift](LLM/MLX/Core/MemoryStats.swift)
- [LLM/MLX/Core/MinTokenEOSGuard.swift](LLM/MLX/Core/MinTokenEOSGuard.swift)
- [LLM/MLX/Core/RuntimeBudgets.swift](LLM/MLX/Core/RuntimeBudgets.swift)
- [LLM/MLX/MLXLocalLLMService+KVReuse.swift](LLM/MLX/MLXLocalLLMService+KVReuse.swift)
- [LLM/MLX/MLXLocalLLMService.swift](LLM/MLX/MLXLocalLLMService.swift)

</details>



The MLX backend provides a high-performance Metal-accelerated inference path for macOS and iOS devices. It is the primary environment for development, rapid prototyping of new model architectures, and running the most capable multimodal models like Gemma 4.

The backend is centered around the `MLXLocalLLMService` class [LLM/MLX/MLXLocalLLMService.swift:40-40](), which implements the `LLMEngine` and `InferenceService` protocols. Unlike the LiteRT backend, this implementation leverages the MLX framework's native Swift bindings to execute computation directly on the GPU with no CPU fallback [LLM/MLX/MLXLocalLLMService.swift:38-38]().

### Core Components and Lifecycle

The MLX backend manages the full lifecycle of the model, from loading weights and tokenizers to handling GPU execution constraints.

*   **GPU Lifecycle Management**: On iOS, the system prohibits Metal compute in the background. `MLXLocalLLMService` uses a lifecycle extension to monitor `UIApplication` state, immediately cancelling generation tasks and blocking new GPU submissions when the app leaves the foreground [LLM/MLX/Core/GPULifecycle.swift:8-11]().
*   **Tokenizer Loading**: The service uses `MLXTokenizersLoader` to bridge the `swift-transformers` or `swift-tokenizers` libraries into the `MLXLMCommon.Tokenizer` protocol [LLM/MLX/Core/MLXTokenizersLoader.swift:5-6]().
*   **Memory Diagnostics**: It provides real-time tracking of `task_vm_info` to monitor the physical footprint and remaining Jetsam limits [LLM/MLX/Core/MemoryStats.swift:11-23]().

### Inference Engine Architecture

The following diagram illustrates how the MLX service bridges high-level intent to low-level GPU execution.

**MLX Inference Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User Message / Image"]
        Response["Assistant Text / Tool Call"]
    end

    subgraph "Code Entity Space"
        Service["MLXLocalLLMService"]
        Container["ModelContainer (MLXLLM)"]
        Gemma4["Gemma4Model (MLXVLM)"]
        KVCache["activeCache ([KVCache])"]
        Budget["RuntimeBudgets"]
    end

    UserIntent --> Service
    Service -- "1. Check Headroom" --> Budget
    Service -- "2. Plan Reuse" --> KVCache
    Service -- "3. Forward" --> Container
    Container --> Gemma4
    Gemma4 -- "4. Generate" --> Response
```
Sources: [LLM/MLX/MLXLocalLLMService.swift:40-40](), [LLM/MLX/Core/RuntimeBudgets.swift:32-32](), [LLM/MLX/MLXLocalLLMService+KVReuse.swift:66-75]().

### KV Cache Reuse and Performance

To minimize Time-To-First-Token (TTFT) in multi-turn conversations, the MLX backend implements a cross-turn prompt prefix caching mechanism [LLM/MLX/MLXLocalLLMService+KVReuse.swift:40-41]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Strategy** | Diffs new prompt tokens against `cachedPromptTokens` to identify a common prefix [LLM/MLX/MLXLocalLLMService+KVReuse.swift:94-101](). |
| **Optimization** | Trims the `activeCache` to the reuse boundary and only prefills the delta tokens [LLM/MLX/MLXLocalLLMService+KVReuse.swift:113-118](). |
| **Scope** | Restricted to text-only paths; multimodal inputs bypass reuse due to embedding replacement [LLM/MLX/MLXLocalLLMService+KVReuse.swift:59-60](). |
| **Performance** | Measured up to 1.9x speedup (e.g., 355ms → 182ms) for Gemma 4 E4B [LLM/MLX/MLXLocalLLMService+KVReuse.swift:44-46](). |

### Runtime Budgets and Safety

Memory safety is handled via a two-layer architecture defined in `BundledModel.swift` [LLM/MLX/Core/BundledModel.swift:5-15]().

1.  **Linear Budget Formula**: Provides an initial estimate for `maxOutputTokens` based on available `headroomMB` [LLM/MLX/Core/BundledModel.swift:19-25]().
2.  **Headroom Floor Detection**: A real-time safety net that monitors `MemoryStats.headroomMB` every 32 tokens during generation, stopping immediately if it falls below the model's `headroomFloorMB` (e.g., 200MB for E4B) [LLM/MLX/Core/BundledModel.swift:12-15](), [LLM/MLX/Core/BundledModel.swift:184-184]().

Additionally, a `MinTokenEOSGuard` is employed to prevent the model from prematurely emitting an EOS token (returning an empty response) during complex follow-up turns [LLM/MLX/Core/MinTokenEOSGuard.swift:5-12]().

### Gemma 4 Model Architecture (MLX)

The MLX backend supports the Gemma 4 multimodal architecture, which includes a language model transformer, a SigLIP vision tower, and an audio encoder. The model registration and runtime profiles (E2B and E4B) are defined within the `MLXModelProfiles` enum [LLM/MLX/Core/BundledModel.swift:129-129]().

For details, see [Gemma 4 Model Architecture (MLX)](#3.2.1).

**Sources:**
- [LLM/MLX/MLXLocalLLMService.swift:38-185]()
- [LLM/MLX/MLXLocalLLMService+KVReuse.swift:40-167]()
- [LLM/MLX/Core/BundledModel.swift:5-184]()
- [LLM/MLX/Core/GPULifecycle.swift:8-25]()
- [LLM/MLX/Core/MemoryStats.swift:9-42]()
- [LLM/MLX/Core/RuntimeBudgets.swift:32-168]()
- [LLM/MLX/Core/MinTokenEOSGuard.swift:5-50]()
- [LLM/MLX/Core/MLXTokenizersLoader.swift:5-66]()

---

# Page: Gemma 4 Model Architecture (MLX)

# Gemma 4 Model Architecture (MLX)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift](LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift)
- [LLM/MLX/Gemma4/Gemma4AudioModel.swift](LLM/MLX/Gemma4/Gemma4AudioModel.swift)
- [LLM/MLX/Gemma4/Gemma4Config.swift](LLM/MLX/Gemma4/Gemma4Config.swift)
- [LLM/MLX/Gemma4/Gemma4LanguageModel.swift](LLM/MLX/Gemma4/Gemma4LanguageModel.swift)
- [LLM/MLX/Gemma4/Gemma4Model.swift](LLM/MLX/Gemma4/Gemma4Model.swift)
- [LLM/MLX/Gemma4/Gemma4Processor.swift](LLM/MLX/Gemma4/Gemma4Processor.swift)
- [LLM/MLX/Gemma4/Gemma4Registration.swift](LLM/MLX/Gemma4/Gemma4Registration.swift)
- [LLM/MLX/Gemma4/Gemma4RoPE.swift](LLM/MLX/Gemma4/Gemma4RoPE.swift)
- [LLM/MLX/Gemma4/Gemma4TextModel.swift](LLM/MLX/Gemma4/Gemma4TextModel.swift)
- [LLM/MLX/Gemma4/Gemma4VisionModel.swift](LLM/MLX/Gemma4/Gemma4VisionModel.swift)

</details>



This page provides the technical implementation details of the Gemma 4 multimodal model within the MLX Swift framework. The architecture supports text, vision (SigLIP-based), and audio modalities, utilizing Metal-accelerated operations for efficient on-device inference on macOS and development environments.

## Top-Level Model Orchestration

The `Gemma4Model` class serves as the central hub, orchestrating the data flow between the language model transformer and the multimodal encoders. It implements the `VLMModel` and `KVCacheDimensionProvider` protocols to integrate with the broader PhoneClaw inference pipeline [LLM/MLX/Gemma4/Gemma4Model.swift:9-10]().

### Data Flow and Embedding Injection
The model handles multimodal inputs by converting raw data into a unified embedding space before passing them to the language model.

1.  **Text Processing**: Input IDs are converted to embeddings via `languageModel.model.embedTokens` and scaled by `embedScale` [LLM/MLX/Gemma4/Gemma4Model.swift:76-77]().
2.  **Vision Injection**: If `pixelValues` are present, the `visionTower` encodes the image. These features are projected to the text hidden dimension using `embedVision` and then scattered into the `inputsEmbeds` array at positions marked by the `<|image|>` token ID [LLM/MLX/Gemma4/Gemma4Model.swift:90-113]().
3.  **Audio Injection**: Similarly, audio features are processed by the `audioTower`, projected via `embedAudio`, and scattered into the embedding sequence at positions marked by the `<|audio|>` token ID [LLM/MLX/Gemma4/Gemma4Model.swift:116-148]().
4.  **Per-Layer Input (PLE)**: For 2B/4B models, the architecture utilizes Per-Layer Embeddings. Token IDs (excluding multimodal markers) are used to look up layer-specific offsets that are added to the hidden states at each decoder layer [LLM/MLX/Gemma4/Gemma4Model.swift:80-88]().

### Architecture Overview
The following diagram illustrates the relationship between the top-level model and its constituent towers.

**Gemma 4 Multimodal Composition**
```mermaid
graph TD
    subgraph "Gemma4Model [LLM/MLX/Gemma4/Gemma4Model.swift]"
        A["languageModel (Gemma4LanguageModel)"]
        B["visionTower (Gemma4VisionModel)"]
        C["audioTower (Gemma4AudioEncoder)"]
        D["embedVision (Gemma4MultimodalProjector)"]
        E["embedAudio (Gemma4MultimodalProjector)"]
    end

    Input_IDs --> A
    Images --> B --> D --> A
    Audio_Features --> C --> E --> A
    A --> Logits
```
Sources: [LLM/MLX/Gemma4/Gemma4Model.swift:11-15](), [LLM/MLX/Gemma4/Gemma4Model.swift:68-74]()

---

## Language Model Transformer

The core of Gemma 4 is a decoder-only transformer represented by `Gemma4LanguageModel` [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:95](). It features several specialized components to optimize performance and memory.

### Decoder Layers and PLE
Each `Gemma4DecoderLayer` contains a self-attention block and an MLP block [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:62-73](). A distinctive feature of Gemma 4 is the **PLE (Per-Layer Embedding) gating** mechanism:
- Hidden states are passed through a `perLayerInputGate` and a GELU activation [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:78-79]().
- The result is multiplied by the per-layer input (`pli`) and projected back to the hidden dimension before being added to the residual stream [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:80-84]().

### KV Cache Sharing
To reduce memory pressure, Gemma 4 supports KV cache sharing across layers. The `layerIdxToCacheIdx` mapping determines which physical cache index a specific layer should use [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:126-139](). Layers beyond the `firstKvSharedLayerIdx` reuse the cache of earlier layers based on whether they are "full_attention" or "sliding_attention" [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:131-137]().

### Attention Mechanism
The `Gemma4Attention` module handles both standard and sliding window attention [LLM/MLX/Gemma4/Gemma4TextModel.swift:76](). It supports:
- **Query/Key Normalization**: `q_norm` and `k_norm` are applied before RoPE [LLM/MLX/Gemma4/Gemma4TextModel.swift:144-193]().
- **Quantized SDPA**: If a `QuantizedKVCache` is used, it utilizes `quantizedScaledDotProductAttention` for efficient inference [LLM/MLX/Gemma4/Gemma4TextModel.swift:154-169]().

Sources: [LLM/MLX/Gemma4/Gemma4LanguageModel.swift:9-91](), [LLM/MLX/Gemma4/Gemma4TextModel.swift:76-193]()

---

## Vision Tower (SigLIP)

The `Gemma4VisionModel` is a Vision Transformer (ViT) based on the SigLIP architecture [LLM/MLX/Gemma4/Gemma4VisionModel.swift:234]().

| Component | Description |
| :--- | :--- |
| `Gemma4VisionPatchEmbedder` | Converts image pixels into patches of size `patchSize` (default 16) and adds 2D position embeddings [LLM/MLX/Gemma4/Gemma4VisionModel.swift:162-211](). |
| `Gemma4ClippableLinear` | A linear layer with optional input/output clipping to maintain numerical stability [LLM/MLX/Gemma4/Gemma4VisionModel.swift:95-129](). |
| `Gemma4VisionAttention` | Implements multidimensional RoPE (Rotary Positional Embeddings) for spatial awareness [LLM/MLX/Gemma4/Gemma4VisionModel.swift:214-231](). |

The `Gemma4VisionModel` processes the image through multiple `Gemma4VisionEncoderLayer` blocks and finally pools the output to a fixed token length (default 280) using a `Gemma4VisionPoolingLayer` [LLM/MLX/Gemma4/Gemma4VisionModel.swift:257-269]().

Sources: [LLM/MLX/Gemma4/Gemma4VisionModel.swift:9-269]()

---

## Audio Pipeline

The audio pipeline consists of a feature extractor and a convolutional encoder.

### Feature Extraction
The `Gemma4AudioFeatureExtractor` converts raw PCM samples into Log-Mel Spectrograms [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:12]():
1.  **Resampling**: Linearly resamples input to the target rate (16kHz) [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:52-58]().
2.  **STFT**: Applies a Hann window and computes the Real FFT [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:71-74]().
3.  **Mel Filterbank**: Projects the spectrum onto Mel bins [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:75]().
4.  **Log-Scaling**: Applies a floor and computes the natural logarithm [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:76-81]().

### Audio Encoder
The `Gemma4AudioEncoder` (also referred to as the audio tower) uses a series of `Gemma4AudioConvBlock` layers to downsample the audio features [LLM/MLX/Gemma4/Gemma4AudioModel.swift:47-92](). It incorporates `Gemma4AudioRelativePositionEmbedding` to provide temporal context within the attention mechanism [LLM/MLX/Gemma4/Gemma4AudioModel.swift:133-160]().

Sources: [LLM/MLX/Gemma4/Gemma4AudioFeatureExtractor.swift:50-93](), [LLM/MLX/Gemma4/Gemma4AudioModel.swift:94-131]()

---

## Positional Encoding (RoPE)

Gemma 4 uses specialized Rotary Positional Embeddings (RoPE).

### Proportional RoPE
The `ProportionalRoPE` class implements a variant where frequencies are computed relative to the full head dimension, but rotation is only applied to a subset of dimensions defined by the `partialRotaryFactor` [LLM/MLX/Gemma4/Gemma4RoPE.swift:12-24](). It follows the "rotate_half" convention [LLM/MLX/Gemma4/Gemma4RoPE.swift:48-56]().

### Multidimensional RoPE
For the vision tower, `gemma4ApplyMultidimensionalRoPE` applies rotations based on 2D coordinates (x, y). It splits the head dimension into parts, each corresponding to a spatial dimension, and applies independent sinusoidal scaling [LLM/MLX/Gemma4/Gemma4VisionModel.swift:55-91]().

Sources: [LLM/MLX/Gemma4/Gemma4RoPE.swift:5-121](), [LLM/MLX/Gemma4/Gemma4VisionModel.swift:55-91]()

---

## Processor and Registration

The `Gemma4Processor` handles the preprocessing of user inputs (text, images, and audio) into the `LMInput` format required by the model [LLM/MLX/Gemma4/Gemma4Processor.swift:21]().

### Image Preprocessing
Images are resized while preserving aspect ratio using `aspectRatioPreservingResize` [LLM/MLX/Gemma4/Gemma4Processor.swift:131](). The target size is calculated based on a "pixel budget" derived from the `maxSoftTokens` (default 160 for mobile) and the patch size [LLM/MLX/Gemma4/Gemma4Processor.swift:134-142]().

### Model Registration
The `Gemma4Registration` enum provides a static `register()` function that must be called at app startup [LLM/MLX/Gemma4/Gemma4Registration.swift:40](). It registers:
-   **Model Type**: "gemma4" in both `LLMTypeRegistry` and `VLMTypeRegistry` [LLM/MLX/Gemma4/Gemma4Registration.swift:41-49]().
-   **Processor Type**: "Gemma4Processor" in `VLMProcessorTypeRegistry` [LLM/MLX/Gemma4/Gemma4Registration.swift:51-57]().

**Model Registration and Initialization**
```mermaid
graph LR
    subgraph "Initialization [LLM/MLX/Gemma4/Gemma4Registration.swift]"
        Reg["Gemma4Registration.register()"]
    end

    subgraph "Registry [MLXLLM / MLXVLM]"
        LLMReg["LLMTypeRegistry"]
        VLMReg["VLMTypeRegistry"]
        ProcReg["VLMProcessorTypeRegistry"]
    end

    Reg --> LLMReg
    Reg --> VLMReg
    Reg --> ProcReg

    subgraph "Runtime Entities"
        M["Gemma4Model [LLM/MLX/Gemma4/Gemma4Model.swift]"]
        P["Gemma4Processor [LLM/MLX/Gemma4/Gemma4Processor.swift]"]
    end

    LLMReg -.->|"creates"| M
    VLMReg -.->|"creates"| M
    ProcReg -.->|"creates"| P
```
Sources: [LLM/MLX/Gemma4/Gemma4Registration.swift:40-58](), [LLM/MLX/Gemma4/Gemma4Model.swift:9](), [LLM/MLX/Gemma4/Gemma4Processor.swift:21]()

---

# Page: Model Catalog & Installation

# Model Catalog & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/Core/ModelCatalogProtocol.swift](LLM/Core/ModelCatalogProtocol.swift)
- [LLM/Core/ModelInstallerProtocol.swift](LLM/Core/ModelInstallerProtocol.swift)
- [LLM/Installation/Download/DownloadFailure.swift](LLM/Installation/Download/DownloadFailure.swift)
- [LLM/Installation/Download/DownloadManifestStore.swift](LLM/Installation/Download/DownloadManifestStore.swift)
- [LLM/Installation/Download/DownloadModels.swift](LLM/Installation/Download/DownloadModels.swift)
- [LLM/Installation/Download/DownloadObserver.swift](LLM/Installation/Download/DownloadObserver.swift)
- [LLM/Installation/Download/DownloadPreflight.swift](LLM/Installation/Download/DownloadPreflight.swift)
- [LLM/Installation/Download/DownloadProgressSnapshot.swift](LLM/Installation/Download/DownloadProgressSnapshot.swift)
- [LLM/Installation/Download/ResumableAssetDownloader.swift](LLM/Installation/Download/ResumableAssetDownloader.swift)
- [LLM/Installation/LiteRTModelStore.swift](LLM/Installation/LiteRTModelStore.swift)
- [LLM/MLX/Installation/ModelDownloader.swift](LLM/MLX/Installation/ModelDownloader.swift)
- [LLM/MLX/Installation/ModelInstallState.swift](LLM/MLX/Installation/ModelInstallState.swift)
- [LLM/MLX/Installation/ModelInstaller.swift](LLM/MLX/Installation/ModelInstaller.swift)
- [LLM/MLX/Installation/ModelPaths.swift](LLM/MLX/Installation/ModelPaths.swift)
- [LLM/Models/PredefinedModels.swift](LLM/Models/PredefinedModels.swift)

</details>



This page describes the architecture and implementation of model management in PhoneClaw. It covers how models are defined via descriptors, the logic for multi-source resumable downloads, and how installation states are tracked across different inference backends (LiteRT and MLX).

## 1. Model Definitions & Cataloging

PhoneClaw uses a decoupled architecture where model metadata is separated from inference logic. This allows the UI to list and download models without loading the heavy inference engines.

### Key Entities

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `ModelDescriptor` | Metadata for a model (ID, name, URLs, file requirements, capabilities). | [LLM/Models/PredefinedModels.swift:1-10]() |
| `ModelCatalog` | Protocol for querying available models and managing the "selected" vs "loaded" state. | [LLM/Core/ModelCatalogProtocol.swift:11-37]() |
| `ModelCapabilities` | Defines what a model can do (e.g., vision, audio, tool calling). | [LLM/Core/ModelCatalogProtocol.swift:26-27]() |
| `RuntimePolicy` | Execution constraints like context window size and memory headroom requirements. | [LLM/Core/ModelCatalogProtocol.swift:29-30]() |

### Data Flow: Catalog to Backend
The `ModelCatalog` serves as the source of truth for the UI. When a user selects a model, the catalog updates its `selectedModel`. Once the backend successfully initializes the model, it calls `markLoaded(_:)` to synchronize the state.

```mermaid
graph TD
    UI["Settings UI"] -- "select(modelID)" --> Catalog["ModelCatalog"]
    Catalog -- "selectedModel" --> Backend["InferenceService"]
    Backend -- "load()" --> Filesystem["Documents/models/"]
    Backend -- "markLoaded(model)" --> Catalog
    Catalog -- "loadedModel" --> UI
```
**Sources:** [LLM/Core/ModelCatalogProtocol.swift:11-56](), [LLM/Core/ModelInstallerProtocol.swift:1-10]()

---

## 2. Resumable Asset Downloader

The `ResumableAssetDownloader` is a robust actor-based system designed to handle large model files (often >1GB) over unstable mobile networks.

### Features
- **Multi-Source Fallback:** Iterates through a list of mirrors (e.g., ModelScope, HF-Mirror, HuggingFace) if a download fails.
- **Byte-Range Resumption:** Uses `HTTP Range` headers to resume partial downloads.
- **Manifest Tracking:** Stores `.download-manifest.json` in a hidden `.downloads` directory to track the state of individual files within an asset.
- **Atomic Installation:** Files are downloaded to a `.part` extension and moved to the final destination only upon successful completion and validation.

### Download Logic Entity Map

```mermaid
graph LR
    subgraph "Logic Space"
        A["ResumableAssetDownloader"] -- "manages" --> B["DownloadManifest"]
        A -- "executes" --> C["transfer()"]
    end

    subgraph "Code Entity Space"
        C -- "uses" --> D["URLSession"]
        B -- "persisted by" --> E["DownloadManifestStore"]
        E -- "writes to" --> F[".download-manifest.json"]
        A -- "notifies" --> G["DownloadObserver"]
    end
```
**Sources:** [LLM/Installation/Download/ResumableAssetDownloader.swift:3-22](), [LLM/Installation/Download/DownloadManifestStore.swift:3-32](), [LLM/Installation/Download/DownloadModels.swift:65-87]()

---

## 3. LiteRT Model Installation (iOS Primary)

The `LiteRTModelStore` implements the `ModelInstaller` protocol for single-file `.litertlm` models used on iOS.

### Source Probing
Before starting a download, `LiteRTModelStore` performs a "Source Probe". It sends small range requests (128KB) to all available mirrors simultaneously and ranks them by latency/throughput. The fastest mirror is selected as the primary source for the heavy download.

### Implementation Details
- **Path:** Models are stored in `Documents/models/`.
- **Corrupt Detection:** Listens for `LiteRTModelCorrupt` notifications. If the inference engine fails to load a file, the store purges the local asset and resets the state to `.notInstalled`.

**Key Functions:**
- `install(model:)`: Orchestrates the download task and updates `installStates`. [LLM/Installation/LiteRTModelStore.swift:56-103]()
- `rankedDownloadSources(for:)`: Concurrent probing of mirrors. [LLM/Installation/LiteRTModelStore.swift:130-171]()
- `performInstall(model:)`: Wraps the `DownloadAsset` for the downloader. [LLM/Installation/LiteRTModelStore.swift:105-128]()

**Sources:** [LLM/Installation/LiteRTModelStore.swift:10-52](), [LLM/Installation/LiteRTModelStore.swift:173-200]()

---

## 4. MLX Model Installation (macOS/Dev)

MLX models are typically multi-file directories (weights, tokenizer, config). The `MLXLocalLLMService` manages these via a specific download extension.

### Multi-File Coordination
Unlike LiteRT's single-file approach, MLX installation iterates through `model.requiredFiles`. It uses a `DownloadTaskClient` (implementing `URLSessionDownloadDelegate`) to track progress across the entire set.

### Directory Structure
| Path Type | Location |
| :--- | :--- |
| **Final** | `Documents/models/mlx-community/{modelID}/` |
| **Partial** | `Documents/models/partial/{modelID}/` |

### State Transitions
1. `.notInstalled`: No files present.
2. `.checkingSource`: Resolving URLs for ModelScope or HuggingFace.
3. `.downloading(completedFiles, totalFiles, ...)`: Active transfer.
4. `.downloaded`: All files moved to final directory.

```mermaid
stateDiagram-v2
    [*] --> NotInstalled
    NotInstalled --> CheckingSource : user clicks download
    CheckingSource --> Downloading : source resolved
    Downloading --> Downloading : file N complete
    Downloading --> Downloaded : all files complete
    Downloading --> Failed : network error
    Failed --> CheckingSource : retry
```
**Sources:** [LLM/MLX/Installation/ModelDownloader.swift:151-190](), [LLM/MLX/Installation/ModelInstallState.swift:5-12](), [LLM/MLX/Installation/ModelPaths.swift:1-20]()

---

## 5. Error Handling & Disk Safety

The installation layer includes preflight checks to prevent OOM or disk-full crashes.

- **Disk Space Validation:** `DownloadPreflight.validateDiskSpace` checks `volumeAvailableCapacityForImportantUsage` before starting. [LLM/Installation/Download/DownloadPreflight.swift:18-24]()
- **Atomic Writes:** `DownloadManifestStore` uses `atomicWrite` (write to temp + rename) to ensure manifests are never partially written during a crash. [LLM/Installation/Download/DownloadManifestStore.swift:177-185]()
- **Failure Types:** `DownloadFailure` categorizes errors into `insufficientDiskSpace`, `validatorMismatch` (SHA256), and `manifestCorrupt`. [LLM/Installation/Download/DownloadFailure.swift:3-12]()

**Sources:** [LLM/Installation/Download/DownloadPreflight.swift:4-16](), [LLM/Installation/Download/DownloadProgressSnapshot.swift:30-38]()

---

# Page: Prompt Builder & Locale

# Prompt Builder & Locale

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/LiveVoice/PromptBuilder+LiveVoice.swift](LLM/LiveVoice/PromptBuilder+LiveVoice.swift)
- [LLM/PromptBuilder.swift](LLM/PromptBuilder.swift)
- [LLM/PromptLocale.swift](LLM/PromptLocale.swift)

</details>



The `PromptBuilder` and `PromptLocale` systems are responsible for transforming internal application state (conversation history, skill definitions, and multimodal attachments) into the specific string formats required by the underlying LLM. This layer ensures that regardless of the execution route (Agent, Light, Live, etc.), the model receives a prompt that adheres to the **Gemma 4** turn-marker format and respects the user's language preferences.

## Prompt Construction Architecture

The construction process follows a structured flow where the `PromptBuilder` acts as the orchestrator, pulling localized templates from `PromptLocale` and injecting dynamic runtime data like time anchors and image markers.

### Data Flow Diagram

The following diagram illustrates how different inputs are aggregated by the `PromptBuilder` to produce the final prompt string.

**Prompt Construction Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["ChatMessage History"]
        B["PreloadedSkill List"]
        C["Multimodal Assets (Images/Audio)"]
        D["System Clock"]
    end

    subgraph "Code Entity Space: PromptBuilder"
        E["PromptLocale.current"]
        F["currentTimeAnchorBlock()"]
        G["build() / buildLiveVoice...()"]
        H["injectIntoSystemBlock()"]
    end

    A --> G
    B --> G
    C --> G
    D --> F
    F --> H
    E --> G
    H --> G
    G --> I["Final Gemma 4 Prompt String"]
    
    style G stroke-width:2px
    style E stroke-width:2px
```
Sources: [LLM/PromptBuilder.swift:10-143](), [LLM/PromptLocale.swift:140-142]()

## Gemma 4 Turn-Marker Format

PhoneClaw utilizes the Gemma 4 specific turn markers to delineate roles within a conversation. Every prompt generated by `PromptBuilder` follows this schema:

*   **System:** `<|turn>system\n ... <turn|>\n`
*   **User:** `<|turn>user\n ... <turn|>\n`
*   **Model:** `<|turn>model\n ... <turn|>\n`

[LLM/PromptBuilder.swift:5-9]()

## PromptLocale & Bilingual Support

`PromptLocale` centralizes all instructions sent to the LLM. It is distinct from `tr()` (which handles UI localization). `PromptLocale` ensures that system prompts, time anchors, and tool-calling instructions are provided in the language the user is currently using (zh-Hans or English).

### Key Components of PromptLocale
| Component | Description | Code Reference |
| :--- | :--- | :--- |
| `dateFormatterLocaleIdentifier` | Ensures "Monday" vs "周一" in time anchors. | [LLM/PromptLocale.swift:28]() |
| `defaultSystemPromptAgent` | The full persona and skill rulebook (SYSPROMPT.md). | [LLM/PromptLocale.swift:34]() |
| `thinkingLanguageInstruction` | Directs the model to reason and answer in the correct language. | [LLM/PromptLocale.swift:43]() |
| `timeAnchorFormat` | Template for injecting the current device time. | [LLM/PromptLocale.swift:57]() |

Sources: [LLM/PromptLocale.swift:23-83]()

## Specialized Construction Routes

### 1. Multimodal (Vision & Audio)
For multimodal inputs, `PromptBuilder` often uses a "minimalist" approach. Empirical testing (multimodal-sweep) showed that complex system prompts often triggered refusal behaviors in small models (e.g., "I cannot see the image").
*   **Pure Vision/Audio:** The system prompt is often cleared (`""`) to allow direct interaction between the media and the user text. [LLM/PromptBuilder.swift:26-45]()
*   **Image Suffix:** Appends `<|image|>` tokens based on the count of attached images. [LLM/PromptBuilder.swift:54-57]()

### 2. Live Voice Mode
Live mode uses a specialized extension for efficiency and to prevent "persona drift" (the model forgetting its identity).
*   **System Prompt:** Uses a one-time injection during `openConversation`. [LLM/LiveVoice/PromptBuilder+LiveVoice.swift:23-35]()
*   **Anti-Drift Wrapping:** In Chinese, user transcripts are wrapped with a reminder: `(你是手机龙虾) [User Text]`. In English, this is omitted as it tends to cause the model to parrot the name. [LLM/LiveVoice/PromptBuilder+LiveVoice.swift:47-60]()

### 3. Thinking Mode
When `enableThinking` is true, the builder injects the `thinkingOpenMarker` (`[[PHONECLAW_THINK]]`) and specific language instructions. This forces the model to use the `<|channel|>thought` channel before providing a final response. [LLM/PromptBuilder.swift:17-21](), [LLM/PromptBuilder.swift:47-51]()

## Contextual Anchors

### Time Anchors
To resolve relative time expressions (e.g., "tomorrow"), `PromptBuilder` injects a `currentTimeAnchorBlock`.
*   **Rounding:** Time is rounded to the nearest hour to improve KV cache hit rates. [LLM/PromptBuilder.swift:75-80]()
*   **Injection:** It is injected into the `system` block using `injectIntoSystemBlock`. [LLM/PromptBuilder.swift:129-142]()

### History Extraction
For secondary reasoning (like tool follow-ups), the `extractHistoryBlock` function parses a constructed prompt to isolate previous turns without re-processing the system instructions.
[LLM/PromptBuilder.swift:111-127]()

**System Interaction Diagram**
```mermaid
sequenceDiagram
    participant AE as AgentEngine
    participant PB as PromptBuilder
    participant PL as PromptLocale
    participant LS as LanguageService

    AE->>LS: Get current language
    LS-->>AE: zhHans
    AE->>PB: build(messages, skills)
    PB->>PL: Get PromptLocale.zhHans
    PB->>PB: currentTimeAnchorBlock()
    PB->>PB: Render Gemma 4 markers
    PB-->>AE: Final String
```
Sources: [LLM/PromptBuilder.swift:64-88](), [LLM/PromptLocale.swift:136-142](), [LLM/LiveVoice/PromptBuilder+LiveVoice.swift:27-35]()

---

# Page: Skills & Tools System

# Skills & Tools System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)

</details>



The **Skills & Tools System** is the architectural layer that bridges the LLM's natural language intent with native iOS capabilities. It defines a modular framework where high-level "Skills" (defined in Markdown) encapsulate one or more "Tools" (implemented in Swift). This system enables PhoneClaw to perform actions like managing calendars, searching contacts, or interacting with the clipboard while maintaining a clean separation between prompt engineering and native code.

## System Architecture

The system operates through three primary layers: the **Skill Registry**, which handles discovery and metadata; the **Tool Registry**, which manages the execution of native handlers; and the **Agent Engine**, which orchestrates the transition from user intent to tool execution.

### Natural Language to Code Mapping
The following diagram illustrates how a user's natural language request is mapped through the system entities to reach native Swift code.

**Intent Resolution Flow**
```mermaid
graph TD
    User["User Input"] -- "Matches triggers/tools" --> SR["SkillRegistry"]
    SR -- "Loads definition" --> SM["SKILL.md (Metadata)"]
    
    subgraph "Natural Language Space"
    SM -- "Defines" --> Triggers["Triggers (e.g., 'remind me')"]
    SM -- "Lists" --> AllowedTools["Allowed Tools (e.g., 'reminders-add')"]
    end

    subgraph "Code Entity Space"
    AllowedTools -- "Maps to" --> RT["RegisteredTool (Swift)"]
    RT -- "Invokes" --> TH["Native Tool Handler"]
    TH -- "Interacts with" --> iOS["iOS Frameworks (EventKit, etc.)"]
    end

    AgentEngine["AgentEngine.swift"] -- "Coordinates" --> SR
    AgentEngine -- "Calls" --> TR["ToolRegistry.swift"]
    TR -- "Lookup" --> RT
```
Sources: [Agent/Engine/Router.swift:20-59](), [Agent/Engine/ToolChain.swift:26-38](), [Agent/Skills/SkillRegistry.swift:14-45]()

## Skill Definitions (SKILL.md)

Skills are the primary unit of capability in PhoneClaw. Each skill is defined by a `SKILL.md` file containing a YAML frontmatter block. This metadata informs the `AgentEngine` when to activate a skill and what tools the LLM is permitted to use within that context.

*   **Triggers:** Keywords or phrases that activate the skill via the `matchedSkillIds` logic [Agent/Engine/Router.swift:20-59]().
*   **Allowed Tools:** A whitelist of tool names that the skill is authorized to invoke.
*   **Bilingual Support:** Skills support synchronized English and Chinese versions to ensure consistent behavior across locales.

For details on the schema and synchronization mechanism, see **[SKILL.md Format & Bilingual Sync](#4.1)**.

Sources: [Agent/Skills/SkillRegistry.swift:65-95](), [Agent/Engine/Router.swift:142-147]()

## Skill Registry

The `SkillRegistry` is a singleton responsible for scanning the application bundle for `.md` files, parsing their metadata, and maintaining an in-memory catalog of available capabilities.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `SkillDefinition` | Data model for a skill's metadata and prompt content. | [Agent/Skills/SkillRegistry.swift:65-95]() |
| `SkillRegistry` | Loads, caches, and looks up skills by ID or tool name. | [Agent/Skills/SkillRegistry.swift:14-45]() |
| `matchedSkillIds` | Logic to determine which skills apply to a user query. | [Agent/Engine/Router.swift:20-59]() |

The registry also supports **Sticky Routing**, allowing the engine to maintain skill context across multiple conversation turns even if subsequent messages lack explicit triggers [Agent/Engine/Router.swift:54-59]().

Sources: [Agent/Skills/SkillRegistry.swift:14-110](), [Agent/Engine/Router.swift:54-112]()

## Tool Registry & Execution

While Skills define *what* the agent can do, Tools define *how* it is done. The `ToolRegistry` maps tool names (e.g., `calendar-create-event`) to `RegisteredTool` objects that contain the execution logic.

**Tool Execution Architecture**
```mermaid
graph LR
    subgraph "Inference"
    LLM["LLM Output"] -- "JSON" --> Parser["ToolCallParser"]
    end

    subgraph "Registry"
    Parser -- "Tool Name" --> TR["ToolRegistry"]
    TR -- "Fetches" --> RT["RegisteredTool"]
    end

    subgraph "Execution"
    RT -- "executeCanonical()" --> Handler["Native Handler (Swift)"]
    Handler -- "Returns" --> CTR["CanonicalToolResult"]
    end
```
Sources: [Agent/Tools/ToolRegistry.swift:12-40](), [Agent/Engine/ToolChain.swift:187-195]()

*   **RegisteredTool:** Defines the tool's schema (parameters, required fields) and the `executeCanonical` closure [Agent/Tools/ToolRegistry.swift:42-70]().
*   **Native Handlers:** Swift implementations that interact with iOS APIs (e.g., `ContactsToolHandlers`, `CalendarToolHandlers`).
*   **Canonical Results:** Tools return a structured `CanonicalToolResult` which includes a developer-readable status and a model-readable summary [Agent/Engine/ToolChain.swift:12-20]().

For the list of available tools and their implementations, see **[Tool Registry & Native Handlers](#4.3)**.

## Built-in Skill Library

PhoneClaw ships with a set of core skills that provide essential phone automation:
1.  **Calendar:** Create and manage events using `EventKit`.
2.  **Reminders:** Add and query tasks.
3.  **Contacts:** Search, view, and delete contact information.
4.  **Health:** Query health metrics (steps, heart rate) via `HealthKit`.
5.  **Clipboard:** Read from and write to the system pasteboard.
6.  **Translate:** Text translation capabilities.

For detailed documentation on each skill's parameters and behavior, see **[Built-in Skill Library](#4.2)**.

Sources: [Agent/Skills/SkillRegistry.swift:14-45](), [Agent/Engine/ToolChain.swift:26-38]()

---

# Page: SKILL.md Format & Bilingual Sync

# SKILL.md Format & Bilingual Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)

</details>



The PhoneClaw skill system is built upon a decentralized, file-based architecture where each agent capability is defined by a `SKILL.md` file. These files serve as the single source of truth for intent classification, tool authorization, and prompt injection. To support a global user base, PhoneClaw implements a strict bilingual synchronization mechanism that ensures English translations (`SKILL.en.md`) remain functionally identical to their Chinese counterparts via cryptographic anchoring.

## SKILL.md Frontmatter Schema

Each skill is defined in a directory within `Skills/Library/`. The primary definition resides in `SKILL.md` (Chinese/Default). The file must begin with a YAML frontmatter block containing critical metadata used by the `AgentEngine` and `SkillRegistry`.

### Schema Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | String | Human-readable name of the skill. |
| `triggers` | List | Phrases or keywords that trigger this skill via the `Router`. |
| `allowed-tools` | List | Names of native tools (from `ToolRegistry`) this skill is permitted to call. |
| `type` | String | `device` (requires sticky routing) or `content` (one-off transformation). |
| `chip_prompt` | String | A concise instruction (e.g., "Summarize the schedule") used when the skill is active. |

### Data Flow: From Markdown to Router
The `AgentEngine` consumes these fields to perform intent classification without hardcoded keywords. The `matchedSkillIds(for:)` function iterates through `skillEntries` and matches the user's input against the `triggers` and `allowed-tools` defined in the frontmatter.

```mermaid
graph TD
    subgraph "Filesystem (Skills/Library/)"
        MD["SKILL.md (Frontmatter)"]
    end

    subgraph "Code Entity Space"
        SR["SkillRegistry"]
        SD["SkillDefinition.Metadata"]
        AE["AgentEngine (Router.swift)"]
    end

    MD -- "Parsed by" --> SR
    SR -- "Populates" --> SD
    SD -- "triggers / allowed-tools" --> AE
    AE -- "matchedSkillIds()" --> Result["Matched Skill ID"]
```
Sources: [Agent/Engine/Router.swift:20-46](), [Agent/Engine/Router.swift:142-147]()

## Bilingual Sync Mechanism

PhoneClaw enforces a "Chinese-first" development flow for skills. Every `SKILL.md` must have a corresponding `SKILL.en.md`. To prevent the English version from falling out of sync when the Chinese logic (triggers or tools) changes, the system uses a **Translation Anchor**.

### The Anchor Anchor
The `SKILL.en.md` file must contain a special comment at the bottom:
`<!-- translation-source-sha256: <HASH> -->`

This hash is calculated from the content of the primary `SKILL.md`. If the primary file is modified, the hash will no longer match, and the pre-commit hook will reject the contribution until the English version is updated and the hash is refreshed.

### Logic for Sticky Routing
The `type` field in the frontmatter dictates how the `AgentEngine` handles multi-turn conversations. 
- **Device Skills**: (e.g., Calendar) trigger "Sticky Routing" where the engine maintains the skill context across turns even if the user's follow-up (e.g., "And the next one?") doesn't contain explicit triggers.
- **Content Skills**: (e.g., Translate) do not participate in sticky routing to avoid polluting subsequent chat messages.

Sources: [Agent/Engine/Router.swift:76-81](), [Agent/Engine/Router.swift:81-112]()

## Validation Workflow: check-skill-sync.sh

The `check-skill-sync.sh` script is a specialized validator that ensures the integrity of the skill library. It is integrated into the Git lifecycle via a pre-commit hook.

### Pre-commit Validation Logic
The hook is located at `.githooks/pre-commit` and executes the following logic:
1. **Scope Detection**: It identifies if any files in `Skills/Library/` are staged for commit.
2. **Bilingual Check**: It verifies that for every `SKILL.md` changed, a corresponding `SKILL.en.md` exists.
3. **Integrity Check**: It recalculates the SHA256 of the `SKILL.md` and compares it against the anchor in `SKILL.en.md`.
4. **Failure State**: If a mismatch is found, it exits with a non-zero code, blocking the commit.

```mermaid
graph TD
    Start["git commit"] --> Trigger[".githooks/pre-commit"]
    Trigger --> Script["scripts/check-skill-sync.sh --staged-only"]
    
    subgraph "Validation Loop"
        Script --> CheckExist{"SKILL.en.md exists?"}
        CheckExist -- "No" --> Fail["Reject Commit"]
        CheckExist -- "Yes" --> CalcHash["Calculate SHA256(SKILL.md)"]
        CalcHash --> Compare{"Matches Anchor in .en.md?"}
        Compare -- "No" --> Fail
        Compare -- "Yes" --> Pass["Allow Commit"]
    end
```
Sources: [.githooks/pre-commit:19-28](), [.githooks/pre-commit:47-60]()

## Implementation Details

### Router Integration
The `AgentEngine` uses the parsed metadata to decide the execution path. If `matchedSkillIds` returns a non-empty array, the engine considers using the `agent` or `planner` route instead of the `light` (pure LLM) route.

| Function | Role |
| :--- | :--- |
| `matchedSkillIds(for:)` | Scans triggers and allowed-tools in the `SkillRegistry`. |
| `recentActiveSkillId()` | Implements semantic boundary scanning to find active skills in history. |
| `decideRoute(...)` | Final gatekeeper selecting between `vlm`, `planner`, `agent`, or `light`. |

Sources: [Agent/Engine/Router.swift:20-59](), [Agent/Engine/Router.swift:151-160]()

---

# Page: Built-in Skill Library

# Built-in Skill Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/Engine/Planner.swift](Agent/Engine/Planner.swift)
- [Agent/Engine/Router.swift](Agent/Engine/Router.swift)

</details>



The Built-in Skill Library provides the core native capabilities of PhoneClaw, enabling the Agent to interact with iOS system data and services. These skills are defined via `SKILL.md` manifests and implemented through native Swift handlers that adhere to the `RegisteredTool` protocol.

## Overview and Implementation

Each skill in PhoneClaw consists of two parts:
1.  **Skill Definition**: A `SKILL.md` file defining triggers, allowed tools, and the chip prompt [Agent/Registry/SkillRegistry.swift:10-30]().
2.  **Tool Handlers**: Native Swift implementations that execute the logic (e.g., querying HealthKit or modifying Calendars) [Agent/Tool/ToolRegistry.swift:45-70]().

### Data Flow: From Intent to Execution

The following diagram illustrates how a user request flows through the routing and planning layers to trigger a specific built-in skill tool.

**Skill Execution Sequence**
```mermaid
sequenceDiagram
    participant U as User
    participant AE as AgentEngine
    participant R as SkillRegistry
    participant P as Planner
    participant TC as ToolChain
    participant TR as ToolRegistry
    participant NH as NativeHandler

    U->>AE: "Add a meeting tomorrow at 2pm"
    AE->>AE: matchedSkillIds(for:)
    Note over AE: Identifies "calendar" via triggers
    AE->>R: getDefinition("calendar")
    R-->>AE: SkillDefinition (tools: [calendar-create-event])
    AE->>P: parseExecutionPlan(llmOutput)
    P-->>AE: ExecutionPlanStep(tool: "calendar-create-event")
    AE->>TC: executeTool(name: "calendar-create-event", args: [...])
    TC->>TR: lookupTool("calendar-create-event")
    TR-->>TC: RegisteredTool (CalendarTool)
    TC->>NH: CalendarTool.executeCanonical(args)
    NH-->>TC: CanonicalToolResult
    TC-->>AE: Message(role: .skillResult, content: "Success")
```
Sources: [Agent/Engine/Router.swift:20-59](), [Agent/Engine/Planner.swift:102-126](), [Agent/Tool/ToolChain.swift:130-160]()

## Core Skill Reference

PhoneClaw includes six primary built-in skills. Each skill is governed by its `SKILL.md` configuration which defines its "Natural Language" surface area.

| Skill ID | Purpose | Key Tools | Implementation Class |
| :--- | :--- | :--- | :--- |
| `calendar` | Manage events | `calendar-create-event` | `CalendarTool` |
| `clipboard` | Read/Write system pasteboard | `clipboard-write`, `clipboard-read` | `ClipboardTool` |
| `contacts` | Search and manage address book | `contacts-search`, `contacts-delete` | `ContactsTool` |
| `health` | Query HealthKit metrics | `health-query` | `HealthTool` |
| `reminders` | Manage iOS reminders | `reminders-add`, `reminders-query` | `RemindersTool` |
| `translate` | Language translation | `translate` | `TranslateTool` |

### Trigger Matching and Sticky Routing
The `AgentEngine` uses `matchedSkillIds(for:)` to detect if a user's input matches a skill's `triggers` or `allowedTools` defined in its `SKILL.md` [Agent/Engine/Router.swift:20-46]().

**Sticky Routing Behavior**: If a user provides a follow-up (e.g., "Actually, make it 3pm"), the engine uses `recentActiveSkillId()` to scan the conversation history for a `skillName` anchor. This allows the agent to maintain context even if the follow-up message contains no explicit keywords [Agent/Engine/Router.swift:54-112]().

Sources: [Agent/Engine/Router.swift:20-112](), [Agent/Registry/SkillRegistry.swift:40-60]()

---

## Detailed Skill Specifications

### 1. Calendar (`calendar`)
Allows the agent to create events in the iOS Calendar.
- **Tools**: `calendar-create-event`.
- **Parameters**: Requires `title`, `startDate`, and `endDate` (ISO8601).
- **Implementation**: Uses `EKEventStore` to request permissions and commit events.

### 2. Clipboard (`clipboard`)
Provides access to the `UIPasteboard`.
- **Tools**: `clipboard-write` (takes `text`), `clipboard-read` (no args).
- **Logic**: `clipboard-read` returns the current string content of the system clipboard to the LLM context.

### 3. Contacts (`contacts`)
Interfaces with `CNContactStore`.
- **Tools**: `contacts-search` (by `name`), `contacts-delete` (by `identifier`).
- **Data Flow**: Search results return a list of contact objects (name, phone, email) which the `Planner` can then use to extract IDs for deletion.

### 4. Health (`health`)
Queries the iOS HealthKit database.
- **Tools**: `health-query`.
- **Parameters**: `type` (e.g., steps, heartRate), `startDate`, `endDate`.
- **Rules**: Results are aggregated based on the requested interval.

### 5. Reminders (`reminders`)
Manages tasks in the iOS Reminders app.
- **Tools**: `reminders-add`, `reminders-query`.
- **Behavior**: `reminders-query` can filter by completion status or list name.

### 6. Translate (`translate`)
A content-based skill for multi-language translation.
- **Note**: Unlike "device" skills, `translate` does not participate in **Sticky Routing** to prevent subsequent casual conversation from being forced into a translation context [Agent/Engine/Router.swift:76-78]().

---

## Cross-Turn Merging & Validation

The `Planner` is responsible for validating that tool calls generated by the LLM align with the definitions in the `SkillRegistry`.

**Planner Validation Logic**
```mermaid
graph TD
    A["LLM JSON Output"] --> B{"parseJSONObject"}
    B -- "Success" --> C["validateExecutionPlan"]
    C --> D{"Check Steps Count <= 4"}
    D -- "Valid" --> E["canonicalSkillId Lookup"]
    E --> F["canonicalToolName Lookup"]
    F --> G{"Is Skill Enabled?"}
    G -- "Yes" --> H["Final ExecutionPlan"]
    G -- "No" --> I["Drop Step"]
```
Sources: [Agent/Engine/Planner.swift:102-126](), [Agent/Engine/Planner.swift:175-205]()

### Key Functions in `Planner.swift`
- `buildAvailableSkillsSummary(skillIds:compact:)`: Generates the system prompt fragment describing available tools and their parameters [Agent/Engine/Planner.swift:36-63]().
- `recentPlannerContextSummary(limit:)`: Extracts the last few `skillResult` messages to provide the LLM with the results of previous steps in a multi-step plan [Agent/Engine/Planner.swift:65-98]().
- `validateSkillSelection(_:candidateSkillIds:)`: Ensures the LLM only selects skills that are currently enabled in the `SkillRegistry` and limits the selection to a maximum of 3 skills to prevent context overflow [Agent/Engine/Planner.swift:140-173]().

Sources: [Agent/Engine/Planner.swift:36-173](), [Agent/Tool/ToolRegistry.swift:10-40]()

---

# Page: Tool Registry & Native Handlers

# Tool Registry & Native Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/Engine/ToolCallParser.swift](Agent/Engine/ToolCallParser.swift)
- [Agent/Engine/ToolChain.swift](Agent/Engine/ToolChain.swift)

</details>



The **Tool Registry** is the central authority for managing the lifecycle, validation, and execution of executable functions (tools) within PhoneClaw. It serves as a bridge between the high-level Natural Language processing of the `AgentEngine` and the low-level Swift implementations that interact with iOS system frameworks.

## RegisteredTool & Tool Contract

A tool is defined by the `RegisteredTool` struct. This structure acts as a contract, defining how the LLM should perceive the tool and how the system should execute it.

### Key Components of RegisteredTool
*   **Name & Description**: The unique identifier and a natural language description used in prompts [Agent/Registry/ToolRegistry.swift:10-12]().
*   **Parameters**: A JSON Schema-like dictionary defining expected keys and types [Agent/Registry/ToolRegistry.swift:13-13]().
*   **Required Parameters**: A list of keys that must be present for the tool to execute [Agent/Registry/ToolRegistry.swift:14-14]().
*   **Execute Closure**: A synchronous or asynchronous block that performs the actual logic, returning a `String` (usually JSON) [Agent/Registry/ToolRegistry.swift:15-15]().
*   **skipFollowUp**: A boolean indicating if the `AgentEngine` should skip the final LLM synthesis step after execution (e.g., for simple "Done" actions) [Agent/Registry/ToolRegistry.swift:17-17]().
*   **executeCanonical**: A specialized closure that returns a `CanonicalToolResult`, providing both a raw result and a user-friendly summary [Agent/Registry/ToolRegistry.swift:19-19]().

### Tool Data Flow: Natural Language to Execution

The following diagram illustrates how a user's natural language request is transformed into a validated tool call and executed via the registry.

**Tool Execution Lifecycle**
```mermaid
graph TD
    User["User Request"] -- "Inference" --> LLM["LLM tool_call JSON"]
    LLM -- "String" --> Parser["AgentEngine.parseToolCall()"]
    Parser -- "Normalization" --> Canonicalizer["AgentEngine.canonicalToolName()"]
    Canonicalizer -- "Lookup" --> Registry["ToolRegistry.find(name:)"]
    
    subgraph "Code Entity Space"
    Registry -- "Validation" --> Validator["ToolRegistry.validatesArguments()"]
    Validator -- "Execution" --> Handler["RegisteredTool.execute()"]
    Handler -- "System Access" --> iOS["iOS Frameworks (EventKit, HealthKit, etc.)"]
    end
    
    iOS -- "Result" --> Result["CanonicalToolResult"]
```
Sources: [Agent/Engine/ToolCallParser.swift:160-184](), [Agent/Registry/ToolRegistry.swift:8-25](), [Agent/Engine/ToolChain.swift:116-119]()

## ToolRegistry Management

The `ToolRegistry` class maintains a dictionary of all available tools and provides utility methods for filtering and validation.

### Key Functions
*   **register(_:)**: Adds a `RegisteredTool` to the internal storage [Agent/Registry/ToolRegistry.swift:65-68]().
*   **find(name:)**: Retrieves a tool by its primary name or one of its defined aliases [Agent/Registry/ToolRegistry.swift:75-80]().
*   **validatesArguments(_:for:)**: Checks if the provided argument dictionary contains all `requiredParameters` defined in the tool's contract [Agent/Registry/ToolRegistry.swift:105-115]().
*   **toolsFor(names:)**: Returns a filtered list of tools based on a set of allowed names, used to restrict the agent's capabilities per-skill [Agent/Registry/ToolRegistry.swift:90-94]().

Sources: [Agent/Registry/ToolRegistry.swift:60-116]()

## Native Handler Implementations

PhoneClaw includes five core native handlers that implement the `RegisteredTool` interface to interact with iOS system data.

| Handler | iOS Framework | Primary Tools |
| :--- | :--- | :--- |
| **Calendar** | `EventKit` | `calendar-create-event`, `calendar-query-events` |
| **Clipboard** | `UIKit` | `clipboard-write`, `clipboard-read` |
| **Contacts** | `Contacts` | `contacts-search`, `contacts-delete` |
| **Health** | `HealthKit` | `health-query-step-count`, `health-query-sleep` |
| **Reminders** | `EventKit` | `reminders-add-task`, `reminders-query` |

### Calendar Handler
Uses `EKEventStore` to manage user schedules. It handles complex date parsing (via `ISO8601DateFormatter`) and requires `NSCalendarUsageDescription` permissions.
*   **Implementation**: Defined in `Agent/Handlers/CalendarHandler.swift`.
*   **Logic**: The `execute` block typically checks for authorization, then uses `events(matching:)` for queries or `save(_:span:commit:)` for creation.

### Health Handler
Interfaces with `HKHealthStore`. It translates tool parameters like `metric: "steps"` into `HKQuantityTypeIdentifierStepCount`.
*   **Implementation**: Defined in `Agent/Handlers/HealthHandler.swift`.
*   **Logic**: Uses `HKStatisticsQuery` or `HKSampleQuery` to aggregate data over specified time ranges.

### Contacts & Reminders Handlers
Both utilize specialized search predicates. The Contacts handler uses `CNContactFetchRequest` with keys like `CNContactGivenNameKey`, while Reminders shares the `EKEventStore` infrastructure with Calendar but targets `EKEntityType.reminder`.

Sources: [Agent/Registry/ToolRegistry.swift:27-58](), [Agent/Engine/ToolChain.swift:26-38]()

## Tool Name Normalization & Aliases

To handle LLM hallucinations (e.g., the LLM calling `create_event` instead of `calendar-create-event`), `AgentEngine` employs a normalization pipeline in `ToolCallParser.swift`.

1.  **Trimming & Case Sensitivity**: Removes whitespace and converts to lowercase [Agent/Engine/ToolCallParser.swift:12-15]().
2.  **Hyphenation**: Replaces underscores (`_`) with hyphens (`-`) to match the canonical naming convention [Agent/Engine/ToolCallParser.swift:14-14]().
3.  **Alias Mapping**: Consults `ToolRegistry.canonicalName(for:)` to resolve known synonyms [Agent/Engine/ToolCallParser.swift:31-33]().
4.  **Suffix Matching**: If a `preferredSkillId` is known, the parser attempts to match the LLM's tool name against the allowed tools for that skill by stripping prefixes or matching suffixes (e.g., `search` matches `contacts-search`) [Agent/Engine/ToolCallParser.swift:35-68]().

**Normalization Logic Mapping**
```mermaid
graph LR
    Input["'create_event'"] --> Norm1["replace '_' with '-'"]
    Norm1 --> Norm2["'create-event'"]
    Norm2 --> RegistryLookup["ToolRegistry.canonicalName()"]
    RegistryLookup -- "Match Alias" --> Final["'calendar-create-event'"]
    
    subgraph "Registry Entities"
    RegistryLookup -.-> RegisteredTool["RegisteredTool(name: 'calendar-create-event', aliases: ['create-event'])"]
    end
```
Sources: [Agent/Engine/ToolCallParser.swift:7-71](), [Agent/Registry/ToolRegistry.swift:20-22]()

---

# Page: Live Mode (Real-Time Voice & Camera)

# Live Mode (Real-Time Voice & Camera)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Live/Core/LiveModeEngine.swift](Live/Core/LiveModeEngine.swift)
- [Live/Core/VoiceTurnController.swift](Live/Core/VoiceTurnController.swift)
- [Live/Turn/LiveOutputParser.swift](Live/Turn/LiveOutputParser.swift)
- [Live/Turn/LiveTurnProcessor.swift](Live/Turn/LiveTurnProcessor.swift)

</details>



Live Mode is PhoneClaw's low-latency, real-time interaction subsystem. It orchestrates a continuous pipeline of Voice Activity Detection (VAD), Automatic Speech Recognition (ASR), Multimodal LLM inference (Text + Vision), and Text-to-Speech (TTS). Unlike the standard chat interface, Live Mode uses a specialized state machine to handle interruptions, visual grounding via the camera, and conversation markers for fluid turn-taking.

## System Architecture

The orchestration is centered around the `LiveModeEngine`, which manages the lifecycle of a "Live Turn." The engine coordinates several independent services through a shared `AVAudioEngine` (managed by `LiveAudioIO`) to ensure Acoustic Echo Cancellation (AEC) and low-latency audio routing.

### Live Mode Data Flow
The following diagram illustrates how raw sensor data is transformed into agent actions and speech:

**Live Mode Orchestration Flow**
```mermaid
graph TD
    subgraph "Input Space"
        Mic["Microphone Input"]
        Cam["LiveCameraService"]
    end

    subgraph "Core Orchestration (LiveModeEngine)"
        VAD["VADService (Silero)"]
        VTC["VoiceTurnController"]
        ASR["ASRService (WhisperKit)"]
        LTP["LiveTurnProcessor"]
    end

    subgraph "Inference & Logic"
        INF["InferenceService (LiteRT/MLX)"]
        LOP["LiveOutputParser"]
    end

    subgraph "Output Space"
        TTS["TTSService (VITS/Piper)"]
        Orb["LiveOrb (UI)"]
    end

    Mic --> VAD
    VAD -- "speechStart/End" --> VTC
    VTC -- "Confirmed Samples" --> ASR
    ASR -- "Transcript" --> LTP
    Cam -- "CIImage" --> LTP
    LTP -- "Prompt + Image" --> INF
    INF -- "Token Stream" --> LOP
    LOP -- "Speech Tokens" --> TTS
    LOP -- "Skill Call" --> LTP
    TTS --> Orb
```
Sources: [Live/Core/LiveModeEngine.swift:97-112](), [Live/Turn/LiveTurnProcessor.swift:9-15]()

## Key Subsystems

### Audio Pipeline: VAD, ASR & TTS
The audio stack is designed for "Pipecat-style" interruption semantics. The `VADService` detects speech boundaries, while the `ASRService` provides streaming transcripts. To prevent the assistant from hearing itself, the system utilizes a shared `AVAudioEngine` with AEC enabled.
*   **VAD:** Powered by Silero VAD via FluidAudio.
*   **ASR:** Primary path uses WhisperKit; fallback to `sherpa-onnx`.
*   **TTS:** Uses VITS (for Chinese) and Piper (for English).

For details, see [Audio Pipeline: VAD, ASR & TTS](#5.1).

### Turn Processing & Output Parsing
Live Mode handles turns differently than text chat. It uses a specialized `VoiceTurnController` to manage the "grace window" between speech segments and a `LiveOutputParser` to handle streaming LLM markers.
*   **Markers:** The LLM uses markers like `✓` (Complete), `○` (Interrupted), and `◐` (Thinking) to signal its state [Live/Core/LiveModeEngine.swift:5-22]().
*   **Barge-in:** The system supports interruptions where user speech can cancel ongoing TTS playback [Live/Core/LiveModeEngine.swift:105-109]().

For details, see [Turn Processing & Output Parsing](#5.2).

### Live Mode UI & Camera
The visual experience is centered around the **LiveOrb**, a shader-based fluid visualizer that reacts to audio frequencies. The `LiveCameraService` provides real-time frames to the `LiveTurnProcessor`, allowing the model to "see" the user's environment during the conversation.

For details, see [Live Mode UI & Camera](#5.3).

### Live Model Management
Because Live Mode requires specific high-performance models for ASR and TTS (often distinct from the main LLM), it has a dedicated download and installation pipeline. This ensures that voice assets are optimized for the device's NPU/GPU.

For details, see [Live Model Download & Installation](#5.4).

## Implementation Details

### Turn Lifecycle State Machine
The `VoiceTurnController` manages the user's speaking state, decoupling raw VAD signals from actual turn confirmation to prevent jitter.

| State | Trigger | Action |
| :--- | :--- | :--- |
| `listening` | Default | Waiting for `speechStart` |
| `recording` | `handleSpeechStart()` | Accumulating PCM samples [VoiceTurnController.swift:81]() |
| `pendingStop` | `handleSpeechEnd()` | Starting `graceWindow` (100ms) [VoiceTurnController.swift:99]() |
| `confirmed` | Grace Expired | Triggering `onTurnConfirmed` [VoiceTurnController.swift:110]() |

Sources: [Live/Core/VoiceTurnController.swift:22-30](), [Live/Core/VoiceTurnController.swift:34-38]()

### Output Stream Parsing
The `LiveOutputParser` is a state machine that consumes raw LLM tokens and yields semantic events.

**Parser State Transitions**
```mermaid
stateDiagram-v2
    [*] --> awaitingMarker
    awaitingMarker --> streamingResponse : "Found ✓"
    awaitingMarker --> finished : "Found ○ or ◐"
    streamingResponse --> collectingToolCall : "Found <tool_call>"
    collectingToolCall --> finished : "Found </tool_call>"
    streamingResponse --> finished : "Stream End"
    finished --> [*]
```
Sources: [Live/Turn/LiveOutputParser.swift:10-30](), [Live/Turn/LiveOutputParser.swift:36-41]()

### Code Entity Map: Engine to Inference
This diagram bridges the high-level `LiveModeEngine` orchestration to the underlying `InferenceService` and `LiveOutputParser`.

| High-Level System | Code Entity (Class/Protocol) | File Path |
| :--- | :--- | :--- |
| **Orchestrator** | `LiveModeEngine` | [Live/Core/LiveModeEngine.swift:115]() |
| **Turn Logic** | `VoiceTurnController` | [Live/Core/VoiceTurnController.swift:32]() |
| **Turn Processor** | `LiveTurnProcessor` | [Live/Turn/LiveTurnProcessor.swift:28]() |
| **Token Parser** | `LiveOutputParser` | [Live/Turn/LiveOutputParser.swift:32]() |
| **Prompt Logic** | `PromptBuilder` | [PromptBuilder.swift]() |

Sources: [Live/Core/LiveModeEngine.swift](), [Live/Turn/LiveTurnProcessor.swift](), [Live/Turn/LiveOutputParser.swift]()

---

# Page: Audio Pipeline: VAD, ASR & TTS

# Audio Pipeline: VAD, ASR & TTS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/LiveVoice/LiveLocale.swift](LLM/LiveVoice/LiveLocale.swift)
- [LLM/LiveVoice/LiveVoiceConstants.swift](LLM/LiveVoice/LiveVoiceConstants.swift)
- [Live/Audio/LiveAudioIO.swift](Live/Audio/LiveAudioIO.swift)
- [Live/Audio/OrbAudioAnalyser.swift](Live/Audio/OrbAudioAnalyser.swift)
- [Live/TTS/TTSService.swift](Live/TTS/TTSService.swift)

</details>



The PhoneClaw audio pipeline is a real-time, on-device system designed for low-latency voice interaction. It manages the full lifecycle of a voice turn: from hardware microphone capture and Voice Activity Detection (VAD) to Automatic Speech Recognition (ASR) and Text-to-Speech (TTS) synthesis. The architecture is centered around a shared `AVAudioEngine` to enable system-level Acoustic Echo Cancellation (AEC), allowing the assistant to "hear" the user even while it is speaking.

## Shared Audio Infrastructure (LiveAudioIO)

The `LiveAudioIO` class acts as the central hub for all audio hardware interactions. It manages a single `AVAudioEngine` instance shared by both the input (microphone) and output (TTS) paths [Live/Audio/LiveAudioIO.swift:6-12]().

### Acoustic Echo Cancellation (AEC)
To prevent the assistant from hearing its own voice (echo), PhoneClaw utilizes iOS Voice Processing. By setting `.voiceChat` mode on `AVAudioSession` and enabling `isVoiceProcessingEnabled` on the `inputNode`, the system performs hardware-accelerated AEC [Live/Audio/LiveAudioIO.swift:71-73, 102-105](). This requires the `playerNode` (used for TTS) and the `inputNode` (used for VAD/ASR) to belong to the same engine instance so the system can subtract the output signal from the input [Live/Audio/LiveAudioIO.swift:6-8]().

### Data Flow & Resampling
The pipeline operates on two primary sample rates:
1.  **VAD/ASR Path**: 16kHz mono Float32 [Live/Audio/LiveAudioIO.swift:59-60]().
2.  **TTS/Playback Path**: 22050Hz mono Float32 (optimized for the *keqing* VITS model) [Live/Audio/LiveAudioIO.swift:61-62]().

`LiveAudioIO` installs a permanent tap on the `inputNode` [Live/Audio/LiveAudioIO.swift:98-100](). It uses `AVAudioConverter` to downsample the hardware input (typically 48kHz or 44.1kHz) to the 16kHz required by the Silero VAD and Whisper ASR engines [Live/Audio/LiveAudioIO.swift:118-153]().

### Audio Pipeline Entity Map

```mermaid
graph TD
    subgraph "Hardware & System"
        Mic["Microphone (inputNode)"]
        Spk["Speaker (outputNode)"]
        AEC["iOS VoiceProcessing (AEC/AGC)"]
    end

    subgraph "LiveAudioIO (Shared Engine)"
        TAP["inputNode.installTap"]
        CONV["AVAudioConverter (->16kHz)"]
        PLAYER["AVAudioPlayerNode"]
    end

    subgraph "Processing Services"
        VAD["VADService (Silero via FluidAudio)"]
        ASR["ASRService (WhisperKit / Sherpa)"]
        TTS["TTSService (Sherpa-ONNX VITS)"]
    end

    Mic --> AEC
    AEC --> TAP
    TAP --> CONV
    CONV -- "audioInputHandler" --> VAD
    CONV -- "audioInputBufferHandler" --> ASR
    TTS -- "playWAV" --> PLAYER
    PLAYER --> Spk
    PLAYER -. "Reference Signal" .-> AEC
```
**Sources**: [Live/Audio/LiveAudioIO.swift:4-15](), [Live/Audio/LiveAudioIO.swift:85-118](), [Live/TTS/TTSService.swift:12-14]()

---

## Voice Activity Detection (VAD)

The `VADService` determines when a user starts and stops speaking. It leverages the **Silero VAD** model, executed via the `FluidAudio` framework.

- **Input**: 16kHz mono PCM samples provided by `LiveAudioIO.audioInputHandler` [Live/Audio/LiveAudioIO.swift:21-23]().
- **State Management**: It transitions between `listening`, `speaking`, and `silence` states.
- **Visual Feedback**: The VAD state is used to drive the `LiveOrb` visualizer and the `VoiceTurnController` state machine.

---

## Automatic Speech Recognition (ASR)

The `ASRService` converts captured audio buffers into text. It supports a primary high-quality path and a fallback mechanism:
1.  **WhisperKit**: The primary engine for high-accuracy on-device transcription.
2.  **Sherpa-ONNX**: Used as a lightweight fallback or for specific localized requirements.

The service receives `AVAudioPCMBuffer` data directly from the `LiveAudioIO.audioInputBufferHandler` to minimize array copying and memory overhead [Live/Audio/LiveAudioIO.swift:25-26, 154]().

---

## Text-to-Speech (TTS)

The `TTSService` provides multi-lingual synthesis using the `sherpa-onnx` offline engine. It supports distinct models based on the system locale [Live/TTS/TTSService.swift:6-9]().

### Model Selection & Configuration
The service initializes different VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) models depending on the `LanguageService` resolution:

| Locale | Model Backend | Speaker ID | Characteristics |
| :--- | :--- | :--- | :--- |
| **Chinese (zh-CN)** | `vits-zh-hf-keqing` | 200 (Default Female) | Lexicon-based, ~136MB [Live/TTS/TTSService.swift:7, 136]() |
| **English (en-US)** | `vits-piper-en_US-libritts_r-medium` | 0 | eSpeak-ng-based, ~76MB [Live/TTS/TTSService.swift:8, 192]() |

### Implementation Details
- **Threading**: Uses 4 threads for synthesis to balance speed and memory on modern iOS P-cores [Live/TTS/TTSService.swift:113-114]().
- **Prosody**: For the Chinese *keqing* model, `lengthScale` is set to `0.9` to provide a more natural conversational pace compared to the default reading style [Live/TTS/TTSService.swift:115-116]().
- **Fallback**: If the ONNX models are not downloaded, the service falls back to the system `AVSpeechSynthesizer` [Live/TTS/TTSService.swift:14, 80-81]().

**Sources**: [Live/TTS/TTSService.swift:63-70](), [Live/TTS/TTSService.swift:89-139](), [Live/TTS/TTSService.swift:146-195]()

---

## Real-time Audio Visualization

The `OrbAudioAnalyser` provides frequency data to the `LiveOrb` UI component. It simulates the behavior of the WebAudio `AnalyserNode` [Live/Audio/OrbAudioAnalyser.swift:6-12]().

### FFT Processing (vDSP)
To maintain 60FPS performance on the main thread, the analyser uses the Accelerate framework:
1.  **Windowing**: Applies a Blackman window to the 32-sample input frame [Live/Audio/OrbAudioAnalyser.swift:138-139]().
2.  **Real FFT**: Uses `vDSP_fft_zrip` with a log2n of 5 (32 points) [Live/Audio/OrbAudioAnalyser.swift:20, 156]().
3.  **Magnitude Mapping**: Converts power to decibels and maps the range (default -100dB to -30dB) to a 0-255 scale for the UI [Live/Audio/OrbAudioAnalyser.swift:166-175]().
4.  **Envelope Coupling**: Since raw voice frequencies can be sparse, the analyser calculates the RMS envelope and couples it into the low-frequency bins to make the "Orb" pulse more dynamically with speech intensity [Live/Audio/OrbAudioAnalyser.swift:118-128, 177-181]().

### Code Entity to UI Mapping

```mermaid
graph LR
    subgraph "Audio Thread (LiveAudioIO)"
        TAP["inputNode Tap"]
        OUT["playerNode Output"]
    end

    subgraph "OrbAudioAnalyser (Logic)"
        FFT["vDSP_fft_zrip"]
        RMS["vDSP_rmsqv (Envelope)"]
        PUB["pubPtr (Shared Memory)"]
    end

    subgraph "OrbSceneView (UI)"
        DL["CADisplayLink"]
        UNIFORM["Shader Uniforms"]
    end

    TAP -- "visualisationInputRawHandler" --> FFT
    OUT -- "visualisationOutputHandler" --> FFT
    FFT --> RMS
    RMS --> PUB
    PUB -- "lock-protected read" --> DL
    DL --> UNIFORM
```
**Sources**: [Live/Audio/OrbAudioAnalyser.swift:113-115](), [Live/Audio/OrbAudioAnalyser.swift:16-44](), [Live/Audio/LiveAudioIO.swift:28-38]()

---

## Localization & Personas

The audio pipeline behavior and prompts are defined in `LiveLocale.swift`. This centralizes the persona name, system prompts, and status strings for different languages [LLM/LiveVoice/LiveLocale.swift:3-9]().

- **Persona**: The assistant identifies as "手机龙虾" (PhoneClaw) in Chinese and "PhoneClaw" in English [LLM/LiveVoice/LiveLocale.swift:91, 132]().
- **Turn Markers**: The pipeline uses specific tokens to manage real-time flow:
    - `✓`: User utterance is complete; proceed with reply [LLM/LiveVoice/LiveLocale.swift:95, 137]().
    - `○`: User was cut off; ignore or wait [LLM/LiveVoice/LiveLocale.swift:95, 137]().
    - `◐`: User is thinking; stay in listening state [LLM/LiveVoice/LiveLocale.swift:95, 137]().

**Sources**: [LLM/LiveVoice/LiveLocale.swift:17-33](), [LLM/LiveVoice/LiveLocale.swift:88-124](), [LLM/LiveVoice/LiveLocale.swift:131-170]()

---

# Page: Turn Processing & Output Parsing

# Turn Processing & Output Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Live/Core/LiveModeEngine.swift](Live/Core/LiveModeEngine.swift)
- [Live/Core/VoiceTurnController.swift](Live/Core/VoiceTurnController.swift)
- [Live/Turn/LiveOutputParser.swift](Live/Turn/LiveOutputParser.swift)
- [Live/Turn/LiveTurnProcessor.swift](Live/Turn/LiveTurnProcessor.swift)

</details>



The Live Mode subsystem manages real-time conversation turns through a coordinated pipeline of state machines and parsers. Unlike the standard chat mode, Live Mode must handle non-deterministic user behavior such as interruptions, background noise (VAD jitter), and partial LLM completions indicated by semantic markers.

## Voice Turn Lifecycle

The lifecycle of a user turn is managed by the `VoiceTurnController` [Live/Core/VoiceTurnController.swift:32-33](). This class decouples raw Voice Activity Detection (VAD) signals from finalized turn decisions using a state machine and a grace window.

### VoiceTurnController State Machine

The controller moves through three primary phases to ensure speech segments are correctly merged:

1.  **`listening`**: The system is waiting for the user to start speaking [Live/Core/VoiceTurnController.swift:35]().
2.  **`recording`**: VAD has detected `speechStart`. The controller begins accumulating audio samples [Live/Core/VoiceTurnController.swift:36, 81-83]().
3.  **`pendingStop`**: VAD has detected `speechEnd`. The controller enters a "grace window" (default 100ms) to account for natural pauses or VAD boundary jitter [Live/Core/VoiceTurnController.swift:37, 44, 99]().

If the user resumes speaking during the `graceWindow`, the controller transitions back to `recording` and merges the new samples into the current turn [Live/Core/VoiceTurnController.swift:85-90](). If the window expires, the turn is `confirmed`, and the aggregated samples are delivered via `onTurnConfirmed` [Live/Core/VoiceTurnController.swift:110]().

### Diagram: User Turn Confirmation Logic
```mermaid
graph TD
    subgraph "VoiceTurnController State Machine"
    S1["[Phase: .listening]"] -- "handleSpeechStart()" --> S2["[Phase: .recording]"]
    S2 -- "handleSpeechEnd()" --> S3["[Phase: .pendingStop]"]
    S3 -- "graceWindow (100ms) expires" --> S4["[Confirmed] -> onTurnConfirmed"]
    S3 -- "handleSpeechStart() (Resume)" --> S2
    S4 --> S1
    end

    subgraph "Code Entities"
    VTC["VoiceTurnController"]
    RS["RealSleeper"]
    end

    VTC -. "manages" .-> S1
    S3 -. "uses" .-> RS
```
Sources: [Live/Core/VoiceTurnController.swift:22-30](), [Live/Core/VoiceTurnController.swift:78-124]()

---

## Turn Processing Orchestration

The `LiveTurnProcessor` acts as the bridge between the `LiveModeEngine` and the inference layer. It transforms ASR transcripts and camera frames into structured prompts and manages the resulting token stream [Live/Turn/LiveTurnProcessor.swift:6-14]().

### Processing Workflow
1.  **Prompt Construction**: Uses `PromptBuilder.buildLiveVoiceUserPrompt` to combine the user's transcript, locale settings, and vision status [Live/Turn/LiveTurnProcessor.swift:73-77]().
2.  **Inference Call**: Triggers `inference.generateLive`, passing current image frames (if any) and maintaining KV cache continuity [Live/Turn/LiveTurnProcessor.swift:80]().
3.  **Stream Wrapping**: Wraps the raw `AsyncThrowingStream<String, Error>` into a `LiveOutputEvent` stream using `LiveOutputParser` [Live/Turn/LiveTurnProcessor.swift:82, 95-124]().

Sources: [Live/Turn/LiveTurnProcessor.swift:28-57](), [Live/Turn/LiveTurnProcessor.swift:66-83]()

---

## Output Parsing & Semantic Markers

Live Mode uses a specific set of markers at the start of LLM responses to signal the model's "intent" regarding the current turn. The `LiveOutputParser` processes the incoming token stream to detect these markers and handle tool calls.

### Completion Markers
The system prompt instructs the model to prefix every response with one of three markers:

| Marker | Character | Meaning | Action |
| :--- | :--- | :--- | :--- |
| **Complete** | `✓` | The model has a full answer. | Strips marker and streams remaining text to TTS [Live/Turn/LiveOutputParser.swift:124-130](). |
| **Interrupted** | `○` | User interrupted; model acknowledges. | Silent exit; no TTS output [Live/Core/LiveModeEngine.swift:11](), [Live/Turn/LiveOutputParser.swift:120-123](). |
| **Thinking** | `◐` | Model needs more time or is processing. | Triggers incomplete-turn timeout logic [Live/Core/LiveModeEngine.swift:12](), [Live/Turn/LiveOutputParser.swift:120-123](). |

### Skill Call Detection
The parser also monitors the stream for `<tool_call>` tags. If detected, it transitions from `streamingResponse` to `collectingToolCall` [Live/Turn/LiveOutputParser.swift:39, 181-187](). Once the closing `</tool_call>` tag is received, the JSON is parsed into a `LiveSkillCall` event [Live/Turn/LiveOutputParser.swift:152-166]().

### Diagram: LiveOutputParser State Transitions
```mermaid
stateDiagram-v2
    [*] --> awaitingMarker
    
    awaitingMarker --> streamingResponse : "Received '✓'"
    awaitingMarker --> finished : "Received '○' or '◐'"
    awaitingMarker --> streamingResponse : "No marker (Loose Mode)"
    
    streamingResponse --> collectingToolCall : "Found '<tool_call>'"
    streamingResponse --> finished : "Stream End / .done"
    
    collectingToolCall --> finished : "Found '</tool_call>'"
    
    finished --> [*]
```
Sources: [Live/Turn/LiveOutputParser.swift:10-30](), [Live/Turn/LiveOutputParser.swift:106-172]()

---

## Incomplete Turn Logic

When the model outputs an incomplete marker (`○` or `◐`), or when a turn ends without a definitive conclusion, the `LiveModeEngine` employs timeout logic to maintain conversation flow.

1.  **Marker Timeouts**: `LiveIncompleteTurnType` defines specific durations for follow-ups:
    *   `.short` (`○`): 5.0 seconds [Live/Core/LiveModeEngine.swift:18]().
    *   `.long` (`◐`): 10.0 seconds [Live/Core/LiveModeEngine.swift:19]().
2.  **Timeout Task**: If a marker is received, a `Task` is scheduled [Live/Core/LiveModeEngine.swift:194](). If the user does not speak before the timeout, the engine may inject a "follow-up" prompt to nudge the model to complete its thought.
3.  **Safety Guard**: `LiveTurnProcessor` enforces a `maxOutputTokens` limit (default 200) to prevent the model from entering long-winded loops in a voice context [Live/Turn/LiveTurnProcessor.swift:43, 111-113]().

Sources: [Live/Core/LiveModeEngine.swift:5-22](), [Live/Turn/LiveTurnProcessor.swift:98-114]()

---

# Page: Live Mode UI & Camera

# Live Mode UI & Camera

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Live/Audio/OrbAudioAnalyser.swift](Live/Audio/OrbAudioAnalyser.swift)
- [Live/Camera/LiveCameraService.swift](Live/Camera/LiveCameraService.swift)
- [Live/Debug/LiveComponentTest.swift](Live/Debug/LiveComponentTest.swift)
- [Live/Debug/LiveMetrics.swift](Live/Debug/LiveMetrics.swift)

</details>



The Live Mode user interface provides a real-time, multimodal interaction layer for PhoneClaw. It integrates high-performance audio visualization, a background camera service for vision-grounded conversation, and telemetry tooling to monitor the performance of the on-device inference pipeline.

## System Architecture

The Live Mode UI layer bridges the gap between the low-level audio/vision services and the user's visual experience. It is composed of the primary `LiveModeUI` view, the `LiveOrb` visualizer, and the `LiveCameraService`.

### Code Entity Map: UI & Vision

The following diagram maps the natural language concepts of the Live interface to their corresponding classes and functions in the codebase.

| Natural Language Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Visualizer** | `LiveOrb` | Metal-based animated sphere responding to audio. |
| **Audio Analyser** | `OrbAudioAnalyser` | FFT processor providing frequency data to the Orb. |
| **Camera Feed** | `LiveCameraService` | Manages `AVCaptureSession` and periodic frame snapshots. |
| **Debug Metrics** | `LiveTurnMetrics` | Tracks E2E latency (ASR, TTFB, TTS) for every turn. |
| **Test Harness** | `LiveComponentTest` | Validation suite for VAD and TTS availability. |

**Diagram: UI and Vision Service Mapping**
```mermaid
graph TD
    subgraph "UI Space"
        A["LiveModeUI (SwiftUI View)"]
        B["LiveOrb (Metal View)"]
    end

    subgraph "Vision Space"
        C["LiveCameraService"]
        D["AVCaptureSession"]
    end

    subgraph "Audio Analysis"
        E["OrbAudioAnalyser"]
        F["vDSP_fft_zrip"]
    end

    A --> B
    B -- "reads bins from" --> E
    E -- "uses Accelerate" --> F
    A -- "starts/stops" --> C
    C -- "wraps" --> D
```
Sources: [Live/Audio/OrbAudioAnalyser.swift:16-16](), [Live/Camera/LiveCameraService.swift:10-10](), [Live/Debug/LiveMetrics.swift:9-9](), [Live/Debug/LiveComponentTest.swift:10-10]()

---

## Live Camera Service

The `LiveCameraService` manages the device's camera to provide visual context to the multimodal LLM. It operates an `AVCaptureSession` and captures frames at a fixed interval rather than a continuous high-frame-rate stream to conserve battery and compute resources.

### Key Implementation Details
- **Threading**: All session operations (start, stop, configuration) are serialized on a private serial `DispatchQueue` named `com.phoneclaw.livecam` [Live/Camera/LiveCameraService.swift:34-34]().
- **Frame Sampling**: It uses a `DispatchSourceTimer` to trigger frame captures every 3 seconds [Live/Camera/LiveCameraService.swift:41-42]().
- **Snapshot Logic**: The latest frame is stored as a `CIImage` in a `FrameSnapshot` struct [Live/Camera/LiveCameraService.swift:22-25](). These snapshots have a `freshnessWindow` of 6 seconds; if a request for a frame occurs after this window, the service returns `nil` to prevent stale visual grounding [Live/Camera/LiveCameraService.swift:207-214]().
- **Resolution**: The session uses the `.medium` preset to balance detail and performance [Live/Camera/LiveCameraService.swift:107-107]().

Sources: [Live/Camera/LiveCameraService.swift:10-51](), [Live/Camera/LiveCameraService.swift:106-162](), [Live/Camera/LiveCameraService.swift:207-214]()

---

## Orb Audio Analyser

The `OrbAudioAnalyser` is responsible for transforming raw PCM audio data into frequency bins used to animate the `LiveOrb`. It is designed for real-time performance with zero-allocation in its processing loop.

### FFT Processing Pipeline
The analyser implements a 32-point real FFT using Apple's Accelerate framework (`vDSP`).

1.  **Windowing**: Applies a Blackman window to the 32 most recent samples to reduce spectral leakage [Live/Audio/OrbAudioAnalyser.swift:138-139]().
2.  **Complex Packing**: Uses `vDSP_ctoz` to pack interleaved real samples into a split-complex format [Live/Audio/OrbAudioAnalyser.swift:145-149]().
3.  **FFT Execution**: Performs the FFT via `vDSP_fft_zrip` with a `log2n` of 5 [Live/Audio/OrbAudioAnalyser.swift:151-156]().
4.  **Normalization**: Converts power to decibels and maps the values to a 0-255 scale for visual consumption [Live/Audio/OrbAudioAnalyser.swift:161-175]().
5.  **Microphone Envelope**: Because sparse FFT bins can feel "weak" for human speech on iOS, the analyser calculates the RMS (Root Mean Square) volume and injects it into the low-frequency bins to make the Orb respond more dynamically to speech intensity [Live/Audio/OrbAudioAnalyser.swift:118-128]().

**Diagram: Audio Data Flow to Visualizer**
```mermaid
sequenceDiagram
    participant Mic as "AVAudioEngine (Mic)"
    participant Analyser as "OrbAudioAnalyser"
    participant FFT as "vDSP (Accelerate)"
    participant Orb as "LiveOrb (Metal)"

    Mic->>Analyser: process(pointer:count:)
    Analyser->>Analyser: Apply Blackman Window
    Analyser->>FFT: vDSP_ctoz (Pack)
    Analyser->>FFT: vDSP_fft_zrip (FFT)
    Analyser->>Analyser: Calculate RMS Envelope
    Analyser->>Analyser: Smooth & Map to 0-255
    Orb->>Analyser: Read pubPtr (16 bins)
```
Sources: [Live/Audio/OrbAudioAnalyser.swift:16-46](), [Live/Audio/OrbAudioAnalyser.swift:114-181]()

---

## Debugging & Metrics

To ensure the "Live" experience remains fluid, the system includes structured telemetry and component tests.

### Live Turn Metrics
The `LiveTurnMetrics` struct captures timestamps for every stage of a voice turn [Live/Debug/LiveMetrics.swift:9-28](). It calculates critical performance indicators:
- **ASR Latency**: Time to transcribe speech [Live/Debug/LiveMetrics.swift:35-37]().
- **LLM TTFB**: Time to First Token from the language model [Live/Debug/LiveMetrics.swift:39-42]().
- **E2E Latency**: Total time from when the user stops speaking to when the first TTS audio chunk is ready [Live/Debug/LiveMetrics.swift:59-62]().

The `summary()` function outputs a formatted log line such as:
`[Live Metrics] Turn#123 E2E=450ms (speech=1200ms ASR=100ms TTFB=200ms 1st_sent=300ms TTS=50ms) tokens=45` [Live/Debug/LiveMetrics.swift:66-79]().

### Component Testing
The `LiveComponentTest` utility provides manual verification routines:
- `runTTSOnly()`: Initializes `LiveAudioIO` and `TTSService` to verify audio playback [Live/Debug/LiveComponentTest.swift:13-40]().
- `runLiveLoop()`: Orchestrates a full 30-second E2E test involving VAD, ASR, LLM, and TTS [Live/Debug/LiveComponentTest.swift:73-90]().

Sources: [Live/Debug/LiveMetrics.swift:9-82](), [Live/Debug/LiveComponentTest.swift:10-155]()

---

# Page: Live Model Download & Installation

# Live Model Download & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLM/MLX/Installation/LiveDownloadPlanner.swift](LLM/MLX/Installation/LiveDownloadPlanner.swift)
- [LLM/MLX/Installation/LiveModelDefinition.swift](LLM/MLX/Installation/LiveModelDefinition.swift)
- [LLM/MLX/Installation/LiveModelDownloader.swift](LLM/MLX/Installation/LiveModelDownloader.swift)
- [LLM/MLX/Installation/LiveModelInstallFinalizer.swift](LLM/MLX/Installation/LiveModelInstallFinalizer.swift)
- [LLM/MLX/Installation/LiveModelStore.swift](LLM/MLX/Installation/LiveModelStore.swift)

</details>



Live Mode requires a specific suite of models for Automatic Speech Recognition (ASR), Text-to-Speech (TTS), and Voice Activity Detection (VAD). These models are managed independently from the primary LLM inference models to allow for granular updates and reduced initial download sizes.

## Overview

The Live Model installation system handles the discovery, resumable download, validation, and final placement of voice-related assets. It utilizes a multi-stage pipeline to ensure that large binary files (ONNX and CoreML models) are correctly installed before Live Mode becomes available to the user.

### Key Classes and Roles

| Class | Responsibility |
| :--- | :--- |
| `LiveModelAsset` | Data structure defining a single model's repository, required files, and local path mapping [LLM/MLX/Installation/LiveModelDefinition.swift:9-43](). |
| `LiveModelDefinition` | A registry of predefined assets for ASR, TTS, and VAD across supported languages (Chinese and English) [LLM/MLX/Installation/LiveModelDefinition.swift:45-210](). |
| `LiveDownloadPlanner` | Resolves remote repository structures into concrete file download plans, handling directory prefixes and exclusions [LLM/MLX/Installation/LiveDownloadPlanner.swift:31-43](). |
| `LiveModelStore` | The high-level orchestrator that manages the download lifecycle, UI state updates, and resumability [LLM/MLX/Installation/LiveModelStore.swift:10-86](). |
| `LiveModelInstallFinalizer` | Handles post-download validation and atomic moving of assets from staging to production directories [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:3-25](). |

**Sources:** [LLM/MLX/Installation/LiveModelDefinition.swift](), [LLM/MLX/Installation/LiveDownloadPlanner.swift](), [LLM/MLX/Installation/LiveModelStore.swift](), [LLM/MLX/Installation/LiveModelInstallFinalizer.swift]()

---

## Data Flow: From Repository to Local Storage

The following diagram illustrates how a `LiveModelAsset` definition is transformed into a local installation through the interaction of the planner, downloader, and finalizer.

### Model Installation Lifecycle
```mermaid
graph TD
    subgraph "Remote Repositories (HuggingFace / Mirrors)"
        HF["huggingface.co / hf-mirror.com"]
    end

    subgraph "Planning Phase"
        Def["LiveModelDefinition"] -->|Asset Metadata| Planner["LiveDownloadPlanner"]
        Planner -->|fetchTree API| HF
        Planner -->|Map Remote to Local| Plan["LiveAssetDownloadPlan"]
    end

    subgraph "Execution Phase"
        Store["LiveModelStore"] -->|Execute Plan| Downloader["ResumableAssetDownloader"]
        Downloader -->|Download Bytes| Staging["Documents/models/.downloads/"]
    end

    subgraph "Finalization Phase"
        Staging -->|Validate Files| Finalizer["LiveModelInstallFinalizer"]
        Finalizer -->|Atomic Move| Prod["Documents/models/&lt;directoryName&gt;/"]
    end

    Plan --> Store
    Finalizer -->|Success| State["installState = .downloaded"]
```
**Sources:** [LLM/MLX/Installation/LiveDownloadPlanner.swift:46-95](), [LLM/MLX/Installation/LiveModelStore.swift:88-152](), [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:27-54]()

---

## Implementation Details

### 1. Model Definitions (`LiveModelAsset`)
Assets are defined with specific repository IDs and `requiredFiles` to ensure the system only marks an installation as complete if the critical weights and configuration files are present [LLM/MLX/Installation/LiveModelDefinition.swift:20-22]().

*   **ASR**: Uses `sherpa-onnx-streaming-zipformer` for incremental streaming support [LLM/MLX/Installation/LiveModelDefinition.swift:47-50]().
*   **TTS**: Uses `vits-zh-hf-keqing` (Chinese) and `vits-piper-en_US-libritts_r-medium` (English) [LLM/MLX/Installation/LiveModelDefinition.swift:68-72, 154-158]().
*   **VAD**: Uses `silero-vad-coreml` [LLM/MLX/Installation/LiveModelDefinition.swift:85-89]().

### 2. The Planning Process
`LiveDownloadPlanner` performs a recursive tree fetch from the hosting provider (defaulting to `hf-mirror.com` for performance) [LLM/MLX/Installation/LiveDownloadPlanner.swift:32-35](). It filters the remote file list using:
*   **repositoryPathPrefix**: Used when a repository contains multiple model variants (e.g., WhisperKit) to only download a specific subdirectory [LLM/MLX/Installation/LiveModelDefinition.swift:14-19]().
*   **excludePatterns**: Prevents downloading unnecessary files like `.gitattributes` or large training scripts [LLM/MLX/Installation/LiveModelDefinition.swift:23-24]().

### 3. Orchestration and State Management
`LiveModelStore` maintains the `ModelInstallState`. It aggregates progress across multiple assets (ASR, TTS, VAD) into a single unified progress metric for the UI [LLM/MLX/Installation/LiveModelStore.swift:180-188]().

### Code Entity Association
The following diagram maps the logical steps of the installation to the specific functions in the codebase.

```mermaid
sequenceDiagram
    participant UI as View/Settings
    participant LMS as LiveModelStore
    participant LDP as LiveDownloadPlanner
    participant RAD as ResumableAssetDownloader
    participant LIF as LiveModelInstallFinalizer

    UI->>LMS: downloadAll()
    LMS->>LDP: makePlans(for: missingAssets)
    LDP-->>LMS: [LiveAssetDownloadPlan]
    
    loop For each Asset in Plan
        LMS->>RAD: download(asset: asset)
        RAD-->>LMS: applyDownloadProgress(snapshot)
        RAD-->>LMS: DownloadProgressSnapshot (Complete)
        LMS->>LIF: validateRequiredFiles(requiredFiles, at: staging)
        LMS->>LIF: finalize(stagingDirectory, finalDirectory)
    end
    
    LMS-->>UI: installState = .downloaded
```
**Sources:** [LLM/MLX/Installation/LiveModelStore.swift:50-63, 115-148](), [LLM/MLX/Installation/LiveDownloadPlanner.swift:38-43](), [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:4-8, 27-30]()

---

## Error Handling and Validation

### File Validation
Before moving a model from staging to the production directory, `LiveModelInstallFinalizer` performs two checks:
1.  **Existence**: Ensures every file listed in `requiredFiles` exists [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:9-14]().
2.  **Integrity**: Checks that files are not empty (size > 0) and that required directories contain at least one non-empty file [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:16-23]().

### Atomic Finalization
To prevent partial installations if the app crashes or the disk becomes full during the move, `finalize` implements a backup-and-swap strategy:
1.  Existing models are moved to a temporary `.old` backup directory [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:32-41]().
2.  The new staging directory is moved to the final destination [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:44]().
3.  If successful, the backup is deleted; if the move fails, the backup is restored [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:45-51]().

**Sources:** [LLM/MLX/Installation/LiveModelInstallFinalizer.swift:4-54]()

---

# Page: Multimodal Input Handling

# Multimodal Input Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [Agent/AudioCaptureService.swift](Agent/AudioCaptureService.swift)
- [Agent/Engine/ChatAttachments.swift](Agent/Engine/ChatAttachments.swift)

</details>



PhoneClaw supports multimodal interaction by allowing users to attach images and audio recordings to chat messages. These inputs are normalized into standard formats before being processed by the `AgentEngine` and passed to the underlying LLM backends (LiteRT or MLX).

## Audio Capture and Normalization

The audio pipeline handles recording from the device microphone, converting the stream into a normalized 16kHz PCM format, and wrapping it in a `ChatAudioAttachment` for the conversation history.

### AudioCaptureService
The `AudioCaptureService` manages the recording lifecycle using `AVAudioRecorder` [Agent/AudioCaptureService.swift:24-38](). It records high-quality audio in M4A (AAC) format at 44.1kHz to a temporary file [Agent/AudioCaptureService.swift:116-124]().

Upon completion, the service decodes the file into a `AudioCaptureSnapshot` containing raw PCM floats [Agent/AudioCaptureService.swift:168-171](). This snapshot is then used to construct the final attachment.

### ChatAudioAttachment
The `ChatAudioAttachment` struct serves as the persistent representation of audio in a `ChatMessage` [Agent/Engine/ChatAttachments.swift:90-95](). It performs two critical normalization steps:
1.  **WAV Construction**: Converts raw PCM floats into a standard 16-bit Mono WAV `Data` object [Agent/Engine/ChatAttachments.swift:167-204]().
2.  **Waveform Generation**: Generates a simplified amplitude array (36 buckets) for UI rendering [Agent/Engine/ChatAttachments.swift:139-165]().

### Audio Data Flow
The following diagram illustrates the transition from hardware recording to the `ChatAudioAttachment` used by the agent.

**Diagram: Audio Input Code Entity Mapping**
```mermaid
graph TD
    subgraph "Hardware/AVFoundation"
        A["AVAudioRecorder"] -- "records to .m4a" --> B["Temporary File"]
    end

    subgraph "Processing (AudioCaptureService.swift)"
        B -- "decodeAudioFile()" --> C["AudioCaptureSnapshot"]
        C -- "PCM [Float]" --> D["AudioInput.from()"]
    end

    subgraph "Entity Space (ChatAttachments.swift)"
        D -- "makeWAVData()" --> E["ChatAudioAttachment.wavData"]
        D -- "makeWaveform()" --> F["ChatAudioAttachment.waveform"]
    end

    E --> G["ChatMessage.audio"]
    F --> G
```
**Sources:** [Agent/AudioCaptureService.swift:103-128](), [Agent/AudioCaptureService.swift:168-180](), [Agent/Engine/ChatAttachments.swift:111-129]()

---

## Image Processing Pipeline

Images are processed to ensure they fit within memory constraints while maintaining enough detail for VLM (Vision-Language Model) reasoning.

### ChatImageAttachment
When an image is provided to the `AgentEngine`, it is encapsulated in a `ChatImageAttachment` [Agent/Engine/ChatAttachments.swift:7-11](). The pipeline enforces the following constraints:
*   **Maximum Dimension**: Images are resized so their longest side does not exceed 1024px [Agent/Engine/ChatAttachments.swift:10]().
*   **Compression**: Images are compressed as JPEGs with a quality factor of 0.78 [Agent/Engine/ChatAttachments.swift:11]().
*   **Cross-Platform Compatibility**: Uses `PlatformImage` typealias to handle `UIImage` on iOS and `CIImage` in macOS CLI environments [Agent/AgentEngine.swift:8-12]().

### Image Normalization Logic
The function `preparedImage(_:maxDimension:)` uses `UIGraphicsImageRenderer` to perform aspect-fit scaling [Agent/Engine/ChatAttachments.swift:40-60](). This ensures that the LLM receives a consistent input size regardless of the original photo resolution.

**Diagram: Image Normalization Pipeline**
```mermaid
graph LR
    subgraph "Input Space"
        Input["PlatformImage (UIImage/CIImage)"]
    end

    subgraph "Transformation (ChatImageAttachment.preparedImage)"
        Scale["Calculate Scale (max 1024px)"]
        Render["UIGraphicsImageRenderer"]
    end

    subgraph "Storage Space"
        JPEG["JPEG Data (0.78 quality)"]
        Attachment["ChatImageAttachment"]
    end

    Input --> Scale
    Scale --> Render
    Render --> JPEG
    JPEG --> Attachment
```
**Sources:** [Agent/Engine/ChatAttachments.swift:21-37](), [Agent/Engine/ChatAttachments.swift:40-60]()

---

## Multimodal Attachment Integration

Attachments are linked to `ChatMessage` objects, allowing the `AgentEngine` to build multimodal prompts.

### Data Flow to LLM
When `AgentEngine.processInput` is called, it takes `images` and `audio` as optional parameters [Agent/AgentEngine.swift:6-7](). These are converted into `ChatImageAttachment` and `ChatAudioAttachment` and stored in the `ChatMessage` [Agent/Engine/ChatAttachments.swift:7-95]().

### Image Follow-up Re-grounding
A specific feature, `ENABLE_IMAGE_FOLLOWUP_REGROUNDING`, allows the agent to maintain context of previously sent images during a conversation [Agent/AgentEngine.swift:62-87](). This mechanism ensures that if a user asks "What's in this photo?" followed by "What color is it?", the agent can re-reference the image data from the previous turn's `ChatImageAttachment` to provide an accurate answer.

### Summary of Multimodal Entities

| Entity | Primary File | Responsibility | Format |
| :--- | :--- | :--- | :--- |
| `AudioCaptureService` | `AudioCaptureService.swift` | Hardware interaction & recording | M4A (AAC) |
| `ChatAudioAttachment` | `ChatAttachments.swift` | Normalization & waveform generation | WAV (16kHz PCM) |
| `ChatImageAttachment` | `ChatAttachments.swift` | Resizing & compression | JPEG (1024px) |
| `AudioCaptureSnapshot`| `AudioCaptureService.swift` | Intermediate decoded audio state | `[Float]` PCM |

**Sources:** [Agent/AgentEngine.swift:82-88](), [Agent/AudioCaptureService.swift:5-11](), [Agent/Engine/ChatAttachments.swift:7-11](), [Agent/Engine/ChatAttachments.swift:90-95]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [App/PhoneClawApp.swift](App/PhoneClawApp.swift)
- [App/piz_compressed.exr](App/piz_compressed.exr)
- [App/studio_env.hdr](App/studio_env.hdr)
- [Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png](Assets.xcassets/AppIcon.appiconset/AppIcon-1024.png)

</details>



The User Interface (UI) layer of PhoneClaw is built using SwiftUI, providing the visual and interactive components of the application. This section offers a high-level overview of the main UI areas, including the primary chat interface, the design system, and various configuration views. For detailed information on each component, please refer to the linked child pages.

## UI Architecture Overview

The PhoneClaw UI is primarily centered around the `ContentView`, which serves as the main chat interface. This view orchestrates the display of messages, user input mechanisms, and the rendering of assistant responses. Beyond the core chat experience, the application includes dedicated views for managing settings and permissions, as well as a robust design system (`Theme`) to ensure a consistent look and feel.

The application's entry point is defined in `PhoneClawApp.swift`, where `ContentView` is instantiated as the root view of the `WindowGroup` [App/PhoneClawApp.swift:28-30]().

```mermaid
graph TD
    A[PhoneClawApp] --> B{WindowGroup}
    B --> C[ContentView]
    C --> D[Chat Interface]
    C --> E[Settings & Configuration]
    C --> F[Theme Design System]

    D --> D1[Message List]
    D --> D2[Input Controls]
    D --> D3[Response Rendering]

    E --> E1[ConfigurationsView]
    E --> E2[SkillsManagerView]
    E --> E3[AppPermissions]

    F --> F1[Design Tokens]
    F --> F2[Styling]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
```
Sources:
- [App/PhoneClawApp.swift:28-30]()

## Chat Interface & Response Rendering

The core of the PhoneClaw user experience is the chat interface, primarily managed by `ContentView`. This area is responsible for displaying the conversation history, handling various forms of user input (text, voice, images, files), and rendering the assistant's responses in a rich and interactive manner. Assistant messages can include Markdown, skill cards, "THINK" blocks, and audio waveforms.

For a comprehensive breakdown of the `ContentView` architecture, including message list management, voice input mechanisms (hold-to-talk, ASR warmup), photo/file pickers, scroll management, and the `ResponseUI` component for rendering diverse assistant messages, see [Chat Interface & Response Rendering](#7.1).

## Settings, Permissions & Skills Manager

Beyond the main chat, PhoneClaw provides several views for user configuration and management. These include `ConfigurationsView` for general settings like model selection and backend toggling, `SkillsManagerView` for enabling or disabling agent skills, and `AppPermissions` for handling system-level permissions (e.g., calendar, contacts, microphone). The application's visual consistency is maintained through the `Theme` design token system, which centralizes styling definitions.

For an in-depth look at `ConfigurationsView`, `SkillsManagerView`, `AppPermissions` flows, and the `Theme` design token system, refer to [Settings, Permissions & Skills Manager](#7.2).

```mermaid
graph TD
    A[User Interaction] --> B[ContentView]
    B --> C[Chat Interface]
    B --> D[Settings & Configuration]

    C --> C1[Message Input]
    C --> C2[Message Display]
    C --> C3[ResponseUI]

    D --> D1[ConfigurationsView]
    D --> D2[SkillsManagerView]
    D --> D3[AppPermissions]

    D1 --> D1a[Model Selection]
    D1 --> D1b[Backend Toggle]
    D1 --> D1c[System Prompt Editor]

    D2 --> D2a[Enable/Disable Skills]
    D2 --> D2b[Reload Skills]

    D3 --> D3a[Microphone Permission]
    D3 --> D3b[Camera Permission]
    D3 --> D3c[Calendar Permission]
    D3 --> D3d[Contacts Permission]
    D3 --> D3e[Health Permission]

    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
```
Sources:
- [App/PhoneClawApp.swift:28-30]()

---

# Page: Chat Interface & Response Rendering

# Chat Interface & Response Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/Engine/ChatAttachments.swift](Agent/Engine/ChatAttachments.swift)
- [Agent/Engine/ChatMessage.swift](Agent/Engine/ChatMessage.swift)
- [App/PhoneClawApp.swift](App/PhoneClawApp.swift)

</details>



The chat interface is the primary interaction layer of PhoneClaw, centered around `ContentView`. It orchestrates the flow between user input (text, voice, images), the `AgentEngine` orchestration layer, and the visual rendering of complex assistant responses including Markdown, skill execution cards, and audio waveforms.

## ContentView Architecture

`ContentView` serves as the main container for the chat experience. It manages the lifecycle of the message list, handles user input state, and coordinates with the `AgentEngine` to process turns.

### Message List & Scroll Management
The message list renders a collection of `ChatMessage` objects [Agent/Engine/ChatMessage.swift:3-9](). Each message is identified by a unique `UUID` and contains content, role, and optional attachments [Agent/Engine/ChatMessage.swift:4-11]().

### Input Handling
The interface supports three primary input modalities:
1.  **Text Input**: Standard keyboard entry.
2.  **Voice Input (Hold-to-Talk)**: Managed via `AudioCaptureService`, which records audio and produces `AudioCaptureSnapshot` objects [Agent/Engine/ChatAttachments.swift:111-129]().
3.  **Multimodal Attachments**: Integrated photo and file pickers allow users to attach `ChatImageAttachment` [Agent/Engine/ChatAttachments.swift:7-16]() or `ChatAudioAttachment` [Agent/Engine/ChatAttachments.swift:90-109]() to messages.

### Data Flow: User Input to Engine
The following diagram illustrates how user inputs are transformed into code entities and passed to the engine.

**Diagram: Input Normalization Flow**
```mermaid
graph TD
    subgraph "Natural Language & UI Space"
        UI_Voice["Voice Input (Hold-to-Talk)"]
        UI_Image["Photo Picker Selection"]
        UI_Text["Keyboard Text Input"]
    end

    subgraph "Code Entity Space (ContentView / Attachments)"
        ACS["AudioCaptureService"]
        CAA["ChatAudioAttachment"]
        CIA["ChatImageAttachment"]
        CM["ChatMessage"]
        AE["AgentEngine.processInput"]
    end

    UI_Voice --> ACS
    ACS -->|snapshot| CAA
    UI_Image -->|UIImage| CIA
    UI_Text --> CM
    
    CAA --> CM
    CIA --> CM
    CM --> AE
```
**Sources:** [Agent/Engine/ChatAttachments.swift:111-129](), [Agent/Engine/ChatAttachments.swift:21-37](), [Agent/Engine/ChatMessage.swift:12-28]()

## Attachment Processing

### Image Attachments
Images are processed via `ChatImageAttachment` to ensure they meet on-device constraints.
*   **Normalization**: Images are resized to a maximum dimension of 1024px while maintaining aspect ratio [Agent/Engine/ChatAttachments.swift:10-10](), [Agent/Engine/ChatAttachments.swift:40-60]().
*   **Compression**: Images are compressed using JPEG at 0.78 quality to reduce memory footprint and storage size [Agent/Engine/ChatAttachments.swift:11-11](), [Agent/Engine/ChatAttachments.swift:24-24]().

### Audio Attachments
Voice inputs captured during hold-to-talk are converted into a standardized format.
*   **WAV Construction**: Raw PCM data is wrapped in a RIFF/WAVE header [Agent/Engine/ChatAttachments.swift:167-204]().
*   **Waveform Generation**: The `makeWaveform` function buckets PCM samples to generate a visual representation (36 buckets by default) for the UI [Agent/Engine/ChatAttachments.swift:139-165]().

**Sources:** [Agent/Engine/ChatAttachments.swift:7-88](), [Agent/Engine/ChatAttachments.swift:90-204]()

## Response Rendering (ResponseUI)

The `ResponseUI` (and associated components in `ContentView`) is responsible for rendering the `assistant` and `skillResult` roles from the `ChatMessage.Role` enum [Agent/Engine/ChatMessage.swift:41-43]().

### Component Rendering Logic
| Component | Implementation Detail |
| :--- | :--- |
| **Markdown** | Renders the primary `content` string, supporting standard formatting and code blocks. |
| **THINK Blocks** | Visualizes internal reasoning steps (sentinel-delimited text) in a distinct UI style. |
| **Skill Cards** | Triggered when `skillName` is present [Agent/Engine/ChatMessage.swift:10-10](). Displays execution status or results. |
| **Audio Waveforms** | Uses the `waveform` array in `ChatAudioAttachment` to draw interactive playback bars [Agent/Engine/ChatAttachments.swift:95-95](). |

### Response Data Structure
Assistant responses are stored as `ChatMessage` instances. The UI reacts to updates via the `update(content:)` and `update(role:content:skillName:)` methods, which allow for streaming response rendering [Agent/Engine/ChatMessage.swift:30-39]().

**Diagram: Response Rendering Architecture**
```mermaid
graph TD
    subgraph "AgentEngine Output"
        RAW["Raw LLM Stream"]
        TOOL["Tool Execution Result"]
    end

    subgraph "ChatMessage Entities"
        MSG["ChatMessage"]
        ROLE["Role: assistant | skillResult"]
        CONT["content: String"]
        SKILL["skillName: String?"]
    end

    subgraph "UI Components (ResponseUI)"
        MD["Markdown Renderer"]
        SC["Skill Card View"]
        TB["THINK Block View"]
    end

    RAW --> MSG
    TOOL --> MSG
    MSG --> ROLE
    MSG --> CONT
    MSG --> SKILL

    CONT --> MD
    CONT --> TB
    SKILL --> SC
```
**Sources:** [Agent/Engine/ChatMessage.swift:3-44](), [Agent/Engine/ChatAttachments.swift:90-109]()

## Voice Input & ASR Warmup

The interface implements a "Hold-to-Talk" mechanism. 
1.  **Warmup**: Upon initial touch-down, the `ASRService` is alerted to prepare the model in memory.
2.  **Capture**: `AudioCaptureService` streams PCM data while the button is held.
3.  **Finalization**: On release, an `AudioCaptureSnapshot` is generated [Agent/Engine/ChatAttachments.swift:111-111]().
4.  **Attachment**: The snapshot is converted to a `ChatAudioAttachment` and appended to a new `user` message [Agent/Engine/ChatAttachments.swift:111-129]().

**Sources:** [Agent/Engine/ChatAttachments.swift:111-137](), [Agent/Engine/ChatMessage.swift:12-28]()

---

# Page: Settings, Permissions & Skills Manager

# Settings, Permissions & Skills Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [LLM/Core/ModelCatalogProtocol.swift](LLM/Core/ModelCatalogProtocol.swift)
- [LLM/MLX/Installation/LiveModelStore.swift](LLM/MLX/Installation/LiveModelStore.swift)

</details>



The **Settings, Permissions & Skills Manager** subsystem handles the configuration of the PhoneClaw agent, manages user privacy authorizations for native tool access, and provides a registry for enabling or disabling specific agent capabilities (skills). This layer bridges the user interface with the underlying `AgentEngine` and native iOS frameworks.

## Configurations & Model Management

The `ModelConfig` class serves as the central observable state for application settings, including model selection, backend preferences, and system prompt management.

### Implementation Details
*   **Model Selection**: Users can select from models defined in `ModelDescriptor`. The choice is persisted via `UserDefaults` using the key `PhoneClaw.selectedModelID` [Agent/AgentEngine.swift:22-34]().
*   **Backend Toggle**: PhoneClaw supports both `cpu` and `gpu` (Metal) backends for LiteRT. The `preferredBackend` property determines which path the inference engine takes. Note that GPU usage may lead to OOM on devices with limited memory (e.g., Sideloadly-signed apps) [Agent/AgentEngine.swift:35-40]().
*   **System Prompt**: The system prompt is not hardcoded but loaded from a `SYSPROMPT.md` file. If the file is missing, `AgentEngine` initializes it using `PromptLocale.current.defaultSystemPromptAgent` [Agent/AgentEngine.swift:41-52]().
*   **Hotfix Flags**: A set of environment-overridable flags (`HotfixFeatureFlags`) allows for runtime toggling of experimental features like `enablePreflightBudget` or `enableHistoryTrim` without recompilation [Agent/AgentEngine.swift:65-108]().

### Model Catalog Interaction
The `ModelCatalog` protocol abstracts the management of available and loaded models. It provides methods for querying `ModelCapabilities` (e.g., max tokens) and `RuntimePolicy` (e.g., memory headroom requirements) [LLM/Core/ModelCatalogProtocol.swift:11-37]().

## App Permissions

PhoneClaw requires explicit user authorization to access sensitive data used by tools. The `AppPermissions` system manages the flow for Calendar, Contacts, Health, Microphone, and Camera access.

### Permission Flows
*   **Privacy Manifests**: All permission requirements are declared in the app's `Info.plist` and the privacy manifest to comply with Apple's data usage policies.
*   **Native Handlers**: Tool execution is gated by permission checks. For example, the `Contacts` handler will trigger a system prompt via `CNContactStore.requestAccess(for: .contacts)` before attempting to search or delete contacts.
*   **Live Mode**: The `LiveModeEngine` specifically requires `AVAudioSession` microphone permissions and `AVCaptureDevice` camera permissions to function [Live/LiveModeEngine.swift:1-20]().

## Skills Manager

The `SkillsManagerView` provides a UI for users to toggle individual skills (e.g., Calendar, Reminders, Health) on or off. This directly affects the `SkillRegistry`.

### Skill Lifecycle
1.  **Loading**: Skills are loaded from `SKILL.md` files which define triggers and allowed tools [Agent/AgentEngine.swift:450-460]().
2.  **Filtering**: When the `AgentEngine` prepares a prompt, it only includes tools from skills that are currently enabled in the `SkillRegistry`.
3.  **Reloading**: Users can trigger a "Reload Skills" action which clears the registry and re-scans the application bundle for updated `.md` definitions.

## Data Flow: Settings to Inference

The following diagram illustrates how configuration data flows from the UI through the `ModelConfig` and `ModelCatalog` into the `AgentEngine` to influence inference.

**Diagram: Configuration and Model State Flow**
```mermaid
graph TD
    subgraph "UI_Space [SwiftUI]"
        "ConfigurationsView" -- "updates" --> "ModelConfig"
        "SkillsManagerView" -- "toggles" --> "SkillRegistry"
    end

    subgraph "Code_Entity_Space [Agent_Engine]"
        "ModelConfig" -- "provides_ID" --> "ModelCatalog"
        "ModelCatalog" -- "lookup" --> "ModelDescriptor"
        "ModelDescriptor" -- "configures" --> "InferenceService"
        
        "AgentEngine" -- "reads" --> "ModelConfig"
        "AgentEngine" -- "queries" --> "SkillRegistry"
        "AgentEngine" -- "calls" --> "InferenceService"
    end

    subgraph "Persistence"
        "ModelConfig" -- "sync" --> "UserDefaults"
        "SkillRegistry" -- "loads" --> "SKILL_md_Files"
    end
```
Sources: [Agent/AgentEngine.swift:20-43](), [LLM/Core/ModelCatalogProtocol.swift:11-37]()

## Live Model Store

The `LiveModelStore` manages the downloading and installation of assets required for real-time voice (ASR/TTS).

### State Management
*   **Install States**: Tracks progress through `.notInstalled`, `.checkingSource`, `.downloading`, and `.downloaded` [LLM/MLX/Installation/LiveModelStore.swift:11-12]().
*   **Resumable Downloads**: Uses `ResumableAssetDownloader` to handle network interruptions. Downloads are staged in a `.downloads/` directory and only moved to the final `models/` path after `LiveModelInstallFinalizer` validates the required files [LLM/MLX/Installation/LiveModelStore.swift:124-147]().
*   **Cleanup**: Provides `removeAll()` to purge both finalized assets and partial staging data [LLM/MLX/Installation/LiveModelStore.swift:73-86]().

**Diagram: Live Model Installation Lifecycle**
```mermaid
graph LR
    "LiveModelStore" -- "1_makePlans" --> "LiveDownloadPlanner"
    "LiveDownloadPlanner" -- "2_start" --> "ResumableAssetDownloader"
    "ResumableAssetDownloader" -- "3_write" --> "Staging_Directory"
    "Staging_Directory" -- "4_validate" --> "LiveModelInstallFinalizer"
    "LiveModelInstallFinalizer" -- "5_move" --> "Final_Model_Path"
    "Final_Model_Path" -- "6_update" --> "LiveModelDefinition"
```
Sources: [LLM/MLX/Installation/LiveModelStore.swift:50-178](), [LLM/MLX/Installation/LiveModelStore.swift:138-147]()

## Theme & Design Tokens

The UI uses a `Theme` design token system to maintain visual consistency.
*   **Colors**: Defined as semantic tokens (e.g., `primaryAccent`, `backgroundSecondary`) rather than raw hex codes.
*   **Layout**: Standardized padding and corner radii are applied across `ConfigurationsView` and `SkillsManagerView` to match the chat interface.
*   **Dynamic Type**: All settings text components respect iOS system font scaling settings.

Sources:
- [Agent/AgentEngine.swift:20-108]()
- [LLM/Core/ModelCatalogProtocol.swift:11-57]()
- [LLM/MLX/Installation/LiveModelStore.swift:10-178]()

---

# Page: Shared Utilities & Cross-Cutting Concerns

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

# Page: Logging & Observability

# Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [LLM/MLX/Core/MemoryStats.swift](LLM/MLX/Core/MemoryStats.swift)

</details>



PhoneClaw implements a structured observability stack designed to monitor on-device LLM performance, memory constraints, and turn-by-turn agent logic. Given the resource-constrained nature of iOS, observability focuses on memory headroom, execution latency, and diagnostic recovery via ring buffers.

## PCLog Structured Logging

Logging in PhoneClaw is categorized into four primary streams to allow for filtered debugging and performance auditing.

| Category | Purpose | Code Entity |
| :--- | :--- | :--- |
| `[Model]` | Lifecycle of LLM loading, KV cache state, and backend initialization. | `PCLog.model` |
| `[Turn]` | High-level conversation flow, routing decisions, and tool execution results. | `PCLog.turn` |
| `[Perf]` | Latency metrics for ASR, TTS, and Token-per-second (TPS) measurements. | `PCLog.perf` |
| `[Warn]` | Non-fatal errors, budget exhaustion, or fallback triggers. | `PCLog.warn` |

### Data Flow: Logging to Diagnostics
When a turn is processed, the `AgentEngine` and `LiveTurnProcessor` emit logs that are captured by the `HotfixTurnObservationRingBuffer`. This buffer ensures that even if a session is not saved, the last N diagnostic events are available for "Report a Bug" exports.

**Sources:** [Agent/AgentEngine.swift:14-16](), [Shared/PCLog.swift:1-40]() (implied by usage in AgentEngine).

---

## Memory Observability: MemoryStats

Because PhoneClaw operates near the iOS Jetsam memory limit (especially when using 4-bit quantized models like Gemma 4), real-time memory tracking is critical for stability.

### task_vm_info Wrapper
The `MemoryStats` utility wraps the Darwin `task_info` API to retrieve the `phys_footprint` and `limit_bytes_remaining`.

**Key Metrics:**
- **Footprint:** The actual physical memory used by the process.
- **Limit:** The maximum memory allowed by the OS before a Jetsam kill occurs.
- **Headroom:** The calculated delta (`limit - footprint`) used to gate high-memory operations.

### Platform Alignment
To ensure development on macOS mirrors the constraints of iOS, `MemoryStats` simulates a 6GB Jetsam ceiling when running on macOS. This allows the `RuntimeBudgets` logic to behave identically across platforms.

```mermaid
graph TD
    subgraph "Darwin Kernel"
        A["task_info()"] --> B["task_vm_info_data_t"]
    end

    subgraph "MemoryStats [LLM/MLX/Core/MemoryStats.swift]"
        B --> C["footprintMB()"]
        C --> D["headroomMB"]
    end

    subgraph "Consumers"
        D --> E["RuntimeBudgets (Tier Selection)"]
        D --> F["Preflight Budget Gate"]
        D --> G["PCLog [Perf]"]
    end
```
**Sources:** [LLM/MLX/Core/MemoryStats.swift:9-42]()

---

## HotfixTurnObservationRingBuffer

The `HotfixTurnObservationRingBuffer` provides a "black box" recorder for the Agent's internal state. Unlike standard logs, this buffer stores structured `TurnObservation` objects.

### Implementation Details
- **Persistence:** In-memory circular buffer.
- **Capture Points:**
    1. **Route Decision:** Records the `AgentRoute` selected by the `IntentClassifier`.
    2. **Tool Invocation:** Captures the JSON arguments sent to a `RegisteredTool`.
    3. **Token Usage:** Logs the `estimatedPromptTokens` and `reservedOutputTokens` from the `ContextBudgetPlanner`.

### Diagnostics Flow
```mermaid
sequenceDiagram
    participant AE as AgentEngine
    participant RB as HotfixTurnObservationRingBuffer
    participant PC as PCLog

    AE->>RB: push(TurnStart)
    AE->>PC: "[Turn] Starting processing..."
    AE->>RB: push(RouteDecision: .agent)
    AE->>RB: push(ToolCall: "create_calendar_event")
    AE->>RB: push(TurnComplete)
    Note over RB: Buffer holds last 10 turns
```
**Sources:** [Agent/AgentEngine.swift:54-63](), [Agent/AgentEngine.swift:110-164]()

---

## Performance Baselines

PhoneClaw tracks performance against baseline JSON files to detect regressions in inference speed or ASR accuracy.

### Metrics Tracked
1. **Time to First Token (TTFT):** Measured from the end of prompt processing to the first generated character.
2. **Tokens Per Second (TPS):** The throughput of the `LiteRTBackend` or `MLXLocalLLMService`.
3. **ASR Word Error Rate (WER):** Validated using the `AudioTest` package against golden audio samples.

### Performance Logging Logic
Performance data is logged via the `[Perf]` category and can be visualized in the `LiveMetrics` UI component.

| Metric | Target (iPhone 15 Pro) | Code Entity |
| :--- | :--- | :--- |
| Cold Start | < 5.0s | `ModelDescriptor.load` |
| Inference TPS | > 12 tok/s | `InferenceService.generate` |
| VAD Latency | < 100ms | `VADService` |

**Sources:** [Agent/AgentEngine.swift:28-40](), [LLM/MLX/Core/MemoryStats.swift:27-41]()

---

## Feature Flags (HotfixFlags)

Observability and behavior can be toggled at runtime using `HotfixFeatureFlags`. These flags allow developers to bypass certain budget constraints or enable experimental logging pipelines without recompiling.

- **`ENABLE_PREFLIGHT_BUDGET`**: Gates execution if `MemoryStats.headroomMB` is below the safety floor.
- **`PHONECLAW_USE_HOTFIX_PROMPT_PIPELINE`**: Toggles between the legacy prompt builder and the optimized `HotfixBudgetPlanner`.
- **`ENABLE_HISTORY_TRIM`**: Controls whether `ConversationMemoryPolicy` aggressively prunes chat history to save KV cache space.

**Sources:** [Agent/AgentEngine.swift:56-108]()

---

# Page: Memory Management & Runtime Budgets

# Memory Management & Runtime Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agent/AgentEngine.swift](Agent/AgentEngine.swift)
- [LLM/Core/RuntimePolicy.swift](LLM/Core/RuntimePolicy.swift)
- [LLM/MLX/Core/MemoryStats.swift](LLM/MLX/Core/MemoryStats.swift)
- [LLM/MLX/Core/MinTokenEOSGuard.swift](LLM/MLX/Core/MinTokenEOSGuard.swift)
- [LLM/MLX/Core/RuntimeBudgets.swift](LLM/MLX/Core/RuntimeBudgets.swift)

</details>



PhoneClaw operates in a resource-constrained environment on iOS, where LLM inference competes for memory with system processes and the UI. To prevent **Out-of-Memory (OOM)** events—specifically iOS Jetsam terminations—PhoneClaw implements a multi-layered budget system that dynamically scales model capabilities (history depth, output length, and multimodal features) based on real-time memory availability.

## Memory Monitoring (MemoryStats)

The foundation of the budget system is `MemoryStats`, which provides a high-level abstraction over Mach kernel task information. It tracks the process's resident memory footprint and the remaining limit before a Jetsam event occurs.

### Key Metrics
- **Footprint**: The current physical memory used by the app [LLM/MLX/Core/MemoryStats.swift:21]().
- **Limit**: The total memory allowed by the system before termination [LLM/MLX/Core/MemoryStats.swift:22]().
- **Headroom**: The calculated difference (`limit - footprint`). This is the primary metric used for all budget decisions [LLM/MLX/Core/MemoryStats.swift:27-41]().

On macOS development builds, `MemoryStats` simulates a standard iPhone Jetsam limit (e.g., 6GB) to ensure that developers encounter the same budget tiers as end-users on physical devices [LLM/MLX/Core/MemoryStats.swift:29-37]().

Sources: [LLM/MLX/Core/MemoryStats.swift:9-43]()

## Runtime Policy & Budget Calculation

The `RuntimePolicy` acts as a query interface for the `AgentEngine` and `LiveModeEngine`. It maps the raw `headroomMB` to specific operational limits defined in a `ModelRuntimeProfile` [LLM/Core/RuntimePolicy.swift:11-22]().

### Runtime Logic Flow

The following diagram illustrates how memory metrics are transformed into actionable constraints for the inference engine.

**Memory to Logic Mapping**
```mermaid
graph TD
    subgraph "Hardware Space (Darwin/Mach)"
        A["task_info(TASK_VM_INFO)"] --> B["MemoryStats.footprintMB()"]
    end

    subgraph "Policy Space (Code Entities)"
        B --> C["MemoryStats.headroomMB"]
        C --> D["RuntimePolicy.safeHistoryDepth(headroomMB:)"]
        C --> E["RuntimePolicy.maxOutputTokens(headroomMB:)"]
        C --> F["RuntimeBudgets.multimodal(...)"]
    end

    subgraph "Execution Space (AgentEngine)"
        D --> G["ConversationMemoryPolicy.hotfixHistoryStats"]
        E --> H["Inference Configuration"]
        F --> I["Image/Audio Processing Gate"]
    end

    style A stroke-dasharray: 5 5
    style G font-weight:bold
    style H font-weight:bold
```
Sources: [LLM/MLX/Core/MemoryStats.swift:12-24](), [LLM/Core/RuntimePolicy.swift:24-54](), [LLM/MLX/Core/RuntimeBudgets.swift:32-50]()

### Budget Tiers and Formulas
PhoneClaw uses two methods to determine limits:
1.  **Linear Formulas**: Used for `textOutputBudget` and `thinkingOutputBudget`. The output length scales linearly with available headroom until it hits a ceiling [LLM/MLX/Core/RuntimeBudgets.swift:52-78]().
2.  **Discrete Tiers**: Used for `historyDepth` and `multimodal` capabilities. These use a lookup table (e.g., if headroom < 1000MB, allow 4 messages; if > 2000MB, allow 10) [LLM/MLX/Core/RuntimeBudgets.swift:34-50]().

| Policy Query | Logic | File Reference |
| :--- | :--- | :--- |
| `safeHistoryDepth` | Discrete Tier Lookup | [LLM/Core/RuntimePolicy.swift:27-33]() |
| `maxOutputTokens` | Linear Formula Evaluation | [LLM/Core/RuntimePolicy.swift:36-38]() |
| `headroomFloorMB` | Hard Stop Threshold | [LLM/Core/RuntimePolicy.swift:41]() |

Sources: [LLM/MLX/Core/RuntimeBudgets.swift:5-116](), [LLM/Core/RuntimePolicy.swift:24-41]()

## Conversation Memory Policy

To keep the LLM context window within memory limits, the `ConversationMemoryPolicy` trims the chat history before it is sent to the `PromptBuilder`.

### History Trimming (HotfixHistoryStats)
When `HotfixFeatureFlags.enableHistoryTrim` is active, the engine calculates a "safe slice" of the history [Agent/AgentEngine.swift:78-80]().
- **Depth Selection**: The engine calls `RuntimePolicy.safeHistoryDepth(headroomMB:)` to determine how many messages the current memory state can support [LLM/Core/RuntimePolicy.swift:27-33]().
- **Stats Calculation**: `hotfixHistoryStats` computes the message count and character count of the recent history, ensuring the prompt does not exceed the budget [Agent/AgentEngine.swift:151-163]().

Sources: [Agent/AgentEngine.swift:143-201](), [LLM/Core/RuntimePolicy.swift:27-33]()

## Preflight Budget Gate

Before starting an inference task, `AgentEngine` performs a "Preflight" check. If the `HotfixFeatureFlags.enablePreflightBudget` flag is set, the engine evaluates the total cost of the request [Agent/AgentEngine.swift:70-72]().

**Preflight Gate Architecture**
```mermaid
sequenceDiagram
    participant AE as AgentEngine
    participant MS as MemoryStats
    participant RP as RuntimePolicy
    participant BP as HotfixBudgetPlanner
    
    AE->>MS: Get headroomMB
    MS-->>AE: 1200 MB
    AE->>RP: Query safeHistoryDepth(1200)
    RP-->>AE: 6 Messages
    AE->>BP: makeDecision(prompt, capabilities, history, depth, maxTokens)
    BP-->>AE: BudgetDecision (Estimated Tokens)
    Note over AE: If Estimated > Budget, Truncate History
```
Sources: [Agent/AgentEngine.swift:110-164](), [LLM/MLX/Core/MemoryStats.swift:27-41]()

## Safety Guards during Generation

Memory management continues during the token generation loop through two mechanisms:

1.  **Headroom Floor**: The `headroomFloorMB` property defines a critical threshold (e.g., 150MB). If `MemoryStats.headroomMB` drops below this value during streaming, the engine must immediately terminate generation to avoid a Jetsam kill [LLM/Core/RuntimePolicy.swift:40-41]().
2.  **MinTokenEOSGuard**: To prevent the model from emitting an "Empty Response" (0 tokens) due to aggressive trimming or context constraints, this `LogitProcessor` suppresses the `<end_of_turn>` token until a minimum number of tokens have been generated [LLM/MLX/Core/MinTokenEOSGuard.swift:20-50]().

Sources: [LLM/Core/RuntimePolicy.swift:40-41](), [LLM/MLX/Core/MinTokenEOSGuard.swift:5-50]()

---

# Page: External Frameworks & Packages

# External Frameworks & Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h](Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h)
- [Frameworks/onnxruntime.xcframework/Info.plist](Frameworks/onnxruntime.xcframework/Info.plist)
- [Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a](Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a)
- [Frameworks/sherpa-onnx.xcframework/Info.plist](Frameworks/sherpa-onnx.xcframework/Info.plist)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h](Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a](Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a)

</details>



This page provides a high-level overview of the external frameworks and Swift packages that power PhoneClaw's on-device intelligence. PhoneClaw relies on a mix of vendored binary frameworks and Swift Package Manager (SPM) dependencies to handle multimodal LLM inference, real-time speech-to-text (ASR), and text-to-speech (TTS).

To ensure build reproducibility and avoid dependency drift, critical performance-heavy libraries are vendored within the repository and marked as such for repository statistics [ .gitattributes:1-3]().

## Dependency Overview

The following table summarizes the primary external components integrated into the PhoneClaw ecosystem:

| Component | Role | Distribution |
| :--- | :--- | :--- |
| **onnxruntime** | Core inference engine for ASR, TTS, and VAD models. | Vendored `.xcframework` |
| **sherpa-onnx** | High-level wrapper for speech processing (Whisper, VITS). | Vendored `.xcframework` |
| **mlx-swift** | Apple Silicon optimized framework for LLM/VLM inference. | Vendored SPM Package |
| **InferenceKit** | PhoneClaw's adapter layer for MLX-based models. | Local SPM Library |
| **PhoneClawEngine** | Wrapper for Google's LiteRT (formerly TFLite) LM API. | Local SPM Library |
| **FluidAudio** | Manages Silero VAD (Voice Activity Detection). | Local SPM Library |

### System Integration Diagram
The following diagram illustrates how external frameworks bridge the gap between high-level Swift code and low-level hardware acceleration.

**External Framework Bridge**
```mermaid
graph TD
    subgraph "Swift Application Space"
        A["LiveModeEngine"]
        B["InferenceService"]
        C["VADService"]
    end

    subgraph "External Package Space"
        D["SherpaOnnx.swift"]
        E["InferenceKit (MLXLLM)"]
        F["FluidAudio"]
    end

    subgraph "Native Binary Space"
        G["sherpa-onnx.xcframework"]
        H["onnxruntime.xcframework"]
        I["mlx-swift (Metal)"]
    end

    A --> D
    D --> G
    G --> H
    B --> E
    E --> I
    C --> F
    F --> H
```
Sources: [Frameworks/onnxruntime.xcframework/Info.plist:5-19](), [Frameworks/sherpa-onnx.xcframework/Info.plist:5-22]()

---

## ONNX Runtime & Sherpa-ONNX

PhoneClaw utilizes **ONNX Runtime** as the backbone for its real-time audio pipeline. This includes the execution of Whisper models for ASR and VITS models for TTS. The library is integrated via `onnxruntime.xcframework`, which provides a C API for high-performance cross-platform inference [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:10-17]().

**Sherpa-ONNX** acts as the orchestration layer on top of ONNX Runtime, providing specific implementations for streaming ASR, keyword spotting, and voice activity detection [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:12-32]().

For details on the C-API headers, static library structure, and Swift wrapping, see [ONNX Runtime & Sherpa-ONNX](#9.1).

---

## MLX Swift & InferenceKit

For multimodal LLM inference (specifically the Gemma 4 model family), PhoneClaw leverages **MLX**, a framework designed by Apple for machine learning on Apple Silicon. The `mlx-swift` package is vendored locally to maintain compatibility with specific model architectures.

**InferenceKit** serves as the internal adapter that translates PhoneClaw's `InferenceService` requirements into `MLXLLM` and `MLXVLM` calls. It handles the complexities of KV cache management and tokenization for on-device generation.

For details on the package structure, v3.x breaking changes, and the Gemma 4 implementation, see [MLX Swift & InferenceKit](#9.2).

---

## PhoneClawEngine (LiteRT)

The **PhoneClawEngine** is a specialized wrapper around Google's **LiteRT** (formerly TensorFlow Lite) Language Model API. It is the primary backend for iOS devices, optimized for the Apple Neural Engine (ANE) and GPU. It provides the low-level `LiteRTBackend` implementation used by the app's routing and planning subsystems.

---

## FluidAudio (Silero VAD)

**FluidAudio** is a dedicated utility library within the project that manages the **Silero VAD** (Voice Activity Detection) model. It utilizes the `onnxruntime.xcframework` to process raw PCM audio buffers and determine if speech is present, which is critical for the "Live Mode" state machine to detect the end of a user's turn.

### Framework Interaction Map
This diagram maps high-level system functions to the specific binary symbols and headers they utilize.

**Entity Space Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Voice["Voice Recognition"]
        Think["LLM Reasoning"]
        Speech["Text to Speech"]
    end

    subgraph "Code Entities"
        S_API["SherpaOnnxCreateOnlineRecognizer"]
        O_API["OrtApi::CreateSession"]
        M_API["MLXLLM.generate"]
    end

    subgraph "Binary Files"
        LibS["libsherpa-onnx.a"]
        LibO["libonnxruntime.a"]
        PkgM["mlx-swift package"]
    end

    Voice --> S_API
    Think --> M_API
    Speech --> S_API
    S_API --> LibS
    O_API --> LibO
    M_API --> PkgM
    LibS -.-> LibO
```
Sources: [Frameworks/onnxruntime.xcframework/ios-arm64/libonnxruntime.a:1-7](), [Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a:1-7](), [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:37-40]()

---

# Page: ONNX Runtime & Sherpa-ONNX

# ONNX Runtime & Sherpa-ONNX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h](Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h)
- [Frameworks/onnxruntime.xcframework/Headers/cpu_provider_factory.h](Frameworks/onnxruntime.xcframework/Headers/cpu_provider_factory.h)
- [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h](Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h)
- [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_cxx_api.h](Frameworks/onnxruntime.xcframework/Headers/onnxruntime_cxx_api.h)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h](Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h](Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h)
- [Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a](Frameworks/sherpa-onnx.xcframework/ios-arm64/libsherpa-onnx.a)

</details>



This section provides a deep dive into the on-device inference stack for Automated Speech Recognition (ASR) and Text-to-Speech (TTS). PhoneClaw utilizes `onnxruntime.xcframework` as the underlying execution engine and `sherpa-onnx.xcframework` for high-level speech processing. These are wrapped by a Swift interface to provide seamless integration with the app's Live Mode and audio pipelines.

## Framework Architecture

The inference stack is composed of two primary vendored frameworks that provide the C/C++ primitives required for high-performance machine learning on iOS.

### ONNX Runtime (ORT)
The `onnxruntime.xcframework` provides the `OrtApi` [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:17-17](), which is the core engine for executing `.onnx` models. It includes:
*   **CoreML Provider**: Enables hardware acceleration via the Apple Neural Engine (ANE) using `OrtSessionOptionsAppendExecutionProvider_CoreML` [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h:40-41]().
*   **CPU Provider**: Fallback execution for nodes not supported by CoreML, configured via `OrtSessionOptionsAppendExecutionProvider_CPU` [Frameworks/onnxruntime.xcframework/Headers/cpu_provider_factory.h:14-14]().

### Sherpa-ONNX
The `sherpa-onnx.xcframework` acts as a domain-specific wrapper around ONNX Runtime, specializing in speech tasks. It provides a stable C API [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:8-10]() and a lightweight C++ wrapper [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:8-8]().

**Data Flow: Audio to Text/Speech**

The following diagram illustrates how audio data moves from the Swift layer through Sherpa-ONNX and into the ONNX Runtime for hardware-accelerated inference.

Title: Inference Data Flow
```mermaid
graph TD
    subgraph "Swift Space (App Layer)"
        "ASRService" -- "PCM Audio" --> "SherpaOnnx.swift"
        "TTSService" -- "Text String" --> "SherpaOnnx.swift"
    end

    subgraph "Sherpa-ONNX Space (C/C++ API)"
        "SherpaOnnx.swift" -- "SherpaOnnxCreateOnlineRecognizer" --> "OnlineRecognizer"
        "SherpaOnnx.swift" -- "SherpaOnnxCreateOfflineTts" --> "OfflineTts"
        "OnlineRecognizer" -- "Feature Extraction" --> "Fbank"
    end

    subgraph "ONNX Runtime Space (Execution Engine)"
        "OnlineRecognizer" -- "OrtSession::Run" --> "CoreML_EP"
        "OfflineTts" -- "OrtSession::Run" --> "CPU_EP"
        "CoreML_EP" -- "ANE Acceleration" --> "NeuralEngine"
    end

    "NeuralEngine" -- "Logits" --> "OnlineRecognizer"
    "OnlineRecognizer" -- "Greedy/Beam Search" --> "SherpaOnnx.swift"
```
Sources: [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:12-33](), [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h:22-25](), [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:10-12]()

## C-API and Framework Structure

### ONNX Runtime Headers
The ORT C-API is defined in `onnxruntime_c_api.h`. Key structures include:
*   `OrtApi`: A table of function pointers to all ORT functions [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:17-17]().
*   `OrtSession`: Manages the loaded model and execution [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:161-161]().
*   `OrtSessionOptions`: Configures execution providers (CoreML vs CPU) and thread counts [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:40-41]().

### Sherpa-ONNX Configurations
Sherpa-ONNX uses specific configuration structs to initialize recognizers and synthesizers:
*   `OnlineModelConfig`: Defines paths for transducer `encoder`, `decoder`, and `joiner` models [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:120-148]().
*   `FeatureConfig`: Sets audio parameters like `sample_rate` (default 16000Hz) and `feature_dim` (default 80) [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:151-156]().
*   `OnlineRecognizerConfig`: Combines model and feature configs with decoding methods like `greedy_search` [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:199-210]().

**Entity Mapping: Swift to C-API**

This diagram maps the high-level Swift wrapper entities to their underlying C structures and functions in the frameworks.

Title: Entity Mapping
```mermaid
graph LR
    subgraph "Swift Wrapper"
        "SherpaOnnxWrapper[SherpaOnnx.swift]"
    end

    subgraph "Sherpa-ONNX C-API"
        "SherpaOnnxWrapper[SherpaOnnx.swift]" -- "wraps" --> "SherpaOnnxOnlineRecognizer[c-api.h]"
        "SherpaOnnxWrapper[SherpaOnnx.swift]" -- "configures" --> "SherpaOnnxOnlineModelConfig[c-api.h]"
        "SherpaOnnxOnlineRecognizer[c-api.h]" -- "calls" --> "SherpaOnnxCreateOnlineRecognizer[c-api.h]"
    end

    subgraph "ONNX Runtime C-API"
        "SherpaOnnxCreateOnlineRecognizer[c-api.h]" -- "uses" --> "OrtSession[onnxruntime_c_api.h]"
        "SherpaOnnxCreateOnlineRecognizer[c-api.h]" -- "sets" --> "OrtSessionOptions[onnxruntime_c_api.h]"
    end
```
Sources: [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:174-181](), [Frameworks/onnxruntime.xcframework/Headers/onnxruntime_c_api.h:40-41]()

## Implementation Details

### CoreML Acceleration
To maximize battery life and performance on iOS, the CoreML Execution Provider (EP) is preferred. It is configured via flags:
*   `COREML_FLAG_ONLY_ENABLE_DEVICE_WITH_ANE`: Restricts CoreML to devices with a Neural Engine [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h:25-25]().
*   `COREML_FLAG_ENABLE_ON_SUBGRAPH`: Allows ORT to partition the graph, running compatible subgraphs on CoreML while keeping others on CPU [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h:20-20]().

### Audio Processing Pipeline
Sherpa-ONNX handles the complexities of streaming ASR:
1.  **Feature Extraction**: Converts raw PCM audio into Fbank features using `FeatureConfig` [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:151-156]().
2.  **Streaming Inference**: Uses an `OnlineStream` to accept audio chunks incrementally.
3.  **Endpoint Detection**: Implements rules to detect when a user has finished speaking based on trailing silence thresholds (e.g., `rule1_min_trailing_silence`) [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/cxx-api.h:212-215]().

### Memory Management
Both frameworks use a handle-based system in C. The Swift wrapper `SherpaOnnx.swift` is responsible for:
*   Allocating handles via `SherpaOnnxCreate*` functions.
*   Ensuring deallocation via `SherpaOnnxDestroy*` functions to prevent memory leaks [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:37-38]().
*   Handling string conversions between Swift `String` and C `const char*`.

| Feature | Provider | Key Config / Function |
| :--- | :--- | :--- |
| **ASR (Streaming)** | Sherpa-ONNX | `SherpaOnnxCreateOnlineRecognizer` |
| **TTS (Offline)** | Sherpa-ONNX | `SherpaOnnxCreateOfflineTts` |
| **VAD** | Sherpa-ONNX | `SherpaOnnxCreateVoiceActivityDetector` |
| **Acceleration** | ONNX Runtime | `OrtSessionOptionsAppendExecutionProvider_CoreML` |
| **CPU Fallback** | ONNX Runtime | `OrtSessionOptionsAppendExecutionProvider_CPU` |

Sources: [Frameworks/sherpa-onnx.xcframework/ios-arm64/Headers/sherpa-onnx/c-api/c-api.h:12-33](), [Frameworks/onnxruntime.xcframework/Headers/coreml_provider_factory.h:40-41](), [Frameworks/onnxruntime.xcframework/Headers/cpu_provider_factory.h:14-14]()

---

# Page: MLX Swift & InferenceKit

# MLX Swift & InferenceKit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [LLM/MLX/Core/BundledModel.swift](LLM/MLX/Core/BundledModel.swift)
- [LLM/MLX/Gemma4/Gemma4Registration.swift](LLM/MLX/Gemma4/Gemma4Registration.swift)

</details>



The MLX backend in PhoneClaw provides a high-performance Metal-accelerated inference path, primarily utilized on macOS for development and on high-end iOS devices. This implementation leverages the `mlx-swift` ecosystem, vendored under `Packages/mlx-swift`, and utilizes the `InferenceKit` library as an adapter for `MLXLLM`.

## Package Structure & Vendoring

PhoneClaw vendors the entire MLX Swift stack to ensure build reproducibility and to allow for custom modifications required for the Gemma 4 multimodal implementation. The dependencies are marked as `linguist-vendored` to exclude them from repository statistics [.gitattributes:1-3]().

| Package | Role |
| :--- | :--- |
| `MLX` | Core array framework and Metal compute kernels. |
| `MLXNN` | Neural network layers (Linear, LayerNorm, etc.). |
| `MLXLLM` | Language model runners and text generation utilities. |
| `MLXVLM` | Vision-Language Model abstractions and processor registries. |
| `InferenceKit` | A high-level adapter that bridges `MLXLLM` to PhoneClaw's internal protocols. |

Sources: [.gitattributes:1-3](), [LLM/MLX/Gemma4/Gemma4Registration.swift:1-5]()

## Gemma 4 Implementation in MLX

PhoneClaw extends the `MLXVLM` framework to support the custom Gemma 4 architecture. This involves registering the model type and its corresponding processor with the global MLX registries.

### Model Registration
The `Gemma4Registration` utility handles the injection of the `gemma4` model type into both the text (`LLMTypeRegistry`) and vision (`VLMTypeRegistry`) registries [LLM/MLX/Gemma4/Gemma4Registration.swift:41-49](). This allows the standard MLX model loaders to instantiate `Gemma4Model` when encountering the appropriate configuration files.

### Processor Configuration
The `Gemma4Processor` is registered under the `Gemma4ProcessorConfiguration` key [LLM/MLX/Gemma4/Gemma4Registration.swift:51-57](). This processor is responsible for interleaving text, image, and audio tokens before they are fed into the transformer.

### Audio Capability Toggle
A unique feature of the PhoneClaw MLX implementation is the runtime capability toggle. The `Gemma4ModelConfiguration` can be dynamically updated to enable or disable audio processing towers based on the application state [LLM/MLX/Gemma4/Gemma4Registration.swift:16-38]().

**Gemma 4 Registration Flow**
```mermaid
graph TD
    subgraph "Registry Space"
        LTR["LLMTypeRegistry.shared"]
        VTR["VLMTypeRegistry.shared"]
        PTR["VLMProcessorTypeRegistry.shared"]
    end

    subgraph "Code Entity Space"
        REG["Gemma4Registration.register()"]
        MOD["Gemma4Model"]
        PROC["Gemma4Processor"]
        CONF["Gemma4ModelConfiguration"]
    end

    REG -->|registerModelType| LTR
    REG -->|registerModelType| VTR
    REG -->|registerProcessorType| PTR
    
    LTR -.->|instantiates| MOD
    VTR -.->|instantiates| MOD
    PTR -.->|instantiates| PROC
    
    MOD -->|uses| CONF
```
Sources: [LLM/MLX/Gemma4/Gemma4Registration.swift:15-59]()

## Memory Management & Runtime Budgets

To prevent Jetsam terminations on iOS, the MLX backend implements a "Double-Layer Memory Safety Architecture" [LLM/MLX/Core/BundledModel.swift:5-15]().

### Layer 1: Linear Budget Formula
The system calculates an initial token budget based on available system headroom using a linear formula:
`tokens = clamp(min, (headroom - safetyMargin) * tokensPerMB, max)` [LLM/MLX/Core/BundledModel.swift:19-25]().

### Layer 2: Headroom Floor Detection
The generation loop performs real-time checks every 32 tokens against `MemoryStats.headroomMB`. If the headroom drops below the `headroomFloorMB` (e.g., 150MB for E2B, 200MB for E4B), inference is immediately halted [LLM/MLX/Core/BundledModel.swift:12-15]().

### Runtime Profiles
Different models define specific `ModelRuntimeProfile` configurations to tune these safety parameters.

| Profile | safetyMarginMB | tokensPerMB | headroomFloorMB |
| :--- | :--- | :--- | :--- |
| `gemma4_e2b` | 150 | 4.0 | 150 |
| `gemma4_e4b` | 200 | 3.0 | 200 |

**Memory Safety Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        MEM["System Memory Headroom"]
        GEN["Generation Loop"]
    end

    subgraph "Code Entity Space"
        MS["MemoryStats.headroomMB"]
        LBF["LinearBudgetFormula.evaluate()"]
        MRP["ModelRuntimeProfile.headroomFloorMB"]
        BS["MLXModelProfiles.gemma4_e4b"]
    end

    MEM --> MS
    MS -->|input| LBF
    LBF -->|initial limit| GEN
    
    GEN -->|periodic check| MS
    MS -->|compare| MRP
    MRP -->|trigger stop| GEN
    
    BS -->|configures| LBF
    BS -->|configures| MRP
```
Sources: [LLM/MLX/Core/BundledModel.swift:21-39](), [LLM/MLX/Core/BundledModel.swift:129-184]()

## Multimodal Tiering

Unlike text-only budgets which use linear formulas, multimodal constraints use discrete tiers. This is because vision encoder activation creates significant, non-linear memory pressure [LLM/MLX/Core/BundledModel.swift:174-175]().

The `MultimodalTier` structure adjusts the `imageSoftTokenCap` based on available headroom. For the heavy `E4B` model, the tiers scale from a cap of 48 tokens (at <500MB headroom) up to 160 tokens (at maximum headroom) [LLM/MLX/Core/BundledModel.swift:175-181]().

Sources: [LLM/MLX/Core/BundledModel.swift:54-62](), [LLM/MLX/Core/BundledModel.swift:175-181]()

---

# Page: Testing & CI

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)
- [AudioTest/Package.resolved](AudioTest/Package.resolved)
- [AudioTest/Package.swift](AudioTest/Package.swift)
- [AudioTest/Sources/AudioTest/main.swift](AudioTest/Sources/AudioTest/main.swift)

</details>



The PhoneClaw testing infrastructure is designed to ensure the reliability of on-device LLM orchestration, tool execution, and multimodal processing. Given the complexity of local inference, the system utilizes a multi-layered approach: a high-level CLI harness for model evaluation, a standalone package for audio pipeline validation, and pre-commit hooks that enforce bilingual skill synchronization and regression testing.

### System Overview

The testing stack bridges the gap between high-level agent logic and low-level model performance. It ensures that changes to the `AgentEngine` or `PromptBuilder` do not degrade the model's ability to route intents or follow tool-calling protocols.

#### Testing Components Association
Title: Testing Infrastructure Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Scenarios (JSON)"]
        B["Bilingual Skills (SKILL.md)"]
    end

    subgraph "Code Entity Space"
        C["PhoneClawCLI"]
        D["check-skill-sync.sh"]
        E["AudioTest"]
        F["pre-commit hook"]
    end

    subgraph "Execution & Validation"
        G["run.sh test"]
        H["MLXLocalLLMService"]
        I["Gemma4Model"]
    end

    F -->|invokes| G
    F -->|invokes| D
    G -->|loads| A
    G -->|drives| C
    C -->|initializes| H
    E -->|validates| I
    D -->|validates| B
```
Sources: [.githooks/pre-commit:1-96](), [AudioTest/Sources/AudioTest/main.swift:10-194]()

---

### PhoneClawCLI Test Harness

The `PhoneClawCLI` serves as the primary evaluation harness for the agent's intelligence. It is used in CI and local development to run "Scenarios"—structured test cases that verify routing accuracy and multi-turn conversation logic.

*   **Model Evaluation**: The harness supports testing both the `e2b` (standard) and `e4b` (enhanced) models.
*   **Success Detection**: A successful test run must result in an `ALL GREEN` status, indicating that all routing and conversation expectations were met.
*   **CI Integration**: The `.githooks/pre-commit` script automatically triggers this harness if changes are detected in guarded paths like `Agent/`, `Skills/`, or `Tools/`.

For details, see [PhoneClawCLI Test Harness](#10.1).

Sources: [.githooks/pre-commit:30-60](), [.githooks/pre-commit:78-84]()

---

### AudioTest Package & Download Scripts

For specialized multimodal validation, PhoneClaw includes standalone tools that bypass the full application overhead.

*   **AudioTest**: A standalone macOS CLI package (`AudioTest/Package.swift`) used to verify the `Gemma 4` model's audio processing capabilities. It tests the path from raw MP3/PCM data through the MLX `Gemma4Model` tower to text output.
*   **Download Validation**: A suite of Swift scripts in the `scripts/` directory validates the robustness of the `ResumableAssetDownloader` and ensures the integrity of the `LiveDownloadStore`.

For details, see [AudioTest Package & Download Scripts](#10.2).

#### Audio Pipeline Test Flow
Title: AudioTest Execution Flow
```mermaid
sequenceDiagram
    participant CLI as "AudioTest (main.swift)"
    participant AV as "AVAudioFile"
    participant REG as "Gemma4Registration"
    participant MLX as "MLXLocalLLMService"

    CLI->>AV: decodeToMonoFloat(url:)
    AV-->>CLI: [Float] PCM Samples
    CLI->>REG: setAudioCapabilityEnabled(true)
    CLI->>MLX: loadContainer(from: modelPath)
    CLI->>MLX: generate(input: prepared)
    MLX-->>CLI: Text Output (Transcribed/Described)
```
Sources: [AudioTest/Sources/AudioTest/main.swift:47-77](), [AudioTest/Sources/AudioTest/main.swift:127-142](), [AudioTest/Sources/AudioTest/main.swift:167-180]()

---

### Pre-commit Pipeline

The repository uses a strict pre-commit hook to maintain code quality and documentation synchronization.

| Check Type | Script / Tool | Trigger Condition | Override Variable |
| :--- | :--- | :--- | :--- |
| **Skill Sync** | `check-skill-sync.sh` | Any staged `.md` change | `PHONECLAW_SKIP_SKILL_SYNC` |
| **Model Harness** | `PhoneClawCLI` | Changes in `Agent/`, `LLM/`, `Tools/`, etc. | `PHONECLAW_SKIP_HARNESS` |

The `pre-commit` hook ensures that if the Chinese version of a skill is updated, the English version (and its anchor SHA) is also updated to match, preventing documentation drift.

Sources: [.githooks/pre-commit:19-28](), [.githooks/pre-commit:32-45]()

---

### Test Fixtures & Golden Corpus

The system relies on a "Golden Corpus" of expected behaviors:
1.  **Scenarios**: JSON files defining user prompts and the expected `route` or `tool_call`.
2.  **Audio Fixtures**: Sample audio files used by `AudioTest` to verify that the `Gemma4Processor` correctly perceives audio tokens.
3.  **Skill Anchors**: `translation-source-sha256` markers in `SKILL.en.md` files that link English translations to specific versions of the Chinese source.

Sources: [.githooks/pre-commit:20-22](), [AudioTest/Sources/AudioTest/main.swift:86-103]()

---

# Page: PhoneClawCLI Test Harness

# PhoneClawCLI Test Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-commit](.githooks/pre-commit)

</details>



The **PhoneClawCLI Test Harness** is a headless command-line evaluation framework designed to validate the core logic of the PhoneClaw Agent without requiring an iOS device or a graphical user interface. It serves as the primary "gatekeeper" in the development lifecycle, ensuring that changes to prompts, routing logic, or tool definitions do not introduce regressions in model behavior.

The harness is integrated into the `pre-commit` workflow and CI pipeline, specifically targeting two model profiles: **E2B** (the standard on-device model) and **E4B** (the high-performance variant).

## Architecture & Data Flow

The harness operates by loading predefined scenarios from the filesystem, executing them against a specific LLM engine (typically using the MLX backend on macOS), and comparing the output against expected results.

### Test Harness Logic Flow
The following diagram illustrates how the `run.sh test` command interacts with the CLI source and the Agent engine.

**Diagram: CLI Test Execution Flow**
```mermaid
graph TD
    subgraph "CLI Entry Point"
        RUN["run.sh test [model]"] -- "Calls" --> SWIFT_CLI["PhoneClawCLI/Sources/main.swift"]
    end

    subgraph "Harness Logic"
        SWIFT_CLI -- "Loads" --> SCENARIOS["PhoneClawCLI/Scenarios/*.json"]
        SWIFT_CLI -- "Initializes" --> ENGINE["AgentEngine (Headless Mode)"]
        ENGINE -- "Inference" --> MLX["MLXLocalLLMService"]
    end

    subgraph "Evaluation Pipeline"
        SCENARIOS -- "Defines" --> ROUTE_TEST["Routing Eval"]
        SCENARIOS -- "Defines" --> CONV_TEST["Conversation Eval"]
        
        ROUTE_TEST -- "Checks" --> DECIDE_ROUTE["AgentEngine.decideRoute()"]
        CONV_TEST -- "Checks" --> TOOL_CALLS["ToolChain Execution"]
        
        DECIDE_ROUTE -- "Compare" --> RESULT["Success/Failure Detection"]
        TOOL_CALLS -- "Compare" --> RESULT
    end

    RESULT -- "Search for String" --> ALL_GREEN["'ALL GREEN' Sentinel"]
```
Sources: [PhoneClawCLI/Sources/main.swift:1-50](), [.githooks/pre-commit:69-85]()

## The Pre-commit Gatekeeper

The repository uses a git hook to enforce quality standards. The harness is not run on every commit, but is triggered selectively based on which files are staged.

### Guarded Paths
The harness is triggered if changes are detected in the following directories:
* `Agent/`: Core orchestration logic.
* `LLM/`: Inference services and prompt builders.
* `Skills/Library/`: Skill definitions (`SKILL.md`).
* `Tools/`: Native tool handlers.
* `PhoneClawCLI/`: The harness code or scenarios themselves.

### Success Detection and Overrides
For a commit to pass, both the `e2b` and `e4b` model profiles must return the **"ALL GREEN"** sentinel string in their output logs [.githooks/pre-commit:78-83]().

* **Failure Handling**: If the harness fails (either due to a build error or a logic regression), the commit is rejected [.githooks/pre-commit:87-93]().
* **Manual Override**: Developers can bypass the harness by setting the environment variable `PHONECLAW_SKIP_HARNESS=1` [.githooks/pre-commit:32-35]().

Sources: [.githooks/pre-commit:30-62](), [.githooks/pre-commit:87-93]()

## Evaluation Components

The harness performs two primary types of evaluation:

### 1. Routing Evaluation
This validates the `AgentEngine.decideRoute` function. It ensures that user queries are correctly mapped to one of the five internal routes (VLM, Planner, Agent, Light, Preflight).
* **Inputs**: User message string.
* **Expectation**: The resulting `AgentRoute` enum must match the `expected_route` defined in the scenario JSON.

### 2. Conversation Evaluation
This validates multi-turn interactions and tool calling accuracy.
* **Tool Calling**: Checks if the model invokes the correct tool with the expected JSON parameters.
* **Success Criteria**: The harness verifies if the `ToolChain` successfully parsed the LLM output and if the `CanonicalToolResult` matches the scenario's requirements.

Sources: [.githooks/pre-commit:78-81](), [PhoneClawCLI/Sources/main.swift:1-20]()

## Implementation Details

### CLI Runner (`run.sh`)
The `run.sh` script acts as a wrapper around `swift run`. It handles environment setup, such as setting the `MLX_GPU_64BIT` flags or model path overrides, and directs the output to logs for the pre-commit hook to parse.

### Scenarios Directory
Scenarios are stored in `PhoneClawCLI/Scenarios/` as JSON files. Each file typically contains:
| Field | Description |
| :--- | :--- |
| `name` | Descriptive name of the test case. |
| `input` | The user query string. |
| `expected_route` | The target route (e.g., `agent`, `planner`). |
| `expected_tools` | (Optional) List of tools the model is expected to call. |
| `assertions` | Specific strings or states expected in the final response. |

**Diagram: Entity Mapping (Natural Language to Code)**
This diagram maps the conceptual test components to the specific classes and files in the codebase.

```mermaid
classDiagram
    class PreCommitHook {
        <<Script>>
        .githooks/pre-commit
        +checkSkillSync()
        +runHarness()
    }

    class CLIRunner {
        <<Script>>
        PhoneClawCLI/run.sh
        +test(model)
    }

    class CLI_Main {
        <<Swift>>
        PhoneClawCLI/Sources/main.swift
        +loadScenarios()
        +evaluate()
    }

    class AgentEngine {
        <<Swift>>
        Agent/AgentEngine.swift
        +decideRoute()
        +processMessage()
    }

    PreCommitHook --> CLIRunner : Executes
    CLIRunner --> CLI_Main : swift run
    CLI_Main --> AgentEngine : Orchestrates
    CLI_Main --> Scenarios : Reads JSON
    
    style CLI_Main stroke-width:2px
    style AgentEngine stroke-width:2px
```
Sources: [.githooks/pre-commit:1-97](), [PhoneClawCLI/Sources/main.swift:1-50]()

## Summary of Success Conditions

| Check | Requirement | Failure Action |
| :--- | :--- | :--- |
| **Skill Sync** | `check-skill-sync.sh` must return 0. | Reject Commit (Cannot be skipped by `PHONECLAW_SKIP_HARNESS`). |
| **E2B Harness** | Log must contain "ALL GREEN". | Reject Commit. |
| **E4B Harness** | Log must contain "ALL GREEN". | Reject Commit. |
| **Build Status** | `run.sh` must exit with code 0. | Reject Commit. |

Sources: [.githooks/pre-commit:19-28](), [.githooks/pre-commit:69-93]()

---

# Page: AudioTest Package & Download Scripts

# AudioTest Package & Download Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AudioTest/Package.resolved](AudioTest/Package.resolved)
- [AudioTest/Package.swift](AudioTest/Package.swift)
- [AudioTest/Sources/AudioTest/main.swift](AudioTest/Sources/AudioTest/main.swift)

</details>



This page covers the specialized testing infrastructure used to validate audio processing capabilities and the robust asset downloading system. These tools exist outside the main iOS application target to facilitate rapid iteration on macOS and ensure the integrity of model distribution.

## AudioTest Package

The `AudioTest` package is a standalone macOS Command Line Interface (CLI) designed to validate the audio processing pipeline of Gemma 4 MLX models. It bypasses the complexity of the full `AgentEngine` and `LiteRT` stack to provide a direct execution path from raw audio files to LLM inference.

### Implementation Details

The package leverages `AVFoundation` for audio decoding and the `InferenceKit` / `mlx-swift` ecosystem for model execution.

*   **Audio Decoding**: The `decodeToMonoFloat(url:)` function handles the conversion of various audio formats (e.g., MP3, M4A) into a standardized mono PCM format required by the model [AudioTest/Sources/AudioTest/main.swift:47-77](). It normalizes multi-channel audio by averaging samples across channels [AudioTest/Sources/AudioTest/main.swift:68-75]().
*   **Tokenizer Bridging**: Since `AudioTest` uses `swift-tokenizers` directly, it implements `CLITokenizerBridge` to satisfy the `MLXLMCommon.Tokenizer` protocol requirements [AudioTest/Sources/AudioTest/main.swift:14-37]().
*   **Audio Capability Activation**: Before loading the model, the script explicitly enables the audio tower in the Gemma 4 architecture via `Gemma4Registration.setAudioCapabilityEnabled(true)` [AudioTest/Sources/AudioTest/main.swift:127-128]().

### Data Flow: Audio File to Inference

The following diagram illustrates the "Shortest Path" implemented in `AudioTest` to verify audio understanding.

**Audio Validation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["audio.mp3 / .wav"]
        B["User Prompt"]
    end

    subgraph "Code Entity Space (AudioTest)"
        C["AVAudioFile"]
        D["decodeToMonoFloat()"]
        E["UserInput.Audio.pcm"]
        F["Gemma4Registration"]
        G["VLMModelFactory"]
        H["MLXLMCommon.generate()"]
    end

    A --> C
    C --> D
    D --> E
    B --> E
    F -- "enable audio" --> G
    E --> G
    G --> H
    H -- "String Output" --> I["Console Output"]
```
Sources: [AudioTest/Package.swift:4-7](), [AudioTest/Sources/AudioTest/main.swift:47-77](), [AudioTest/Sources/AudioTest/main.swift:127-160]().

### Usage
The CLI accepts parameters for the model variant (`e2b` or `e4b`), the path to the audio file, and a text prompt [AudioTest/Sources/AudioTest/main.swift:12-13]().
```bash
swift run AudioTest [e2b|e4b] [audio_path] ["prompt"]
```

## Download & Manifest Scripts

The `scripts/` directory contains Swift-based scripts used to test the reliability of the `ResumableAssetDownloader` and the integrity of the model manifest system. These scripts ensure that large model files (often several gigabytes) can be downloaded across unstable network conditions.

### Key Scripts

| Script | Purpose |
| :--- | :--- |
| `test-resumable-downloader.swift` | Validates the core `ResumableAssetDownloader` logic, including range requests (HTTP 206), file hashing, and resume-from-break capabilities. |
| `test-download-manifest-store.swift` | Tests the `DownloadManifestStore`, ensuring that local records of partially downloaded files are correctly persisted and mapped to `ModelDescriptor` entries. |
| `test-live-download-store.swift` | Specifically targets the Live Mode assets (ASR/TTS models), validating the `LiveModelStore` logic. |
| `check-skill-sync.sh` | A shell script that validates the bilingual synchronization between `SKILL.md` and `SKILL.en.md` files, ensuring triggers and tool descriptions remain consistent. |

### Asset Download Flow

The download system manages the transition from a remote URL to a verified local asset.

**Download & Manifest Synchronization**
```mermaid
graph LR
    subgraph "Remote Storage"
        URL["Model URL (HuggingFace/OSSC)"]
    end

    subgraph "Download Logic"
        RAD["ResumableAssetDownloader"]
        DMS["DownloadManifestStore"]
    end

    subgraph "Local Storage"
        PART[".part file"]
        FINAL["Model Binary"]
    end

    URL --> RAD
    RAD -- "update progress" --> DMS
    RAD -- "write chunks" --> PART
    PART -- "checksum verify" --> FINAL
    DMS -- "resume metadata" --> RAD
```
Sources: [AudioTest/Package.swift:1-35](), [AudioTest/Sources/AudioTest/main.swift:1-196]().

## Package Dependencies

The `AudioTest` environment relies on a subset of the project's dependencies, specifically focused on MLX and Tokenization.

| Dependency | Version / Source | Role |
| :--- | :--- | :--- |
| `mlx-swift` | Local (`../Packages/mlx-swift`) | Metal-accelerated inference engine. |
| `InferenceKit` | Local (`../Packages/InferenceKit`) | Provides `MLXVLM` and `MLXLLM` abstractions. |
| `swift-tokenizers` | `0.2.1` | HuggingFace-compatible tokenization. |
| `swift-collections` | `1.4.1` | Optimized data structures for token management. |

Sources: [AudioTest/Package.swift:11-30](), [AudioTest/Package.resolved:3-51]().

---

# Page: Glossary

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