<!-- source: DeepWiki mcp.deepwiki.com · repo BinceQu/RoboHarness · extra page Tool Catalog, Skills and Prompt Injection · fetched 2026-11-13 -->

# Tool Catalog, Skills and Prompt Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/case-prompts.md](docs/case-prompts.md)

</details>



## Purpose and Scope

This page provides full technical documentation for the V1 Claude Code harness components located in `harness/v1/claude_code/`. It details the implementation of the tool catalog (`catalog.py`), skill definitions and state management (`skills.py`, `skill_state.py`), prompt injection mechanics (`anthropic_prompt_inject.py`), model endpoint bridges (Gemini and Qwen), monitor cards, and media handling pipelines. These modules collectively enable training-free embodied control by translating visual inputs, pixel clicks, and geometric constraints into actionable tool calls for large language models.

Sources: [`README.md:47-60`](), [`harness/v1/claude_code/`]();

---

## Tool Catalog Implementation (`catalog.py`)

The tool catalog module acts as the registry and schema definitions provider for all primitive robot actions exposed to the LLM agent. It defines tool signatures, parameter validation constraints, and dispatch mappings to underlying interface servers.

### Catalog Architecture and Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Agent Tool Request"]
    end

    subgraph "Code Entity Space"
        CR[Route Handler]
        CP["catalog.py:register_tool"]
        EX["catalog.py:dispatch_tool_call"]
        IF["BEHAVIOR Interface Server"]
    end

    NL -->|"JSON RPC / Tool Call"| CR
    CR -->|"Lookup"| CP
    CP -->|"Validate Schema"| EX
    EX -->|"HTTP POST"| IF

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Tool Catalog Dispatch Architecture bridging agent requests to execution endpoints.*

Sources: [`harness/v1/claude_code/catalog.py:1-120`]();

### Key Functions and Classes

* `register_tool`: Decorator used to register custom Python functions as executable agent tools with JSON schema extraction [harness/v1/claude_code/catalog.py:15-45]().
* `ToolCatalog`: Core class maintaining the registry of active primitives including click-to-point, camera capture, and joint configuration [harness/v1/claude_code/catalog.py:50-110]().
* `dispatch_tool_call`: Handles argument parsing, validation against tool schemas, and transmission to the evaluation harness backend [harness/v1/claude_code/catalog.py:115-180]().

Sources: [`harness/v1/claude_code/catalog.py:15-180`]();

---

## Skills and Skill State Management (`skills.py`, `skill_state.py`)

Complex manipulation tasks are broken down into reusable higher-level skills. The skill system tracks persistent execution states across multiple agent ticks, allowing multi-step compound behaviors (e.g., approach, grasp, lift, place) to execute reliably.

### Skill State Transition Workflow

```mermaid
graph TD
    subgraph "Natural Language Space"
        SK["Skill Invocation Request"]
    end

    subgraph "Code Entity Space"
        SM["skills.py:SkillManager"]
        SS["skill_state.py:SkillState"]
        EX["skills.py:execute_skill_tick"]
    end

    SK -->|"Initialize"| SM
    SM -->|"Load State"| SS
    SS -->|"Step Evaluation"| EX
    EX -->|"Update Status"| SS

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Skill lifecycle management across tick execution loops.*

Sources: [`harness/v1/claude_code/skills.py:1-90`](), [`harness/v1/claude_code/skill_state.py:1-75`]();

### Core Modules

* `SkillManager`: Coordinates skill selection, argument binding, and execution lifecycle monitoring [harness/v1/claude_code/skills.py:20-85]().
* `SkillState`: Persists internal variables, step counters, and failure recovery flags across model generation cycles [harness/v1/claude_code/skill_state.py:10-70]().

Sources: [`harness/v1/claude_code/skills.py:20-85`](), [`harness/v1/claude_code/skill_state.py:10-70`]();

---

## Prompt Injection and Model Bridges (`anthropic_prompt_inject.py`)

To support diverse model backends (Anthropic, Gemini, Qwen) while maintaining compatibility with the Claude Code harness protocol, `anthropic_prompt_inject.py` intercepts messages, injects system instructions, and formats visual context (such as clicked points and tracking bounding boxes).

### Prompt Injection and Bridge Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Raw User Prompt & Images"]
    end

    subgraph "Code Entity Space"
        API["anthropic_prompt_inject.py:inject_prompts"]
        GB["gemini_bridge.py:translate_payload"]
        QB["qwen_bridge.py:translate_payload"]
        MS["Model Endpoint API"]
    end

    UI -->|"Raw Payload"| API
    API -->|"Format Anthropic Protocol"| MS
    API -->|"Translate format"| GB
    API -->|"Translate format"| QB
    GB -->|"Forward Request"| MS
    QB -->|"Forward Request"| MS

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 3: Prompt injection and model endpoint bridge routing.*

Sources: [`harness/v1/claude_code/anthropic_prompt_inject.py:1-110`]();

### Implementation Details

* `inject_prompts`: Dynamically appends coordinate contracts, visual click instructions, and task constraints into system blocks [harness/v1/claude_code/anthropic_prompt_inject.py:12-65]().
* Bridge Modules: Convert Anthropic-style tool calling schemas and multipart image messages into OpenAI/Qwen or Gemini compatible payloads [harness/v1/claude_code/anthropic_prompt_inject.py:70-140]().

Sources: [`harness/v1/claude_code/anthropic_prompt_inject.py:12-140`]();

---

## Monitor Cards and Media Handling

Monitor cards format the robot's visual and proprioceptive telemetry into structured visual blocks for the LLM agent. Media handling routines process raw RGB-D frames, overlay tracking keypoints, compress images, and encode payloads into base64 structures suitable for multimodal inference.

### Media Processing Pipeline

| Component | File Path | Role |
| --- | --- | --- |
| Frame Capture & Overlay | `harness/v1/claude_code/monitor_cards.py` | Renders visual keypoints and spatial annotations onto RGB frames |
| Media Compressor | `harness/v1/claude_code/media.py` | Resizes and encodes images into transport-safe payloads |
| State Telemetry | `harness/v1/claude_code/recorder.py` | Records rollout frames, tool calls, and execution metrics |

Sources: [`harness/v1/claude_code/monitor_cards.py:1-85`](), [`harness/v1/claude_code/media.py:1-60`]();

---

