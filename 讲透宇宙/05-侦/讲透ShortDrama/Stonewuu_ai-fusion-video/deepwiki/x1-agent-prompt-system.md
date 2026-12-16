<!-- source: DeepWiki mcp.deepwiki.com · repo Stonewuu/ai-fusion-video · extra page Agent Prompt System · fetched 2026-11-12 -->

# Agent Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-sidebar.tsx](ai-fusion-video-web/app/(dashboard)/projects/[id]/storyboards/_components/storyboard-sidebar.tsx)
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ArtStylePresets.java
- ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java
- ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-scene-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-script-creator.system.md
- ai-fusion-video/src/main/resources/prompts/agents/episode-storyboard-writer.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-story-to-script_episode-script-creator.override.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard.system.md
- ai-fusion-video/src/main/resources/prompts/agents/script-to-storyboard_episode-storyboard-writer.override.md
- ai-fusion-video/src/main/resources/prompts/agents/storyboard-video-executor.system.md
- ai-fusion-video/src/main/resources/prompts/agents/storyboard-video-gen.system.md

</details>



The **Agent Prompt System** is the cognitive backbone of the 融光 (AI Fusion Video) multi-agent architecture. It manages the specialized system prompts that define agent behaviors, constraints, and tool-usage strategies. By utilizing a registry-based approach, the system decouples natural language instructions from execution logic, allowing for complex sub-agent orchestration and specialized prompt overrides.

## Core Implementation: AiAgentRegistry

The `AiAgentRegistry` class is the central repository for all AI agent definitions. It is responsible for loading prompt files from the classpath and registering them as `AiAgentDefinition` objects.

### Key Functions and Data Flow
- **`registerBuiltinAgents()`**: Statically defines all available agents, their toolsets, and their prompt file paths [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:63-81]().
- **`loadPrompt(String fileName)`**: Reads Markdown-based prompt files from `resources/prompts/agents/` using UTF-8 encoding [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:49-58]().
- **`AiAgentDefinition`**: A builder-pattern object that encapsulates an agent's `type` (unique identifier), `systemPrompt`, `toolNames`, and any `subAgentTools` [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:85-108]().

### Diagram: Prompt Loading and Registration
This diagram illustrates how the code entities in `AiAgentRegistry` map to the physical prompt files and the resulting agent objects.

Title: Agent Definition and Prompt Loading Flow
```mermaid
graph TD
    subgraph "Resource Space (Markdown Files)"
        P1["script-full-parse.system.md"]
        P2["asset-image-executor.system.md"]
        P3["episode-scene-writer.system.md"]
    end

    subgraph "Code Entity Space (AiAgentRegistry)"
        Registry["AiAgentRegistry"]
        Load["loadPrompt(String fileName)"]
        Register["registerBuiltinAgents()"]
    end

    subgraph "Memory Space (Agent Definitions)"
        D1["AiAgentDefinition (type: script_full_parse)"]
        D2["AiAgentDefinition (type: asset_image_executor)"]
        D3["AiAgentDefinition (type: episode_scene_writer)"]
    end

    P1 --> Load
    P2 --> Load
    P3 --> Load
    Load --> Register
    Register --> D1
    Register --> D2
    Register --> D3
    Registry -- "manages" --> D1
```
Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:20-81]()

## Agent Type Identifiers

Each agent is identified by a unique `type` string, which determines its role in the pipeline and the specific system prompt it receives.

| Agent Type | Purpose | Primary System Prompt File |
|:---|:---|:---|
| `ai_media` | Default general assistant | `ai-media.system.md` |
| `script_full_parse` | Parses raw script text into structured episodes and assets | `script-full-parse.system.md` |
| `episode_scene_writer` | Specialized sub-agent for scene-by-scene script breakdown | `episode-scene-writer.system.md` |
| `episode_script_creator` | Generates full scenes and dialogue from outlines | `episode-script-creator.system.md` |
| `asset_image_executor` | Generates consistent AI images for specific assets | `asset-image-executor.system.md` |

Sources: [ai-fusion-video/src/main/java/com/stonewu/fusion/config/ai/AiAgentRegistry.java:85-120](), [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:1-2]()

## Sub-Agent Specialization & Overrides

The system supports a hierarchical agent model where a "Parent Agent" can delegate tasks to "Sub-Agents." To ensure sub-agents behave correctly within a specific parent's context, the system utilizes **Override Prompts**.

### How Overrides Work
When an agent is invoked as a tool by another agent, the system checks for an `.override.md` file. For example:
- **Parent**: `script_full_parse`
- **Child**: `episode_scene_writer`
- **Override File**: `script-full-parse_episode-scene-writer.override.md` [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md:1-5]()

This override allows the `episode_scene_writer` to receive instructions specifically tailored for the `script_full_parse` workflow, such as stricter JSON formatting rules or specific asset matching logic.

### Diagram: Parent-Child Agent Delegation
This diagram shows the relationship between parent agents and their specialized sub-agent tools.

Title: Multi-Agent Delegation and Override Mapping
```mermaid
graph LR
    subgraph "Parent Agent: script_full_parse"
        Main["script-full-parse.system.md"]
        SubTool["SubAgentTool: episode_scene_writer"]
    end

    subgraph "Specialized Context"
        Override["script-full-parse_episode-scene-writer.override.md"]
    end

    subgraph "Child Agent: episode_scene_writer"
        Base["episode-scene-writer.system.md"]
    end

    Main -- "calls" --> SubTool
    SubTool -- "applies" --> Override
    Override -- "replaces/augments" --> Base
```
Sources: [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse.system.md:39-44](), [ai-fusion-video/src/main/resources/prompts/agents/script-full-parse_episode-scene-writer.override.md:1-7]()

## Key Prompt Logic: Image Generation Pipeline

The `asset_image_executor` prompt contains complex logic for maintaining visual consistency across character, scene, and prop assets.

### Image Reference Logic
The prompt defines a strict hierarchy for `imageUrls` based on whether the asset is an "Initial" or "Derivative" (variant) item:
1. **Initial Item**: No reference image (unless a style reference is provided) [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:21-22]().
2. **Derivative Item**: Automatically queries the `initial` item's `imageUrl` and passes it as a reference to the AI model [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:23-24]().
3. **Style Reference**: Injected from the project's `artStyleInfo` [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:6-8]().

### Prompt Structure Requirements
The prompt enforces a specific structure for the final LLM output to ensure high-quality generation:
- **Prefix**: Style description + Reference image index and rules for style/content separation [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:21-25]().
- **Body**: Body proportions and subject type declaration [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:36-40]().
- **Background**: Strictly enforced neutral backgrounds (e.g., "pure solid white background, isolated on white background") for asset isolation [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:31-33]().

Sources: [ai-fusion-video/src/main/resources/prompts/agents/asset-image-executor.system.md:1-51]()

---

